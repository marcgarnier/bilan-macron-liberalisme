"""Article codé pas à pas de la page « La méthode » (session 21, DECISIONS D-049).

Lit le code de production de l'article `site.exemple_methode` (config.yaml) et ses
métadonnées, vérifie qu'il n'appartient ni au pilote, ni aux textes d'ancrage, ni à un
échantillon de validation (ni à un texte ou dossier qui en contient), puis écrit
`site/exemples/_methode.md`, inclus par `site/methode.qmd`. Le fichier écrit est versionné :
la CI, qui n'a pas les données brutes, ne relance pas ce script.

Les explications de chaque étape sont des définitions du codebook (sections 6 à 10), choisies
selon la valeur codée ; l'extrait cité et la justification sont ceux de l'IA, sans retouche.

Usage :
    uv run python -m src.site.exemple [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

from src.normalize.commun import RACINE, charger_config
from src.site.donnees import DIMENSIONS, LIBELLES

# Définitions du codebook (sections 6, 7 et 8), par dimension et par sens.
DEFINITIONS = {
    ("economique", 1): "étend le rôle du marché, de la concurrence et de la liberté "
    "contractuelle, ou réduit les prélèvements et la dépense publics",
    ("economique", -1): "étend l'allocation, la propriété ou l'encadrement publics",
    ("libertes_publiques", 1): "limite le pouvoir de contrainte de l'État, renforce les "
    "garanties qui l'encadrent ou étend les libertés civiles",
    ("libertes_publiques", -1): "étend les prérogatives de contrainte de l'État, allège leur "
    "contrôle ou restreint l'exercice d'une liberté",
    ("societale", 1): "élargit l'éventail des choix de vie permis ou reconnaît également des "
    "modes de vie différents",
    ("societale", -1): "impose ou privilégie une conception particulière de la vie bonne, ou "
    "interdit un comportement qui ne nuit qu'à son auteur",
}
# Section 10 du codebook.
INTENSITES = {
    1: "recalibrage d'un instrument qui existe déjà (taux, seuil, durée, montant, périmètre)",
    2: "création, suppression ou remplacement d'un instrument",
    3: "changement des objectifs ou de la logique d'ensemble d'un domaine (usage rare)",
}
CONFIANCES = {
    3: "texte clair, règle applicable sans hésitation",
    2: "application d'une règle qui demande une interprétation",
    1: "doute sérieux, ou effets opposés sans effet dominant",
}


def _direction(x) -> int | None:
    if x is None or str(x).upper() == "NC":
        return None
    return int(float(str(x).replace("−", "-").replace("+", "")))


def _echapper(ligne: str) -> str:
    """Neutralise la syntaxe Markdown d'une ligne de texte juridique."""
    ligne = re.sub(r"([\\*_\[\]<>`|])", r"\\\1", ligne.strip())
    return re.sub(r"^(#|\d+\.|[-+]) ", r"\\\1 ", ligne)


def _code(direction: int | None, intensite: int) -> str:
    if direction is None:
        return "NC"
    if direction == 0:
        return "0"
    return f"{'+1' if direction > 0 else '−1'} (intensité {intensite})"


def rediger(meta: dict, rep: dict) -> str:
    """Bloc Markdown de l'article codé pas à pas."""
    titre = re.sub(r"\s*\(\d+\)\s*$", "", meta["texte_titre"]).strip()
    lignes_texte = [_echapper(x) for x in str(meta["texte"]).splitlines() if x.strip()]
    dims = {d: (_direction(rep["dimensions"][d]["direction"]),
                int(rep["dimensions"][d]["intensite"])) for d in DIMENSIONS}  # fmt: skip
    touchees = [d for d in DIMENSIONS if dims[d][0] is not None]
    o = ["<!-- Écrit par src/site/exemple.py : ne pas modifier à la main. -->", ""]
    o += ["::: {.article-loi}", f"[{titre}]{{.article-loi-titre}}", "",
          f"**Article {meta['numero_article']}**", ""]  # fmt: skip
    o += ["\n\n".join(lignes_texte), "", f"[Lire l'article sur Légifrance]({meta['lien']})",
          ":::", ""]  # fmt: skip

    o += ["::: {.etape}", "### 1. L'article change-t-il le droit ?", ""]
    if rep["pertinent"]:
        o += ["**Code de l'IA : pertinent.** L'article change ce que des personnes, des "
              "entreprises ou l'État peuvent ou doivent faire, dans au moins une des trois "
              "dimensions. Les articles purement techniques (coordination entre textes, "
              "revalorisation automatique, organisation interne des administrations) sont "
              "écartés comme « non pertinents ».", ":::", ""]  # fmt: skip
    else:
        o += [f"**Code de l'IA : non pertinent** ({rep.get('motif_non_pertinent')}).", ":::",
              ""]  # fmt: skip

    o += ["::: {.etape}", "### 2. Quelles dimensions sont touchées ?", "",
          "Chaque dimension est codée séparément : « NC » si l'article ne la touche pas, "
          "0 s'il la touche sans direction nette, +1 (sens libéral) ou −1 (sens non libéral) "
          "sinon, avec une intensité de 1 à 3.", "",
          "| Dimension | Code de l'IA |", "| --- | --- |"]  # fmt: skip
    o += [f"| {LIBELLES[d]} | {_code(*dims[d])} |" for d in DIMENSIONS]
    o += [":::", ""]

    for d in touchees:
        s, k = dims[d]
        o += ["::: {.etape}", f"### 3. Dans quel sens ? ({LIBELLES[d]})", ""]
        if s:
            nom = "libéral" if s > 0 else "non libéral"
            o += [f"**Code de l'IA : {'+1' if s > 0 else '−1'}, sens {nom}.** Selon le "
                  f"codebook, une disposition va dans le sens {nom} lorsqu'elle "
                  f"{DEFINITIONS[(d, s)]}.", ""]  # fmt: skip
            o += ["### 4. Avec quelle intensité ?", "",
                  f"**Code de l'IA : {k}**, soit un {INTENSITES[k]}.", ":::", ""]  # fmt: skip
        else:
            o += ["**Code de l'IA : 0.** L'article touche cette dimension sans direction "
                  "nette.", ":::", ""]  # fmt: skip

    c = int(rep["confiance"])
    o += ["::: {.etape}", "### 5. Avec quelle confiance, et sur quelle preuve ?", "",
          f"**Confiance de l'IA : {c} sur 3** ({CONFIANCES[c]}). L'IA doit citer le passage "
          "qui fonde son code et justifier sa décision en une ou deux phrases :", "",
          f"> **Extrait cité** : « {_echapper(rep['extrait_cite'])} »", ">",
          f"> **Justification** : {_echapper(rep['justification'])}", "",
          "Cet article n'appartient à aucun échantillon vérifié par le chercheur : il est "
          "montré tel que l'IA l'a codé, sans correction.", ":::", ""]  # fmt: skip
    # titres d'étape hors de la table des matières
    return "\n".join(f"{x} {{.unlisted}}" if x.startswith("### ") else x for x in o)


# --- lecture des données ---------------------------------------------------------------------


def exclus(cfg: dict, meta: pd.DataFrame) -> pd.Series:
    """Vrai pour les articles du pilote, de l'ancrage ou des échantillons de validation, et
    pour tout article d'un texte ou d'un dossier qui en contient un."""
    from src.coding.pilote import ids_ancrage

    ids = set(ids_ancrage(meta, cfg))
    for f in (RACINE / cfg["validation"]["dossier"]).glob("*_ids.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        ids |= set(d.get("ids") or [x["id"] for x in d.get("items", [])])
    sel = meta[meta.id.isin(ids)]
    return (meta.id.isin(ids) | meta.texte_id.isin(set(sel.texte_id.dropna()))
            | meta.dossier_id.isin(set(sel.dossier_id.dropna())))  # fmt: skip


def lire(cfg: dict, donnees: Path, ident: str) -> tuple[dict, dict]:
    colonnes = ["id", "texte_id", "dossier_id", "texte_titre", "numero_article", "texte",
                "lien", "type_texte"]  # fmt: skip
    meta = pd.read_parquet(donnees / cfg["normalisation"]["sortie"], columns=colonnes)
    m = meta[meta.id == ident]
    if m.empty:
        raise ValueError(f"{ident} absent de la table des dispositions")
    if exclus(cfg, meta)[m.index].any():
        raise ValueError(f"{ident} appartient au pilote, à l'ancrage ou à la validation")
    base = donnees / cfg["codage"]["dossier"]
    for f in sorted(base.glob(f"lois_*/{cfg['codage']['modele_production']}/resultats.jsonl")):
        for ligne in f.read_text(encoding="utf-8").splitlines():
            if ident in ligne:
                e = json.loads(ligne)
                if e["id"] == ident and e.get("valide"):
                    return m.iloc[0].to_dict(), e["reponse"]
    raise ValueError(f"{ident} sans code de production valide")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--donnees", type=Path, default=RACINE)
    a = ap.parse_args(argv)
    cfg = charger_config()
    meta, rep = lire(cfg, a.donnees, cfg["site"]["exemple_methode"])
    sortie = RACINE / cfg["site"]["dossier"] / "exemples/_methode.md"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(rediger(meta, rep), encoding="utf-8")
    print(f"écrit : {sortie.relative_to(RACINE).as_posix()} ({meta['id']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
