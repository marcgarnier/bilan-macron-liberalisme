"""Données de la page « Fiabilité et limites » (session 25, DECISIONS D-053).

Calcule, à partir du fichier humain de l'échantillon de test (`validation/test.xlsx`) et des
réponses de l'IA sans décrets (`resultats_sans_decrets.jsonl`, D-045), données locales non
versionnées, des fichiers versionnés dans `site/fiabilite/` : la CI, qui n'a pas ces données,
ne relance pas ce script.

- `accord.csv` : accord brut et alpha de Krippendorff par variable, avec l'IC à 95 % de
  l'alpha (bootstrap des articles) et son niveau au regard des seuils du protocole ;
- `confusion.csv` : sens donné par le chercheur et par l'IA, par dimension (effectifs) ;
- `comparaison.csv` : sur le même échantillon, indice calculé avec les codes de l'IA et avec
  ceux du chercheur, par dimension ;
- `confiance.csv` : accord sur le sens selon la confiance déclarée par l'IA, sur les couples
  (article, dimension) que l'un des deux codeurs au moins juge touchés ;
- `biais.csv` : par dimension, gouvernement et type de texte, accord sur le sens et écart
  moyen IA − chercheur (direction × intensité), IC 95 % par bootstrap des articles, comme
  dans le rapport de validation (`src.validation.score_validation.biais`) ;
- `chiffres.json` : effectifs, erreurs graves et mineures, seuils.

Seuls des agrégats sont publiés, jamais les codes d'un article de l'échantillon (D-052).

Usage :
    uv run python -m src.site.fiabilite [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.normalize.commun import RACINE, charger_config
from src.site.donnees import DIMENSIONS, csv
from src.validation import metriques as mq
from src.validation.commun import DIRECTIONS, ECHELLE_1_3, PERTINENCE

# Variables publiées : (variable, libellé, niveau de l'alpha, valeurs).
VARIABLES = [
    ("pertinent", "Pertinence (l'article touche-t-il une dimension ?)", "nominal", PERTINENCE),
    ("dir_economique", "Sens, dimension économique", "nominal", DIRECTIONS),
    ("dir_libertes_publiques", "Sens, libertés publiques", "nominal", DIRECTIONS),
    ("dir_societale", "Sens, dimension sociétale", "nominal", DIRECTIONS),
    ("saillance", "Saillance (importance de la mesure)", "ordinal", ECHELLE_1_3),
]
GROUPES = {"dimension": "Dimension", "gouvernement": "Gouvernement", "type": "Type de texte"}
TYPES = {"loi": "Loi", "ordonnance": "Ordonnance", "projet_initial": "Projet de loi initial"}
LIBELLES_DIM = {"economique": "Économique", "libertes_publiques": "Libertés publiques",
                "societale": "Sociétale"}  # fmt: skip
SENS = {"+1": "libéral", "-1": "non libéral", "0": "sans direction nette", "NC": "non touchée"}


def niveau(alpha: float, seuils: dict) -> str:
    """Niveau d'un alpha au regard des seuils du protocole (codebook, section 12)."""
    if pd.isna(alpha):
        return "non défini"
    if alpha >= seuils["alpha"]:
        return "suffisant"
    if alpha >= seuils["alpha_provisoire"]:
        return "provisoire"
    return "insuffisant"


def _paires(t: pd.DataFrame, var: str) -> tuple[list, list]:
    a, b = t[f"{var}_h"], t[f"{var}_l"]
    if var == "saillance":  # comparée sur les articles pertinents des deux côtés (comme le rapport)
        garde = t.pertinent_h.eq("oui") & t.pertinent_l.eq("oui")
        a, b = a[garde], b[garde]
    nett = lambda x: None if pd.isna(x) else x  # noqa: E731
    return [nett(x) for x in a], [nett(x) for x in b]


def accord(t: pd.DataFrame, seuils: dict, reps: int, graine: int) -> pd.DataFrame:
    """Accord brut, alpha et IC 95 % de l'alpha (bootstrap percentile des articles)."""
    out = []
    for i, (var, lib, niv, valeurs) in enumerate(VARIABLES):
        a, b = _paires(t, var)
        paires = [(x, y) for x, y in zip(a, b, strict=True) if x is not None and y is not None]
        alpha = mq.alpha_krippendorff([a, b], niv, valeurs)
        aa, bb = np.array(a, dtype=object), np.array(b, dtype=object)
        bas, haut = mq.bootstrap_ic(
            lambda idx: mq.alpha_krippendorff([list(aa[idx]), list(bb[idx])], niv, valeurs),  # noqa: B023
            len(a), reps, graine + i,
        )  # fmt: skip
        out.append({"variable": var, "libelle": lib, "n": len(paires),
                    "accord_brut": float(np.mean([x == y for x, y in paires])),
                    "alpha": alpha, "alpha_bas": bas, "alpha_haut": haut,
                    "niveau": niveau(alpha, seuils)})  # fmt: skip
    return pd.DataFrame(out)


def confusion(t: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par dimension, sens du chercheur et sens de l'IA, avec l'effectif."""
    lignes = []
    for d in DIMENSIONS:
        c = pd.crosstab(t[f"dir_{d}_h"], t[f"dir_{d}_l"]).reindex(
            index=DIRECTIONS, columns=DIRECTIONS, fill_value=0
        )
        for h in DIRECTIONS:
            for ia in DIRECTIONS:
                lignes.append({"dimension": d, "dimension_libelle": LIBELLES_DIM[d],
                               "humain": SENS[h], "ia": SENS[ia], "n": int(c.loc[h, ia]),
                               "accord": h == ia})  # fmt: skip
    return pd.DataFrame(lignes)


def comparaison(t: pd.DataFrame) -> pd.DataFrame:
    """Indice (moyenne de direction × intensité sur les articles touchés) avec les codes de
    l'IA et avec ceux du chercheur, sur les mêmes articles."""
    lignes = []
    for d in DIMENSIONS:
        x = {"dimension": d, "dimension_libelle": LIBELLES_DIM[d]}
        for s, qui in (("_l", "ia"), ("_h", "humain")):
            touche = t[f"dir_{d}{s}"].isin(["+1", "0", "-1"])
            x[f"n_{qui}"] = int(touche.sum())
            x[f"indice_{qui}"] = (
                float(t.loc[touche, f"signe_{d}{s}"].mean()) if touche.any() else np.nan
            )
        lignes.append(x)
    return pd.DataFrame(lignes)


def par_confiance(t: pd.DataFrame) -> pd.DataFrame:
    """Accord sur le sens selon la confiance de l'IA (1 à 3), sur les couples (article,
    dimension) que l'un des deux codeurs au moins juge touchés."""
    parts = []
    for d in DIMENSIONS:
        h, m = t[f"dir_{d}_h"], t[f"dir_{d}_l"]
        garde = (h != "NC") | (m != "NC")
        parts.append(pd.DataFrame({"confiance": t.confiance_l[garde], "accord": (h == m)[garde]}))
    p = pd.concat(parts)
    g = p.groupby("confiance").accord.agg(["size", "mean"]).reset_index()
    return g.rename(columns={"size": "n", "mean": "accord"}).astype({"confiance": int})


def biais(t: pd.DataFrame, reps: int, graine: int) -> pd.DataFrame:
    """Accord et écart signé IA − chercheur par groupe, avec IC (même calcul que le rapport)."""
    from src.validation.score_validation import biais as calcul
    from src.validation.score_validation import format_long

    long = format_long(t)
    out = []
    for g, lib in GROUPES.items():
        if g not in long.columns or long[g].isna().all():
            continue
        b = calcul(long, g, reps, graine).rename(columns={g: "modalite"})
        b.insert(0, "groupe", g)
        b.insert(1, "groupe_libelle", lib)
        b["accord_bas"], b["accord_haut"] = zip(*b.pop("accord_ic"), strict=True)
        b["ecart_bas"], b["ecart_haut"] = zip(*b.pop("ecart_ic"), strict=True)
        b = b.drop(columns=["diff_ic"])
        if g == "dimension":
            b["modalite"] = b.modalite.map(LIBELLES_DIM)
        elif g == "type":
            b["modalite"] = b.modalite.map(lambda x: TYPES.get(x, x))
        out.append(b)
    return pd.concat(out, ignore_index=True)


def chiffres(t: pd.DataFrame, n_rendu: int, cfg: dict) -> dict:
    from src.validation.score_validation import erreurs

    e = erreurs(t)
    s = cfg["validation"]["seuils"]
    return {"n": len(t), "n_echantillon": n_rendu,
            "graves": int(e.grave.sum()), "part_graves": float(e.grave.mean()),
            "mineures": int(e.mineure.sum()), "part_mineures": float(e.mineure.mean()),
            "seuil_alpha": s["alpha"], "seuil_alpha_provisoire": s["alpha_provisoire"],
            "seuil_graves": s["erreurs_graves"],
            "repetitions": cfg["validation"]["bootstrap"]["repetitions"]}  # fmt: skip


def table_test(cfg: dict, donnees: Path) -> tuple[pd.DataFrame, int]:
    """Codes du chercheur et de l'IA sur le test sans décrets, avec les strates de la clé."""
    from src.validation.commun import codes_llm, lire_jsonl
    from src.validation.export_validation import chemins
    from src.validation.score_validation import ajouter_signes, controler

    cle = pd.read_parquet(chemins(cfg, donnees, "test")["cle"])
    _, humain = controler(RACINE / cfg["validation"]["dossier"] / "test.xlsx", cle, "test", cfg)
    llm = codes_llm(lire_jsonl(donnees / "data/interim/codage/test/resultats_sans_decrets.jsonl"))
    t = humain.merge(llm, on="id", suffixes=("_h", "_l"))
    t = t.merge(cle.drop(columns=["empreinte"]), on=["item", "id"])
    return ajouter_signes(ajouter_signes(t, "_h"), "_l"), len(humain)


def ecrire(cfg: dict, t: pd.DataFrame, n_rendu: int, sortie: Path) -> Path:
    v = cfg["validation"]
    reps, graine = v["bootstrap"]["repetitions"], v["bootstrap"]["graine"]
    sortie.mkdir(parents=True, exist_ok=True)
    arrondi = lambda x: x.round(4)  # noqa: E731
    csv(arrondi(accord(t, v["seuils"], reps, graine)), sortie / "accord.csv")
    csv(confusion(t), sortie / "confusion.csv")
    csv(arrondi(comparaison(t)), sortie / "comparaison.csv")
    csv(arrondi(par_confiance(t)), sortie / "confiance.csv")
    csv(arrondi(biais(t, reps, graine)), sortie / "biais.csv")
    (sortie / "chiffres.json").write_text(
        json.dumps(chiffres(t, n_rendu, cfg), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    return sortie


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    t, n_rendu = table_test(cfg, args.donnees)
    dossier = ecrire(cfg, t, n_rendu, RACINE / cfg["site"]["dossier"] / "fiabilite")
    print(f"{len(t)} articles du test → {dossier} : accord, confusion, comparaison, "
          "confiance, biais, chiffres")  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
