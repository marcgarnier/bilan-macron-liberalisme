"""Tirage du pilote (session 06) : N dispositions de la couche 1, graine enregistrée.

Écrit deux fichiers :
- `validation/pilote_ids.json` (versionné) : graine, date, critères et identifiants tirés ; ces
  textes sont exclus de tous les échantillons de validation (CLAUDE.md) ;
- `<donnees>/data/interim/codage/<nom>/dispositions.parquet` (non versionné) : champs utiles au
  message (sans auteur, date ni gouvernement).

Les textes réels des exemples d'ancrage du codebook (`codage.ancrage`, D-020) et les
identifiants de `codage.pilote.exclure_ids` sont écartés du tirage (`ids_ancrage`).

Usage :
    uv run python -m src.coding.pilote [--nom pilote] [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from src.analysis.statistiques import COLONNES_META, strate
from src.normalize.commun import RACINE, charger_config

CHAMPS_MESSAGE = [
    "id", "type_disposition", "type_texte", "version", "source", "texte_titre",
    "numero_article", "article_vise", "texte", "expose", "texte_abroge",
]  # fmt: skip
STRATES_COUCHE_1 = ["loi", "projet_initial", "ordonnance", "decret"]


def ids_ancrage(meta: pd.DataFrame, cfg: dict) -> list[str]:
    """Dispositions à écarter des tirages de validation : textes et articles d'ancrage."""
    a = cfg["codage"].get("ancrage") or {}
    garde = meta.texte_id.isin(a.get("textes") or []) | meta.id.isin(a.get("articles") or [])
    return sorted(set(meta.loc[garde, "id"]) | set(cfg["codage"]["pilote"]["exclure_ids"]))


def tirer_pilote(
    meta: pd.DataFrame, n: int, graine: int, stratifie: bool, exclure_ids: list[str]
) -> pd.DataFrame:
    """n dispositions non exclues de la couche 1 (tirage simple ou parts égales par strate)."""
    m = meta[(meta.couche == 1) & meta.exclusion.isna() & ~meta.id.isin(exclure_ids)].copy()
    m["strate"] = strate(m)
    if not stratifie:
        return m.sample(n, random_state=graine).sort_values("id").reset_index(drop=True)
    k = len(STRATES_COUCHE_1)
    parts = [n // k + (1 if i < n % k else 0) for i in range(k)]
    tirage = [
        m[m.strate.eq(nom)].sample(p, random_state=graine)
        for nom, p in zip(STRATES_COUCHE_1, parts, strict=True)
    ]
    return pd.concat(tirage).sort_values("id").reset_index(drop=True)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--nom", default="pilote")
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    c = cfg["codage"]["pilote"]

    chemin = args.donnees / cfg["normalisation"]["sortie"]
    meta = pd.read_parquet(chemin, columns=COLONNES_META)
    tirage = tirer_pilote(meta, c["taille"], c["graine"], c["stratifie"], ids_ancrage(meta, cfg))

    textes = pq.read_table(
        chemin, columns=CHAMPS_MESSAGE, filters=[("id", "in", tirage.id.tolist())]
    )
    t = textes.to_pandas().merge(tirage[["id", "strate"]], on="id").sort_values("id")
    dossier = args.donnees / cfg["codage"]["dossier"] / args.nom
    dossier.mkdir(parents=True, exist_ok=True)
    t.to_parquet(dossier / "dispositions.parquet", index=False)

    registre = {
        "nom": args.nom,
        "date_tirage": datetime.now(UTC).strftime("%Y-%m-%d"),
        "graine": c["graine"],
        "taille": c["taille"],
        "stratifie": c["stratifie"],
        "population": "couche 1, non exclues, hors textes d'ancrage et exclure_ids",
        "repartition": tirage.strate.value_counts().to_dict(),
        "ids": tirage.id.tolist(),
    }
    sortie = RACINE / "validation" / f"{args.nom}_ids.json"
    sortie.parent.mkdir(exist_ok=True)
    sortie.write_text(json.dumps(registre, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(t)} dispositions tirées : {registre['repartition']}")
    print(f"écrit : {sortie.relative_to(RACINE)} et {dossier}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
