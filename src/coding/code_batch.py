"""Codage par lots (Message Batches API) : estimation, envoi, récupération, réessais.

Le codebook opérationnel (`codebook/codebook.yaml`, rendu en texte) est le message système,
mis en cache ; chaque requête porte une seule disposition. Aucun envoi sans estimation
préalable : `soumettre` exige `--approuve-usd` au moins égal au coût estimé (scénario haut, sans
cache) et s'arrête au-delà de `budget.seuil_lot_usd` sans `--depasser-seuil`.

Étapes (dossier de travail : `<donnees>/<codage.dossier>/<run>/`, avec `dispositions.parquet`) :
    estimer    --run R --modele M            compte les jetons (gratuit) et estime le coût
    soumettre  --run R --modele M --approuve-usd X
    recuperer  --run R --modele M            lit le lot, valide, écrit les JSONL, relance les
                                             réponses invalides (jusqu'à `codage.essais_max`)

Sorties, dans `<run>/<modele>/` : `manifeste.json`, `resultats.jsonl` (une ligne finale par
disposition), `tentatives.jsonl` (toutes les réponses brutes).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import anthropic
import pandas as pd
from dotenv import load_dotenv

from src.analysis.statistiques import strate
from src.coding import codebook as cb
from src.coding.estimation import cout
from src.normalize.commun import RACINE, charger_config

NATURES = {
    "loi": "loi promulguée (texte final)",
    "projet_initial": "projet de loi initial (version déposée)",
    "ordonnance": "ordonnance",
    "decret": "décret réglementaire",
    "amendement_an": "amendement",
    "amendement_senat": "amendement",
}
# « LOI n° 2018-778 du 10 septembre 2018 » en tête de titre : numéro (donc année) et date (règle 9)
_ENTETE = re.compile(
    r"^\s*(?:loi(?:\s+organique|\s+constitutionnelle)?|ordonnance|décret|arrêté)\s+n[°o]\s*"
    r"[\w.-]+\s+du\s+\d{1,2}(?:er)?\s+\w+\s+\d{4}\s*",
    re.IGNORECASE,
)


# --- message et requête -------------------------------------------------------------------


def _s(x) -> str:
    return x if isinstance(x, str) else ""


def anonymiser_titre(titre: str) -> str:
    """Retire l'en-tête « Nature n° AAAA-NNN du JJ mois AAAA » (numéro et date) du titre."""
    return _ENTETE.sub("", _s(titre)).strip()


def message_utilisateur(r: dict) -> str:
    """Message utilisateur d'une disposition : sans auteur, date, législature ni gouvernement."""
    s = strate(pd.DataFrame([r])).iloc[0]
    amendement = r.get("type_disposition") == "amendement"
    lignes = [
        f"Identifiant : {r['id']}",
        f"Nature : {NATURES[s]}",
        f"Texte : {anonymiser_titre(r.get('texte_titre'))}",
    ]
    if amendement:
        lignes.append(f"Amendement à l'article : {_s(r.get('article_vise')) or 'non précisé'}")
    else:
        lignes.append(f"Article : {_s(r.get('numero_article')) or 'sans numéro'}")
    lignes += ["---", _s(r.get("texte"))]
    if amendement and _s(r.get("expose")):
        lignes += ["Exposé sommaire :", r["expose"]]
    if not amendement and _s(r.get("texte_abroge")):
        lignes += ["---", "Texte abrogé par cette disposition (version en vigueur la veille) :"]
        lignes.append(r["texte_abroge"])
    return "\n".join(lignes)


def custom_id(id_disposition: str, tentative: int = 1) -> str:
    """Identifiant de requête (^[a-zA-Z0-9_-]{1,64}$), stable et réversible via le manifeste."""
    h = "h" + hashlib.sha1(id_disposition.encode()).hexdigest()[:20]
    return h if tentative == 1 else f"{h}-t{tentative}"


def parametres(cfg: dict, modele: str, systeme: str) -> dict:
    """Paramètres communs à toutes les requêtes d'un modèle (message système mis en cache)."""
    c = cfg["codage"]
    p: dict = {
        "model": modele,
        "max_tokens": c["max_tokens"],
        "system": [{"type": "text", "text": systeme, "cache_control": {"type": "ephemeral"}}],
    }
    if modele in c["reflexion"]:
        p["thinking"] = c["reflexion"][modele]
    if modele in c.get("effort", {}):
        p["output_config"] = {"effort": c["effort"][modele]}
    return p


def messages_requete(user: str, brute: str = "", erreurs: list[str] | None = None) -> list[dict]:
    """Un tour ; pour un réessai, ajoute la réponse invalide et la liste des erreurs."""
    msgs = [{"role": "user", "content": user}]
    if brute.strip():
        corr = (
            "Ta réponse n'est pas conforme au format de sortie : "
            + " ; ".join((erreurs or ["JSON illisible"])[:8])
            + ". Renvoie uniquement l'objet JSON complet et corrigé."
        )
        msgs += [{"role": "assistant", "content": brute.strip()}, {"role": "user", "content": corr}]
    return msgs


# --- lecture des réponses -----------------------------------------------------------------


def extraire_json(texte: str) -> tuple[object | None, str | None]:
    """Objet JSON de la réponse (clôtures ``` tolérées) ou message d'erreur."""
    t = texte.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j < i:
        return None, "aucun objet JSON dans la réponse"
    try:
        return json.loads(t[i : j + 1]), None
    except json.JSONDecodeError as e:
        return None, f"JSON invalide : {e}"


def evaluer(brute: str, id_attendu: str, texte_source: str) -> dict:
    """Valide une réponse brute : schéma, identifiant recopié, extrait retrouvé dans le texte."""
    rep, err = extraire_json(brute)
    erreurs = [err] if err else cb.erreurs_schema(rep)
    if not erreurs and rep["id"] != id_attendu:
        erreurs.append(f"id : {rep['id']!r} au lieu de {id_attendu!r}")
    ok = not erreurs
    return {
        "valide": ok,
        "erreurs": erreurs,
        "reponse": rep if ok else None,
        "extrait_trouve": cb.extrait_dans_texte(rep["extrait_cite"], texte_source) if ok else None,
    }


def cout_reel(usage: dict, tarif: list[float], e: dict, lecture: float) -> float:
    """Coût en dollars d'une réponse de lot d'après son `usage` (remise du lot comprise)."""
    entree, sortie = tarif
    lot = e["remise_lot"]
    simple = usage.get("input_tokens", 0) * entree
    ecriture = usage.get("cache_creation_input_tokens", 0) * entree * e["cache_ecriture"]
    lu = usage.get("cache_read_input_tokens", 0) * entree * lecture
    return lot * (simple + ecriture + lu + usage.get("output_tokens", 0) * sortie) / 1e6


# --- état d'un run ------------------------------------------------------------------------


class Run:
    def __init__(self, cfg: dict, donnees: Path, run: str, modele: str):
        self.cfg, self.run, self.modele = cfg, run, modele
        base = donnees / cfg["codage"]["dossier"] / run
        self.entree = base / "dispositions.parquet"
        self.dossier = base / modele
        self.manifeste_chemin = self.dossier / "manifeste.json"
        self.resultats = self.dossier / "resultats.jsonl"
        self.tentatives = self.dossier / "tentatives.jsonl"

    def dispositions(self) -> pd.DataFrame:
        return pd.read_parquet(self.entree)

    def manifeste(self) -> dict:
        if self.manifeste_chemin.exists():
            return json.loads(self.manifeste_chemin.read_text(encoding="utf-8"))
        return {}

    def ecrire_manifeste(self, m: dict) -> None:
        self.dossier.mkdir(parents=True, exist_ok=True)
        self.manifeste_chemin.write_text(
            json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8"
        )


def ajouter_jsonl(chemin: Path, lignes: list[dict]) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("a", encoding="utf-8") as f:
        for ligne in lignes:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")


def lire_jsonl(chemin: Path) -> list[dict]:
    if not chemin.exists():
        return []
    return [json.loads(x) for x in chemin.read_text(encoding="utf-8").splitlines() if x.strip()]


# --- estimation ---------------------------------------------------------------------------


def _compter(client, modele: str, user: str, systeme: str, thinking: dict | None) -> int:
    kw = {"thinking": thinking} if thinking else {}
    r = client.messages.count_tokens(
        model=modele, system=systeme, messages=[{"role": "user", "content": user}], **kw
    )
    return r.input_tokens


def estimer(client, cfg: dict, run: Run, mesure: dict, marge: float | None = None) -> dict:
    """Jetons exacts (endpoint gratuit) puis coût du lot : scénario central (cache) et haut."""
    e, c = cfg["estimation"], cfg["codage"]
    systeme = cb.rendre_systeme()
    df = run.dispositions()
    users = [message_utilisateur(r) for r in df.to_dict("records")]
    thinking = c["reflexion"].get(run.modele)
    base = _compter(client, run.modele, "x", systeme, thinking)
    with ThreadPoolExecutor(max_workers=4) as pool:
        totaux = list(pool.map(lambda u: _compter(client, run.modele, u, systeme, thinking), users))
    jetons_message = sum(t - base + 1 for t in totaux)
    sans_systeme = _compter(client, run.modele, "x", "x", thinking)
    jetons_systeme = base - sans_systeme + 1
    sortie = mesure["modeles"][run.modele]["jetons_sortie_type"]["pertinent"]
    marge = c["marge_estimation"] if marge is None else marge
    r = cout(
        cfg["api"]["tarifs"][run.modele],
        len(df),
        jetons_message,
        jetons_systeme,
        sortie + c["jetons_raisonnement_estimes"],
        e,
        e["cache_lecture"][run.modele],
    )
    return {
        "modele": run.modele,
        "dispositions": len(df),
        "jetons_systeme": jetons_systeme,
        "jetons_messages": jetons_message,
        "jetons_sortie_par_disposition": sortie + c["jetons_raisonnement_estimes"],
        "marge": marge,
        "cout_central_usd": round(r["central"] * marge, 4),
        "cout_haut_usd": round(r["haut"] * marge, 4),
        "seuil_lot_usd": cfg["budget"]["seuil_lot_usd"],
        "systeme_sha256": hashlib.sha256(systeme.encode()).hexdigest(),
    }


def controle_budget(cfg: dict, cout_usd: float, approuve: float | None, depasser: bool) -> None:
    """Arrête le programme si le coût dépasse le montant approuvé ou le seuil du budget."""
    seuil = cfg["budget"]["seuil_lot_usd"]
    if approuve is None or cout_usd > approuve:
        sys.exit(
            f"ARRÊT : coût estimé {cout_usd:.4f} $ (haut) ; --approuve-usd doit être au moins égal."
        )
    if cout_usd > seuil and not depasser:
        sys.exit(
            f"ARRÊT : {cout_usd:.2f} $ dépasse le seuil de {seuil} $ ; --depasser-seuil requis."
        )


# --- envoi et récupération ----------------------------------------------------------------


def soumettre(client, cfg: dict, run: Run, ids: list[str] | None, tentative: int, m: dict) -> dict:
    """Crée un lot pour `ids` (tous si None) ; met à jour et renvoie le manifeste."""
    systeme = cb.rendre_systeme()
    base = parametres(cfg, run.modele, systeme)
    df = run.dispositions().set_index("id", drop=False)
    ids = list(df.index) if ids is None else ids
    erreurs_prec = m.get("a_corriger", {})
    requetes, attente = [], {}
    for i in ids:
        user = message_utilisateur(df.loc[i].to_dict())
        prec = erreurs_prec.get(i, {})
        params = {
            **base,
            "messages": messages_requete(user, prec.get("brute", ""), prec.get("erreurs")),
        }
        cid = custom_id(i, tentative)
        requetes.append({"custom_id": cid, "params": params})
        attente[cid] = i
    lot = client.messages.batches.create(requests=requetes)
    m.setdefault("lots", []).append(
        {
            "batch_id": lot.id,
            "tentative": tentative,
            "n": len(requetes),
            "soumis_le": datetime.now(UTC).isoformat(timespec="seconds"),
        }
    )
    m["attente"] = attente
    m["a_corriger"] = {}
    m["codebook_sha256"] = cb.empreinte()
    run.ecrire_manifeste(m)
    return m


def _usage(msg) -> dict:
    u = msg.usage
    return {
        k: getattr(u, k, 0) or 0
        for k in (
            "input_tokens",
            "output_tokens",
            "cache_creation_input_tokens",
            "cache_read_input_tokens",
        )  # fmt: skip
    }


def recuperer(client, cfg: dict, run: Run, approuve: float | None, depasser: bool) -> dict:
    """Lit le dernier lot ; écrit les résultats finaux ; prépare et envoie les réessais."""
    m = run.manifeste()
    if not m.get("attente"):
        sys.exit("Aucun lot en attente.")
    lot = m["lots"][-1]
    etat = client.messages.batches.retrieve(lot["batch_id"])
    if etat.processing_status != "ended":
        print(f"Lot {lot['batch_id']} : {etat.processing_status}, {etat.request_counts}")
        return m
    df = run.dispositions().set_index("id", drop=False)
    essais_max = cfg["codage"]["essais_max"]
    tarif = cfg["api"]["tarifs"][run.modele]
    e = cfg["estimation"]
    date = (etat.ended_at or datetime.now(UTC)).isoformat(timespec="seconds")
    finals, bruts, a_relancer = [], [], {}
    cout_lot = 0.0
    for res in client.messages.batches.results(lot["batch_id"]):
        i = m["attente"].get(res.custom_id)
        if i is None:
            continue
        brute, usage, modele_exact, stop = "", {}, None, None
        if res.result.type == "succeeded":
            msg = res.result.message
            brute = "".join(b.text for b in msg.content if b.type == "text")
            usage, modele_exact, stop = _usage(msg), msg.model, msg.stop_reason
            cout_lot += cout_reel(usage, tarif, e, e["cache_lecture"][run.modele])
            source = [_s(df.loc[i, c]) for c in ("texte", "expose", "texte_abroge") if c in df]
            ev = evaluer(brute, i, "\n".join(source))
            if stop == "max_tokens":
                ev["valide"], ev["reponse"] = False, None
                ev["erreurs"] = ["réponse tronquée (max_tokens)"] + ev["erreurs"]
        else:
            ev = {"valide": False, "erreurs": [f"requête {res.result.type}"], "reponse": None,
                  "extrait_trouve": None}  # fmt: skip
        enreg = {
            "id": i, "custom_id": res.custom_id, "modele": modele_exact,
            "modele_demande": run.modele, "codebook_version": cb.charger()["version"],
            "codebook_sha256": m["codebook_sha256"], "date_codage": date,
            "batch_id": lot["batch_id"], "tentative": lot["tentative"], "stop_reason": stop,
            "usage": usage, "brute": brute, **ev,
        }  # fmt: skip
        bruts.append(enreg)
        if ev["valide"] or lot["tentative"] >= essais_max:
            finals.append(enreg)
        else:
            a_relancer[i] = {"brute": brute, "erreurs": ev["erreurs"]}
    ajouter_jsonl(run.tentatives, bruts)
    ajouter_jsonl(run.resultats, finals)
    lot.update(statut="traite", cout_reel_usd=round(cout_lot, 5), ended_at=date)
    m["attente"] = {}
    run.ecrire_manifeste(m)
    print(f"Lot traité : {len(bruts)} réponses, {len(finals)} définitives, "
          f"{len(a_relancer)} à relancer ; coût réel {cout_lot:.4f} $")  # fmt: skip
    if a_relancer:
        # estimation du réessai : coût moyen par requête du lot × 1,5 (tour de correction ajouté)
        par_requete = cout_lot / max(len(bruts), 1)
        estime = par_requete * len(a_relancer) * 1.5
        controle_budget(cfg, estime, approuve, depasser)
        m["a_corriger"] = a_relancer
        m = soumettre(client, cfg, run, list(a_relancer), lot["tentative"] + 1, m)
        print(f"Réessai : {len(a_relancer)} requêtes (≈ {estime:.4f} $) ; relancer `recuperer`.")
    return m


# --- ligne de commande --------------------------------------------------------------------


def _client(donnees: Path) -> anthropic.Anthropic:
    load_dotenv(donnees / ".env")
    return anthropic.Anthropic()


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("action", choices=["estimer", "soumettre", "recuperer", "systeme"])
    p.add_argument("--run", default="pilote")
    p.add_argument("--modele", default=None, help="défaut : codage.modele_production")
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/ et .env")
    p.add_argument("--approuve-usd", type=float, default=None, help="coût maximal approuvé")
    p.add_argument("--depasser-seuil", action="store_true")
    args = p.parse_args(argv)
    cfg = charger_config()

    if args.action == "systeme":
        print(cb.rendre_systeme())
        return 0
    args.modele = args.modele or cfg["codage"].get("modele_production")
    if not args.modele:
        p.error("--modele est requis")
    if args.modele not in cfg["api"]["tarifs"]:
        p.error(f"modèle sans tarif dans config.yaml : {args.modele}")
    run = Run(cfg, args.donnees, args.run, args.modele)
    client = _client(args.donnees)

    if args.action == "estimer":
        mesure = json.loads((RACINE / "analysis" / "jetons.json").read_text(encoding="utf-8"))
        est = estimer(client, cfg, run, mesure)
        m = run.manifeste()
        m["estimation"] = est
        run.ecrire_manifeste(m)
        print(json.dumps(est, indent=2, ensure_ascii=False))
    elif args.action == "soumettre":
        m = run.manifeste()
        if "estimation" not in m:
            sys.exit("ARRÊT : aucune estimation préalable ; lancer `estimer` d'abord.")
        if m.get("attente") or m.get("lots"):
            sys.exit("ARRÊT : un lot existe déjà pour ce run.")
        controle_budget(
            cfg, m["estimation"]["cout_haut_usd"], args.approuve_usd, args.depasser_seuil
        )
        m = soumettre(client, cfg, run, None, 1, m)
        print(f"Lot envoyé : {m['lots'][-1]['batch_id']} ({m['lots'][-1]['n']} requêtes)")
    else:
        recuperer(client, cfg, run, args.approuve_usd, args.depasser_seuil)
    return 0


if __name__ == "__main__":
    sys.exit(main())
