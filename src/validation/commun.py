"""Éléments partagés par les outils de validation humaine (session 07).

Variables codées par le chercheur, valeurs autorisées, empreinte des textes, lecture des
réponses du LLM (`resultats.jsonl`) et des fichiers Excel rendus.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import pandas as pd

from src.coding.codebook import DIMENSIONS

LIBELLES_DIM = {
    "economique": "Économique",
    "libertes_publiques": "Libertés publiques",
    "societale": "Sociétale",
}
DIRECTIONS = ["+1", "0", "-1", "NC"]
INTENSITES = [0, 1, 2, 3]
ECHELLE_1_3 = [1, 2, 3]
PERTINENCE = ["oui", "non"]

# Colonnes du chercheur, dans l'ordre de la feuille « Codage » : (clé, en-tête, valeurs).
COLONNES_CODEUR: list[tuple[str, str, list | None]] = [("pertinent", "Pertinent", PERTINENCE)]
for _d in DIMENSIONS:
    COLONNES_CODEUR += [
        (f"dir_{_d}", f"{LIBELLES_DIM[_d]} : direction", DIRECTIONS),
        (f"int_{_d}", f"{LIBELLES_DIM[_d]} : intensité", INTENSITES),
    ]
COLONNES_CODEUR += [
    ("saillance", "Saillance", ECHELLE_1_3),
    ("confiance", "Confiance", ECHELLE_1_3),
    ("commentaire", "Commentaire", None),
]
CLES_CODEUR = [c for c, _, _ in COLONNES_CODEUR]
CODES = [c for c in CLES_CODEUR if c not in ("confiance", "commentaire")]  # comparés au LLM

# Colonnes fixes (verrouillées) de la feuille « Codage ».
COLONNES_TEXTE = [
    ("item", "Item"),
    ("nature", "Type de texte"),
    ("titre", "Titre du texte"),
    ("reference", "Référence"),
    ("texte", "Texte de la disposition"),
    ("contexte", "Contexte"),
    ("empreinte", "Empreinte"),
]


def vide(x) -> bool:
    return x is None or (isinstance(x, float) and math.isnan(x)) or str(x).strip() == ""


def empreinte(texte: str, contexte: str) -> str:
    """Empreinte SHA-256 (16 caractères) du texte montré au codeur et de son contexte."""
    brut = f"{texte or ''}\x1f{contexte or ''}".replace("\r\n", "\n")
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()[:16]


def norm_direction(x) -> str | None:
    """« +1 », 1, « 1 », « −1 », -1.0, « nc »… → valeur canonique de DIRECTIONS (None sinon)."""
    if vide(x):
        return None
    s = str(x).strip().replace("−", "-").replace("–", "-").upper()
    if s == "NC":
        return "NC"
    try:
        v = float(s)
    except ValueError:
        return None
    return {1.0: "+1", 0.0: "0", -1.0: "-1"}.get(v)


def norm_entier(x, autorises: list[int]) -> int | None:
    if vide(x):
        return None
    try:
        v = float(str(x).strip())
    except ValueError:
        return None
    return int(v) if v.is_integer() and int(v) in autorises else None


def norm_pertinent(x) -> str | None:
    if vide(x):
        return None
    s = str(x).strip().lower()
    return {"oui": "oui", "non": "non", "true": "oui", "false": "non"}.get(s)


def score_signe(direction: str | None, intensite: int | None) -> float:
    """Direction × intensité (−3 à +3) ; NC et 0 valent 0 ; manquant → NaN."""
    if direction is None or intensite is None:
        return float("nan")
    if direction in ("NC", "0"):
        return 0.0
    return float(int(direction) * intensite)


# --- réponses du LLM ------------------------------------------------------------------------


def lire_jsonl(chemin: Path) -> list[dict]:
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(ligne) for ligne in f if ligne.strip()]


def codes_llm(enregistrements: list[dict]) -> pd.DataFrame:
    """Une ligne par disposition validement codée : mêmes clés que le codeur, plus le texte
    de la justification et l'extrait (pour l'arbitrage seulement)."""
    lignes = []
    for e in enregistrements:
        r = e.get("reponse") if e.get("valide", True) else None
        if not r:
            continue
        ligne = {
            "id": e.get("id", r.get("id")),
            "pertinent": "oui" if r["pertinent"] else "non",
            "saillance": r["saillance"],
            "confiance": r["confiance"],
            "justification": r.get("justification", ""),
            "extrait_cite": r.get("extrait_cite", ""),
        }
        for d in DIMENSIONS:
            dim = r["dimensions"][d]
            ligne[f"dir_{d}"] = norm_direction(dim["direction"])
            ligne[f"int_{d}"] = int(dim["intensite"])
        lignes.append(ligne)
    return pd.DataFrame(lignes)


def dimension_predite(codes: pd.DataFrame) -> pd.Series:
    """Strate « dimension prédite » : dimension d'intensité maximale parmi celles qui ont une
    direction nette ; « plusieurs » en cas d'égalité, « aucune » sinon, « non_pertinent »."""

    def une(r) -> str:
        if r["pertinent"] == "non":
            return "non_pertinent"
        nettes = {d: r[f"int_{d}"] for d in DIMENSIONS if r[f"dir_{d}"] in ("+1", "-1")}
        if not nettes:
            return "aucune"
        m = max(nettes.values())
        top = [d for d, v in nettes.items() if v == m]
        return top[0] if len(top) == 1 else "plusieurs"

    return codes.apply(une, axis=1)
