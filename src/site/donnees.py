"""Données du site : fichiers lus par les pages (session 08 : démonstration seulement).

La démonstration valide la chaîne données → graphique → page avec des données FICTIVES :
un indice trimestriel par dimension (−1 = non libéral, +1 = libéral) et son intervalle
d'incertitude, tiré d'une marche aléatoire à graine fixe. Aucune donnée réelle n'est utilisée.

Écrit dans `site.dossier_donnees` : `demo.csv` et `palette.json` (palette de `config.yaml`,
seule source des couleurs des graphiques).

Usage :
    uv run python -m src.site.donnees
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.normalize.commun import RACINE, charger_config

LIBELLES = {
    "economique": "Économique",
    "libertes_publiques": "Libertés publiques",
    "societale": "Sociétale",
}


def gouvernement(dates: pd.Series, gouvernements: list[dict]) -> pd.Series:
    """Gouvernement en fonction à chaque date (début inclus, fin exclue)."""
    out = pd.Series(pd.NA, index=dates.index, dtype="object")
    for g in gouvernements:
        debut = pd.Timestamp(g["debut"])
        fin = pd.Timestamp(g["fin"]) if g["fin"] else pd.Timestamp.max
        out[(dates >= debut) & (dates < fin)] = g["nom"]
    return out


def demo(cfg: dict) -> pd.DataFrame:
    """Indice fictif par trimestre et par dimension, avec bornes d'incertitude."""
    rng = np.random.default_rng(cfg["site"]["graine_demo"])
    trimestres = pd.period_range(cfg["periode"]["debut"], "2026-12-31", freq="Q")
    dates = pd.Series(trimestres.end_time.normalize())
    lignes = []
    for cle, libelle in LIBELLES.items():
        pas = rng.normal(0, 0.08, len(dates))
        indice = np.clip(np.cumsum(pas), -0.9, 0.9)
        n = rng.integers(40, 400, len(dates))
        demi = 1.96 * 0.5 / np.sqrt(n)
        lignes.append(
            pd.DataFrame(
                {
                    "date": dates.dt.strftime("%Y-%m-%d"),
                    "dimension": cle,
                    "dimension_libelle": libelle,
                    "indice": indice.round(3),
                    "bas": (indice - demi).round(3),
                    "haut": (indice + demi).round(3),
                    "dispositions": n,
                    "gouvernement": gouvernement(dates, cfg["gouvernements"]),
                    "donnees": "fictives",
                }
            )
        )
    return pd.concat(lignes, ignore_index=True)


def ecrire(cfg: dict, racine: Path = RACINE) -> Path:
    dossier = racine / cfg["site"]["dossier_donnees"]
    dossier.mkdir(parents=True, exist_ok=True)
    demo(cfg).to_csv(dossier / "demo.csv", index=False, encoding="utf-8")
    palette = {**cfg["site"]["palette"], "libelles": LIBELLES}
    (dossier / "palette.json").write_text(
        json.dumps(palette, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    return dossier


def main() -> int:
    dossier = ecrire(charger_config())
    print(f"écrit : {dossier / 'demo.csv'}, {dossier / 'palette.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
