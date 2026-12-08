"""Parseurs du JORF et de LEGI (archives DILA), échantillon d'un mois.

Sources :
- `brut` : `data/raw/jorf/<FONDS>/*.tar.gz`, lues en flux dans l'ordre (globale puis
  quotidiennes), sans extraction sur disque ; les listes `liste_suppression_*.dat`
  retirent les documents supprimés ;
- `echantillon` : `data/sample/jorf/<FONDS>/...` reproduit l'arborescence des archives
  (fichiers XML déjà « appliqués »).

Les documents sont repérés par leur chemin dans l'archive (sans le préfixe horodaté) : un
article consolidé qui passe de « en vigueur » à « non en vigueur » change de chemin, et la
liste de suppression vise l'ancien chemin. En fin de lecture, si un même identifiant
subsiste sous deux chemins, la version de l'archive la plus récente l'emporte.

Tables écrites dans `data/interim/jorf/` (ou `.../echantillon/`) :
    textes            un texte publié (loi, ordonnance, décret) depuis le début de la période ;
    articles          ses articles, dans l'ordre du texte, avec leur texte brut ;
    legi_modifications une ligne par lien « version d'article consolidé ← texte publié » :
                       versions avant et après de l'article modifié, créé ou abrogé ;
    legi_versions     le texte de ces versions (avant et après).
"""

from __future__ import annotations

import html
import re
import shutil
import tarfile
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from src.collect.jorf import archives_locales

RACINE = Path(__file__).resolve().parents[2]

_RE_PREFIXE = re.compile(r"^(\./)?\d{8}-\d{6}/")
_RE_NATURE = re.compile(rb"<NATURE>(\w+)</NATURE>")
_RE_DATE_PUBLI = re.compile(rb"<DATE_PUBLI>([\d-]+)</DATE_PUBLI>")
_RE_CONTEXTE = re.compile(rb"<CONTEXTE>\s*<TEXTE ([^>]*)>")
_RE_ATTR = re.compile(rb'(\w+)="([^"]*)"')
_RE_LIEN_MODIF = re.compile(rb'sens="cible" typelien="(\w+)"')
_RE_CIDTEXTE = re.compile(rb'cidtexte="(\w+)"')
_RE_BALISES_BLOC = re.compile(r"<br\s*/?>|</p>|</div>|</tr>|</li>|<p[ >]", re.I)
_RE_BALISES = re.compile(r"<[^>]+>")
_RE_ESPACES = re.compile(r"[ \t\r\f\v   ]+")
_RE_LIGNES = re.compile(r"\s*\n\s*")


# --------------------------------------------------------------------------------------
# Utilitaires
# --------------------------------------------------------------------------------------


def html_en_texte(fragment: str | None) -> str | None:
    """Texte brut d'un contenu DILA (HTML léger) : un paragraphe ou un `<br/>` par ligne."""
    if not fragment:
        return None
    t = _RE_BALISES_BLOC.sub("\n", fragment)
    t = html.unescape(_RE_BALISES.sub("", t))
    t = _RE_ESPACES.sub(" ", t).replace("‑", "-")
    t = _RE_LIGNES.sub("\n", t).strip()
    return t or None


def _contenu(e: ET.Element | None) -> str | None:
    """HTML interne d'un élément (`<CONTENU>…</CONTENU>`) puis texte brut."""
    if e is None:
        return None
    interne = (e.text or "") + "".join(ET.tostring(x, encoding="unicode") for x in e)
    return html_en_texte(interne)


def _txt(e: ET.Element | None, chemin: str) -> str | None:
    if e is None:
        return None
    v = e.findtext(chemin)
    v = v.strip() if v else None
    return v or None


def _date(v: str | None) -> str | None:
    """Dates DILA : « 2999-01-01 » veut dire « sans date »."""
    return None if not v or v.startswith("2999") else v


def _attributs(brut: bytes) -> dict[str, str]:
    return {k.decode(): v.decode("utf-8", "replace") for k, v in _RE_ATTR.findall(brut)}


def identifiant(chemin: str) -> str:
    return chemin.rsplit("/", 1)[-1].removesuffix(".xml")


def categorie(chemin: str) -> str | None:
    for motif, cat in (
        ("/texte/version/", "texte"),
        ("/texte/struct/", "struct"),
        ("/section_ta/", "section"),
        ("/article/", "article"),
    ):
        if motif in chemin:
            return cat
    return None


# --------------------------------------------------------------------------------------
# Lecture des sources (archives ou dossier d'échantillon)
# --------------------------------------------------------------------------------------


def iter_archive(chemin: Path) -> Iterator[tuple[str, bytes | None]]:
    """(chemin normalisé, contenu) des fichiers XML ; contenu None = document supprimé."""
    with tarfile.open(chemin, "r|gz") as tar:
        for m in tar:
            if not m.isfile():
                continue
            nom = _RE_PREFIXE.sub("", m.name)
            f = tar.extractfile(m)
            if f is None:
                continue
            if nom.endswith(".xml"):
                yield nom.removesuffix(".xml"), f.read()
            elif "liste_suppression" in nom and nom.endswith(".dat"):
                for ligne in f.read().decode("utf-8", "replace").splitlines():
                    if ligne.strip():
                        yield _RE_PREFIXE.sub("", ligne.strip()).removesuffix(".xml"), None


def iter_dossier(dossier: Path) -> Iterator[tuple[str, bytes | None]]:
    for f in sorted(dossier.rglob("*.xml")):
        yield f.relative_to(dossier).as_posix().removesuffix(".xml"), f.read_bytes()


def sources(base: Path, fonds: str) -> list[Path]:
    """Archives à appliquer (brut) ou dossier unique (échantillon)."""
    dossier = base / fonds
    if not dossier.exists():
        return []
    archives = archives_locales(dossier)
    return archives if archives else [dossier]


def iter_sources(chemins: list[Path]) -> Iterator[tuple[int, str, bytes | None]]:
    for rang, p in enumerate(chemins):
        it = iter_archive(p) if p.is_file() else iter_dossier(p)
        for chemin, contenu in it:
            yield rang, chemin, contenu


class Etat:
    """Documents retenus, par chemin ; applique les suppressions ; dédoublonne par id."""

    def __init__(self):
        self.docs: dict[str, tuple[int, dict]] = {}

    def appliquer(self, rang: int, chemin: str, doc: dict | None, supprime: bool) -> None:
        if supprime:
            self.docs.pop(chemin, None)
        elif doc is not None:
            self.docs[chemin] = (rang, doc)
        else:
            self.docs.pop(chemin, None)  # nouvelle version hors filtre : l'ancienne sort

    def par_id(self) -> dict[str, dict]:
        meilleurs: dict[str, tuple[int, dict]] = {}
        for chemin, (rang, doc) in self.docs.items():
            i = identifiant(chemin)
            if i not in meilleurs or rang >= meilleurs[i][0]:
                meilleurs[i] = (rang, doc)
        return {i: d for i, (_, d) in meilleurs.items()}


# --------------------------------------------------------------------------------------
# JORF : filtres et parseurs
# --------------------------------------------------------------------------------------


class Periode:
    """Natures retenues et bornes de date de publication (`mois` pour l'échantillon)."""

    def __init__(self, natures: list[str], debut: str, mois: str | None = None):
        self.natures = set(natures)
        self.debut = debut
        self.mois = mois

    def garde(self, nature: str | None, date_publi: str | None) -> bool:
        if nature not in self.natures or not date_publi or date_publi < self.debut:
            return False
        return self.mois is None or date_publi[:7] == self.mois


def meta_jorf(cat: str, contenu: bytes) -> tuple[str | None, str | None]:
    """(nature, date de publication) lues sans analyse XML complète."""
    if cat in ("texte", "struct"):
        n, d = _RE_NATURE.search(contenu), _RE_DATE_PUBLI.search(contenu)
        return (n.group(1).decode() if n else None, d.group(1).decode() if d else None)
    m = _RE_CONTEXTE.search(contenu)
    if not m:
        return None, None
    a = _attributs(m.group(1))
    return a.get("nature"), a.get("date_publi")


def _liens(racine: ET.Element) -> list[dict]:
    return [
        {
            "typelien": lien.get("typelien"),
            "sens": lien.get("sens"),
            "id": lien.get("id"),
            "cidtexte": lien.get("cidtexte"),
            "naturetexte": lien.get("naturetexte"),
            "numtexte": lien.get("numtexte"),
            "num": lien.get("num"),
            "datesignatexte": _date(lien.get("datesignatexte")),
            "libelle": " ".join((lien.text or "").split()) or None,
        }
        for lien in racine.iterfind("./LIENS/LIEN")
    ]


def parser_texte(contenu: bytes) -> dict:
    r = ET.fromstring(contenu)
    chron = r.find("./META/META_SPEC/META_TEXTE_CHRONICLE")
    ver = r.find("./META/META_SPEC/META_TEXTE_VERSION")
    return {
        "id": _txt(r, "./META/META_COMMUN/ID"),
        "cid": _txt(chron, "CID"),
        "nature": _txt(r, "./META/META_COMMUN/NATURE"),
        "nor": _txt(chron, "NOR"),
        "num": _txt(chron, "NUM"),
        "date_texte": _date(_txt(chron, "DATE_TEXTE")),
        "date_publi": _date(_txt(chron, "DATE_PUBLI")),
        "num_parution": _txt(chron, "NUM_PARUTION"),
        "origine_publi": _txt(chron, "ORIGINE_PUBLI"),
        "titre": _txt(ver, "TITRE"),
        "titre_complet": _txt(ver, "TITREFULL"),
        "ministere": _txt(ver, "MINISTERE"),
        "autorite": _txt(ver, "AUTORITE"),
        "etat": _txt(ver, "ETAT"),
        "mots_cles": [m.text.strip() for m in ver.iterfind("./MCS_TXT/MC") if m.text]
        if ver is not None
        else [],
        "visas": _contenu(r.find("./VISAS/CONTENU")),
        "signataires": _contenu(r.find("./SIGNATAIRES/CONTENU")),
        "travaux_preparatoires": _contenu(r.find("./TP/CONTENU")),
        "nota": _contenu(r.find("./NOTA/CONTENU")),
        "liens": _liens(ver) if ver is not None else [],
    }


def parser_struct(contenu: bytes) -> dict:
    """Ordre des éléments de premier niveau : articles et sections."""
    r = ET.fromstring(contenu)
    return {
        "cid": _txt(r, "./META/META_SPEC/META_TEXTE_CHRONICLE/CID"),
        "elements": [
            (("article" if e.tag == "LIEN_ART" else "section"), e.get("id"))
            for e in r.iterfind("./STRUCT/*")
            if e.tag in ("LIEN_ART", "LIEN_SECTION_TA")
        ],
    }


def parser_section(contenu: bytes) -> dict:
    r = ET.fromstring(contenu)
    return {
        "id": _txt(r, "ID"),
        "titre": " ".join((_txt(r, "TITRE_TA") or "").split()) or None,
        "elements": [
            (("article" if e.tag == "LIEN_ART" else "section"), e.get("id"))
            for e in r.iterfind("./STRUCTURE_TA/*")
            if e.tag in ("LIEN_ART", "LIEN_SECTION_TA")
        ],
    }


def parser_article_jorf(contenu: bytes) -> dict:
    r = ET.fromstring(contenu)
    meta = r.find("./META/META_SPEC/META_ARTICLE")
    texte = r.find("./CONTEXTE/TEXTE")
    return {
        "id": _txt(r, "./META/META_COMMUN/ID"),
        "cid_texte": texte.get("cid") if texte is not None else None,
        "num": _txt(meta, "NUM"),
        "type": _txt(meta, "TYPE"),
        "texte": _contenu(r.find("./BLOC_TEXTUEL/CONTENU")),
        "nota": _contenu(r.find("./NOTA/CONTENU")),
        "ids_legi": [
            e.get("id")
            for e in r.iterfind("./VERSIONS/VERSION/LIEN_ART")
            if e.get("origine") == "LEGI"
        ],
        "liens": _liens(r),
    }


def lire_jorf(chemins: list[Path], periode: Periode) -> dict[str, dict[str, dict]]:
    etats = {c: Etat() for c in ("texte", "struct", "section", "article")}
    analyseurs = {
        "texte": parser_texte,
        "struct": parser_struct,
        "section": parser_section,
        "article": parser_article_jorf,
    }
    for rang, chemin, contenu in iter_sources(chemins):
        cat = categorie(chemin)
        if cat is None:
            continue
        if contenu is None:
            etats[cat].appliquer(rang, chemin, None, supprime=True)
            continue
        nature, date_publi = meta_jorf(cat, contenu)
        doc = analyseurs[cat](contenu) if periode.garde(nature, date_publi) else None
        etats[cat].appliquer(rang, chemin, doc, supprime=False)
    return {c: e.par_id() for c, e in etats.items()}


def _parcourir(elements, titres, index, sections, vus, ordre, profondeur=0) -> None:
    """Parcours en profondeur de la structure : articles et sections dans l'ordre."""
    for genre, ident in elements:
        if genre == "article" and ident in index and ident not in vus:
            vus.add(ident)
            ordre.append((index[ident], " > ".join(titres) or None))
        elif genre == "section" and ident in sections and profondeur < 20:
            s = sections[ident]
            titres_s = titres + [s["titre"] or ""]
            _parcourir(s["elements"], titres_s, index, sections, vus, ordre, profondeur + 1)


def ordonner_articles(textes: dict, structs: dict, sections: dict, articles: dict) -> list[dict]:
    """Articles dans l'ordre du texte (structure puis sections), avec leur chemin de titres.

    Les articles absents de la structure (cas rares) sont placés à la fin, par numéro.
    """
    par_texte: dict[str, list[dict]] = {}
    for a in articles.values():
        par_texte.setdefault(a["cid_texte"], []).append(a)
    lignes = []
    for cid, arts in par_texte.items():
        index = {a["id"]: a for a in arts}
        vus: set[str] = set()
        ordre: list[tuple[dict, str | None]] = []
        struct = structs.get(cid)
        if struct:
            _parcourir(struct["elements"], [], index, sections, vus, ordre)
        restants = sorted((a for a in arts if a["id"] not in vus), key=lambda a: a["id"])
        ordre += [(a, None) for a in restants]
        texte = textes.get(cid, {})
        for i, (a, divisions) in enumerate(ordre, start=1):
            lignes.append(
                {
                    **a,
                    "nor": texte.get("nor"),
                    "nature_texte": texte.get("nature"),
                    "date_publi": texte.get("date_publi"),
                    "ordre": i,
                    "divisions": divisions,
                }
            )
    return lignes


# --------------------------------------------------------------------------------------
# LEGI : versions avant et après des articles modifiés par les textes de la période
# --------------------------------------------------------------------------------------


def parser_article_legi(contenu: bytes) -> dict:
    r = ET.fromstring(contenu)
    meta = r.find("./META/META_SPEC/META_ARTICLE")
    texte = r.find("./CONTEXTE/TEXTE")
    titre = texte.find("TITRE_TXT") if texte is not None else None
    return {
        "id": _txt(r, "./META/META_COMMUN/ID"),
        "num": _txt(meta, "NUM"),
        "etat": _txt(meta, "ETAT"),
        "date_debut": _date(_txt(meta, "DATE_DEBUT")),
        "date_fin": _date(_txt(meta, "DATE_FIN")),
        "cid_texte_legi": texte.get("cid") if texte is not None else None,
        "nature_texte_legi": texte.get("nature") if texte is not None else None,
        "titre_texte_legi": titre.get("c_titre_court") if titre is not None else None,
        "texte": _contenu(r.find("./BLOC_TEXTUEL/CONTENU")),
        "versions": [
            {"id": e.get("id"), "debut": e.get("debut"), "etat": e.get("etat")}
            for e in r.iterfind("./VERSIONS/VERSION/LIEN_ART")
        ],
        "liens": _liens(r),
    }


def liens_retenus(article: dict, cids: set[str], types: set[str]) -> list[dict]:
    """Liens « modifié / créé / abrogé par » l'un des textes JORF retenus (sens cible)."""
    return [
        lien
        for lien in article["liens"]
        if lien["sens"] == "cible" and lien["typelien"] in types and lien["cidtexte"] in cids
    ]


def version_precedente(article: dict) -> str | None:
    """Identifiant de la version qui précède celle-ci (ordre de la liste VERSIONS)."""
    ids = [v["id"] for v in article["versions"]]
    if article["id"] not in ids:
        return None
    i = ids.index(article["id"])
    return ids[i - 1] if i > 0 else None


def candidat_legi(contenu: bytes, cids: set[bytes], motifs: set[bytes]) -> bool:
    """Préfiltre sans analyse XML : un lien du bon type et un texte cité parmi `cids`."""
    return any(t in motifs for t in _RE_LIEN_MODIF.findall(contenu)) and any(
        c in cids for c in _RE_CIDTEXTE.findall(contenu)
    )


def lire_legi(chemins: list[Path], cids: set[str], types: set[str]) -> tuple[dict, dict]:
    """Deux passages : (1) versions liées à un texte JORF retenu ; (2) versions précédentes."""
    motifs = {t.encode() for t in types}
    cids_b = {c.encode() for c in cids}
    etat = Etat()
    for rang, chemin, contenu in iter_sources(chemins):
        if "/article/" not in chemin:
            continue
        if contenu is None:
            etat.appliquer(rang, chemin, None, supprime=True)
            continue
        doc = None
        if candidat_legi(contenu, cids_b, motifs):
            a = parser_article_legi(contenu)
            if liens_retenus(a, cids, types):
                doc = a
        etat.appliquer(rang, chemin, doc, supprime=False)
    apres = etat.par_id()
    voulues = {version_precedente(a) for a in apres.values()} - {None} - set(apres)
    avant = Etat()
    if voulues:
        for rang, chemin, contenu in iter_sources(chemins):
            if contenu is None:
                avant.appliquer(rang, chemin, None, supprime=True)
            elif identifiant(chemin) in voulues:
                avant.appliquer(rang, chemin, parser_article_legi(contenu), supprime=False)
    return apres, avant.par_id()


def tables_legi(apres: dict, avant: dict, cids: set[str], types: set[str]) -> tuple[list, list]:
    versions = {**avant, **apres}
    modifications = []
    for a in apres.values():
        precedente = version_precedente(a)
        for lien in liens_retenus(a, cids, types):
            abrogation = lien["typelien"] in ("ABROGE", "ABROGATION")
            creation = lien["typelien"] in ("CREE", "CREATION")
            modifications.append(
                {
                    "cid_texte_jorf": lien["cidtexte"],
                    "nature_texte_jorf": lien["naturetexte"],
                    "num_texte_jorf": lien["numtexte"],
                    "date_signature_jorf": lien["datesignatexte"],
                    "num_article_jorf": lien["num"],
                    "id_article_modificateur_legi": lien["id"],
                    "typelien": lien["typelien"],
                    "id_article_legi": a["id"],
                    "num_article_legi": a["num"],
                    "cid_texte_legi": a["cid_texte_legi"],
                    "titre_texte_legi": a["titre_texte_legi"],
                    # Abrogation : la version liée est la dernière en vigueur (texte avant).
                    "id_version_avant": a["id"]
                    if abrogation
                    else (None if creation else precedente),
                    "id_version_apres": None if abrogation else a["id"],
                    "date_effet": a["date_fin"] if abrogation else a["date_debut"],
                }
            )
    lignes_versions = [
        {
            k: v[k]
            for k in (
                "id",
                "num",
                "etat",
                "date_debut",
                "date_fin",
                "cid_texte_legi",
                "titre_texte_legi",
                "texte",
            )
        }
        for v in versions.values()
    ]
    return modifications, lignes_versions


# --------------------------------------------------------------------------------------
# Écriture Parquet
# --------------------------------------------------------------------------------------

LIEN = pa.struct(
    [
        (k, pa.string())
        for k in (
            "typelien",
            "sens",
            "id",
            "cidtexte",
            "naturetexte",
            "numtexte",
            "num",
            "datesignatexte",
            "libelle",
        )
    ]
)
SCHEMAS = {
    "textes": pa.schema(
        [
            (k, pa.string())
            for k in (
                "id",
                "cid",
                "nature",
                "nor",
                "num",
                "date_texte",
                "date_publi",
                "num_parution",
                "origine_publi",
                "titre",
                "titre_complet",
                "ministere",
                "autorite",
                "etat",
            )
        ]
        + [("mots_cles", pa.list_(pa.string()))]
        + [(k, pa.string()) for k in ("visas", "signataires", "travaux_preparatoires", "nota")]
        + [("liens", pa.list_(LIEN)), ("nb_articles", pa.int64())]
    ),
    "articles": pa.schema(
        [
            (k, pa.string())
            for k in ("id", "cid_texte", "nor", "nature_texte", "date_publi", "num", "type")
        ]
        + [
            ("ordre", pa.int64()),
            ("divisions", pa.string()),
            ("texte", pa.string()),
            ("nota", pa.string()),
            ("ids_legi", pa.list_(pa.string())),
            ("liens", pa.list_(LIEN)),
        ]
    ),
    "legi_modifications": pa.schema(
        [
            (k, pa.string())
            for k in (
                "cid_texte_jorf",
                "nature_texte_jorf",
                "num_texte_jorf",
                "date_signature_jorf",
                "num_article_jorf",
                "id_article_modificateur_legi",
                "typelien",
                "id_article_legi",
                "num_article_legi",
                "cid_texte_legi",
                "titre_texte_legi",
                "id_version_avant",
                "id_version_apres",
                "date_effet",
            )
        ]
    ),
    "legi_versions": pa.schema(
        [
            (k, pa.string())
            for k in (
                "id",
                "num",
                "etat",
                "date_debut",
                "date_fin",
                "cid_texte_legi",
                "titre_texte_legi",
                "texte",
            )
        ]
    ),
}


def ecrire(sortie: Path, nom: str, lignes: list[dict]) -> int:
    sortie.mkdir(parents=True, exist_ok=True)
    schema = SCHEMAS[nom]
    propres = [{k: x.get(k) for k in schema.names} for x in lignes]
    pq.write_table(pa.Table.from_pylist(propres, schema), sortie / f"{nom}.parquet")
    return len(propres)


def parser_vers(
    base: Path, sortie: Path, config: dict, debut: str, mois: str | None = None
) -> list[str]:
    periode = Periode(config["natures"], debut, mois)
    resume = []
    jorf = lire_jorf(sources(base, "JORF"), periode)
    articles = ordonner_articles(jorf["texte"], jorf["struct"], jorf["section"], jorf["article"])
    nb = {}
    for a in articles:
        nb[a["cid_texte"]] = nb.get(a["cid_texte"], 0) + 1
    textes = [{**t, "nb_articles": nb.get(t["cid"], 0)} for t in jorf["texte"].values()]
    resume.append(
        f"JORF : {ecrire(sortie, 'textes', textes)} textes, "
        f"{ecrire(sortie, 'articles', articles)} articles"
    )
    natures: dict[str, int] = {}
    for t in textes:
        natures[t["nature"]] = natures.get(t["nature"], 0) + 1
    resume.append("  par nature : " + ", ".join(f"{k} {v}" for k, v in sorted(natures.items())))
    sans_article = sum(1 for t in textes if not t["nb_articles"])
    resume.append(f"  textes sans article : {sans_article}")

    types = set(config["liens_modification"])
    cids = {t["cid"] for t in textes} | {t["id"] for t in textes}
    legi = sources(base, "LEGI")
    if legi:
        apres, avant = lire_legi(legi, cids, types)
        modifs, versions = tables_legi(apres, avant, cids, types)
        sans_avant = sum(
            1
            for m in modifs
            if m["id_version_avant"] and m["id_version_avant"] not in {v["id"] for v in versions}
        )
        resume.append(
            f"LEGI : {ecrire(sortie, 'legi_modifications', modifs)} liens de modification, "
            f"{ecrire(sortie, 'legi_versions', versions)} versions d'articles "
            f"({sans_avant} versions « avant » introuvables)"
        )
    return resume


def parser(config: dict, source: str, debut: str) -> list[str]:
    if source == "echantillon":
        base = RACINE / config["dossier_echantillon"]
        sortie = RACINE / config["dossier_interim"] / "echantillon"
    else:
        base = RACINE / config["dossier_brut"]
        sortie = RACINE / config["dossier_interim"]
    return parser_vers(base, sortie, config, debut)


# --------------------------------------------------------------------------------------
# Échantillon d'un mois
# --------------------------------------------------------------------------------------


def _ecrire_fichier(dest: Path, chemin: str, contenu: bytes) -> None:
    f = dest / f"{chemin}.xml"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(contenu)


def extraire_echantillon(
    config: dict, mois: str, debut: str, brut: Path | None = None, dest: Path | None = None
) -> list[str]:
    """Copie dans `data/sample/jorf/` les fichiers des textes publiés dans le mois.

    JORF : versions, structures, sections et articles des textes retenus publiés dans le
    mois. LEGI : versions d'articles consolidés liées à un texte signé dans le mois, et
    les versions qui les précèdent si elles figurent dans les archives présentes.
    Les archives sont appliquées dans l'ordre ; seule la dernière version d'un fichier
    est gardée, et les documents supprimés sont retirés.
    """
    brut = brut or RACINE / config["dossier_brut"]
    dest = dest or RACINE / config["dossier_echantillon"]
    periode = Periode(config["natures"], debut, mois)
    resume = []
    for fonds in ("JORF", "LEGI"):
        if (dest / fonds).exists():
            shutil.rmtree(dest / fonds)
    # JORF
    retenus: dict[str, bytes | None] = {}
    for _, chemin, contenu in iter_sources(sources(brut, "JORF")):
        cat = categorie(chemin)
        if cat is None:
            continue
        if contenu is None:
            retenus.pop(chemin, None)
            continue
        nature, date_publi = meta_jorf(cat, contenu)
        if periode.garde(nature, date_publi):
            retenus[chemin] = contenu
        else:
            retenus.pop(chemin, None)
    for chemin, contenu in retenus.items():
        _ecrire_fichier(dest / "JORF", chemin, contenu)
    comptes = {}
    for chemin in retenus:
        comptes[categorie(chemin)] = comptes.get(categorie(chemin), 0) + 1
    resume.append("JORF : " + ", ".join(f"{k} {v}" for k, v in sorted(comptes.items())))

    # LEGI : versions liées aux textes JORF retenus ci-dessus
    cids = {identifiant(c) for c in retenus if categorie(c) == "texte"}
    types = set(config["liens_modification"])
    motifs = {t.encode() for t in types}
    cids_b = {c.encode() for c in cids}
    apres: dict[str, bytes] = {}
    precedentes: set[str] = set()
    for _, chemin, contenu in iter_sources(sources(brut, "LEGI")):
        if "/article/" not in chemin:
            continue
        if contenu is None:
            apres.pop(chemin, None)
            continue
        if candidat_legi(contenu, cids_b, motifs):
            a = parser_article_legi(contenu)
            if liens_retenus(a, cids, types):
                apres[chemin] = contenu
                precedentes.add(version_precedente(a))
                continue
        apres.pop(chemin, None)
    precedentes -= {None} | {identifiant(c) for c in apres}
    avant: dict[str, bytes] = {}
    if precedentes:
        for _, chemin, contenu in iter_sources(sources(brut, "LEGI")):
            if contenu is None:
                avant.pop(chemin, None)
            elif "/article/" in chemin and identifiant(chemin) in precedentes:
                avant[chemin] = contenu
    for chemin, contenu in {**avant, **apres}.items():
        _ecrire_fichier(dest / "LEGI", chemin, contenu)
    trouvees = {identifiant(c) for c in avant}
    resume.append(
        f"LEGI : {len(apres)} versions liées aux textes du mois, {len(trouvees)} versions "
        f"précédentes sur {len(precedentes)} trouvées dans les archives présentes"
    )
    return resume
