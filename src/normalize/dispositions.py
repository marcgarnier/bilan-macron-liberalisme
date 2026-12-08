"""Table des dispositions à coder : `data/processed/dispositions.parquet` (session 04).

Une ligne par disposition (codebook, section 4) :
- couche 1 : articles des textes publiés au JORF (lois, ordonnances, décrets ; version
  « finale ») et articles des projets de loi initiaux déposés au Sénat (Akoma Ntoso,
  version « initiale »), chaque projet étant relié à la loi promulguée ;
- couche 2 : amendements du gouvernement ; amendements discutés en séance (avis du
  gouvernement : Ameli pour le Sénat, comptes rendus pour l'AN, D-012) ;
- couche 3 : autres amendements (le tirage aléatoire se fera sur `alea`).

Les exclusions du codebook sont marquées dans `exclusion` (jamais supprimées) ; les
amendements identiques (même texte, même article visé, même dispositif) sont fusionnés en
gardant tous leurs auteurs. Choix détaillés : DECISIONS D-011.

Usage :
    uv run python -m src.normalize.dispositions --echantillon
    uv run python -m src.normalize.dispositions
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import time
from pathlib import Path

import pandas as pd

from src.collect.an_parse import html_en_texte
from src.normalize import exclusions as ex
from src.normalize.commun import (
    RACINE,
    Periodes,
    alea,
    charger_config,
    colonne_jour,
    normaliser_texte,
    sort_an,
    sort_senat,
)

COLONNES = [
    "id",
    "source",
    "type_disposition",
    "type_texte",
    "version",
    "stade",
    "date",
    "date_publication",
    "legislature",
    "gouvernement",
    "regime_majoritaire",
    "initiative",
    "auteurs",
    "auteurs_libelle",
    "nb_identiques",
    "ids_identiques",
    "sort",
    "avis_gouvernement",
    "source_avis",
    "recours_49_3",
    "couche",
    "motif_couche",
    "exclusion",
    "texte_id",
    "texte_titre",
    "dossier_id",
    "nor",
    "numero_article",
    "ordre",
    "article_vise",
    "texte",
    "expose",
    "lien",
    "texte_promulgue_id",
    "projet_initial_id",
    "alea",
]

TYPES_JORF = {
    "LOI": "loi",
    "LOI_ORGANIQUE": "loi_organique",
    "LOI_CONSTIT": "loi_constitutionnelle",
    "ORDONNANCE": "ordonnance",
    "DECRET": "decret",
}
TYPES_PROJETS = {
    "pjl": "projet_de_loi",
    "pjlo": "projet_de_loi_organique",
    "pjlc": "projet_de_loi_constitutionnelle",
    "plf": "projet_de_loi_de_finances",
    "plfr": "projet_de_loi_de_finances_rectificative",
    "plfss": "projet_de_loi_de_financement_de_la_securite_sociale",
    "plfrss": "projet_de_loi_de_financement_rectificative_de_la_securite_sociale",
}
AVIS = {
    "F": "favorable",
    "D": "defavorable",
    "S": "sagesse",
    "R": "retrait",
    "M": "mixte",
    "I": "indetermine",
}
AVIS_NETS = {"favorable", "defavorable", "sagesse", "retrait"}
SORTS_DISCUTES = {"adopte", "rejete", "retire"}


class Chemins:
    def __init__(self, cfg: dict, echantillon: bool):
        c = cfg["collecte"]
        sous = "echantillon" if echantillon else ""
        self.an = RACINE / c["an"]["dossier_interim"] / sous
        self.jorf = RACINE / c["jorf"]["dossier_interim"] / sous
        self.senat = RACINE / c["senat"]["dossier_interim"] / sous
        n = cfg["normalisation"]
        self.avis_cr = RACINE / n["avis_cr_echantillon" if echantillon else "avis_cr"]
        self.sortie = RACINE / n["sortie_echantillon" if echantillon else "sortie"]


def _lire(chemin: Path, colonnes=None) -> pd.DataFrame:
    return pd.read_parquet(chemin, columns=colonnes)


def num_loi(numero, date_loi) -> str | None:
    """Numéro JORF « AAAA-N » d'une loi à partir de Dosleg (`loinumjo`, `date_loi`)."""
    if not isinstance(numero, str) or not numero.strip():
        return None
    numero = numero.strip()
    if "-" in numero:
        return numero
    if pd.isna(date_loi):
        return None
    return f"{pd.Timestamp(date_loi).year}-{numero}"


def initiative_typloi(t) -> str | None:
    if not isinstance(t, str):
        return None
    return "parlementaire" if t.startswith("pp") else "gouvernement"


def initiative_texte_an(t) -> str | None:
    if not isinstance(t, str):
        return None
    if t.startswith("PRJL"):
        return "gouvernement"
    if t.startswith("PION"):
        return "parlementaire"
    return None


# --- Références : dossiers AN, lois du Sénat, 49.3 --------------------------------------


def references(ch: Chemins) -> dict:
    """Tables de rattachement communes aux différentes sources."""
    dos = _lire(ch.an / "dossiers.parquet", ["uid", "nor", "procedure_libelle", "texte_initial"])
    actes = _lire(ch.an / "actes.parquet", ["dossier_uid", "libelle", "decision"])
    proc = dos.set_index("uid").procedure_libelle
    engagement = actes.dossier_uid.map(proc).eq("Engagement de la responsabilité gouvernementale")
    marque = actes.decision.str.contains(r"49, alinéa 3", na=False) | (
        actes.libelle.eq("Motion de censure") & ~engagement
    )
    dossiers_493 = set(actes.loc[marque, "dossier_uid"])
    dos = dos.assign(initiative=dos.texte_initial.map(initiative_texte_an))
    an_nor = dos.dropna(subset=["nor"]).drop_duplicates("nor").set_index("nor")

    loi = _lire(
        ch.senat / "dosleg" / "loi.parquet", ["signet", "typloicod", "loinumjo", "date_loi"]
    )
    loi["num_jorf"] = [num_loi(n, d) for n, d in zip(loi.loinumjo, loi.date_loi, strict=True)]
    loi["initiative"] = loi.typloicod.map(initiative_typloi)
    return {"dossiers_493": dossiers_493, "an_nor": an_nor, "lois_senat": loi}


def lois_jorf(ch: Chemins) -> pd.DataFrame:
    t = _lire(ch.jorf / "textes.parquet", ["cid", "nature", "nor", "num"])
    return t[t.nature.str.startswith("LOI", na=False)].drop_duplicates("cid")


# --- Couche 1 : textes publiés (JORF) ------------------------------------------------------


def articles_jorf(ch: Chemins, refs: dict, debut: str) -> pd.DataFrame:
    t = _lire(
        ch.jorf / "textes.parquet",
        ["cid", "nature", "nor", "num", "date_texte", "date_publi", "titre", "titre_complet"],
    )
    t = t.drop_duplicates("cid").rename(columns={"num": "num_texte"})
    a = _lire(ch.jorf / "articles.parquet", ["id", "cid_texte", "num", "ordre", "texte"])
    df = a.merge(t, left_on="cid_texte", right_on="cid", how="inner")

    an = refs["an_nor"]
    lois = refs["lois_senat"].dropna(subset=["num_jorf"]).drop_duplicates("num_jorf")
    lois = lois.set_index("num_jorf")
    est_loi = df.nature.str.startswith("LOI", na=False)
    init = df.nor.map(an.initiative).where(est_loi)
    init = init.fillna(df.num_texte.map(lois.initiative).where(est_loi))
    init = init.where(est_loi, "gouvernement")
    dossier = df.nor.map(pd.Series(an.uid.values, index=an.index)).where(est_loi)
    titre = df.titre_complet.fillna(df.titre)

    date_publi = colonne_jour(df.date_publi)
    date_texte = colonne_jour(df.date_texte)
    hors = date_publi.isna() | (date_publi < debut)
    indiv = df.nature.eq("DECRET") & df.num_texte.isna()
    motif_t = [ex.motif_titre(ti, n) for ti, n in zip(titre, df.nature, strict=True)]
    motif_a = df.texte.map(ex.motif_article)
    exclusion = [
        ex.premier_motif("hors_periode" if h else None, "decret_individuel" if i else None, m1, m2)
        for h, i, m1, m2 in zip(hors, indiv, motif_t, motif_a, strict=True)
    ]
    return pd.DataFrame(
        {
            "id": "jorf:" + df.id,
            "source": "jorf",
            "type_disposition": "article",
            "type_texte": df.nature.map(TYPES_JORF),
            "version": "finale",
            "date": date_texte.fillna(date_publi),
            "date_publication": date_publi,
            "initiative": init,
            "recours_49_3": dossier.isin(refs["dossiers_493"]),
            "couche": 1,
            "exclusion": exclusion,
            "texte_id": df.cid,
            "texte_titre": titre,
            "dossier_id": dossier,
            "nor": df.nor,
            "numero_article": df.num,
            "ordre": df.ordre,
            "texte": df.texte,
            "lien": "https://www.legifrance.gouv.fr/jorf/article_jo/" + df.id,
        }
    )


# --- Couche 1 : projets de loi initiaux (Sénat, Akoma Ntoso) -----------------------------


def _premiere_etape(etapes) -> tuple[str | None, str | None]:
    if etapes is None or len(etapes) == 0:
        return None, None
    e = etapes[0]
    return e.get("date"), e.get("resultat")


def projets_initiaux(ch: Chemins, refs: dict, cfg: dict, debut: str) -> pd.DataFrame:
    """Articles des projets de loi tels que déposés par le gouvernement au Sénat.

    Un projet déposé d'abord à l'AN n'a pas de version initiale dans Akoma Ntoso (le Sénat
    reçoit le texte adopté par l'AN) : il n'est pas repris ici (lacune connue, D-008).
    """
    t = _lire(ch.senat / "akn" / "textes.parquet")
    t = t[t.nature.isin(cfg["normalisation"]["natures_projets"]) & t.evenement_version.eq("depot")]
    etapes = [_premiere_etape(e) for e in t.etapes]
    t = t.assign(
        date_depot=[d for d, _ in etapes],
        premiere_etape=[r for _, r in etapes],
    )
    t = t[t.premiere_etape.fillna("").str.startswith("déposé au Sénat")]
    t = t[~t.titre.fillna("").str.startswith("Résultat des travaux")]
    # Date de dépôt : première étape, sinon date de présentation (quelques aberrations, D-010).
    t["date"] = t.date_depot.where(t.date_depot.fillna("") >= "1990", t.date_presentation)
    cle = t.signet_dossier.fillna(t.nor).fillna(t.fichier)
    t = t.assign(_cle=cle).sort_values(["_cle", "date_version", "fichier"])
    t = t.drop_duplicates("_cle")

    # Lien vers la loi promulguée : signet du dossier → Dosleg (numéro JORF), sinon NOR.
    jorf = lois_jorf(ch)
    par_num = jorf.drop_duplicates("num").set_index("num").cid
    par_nor = jorf.dropna(subset=["nor"]).drop_duplicates("nor").set_index("nor").cid
    lois = refs["lois_senat"].drop_duplicates("signet").set_index("signet")
    num = t.signet_dossier.map(lois.num_jorf)
    t["texte_promulgue_id"] = num.map(par_num).fillna(t.nor.map(par_nor))

    a = _lire(ch.senat / "akn" / "articles.parquet", ["fichier", "ordre", "numero", "texte"])
    df = a.merge(t, on="fichier", how="inner")
    hors = df.date.isna() | (df.date < debut)
    motif_t = df.titre.map(ex.motif_titre)
    motif_a = df.texte.map(ex.motif_article)
    exclusion = [
        ex.premier_motif("hors_periode" if h else None, m1, m2)
        for h, m1, m2 in zip(hors, motif_t, motif_a, strict=True)
    ]
    return pd.DataFrame(
        {
            "id": "akn:" + df.fichier + ":" + df.ordre.astype(str),
            "source": "senat",
            "type_disposition": "article",
            "type_texte": df.nature.map(TYPES_PROJETS),
            "version": "initiale",
            "date": df.date,
            "initiative": "gouvernement",
            "recours_49_3": False,
            "couche": 1,
            "exclusion": exclusion,
            "texte_id": df.fichier,
            "texte_titre": df.titre,
            "dossier_id": df.signet_dossier,
            "nor": df.nor,
            "numero_article": df.numero,
            "ordre": df.ordre,
            "texte": df.texte,
            "lien": "https://www.senat.fr/leg/" + df.fichier + ".html",
            "texte_promulgue_id": df.texte_promulgue_id,
        }
    )


# --- Amendements de l'Assemblée nationale --------------------------------------------------


def _chiffres(s: pd.Series, motif: str) -> pd.Series:
    return s.str.extract(motif, expand=False)


def avis_an(ch: Chemins) -> pd.DataFrame | None:
    """Avis extraits des comptes rendus, une ligne par (législature, texte, numéro)."""
    if not ch.avis_cr.exists():
        return None
    av = _lire(
        ch.avis_cr,
        ["legislature", "bibards", "numero", "avis_gouvernement", "source_avis", "date_seance"],
    )
    av = av.explode("bibards").rename(columns={"bibards": "bibard"})
    av = av.dropna(subset=["bibard"]).reset_index(drop=True)
    av["bibard"] = av.bibard.astype(str).str.lstrip("0")
    # Si un amendement est discuté plusieurs fois (deuxième délibération…), la dernière
    # mention l'emporte, sauf si elle est sans avis.
    av["_a"] = av.avis_gouvernement.notna()
    av = av.sort_values(["_a", "date_seance"], kind="stable").drop_duplicates(
        ["legislature", "bibard", "numero"], keep="last"
    )
    return av.drop(columns=["_a"]).reset_index(drop=True)


def dossiers_par_bibard(ch: Chemins) -> pd.DataFrame:
    """(législature, numéro de texte) → dossier, d'après les documents de l'AN."""
    t = _lire(ch.an / "textes.parquet", ["uid", "legislature", "dossier_ref"])
    t = t.dropna(subset=["dossier_ref", "legislature"])
    t["bibard"] = _chiffres(t.uid, r"B(?:TC|TA)?0*(\d+)$")
    t["legislature"] = t.legislature.astype("int64")
    return t.dropna(subset=["bibard"]).drop_duplicates(["legislature", "bibard"])[
        ["legislature", "bibard", "dossier_ref"]
    ]


def apparier_avis(cle: pd.DataFrame, av: pd.DataFrame, dossiers: pd.DataFrame) -> pd.DataFrame:
    """Rattache les avis des comptes rendus aux amendements de séance (D-012).

    `cle` : une ligne par amendement de séance (législature, bibard, numéro, dossier_ref,
    date_depot). (1) Jointure directe sur (législature, numéro du texte, numéro) ; (2) à
    défaut, le compte rendu cite souvent le numéro du projet alors que les amendements
    portent sur le texte de la commission : jointure sur (législature, dossier, numéro),
    en retenant la première séance postérieure au dépôt.
    Renvoie, indexé comme `cle` : avis_gouvernement, source_avis, appariement.
    """
    k = ["legislature", "bibard", "numero"]
    direct = cle[k].merge(av, on=k, how="left")
    direct.index = cle.index
    out = pd.DataFrame(
        {
            "avis_gouvernement": direct.avis_gouvernement,
            "source_avis": direct.source_avis,
            "appariement": direct.date_seance.notna().map({True: "texte", False: None}),
        },
        index=cle.index,
    )
    reste = cle[out.appariement.isna() & cle.dossier_ref.notna()]
    if len(reste):
        fb = av.merge(dossiers, on=["legislature", "bibard"], how="inner")
        c = (
            reste[["legislature", "dossier_ref", "numero", "date_depot"]]
            .reset_index(names="_i")
            .merge(fb, on=["legislature", "dossier_ref", "numero"], how="inner")
        )
        c = c[c.date_seance >= c.date_depot.fillna("")]
        c = c.sort_values(["_i", "date_seance"]).drop_duplicates("_i").set_index("_i")
        out.loc[c.index, ["avis_gouvernement", "source_avis"]] = c[
            ["avis_gouvernement", "source_avis"]
        ].values
        out.loc[c.index, "appariement"] = "dossier"
    return out


def amendements_an(ch: Chemins, refs: dict, cfg: dict) -> pd.DataFrame:
    cols = [
        "uid",
        "legislature",
        "numero_long",
        "organe_examen",
        "texte_ref",
        "dossier_ref",
        "est_gouvernement",
        "auteur_acteur_ref",
        "auteur_gouvernement_ref",
        "cosignataires",
        "signataires_libelle",
        "article_designation",
        "division_titre",
        "alinea",
        "dispositif",
        "expose_sommaire",
        "date_depot",
        "sort",
        "etat_libelle",
    ]
    a = _lire(ch.an / "amendements.parquet", cols)
    seance = a.organe_examen.eq(cfg["normalisation"]["an_organe_seance"])
    numero = _chiffres(a.numero_long.fillna(""), r"(\d+)")
    bibard = _chiffres(a.texte_ref.fillna(""), r"B(?:TC|TA)?0*(\d+)$")

    avis = pd.Series(None, index=a.index, dtype=object)
    source_avis = pd.Series(None, index=a.index, dtype=object)
    vu_cr = pd.Series(False, index=a.index)
    av = avis_an(ch)
    if av is not None:
        cle = pd.DataFrame(
            {
                "legislature": a.legislature,
                "bibard": bibard,
                "numero": numero,
                "dossier_ref": a.dossier_ref,
                "date_depot": colonne_jour(a.date_depot),
            }
        )[seance]
        j = apparier_avis(cle, av, dossiers_par_bibard(ch)).reindex(a.index)
        vu_cr = j.appariement.notna() & seance  # discuté en séance d'après le compte rendu
        avis = j.avis_gouvernement.map(AVIS).where(vu_cr)
        source_avis = j.source_avis.map(
            lambda s: f"compte_rendu_{s}" if isinstance(s, str) else None
        ).where(vu_cr & avis.notna())

    gouv = a.est_gouvernement.fillna(False).astype(bool)
    # Le gouvernement présente ses propres amendements : l'intervention du ministre n'est
    # pas un avis (D-012).
    avis = avis.where(~gouv)
    source_avis = source_avis.where(~gouv)

    def auteurs(row) -> list[str]:
        if row.est_gouvernement:
            return ["Gouvernement"]
        liste = [row.auteur_acteur_ref] if isinstance(row.auteur_acteur_ref, str) else []
        cos = row.cosignataires if row.cosignataires is not None else []
        return liste + [c for c in cos if c not in liste]

    sorts = [sort_an(s, e) for s, e in zip(a.sort, a.etat_libelle, strict=True)]
    non_legislatif = a.texte_ref.fillna("").str.startswith("PNRE")
    numero_url = a.numero_long.fillna("").str.extract(r"^(\S+)", expand=False).fillna("")
    lien = (
        "https://www.assemblee-nationale.fr/dyn/"
        + a.legislature.astype(str)
        + "/amendements/"
        + bibard.fillna("").str.zfill(4)
        + "/"
        + a.organe_examen.fillna("")
        + "/"
        + numero_url
    )
    return pd.DataFrame(
        {
            "id": "an:" + a.uid,
            "source": "an",
            "type_disposition": "amendement",
            "type_texte": "amendement",
            "stade": seance.map({True: "seance", False: "commission"}),
            "date": colonne_jour(a.date_depot),
            "legislature": a.legislature,
            "initiative": gouv.map({True: "gouvernement", False: "parlementaire"}),
            "auteurs": [auteurs(r) for r in a.itertuples(index=False)],
            "auteurs_libelle": a.signataires_libelle.map(
                lambda s: [s.strip()] if isinstance(s, str) and s.strip() else []
            ),
            "sort": sorts,
            "avis_gouvernement": avis,
            "source_avis": source_avis,
            "_discute_cr": vu_cr,
            "recours_49_3": a.dossier_ref.isin(refs["dossiers_493"]),
            "exclusion": non_legislatif.map({True: "texte_non_legislatif", False: None}),
            "texte_id": a.texte_ref,
            "dossier_id": a.dossier_ref,
            "article_vise": a.article_designation.fillna(a.division_titre),
            "texte": a.dispositif,
            "expose": a.expose_sommaire,
            "lien": lien,
            "_gouvernement": gouv,
            "_seance": seance,
            "_ordre": pd.to_numeric(numero, errors="coerce"),
            "_alinea": a.alinea,
            "_organe": a.organe_examen,
        }
    )


# --- Amendements du Sénat (Ameli) -----------------------------------------------------------


def _html(x) -> str | None:
    return html_en_texte(x) if isinstance(x, str) else None


def amendements_senat(ch: Chemins, cfg: dict, debut: str) -> pd.DataFrame:
    d = ch.senat / "ameli"
    cols = [
        "id",
        "subid",
        "nomentid",
        "sorid",
        "avgid",
        "irrid",
        "txtid",
        "num",
        "typ",
        "dis",
        "obj",
        "datdep",
        "alinea",
    ]
    a = _lire(d / "amd.parquet", cols)
    a = a[a.datdep >= pd.Timestamp(debut)].copy()
    txt = _lire(d / "txt_ameli.parquet", ["id", "natid", "num", "sesdepid", "doslegsignet", "int"])
    nat = _lire(d / "nat.parquet").set_index("id").libcourt
    ses = _lire(d / "ses.parquet", ["id", "ann"]).set_index("id").ann
    sub = _lire(d / "sub.parquet", ["id", "lib"]).set_index("id").lib
    com = _lire(d / "com_ameli.parquet", ["entid", "lil"]).set_index("entid").lil
    sen = _lire(d / "amdsen.parquet", ["amdid", "rng", "prenomuse", "nomuse"])
    sen = sen[sen.amdid.isin(a.id)].sort_values(["amdid", "rng"])
    sen["nom"] = (sen.prenomuse.fillna("") + " " + sen.nomuse.fillna("")).str.strip()
    noms = sen.groupby("amdid").nom.agg(list)

    t = txt.set_index("id")
    a["txt_num"] = a.txtid.map(t.num)
    a["nature"] = a.txtid.map(t.natid).map(nat)
    a["signet"] = a.txtid.map(t.doslegsignet)
    ann = a.txtid.map(t.sesdepid).map(ses)
    session = ann.map(lambda x: f"{int(x)}-{int(x) + 1}" if pd.notna(x) else "")
    gouv = a.nomentid.eq(cfg["normalisation"]["senat_entite_gouvernement"])
    commission = a.num.fillna("").str.startswith("COM-")

    def auteurs(amdid, nomentid, est_gouv) -> list[str]:
        if est_gouv:
            return ["Gouvernement"]
        liste = noms.get(amdid)
        if isinstance(liste, list) and liste:
            return liste
        lib = com.get(nomentid)
        return [lib] if isinstance(lib, str) else []

    avis = a.avgid.fillna("").str.strip().map(AVIS)
    sorts = [sort_senat(s, i) for s, i in zip(a.sorid, a.irrid, strict=True)]
    nature = a.nature.fillna("")
    non_leg = nature.eq("PPR") | (a.nature.isna() & a.txtid.map(t.natid).eq(9))
    exclusion = [
        "motion" if ty == "M" else ("texte_non_legislatif" if nl else None)
        for ty, nl in zip(a.typ, non_leg, strict=True)
    ]
    base = "https://www.senat.fr/amendements/"
    lien = (
        base
        + commission.map({True: "commissions/", False: ""})
        + session
        + "/"
        + a.txt_num.fillna("").astype(str)
        + "/Amdt_"
        + a.num.fillna("").astype(str)
        + ".html"
    )
    article = a.subid.map(sub)
    return pd.DataFrame(
        {
            "id": "senat:" + a.id.astype(str),
            "source": "senat",
            "type_disposition": "amendement",
            "type_texte": "amendement",
            "stade": commission.map({True: "commission", False: "seance"}),
            "date": colonne_jour(a.datdep),
            "initiative": gouv.map({True: "gouvernement", False: "parlementaire"}),
            "auteurs": [auteurs(i, n, g) for i, n, g in zip(a.id, a.nomentid, gouv, strict=True)],
            "auteurs_libelle": [[] for _ in range(len(a))],
            "sort": sorts,
            "avis_gouvernement": avis,
            "source_avis": avis.map(lambda x: "ameli" if isinstance(x, str) else None),
            "_discute_cr": False,
            "recours_49_3": False,
            "exclusion": exclusion,
            "texte_id": "ameli:" + a.txtid.astype(str),
            "dossier_id": a.signet,
            "article_vise": article,
            "texte": a.dis.map(_html),
            "expose": a.obj.map(_html),
            "lien": lien,
            "_gouvernement": gouv,
            "_seance": ~commission,
            "_ordre": pd.to_numeric(a.num.str.extract(r"(\d+)", expand=False), errors="coerce"),
            "_alinea": a.alinea.map(lambda x: "" if pd.isna(x) or x == 0 else str(int(x))),
            "_organe": commission.map({True: "commission", False: "seance"}),
        }
    )


# --- Couches, dédoublonnage, assemblage ----------------------------------------------------


def couches_amendements(df: pd.DataFrame) -> pd.DataFrame:
    discute = df._seance & (
        df.sort.isin(SORTS_DISCUTES) | df.avis_gouvernement.notna() | df._discute_cr
    )
    df["couche"] = 3
    df["motif_couche"] = None
    df.loc[discute, ["couche", "motif_couche"]] = [2, "discute_seance"]
    df.loc[df._gouvernement, ["couche", "motif_couche"]] = [2, "amendement_gouvernement"]
    return df


def _cle_identiques(df: pd.DataFrame) -> pd.Series:
    corps = df.texte.map(normaliser_texte)
    vide = pd.Series("", index=df.index)
    alinea = df["_alinea"] if "_alinea" in df else vide
    organe = df["_organe"].fillna("") if "_organe" in df else vide
    cle = (
        df.source
        + "|"
        + organe
        + "|"
        + df.texte_id.fillna("")
        + "|"
        + df.article_vise.map(normaliser_texte)
        + "|"
        + alinea.map(normaliser_texte)
        + "|"
        + corps
    )
    cle = cle.map(lambda s: hashlib.sha1(s.encode()).hexdigest())
    # Pas de fusion des dispositifs vides : chacun reste seul.
    return cle.where(corps.ne(""), "seul:" + df.id)


def dedoublonner(df: pd.DataFrame) -> pd.DataFrame:
    """Fusionne les amendements identiques en gardant tous les auteurs (D-011).

    Représentant : amendement du gouvernement d'abord, puis couche la plus basse, puis avis
    connu, puis numéro le plus petit. L'avis manquant du représentant est pris chez un
    identique ; `ids_identiques` liste les autres identifiants.
    """
    df = df.assign(_cle=_cle_identiques(df), _a_avis=df.avis_gouvernement.notna())
    df = df.sort_values(
        ["_cle", "_gouvernement", "couche", "_a_avis", "_ordre", "id"],
        ascending=[True, False, True, False, True, True],
    )
    g = df.groupby("_cle", sort=False)
    rep = g.head(1).set_index("_cle")
    multi = g.size()
    multi = multi[multi > 1].index
    if len(multi):
        sous = df[df._cle.isin(multi)]
        gs = sous.groupby("_cle", sort=False)

        def union(listes) -> list[str]:
            vu: list[str] = []
            for liste in listes:
                for x in liste if liste is not None else []:
                    if x not in vu:
                        vu.append(x)
            return vu

        rep.loc[multi, "auteurs"] = gs.auteurs.agg(union)
        rep.loc[multi, "auteurs_libelle"] = gs.auteurs_libelle.agg(union)
        rep.loc[multi, "ids_identiques"] = gs.id.agg(lambda s: list(s.iloc[1:]))
        premier_avis = gs[["avis_gouvernement", "source_avis"]].first()
        manque = rep.loc[multi, "avis_gouvernement"].isna()
        manque = manque[manque].index
        rep.loc[manque, ["avis_gouvernement", "source_avis"]] = premier_avis.loc[manque].values
        rep.loc[multi, "couche"] = gs.couche.min()
    taille = g.size()
    rep["nb_identiques"] = taille.reindex(rep.index).values
    rep["ids_identiques"] = rep.get("ids_identiques", pd.Series(index=rep.index, dtype=object))
    rep["ids_identiques"] = rep.ids_identiques.map(lambda x: x if isinstance(x, list) else [])
    return rep.reset_index(drop=True).drop(columns=["_a_avis"])


def assembler(cfg: dict, echantillon: bool, journal) -> pd.DataFrame:
    ch = Chemins(cfg, echantillon)
    per = Periodes(cfg)
    debut = per.debut
    refs = references(ch)
    morceaux = []

    def etape(nom, f):
        t0 = time.time()
        r = f()
        print(f"{nom} : {len(r)} lignes ({time.time() - t0:.0f} s)", file=journal, flush=True)
        return r

    jorf = etape("JORF", lambda: articles_jorf(ch, refs, debut))
    pjl = etape("projets initiaux", lambda: projets_initiaux(ch, refs, cfg, debut))
    # Lien inverse : loi promulguée → projet initial.
    inv = pjl.dropna(subset=["texte_promulgue_id"]).drop_duplicates("texte_promulgue_id")
    jorf["projet_initial_id"] = jorf.texte_id.map(inv.set_index("texte_promulgue_id").texte_id)
    morceaux += [jorf, pjl]

    am = pd.concat(
        [
            etape("amendements AN", lambda: amendements_an(ch, refs, cfg)),
            etape("amendements Sénat", lambda: amendements_senat(ch, cfg, debut)),
        ],
        ignore_index=True,
    )
    am = couches_amendements(am)
    n_avant = len(am)
    am = etape("dédoublonnage", lambda: dedoublonner(am))
    print(f"amendements fusionnés (identiques) : {n_avant - len(am)}", file=journal)
    morceaux.append(am)

    df = pd.concat(morceaux, ignore_index=True)
    df = per.annoter(df, "date")
    hors = df.date.fillna("") < debut
    df.loc[hors & df.exclusion.isna(), "exclusion"] = "hors_periode"
    df["nb_identiques"] = df.nb_identiques.fillna(1).astype("Int64")
    df["ids_identiques"] = df.ids_identiques.map(lambda x: x if isinstance(x, list) else [])
    for c in ("auteurs", "auteurs_libelle"):
        df[c] = df[c].map(lambda x: list(x) if isinstance(x, list) else [])
    graine = cfg["normalisation"]["couche3"]["graine"]
    df["alea"] = df.id.map(lambda i: alea(i, graine))
    df["recours_49_3"] = df.recours_49_3.fillna(False).astype(bool)
    df["couche"] = df.couche.astype("Int64")
    df["legislature"] = df.legislature.astype("Int64")
    df["ordre"] = pd.to_numeric(df.ordre, errors="coerce").astype("Int64")
    for c in COLONNES:
        if c not in df.columns:
            df[c] = None
    return df[COLONNES]


def resume(df: pd.DataFrame) -> list[str]:
    """Résumé de 20 lignes au plus."""

    def ligne(titre, s):
        return f"{titre} : " + ", ".join(f"{k} {v}" for k, v in s.items())

    garde = df[df.exclusion.isna()]
    r = [f"dispositions : {len(df)} ; à coder (non exclues) : {len(garde)}"]
    r.append(ligne("par couche (non exclues)", garde.couche.value_counts().sort_index()))
    r.append(ligne("par type", garde.type_texte.value_counts()))
    r.append(ligne("par gouvernement", garde.gouvernement.fillna("aucun").value_counts()))
    r.append(ligne("exclusions", df.exclusion.value_counts()))
    am = garde[garde.type_disposition.eq("amendement")]
    if len(am):
        r.append(ligne("couche 2 par motif", am.motif_couche.value_counts()))
        r.append(
            ligne(
                "avis du gouvernement (amendements)",
                am.avis_gouvernement.fillna("aucun").value_counts(),
            )
        )
        r.append(f"amendements fusionnés avec des identiques : {int((am.nb_identiques - 1).sum())}")
    pjl = df[df.version.eq("initiale")].drop_duplicates("texte_id")
    if len(pjl):
        r.append(
            f"projets initiaux : {len(pjl)} textes, reliés à la loi promulguée : "
            f"{int(pjl.texte_promulgue_id.notna().sum())}"
        )
    return r


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--echantillon", action="store_true", help="tables data/interim/*/echantillon")
    args = p.parse_args(argv)
    cfg = charger_config()
    t0 = time.time()
    nom = "normalisation_echantillon.log" if args.echantillon else "normalisation.log"
    chemin_journal = RACINE / "logs" / nom
    chemin_journal.parent.mkdir(exist_ok=True)
    with chemin_journal.open("w", encoding="utf-8") as journal:
        df = assembler(cfg, args.echantillon, journal)
        sortie = Chemins(cfg, args.echantillon).sortie
        sortie.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(sortie, index=False)
        lignes = resume(df)
        lignes.append(f"durée : {time.time() - t0:.0f} s ; sortie : {sortie.relative_to(RACINE)}")
        print("\n".join(lignes), file=journal)
    print("\n".join(lignes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
