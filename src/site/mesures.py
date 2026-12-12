"""Mesures marquantes des pages par dimension (session 22, DECISIONS D-050).

Pour chaque dimension et chaque sens (libéral, non libéral), choisit par une règle fixe
quelques articles adoptés, puis écrit `site/exemples/_mesures_<dimension>.md`, inclus par la
page de la dimension. Les fichiers écrits sont versionnés : la CI, qui n'a pas les données
brutes, ne relance pas ce script.

Règle (`site.mesures` dans config.yaml) :
1. articles adoptés, pertinents, codés +1 ou −1 sur la dimension, confiance 3, extrait cité
   retrouvé dans le texte ;
2. hors pilote, ancrage et échantillons de validation, et hors de tout texte ou dossier qui
   en contient un (le retest n'a pas eu lieu : D-049, CLAUDE.md) ;
3. classés par intensité décroissante, puis par saillance objective du texte décroissante
   (D-017 ; les ordonnances, sans débat, viennent après les lois), puis par date ;
4. un seul article par texte ; `par_sens` articles par sens, autant dans chaque sens.

Codes, extrait et justification sont ceux de l'IA, sans retouche.

Écrit aussi `site/exemples/_exemples_accueil.md` (session 27, D-060, D-061) : pour l'accueil,
un article par dimension et par sens, choisi par le chercheur (`site.mesures.exemples_accueil`)
parmi ceux qu'admet la règle ci-dessus (points 1 et 2, sens du code compris), en version courte.

Usage :
    uv run python -m src.site.mesures [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

from src.normalize.commun import RACINE, charger_config
from src.site.donnees import DIMENSIONS, LIBELLES, date_fr, nb
from src.site.exemple import _echapper, exclus

SENS_TITRE = {1: "Dans le sens libéral", -1: "Dans le sens non libéral"}


def numero_loi(titre: str) -> str | None:
    """« LOI n° 2020-901 du … » → « 2020-901 » (clé de la saillance objective)."""
    m = re.search(r"(\d{4}-\d+)", str(titre))
    return m.group(1) if m else None


def selectionner(codes: pd.DataFrame, dimension: str, direction: int, k: int) -> pd.DataFrame:
    """Articles marquants d'une dimension et d'un sens, selon la règle du module.

    `codes` : une ligne par article, avec `adopte`, `pertinent`, `confiance`, `exclu`,
    `extrait_trouve`, `dir_<d>`, `int_<d>`, `saillance`, `date`, `texte_id`."""
    c = codes[
        codes.adopte
        & codes.pertinent
        & (codes.confiance == 3)
        & codes.extrait_trouve
        & ~codes.exclu
        & (codes[f"dir_{dimension}"] == direction)
    ]
    c = c.assign(_int=c[f"int_{dimension}"], _sail=c.saillance.fillna(-1.0))
    c = c.sort_values(["_int", "_sail", "date", "id"], ascending=[False, False, True, True])
    return c.drop_duplicates("texte_id").head(k).drop(columns=["_int", "_sail"])


def choisis(codes: pd.DataFrame, exemples: dict) -> dict[str, dict[int, pd.DataFrame]]:
    """Articles de l'accueil choisis par le chercheur ; refuse un article que la règle
    n'admet pas (non adopté, confiance < 3, exclu de la validation, mauvais sens…)."""
    choix = {}
    for d in DIMENSIONS:
        choix[d] = {}
        for s, cle in ((-1, "non_liberal"), (1, "liberal")):
            ident = exemples[d][cle]["id"]
            ligne = codes[(codes.id == ident) & codes.adopte & codes.pertinent
                          & (codes.confiance == 3) & codes.extrait_trouve & ~codes.exclu
                          & (codes[f"dir_{d}"] == s)]  # fmt: skip
            if ligne.empty:
                raise ValueError(f"{ident} n'est pas admis pour {d} ({cle})")
            choix[d][s] = ligne.assign(explication=exemples[d][cle].get("explication", ""))
    return choix


def _extrait(texte: str, longueur: int) -> str:
    texte = " ".join(str(texte).split())
    if len(texte) <= longueur:
        return texte
    return texte[:longueur].rsplit(" ", 1)[0] + " (…)"


def rediger(dimension: str, choix: dict[int, pd.DataFrame], longueur: int) -> str:
    """Bloc Markdown des mesures marquantes d'une dimension (deux colonnes, une par sens)."""
    o = ["<!-- Écrit par src/site/mesures.py : ne pas modifier à la main. -->", "",
         "::: {.mesures}"]  # fmt: skip
    for s in (-1, 1):
        classe = "liberal" if s > 0 else "non-liberal"
        o += [f"::: {{.mesures-sens .{classe}}}", f"### {SENS_TITRE[s]} {{.unlisted}}", ""]
        for r in choix[s].itertuples():
            titre = re.sub(r"\s*\(\d+\)\s*$", "", str(r.texte_titre)).strip()
            k = int(getattr(r, f"int_{dimension}"))
            o += [f"::: {{.mesure .{classe}}}", f"<!-- {r.id} -->",
                  f"[{'Libéral →' if s > 0 else '← Non libéral'} · intensité {k} sur 3]"
                  "{.mesure-code}", "",
                  f"**{_echapper(titre)}, article {_echapper(str(r.numero_article))}**", "",
                  f"[{r.gouvernement} · {date_fr(r.date)}]{{.mesure-meta}}", "",
                  f"> « {_echapper(_extrait(r.extrait_cite, longueur))} »", "",
                  f"*Pourquoi ce code, selon l'IA :* {_echapper(r.justification)}", "",
                  f"[Lire l'article sur Légifrance]({r.lien})", ":::", ""]  # fmt: skip
        o += [":::", ""]
    o += [":::", ""]
    return "\n".join(o)


def _court(titre: str, numero: str, longueur: int) -> str:
    """Titre du texte raccourci, suivi du numéro d'article."""
    titre = re.sub(r"\s*\(\d+\)\s*$", "", str(titre)).strip()
    return f"{_extrait(titre, longueur)}, art. {numero}"


def rediger_accueil(choix: dict[str, dict[int, pd.DataFrame]], longueur: int) -> str:
    """Exemples de l'accueil : une ligne par dimension, non libéral à gauche, libéral à droite
    (comme l'axe des graphiques), un article par sens."""
    o = ["<!-- Écrit par src/site/mesures.py : ne pas modifier à la main. -->", "",
         "::: {.exemples-accueil}", "::: {.sens-titre}", "← Sens non libéral", ":::", "",
         "::: {.sens-titre}", "Sens libéral →", ":::", ""]  # fmt: skip
    for d in DIMENSIONS:
        o += [f"::: {{.exemple-dimension .{d}}}", LIBELLES[d], ":::", ""]
        for s in (-1, 1):
            classe = "liberal" if s > 0 else "non-liberal"
            lignes = list(choix[d][s].itertuples())
            if not lignes:
                o += [f"::: {{.exemple .{classe}}}", "Aucun article retenu.", ":::", ""]
                continue
            r = lignes[0]
            o += [
                f"::: {{.exemple .{classe}}}",
                f"<!-- {r.id} -->",
                f"**{_echapper(_court(r.texte_titre, r.numero_article, 110))}**",
                "",
            ]
            explication = " ".join(str(getattr(r, "explication", "") or "").split())
            if explication:
                o += [f"[En clair]{{.en-clair}} {_echapper(explication)}", ""]
            o += [f"[Le texte : « {_echapper(_extrait(r.extrait_cite, longueur))} »]"
                  "{.texte-loi}", "",
                  f"[{r.gouvernement} · {date_fr(r.date)} · [Légifrance]({r.lien})]"
                  "{.mesure-meta}", ":::", ""]  # fmt: skip
    o += [":::", ""]
    return "\n".join(o)


# --- lecture des données ---------------------------------------------------------------------


def reponses(cfg: dict, donnees: Path, ids: set[str]) -> pd.DataFrame:
    """Extrait cité et justification des codes de production valides, pour `ids`."""
    base = donnees / cfg["codage"]["dossier"]
    lignes = []
    for f in sorted(base.glob(f"lois_*/{cfg['codage']['modele_production']}/resultats.jsonl")):
        with f.open(encoding="utf-8") as fh:
            for ligne in fh:
                e = json.loads(ligne)
                if e["id"] in ids and e.get("valide"):
                    r = e["reponse"]
                    lignes.append({"id": e["id"], "extrait_cite": r["extrait_cite"],
                                   "justification": r["justification"],
                                   "extrait_trouve": bool(e.get("extrait_trouve"))})  # fmt: skip
    return pd.DataFrame(lignes).drop_duplicates("id", keep="last")


def lire(cfg: dict, donnees: Path) -> pd.DataFrame:
    """Codes de production (`codes_lois.parquet`), métadonnées des articles, exclusions et
    saillance objective du texte."""
    codes = pd.read_parquet(donnees / "data/processed/codes_lois.parquet")
    colonnes = ["id", "texte_id", "dossier_id", "numero_article", "lien"]
    meta = pd.read_parquet(donnees / cfg["normalisation"]["sortie"], columns=colonnes)
    meta = meta.assign(exclu=exclus(cfg, meta).to_numpy())
    codes = codes.merge(meta.drop(columns="texte_id"), on="id", how="left", validate="1:1")
    codes["exclu"] = codes.exclu.fillna(True).astype(bool)
    sail = pd.read_parquet(donnees / cfg["saillance"]["sortie_textes"],
                           columns=["unite_id", "saillance_indice"])  # fmt: skip
    sail = sail.drop_duplicates("unite_id").set_index("unite_id").saillance_indice
    est_loi = codes.type_texte.str.startswith("loi")
    codes["saillance"] = codes.texte_titre.map(numero_loi).map(sail).where(est_loi)
    candidats = codes[codes.adopte & codes.pertinent & (codes.confiance == 3) & ~codes.exclu]
    rep = reponses(cfg, donnees, set(candidats.id))
    codes = codes.merge(rep, on="id", how="left")
    codes["extrait_trouve"] = codes.extrait_trouve.fillna(False).astype(bool)
    return codes


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--donnees", type=Path, default=RACINE)
    a = ap.parse_args(argv)
    cfg = charger_config()
    p = cfg["site"]["mesures"]
    codes = lire(cfg, a.donnees)
    dossier = RACINE / cfg["site"]["dossier"] / "exemples"
    dossier.mkdir(parents=True, exist_ok=True)
    for d in DIMENSIONS:
        choix = {s: selectionner(codes, d, s, p["par_sens"]) for s in (-1, 1)}
        (dossier / f"_mesures_{d}.md").write_text(
            rediger(d, choix, p["longueur_extrait"]), encoding="utf-8"
        )
        print(f"{LIBELLES[d]} : {nb(len(choix[-1]), 0)} non libérales, "
              f"{nb(len(choix[1]), 0)} libérales")  # fmt: skip
    accueil = choisis(codes, p["exemples_accueil"])
    (dossier / "_exemples_accueil.md").write_text(
        rediger_accueil(accueil, p["longueur_accueil"]), encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
