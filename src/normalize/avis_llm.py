"""Classement par LLM des avis du gouvernement que les règles n'ont pas résolus (D-014).

Deux modes :
- `test` : `avis_llm.test_taille` interventions longues déjà classées par les règles
  (`avis_cr.py`), tirées par avis (favorable, défavorable, sagesse, retrait), sont
  classées par chaque modèle demandé ; on mesure l'accord avec les règles ;
- `complet` : toutes les interventions distinctes classées « indéterminé » ou « mixte ».

Par défaut, le script n'envoie rien : il affiche l'estimation du coût (tarifs de
`config.yaml`). L'envoi demande `--envoyer` ; au-delà de `budget.seuil_lot_usd`, il faut
aussi `--confirme`. Les réponses sont écrites en JSONL (une ligne par requête, avec la
consommation réelle) ; une relance saute les identifiants déjà traités.

Usage :
    uv run python -m src.normalize.avis_llm test --modeles claude-haiku-5-5 claude-sonnet-5-5
    uv run python -m src.normalize.avis_llm test --modeles ... --envoyer
    uv run python -m src.normalize.avis_llm complet --modeles claude-haiku-5-5 --envoyer
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

from src.normalize.commun import RACINE, charger_config

# v1 : une étiquette par intervention (avec « mixte ») ; v2 : une étiquette par amendement.
VERSION = "v2"
ETIQUETTES = ["favorable", "defavorable", "sagesse", "retrait", "aucun_avis"]
CODES = {"F": "favorable", "D": "defavorable", "S": "sagesse", "R": "retrait", "M": "mixte"}

SYSTEME = """Tu lis l'intervention d'un membre du gouvernement en séance publique de l'Assemblée \
nationale, pendant la discussion d'un ou plusieurs amendements. Pour chacun des \
amendements listés dans le message, tu indiques l'avis que le gouvernement lui donne.

Étiquettes possibles :
- favorable : le gouvernement soutient l'amendement ;
- defavorable : il s'y oppose ;
- sagesse : il s'en remet à la sagesse de l'Assemblée ;
- retrait : il demande le retrait de l'amendement, y compris « retrait, sinon avis \
défavorable », « retrait, sinon sagesse » ou « l'amendement est satisfait, je vous \
invite à le retirer » ;
- aucun_avis : l'intervention ne donne pas d'avis sur cet amendement (réponse à un \
orateur, digression, explication sans conclusion).

Règles :
- un avis donné sans distinguer les amendements (« avis défavorable », « défavorable à \
ces amendements ») vaut pour tous les amendements listés ; un avis donné à certains \
numéros (« favorable au no 12, défavorable aux autres ») vaut pour ces numéros ;
- les mots « favorable », « avis » ou « retirer » peuvent viser autre chose qu'un \
amendement (un avis médical, le retrait d'un contenu, un autre amendement non listé) : \
seul compte l'avis du gouvernement sur les amendements listés ;
- si le ministre dit « même avis », ou se range à l'avis de la commission ou du \
rapporteur, reprends l'avis de la commission indiqué dans le message ; s'il n'est pas \
indiqué, réponds aucun_avis ;
- ne déduis rien de ce que tu sais par ailleurs du débat ou des acteurs : seul le texte \
de l'intervention compte ;
- en cas de doute réel entre deux avis, choisis aucun_avis."""


def schema(numeros: list[str]) -> dict:
    """Schéma de sortie : un avis par amendement listé (numéros contraints)."""
    item = {
        "type": "object",
        "properties": {
            "numero": {"type": "string", "enum": list(dict.fromkeys(numeros))},
            "avis": {"type": "string", "enum": ETIQUETTES},
        },
        "required": ["numero", "avis"],
        "additionalProperties": False,
    }
    return {
        "type": "object",
        "properties": {"avis": {"type": "array", "items": item}},
        "required": ["avis"],
        "additionalProperties": False,
    }


def message(numeros: list[str], avis_commission: str | None, intervention: str) -> str:
    com = CODES.get(avis_commission or "", "non indiqué")
    nums = ", ".join(f"no {n}" for n in numeros) or "non précisés"
    return (
        f"Amendements à classer (discutés ensemble) : {nums}.\n"
        f"Avis de la commission (repéré automatiquement) : {com}.\n\n"
        f"Intervention du gouvernement :\n{intervention}"
    )


def identifiant(compte_rendu: str, intervention: str) -> str:
    h = hashlib.sha1(intervention.encode()).hexdigest()[:12]
    return f"{compte_rendu}:{h}"


def interventions(av: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par intervention distincte (compte rendu, texte), avec ses amendements."""
    av = av[av.intervention.notna() & av.source_avis.eq("intervention")]
    g = av.groupby(["compte_rendu", "intervention"], sort=False)
    out = g.agg(
        numeros=("numero", list),
        avis_num=("avis_gouvernement", list),
        avis_regles=("avis_gouvernement", "first"),
        avis_commission=("avis_commission", "first"),
    ).reset_index()
    out["id"] = [identifiant(c, i) for c, i in zip(out.compte_rendu, out.intervention, strict=True)]
    return out


def selection(av: pd.DataFrame, mode: str, cfg: dict) -> pd.DataFrame:
    it = interventions(av)
    if mode == "complet":
        return it[it.avis_regles.isin(["I", "M"])].reset_index(drop=True)
    c = cfg["avis_llm"]
    pool = it[
        it.avis_regles.isin(list("FDSR")) & (it.intervention.str.len() >= c["test_longueur_min"])
    ]
    par_avis = c["test_taille"] // 4
    morceaux = [
        grp.sample(min(len(grp), par_avis), random_state=c["graine"])
        for _, grp in pool.groupby("avis_regles")
    ]
    return pd.concat(morceaux).sort_values("id").reset_index(drop=True)


def estimer(sel: pd.DataFrame, modeles: list[str], cfg: dict) -> dict[str, float]:
    """Coût estimé par modèle (en dollars) : ≈ 3,5 caractères par jeton."""
    fixe = len(SYSTEME) / 3.5 + 120  # consigne, schéma, en-têtes du message
    entree = float(sum(len(t) / 3.5 + fixe for t in sel.intervention))
    sortie = float(len(sel) * cfg["avis_llm"]["sortie_estimee"])
    couts = {}
    for m in modeles:
        p_in, p_out = cfg["api"]["tarifs"][m]
        couts[m] = (entree * p_in + sortie * p_out) / 1e6
    return couts


def _deja_faits(chemin: Path) -> set[str]:
    if not chemin.exists():
        return set()
    with chemin.open(encoding="utf-8") as f:
        return {json.loads(ligne)["id"] for ligne in f if ligne.strip()}


def classer(client, modele: str, ligne, cfg: dict) -> dict:
    c = cfg["avis_llm"]
    params = {
        "model": modele,
        "max_tokens": c["max_tokens"],
        "system": SYSTEME,
        "messages": [
            {
                "role": "user",
                "content": message(ligne.numeros, ligne.avis_commission, ligne.intervention),
            }
        ],
        "output_config": {
            "effort": c["effort"],
            "format": {"type": "json_schema", "schema": schema(list(ligne.numeros))},
        },
    }
    if modele.startswith("claude-sonnet-5-5"):
        # Repli côté serveur en cas de refus des filtres de sécurité (skill claude-api).
        r = client.beta.messages.create(
            betas=["server-side-fallback-2026-07-01"], fallbacks="default", **params
        )
    else:
        r = client.messages.create(**params)
    avis = None
    if r.stop_reason == "refusal":
        avis = "refus"
    else:
        texte = next((b.text for b in r.content if b.type == "text"), "")
        try:
            avis = {a["numero"]: a["avis"] for a in json.loads(texte)["avis"]}
        except json.JSONDecodeError:
            avis = "erreur_json"
    return {
        "id": ligne.id,
        "modele": modele,
        "modele_reponse": r.model,
        "avis_llm": avis,
        "stop_reason": r.stop_reason,
        "jetons_entree": r.usage.input_tokens,
        "jetons_sortie": r.usage.output_tokens,
    }


def cle_disponible() -> bool:
    """Charge `.env` et indique si la clé est définie (sans jamais l'afficher)."""
    import os

    from dotenv import load_dotenv

    load_dotenv(RACINE / ".env")
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())


def envoyer(sel: pd.DataFrame, modele: str, chemin: Path, cfg: dict, journal) -> None:
    import anthropic
    from dotenv import load_dotenv

    load_dotenv(RACINE / ".env")
    client = anthropic.Anthropic()
    faits = _deja_faits(chemin)
    reste = [r for r in sel.itertuples(index=False) if r.id not in faits]
    print(f"{modele} : {len(reste)} requêtes ({len(faits)} déjà faites)", file=journal, flush=True)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with (
        chemin.open("a", encoding="utf-8") as f,
        ThreadPoolExecutor(cfg["avis_llm"]["paralleles"]) as pool,
    ):
        futurs = {pool.submit(classer, client, modele, r, cfg): r.id for r in reste}
        for fu in as_completed(futurs):
            try:
                res = fu.result()
            except anthropic.APIError as e:
                print(f"erreur {futurs[fu]} : {type(e).__name__}", file=journal, flush=True)
                continue
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
            f.flush()


def cout_reel(chemin: Path, modele: str, cfg: dict) -> float:
    if not chemin.exists():
        return 0.0
    df = pd.read_json(chemin, lines=True)
    p_in, p_out = cfg["api"]["tarifs"][modele]
    return float((df.jetons_entree.sum() * p_in + df.jetons_sortie.sum() * p_out) / 1e6)


def par_amendement(sel: pd.DataFrame, rep: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par amendement : avis des règles et avis du LLM (`non_classe` si absent)."""
    m = sel.merge(rep, on="id")
    lignes = []
    for r in m.itertuples(index=False):
        reponse = r.avis_llm if isinstance(r.avis_llm, dict) else {}
        for numero, code in zip(r.numeros, r.avis_num, strict=True):
            lignes.append(
                {
                    "id": r.id,
                    "numero": numero,
                    "regles": CODES.get(code, code),
                    "llm": reponse.get(numero, "non_classe"),
                }
            )
    return pd.DataFrame(lignes)


def bilan_test(sel: pd.DataFrame, chemin: Path, modele: str) -> list[str]:
    if not chemin.exists():
        return [f"{modele} : aucune réponse"]
    a = par_amendement(sel, pd.read_json(chemin, lines=True))
    a = a[a.regles.isin(["favorable", "defavorable", "sagesse", "retrait"])]
    accord = (a.regles == a.llm).mean()
    lignes = [f"{modele} : {len(a)} amendements, accord avec les règles {accord:.1%}"]
    tab = pd.crosstab(a.regles, a.llm)
    lignes += ["  " + ligne for ligne in tab.to_string().splitlines()]
    return lignes


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("mode", choices=["test", "complet"])
    p.add_argument("--modeles", nargs="+", required=True)
    p.add_argument("--envoyer", action="store_true", help="envoie réellement les requêtes")
    p.add_argument("--confirme", action="store_true", help="autorise un lot au-delà du seuil")
    args = p.parse_args(argv)
    cfg = charger_config()
    for m in args.modeles:
        if m not in cfg["api"]["tarifs"]:
            p.error(f"modèle sans tarif dans config.yaml : {m}")
    av = pd.read_parquet(RACINE / cfg["normalisation"]["avis_cr"])
    sel = selection(av, args.mode, cfg)
    couts = estimer(sel, args.modeles, cfg)
    total = sum(couts.values())
    lignes = [f"mode {args.mode} : {len(sel)} interventions"]
    lignes += [f"  coût estimé {m} : {c:.2f} $" for m, c in couts.items()]
    seuil = cfg["budget"]["seuil_lot_usd"]
    lignes.append(f"  total estimé : {total:.2f} $ (seuil {seuil} $)")
    print("\n".join(lignes))
    if not args.envoyer:
        print("Rien n'a été envoyé (ajouter --envoyer).")
        return 0
    if total > seuil and not args.confirme:
        print(f"Estimation au-delà du seuil de {seuil} $ : relancer avec --confirme.")
        return 1
    if not cle_disponible():
        print(
            "Clé ANTHROPIC_API_KEY introuvable (ni dans .env à la racine, ni dans l'environnement)."
        )
        return 1
    dossier = RACINE / cfg["avis_llm"]["dossier"]
    journal_path = RACINE / "logs" / f"avis_llm_{args.mode}.log"
    t0 = time.time()
    with journal_path.open("a", encoding="utf-8") as journal:
        for m in args.modeles:
            envoyer(sel, m, dossier / f"{args.mode}_{VERSION}_{m}.jsonl", cfg, journal)
    resume = [f"durée : {time.time() - t0:.0f} s"]
    for m in args.modeles:
        chemin = dossier / f"{args.mode}_{VERSION}_{m}.jsonl"
        resume.append(f"coût réel {m} : {cout_reel(chemin, m, cfg):.3f} $")
        if args.mode == "test":
            resume += bilan_test(sel, chemin, m)
    print("\n".join(resume[:20]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
