"""Échantillon d'un mois et conversion en Parquet des données du Sénat.

Une « source » reproduit l'arborescence brute :
    <source>/dosleg.zip ou dosleg.sql   dump Dosleg (complet ou réduit)
    <source>/ameli.zip ou ameli.sql     dump Ameli (complet ou réduit)
    <source>/akn/*.akn.xml              textes Akoma Ntoso

Sorties (`data/interim/senat/` ou `data/interim/senat/echantillon/`) :
    dosleg/<table>.parquet, ameli/<table>.parquet  une table Parquet par table SQL, sans
        filtre de période (le filtrage sur la période se fait à la normalisation) ;
    akn/textes.parquet, akn/articles.parquet       voir `src/collect/akn.py`.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from src.collect import akn, an, pgdump

RACINE = Path(__file__).resolve().parents[2]

SCHEMA_TEXTES_AKN = pa.schema(
    [
        ("fichier", pa.string()),
        ("type_document", pa.string()),
        ("nature", pa.string()),
        ("uri_oeuvre", pa.string()),
        ("nor", pa.string()),
        ("uri_expression", pa.string()),
        ("date_presentation", pa.string()),
        ("date_version", pa.string()),
        ("evenement_version", pa.string()),
        ("intitule_court", pa.string()),
        ("signet_dossier", pa.string()),
        ("url_dossier_senat", pa.string()),
        ("url_dossier_an", pa.string()),
        ("auteurs", pa.list_(pa.string())),
        ("titre", pa.string()),
        (
            "etapes",
            pa.list_(
                pa.struct(
                    [
                        ("date", pa.string()),
                        ("resultat", pa.string()),
                        ("par", pa.string()),
                        ("lecture", pa.string()),
                        ("href", pa.string()),
                    ]
                )
            ),
        ),
        ("nb_articles", pa.int64()),
    ]
)

SCHEMA_ARTICLES_AKN = pa.schema(
    [
        ("fichier", pa.string()),
        ("nor", pa.string()),
        ("ordre", pa.int64()),
        ("eid", pa.string()),
        ("guid", pa.string()),
        ("numero", pa.string()),
        ("intitule", pa.string()),
        ("mention", pa.string()),
        ("divisions", pa.string()),
        ("nb_alineas", pa.int64()),
        ("texte", pa.string()),
    ]
)


def _dump(source: Path, nom: str) -> Path | None:
    for ext in (".zip", ".sql"):
        if (source / f"{nom}{ext}").exists():
            return source / f"{nom}{ext}"
    return None


# --------------------------------------------------------------------------------------
# Parquet
# --------------------------------------------------------------------------------------


def parser_akn(dossier: Path, sortie: Path) -> tuple[int, int, list[str]]:
    sortie.mkdir(parents=True, exist_ok=True)
    textes, articles, erreurs = [], [], []
    for f in sorted(dossier.glob("*.akn.xml")):
        try:
            t, a = akn.parser_fichier(f)
        except Exception as e:  # fichier mal formé : on le signale sans arrêter le lot
            erreurs.append(f"{f.name} : {e}")
            continue
        textes.append(t)
        articles.extend(a)
    pq.write_table(pa.Table.from_pylist(textes, SCHEMA_TEXTES_AKN), sortie / "textes.parquet")
    pq.write_table(pa.Table.from_pylist(articles, SCHEMA_ARTICLES_AKN), sortie / "articles.parquet")
    return len(textes), len(articles), erreurs


def parser_vers(source: Path, sortie: Path) -> list[str]:
    resume = []
    for nom in ("dosleg", "ameli"):
        dump = _dump(source, nom)
        if dump is None:
            resume.append(f"{nom} : absent de {source}")
            continue
        comptes = pgdump.vers_parquet(dump, sortie / nom)
        gros = sorted(comptes.items(), key=lambda kv: -kv[1])[:4]
        resume.append(
            f"{nom} : {len(comptes)} tables, {sum(comptes.values())} lignes "
            f"(dont {', '.join(f'{k} {v}' for k, v in gros)})"
        )
    if (source / "akn").is_dir():
        n_t, n_a, erreurs = parser_akn(source / "akn", sortie / "akn")
        resume.append(f"akn : {n_t} textes, {n_a} articles, {len(erreurs)} fichiers en erreur")
        resume += [f"  erreur {e}" for e in erreurs[:5]]
    return resume


def parser(config: dict, source: str) -> list[str]:
    if source == "echantillon":
        base = RACINE / config["dossier_echantillon"]
        sortie = RACINE / config["dossier_interim"] / "echantillon"
    else:
        base = RACINE / config["dossier_brut"]
        sortie = RACINE / config["dossier_interim"]
    return parser_vers(base, sortie)


# --------------------------------------------------------------------------------------
# Échantillon d'un mois
# --------------------------------------------------------------------------------------


def _dans_mois(valeur: str | None, mois: str) -> bool:
    return bool(valeur) and valeur[:7] == mois


def filtres_ameli(source: Path, mois: str) -> tuple[dict, set[str]]:
    """Amendements déposés dans le mois, et ce qui s'y rattache (textes, subdivisions…)."""
    t = pgdump.lire_tables(source, ["amd", "txt_ameli"])
    amd = {a["id"] for a in t["amd"] if _dans_mois(a["datdep"], mois)}
    txt = {a["txtid"] for a in t["amd"] if a["id"] in amd}
    signets = {x["doslegsignet"] for x in t["txt_ameli"] if x["id"] in txt and x["doslegsignet"]}
    garder = {
        "amd": lambda r: r["id"] in amd,
        "amdsen": lambda r: r["amdid"] in amd,
        "txt_ameli": lambda r: r["id"] in txt,
        "sub": lambda r: r["txtid"] in txt,
        "intora": lambda r: r["txtid"] in txt,
        "sai": lambda r: r["txtid"] in txt,
    }
    return garder, signets


def filtres_dosleg(source: Path, mois: str, signets: set[str]) -> tuple[dict, set[str]]:
    """Dossiers ayant un texte daté du mois, une loi promulguée dans le mois ou un
    amendement de l'échantillon Ameli ; on garde tout le dossier (lectures, textes,
    rapports) pour que les jointures restent complètes. Scrutins : ceux du mois."""
    t = pgdump.lire_tables(
        source, ["loi", "lecture", "lecass", "texte", "lecassrap", "scr", "evtsea"]
    )
    lec_de_lecass = {r["lecassidt"]: r["lecidt"] for r in t["lecass"]}
    loi_de_lec = {r["lecidt"]: r["loicod"] for r in t["lecture"]}
    lois = {r["loicod"] for r in t["loi"] if _dans_mois(r["date_loi"], mois)}
    lois |= {r["loicod"] for r in t["loi"] if (r["signet"] or "").strip() in signets}
    for r in t["texte"]:
        if _dans_mois(r["txtoritxtdat"], mois):
            loi = loi_de_lec.get(lec_de_lecass.get(r["lecassidt"]))
            if loi:
                lois.add(loi)
    lectures = {r["lecidt"] for r in t["lecture"] if r["loicod"] in lois}
    lecass = {r["lecassidt"] for r in t["lecass"] if r["lecidt"] in lectures}
    textes = {r["texcod"] for r in t["texte"] if r["lecassidt"] in lecass}
    raps = {r["rapcod"] for r in t["lecassrap"] if r["lecassidt"] in lecass}
    scrutins = {(r["sesann"], r["scrnum"]) for r in t["scr"] if _dans_mois(r["scrdat"], mois)}
    evts = {r["evtseacle"] for r in t["evtsea"] if r["loicod"] in lois}
    # Textes du Sénat datés du mois : leur fichier Akoma Ntoso fera partie de l'échantillon
    akn_noms = {
        f"{r['texurl'].removesuffix('.html')}.akn.xml"
        for r in t["texte"]
        if r["texcod"] in textes
        and _dans_mois(r["txtoritxtdat"], mois)
        and r["texurl"]
        and not r["texurl"].startswith("http")
    }
    garder = {
        "loi": lambda r: r["loicod"] in lois,
        "loithe": lambda r: r["loicod"] in lois,
        "lecture": lambda r: r["lecidt"] in lectures,
        "lecass": lambda r: r["lecassidt"] in lecass,
        "date_seance": lambda r: r["lecidt"] in lectures,
        "doc": lambda r: r["lecidt"] in lectures,
        "aud": lambda r: r["lecassidt"] in lecass,
        "texte": lambda r: r["texcod"] in textes,
        "lecassrap": lambda r: r["lecassidt"] in lecass,
        "rap": lambda r: r["rapcod"] in raps,
        "raporg": lambda r: r["rapcod"] in raps,
        "rapthe": lambda r: r["rapcod"] in raps,
        "docatt": lambda r: r["rapcod"] in raps,
        "lnkrap": lambda r: r["rapcodper"] in raps or r["rapcodenf"] in raps,
        "ecr": lambda r: r["texcod"] in textes or r["rapcod"] in raps,
        "evtsea": lambda r: r["evtseacle"] in evts,
        "docsea": lambda r: r["evtseacle"] in evts,
        "scr": lambda r: (r["sesann"], r["scrnum"]) in scrutins,
        "votsen": lambda r: (r["sesann"], r["scrnum"]) in scrutins,
        "amescr": lambda r: (r["sesann"], r["scrnum"]) in scrutins,
        "corscr": lambda r: (r["sesann"], r["scrnum"]) in scrutins,
        "texte_ancien": lambda r: False,  # textes antérieurs à 2000 environ
    }
    return garder, akn_noms


def extraire_echantillon(
    config: dict,
    mois: str,
    session=None,
    brut: Path | None = None,
    dest: Path | None = None,
) -> list[str]:
    """Écrit dans `data/sample/senat/` les dumps réduits et les textes Akoma Ntoso du mois.

    Les dumps complets doivent être présents dans `data/raw/senat/`. Les textes Akoma
    Ntoso sont copiés depuis `data/raw/senat/akn/` s'ils y sont, téléchargés sinon.
    """
    from src.collect import senat

    brut = brut or RACINE / config["dossier_brut"]
    dest = dest or RACINE / config["dossier_echantillon"]
    resume = []

    garder_a, signets = filtres_ameli(_dump(brut, "ameli"), mois)
    comptes_a = pgdump.ecrire_dump_reduit(_dump(brut, "ameli"), dest / "ameli.sql", garder_a)
    resume.append(
        f"ameli : {comptes_a.get('amd', 0)} amendements, {comptes_a.get('txt_ameli', 0)} textes"
    )

    garder_d, akn_noms = filtres_dosleg(_dump(brut, "dosleg"), mois, signets)
    comptes_d = pgdump.ecrire_dump_reduit(_dump(brut, "dosleg"), dest / "dosleg.sql", garder_d)
    resume.append(
        f"dosleg : {comptes_d.get('loi', 0)} dossiers, {comptes_d.get('texte', 0)} textes, "
        f"{comptes_d.get('scr', 0)} scrutins"
    )

    # Textes Akoma Ntoso : copie depuis le brut ou téléchargement ciblé
    (dest / "akn").mkdir(parents=True, exist_ok=True)
    listes = brut / "akn_listes"
    manifeste: dict = {}
    if not any(listes.glob("*.xml")):
        session = session or senat._session()
        senat.telecharger_listes(config, manifeste, session)
    disponibles = set(senat.entrees_listes(listes))
    voulus = akn_noms & disponibles
    copies = 0
    for nom in sorted(voulus):
        if (brut / "akn" / nom).exists():
            shutil.copyfile(brut / "akn" / nom, dest / "akn" / nom)
            copies += 1
    manquants = {n for n in voulus if not (dest / "akn" / n).exists()}
    if manquants:
        session = session or senat._session()
        senat.telecharger_akn(config, manifeste, session, manquants, dest / "akn")
    obtenus = sum(1 for n in voulus if (dest / "akn" / n).exists())
    resume.append(
        f"akn : {len(akn_noms)} textes du Sénat datés du mois, {len(voulus)} publiés en "
        f"Akoma Ntoso, {obtenus} dans l'échantillon ({copies} copiés depuis le brut)"
    )
    an.log.info("echantillon senat %s : %s", mois, " ; ".join(resume))
    return resume
