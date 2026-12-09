"""Saillance objective des textes (session 05, DECISIONS D-017).

La saillance objective est calculée au niveau du texte puis attribuée à chacun de ses
articles (codebook, section 10). Unité de saillance = la loi promulguée (identifiant JORF)
quand le dossier législatif a abouti ; sinon le dossier lui-même (texte non promulgué).
Les décrets et ordonnances n'ont pas de débat parlementaire : saillance non applicable.

Cinq composantes, toutes tirées des tables déjà collectées :
- `n_amendements` : amendements déposés (AN et Sénat, identiques comptés un par un) ;
- `jours_seance` : jours distincts de discussion en séance publique (AN, Sénat, CMP),
  d'après les actes des dossiers législatifs de l'AN. Les comptes rendus ne portent pas
  d'horodatage : la durée en minutes n'est pas disponible ;
- `scrutin_solennel` : un scrutin public solennel de l'AN sur le dossier ;
- `saisine_cc` : saisine du Conseil constitutionnel (actes AN ou Dosleg) ;
- `recours_49_3` : repris de la table des dispositions.

Indice : moyenne pondérée (poids de `config.yaml`) des composantes disponibles (au moins
`min_composantes`, sinon indice nul), chacune
ramenée à [0, 1] (rang centile parmi les lois de référence pour les deux comptages ;
0 ou 1 pour les trois indicateurs binaires).

Usage :
    uv run python -m src.analysis.saillance [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.normalize.commun import RACINE, charger_config

COMPOSANTES = ["amendements", "seance", "scrutin_solennel", "saisine_cc", "recours_49_3"]
# colonne brute -> composante normalisée dans [0, 1]
BRUTES = {
    "amendements": "n_amendements",
    "seance": "jours_seance",
    "scrutin_solennel": "scrutin_solennel",
    "saisine_cc": "saisine_cc",
    "recours_49_3": "recours_49_3",
}


def unite_loi(cids: pd.Series, jorf: pd.DataFrame) -> pd.Series:
    """Unité d'une loi : son numéro « AAAA-N » (un rectificatif partage le numéro), sinon
    son identifiant JORF."""
    num = jorf.dropna(subset=["num"]).drop_duplicates("cid").set_index("cid").num
    return cids.map(num).fillna(cids)


def liens_dossiers(
    disp: pd.DataFrame,
    dossiers_an: pd.DataFrame,
    lois_senat: pd.DataFrame,
    jorf: pd.DataFrame,
    types_lois: list[str],
) -> tuple[pd.Series, pd.Series]:
    """Tables dossier AN → unité (loi) et signet Sénat → unité (loi).

    AN : `code_loi` du dossier, complété par le lien NOR de la table des dispositions.
    Sénat : numéro JORF de la loi dans Dosleg (`numero`, et non `loinumjo`, qui est le
    numéro de la loi dans la série du Sénat), complété par le lien des projets initiaux.
    """
    nums = set(jorf.num.dropna())
    d = dossiers_an.dropna(subset=["code_loi"])
    d = d[d.code_loi.isin(nums)]
    an = d.drop_duplicates("uid").set_index("uid").code_loi
    lois = disp[disp.couche.eq(1) & disp.type_texte.isin(types_lois) & disp.dossier_id.notna()]
    lois = lois.drop_duplicates("dossier_id").set_index("dossier_id").texte_id
    lois = unite_loi(lois, jorf)
    an = pd.concat([an, lois[~lois.index.isin(an.index)]])

    ls = lois_senat[lois_senat.numero.isin(nums)]
    senat = ls.drop_duplicates("signet").set_index("signet").numero
    alt = ls.dropna(subset=["signetalt"]).drop_duplicates("signetalt").set_index("signetalt").numero
    senat = pd.concat([senat, alt[~alt.index.isin(senat.index)]])
    pj = disp[disp.version.eq("initiale") & disp.texte_promulgue_id.notna()]
    pj = pj.drop_duplicates("dossier_id").set_index("dossier_id").texte_promulgue_id
    pj = unite_loi(pj, jorf)
    senat = pd.concat([senat, pj[~pj.index.isin(senat.index)]])
    return an, senat


def affecter_unites(
    disp: pd.DataFrame, an: pd.Series, senat: pd.Series, jorf: pd.DataFrame, types_lois: list[str]
) -> pd.Series:
    """Unité de saillance de chaque disposition (index de `disp`), nulle si non applicable."""
    unite = pd.Series(pd.NA, index=disp.index, dtype="object")
    est_loi = disp.couche.eq(1) & disp.type_texte.isin(types_lois)
    unite[est_loi] = unite_loi(disp.texte_id[est_loi], jorf)

    initiale = disp.version.eq("initiale")
    unite[initiale] = unite_loi(disp.texte_promulgue_id[initiale].dropna(), jorf)

    amd = disp.type_disposition.eq("amendement")
    cible = disp.dossier_id.map(an).where(disp.source.eq("an"))
    cible = cible.fillna(disp.dossier_id.map(senat).where(disp.source.eq("senat")))
    unite[amd] = cible[amd]

    sans = unite.isna() & (initiale | amd) & disp.dossier_id.notna()
    unite[sans] = "dossier:" + disp.dossier_id[sans].astype(str)
    return unite


# --- Indicateurs par unité -----------------------------------------------------------------


def indicateurs(
    disp: pd.DataFrame,
    unite: pd.Series,
    an: pd.Series,
    senat: pd.Series,
    actes: pd.DataFrame,
    scrutins: pd.DataFrame,
    lois_senat: pd.DataFrame,
) -> pd.DataFrame:
    """Une ligne par unité : composantes brutes et couverture des sources."""
    d = disp.assign(unite=unite).dropna(subset=["unite"])

    # amendements déposés (somme des identiques fusionnés)
    amd = d[d.type_disposition.eq("amendement")]
    n_amd = amd.groupby("unite").nb_identiques.sum()
    a49 = d.groupby("unite").recours_49_3.max()
    unites = pd.DataFrame(index=pd.Index(d.unite.unique(), name="unite_id"))
    unites["n_amendements"] = n_amd.reindex(unites.index)

    # dossiers AN de chaque unité (une loi peut en avoir plusieurs)
    sans_loi = amd[amd.source.eq("an") & ~amd.dossier_id.isin(an.index)].dossier_id.unique()
    liens = pd.concat(
        [
            pd.DataFrame({"dossier_an": an.index, "unite_id": an.to_numpy()}),
            pd.DataFrame({"dossier_an": sans_loi, "unite_id": "dossier:" + pd.Series(sans_loi)}),
        ]
    )
    liens = liens[liens.unite_id.isin(unites.index)].drop_duplicates()

    seance = actes[actes.type_acte.eq("DiscussionSeancePublique_Type")].dropna(subset=["date_acte"])
    jours = (
        seance.merge(liens, left_on="dossier_uid", right_on="dossier_an")
        .groupby("unite_id")
        .date_acte.nunique()
    )
    sps = scrutins.loc[scrutins.type_vote_code.eq("SPS"), "uid"]
    votes = actes[["dossier_uid", "vote_refs"]].explode("vote_refs").dropna()
    votes = votes[votes.vote_refs.isin(sps)]
    scrutin = set(votes.merge(liens, left_on="dossier_uid", right_on="dossier_an").unite_id)
    cc_an = actes[actes.code_acte.str.startswith("CC-SAISIE", na=False)]
    cc_unites = set(cc_an.merge(liens, left_on="dossier_uid", right_on="dossier_an").unite_id)

    # Dosleg : saisine renseignée (date ou auteur), rattachée à la loi par le signet
    ls = lois_senat[lois_senat.saisine_date.notna() | lois_senat.saisine_par.notna()]
    cc_unites |= set(ls.signet.map(senat).dropna()) | set(ls.signetalt.map(senat).dropna())

    a_an = pd.Series(unites.index.isin(liens.unite_id), index=unites.index)
    sen_dossiers = d[d.source.eq("senat") & d.dossier_id.notna()]
    a_senat = pd.Series(
        unites.index.isin(sen_dossiers.unite) | unites.index.isin(set(senat.values)),
        index=unites.index,
    )
    unites["a_dossier_an"] = a_an
    unites["a_dossier_senat"] = a_senat
    unites["jours_seance"] = jours.reindex(unites.index).where(a_an)
    unites["scrutin_solennel"] = pd.Series(unites.index.isin(scrutin), index=unites.index).where(
        a_an
    )
    unites["saisine_cc"] = pd.Series(unites.index.isin(cc_unites), index=unites.index).where(
        a_an | a_senat
    )
    unites["recours_49_3"] = a49.reindex(unites.index)
    # aucun amendement connu et aucune source de débat : inconnu, non nul
    unites["n_amendements"] = unites.n_amendements.fillna(0).where(a_an | a_senat)
    unites["jours_seance"] = unites.jours_seance.fillna(0).where(a_an)
    return unites.reset_index()


# --- Indice ---------------------------------------------------------------------------------


def rang_centile(valeurs: pd.Series, reference: pd.Series) -> pd.Series:
    """Rang centile « à mi-rang » de `valeurs` parmi `reference` (les ex æquo sont centrés)."""
    ref = np.sort(reference.dropna().to_numpy(dtype=float))
    if len(ref) == 0:
        return pd.Series(np.nan, index=valeurs.index)
    v = valeurs.to_numpy(dtype=float)
    bas = np.searchsorted(ref, v, side="left")
    haut = np.searchsorted(ref, v, side="right")
    res = (bas + haut) / 2 / len(ref)
    return pd.Series(np.where(np.isnan(v), np.nan, res), index=valeurs.index)


def calculer_indice(
    unites: pd.DataFrame,
    reference: pd.Series,
    poids: dict[str, float],
    quantiles: list[float],
    min_composantes: int = 3,
) -> pd.DataFrame:
    """Ajoute composantes normalisées, indice (0-1) et classe provisoire (1-3)."""
    u = unites.copy()
    ref = u[reference.to_numpy()]
    for c in COMPOSANTES:
        brute = BRUTES[c]
        if c in ("amendements", "seance"):
            u["c_" + c] = rang_centile(u[brute], ref[brute])
        else:
            u["c_" + c] = u[brute].astype("float")
    cols = ["c_" + c for c in COMPOSANTES]
    w = np.array([poids[c] for c in COMPOSANTES], dtype=float)
    m = u[cols].to_numpy(dtype=float)
    dispo = ~np.isnan(m)
    num = np.where(dispo, m, 0.0) @ w
    den = dispo @ w
    u["saillance_composantes"] = dispo.sum(axis=1)
    ok = (den > 0) & (u["saillance_composantes"].to_numpy() >= min_composantes)
    u["saillance_indice"] = np.where(ok, num / np.where(den > 0, den, 1), np.nan)
    seuils = u.loc[reference.to_numpy(), "saillance_indice"].quantile(quantiles).to_numpy()
    classe = 1 + (u.saillance_indice.to_numpy()[:, None] > seuils[None, :]).sum(axis=1)
    u["saillance_classe"] = pd.Series(classe, index=u.index).where(u.saillance_indice.notna())
    u["reference"] = reference.to_numpy()
    return u


# --- Exécution ------------------------------------------------------------------------------


def resume(unites: pd.DataFrame, rattache: pd.Series) -> list[str]:
    ref = unites[unites.reference]
    r = [
        f"unités : {len(unites)} (lois de référence : {len(ref)}) ; "
        f"dispositions rattachées : {int(rattache.notna().sum())}"
    ]
    for c in ["n_amendements", "jours_seance"]:
        q = ref[c].quantile([0.5, 0.9, 1])
        r.append(f"{c} (lois) : médiane {q[0.5]:.0f}, p90 {q[0.9]:.0f}, max {q[1]:.0f}")
    for c in ["scrutin_solennel", "saisine_cc", "recours_49_3"]:
        r.append(f"{c} : {int(ref[c].fillna(0).sum())} lois sur {len(ref)}")
    r.append(f"sans dossier AN : {int((~ref.a_dossier_an).sum())} lois de référence")
    r.append(
        "indice (lois) : "
        + ", ".join(
            f"{k} {v:.2f}"
            for k, v in ref.saillance_indice.describe()[["min", "25%", "50%", "75%", "max"]].items()
        )
    )
    r.append(
        "classes (lois) : "
        + ", ".join(
            f"{int(k)} : {v}" for k, v in ref.saillance_classe.value_counts().sort_index().items()
        )
    )
    return r


def executer(donnees: Path, cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    s = cfg["saillance"]
    cols = [
        "id", "source", "type_disposition", "type_texte", "version", "couche", "exclusion",
        "texte_id", "dossier_id", "texte_promulgue_id", "nb_identiques", "recours_49_3", "date",
    ]  # fmt: skip
    disp = pd.read_parquet(donnees / cfg["normalisation"]["sortie"], columns=cols)
    an_dir = donnees / cfg["collecte"]["an"]["dossier_interim"]
    actes = pd.read_parquet(
        an_dir / "actes.parquet",
        columns=["dossier_uid", "code_acte", "type_acte", "date_acte", "vote_refs"],
    )
    scrutins = pd.read_parquet(an_dir / "scrutins.parquet", columns=["uid", "type_vote_code"])
    sen_dir = donnees / cfg["collecte"]["senat"]["dossier_interim"] / "dosleg"
    lois_senat = pd.read_parquet(
        sen_dir / "loi.parquet",
        columns=["signet", "signetalt", "numero", "saisine_date", "saisine_par"],
    )
    jorf = pd.read_parquet(
        donnees / cfg["collecte"]["jorf"]["dossier_interim"] / "textes.parquet",
        columns=["cid", "nature", "num"],
    )
    jorf = jorf[jorf.nature.str.startswith("LOI", na=False)]
    dossiers_an = pd.read_parquet(an_dir / "dossiers.parquet", columns=["uid", "code_loi"])

    an, senat = liens_dossiers(disp, dossiers_an, lois_senat, jorf, s["types_lois"])
    unite = affecter_unites(disp, an, senat, jorf, s["types_lois"])
    unites = indicateurs(disp, unite, an, senat, actes, scrutins, lois_senat)

    # lois de référence : promulguées après le début de la période, au moins un article non exclu
    lois_ref = unite_loi(
        disp[
            disp.couche.eq(1)
            & disp.type_texte.isin(s["types_lois"])
            & disp.exclusion.isna()
            & (disp.date >= str(cfg["periode"]["debut"]))
        ].texte_id,
        jorf,
    ).unique()
    reference = unites.unite_id.isin(lois_ref)
    unites = calculer_indice(
        unites, reference, s["poids"], s["quantiles_classes"], s["min_composantes"]
    )
    unites["type_unite"] = np.where(unites.unite_id.str.startswith("dossier:"), "dossier", "loi")

    rattache = pd.DataFrame({"id": disp.id, "unite_id": unite}).dropna()
    return unites, rattache, resume(unites, unite)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    s = cfg["saillance"]
    unites, rattache, lignes = executer(args.donnees, cfg)
    for cle, df in (("sortie_textes", unites), ("sortie_dispositions", rattache)):
        sortie = args.donnees / s[cle]
        sortie.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(sortie, index=False)
    journal = RACINE / s["journal"]
    journal.parent.mkdir(exist_ok=True)
    journal.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("\n".join(lignes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
