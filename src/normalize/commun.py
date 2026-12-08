"""Outils communs de la normalisation : configuration, périodes, sorts, clés.

Les gouvernements, régimes majoritaires et législatures sont lus dans `config.yaml`
(listes `gouvernements` et `regimes_majoritaires`) ; une date `d` appartient à
l'intervalle `[debut, fin)` (la fin d'un gouvernement est le début du suivant, D-011).
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

RACINE = Path(__file__).resolve().parents[2]


def charger_config(chemin: Path | None = None) -> dict:
    chemin = chemin or RACINE / "config.yaml"
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def _iso(x) -> str | None:
    if x is None:
        return None
    if isinstance(x, date):
        return x.isoformat()
    return str(x)


class Periodes:
    """Rattache une date (AAAA-MM-JJ) à un gouvernement, un régime et une législature."""

    def __init__(self, config: dict):
        self.debut = _iso(config["periode"]["debut"])
        self.gouvernements = [
            (_iso(g["debut"]), _iso(g["fin"]), g["nom"]) for g in config["gouvernements"]
        ]
        self.regimes = [
            (_iso(r["debut"]), _iso(r["fin"]), r["regime"], r.get("legislature"))
            for r in config["regimes_majoritaires"]
        ]

    @staticmethod
    def _chercher(intervalles, d: str | None, champ: int):
        if not d or not isinstance(d, str):
            return None
        for iv in intervalles:
            debut, fin = iv[0], iv[1]
            if debut is not None and d >= debut and (fin is None or d < fin):
                return iv[champ]
        return None

    def gouvernement(self, d):
        return self._chercher(self.gouvernements, d, 2)

    def regime(self, d):
        return self._chercher(self.regimes, d, 2)

    def legislature(self, d):
        return self._chercher(self.regimes, d, 3)

    def annoter(self, df: pd.DataFrame, col_date: str = "date") -> pd.DataFrame:
        """Ajoute `gouvernement`, `regime_majoritaire` et (si absente) `legislature`.

        Le calcul se fait sur les dates distinctes (quelques milliers) puis par jointure.
        """
        jours = pd.Series(df[col_date].dropna().unique())
        ref = pd.DataFrame(
            {
                col_date: jours,
                "gouvernement": [self.gouvernement(d) for d in jours],
                "regime_majoritaire": [self.regime(d) for d in jours],
                "_leg": [self.legislature(d) for d in jours],
            }
        )
        out = df.drop(columns=["gouvernement", "regime_majoritaire"], errors="ignore")
        out = out.merge(ref, on=col_date, how="left")
        leg = pd.to_numeric(out["_leg"], errors="coerce").astype("Int64")
        if "legislature" in out.columns:
            out["legislature"] = out["legislature"].astype("Int64").fillna(leg)
        else:
            out["legislature"] = leg
        return out.drop(columns="_leg")


def jour(x) -> str | None:
    """Date AAAA-MM-JJ à partir d'une chaîne ou d'un horodatage ; None si absente."""
    if x is None or (isinstance(x, float) and np.isnan(x)) or x is pd.NaT:
        return None
    if isinstance(x, pd.Timestamp | date):
        return x.strftime("%Y-%m-%d")
    s = str(x)
    m = re.match(r"(\d{4})-?(\d{2})-?(\d{2})", s)
    return f"{m[1]}-{m[2]}-{m[3]}" if m else None


def colonne_jour(s: pd.Series) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(s):
        return s.dt.strftime("%Y-%m-%d").where(s.notna(), None)
    return s.map(jour)


# --- Sort des amendements --------------------------------------------------------------

SORTS_AN = {
    "Adopté": "adopte",
    "Rejeté": "rejete",
    "Retiré": "retire",
    "Tombé": "tombe",
    "Non soutenu": "non_soutenu",
}

# Ameli, table `sor` : codes de séance (typ S) et de commission (typ C).
SORTS_SENAT = {
    "A": "adopte",
    "B": "adopte",  # adopté, vote unique
    "1": "adopte",
    "2": "adopte",  # adopté avec modification (commission)
    "J": "rejete",
    "K": "rejete",  # rejeté, vote unique
    "3": "rejete",
    "R": "retire",
    "4": "retire",
    "S": "tombe",
    "N": "non_soutenu",
    "5": "satisfait_sans_objet",
}


def sort_an(sort, etat) -> str:
    if isinstance(sort, str) and sort in SORTS_AN:
        return SORTS_AN[sort]
    etat = etat if isinstance(etat, str) else ""
    if etat.startswith("Irrecevable"):
        return "irrecevable"
    if etat == "Retiré":
        return "retire"
    return "non_renseigne"


def sort_senat(sorid, irrid) -> str:
    if isinstance(sorid, str) and sorid.strip() in SORTS_SENAT:
        return SORTS_SENAT[sorid.strip()]
    if irrid is not None and not pd.isna(irrid):
        return "irrecevable"
    return "non_renseigne"


# --- Clés --------------------------------------------------------------------------------


def normaliser_texte(t) -> str:
    """Forme canonique pour comparer deux dispositifs : minuscules, sans accents ni
    ponctuation, espaces réduits."""
    if not isinstance(t, str):
        return ""
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return t.strip()


def alea(identifiant: str, graine: int) -> float:
    """Nombre pseudo-aléatoire reproductible dans [0, 1) tiré de l'identifiant."""
    h = hashlib.sha256(f"{graine}:{identifiant}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2**64
