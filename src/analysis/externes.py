"""Comparaison aux indices externes (session 19, DECISIONS D-047 ; codebook, § 11, point 6).

Nos indices (D-045) mesurent le sens des changements adoptés une année donnée (un flux) ;
les indices externes mesurent un niveau. On compare donc notre indice d'une année au
changement annuel de l'indice externe, orienté pour que « plus libéral » soit positif :

- OCDE, protection de l'emploi (EPL_OV, échelle 0–6, version 4) : baisse = plus libéral ;
- OCDE, réglementation des marchés de produits (PMR, 2018 et 2023 seulement) : baisse =
  plus libéral ;
- V-Dem, indice des libertés civiles (v2x_civlib, 0–1, republié par Our World in Data) :
  hausse = plus libéral.

Fichiers bruts (hors Git) dans `data/raw/externes/` : `epl.csv` (API SDMX de l'OCDE,
DSD_EPL@DF_EPL), `pmr.csv` (DSD_PMR@DF_PMR), `vdem_civlib_owid.csv`.

Usage :
    uv run python -m src.analysis.externes
Sortie : `analysis/indices/externes.csv` et `analysis/indices/rapport_externes.md`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from src.normalize.commun import RACINE

EXTERNES = "data/raw/externes"
# Cas témoin : ordonnances « travail » de septembre 2017 et leur loi de ratification, seule
# baisse de l'EPL française sur la période (2017 → 2018).
CAS_TEMOIN = r"Ordonnance n° 2017-138[5-9] |LOI n° 2018-217 "


def cas_temoin(codes: pd.DataFrame) -> pd.DataFrame:
    """Indice économique par texte du cas témoin, plus la ligne « ensemble »."""
    s = codes[codes.texte_titre.str.contains(CAS_TEMOIN, na=False)].copy()
    s["texte"] = s.texte_titre.str.extract(r"^(LOI n° [\d-]+|Ordonnance n° [\d-]+)")[0]
    s["v"] = s.dir_economique * s.int_economique

    def agr(g):
        d = g.dir_economique
        return pd.Series(
            {"articles": len(g), "touches": int(d.notna().sum()), "plus": int((d == 1).sum()),
             "moins": int((d == -1).sum()), "indice": g.v.mean()}
        )  # fmt: skip

    t = s.groupby("texte").apply(agr, include_groups=False)
    t.loc["ensemble"] = agr(s)
    return t


def epl(chemin: Path) -> pd.Series:
    e = pd.read_csv(chemin)
    f = e[(e.REF_AREA == "FRA") & (e.MEASURE == "EPL_OV") & (e.VERSION == "VERSION4")]
    return f.set_index("TIME_PERIOD").OBS_VALUE.sort_index().rename("epl")


def pmr(chemin: Path) -> pd.Series:
    e = pd.read_csv(chemin)
    f = e[(e.REF_AREA == "FRA") & (e.MEASURE == "PMR")]
    return f.set_index("TIME_PERIOD").OBS_VALUE.sort_index().rename("pmr")


def vdem(chemin: Path) -> pd.Series:
    e = pd.read_csv(chemin)
    f = e[e.code == "FRA"]
    return f.set_index("year").civ_libs_vdem__estimate_best.sort_index().rename("vdem_civlib")


def nos_indices(chemin: Path) -> pd.DataFrame:
    """Indice de base par année (D-045), une colonne par dimension."""
    i = pd.read_csv(chemin)
    i = i[(i.variante == "base") & (i.periode == "annee")]
    t = i.pivot_table(index="valeur", columns="dimension", values="indice")
    t.index = t.index.astype(int)
    return t


def assembler(nos: pd.DataFrame, e: pd.Series, v: pd.Series) -> pd.DataFrame:
    """Une ligne par année : nos indices, niveaux externes et variations orientées."""
    t = nos.join(e.rename("epl"), how="left").join(v.rename("vdem_civlib"), how="left")
    t["delta_epl_liberal"] = -e.diff().reindex(t.index)
    t["delta_vdem_liberal"] = v.diff().reindex(t.index)
    return t


def correlations(t: pd.DataFrame) -> dict:
    return {
        "economique~delta_epl": t.economique.corr(t.delta_epl_liberal),
        "libertes_publiques~delta_vdem": t.libertes_publiques.corr(t.delta_vdem_liberal),
        "n_annees_epl": int(t[["economique", "delta_epl_liberal"]].dropna().shape[0]),
        "n_annees_vdem": int(t[["libertes_publiques", "delta_vdem_liberal"]].dropna().shape[0]),
    }


def rapport(t: pd.DataFrame, p: pd.Series, cor: dict, nos_pmr: float, cas: pd.DataFrame) -> str:
    f = lambda x, n=2: "" if pd.isna(x) else f"{round(x, n) + 0.0:+.{n}f}"  # noqa: E731
    g = lambda x, n=2: "" if pd.isna(x) else f"{x:.{n}f}"  # noqa: E731
    out = [
        "# Comparaison aux indices externes",
        "",
        "Calculé par `src/analysis/externes.py` (DECISIONS D-047). Notre indice mesure le sens "
        "des changements adoptés dans l'année ; il se compare à la **variation** annuelle des "
        "indices externes, orientée pour que « plus libéral » soit positif.",
        "",
        "| année | économie (nous) | EPL OCDE | variation EPL (libérale +) "
        "| libertés publiques (nous) | V-Dem libertés civiles | variation V-Dem |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for a, r in t.iterrows():
        out.append(
            f"| {a} | {f(r.economique)} | {g(r.epl)} | {f(r.delta_epl_liberal)} | "
            f"{f(r.libertes_publiques)} | {g(r.vdem_civlib, 3)} | {f(r.delta_vdem_liberal, 3)} |"
        )
    out += [
        "",
        f"- Corrélation économie / variation EPL : {f(cor['economique~delta_epl'])} "
        f"({cor['n_annees_epl']} années).",
        f"- Corrélation libertés publiques / variation V-Dem : "
        f"{f(cor['libertes_publiques~delta_vdem'])} ({cor['n_annees_vdem']} années).",
        f"- PMR OCDE (marchés de produits) : {p.get(2018, float('nan')):.2f} en 2018, "
        f"{p.get(2023, float('nan')):.2f} en 2023 (baisse = plus libéral) ; notre indice "
        f"économique moyen 2018–2023 : {f(nos_pmr)}.",
        "",
        "## Cas témoin : ordonnances « travail » de 2017",
        "",
        "Seule baisse de l'EPL française sur la période. Codes économiques du LLM :",
        "",
        "| texte | articles | touchés | +1 | −1 | indice |",
        "| --- | --- | --- | --- | --- | --- |",
        *[
            f"| {i} | {int(r.articles)} | {int(r.touches)} | {int(r.plus)} | {int(r.moins)} | "
            f"{f(r.indice)} |"
            for i, r in cas.iterrows()
        ],  # fmt: skip
        "",
        "Limites : peu d'années ; les indices externes ne couvrent qu'une partie de chaque "
        "dimension (licenciement, marchés de produits, libertés civiles) et changent "
        "rarement ; nos indices portent sur tous les articles adoptés. La comparaison "
        "vérifie la cohérence des tendances, pas la mesure.",
    ]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = ap.parse_args(argv)
    brut = args.donnees / EXTERNES
    sortie = RACINE / "analysis" / "indices"
    nos = nos_indices(sortie / "indices.csv")
    t = assembler(nos, epl(brut / "epl.csv"), vdem(brut / "vdem_civlib_owid.csv"))
    p = pmr(brut / "pmr.csv")
    cas = cas_temoin(pd.read_parquet(args.donnees / "data/processed/codes_lois.parquet"))
    cor = correlations(t)
    nos_pmr = t.loc[2018:2023, "economique"].mean()
    t.round(4).to_csv(sortie / "externes.csv", encoding="utf-8")
    (sortie / "rapport_externes.md").write_text(rapport(t, p, cor, nos_pmr, cas), encoding="utf-8")
    print(f"{len(t)} années → {sortie / 'rapport_externes.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
