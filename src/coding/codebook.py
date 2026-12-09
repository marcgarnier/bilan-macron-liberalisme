"""Codebook opérationnel : chargement, rendu en message système, schéma de sortie, validation.

`codebook/codebook.yaml` est la source unique ; le message système envoyé au modèle en est un
rendu déterministe (même YAML → mêmes octets), indispensable à la mise en cache du prompt.
Le schéma de sortie est celui de la section 13 du codebook v0.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from src.normalize.commun import RACINE

CHEMIN_CODEBOOK = RACINE / "codebook" / "codebook.yaml"

DIMENSIONS = ("economique", "libertes_publiques", "societale")
MOTIFS = [
    None,
    "ratification",
    "habilitation",
    "ratification_ordonnance",
    "codification",
    "coordination",
    "indexation",
    "autre",
]
INSTRUMENTS = ["information", "autorite", "tresor", "organisation"]
CONTRAINTES = ["aucune", "transposition_ue", "decision_justice", "autre"]
DOMAINES = [
    "aucun",
    "environnement",
    "immigration",
    "sanitaire",
    "religion_laicite",
    "anti_discrimination",
    "mineurs",
    "autre",
]
TEMPORALITES = ["permanente", "temporaire", "experimentation"]

_DIMENSION = {
    "type": "object",
    "properties": {
        "direction": {"enum": [-1, 0, 1, "NC"]},
        "intensite": {"type": "integer", "minimum": 0, "maximum": 3},
    },
    "required": ["direction", "intensite"],
    "additionalProperties": False,
}

# L'ordre des clés est celui de la réponse attendue : citer, justifier, puis coder.
SCHEMA_SORTIE = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "id": {"type": "string", "minLength": 1},
        "extrait_cite": {"type": "string"},
        "justification": {"type": "string"},
        "pertinent": {"type": "boolean"},
        "motif_non_pertinent": {"enum": MOTIFS},
        "dimensions": {
            "type": "object",
            "properties": {d: _DIMENSION for d in DIMENSIONS},
            "required": list(DIMENSIONS),
            "additionalProperties": False,
        },
        "saillance": {"type": "integer", "minimum": 1, "maximum": 3},
        "instrument": {
            "type": "array",
            "items": {"enum": INSTRUMENTS},
            "uniqueItems": True,
        },
        "contrainte_externe": {"enum": CONTRAINTES},
        "domaine_conteste": {"enum": DOMAINES},
        "temporalite": {"enum": TEMPORALITES},
        "confiance": {"type": "integer", "minimum": 1, "maximum": 3},
    },
    "required": [
        "id",
        "extrait_cite",
        "justification",
        "pertinent",
        "motif_non_pertinent",
        "dimensions",
        "saillance",
        "instrument",
        "contrainte_externe",
        "domaine_conteste",
        "temporalite",
        "confiance",
    ],
    "additionalProperties": False,
}

_VALIDATEUR = Draft202012Validator(SCHEMA_SORTIE)
MAX_MOTS_JUSTIFICATION = 50


def charger(chemin: Path = CHEMIN_CODEBOOK) -> dict:
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def empreinte(chemin: Path = CHEMIN_CODEBOOK) -> str:
    """SHA-256 du fichier YAML, consigné avec chaque réponse."""
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def _puces(lignes: list[str]) -> list[str]:
    return [f"- {' '.join(str(x).split())}" for x in lignes]


def _txt(x: str) -> str:
    return " ".join(str(x).split())


def _dimension(cle: str, d: dict) -> list[str]:
    out = [f"## {d['titre']} (clé « {cle} »)", "", _txt(d["portee"])]
    if d.get("ancrage_operationnel"):
        out += ["", _txt(d["ancrage_operationnel"])]
    if d.get("frontiere_libertes_publiques"):
        out += ["", _txt(d["frontiere_libertes_publiques"])]
    out += ["", "Règles propres à la dimension :", *_puces(d["regles"])]
    out += ["", "| Sens libéral (+1) | Sens non libéral (−1) |", "| --- | --- |"]
    out += [f"| {r['libéral']} | {r['non_libéral']} |" for r in d["tableau"]]
    out += ["", "Pièges fréquents :", *_puces(d["pieges"])]
    out += ["", "Exemples d'ancrage (formulations stylisées) :"]
    out += ["| Disposition | Direction | Intensité | Raison |", "| --- | --- | --- | --- |"]
    for a in d["ancrages"]:
        direction = a["direction"] if a["direction"] == "NC" else f"{a['direction']:+d}"
        out.append(f"| {a['disposition']} | {direction} | {a['intensite']} | {a['raison']} |")
    return out


def rendre_systeme(cb: dict | None = None) -> str:
    """Message système : consigne, conventions, dimensions, règles, échelles, format."""
    cb = cb or charger()
    out = [
        f"# Codebook opérationnel (version {cb['version']})",
        "",
        cb["consigne"].strip(),
        "",
        "## Conventions",
        *_puces(cb["conventions"]),
        "",
        "## Pertinence",
        _txt(cb["pertinence"]["regle"]),
        "",
    ]
    for cle, d in cb["dimensions"].items():
        out += _dimension(cle, d) + [""]
    out += ["## Règles de décision transversales (elles priment sur l'intuition)", ""]
    out += [f"{i}. {_txt(r)}" for i, r in enumerate(cb["regles_transversales"], 1)]
    ech = cb["echelles"]
    out += [
        "",
        "## Échelle d'intensité",
        "",
        "| Intensité | Critère | Exemple |",
        "| --- | --- | --- |",
    ]
    for e in ech["intensite"]:
        out.append(f"| {e['valeur']} | {e['critere']} | {e.get('exemple', '—')} |")
    out += ["", "## Échelle de saillance codée", "", "| Saillance | Critère |", "| --- | --- |"]
    out += [f"| {e['valeur']} | {e['critere']} |" for e in ech["saillance"]]
    out += ["", "## Confiance (1 à 3)", "", "| Confiance | Critère |", "| --- | --- |"]
    out += [f"| {e['valeur']} | {e['critere']} |" for e in ech["confiance"]]
    dom = cb["domaines_contestes"]
    out += ["", "## Domaines contestés", _txt(dom["regle"]), "", "| Domaine | Codage par défaut |"]
    out += ["| --- | --- |", *[f"| {r['domaine']} | {r['defaut']} |" for r in dom["tableau"]]]
    out += ["", _txt(dom["autre"])]
    sec = cb["champs_secondaires"]
    out += ["", "## Variables de contexte"]
    for cle, c in sec.items():
        ligne = f"- {cle} : valeurs {', '.join(c['valeurs'])}. {_txt(c['note'])}"
        out.append(ligne)
    fmt = cb["format_sortie"]
    out += ["", "## Format de sortie", "", "```json"]
    out += [json.dumps(fmt["exemple"], ensure_ascii=False, indent=2), "```", ""]
    out += [f"- {k} : {_txt(v)}" for k, v in fmt["champs"].items()]
    return "\n".join(out).rstrip() + "\n"


def erreurs_schema(reponse: object) -> list[str]:
    """Erreurs de validation (liste vide si la réponse est conforme au schéma et aux règles)."""
    erreurs = sorted(
        f"{'/'.join(str(p) for p in e.absolute_path) or '(racine)'} : {e.message}"
        for e in _VALIDATEUR.iter_errors(reponse)
    )
    if erreurs or not isinstance(reponse, dict):
        return erreurs or ["(racine) : objet JSON attendu"]
    # règles de cohérence du codebook (section 5 et 13) que le schéma seul n'exprime pas
    for d, v in reponse["dimensions"].items():
        if v["direction"] in (0, "NC") and v["intensite"] != 0:
            erreurs.append(
                f"dimensions/{d} : intensité {v['intensite']} avec direction {v['direction']}"
            )
        if v["direction"] in (-1, 1) and v["intensite"] == 0:
            erreurs.append(f"dimensions/{d} : intensité 0 avec direction {v['direction']}")
    if not reponse["pertinent"]:
        if reponse["motif_non_pertinent"] is None:
            erreurs.append("motif_non_pertinent : requis si pertinent=false")
        for d, v in reponse["dimensions"].items():
            if v["direction"] != "NC":
                erreurs.append(
                    f"dimensions/{d} : doit être NC si la disposition est non pertinente"
                )
    else:
        if reponse["motif_non_pertinent"] is not None:
            erreurs.append("motif_non_pertinent : doit être null si pertinent=true")
        # codebook v0.2 (D-025) : une disposition pertinente touche au moins une dimension
        if all(v["direction"] == "NC" for v in reponse["dimensions"].values()):
            erreurs.append(
                "dimensions : au moins une dimension doit être touchée (+1, -1 ou 0) si "
                "pertinent=true ; sinon pertinent=false avec un motif"
            )
    if len(reponse["justification"].split()) > MAX_MOTS_JUSTIFICATION:
        erreurs.append(f"justification : plus de {MAX_MOTS_JUSTIFICATION} mots")
    if not reponse["extrait_cite"].strip():
        erreurs.append("extrait_cite : vide")
    return erreurs


def _normaliser(s: str) -> str:
    return " ".join(
        s.replace("’", "'").replace("«", '"').replace("»", '"').replace(" ", " ").split()
    ).casefold()


def extrait_dans_texte(extrait: str, texte: str) -> bool:
    """L'extrait cité figure-t-il tel quel dans le texte (espaces et guillemets normalisés) ?"""
    e = _normaliser(extrait).strip(' ."')
    return bool(e) and e in _normaliser(texte)
