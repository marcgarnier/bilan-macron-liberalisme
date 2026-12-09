"""Statistiques descriptives de la table des dispositions (session 05).

Volumes par couche, type, année et gouvernement ; longueur des dispositions ; répartition de
la saillance objective. Tout est recalculé depuis `data/processed/` : aucun chiffre saisi à
la main. Écrit `docs/statistiques_descriptives.md` et la table des longueurs
(`data/processed/longueurs.parquet`, une ligne par disposition), réutilisée par l'estimation
des coûts.

Usage :
    uv run python -m src.analysis.statistiques [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

from src.normalize.commun import RACINE, charger_config

STRATES = {
    "loi": "lois (y compris organiques et constitutionnelles)",
    "projet_initial": "projets de loi initiaux",
    "ordonnance": "ordonnances",
    "decret": "décrets réglementaires",
    "amendement_an": "amendements de l'Assemblée nationale",
    "amendement_senat": "amendements du Sénat",
}
COLONNES_META = [
    "id", "source", "type_disposition", "type_texte", "version", "couche", "date",
    "gouvernement", "exclusion", "texte_id",
]  # fmt: skip


def strate(df: pd.DataFrame) -> pd.Series:
    """Strate de coût : type de disposition × source (6 valeurs)."""
    s = pd.Series("loi", index=df.index, dtype="object")
    s[df.type_texte.eq("ordonnance")] = "ordonnance"
    s[df.type_texte.eq("decret")] = "decret"
    s[df.version.eq("initiale")] = "projet_initial"
    amd = df.type_disposition.eq("amendement")
    s[amd & df.source.eq("an")] = "amendement_an"
    s[amd & df.source.eq("senat")] = "amendement_senat"
    return s


def longueurs(chemin: Path) -> pd.DataFrame:
    """Longueurs en caractères des champs de texte (lues colonne par colonne, sans pandas)."""
    t = pq.read_table(chemin, columns=["id", "texte", "expose", "texte_titre", "numero_article",
                                       "article_vise"])  # fmt: skip
    out = {"id": t["id"].to_pandas()}
    for c in ["texte", "expose", "texte_titre", "numero_article", "article_vise"]:
        out["n_" + c] = pc.fill_null(pc.utf8_length(t[c]), 0).to_pandas()
    return pd.DataFrame(out)


def md(df: pd.DataFrame, index: bool = True) -> str:
    """Tableau Markdown sans dépendance supplémentaire."""
    d = df.reset_index() if index else df
    cols = ["" if str(c) in ("index", "level_0") else str(c) for c in d.columns]
    lignes = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for row in d.itertuples(index=False):
        lignes.append("| " + " | ".join(fmt(v) for v in row) + " |")
    return "\n".join(lignes)


def fmt(v) -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    if isinstance(v, float) and not v.is_integer() and abs(v) < 100:
        return f"{v:,.2f}".replace(",", " ").replace(".", ",")
    if isinstance(v, float) and not v.is_integer():
        return f"{v:,.0f}".replace(",", " ")
    if isinstance(v, int | float):
        return f"{int(v):,}".replace(",", " ")
    return str(v)


def distribution(s: pd.Series) -> pd.Series:
    q = s.quantile([0.5, 0.9, 0.99]).to_numpy()
    return pd.Series(
        {
            "n": len(s),
            "moyenne": s.mean(),
            "médiane": q[0],
            "p90": q[1],
            "p99": q[2],
            "max": s.max(),
        }
    )


def rapport(
    meta: pd.DataFrame,
    lon: pd.DataFrame,
    unites: pd.DataFrame,
    rattache: pd.DataFrame,
    gouvernements: list[dict],
) -> list[str]:
    m = meta.merge(lon, on="id")
    m["strate"] = strate(m)
    m["annee"] = m.date.str[:4]
    m["a_coder"] = m.exclusion.isna()
    m["n_texte_total"] = m.n_texte + m.n_expose
    g = m[m.a_coder]

    out = ["# Statistiques descriptives de la table des dispositions", ""]
    out += [
        "Document généré par `src/analysis/statistiques.py` (session 05) à partir de "
        "`data/processed/dispositions.parquet` ; ne pas le modifier à la main. « À coder » = "
        "disposition non exclue (colonne `exclusion` nulle). Les amendements identiques sont "
        "fusionnés (une ligne par groupe).",
        "",
        "## Volumes par couche et par type",
        "",
    ]
    v = (
        m.groupby(["couche", "strate"])
        .agg(
            dispositions=("id", "size"), a_coder=("a_coder", "sum"), textes=("texte_id", "nunique")
        )
        .reset_index()
    )
    v["strate"] = v.strate.map(STRATES)
    out += [md(v, index=False), ""]

    out += ["## Exclusions (motif retenu en premier)", ""]
    e = m.groupby(["couche", m.exclusion.fillna("(aucune : à coder)")]).size().rename("n")
    out += [md(e.reset_index().rename(columns={"exclusion": "motif"}), index=False), ""]

    out += ["## Dispositions à coder par année (date du texte ou de dépôt)", ""]
    a = g.pivot_table(index="annee", columns="strate", values="id", aggfunc="size", fill_value=0)
    a = a.reindex(columns=[c for c in STRATES if c in a.columns])
    a["total"] = a.sum(axis=1)
    out += [md(a.rename(columns=STRATES)), ""]

    out += ["## Dispositions à coder par gouvernement", ""]
    gv = g.assign(gouvernement=g.gouvernement.fillna("(avant le 15 mai 2017 ou sans date)"))
    p = gv.pivot_table(
        index="gouvernement", columns="strate", values="id", aggfunc="size", fill_value=0
    )
    ordre = [x["nom"] for x in gouvernements] + ["(avant le 15 mai 2017 ou sans date)"]
    p = p.reindex([x for x in ordre if x in p.index])
    p = p.reindex(columns=[c for c in STRATES if c in p.columns])
    p["total"] = p.sum(axis=1)
    out += [md(p.rename(columns=STRATES)), ""]

    out += [
        "## Longueur des dispositions à coder (caractères)",
        "",
        "Texte de la disposition seul ; pour les amendements, l'exposé sommaire est compté à part.",
        "",
    ]
    d1 = g.groupby("strate").n_texte.apply(distribution).unstack()
    d1.index = d1.index.map(STRATES)
    out += [md(d1), ""]
    am = g[g.type_disposition.eq("amendement")]
    d2 = am.groupby("strate").n_expose.apply(distribution).unstack()
    d2.index = d2.index.map(STRATES)
    out += ["Exposé sommaire des amendements :", "", md(d2), ""]
    total = g.groupby("strate").n_texte_total.sum().rename("caractères (texte + exposé)")
    total.index = total.index.map(STRATES)
    out += [md(total.to_frame()), ""]

    out += ["## Saillance objective (lois de référence, D-017)", ""]
    ref = unites[unites.reference]
    q = ref[["n_amendements", "jours_seance", "saillance_indice"]].describe().T
    out += [md(q[["count", "mean", "50%", "max"]].rename(columns={"50%": "médiane"})), ""]
    binaires = pd.DataFrame(
        {
            "lois": {
                c: int(ref[c].fillna(False).astype(bool).sum())
                for c in ["scrutin_solennel", "saisine_cc", "recours_49_3"]
            }
        }
    )
    out += [md(binaires), ""]
    cl = ref.saillance_classe.value_counts().sort_index().rename("lois")
    out += [md(cl.to_frame()), ""]
    r = rattache.merge(m[["id", "strate", "a_coder"]], on="id").merge(
        unites[["unite_id", "saillance_classe"]], on="unite_id"
    )
    r = r[r.a_coder & r.strate.isin(["loi", "projet_initial"])]
    out += [
        "Articles à coder des lois et projets initiaux par classe de saillance (provisoire) :",
        "",
        md(r.groupby("saillance_classe").size().rename("articles").to_frame()),
        "",
    ]
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    chemin = args.donnees / cfg["normalisation"]["sortie"]
    meta = pd.read_parquet(chemin, columns=COLONNES_META)
    lon = longueurs(chemin)
    lon.to_parquet(args.donnees / "data/processed/longueurs.parquet", index=False)
    unites = pd.read_parquet(args.donnees / cfg["saillance"]["sortie_textes"])
    rattache = pd.read_parquet(args.donnees / cfg["saillance"]["sortie_dispositions"])
    out = rapport(meta, lon, unites, rattache, cfg["gouvernements"])
    sortie = RACINE / "docs" / "statistiques_descriptives.md"
    sortie.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"écrit : {sortie.relative_to(RACINE)} ({len(out)} lignes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
