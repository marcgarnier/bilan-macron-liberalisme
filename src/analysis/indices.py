"""Indices de libéralisme par dimension et par période (session 18, DECISIONS D-045).

Indice de base d'une dimension d sur une période p (codebook, section 10), sans pondération
(choix du chercheur) : moyenne de s × k sur les articles adoptés qui touchent la dimension
(direction +1, 0 ou −1 ; NC et non pertinents exclus). Il va de −3 (changements tous très
illibéraux) à +3. La saillance n'est utilisée nulle part (choix du chercheur).

Périmètre : textes adoptés (lois, lois organiques et constitutionnelles, ordonnances) codés
en production (D-041) ; les projets de loi initiaux sont décrits à part. Ni décrets ni
amendements (D-042, D-043).

Variantes de robustesse (codebook, section 11, sans celles qui reposent sur la saillance) :
    confiance3     seuls les codes de confiance 3 (D-039), avec la couverture ;
    direction      s seul, sans l'intensité ;
    hors_conteste  sans les domaines contestés ;
    hors_contrainte sans les contraintes externes (transpositions, décisions de justice).

Usage :
    uv run python -m src.analysis.indices [--donnees DOSSIER]
Sorties : `data/processed/codes_lois.parquet` (hors Git) ; `analysis/indices/` (CSV et
rapport Markdown, versionnés).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.normalize.commun import RACINE, charger_config

DIMENSIONS = ["economique", "libertes_publiques", "societale"]
ADOPTES = ["loi", "loi_organique", "loi_constitutionnelle", "ordonnance"]
PERIODES = ["gouvernement", "annee", "regime_majoritaire"]
META = ["id", "texte_id", "texte_titre", "type_texte", "date", "gouvernement", "legislature",
        "regime_majoritaire"]  # fmt: skip


def _direction(x):
    """+1 / 0 / −1 en entier ; None pour NC ou valeur absente."""
    if x is None or str(x).upper() == "NC":
        return None
    return int(float(str(x).replace("−", "-").replace("+", "")))


def aplatir(enregistrements) -> pd.DataFrame:
    """Une ligne par réponse valide : pertinence, direction et intensité par dimension,
    confiance, domaine contesté, contrainte externe, temporalité."""
    lignes = []
    for e in enregistrements:
        r = e.get("reponse") if e.get("valide") else None
        if not r:
            continue
        x = {
            "id": e["id"],
            "pertinent": bool(r["pertinent"]),
            "confiance": int(r["confiance"]),
            "domaine_conteste": r.get("domaine_conteste") or "aucun",
            "contrainte_externe": r.get("contrainte_externe") or "aucune",
            "temporalite": r.get("temporalite"),
        }
        for d in DIMENSIONS:
            dim = r["dimensions"][d]
            x[f"dir_{d}"] = _direction(dim["direction"]) if r["pertinent"] else None
            x[f"int_{d}"] = int(dim["intensite"]) if x[f"dir_{d}"] is not None else 0
        lignes.append(x)
    return pd.DataFrame(lignes)


def assembler(donnees: Path, cfg: dict) -> pd.DataFrame:
    """Codes de production des tranches `lois_<année>` joints aux métadonnées."""
    base = donnees / cfg["codage"]["dossier"]
    modele = cfg["codage"]["modele_production"]
    enr = []
    for f in sorted(base.glob(f"lois_*/{modele}/resultats.jsonl")):
        enr += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    codes = aplatir(enr)
    if codes.id.duplicated().any():
        raise ValueError("disposition codée deux fois dans les tranches")
    meta = pq.read_table(
        donnees / cfg["normalisation"]["sortie"],
        columns=META,
        filters=[("id", "in", list(codes.id))],
    ).to_pandas()
    t = codes.merge(meta, on="id", how="left", validate="one_to_one")
    t["annee"] = t.date.astype(str).str[:4].astype(int)
    t["adopte"] = t.type_texte.isin(ADOPTES)
    return t


def _variante(t: pd.DataFrame, nom: str) -> pd.DataFrame:
    if nom == "confiance3":
        return t[t.confiance == 3]
    if nom == "hors_conteste":
        return t[t.domaine_conteste == "aucun"]
    if nom == "hors_contrainte":
        return t[t.contrainte_externe == "aucune"]
    return t


def indices(t: pd.DataFrame, periode: str, variante: str = "base") -> pd.DataFrame:
    """Indice, effectif, parts de +1 / 0 / −1 et IC 95 % (normal) par période et dimension."""
    x = _variante(t, variante)
    lignes = []
    for d in DIMENSIONS:
        s = x[x[f"dir_{d}"].notna()]
        val = s[f"dir_{d}"].astype(float)
        if variante != "direction":
            val = val * s[f"int_{d}"]
        for p, v in val.groupby(s[periode]):
            dirs = s.loc[v.index, f"dir_{d}"]
            et = v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else np.nan
            lignes.append({
                "variante": variante, "periode": periode, "valeur": p, "dimension": d,
                "n": len(v), "indice": v.mean(), "ic_bas": v.mean() - 1.96 * et,
                "ic_haut": v.mean() + 1.96 * et, "part_plus": (dirs == 1).mean(),
                "part_zero": (dirs == 0).mean(), "part_moins": (dirs == -1).mean(),
            })  # fmt: skip
    return pd.DataFrame(lignes)


def couverture(t: pd.DataFrame, periode: str) -> pd.DataFrame:
    """Part des articles touchant chaque dimension qui sont de confiance 3."""
    lignes = []
    for d in DIMENSIONS:
        s = t[t[f"dir_{d}"].notna()]
        for p, g in s.groupby(periode):
            lignes.append({"periode": periode, "valeur": p, "dimension": d,
                           "part_confiance3": (g.confiance == 3).mean()})  # fmt: skip
    return pd.DataFrame(lignes)


VARIANTES = ["base", "confiance3", "direction", "hors_conteste", "hors_contrainte"]


def tout_calculer(t: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    adoptes = t[t.adopte]
    ind = pd.concat(
        [indices(adoptes, p, v) for p in PERIODES for v in VARIANTES], ignore_index=True
    )
    cov = pd.concat([couverture(adoptes, p) for p in PERIODES], ignore_index=True)
    return ind, cov


def _f(x, n=2):
    return "" if pd.isna(x) else f"{x:+.{n}f}"


def rapport(t: pd.DataFrame, ind: pd.DataFrame, cov: pd.DataFrame, ordre_gouv: list[str]) -> str:
    a = t[t.adopte]
    noms = {"economique": "Économie", "libertes_publiques": "Libertés publiques",
            "societale": "Sociétal"}  # fmt: skip
    out = [
        "# Indices de libéralisme — textes adoptés (lois et ordonnances)",
        "",
        "Calculé par `src/analysis/indices.py` (DECISIONS D-045). Aucun chiffre saisi à la main.",
        "",
        f"- Articles adoptés codés (réponses valides) : {len(a)} ; pertinents : "
        f"{int(a.pertinent.sum())} ({a.pertinent.mean():.0%}).",
        "- Indice : moyenne de direction × intensité (−3 à +3) sur les articles qui touchent "
        "la dimension ; sans pondération ; IC 95 % (approximation normale).",
        "- Fiabilité : codage par Haiku 5.5 validé par un seul codeur humain (D-038) ; "
        "accord modéré. Une conclusion n'est solide que si la variante « confiance 3 » "
        "va dans le même sens (D-039).",
        "",
    ]
    for periode in PERIODES:
        out += [f"## Par {periode.replace('_', ' ')}", ""]
        for d in DIMENSIONS:
            b = ind[(ind.periode == periode) & (ind.dimension == d)]
            piv = b.pivot_table(index="valeur", columns="variante", values="indice")
            n = b[b.variante == "base"].set_index("valeur").n
            c = cov[(cov.periode == periode) & (cov.dimension == d)].set_index("valeur")
            ordre = (
                [g for g in ordre_gouv if g in piv.index]
                if periode == "gouvernement"
                else sorted(piv.index)
            )
            out += [f"### {noms[d]}", "",
                    "| période | n | indice | IC 95 % | confiance 3 (couverture) | direction seule "
                    "| hors domaines contestés | hors contraintes externes |",
                    "| --- | --- | --- | --- | --- | --- | --- | --- |"]  # fmt: skip
            bb = b[b.variante == "base"].set_index("valeur")
            for v in ordre:
                out.append(
                    f"| {v} | {n.get(v, 0)} | {_f(piv.loc[v].get('base'))} | "
                    f"[{_f(bb.loc[v, 'ic_bas'])} ; {_f(bb.loc[v, 'ic_haut'])}] | "
                    f"{_f(piv.loc[v].get('confiance3'))} ({c.loc[v, 'part_confiance3']:.0%}) | "
                    f"{_f(piv.loc[v].get('direction'))} | {_f(piv.loc[v].get('hors_conteste'))} | "
                    f"{_f(piv.loc[v].get('hors_contrainte'))} |"
                )
            out.append("")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    t = assembler(args.donnees, cfg)
    t.to_parquet(args.donnees / "data/processed/codes_lois.parquet", index=False)
    ind, cov = tout_calculer(t)
    sortie = RACINE / "analysis" / "indices"
    sortie.mkdir(parents=True, exist_ok=True)
    ind.round(4).to_csv(sortie / "indices.csv", index=False, encoding="utf-8")
    cov.round(4).to_csv(sortie / "couverture_confiance3.csv", index=False, encoding="utf-8")
    ordre = [g["nom"] for g in cfg["gouvernements"]]
    (sortie / "rapport.md").write_text(rapport(t, ind, cov, ordre), encoding="utf-8")
    print(f"{len(t)} codes ({int(t.adopte.sum())} adoptés) → {sortie / 'rapport.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
