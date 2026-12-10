"""Indices corrigés par l'échantillon humain : estimateur DSL (session 19, DECISIONS D-046).

« Design-based supervised learning » (Egami et al., 2023) : les codes du LLM couvrent tous
les articles ; l'échantillon de test, tiré au hasard avec des probabilités connues et codé à
l'aveugle par le chercheur, corrige leur erreur moyenne. Pour chaque article i :

    ψ_i = Ŷ_i + (R_i / π_i) · (Y_i − Ŷ_i)

où Ŷ est le code du LLM, Y celui du chercheur, R_i = 1 si l'article est dans le test et
π_i sa probabilité d'y être (100 articles par type de texte, D-037). La moyenne des ψ est
sans biais pour la moyenne humaine, quelle que soit la qualité du LLM ; l'incertitude vient
surtout du petit nombre d'articles codés à la main.

L'indice étant un ratio (somme de direction × intensité sur le nombre d'articles qui
touchent la dimension, D-045), numérateur et dénominateur sont corrigés séparément ; l'IC
95 % vient de la linéarisation du ratio.

Usage :
    uv run python -m src.analysis.dsl
Sortie : `analysis/indices/dsl.csv` et `analysis/indices/rapport_dsl.md` (versionnés).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.analysis.indices import DIMENSIONS
from src.analysis.statistiques import strate
from src.normalize.commun import RACINE, charger_config
from src.validation.score_validation import controler

BASE_TIRAGE = "data/interim/dispositions_avant_D040.parquet"  # base du tirage du test


def _dir_humain(x):
    s = str(x).strip().replace("+", "")
    return None if s in ("", "NC", "nan", "None") else int(float(s))


def humain(cfg: dict, donnees: Path) -> pd.DataFrame:
    """Codes du chercheur au test : direction (None si NC ou non pertinent) et intensité."""
    cle = pd.read_parquet(donnees / cfg["validation"]["dossier_cles"] / "test_cle.parquet")
    _, h = controler(RACINE / cfg["validation"]["dossier"] / "test.xlsx", cle, "test", cfg)
    out = pd.DataFrame({"id": h.id})
    pert = h.pertinent.astype(str).eq("oui")
    for d in DIMENSIONS:
        dirs = h[f"dir_{d}"].map(_dir_humain).where(pert, None)
        out[f"h_dir_{d}"] = dirs
        out[f"h_int_{d}"] = (
            pd.to_numeric(h[f"int_{d}"], errors="coerce").fillna(0).where(dirs.notna(), 0)
        )
    return out


def probabilites(cfg: dict, donnees: Path) -> dict:
    """π par strate : articles tirés par strate / articles de couche 1 non exclus de la base
    de tirage (table d'avant les exclusions D-040, état au moment du tirage du test)."""
    v = cfg["validation"]
    base = donnees / BASE_TIRAGE
    if not base.exists():
        base = donnees / cfg["normalisation"]["sortie"]
    t = pq.read_table(
        base,
        columns=["couche", "exclusion", "type_disposition", "type_texte", "version", "source"],
    ).to_pandas()
    t = t[(t.couche == 1) & t.exclusion.isna()]
    n = t.groupby(strate(t)).size()
    return {s: v["tailles"]["test"] * v["parts_types"].get(s, 0) / n[s] for s in n.index}


def estimer(t: pd.DataFrame, d: str) -> dict:
    """DSL du ratio pour une dimension sur une population `t` (colonnes LLM, humain, R, pi)."""
    a_hat = (t[f"dir_{d}"].fillna(0) * t[f"int_{d}"]).to_numpy(float)
    b_hat = t[f"dir_{d}"].notna().to_numpy(float)
    r = t.R.to_numpy(float)
    poids = np.where(r == 1, 1 / t.pi.to_numpy(float), 0.0)
    a = (t[f"h_dir_{d}"].fillna(0) * t[f"h_int_{d}"]).fillna(0).to_numpy(float)
    b = t[f"h_dir_{d}"].notna().to_numpy(float)
    out = {"indice_llm": a_hat[b_hat == 1].mean() if b_hat.sum() else np.nan,
           "indice_dsl": np.nan, "ic_bas": np.nan, "ic_haut": np.nan,
           "n_articles": int(b_hat.sum()), "n_humain": int(r.sum()),
           "n_humain_touche": int((r * b).sum())}  # fmt: skip
    psi_a = a_hat + poids * (a - a_hat)
    psi_b = b_hat + poids * (b - b_hat)
    A, B = psi_a.mean(), psi_b.mean()
    if B <= 0 or len(t) < 2:
        return out
    i = A / B
    et = ((psi_a - i * psi_b) / B).std(ddof=1) / np.sqrt(len(t))
    return out | {"indice_dsl": i, "ic_bas": i - 1.96 * et, "ic_haut": i + 1.96 * et}


def comparaison(c: pd.DataFrame) -> pd.DataFrame:
    """Sur les articles du test : indice du LLM et indice du chercheur, chacun sur les
    articles que ce codeur juge touchés par la dimension (non pondéré)."""
    t = c[c.R == 1]
    lignes = []
    for d in DIMENSIONS:
        llm, hum = t[f"dir_{d}"].notna(), t[f"h_dir_{d}"].notna()
        lignes.append({
            "dimension": d, "n_llm": int(llm.sum()), "n_humain": int(hum.sum()),
            "n_les_deux": int((llm & hum).sum()),
            "indice_llm": (t[f"dir_{d}"] * t[f"int_{d}"])[llm].mean(),
            "indice_humain": (t[f"h_dir_{d}"] * t[f"h_int_{d}"])[hum].mean(),
        })  # fmt: skip
    return pd.DataFrame(lignes)


def preparer(cfg: dict, donnees: Path) -> pd.DataFrame:
    """Codes de production des textes adoptés, avec les codes humains du test et π."""
    c = pd.read_parquet(donnees / "data/processed/codes_lois.parquet")
    c = c[c.adopte].copy()
    h = humain(cfg, donnees)
    c = c.merge(h, on="id", how="left")
    c["R"] = c.id.isin(h.id).astype(int)
    pi = probabilites(cfg, donnees)
    c["pi"] = np.where(c.type_texte.eq("ordonnance"), pi["ordonnance"], pi["loi"])
    return c


def tableau(
    c: pd.DataFrame, seuil: int, periodes=("ensemble", "regime_majoritaire", "gouvernement")
) -> pd.DataFrame:
    """Indices LLM et corrigés ; `estimable` faux si moins de `seuil` articles codés par
    l'humain touchent la dimension dans la période (estimation corrigée non publiée)."""
    lignes = []
    c = c.assign(ensemble="2017–2026")
    for p in periodes:
        for v, g in c.groupby(p):
            for d in DIMENSIONS:
                lignes.append({"periode": p, "valeur": v, "dimension": d, **estimer(g, d)})
    res = pd.DataFrame(lignes)
    res["estimable"] = res.n_humain_touche >= seuil
    return res


def rapport(res: pd.DataFrame, comp: pd.DataFrame, ordre_gouv: list[str], seuil: int) -> str:
    noms = {"economique": "Économie", "libertes_publiques": "Libertés publiques",
            "societale": "Sociétal"}  # fmt: skip
    f = lambda x: "" if pd.isna(x) else f"{x:+.2f}"  # noqa: E731
    out = ["# Indices corrigés par l'échantillon humain (DSL)", "",
           "Calculé par `src/analysis/dsl.py` (DECISIONS D-046). Correction des codes du LLM "
           f"par les {int(res.n_humain.max())} articles adoptés de "
           "l'échantillon de test codés à l'aveugle par le chercheur (codeur unique).",
           f"Estimation corrigée publiée seulement si au moins {seuil} articles codés par "
           "l'humain touchent la dimension dans la période (sinon « n.e. », non estimable).", "",
           "## Sur les articles du test : LLM et chercheur", "",
           "| dimension | touchés (LLM) | touchés (humain) | les deux | indice LLM "
           "| indice humain |",
           "| --- | --- | --- | --- | --- | --- |"]  # fmt: skip
    for _, r in comp.iterrows():
        out.append(f"| {noms[r.dimension]} | {r.n_llm} | {r.n_humain} | {r.n_les_deux} | "
                   f"{f(r.indice_llm)} | {f(r.indice_humain)} |")  # fmt: skip
    out.append("")
    for p in ("ensemble", "regime_majoritaire", "gouvernement"):
        out += [f"## Par {p.replace('_', ' ')}", "",
                "| période | dimension | indice LLM | indice corrigé | IC 95 % | articles | "
                "dont codés par l'humain (touchant la dimension) |",
                "| --- | --- | --- | --- | --- | --- | --- |"]  # fmt: skip
        b = res[res.periode == p]
        vals = (
            [g for g in ordre_gouv if g in set(b.valeur)]
            if p == "gouvernement"
            else sorted(set(b.valeur))
        )
        for v in vals:
            for _, r in b[(b.valeur == v) & (b.n_articles > 0)].iterrows():
                corr, ic = "n.e.", ""
                if r.estimable:
                    corr, ic = f(r.indice_dsl), f"[{f(r.ic_bas)} ; {f(r.ic_haut)}]"
                out.append(f"| {v} | {noms[r.dimension]} | {f(r.indice_llm)} | {corr} | {ic} | "
                           f"{r.n_articles} | {r.n_humain} ({r.n_humain_touche}) |")  # fmt: skip
        out.append("")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    c = preparer(cfg, args.donnees)
    seuil = cfg["analyse"]["dsl_min_humain"]
    res = tableau(c, seuil)
    sortie = RACINE / "analysis" / "indices"
    sortie.mkdir(parents=True, exist_ok=True)
    res.round(4).to_csv(sortie / "dsl.csv", index=False, encoding="utf-8")
    ordre = [g["nom"] for g in cfg["gouvernements"]]
    (sortie / "rapport_dsl.md").write_text(
        rapport(res, comparaison(c), ordre, seuil), encoding="utf-8"
    )
    print(f"{len(c)} articles adoptés, dont {int(c.R.sum())} codés par l'humain → {sortie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
