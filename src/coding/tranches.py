"""Tranches de production : un dossier de codage par groupe de textes et par année (session 14).

Écrit `<donnees>/<codage.dossier>/<groupe>_<année>/dispositions.parquet` (non versionné) pour
les dispositions de couche 1 non exclues, avec les mêmes champs que le pilote et la
validation, puis `code_batch --run <groupe>_<année>` les code (estimation, accord, envoi).

Groupes (ordre du CLAUDE.md : lois et ordonnances année par année, puis décrets) :
    lois      lois, lois organiques et constitutionnelles, projets de loi initiaux, ordonnances ;
    decrets   décrets réglementaires.
L'année est celle de la colonne `date` (signature, ou dépôt pour un projet de loi).

Usage :
    uv run python -m src.coding.tranches lois [--annees 2017-2026] [--ecraser]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from src.analysis.statistiques import strate
from src.coding.pilote import CHAMPS_MESSAGE
from src.normalize.commun import RACINE, charger_config

GROUPES = {
    "lois": [
        "loi", "loi_organique", "loi_constitutionnelle", "projet_de_loi",
        "projet_de_loi_organique", "projet_de_loi_constitutionnelle", "ordonnance",
    ],
    "decrets": ["decret"],
}  # fmt: skip


def lire(dispositions: Path, groupe: str) -> pd.DataFrame:
    """Dispositions de couche 1 non exclues du groupe, avec l'année et la strate."""
    filtre = [("couche", "=", 1), ("type_texte", "in", GROUPES[groupe])]
    cols = sorted(set(CHAMPS_MESSAGE) | {"exclusion", "date"})
    t = pq.read_table(dispositions, columns=cols, filters=filtre).to_pandas()
    t = t[t.exclusion.isna()].copy()
    t["annee"] = t.date.astype(str).str[:4].astype(int)
    t["strate"] = strate(t)
    return t


def ecrire(t: pd.DataFrame, groupe: str, annees, dossier_codage: Path, ecraser=False) -> dict:
    """Un `dispositions.parquet` par année ; refuse d'écraser une tranche déjà préparée."""
    faits = {}
    for a in annees:
        x = t[t.annee == a]
        if x.empty:
            continue
        sortie = dossier_codage / f"{groupe}_{a}" / "dispositions.parquet"
        if sortie.exists() and not ecraser:
            raise FileExistsError(f"{sortie} existe déjà (--ecraser pour le remplacer)")
        sortie.parent.mkdir(parents=True, exist_ok=True)
        x = x[CHAMPS_MESSAGE + ["strate"]].sort_values("id").reset_index(drop=True)
        x.to_parquet(sortie, index=False)
        faits[f"{groupe}_{a}"] = len(x)
    return faits


def _annees(s: str) -> list[int]:
    debut, _, fin = s.partition("-")
    return list(range(int(debut), int(fin or debut) + 1))


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("groupe", choices=sorted(GROUPES))
    p.add_argument("--annees", default="2017-2026", help="ex. 2017-2026 ou 2019")
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    p.add_argument("--ecraser", action="store_true")
    args = p.parse_args(argv)
    cfg = charger_config()
    t = lire(args.donnees / cfg["normalisation"]["sortie"], args.groupe)
    faits = ecrire(
        t, args.groupe, _annees(args.annees), args.donnees / cfg["codage"]["dossier"], args.ecraser
    )
    for run, n in faits.items():
        print(f"{run} : {n} dispositions")
    print(f"total : {sum(faits.values())} dispositions en {len(faits)} tranches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
