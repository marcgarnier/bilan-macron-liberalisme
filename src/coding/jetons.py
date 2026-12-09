"""Mesure des jetons sur un échantillon de dispositions (session 05).

Tire 200 dispositions non exclues (graine fixe, répartition égale entre les six strates de
coût), construit le message utilisateur provisoire et compte ses jetons avec l'endpoint
gratuit `messages.count_tokens` (aucun appel facturé), pour chacun des deux modèles de
`estimation.modeles`. Mesure aussi le codebook (message système) et trois sorties JSON
types. Résultat : `analysis/jetons.json` (coefficients de la droite jetons = a + b × caractères
par strate et par modèle) et `data/processed/jetons_echantillon.parquet` (une ligne par
disposition mesurée, sans texte).

Le message utilisateur ci-dessous est provisoire : la session 06 fixe le vrai prompt ; la
droite d'étalonnage s'appliquera alors à la même formule de longueur.

Usage :
    uv run python -m src.coding.jetons [--donnees DOSSIER] [--env FICHIER]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from dotenv import load_dotenv

from src.analysis.statistiques import COLONNES_META, STRATES, strate
from src.normalize.commun import RACINE, charger_config

SORTIES_TYPES = {
    "pertinent": {
        "id": "jorf:JORFARTI000000000000",
        "extrait_cite": (
            "Le seuil de déclenchement de l'obligation est porté de cinquante à deux cent "
            "cinquante salariés, sauf accord de branche contraire"
        ),
        "justification": (
            "Relève un seuil d'obligation pour les employeurs, ce qui allège une contrainte "
            "réglementaire (règle 6.2) ; recalibrage d'un instrument existant, donc "
            "intensité 1 ; sans effet direct sur les libertés publiques ni sur la société."
        ),
        "pertinent": True,
        "motif_non_pertinent": None,
        "dimensions": {
            "economique": {"direction": 1, "intensite": 1},
            "libertes_publiques": {"direction": "NC", "intensite": 0},
            "societale": {"direction": "NC", "intensite": 0},
        },
        "saillance": 2,
        "instrument": ["autorite"],
        "contrainte_externe": "aucune",
        "domaine_conteste": "aucun",
        "temporalite": "permanente",
        "confiance": 3,
    },
    "non_pertinent": {
        "id": "jorf:JORFARTI000000000001",
        "extrait_cite": "Le présent décret entre en vigueur le lendemain de sa publication",
        "justification": "Disposition d'entrée en vigueur sans contenu de politique publique.",
        "pertinent": False,
        "motif_non_pertinent": "coordination",
        "dimensions": {
            "economique": {"direction": "NC", "intensite": 0},
            "libertes_publiques": {"direction": "NC", "intensite": 0},
            "societale": {"direction": "NC", "intensite": 0},
        },
        "saillance": 1,
        "instrument": [],
        "contrainte_externe": "aucune",
        "domaine_conteste": "aucun",
        "temporalite": "permanente",
        "confiance": 3,
    },
}


def _chaine(x) -> str:
    return x if isinstance(x, str) else ""


def construire_message(row: pd.Series | dict) -> str:
    """Message utilisateur provisoire d'une disposition (le système porte le codebook)."""
    r = dict(row)
    amendement = r.get("type_disposition") == "amendement"
    lignes = [f"Texte : {_chaine(r.get('texte_titre'))}"]
    if amendement:
        lignes.append(f"Amendement à l'article : {_chaine(r.get('article_vise')) or 'non précisé'}")
    else:
        lignes.append(f"Article : {_chaine(r.get('numero_article')) or 'sans numéro'}")
    lignes += ["---", _chaine(r.get("texte"))]
    if amendement and _chaine(r.get("expose")):
        lignes += ["Exposé sommaire :", r["expose"]]
    return "\n".join(lignes)


def tirer(meta: pd.DataFrame, n: int, graine: int) -> pd.DataFrame:
    """n dispositions non exclues, réparties à parts égales entre les strates."""
    m = meta[meta.exclusion.isna()].copy()
    m["strate"] = strate(m)
    k = len(STRATES)
    parts = [n // k + (1 if i < n % k else 0) for i in range(k)]
    tirage = [
        m[m.strate.eq(nom)].sample(p, random_state=graine)
        for nom, p in zip(STRATES, parts, strict=True)
    ]
    return pd.concat(tirage).sort_values("id").reset_index(drop=True)


def compter(client: anthropic.Anthropic, modele: str, user: str, system: str | None = None) -> int:
    kw = {"system": system} if system else {}
    r = client.messages.count_tokens(
        model=modele, messages=[{"role": "user", "content": user}], **kw
    )
    return r.input_tokens


def droite(x: np.ndarray, y: np.ndarray) -> dict:
    b, a = np.polyfit(x, y, 1)
    pred = a + b * x
    ss = ((y - y.mean()) ** 2).sum()
    r2 = 1 - ((y - pred) ** 2).sum() / ss if ss > 0 else float("nan")
    return {
        "a": float(a),
        "b": float(b),
        "r2": float(r2),
        "ratio_global": float(y.sum() / x.sum()),
        "n": int(len(x)),
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/ et .env")
    p.add_argument("--env", type=Path, default=None, help="fichier .env (défaut : <donnees>/.env)")
    args = p.parse_args(argv)
    cfg = charger_config()
    e = cfg["estimation"]
    load_dotenv(args.env or args.donnees / ".env")
    client = anthropic.Anthropic()

    chemin = args.donnees / cfg["normalisation"]["sortie"]
    meta = pd.read_parquet(chemin, columns=COLONNES_META)
    tirage = tirer(meta, e["nb_dispositions_jetons"], e["graine_jetons"])
    champs = ["id", "texte", "expose", "texte_titre", "numero_article", "article_vise",
              "type_disposition"]  # fmt: skip
    textes = pq.read_table(chemin, columns=champs, filters=[("id", "in", tirage.id.tolist())])
    t = textes.to_pandas().merge(tirage[["id", "strate"]], on="id")
    t["message"] = [construire_message(r) for r in t.to_dict("records")]
    t["n_car"] = t.message.str.len()

    codebook = (RACINE / "codebook" / "codebook_v0.md").read_text(encoding="utf-8")
    resultats: dict = {"modeles": {}, "dispositions": int(len(t)), "graine": e["graine_jetons"]}
    lignes = t[["id", "strate", "n_car"]].copy()
    t0 = time.time()
    for modele in e["modeles"]:
        base = compter(client, modele, "x")
        n_codebook = compter(client, modele, "x", system=codebook) - base
        sorties = {k: compter(client, modele, json.dumps(v, ensure_ascii=False)) - base
                   for k, v in SORTIES_TYPES.items()}  # fmt: skip
        with ThreadPoolExecutor(max_workers=4) as pool:
            jetons = list(pool.map(lambda m, mod=modele: compter(client, mod, m), t.message))
        lignes["jetons_" + modele] = jetons
        coefs = {}
        for nom in STRATES:
            s = lignes[lignes.strate.eq(nom)]
            coefs[nom] = droite(s.n_car.to_numpy(float), s["jetons_" + modele].to_numpy(float))
        resultats["modeles"][modele] = {
            "jetons_message_vide": base,
            "jetons_codebook_v0": n_codebook,
            "caracteres_codebook_v0": len(codebook),
            "jetons_sortie_type": sorties,
            "strates": coefs,
        }
        print(f"{modele} : codebook {n_codebook} jetons, sorties {sorties}")
    resultats["duree_s"] = round(time.time() - t0)

    sortie = RACINE / "analysis" / "jetons.json"
    sortie.parent.mkdir(exist_ok=True)
    sortie.write_text(json.dumps(resultats, indent=2, ensure_ascii=False), encoding="utf-8")
    lignes.to_parquet(args.donnees / "data/processed/jetons_echantillon.parquet", index=False)
    print(f"écrit : {sortie.relative_to(RACINE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
