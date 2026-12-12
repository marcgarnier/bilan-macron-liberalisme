"""Données de l'explorateur des textes et du jeu « À vous de coder » (session 24, D-052).

Écrit, à partir des codes de production (`codes_lois.parquet`), de la table des dispositions
et des réponses de l'IA (données locales, non versionnées), des fichiers JSON versionnés dans
`site/corpus/` : la CI, qui n'a pas les données brutes, ne relance pas ce script.

- `textes.json` : un texte par ligne (titre, type, date, gouvernement, effectifs et, s'il
  n'est pas masqué, le décompte des sens par dimension) ;
- `textes/<id>.json` : les articles d'un texte non masqué, avec leurs codes, l'extrait cité,
  la justification et le lien Légifrance ;
- `jeu.json` : le paquet de mesures du jeu.

Masquage (choix du chercheur, 2026-12-11) : tant que `site.explorateur.retest_fait` est faux,
les textes qui contiennent un article du pilote, de l'ancrage ou d'un échantillon de
validation (ou dont le dossier en contient un) sont listés sans aucun code, comme pour les
mesures marquantes (D-050). Après le retest, passer le réglage à `true` et relancer.

Paquet du jeu (`site.jeu`) : articles adoptés, pertinents, de confiance 3, extrait cité
retrouvé, non masqués, qui touchent une seule dimension, avec un sens net (±1), et assez
courts pour être lus en entier ; un article par texte ; tirage fixé par une graine ; autant de
mesures dans chaque sens pour une même dimension.

Codes, extraits et justifications sont ceux de l'IA, sans retouche.

Usage :
    uv run python -m src.site.explorateur [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.normalize.commun import RACINE, charger_config
from src.site.donnees import DIMENSIONS, nb
from src.site.exemple import DEFINITIONS, INTENSITES, exclus

# Types de texte regroupés pour les filtres de la page.
GROUPES = {
    "loi": "loi",
    "loi_organique": "loi",
    "loi_constitutionnelle": "loi",
    "ordonnance": "ordonnance",
    "projet_de_loi": "projet",
    "projet_de_loi_organique": "projet",
    "projet_de_loi_constitutionnelle": "projet",
}
LEGIFRANCE_TEXTE = "https://www.legifrance.gouv.fr/jorf/id/{}"


def titre_court(titre: str) -> str:
    """Retire l'appel de note final du Journal officiel : « … social (1) » → « … social »."""
    return re.sub(r"\s*\(\d+\)\s*$", "", " ".join(str(titre).split())).strip()


def nom_fichier(texte_id: str) -> str:
    """Nom de fichier sûr pour un identifiant de texte."""
    return re.sub(r"[^A-Za-z0-9_-]", "_", str(texte_id)) + ".json"


def _dir(x) -> int | None:
    """Direction codée : None si la dimension n'est pas touchée (NC)."""
    return None if pd.isna(x) else int(x)


def masque(cfg: dict, meta: pd.DataFrame) -> pd.Series:
    """Vrai pour les articles dont le texte reste masqué jusqu'au retest."""
    if cfg["site"]["explorateur"]["retest_fait"]:
        return pd.Series(False, index=meta.index)
    return exclus(cfg, meta)


# --- lecture --------------------------------------------------------------------------------


def reponses(cfg: dict, donnees: Path) -> pd.DataFrame:
    """Extrait cité, justification et motif de non-pertinence des réponses valides."""
    base = donnees / cfg["codage"]["dossier"]
    lignes = []
    for f in sorted(base.glob(f"lois_*/{cfg['codage']['modele_production']}/resultats.jsonl")):
        with f.open(encoding="utf-8") as fh:
            for ligne in fh:
                e = json.loads(ligne)
                if e.get("valide"):
                    r = e["reponse"]
                    lignes.append({"id": e["id"], "extrait_cite": r.get("extrait_cite") or "",
                                   "justification": r.get("justification") or "",
                                   "motif": r.get("motif_non_pertinent"),
                                   "extrait_trouve": bool(e.get("extrait_trouve"))})  # fmt: skip
    return pd.DataFrame(lignes).drop_duplicates("id", keep="last")


def lire(cfg: dict, donnees: Path) -> pd.DataFrame:
    """Une ligne par article codé : codes, métadonnées, texte, réponse de l'IA, masquage."""
    codes = pd.read_parquet(donnees / "data/processed/codes_lois.parquet")
    colonnes = ["id", "texte_id", "dossier_id", "numero_article", "ordre", "texte", "lien"]
    meta = pd.read_parquet(donnees / cfg["normalisation"]["sortie"], columns=colonnes)
    meta = meta[meta.id.isin(codes.id)].reset_index(drop=True)
    meta = meta.assign(masque=masque(cfg, meta).to_numpy())
    codes = codes.merge(meta.drop(columns="texte_id"), on="id", how="left", validate="1:1")
    codes["masque"] = codes.masque.fillna(True).astype(bool)
    codes = codes.merge(reponses(cfg, donnees), on="id", how="left", validate="1:1")
    codes["extrait_trouve"] = codes.extrait_trouve.fillna(False).astype(bool)
    return codes


# --- explorateur ----------------------------------------------------------------------------


def _decompte(a: pd.DataFrame) -> dict:
    """Par dimension : [libéral, non libéral, sans direction nette] des articles pertinents."""
    p = a[a.pertinent]
    return {d: [int((p[f"dir_{d}"] == 1).sum()), int((p[f"dir_{d}"] == -1).sum()),
                int((p[f"dir_{d}"] == 0).sum())] for d in DIMENSIONS}  # fmt: skip


def article(r) -> dict:
    """Un article dans le fichier de son texte (clés courtes : le fichier est téléchargé)."""
    o = {"n": str(r.numero_article), "u": r.lien, "p": bool(r.pertinent),
         "c": int(r.confiance),
         "d": [[_dir(getattr(r, f"dir_{d}")), int(getattr(r, f"int_{d}"))]
               for d in DIMENSIONS],
         "x": r.extrait_cite if isinstance(r.extrait_cite, str) else "",
         "j": r.justification if isinstance(r.justification, str) else ""}  # fmt: skip
    if not r.pertinent and isinstance(r.motif, str):
        o["m"] = r.motif
    if r.contrainte_externe != "aucune":
        o["ce"] = r.contrainte_externe
    if r.temporalite != "permanente":
        o["t"] = r.temporalite
    return o


def textes(codes: pd.DataFrame) -> tuple[list[dict], dict[str, list[dict]]]:
    """Liste des textes et, pour chaque texte non masqué, la liste de ses articles."""
    liste, fichiers = [], {}
    codes = codes.sort_values(["date", "texte_id", "ordre", "id"], na_position="last")
    for tid, a in codes.groupby("texte_id", sort=False):
        r = a.iloc[0]
        lien = LEGIFRANCE_TEXTE.format(tid) if str(tid).startswith("JORFTEXT") else r.lien
        m = bool(a.masque.any())
        t = {"id": str(tid), "titre": titre_court(r.texte_titre),
             "type": GROUPES.get(r.type_texte, "loi"), "date": str(r.date)[:10],
             "gouv": r.gouvernement, "adopte": bool(r.adopte), "n": len(a),
             "np": int(a.pertinent.sum()), "u": lien, "masque": m}  # fmt: skip
        if not m:
            t["f"] = nom_fichier(tid)
            t["d"] = _decompte(a)
            fichiers[t["f"]] = [article(x) for x in a.itertuples()]
        liste.append(t)
    return liste, fichiers


# --- jeu ------------------------------------------------------------------------------------


def candidats_jeu(codes: pd.DataFrame, p: dict) -> pd.DataFrame:
    """Articles éligibles au jeu, avec leur dimension et leur sens."""
    dirs = codes[[f"dir_{d}" for d in DIMENSIONS]]
    une_seule = dirs.notna().sum(axis=1) == 1
    longueur = codes.texte.fillna("").str.len()
    c = codes[codes.adopte & codes.pertinent & (codes.confiance == 3) & codes.extrait_trouve
              & ~codes.masque & une_seule & longueur.between(p["longueur_min"],
                                                              p["longueur_max"])]  # fmt: skip
    c = c.assign(dim=dirs.loc[c.index].notna().idxmax(axis=1).str.removeprefix("dir_"))
    c = c.assign(sens=[int(r[f"dir_{r.dim}"]) for _, r in c.iterrows()] if len(c) else [])
    return c[c.sens != 0]


def tirer_jeu(codes: pd.DataFrame, p: dict, graine: int) -> pd.DataFrame:
    """Paquet du jeu : par dimension, autant de mesures dans chaque sens (au plus `par_sens`),
    un article par texte, ordre mélangé par la graine."""
    c = candidats_jeu(codes, p)
    rng = np.random.default_rng(graine)
    c = c.assign(_alea=rng.random(len(c))).sort_values(["_alea", "id"])
    c = c.drop_duplicates("texte_id")
    choix = []
    for d in DIMENSIONS:
        par = {s: c[(c.dim == d) & (c.sens == s)] for s in (-1, 1)}
        k = min(p["par_sens"], len(par[-1]), len(par[1]))
        choix += [par[s].head(k) for s in (-1, 1)]
    paquet = pd.concat(choix) if choix else c.head(0)
    paquet = paquet.assign(_alea=rng.random(len(paquet))).sort_values(["_alea", "id"])
    return paquet.drop(columns="_alea")


def mesure_jeu(r) -> dict:
    k = int(getattr(r, f"int_{r.dim}"))
    return {"id": r.id, "dim": r.dim, "s": int(r.sens), "k": k,
            "titre": titre_court(r.texte_titre), "n": str(r.numero_article),
            "gouv": r.gouvernement, "date": str(r.date)[:10],
            "texte": "\n".join(x.strip() for x in str(r.texte).splitlines() if x.strip()),
            "regle": DEFINITIONS[(r.dim, int(r.sens))], "intensite": INTENSITES[k],
            "x": r.extrait_cite, "j": r.justification, "u": r.lien}  # fmt: skip


# --- écriture -------------------------------------------------------------------------------


def _json(obj, chemin: Path) -> None:
    chemin.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")  # fmt: skip


def ecrire(cfg: dict, codes: pd.DataFrame, sortie: Path) -> dict:
    """Écrit `site/corpus/` (en remplaçant les fichiers de textes d'une version antérieure)."""
    liste, fichiers = textes(codes)
    dossier = sortie / "textes"
    dossier.mkdir(parents=True, exist_ok=True)
    for f in dossier.glob("*.json"):
        if f.name not in fichiers:
            f.unlink()
    for nom, articles in fichiers.items():
        _json(articles, dossier / nom)
    retest = bool(cfg["site"]["explorateur"]["retest_fait"])
    regles = {f"{d}:{s}": DEFINITIONS[(d, s)] for d in DIMENSIONS for s in (-1, 1)}
    _json({"retest_fait": retest, "regles": regles, "textes": liste}, sortie / "textes.json")
    p = cfg["site"]["jeu"]
    paquet = tirer_jeu(codes, p, p["graine"])
    _json([mesure_jeu(r) for r in paquet.itertuples()], sortie / "jeu.json")
    return {
        "textes": len(liste),
        "masques": sum(t["masque"] for t in liste),
        "fichiers": len(fichiers),
        "jeu": paquet.dim.value_counts().to_dict(),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--donnees", type=Path, default=RACINE)
    a = ap.parse_args(argv)
    cfg = charger_config()
    codes = lire(cfg, a.donnees)
    sortie = RACINE / cfg["site"]["dossier"] / "corpus"
    r = ecrire(cfg, codes, sortie)
    print(f"{nb(r['textes'], 0)} textes, dont {nb(r['masques'], 0)} masqués jusqu'au retest ; "
          f"{nb(r['fichiers'], 0)} fichiers de textes")  # fmt: skip
    print("Jeu : " + ", ".join(f"{d} {n}" for d, n in sorted(r["jeu"].items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
