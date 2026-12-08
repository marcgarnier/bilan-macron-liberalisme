"""Échantillonnage et parseurs des données ouvertes de l'Assemblée nationale.

Les archives contiennent un fichier JSON par objet (dossier, document, amendement,
scrutin). Une « source » est soit une archive ZIP (`data/raw/an/<leg>/<jeu>.zip`), soit un
dossier qui reproduit son arborescence (`data/sample/an/<leg>/<jeu>/json/...`).

Tables produites dans `data/interim/an/` (ou `data/interim/an/echantillon/`) :
    dossiers, actes, textes, amendements, scrutins, scrutins_groupes (Parquet).
"""

from __future__ import annotations

import html
import json
import re
import zipfile
from collections.abc import Iterator
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

RACINE = Path(__file__).resolve().parents[2]
TAILLE_LOT = 20_000

# --------------------------------------------------------------------------------------
# Utilitaires de lecture
# --------------------------------------------------------------------------------------


def val(x):
    """Valeur scalaire, ou None pour les éléments XML vides (`{"@xsi:nil": "true"}`)."""
    if x is None or isinstance(x, dict | list):
        return None
    return x


def liste(x) -> list:
    """Normalise un élément répété : l'export JSON met un objet seul ou une liste."""
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


def get(d, *chemin):
    """Accès imbriqué tolérant : renvoie None dès qu'un maillon manque ou est nil."""
    for cle in chemin:
        if not isinstance(d, dict):
            return None
        d = d.get(cle)
    return d


def booleen(x) -> bool | None:
    x = val(x)
    return None if x is None else x == "true"


def entier(x) -> int | None:
    x = val(x)
    try:
        return int(x) if x is not None else None
    except ValueError:
        return None


def jour(x) -> str | None:
    """Date ISO (AAAA-MM-JJ) à partir des formats de l'AN (avec heure ou fuseau)."""
    x = val(x)
    return x[:10] if x else None


_BALISE = re.compile(r"<[^>]+>")
_BLOC = re.compile(r"</?(p|br|div|li|tr|h\d)\b[^>]*>", re.I)


def html_en_texte(x) -> str | None:
    """Texte brut d'un fragment HTML (dispositif, exposé sommaire)."""
    x = val(x)
    if x is None:
        return None
    x = _BLOC.sub("\n", x)
    x = html.unescape(_BALISE.sub("", x)).replace("\xa0", " ")
    lignes = (re.sub(r"[ \t]+", " ", ligne).strip() for ligne in x.splitlines())
    return "\n".join(ligne for ligne in lignes if ligne) or None


def iter_json(source: Path, prefixe: str = "") -> Iterator[tuple[str, dict]]:
    """Itère (chemin interne, objet JSON) sur une archive ZIP ou un dossier équivalent.

    Accepte l'arborescence officielle (`json/...`) comme celle du miroir Tricoteuses
    (`amendements_xv_opendata/...`).
    """
    if source.suffix == ".zip":
        with zipfile.ZipFile(source) as z:
            for nom in sorted(z.namelist()):
                if nom.startswith(prefixe) and nom.endswith(".json"):
                    yield nom, json.loads(z.read(nom))
    else:
        for chemin in sorted(source.rglob("*.json")):
            nom = chemin.relative_to(source).as_posix()
            if nom.startswith(prefixe):
                yield nom, json.loads(chemin.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------------------
# Dossiers législatifs et actes
# --------------------------------------------------------------------------------------


def iter_actes(noeud, parent: str | None = None, profondeur: int = 0):
    """Parcourt récursivement l'arbre des actes législatifs d'un dossier."""
    for acte in liste(get(noeud, "acteLegislatif")):
        yield acte, parent, profondeur
        yield from iter_actes(acte.get("actesLegislatifs"), acte.get("uid"), profondeur + 1)


def parser_dossier(obj: dict) -> tuple[dict, list[dict]]:
    d = obj["dossierParlementaire"]
    uid = d["uid"]
    actes = []
    for a, parent, prof in iter_actes(d.get("actesLegislatifs")):
        jo = a.get("infoJO") if isinstance(a.get("infoJO"), dict) else {}
        actes.append(
            {
                "dossier_uid": uid,
                "uid": a.get("uid"),
                "parent_uid": parent,
                "profondeur": prof,
                "code_acte": val(a.get("codeActe")),
                "type_acte": a.get("@xsi:type"),
                "libelle": val(get(a, "libelleActe", "nomCanonique")),
                "organe_ref": val(a.get("organeRef")),
                "date_acte": jour(a.get("dateActe")),
                "texte_associe": val(a.get("texteAssocie")),
                "texte_adopte": val(a.get("texteAdopte")),
                "decision": val(get(a, "decision", "libelle"))
                or val(get(a, "statutConclusion", "libelle")),
                "vote_refs": [v for v in liste(get(a, "voteRefs", "voteRef")) if val(v)],
                "code_loi": val(a.get("codeLoi")),
                "titre_loi": val(a.get("titreLoi")),
                "date_jo": jour(jo.get("dateJO")),
                "nor": val(jo.get("referenceNOR")),
                "url_legifrance": val(jo.get("urlLegifrance")),
            }
        )

    def premier(code_suffixe: str) -> dict | None:
        candidats = [a for a in actes if (a["code_acte"] or "").endswith(code_suffixe)]
        candidats.sort(key=lambda a: a["date_acte"] or "9999")
        return candidats[0] if candidats else None

    depot = premier("-DEPOT")
    prom = premier("PROM-PUB")
    initiateur = d.get("initiateur") or {}
    dossier = {
        "uid": uid,
        "legislature": entier(d.get("legislature")),
        "type_dossier": d.get("@xsi:type"),
        "procedure_code": val(get(d, "procedureParlementaire", "code")),
        "procedure_libelle": val(get(d, "procedureParlementaire", "libelle")),
        "titre": val(get(d, "titreDossier", "titre")),
        "titre_chemin": val(get(d, "titreDossier", "titreChemin")),
        "url_senat": val(get(d, "titreDossier", "senatChemin")),
        "initiateur_acteurs": [
            val(a.get("acteurRef")) for a in liste(get(initiateur, "acteurs", "acteur"))
        ],
        "initiateur_organes": [
            val(o) for o in liste(get(initiateur, "organes", "organe", "organeRef")) if val(o)
        ],
        "date_depot": depot["date_acte"] if depot else None,
        "texte_initial": depot["texte_associe"] if depot else None,
        "procedure_acceleree": any(a["type_acte"] == "ProcedureAccelere_Type" for a in actes),
        "date_promulgation": prom["date_acte"] if prom else None,
        "code_loi": prom["code_loi"] if prom else None,
        "titre_loi": prom["titre_loi"] if prom else None,
        "date_jo": prom["date_jo"] if prom else None,
        "nor": prom["nor"] if prom else None,
        "url_legifrance": prom["url_legifrance"] if prom else None,
        "nb_actes": len(actes),
    }
    return dossier, actes


# --------------------------------------------------------------------------------------
# Documents (textes)
# --------------------------------------------------------------------------------------


def parser_document(obj: dict) -> dict:
    d = obj["document"]
    cl = d.get("classification") or {}
    chrono = get(d, "cycleDeVie", "chrono") or {}
    auteurs = liste(get(d, "auteurs", "auteur"))
    return {
        "uid": d["uid"],
        "legislature": entier(d.get("legislature")),
        "type_document": d.get("@xsi:type"),
        "type_code": val(get(cl, "type", "code")),
        "type_libelle": val(get(cl, "type", "libelle")),
        "sous_type_code": val(get(cl, "sousType", "code")),
        "sous_type_libelle": val(get(cl, "sousType", "libelle")),
        "statut_adoption": val(cl.get("statutAdoption")),
        "denomination": val(d.get("denominationStructurelle")),
        "provenance": val(d.get("provenance")),
        "titre": val(get(d, "titres", "titrePrincipal")),
        "titre_court": val(get(d, "titres", "titrePrincipalCourt")),
        "dossier_ref": val(d.get("dossierRef")),
        "date_creation": jour(chrono.get("dateCreation")),
        "date_depot": jour(chrono.get("dateDepot")),
        "date_publication": jour(chrono.get("datePublication")),
        "num_notice": val(get(d, "notice", "numNotice")),
        "formule": val(get(d, "notice", "formule")),
        "adoption_conforme": booleen(get(d, "notice", "adoptionConforme")),
        "auteurs_acteurs": [x for a in auteurs if (x := val(get(a, "acteur", "acteurRef")))],
        "auteurs_organes": [x for a in auteurs if (x := val(get(a, "organe", "organeRef")))],
        "organe_referent": val(get(d, "organesReferents", "organeRef")),
    }


# --------------------------------------------------------------------------------------
# Amendements
# --------------------------------------------------------------------------------------


def parser_amendement(obj: dict, chemin: str = "") -> dict:
    a = obj.get("amendement", obj)  # le miroir Tricoteuses retire l'enveloppe
    ident = a.get("identification") or {}
    auteur = get(a, "signataires", "auteur") or {}
    division = get(a, "pointeurFragmentTexte", "division") or {}
    alinea = get(a, "pointeurFragmentTexte", "amendementStandard", "alinea") or {}
    contenu = get(a, "corps", "contenuAuteur") or {}
    cycle = a.get("cycleDeVie") or {}
    etat = get(cycle, "etatDesTraitements", "etat") or {}
    sous_etat = get(cycle, "etatDesTraitements", "sousEtat") or {}
    # Le chemin interne de l'archive officielle donne le dossier :
    # json/<dossier>/<texte>/<amdt>.json ; l'AN range dans json/incorrect_data/ les
    # amendements qu'elle n'a pas pu rattacher. Le miroir Tricoteuses n'a pas le niveau
    # dossier : `parser_vers` le retrouve alors par le texte amendé.
    parties = chemin.split("/")
    dossier_ref = next((x for x in parties[:-1] if x.startswith("DLR")), None)
    type_auteur = val(auteur.get("typeAuteur"))
    return {
        "uid": a["uid"],
        "legislature": entier(a.get("legislature")),
        "numero_long": val(ident.get("numeroLong")),
        "numero_ordre_depot": entier(ident.get("numeroOrdreDepot")),
        "numero_rect": entier(ident.get("numeroRect")),
        "organe_examen": val(ident.get("prefixeOrganeExamen")),
        "examen_ref": val(a.get("examenRef")),
        "texte_ref": val(a.get("texteLegislatifRef")),
        "dossier_ref": dossier_ref,
        "rattachement_incorrect": "incorrect_data" in parties,
        "parent_ref": val(a.get("amendementParentRef")),
        "type_auteur": type_auteur,
        "est_gouvernement": type_auteur == "Gouvernement",
        "auteur_acteur_ref": val(auteur.get("acteurRef")),
        "auteur_gouvernement_ref": val(auteur.get("gouvernementRef")),
        "auteur_groupe_ref": val(auteur.get("groupePolitiqueRef")),
        "auteur_organe_ref": val(auteur.get("auteurRapporteurOrganeRef")),
        "cosignataires": [
            v for v in liste(get(a, "signataires", "cosignataires", "acteurRef")) if val(v)
        ],
        "signataires_libelle": html_en_texte(get(a, "signataires", "libelle")),
        "division_titre": val(division.get("titre")),
        "division_type": val(division.get("type")),
        "article_designation": val(division.get("articleDesignation")),
        "article_designation_courte": val(division.get("articleDesignationCourte")),
        "avant_a_apres": val(division.get("avant_A_Apres")),
        "article_additionnel": booleen(division.get("articleAdditionnel")),
        "chapitre_additionnel": booleen(division.get("chapitreAdditionnel")),
        "alinea": val(alinea.get("alineaDesignation")),
        "dispositif": html_en_texte(contenu.get("dispositif")),
        "expose_sommaire": html_en_texte(contenu.get("exposeSommaire")),
        "date_depot": jour(cycle.get("dateDepot")),
        "date_publication": jour(cycle.get("datePublication")),
        "date_sort": jour(cycle.get("dateSort")),
        "sort": val(cycle.get("sort")),
        "etat_code": val(etat.get("code")),
        "etat_libelle": val(etat.get("libelle")),
        "sous_etat_code": val(sous_etat.get("code")),
        "sous_etat_libelle": val(sous_etat.get("libelle")),
        "soumis_article_40": booleen(cycle.get("soumisArticle40")),
        "article_99": booleen(a.get("article99")),
        "seance_discussion_ref": val(a.get("seanceDiscussionRef")),
        "discussion_commune": val(get(a, "discussionCommune", "idDiscussion")),
        "discussion_identique": val(get(a, "discussionIdentique", "idDiscussion")),
        "loi_reference_code": val(get(a, "loiReference", "codeLoi")),
        "loi_reference_division": val(get(a, "loiReference", "divisionCodeLoi")),
    }


# --------------------------------------------------------------------------------------
# Scrutins
# --------------------------------------------------------------------------------------


def parser_scrutin(obj: dict) -> tuple[dict, list[dict]]:
    s = obj["scrutin"]
    synth = s.get("syntheseVote") or {}
    dec = synth.get("decompte") or {}
    scrutin = {
        "uid": s["uid"],
        "numero": entier(s.get("numero")),
        "legislature": entier(s.get("legislature")),
        "organe_ref": val(s.get("organeRef")),
        "seance_ref": val(s.get("seanceRef")),
        "date_scrutin": jour(s.get("dateScrutin")),
        "type_vote_code": val(get(s, "typeVote", "codeTypeVote")),
        "type_vote_libelle": val(get(s, "typeVote", "libelleTypeVote")),
        "type_majorite": val(get(s, "typeVote", "typeMajorite")),
        "sort_code": val(get(s, "sort", "code")),
        "titre": val(s.get("titre")),
        "objet": val(get(s, "objet", "libelle")),
        "demandeur": val(get(s, "demandeur", "texte")),
        "mode_publication": val(s.get("modePublicationDesVotes")),
        "votants": entier(synth.get("nombreVotants")),
        "exprimes": entier(synth.get("suffragesExprimes")),
        "requis": entier(synth.get("nbrSuffragesRequis")),
        "pour": entier(dec.get("pour")),
        "contre": entier(dec.get("contre")),
        "abstentions": entier(dec.get("abstentions")),
        "non_votants": entier(dec.get("nonVotants")),
        "non_votants_volontaires": entier(dec.get("nonVotantsVolontaires")),
    }
    groupes = []
    for g in liste(get(s, "ventilationVotes", "organe", "groupes", "groupe")):
        voix = get(g, "vote", "decompteVoix") or {}
        groupes.append(
            {
                "scrutin_uid": s["uid"],
                "groupe_ref": val(g.get("organeRef")),
                "membres": entier(g.get("nombreMembresGroupe")),
                "position_majoritaire": val(get(g, "vote", "positionMajoritaire")),
                "pour": entier(voix.get("pour")),
                "contre": entier(voix.get("contre")),
                "abstentions": entier(voix.get("abstentions")),
                "non_votants": entier(voix.get("nonVotants")),
                "non_votants_volontaires": entier(voix.get("nonVotantsVolontaires")),
            }
        )
    return scrutin, groupes


# --------------------------------------------------------------------------------------
# Schémas Parquet (explicites : colonnes stables même quand un lot n'a que des nulls)
# --------------------------------------------------------------------------------------

TS, TI, TB, TL = pa.string(), pa.int64(), pa.bool_(), pa.list_(pa.string())


def _schema(types: dict) -> pa.Schema:
    return pa.schema(list(types.items()) + [("fichier_legislature", TI)])


SCHEMAS = {
    "dossiers": _schema(
        {
            "uid": TS, "legislature": TI, "type_dossier": TS, "procedure_code": TS,
            "procedure_libelle": TS, "titre": TS, "titre_chemin": TS, "url_senat": TS,
            "initiateur_acteurs": TL, "initiateur_organes": TL, "date_depot": TS,
            "texte_initial": TS, "procedure_acceleree": TB, "date_promulgation": TS,
            "code_loi": TS, "titre_loi": TS, "date_jo": TS, "nor": TS, "url_legifrance": TS,
            "nb_actes": TI,
        }
    ),
    "actes": _schema(
        {
            "dossier_uid": TS, "uid": TS, "parent_uid": TS, "profondeur": TI, "code_acte": TS,
            "type_acte": TS, "libelle": TS, "organe_ref": TS, "date_acte": TS,
            "texte_associe": TS, "texte_adopte": TS, "decision": TS, "vote_refs": TL,
            "code_loi": TS, "titre_loi": TS, "date_jo": TS, "nor": TS, "url_legifrance": TS,
        }
    ),
    "textes": _schema(
        {
            "uid": TS, "legislature": TI, "type_document": TS, "type_code": TS,
            "type_libelle": TS, "sous_type_code": TS, "sous_type_libelle": TS,
            "statut_adoption": TS, "denomination": TS, "provenance": TS, "titre": TS,
            "titre_court": TS, "dossier_ref": TS, "date_creation": TS, "date_depot": TS,
            "date_publication": TS, "num_notice": TS, "formule": TS, "adoption_conforme": TB,
            "auteurs_acteurs": TL, "auteurs_organes": TL, "organe_referent": TS,
        }
    ),
    "amendements": _schema(
        {
            "uid": TS, "legislature": TI, "numero_long": TS, "numero_ordre_depot": TI,
            "numero_rect": TI, "organe_examen": TS, "examen_ref": TS, "texte_ref": TS,
            "dossier_ref": TS, "rattachement_incorrect": TB, "parent_ref": TS,
            "type_auteur": TS, "est_gouvernement": TB,
            "auteur_acteur_ref": TS, "auteur_gouvernement_ref": TS, "auteur_groupe_ref": TS,
            "auteur_organe_ref": TS, "cosignataires": TL, "signataires_libelle": TS,
            "division_titre": TS, "division_type": TS, "article_designation": TS,
            "article_designation_courte": TS, "avant_a_apres": TS, "article_additionnel": TB,
            "chapitre_additionnel": TB, "alinea": TS, "dispositif": TS, "expose_sommaire": TS,
            "date_depot": TS, "date_publication": TS, "date_sort": TS, "sort": TS,
            "etat_code": TS, "etat_libelle": TS, "sous_etat_code": TS, "sous_etat_libelle": TS,
            "soumis_article_40": TB, "article_99": TB, "seance_discussion_ref": TS,
            "discussion_commune": TS, "discussion_identique": TS, "loi_reference_code": TS,
            "loi_reference_division": TS,
        }
    ),
    "scrutins": _schema(
        {
            "uid": TS, "numero": TI, "legislature": TI, "organe_ref": TS, "seance_ref": TS,
            "date_scrutin": TS, "type_vote_code": TS, "type_vote_libelle": TS,
            "type_majorite": TS, "sort_code": TS, "titre": TS, "objet": TS, "demandeur": TS,
            "mode_publication": TS, "votants": TI, "exprimes": TI, "requis": TI, "pour": TI,
            "contre": TI, "abstentions": TI, "non_votants": TI, "non_votants_volontaires": TI,
        }
    ),
    "scrutins_groupes": _schema(
        {
            "scrutin_uid": TS, "groupe_ref": TS, "membres": TI, "position_majoritaire": TS,
            "pour": TI, "contre": TI, "abstentions": TI, "non_votants": TI,
            "non_votants_volontaires": TI,
        }
    ),
}  # fmt: skip


class Ecrivain:
    """Écrit une table Parquet par lots, pour ne pas tenir 500 000 amendements en mémoire."""

    def __init__(self, chemin: Path, schema: pa.Schema):
        chemin.parent.mkdir(parents=True, exist_ok=True)
        self.chemin, self.schema, self.lot, self.n = chemin, schema, [], 0
        self._w = pq.ParquetWriter(chemin, schema, compression="zstd")

    def ajouter(self, ligne: dict) -> None:
        self.lot.append(ligne)
        if len(self.lot) >= TAILLE_LOT:
            self.vider()

    def vider(self) -> None:
        if self.lot:
            self._w.write_table(pa.Table.from_pylist(self.lot, schema=self.schema))
            self.n += len(self.lot)
            self.lot = []

    def fermer(self) -> int:
        self.vider()
        self._w.close()
        return self.n


# --------------------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------------------


def _source(base: Path, leg: int, jeu: str) -> Path | None:
    for candidat in (base / str(leg) / f"{jeu}.zip", base / str(leg) / jeu):
        if candidat.exists():
            return candidat
    return None


def parser(config: dict, source: str, legislatures: list[int]) -> list[str]:
    """Parse toutes les sources disponibles et écrit les tables Parquet.

    Les fichiers « dossiers » d'une législature contiennent aussi des dossiers et
    documents d'autres législatures (textes repris, navettes). Un même uid peut donc
    apparaître dans plusieurs fichiers : on garde la version du fichier le plus récent.
    """
    if source == "echantillon":
        base, sortie = RACINE / config["dossier_echantillon"], RACINE / config["dossier_interim"]
        sortie = sortie / "echantillon"
    else:
        base, sortie = RACINE / config["dossier_brut"], RACINE / config["dossier_interim"]
    return parser_vers(base, sortie, sorted(legislatures))


def parser_vers(base: Path, sortie: Path, legislatures: list[int]) -> list[str]:
    resume = []
    dossiers: dict[str, dict] = {}
    actes: dict[str, list[dict]] = {}
    textes: dict[str, dict] = {}
    for leg in legislatures:  # ordre croissant : la dernière version l'emporte
        src = _source(base, leg, "dossiers")
        if src is None:
            continue
        for nom, obj in iter_json(src):
            if "/dossierParlementaire/" in nom:
                d, a = parser_dossier(obj)
                dossiers[d["uid"]] = {**d, "fichier_legislature": leg}
                actes[d["uid"]] = [{**x, "fichier_legislature": leg} for x in a]
            elif "/document/" in nom:
                t = parser_document(obj)
                textes[t["uid"]] = {**t, "fichier_legislature": leg}
    for nom, lignes in (
        ("dossiers", list(dossiers.values())),
        ("actes", [x for a in actes.values() for x in a]),
        ("textes", list(textes.values())),
    ):
        if lignes:
            e = Ecrivain(sortie / f"{nom}.parquet", SCHEMAS[nom])
            for ligne in lignes:
                e.ajouter(ligne)
            resume.append(f"{nom:<17} {e.fermer():>8} lignes")

    dossier_du_texte = {t["uid"]: t["dossier_ref"] for t in textes.values()}
    ecrivains = {}

    def ecrivain(nom: str) -> Ecrivain:
        if nom not in ecrivains:
            ecrivains[nom] = Ecrivain(sortie / f"{nom}.parquet", SCHEMAS[nom])
        return ecrivains[nom]

    for leg in legislatures:
        src = _source(base, leg, "amendements")
        if src is not None:
            for nom, obj in iter_json(src):
                a = parser_amendement(obj, nom)
                if a["dossier_ref"] is None and not a["rattachement_incorrect"]:
                    a["dossier_ref"] = dossier_du_texte.get(a["texte_ref"])
                ecrivain("amendements").ajouter({**a, "fichier_legislature": leg})
        src = _source(base, leg, "scrutins")
        if src is not None:
            for _, obj in iter_json(src):
                s, groupes = parser_scrutin(obj)
                ecrivain("scrutins").ajouter({**s, "fichier_legislature": leg})
                for g in groupes:
                    ecrivain("scrutins_groupes").ajouter({**g, "fichier_legislature": leg})
    for nom, e in ecrivains.items():
        resume.append(f"{nom:<17} {e.fermer():>8} lignes")
    affiche = sortie.relative_to(RACINE) if sortie.is_relative_to(RACINE) else sortie
    resume.append(f"sortie : {affiche}")
    return resume


# --------------------------------------------------------------------------------------
# Échantillon d'un mois
# --------------------------------------------------------------------------------------


def _copier(z: zipfile.ZipFile, nom: str, dest: Path) -> None:
    cible = dest / nom
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_bytes(z.read(nom))


def extraire_echantillon(
    config: dict, leg: int, mois: str, brut: Path | None = None, dest: Path | None = None
) -> list[str]:
    """Copie dans `data/sample/an/<leg>/` les objets d'un mois (AAAA-MM).

    - amendements déposés dans le mois ;
    - scrutins tenus dans le mois ;
    - dossiers ayant au moins un acte daté du mois, avec tous leurs documents, plus les
      documents visés par les amendements retenus ;
    - comptes rendus des séances du mois.
    """
    if not re.fullmatch(r"\d{4}-\d{2}", mois):
        raise ValueError("mois attendu au format AAAA-MM")
    brut = brut or RACINE / config["dossier_brut"]
    dest = dest or RACINE / config["dossier_echantillon"] / str(leg)
    resume = []

    textes_vises: set[str] = set()
    with zipfile.ZipFile(brut / str(leg) / "amendements.zip") as z:
        n = 0
        for nom in z.namelist():
            if not nom.endswith(".json"):
                continue
            obj = json.loads(z.read(nom))
            a = obj.get("amendement", obj)
            if (jour(get(a, "cycleDeVie", "dateDepot")) or "").startswith(mois):
                _copier(z, nom, dest / "amendements")
                textes_vises.add(val(a.get("texteLegislatifRef")))
                n += 1
        resume.append(f"amendements      {n:>8}")

    with zipfile.ZipFile(brut / str(leg) / "scrutins.zip") as z:
        n = 0
        for nom in z.namelist():
            if nom.endswith(".json"):
                s = json.loads(z.read(nom))["scrutin"]
                if (val(s.get("dateScrutin")) or "").startswith(mois):
                    _copier(z, nom, dest / "scrutins")
                    n += 1
        resume.append(f"scrutins         {n:>8}")

    with zipfile.ZipFile(brut / str(leg) / "dossiers.zip") as z:
        dossiers_retenus: set[str] = set()
        documents: dict[str, str] = {}
        for nom in z.namelist():
            obj = json.loads(z.read(nom)) if nom.endswith(".json") else None
            if obj is None:
                continue
            if "dossierParlementaire" in obj:
                d = obj["dossierParlementaire"]
                actes = iter_actes(d.get("actesLegislatifs"))
                if any((jour(a.get("dateActe")) or "").startswith(mois) for a, _, _ in actes):
                    dossiers_retenus.add(d["uid"])
                    _copier(z, nom, dest / "dossiers")
            elif "document" in obj:
                documents[nom] = obj["document"]
        nd = 0
        for nom, doc in documents.items():
            if doc["uid"] in textes_vises or val(doc.get("dossierRef")) in dossiers_retenus:
                _copier(z, nom, dest / "dossiers")
                nd += 1
        resume.append(f"dossiers         {len(dossiers_retenus):>8}")
        resume.append(f"documents        {nd:>8}")

    cr = brut / str(leg) / "comptes_rendus.zip"
    if cr.exists():
        with zipfile.ZipFile(cr) as z:
            n = 0
            cle = mois.replace("-", "")
            for nom in z.namelist():
                if nom.endswith(".xml"):
                    tete = z.read(nom)[:600].decode("utf-8", "replace")
                    m = re.search(r"<dateSeance>(\d{6})", tete)
                    if m and m.group(1) == cle:
                        _copier(z, nom, dest / "comptes_rendus")
                        n += 1
            resume.append(f"comptes rendus   {n:>8}")
    resume.append(f"échantillon : {dest}")
    return resume
