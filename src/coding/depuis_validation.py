"""Dossier de codage d'un échantillon de validation déjà tiré (session 09).

Lit les identifiants de `validation/<nom>_ids.json` (écrit par `export_validation`) et écrit
`<donnees>/<codage.dossier>/<nom>/dispositions.parquet` (non versionné), avec les mêmes champs
que le pilote (sans auteur, date ni gouvernement), pour `code_batch --run <nom>`.

Usage :
    uv run python -m src.coding.depuis_validation mise_au_point [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from src.analysis.statistiques import strate
from src.coding.pilote import CHAMPS_MESSAGE
from src.normalize.commun import RACINE, charger_config


def ids_echantillon(fichier: Path) -> list[str]:
    """Identifiants des dispositions d'un échantillon, dans l'ordre des items."""
    items = json.loads(fichier.read_text(encoding="utf-8"))["items"]
    return [x["id"] for x in items]


def preparer(dispositions: Path, ids: list[str], dossier: Path) -> pd.DataFrame:
    """Extrait les dispositions `ids` et les écrit dans `dossier/dispositions.parquet`."""
    if len(set(ids)) != len(ids):
        raise ValueError("identifiants en double dans l'échantillon")
    filtre = [("id", "in", ids)]
    meta = pq.read_table(
        dispositions, columns=["id", "type_disposition", "type_texte", "version", "source"],
        filters=filtre,
    ).to_pandas()  # fmt: skip
    meta["strate"] = strate(meta)
    textes = pq.read_table(dispositions, columns=CHAMPS_MESSAGE, filters=filtre).to_pandas()
    t = textes.merge(meta[["id", "strate"]], on="id").sort_values("id").reset_index(drop=True)
    manquants = sorted(set(ids) - set(t.id))
    if manquants:
        raise ValueError(f"{len(manquants)} dispositions introuvables, ex. {manquants[:3]}")
    dossier.mkdir(parents=True, exist_ok=True)
    t.to_parquet(dossier / "dispositions.parquet", index=False)
    return t


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("echantillon", help="nom de l'échantillon (ex. mise_au_point)")
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    ids = ids_echantillon(RACINE / cfg["validation"]["dossier"] / f"{args.echantillon}_ids.json")
    dossier = args.donnees / cfg["codage"]["dossier"] / args.echantillon
    t = preparer(args.donnees / cfg["normalisation"]["sortie"], ids, dossier)
    print(f"{len(t)} dispositions → {dossier / 'dispositions.parquet'}")
    print(f"répartition : {t.strate.value_counts().to_dict()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
