"""Comparaison d'un recodage par un autre modèle avec le codage du chercheur et celui du LLM
de référence, sur un même échantillon de validation.

Reprend les mesures de `score_validation` (accord brut, alpha de Krippendorff, kappa
pondéré, erreurs graves et mineures) pour trois paires : chercheur–recodage,
chercheur–LLM de référence et LLM de référence–recodage. Aucun appel d'API.

Le fichier rendu est lu soit au format Excel du pipeline, soit sous la forme d'un export
texte tabulé (« ## Sheet: Codage » puis une ligne par disposition). Dans ce second cas,
les sauts de ligne des textes ont pu être aplatis : la jointure se fait par l'item et
l'identifiant de la clé, et les écarts d'empreinte sont signalés sans bloquer le calcul.

Usage :
    uv run python -m src.validation.comparer_recodage \\
        --rendu validation/test.xlsx --cle data/processed/validation/test_cle.parquet \\
        --recodage validation/recodage_opus/test_opus.jsonl --reference resultats.jsonl \\
        --sortie validation/rapports/test_recodage_opus
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.coding.codebook import DIMENSIONS
from src.validation.commun import CLES_CODEUR, COLONNES_TEXTE, codes_llm, lire_jsonl
from src.validation.score_validation import (
    AVERTISSEMENT,
    accords,
    ajouter_signes,
    erreurs,
    lire_rendu,
    verifier,
)

SEUILS = (0.80, 0.667)


def lire_rendu_texte(chemin: Path) -> pd.DataFrame:
    """Feuille « Codage » d'un export texte tabulé du fichier rendu."""
    lignes = chemin.read_text(encoding="utf-8").split("\n")
    i0 = lignes.index("## Sheet: Codage")
    entete = lignes[i0 + 2].split("\t")
    attendu = [t for _, t in COLONNES_TEXTE]
    if entete[: len(attendu)] != attendu:
        raise SystemExit(f"en-tête inattendu dans {chemin.name} : {entete[:8]}")
    cles = [c for c, _ in COLONNES_TEXTE] + CLES_CODEUR
    rangs = []
    for ligne in lignes[i0 + 3 :]:
        if ligne.startswith("## Sheet:"):
            break
        if ligne.strip():
            v = ligne.split("\t")
            v += [""] * (len(cles) - len(v))
            rangs.append(dict(zip(cles, v[: len(cles)], strict=True)))
    return pd.DataFrame(rangs)


def lire_humain(rendu: Path, cle: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    try:
        df, pb = lire_rendu(rendu)
    except Exception:  # export texte et non classeur Excel
        df, pb = lire_rendu_texte(rendu), []
    if pb:
        raise SystemExit(f"fichier rendu illisible : {pb}")
    codes, pb = verifier(df, cle)
    # Écarts d'empreinte tolérés (export texte aplati) ; tout autre problème est bloquant.
    bloquants = [p for p in pb if p["colonne"] not in ("Texte", "Empreinte")]
    if bloquants:
        for p in bloquants[:15]:
            print(p)
        raise SystemExit(f"{len(bloquants)} problème(s) dans le fichier rendu")
    n_emp = sum(p["colonne"] == "Texte" for p in pb)
    return codes, [{"empreintes_differentes": n_emp}]


def comparer(a: pd.DataFrame, b: pd.DataFrame, nom_a: str, nom_b: str) -> dict:
    """a joue le rôle de « _h » (référence de la paire), b celui de « _l »."""
    cols = ["id", "pertinent", "saillance"] + [
        f"{x}_{d}" for d in DIMENSIONS for x in ("dir", "int")
    ]
    t = a[cols + (["item"] if "item" in a.columns else [])].merge(
        b[cols], on="id", suffixes=("_h", "_l")
    )
    if "item" not in t.columns:
        t["item"] = t["id"]
    t = ajouter_signes(ajouter_signes(t, "_h"), "_l")
    acc = accords(t)
    err = erreurs(t)
    acc.insert(0, "paire", f"{nom_a} – {nom_b}")
    return {
        "paire": f"{nom_a} – {nom_b}",
        "n": len(t),
        "accords": acc,
        "graves": int(err.grave.sum()),
        "mineures": int(err.mineure.sum()),
        "t": t,
        "err": err,
    }


def _f(x, k=3):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{k}f}"


def lire_rapport_publie(path: Path, nom: str) -> dict:
    """Lit l'alpha par variable et les erreurs d'un rapport de validation déjà publié."""
    texte = path.read_text(encoding="utf-8")
    alphas, n = {}, None
    for ligne in texte.splitlines():
        c = [x.strip() for x in ligne.strip().strip("|").split("|")]
        if len(c) == 6 and c[0] not in ("variable", "---") and c[2].isdigit():
            alphas[c[0]] = float(c[4])
            if c[0] == "pertinent":
                n = int(c[2])
    graves = re.search(r"Erreurs graves[^:]*: (\d+) dispositions", texte)
    mineures = re.search(r"Erreurs mineures[^:]*: (\d+) dispositions", texte)
    return {
        "paire": f"Marc – {nom} (rapport test publié)",
        "source": str(path),
        "n": n,
        "alphas": alphas,
        "graves": int(graves.group(1)) if graves else None,
        "mineures": int(mineures.group(1)) if mineures else None,
    }


def rapport(res: list[dict], infos: dict, publie: dict | None = None) -> list[str]:
    lignes = [
        "# Recodage de l'échantillon test par un second modèle",
        "",
        f"> {AVERTISSEMENT}",
        "",
        f"> {infos['avertissement_recodage']}",
        "",
        f"Échantillon : {infos['n_items']} dispositions ; recodage : {infos['n_recodage']} "
        f"codes valides ; LLM de référence : {infos['n_reference']} codes valides.",
        "",
        "## Alpha de Krippendorff par variable",
        "",
    ]
    tab = pd.concat([r["accords"] for r in res])
    piv = tab.pivot(index="variable", columns="paire", values="alpha")
    piv = piv.loc[res[0]["accords"]["variable"], [r["paire"] for r in res]]
    if publie:
        piv.insert(1, publie["paire"], [publie["alphas"].get(v) for v in piv.index])
    lignes.append("| Variable | " + " | ".join(piv.columns) + " |")
    lignes.append("| --- | " + " | ".join("---:" for _ in piv.columns) + " |")
    for var, r in piv.iterrows():
        lignes.append(f"| {var} | " + " | ".join(_f(x) for x in r) + " |")
    lignes += [
        "",
        f"Seuils : {SEUILS[0]} (fiable), {SEUILS[1]} (conclusions provisoires).",
        "",
    ]
    if publie:
        lignes += [
            f"La colonne « {publie['paire']} » reprend les chiffres de `{publie['source']}` "
            f"(n = {publie['n']}, mêmes fonctions de calcul). Les paires calculées avec le "
            "fichier de référence fourni portent sur les seuls items qu'il a en commun avec "
            "l'échantillon test (voir n ci-dessous).",
            "",
        ]
    lignes += [
        "## Erreurs",
        "",
        "| Paire | n | Erreurs graves (+1 contre −1) | Taux | Erreurs mineures | Taux |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in res[:1] + ([publie] if publie else []) + res[1:]:
        lignes.append(
            f"| {r['paire']} | {r['n']} | {r['graves']} | {_f(r['graves'] / r['n'])} | "
            f"{r['mineures']} | {_f(r['mineures'] / r['n'])} |"
        )
    lignes += [
        "",
        "## Accord brut et kappa pondéré",
        "",
        "| Paire | Variable | n | Accord brut | Kappa |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for _, x in tab.iterrows():
        lignes.append(
            f"| {x.paire} | {x.variable} | {x.n} | {_f(x.accord_brut)} | {_f(x.kappa)} |"
        )
    return lignes


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--rendu", type=Path, required=True)
    p.add_argument("--cle", type=Path, required=True)
    p.add_argument("--recodage", type=Path, required=True)
    p.add_argument("--reference", type=Path, required=True)
    p.add_argument("--nom-recodage", default="Opus")
    p.add_argument("--nom-reference", default="Haiku")
    p.add_argument("--sortie", type=Path, required=True)
    p.add_argument(
        "--rapport-reference",
        type=Path,
        help="rapport de validation déjà publié pour le LLM de référence (ex. validation/rapports/test/rapport.md)",
    )
    p.add_argument("--desaccords", type=Path, help="CSV des désaccords par item (non versionné)")
    a = p.parse_args(argv)

    cle = pd.read_parquet(a.cle)
    humain, notes = lire_humain(a.rendu, cle)
    rec = codes_llm(lire_jsonl(a.recodage))
    ref = codes_llm(lire_jsonl(a.reference))
    for d in (rec, ref):
        d["saillance"] = [None if v is None else int(v) for v in d["saillance"]]

    res = [
        comparer(humain, rec, "Marc", a.nom_recodage),
        comparer(humain, ref, "Marc", a.nom_reference),
        comparer(ref, rec, a.nom_reference, a.nom_recodage),
    ]
    for r in res[1:]:
        r["paire"] += f" ({r['n']} items communs)"
        r["accords"]["paire"] = r["paire"]
    publie = lire_rapport_publie(a.rapport_reference, a.nom_reference) if a.rapport_reference else None
    infos = {
        "n_items": len(cle),
        "n_recodage": len(rec),
        "n_reference": len(ref),
        "avertissement_recodage": (
            f"Le recodage « {a.nom_recodage} » a été fait hors du pipeline d'API, dans une "
            "session conversationnelle, à l'aveugle (sans voir les codes du chercheur ni ceux "
            "du LLM de référence), avec le codebook v1.0 et le schéma de sortie du pipeline."
        ),
        "n_reference_dans_echantillon": res[1]["n"],
        "rapport_reference": str(a.rapport_reference) if a.rapport_reference else None,
        **notes[0],
    }
    a.sortie.mkdir(parents=True, exist_ok=True)
    tab = pd.concat([r["accords"] for r in res])
    tab.to_csv(a.sortie / "accords.csv", index=False, encoding="utf-8")
    pd.DataFrame(
        [{k: r[k] for k in ("paire", "n", "graves", "mineures")} for r in res]
    ).to_csv(a.sortie / "erreurs.csv", index=False, encoding="utf-8")
    (a.sortie / "rapport.md").write_text("\n".join(rapport(res, infos, publie)) + "\n", encoding="utf-8")
    (a.sortie / "infos.json").write_text(json.dumps(infos, ensure_ascii=False, indent=2) + "\n")

    if a.desaccords:
        t = res[0]["t"][["item", "id"]].copy()
        tri = humain[["id"] + [c for c in humain.columns if c not in ("id", "item")]]
        tri = tri.merge(rec, on="id", suffixes=("", "_opus")).merge(
            ref, on="id", suffixes=("", "_ref")
        )
        t = t.merge(tri, on="id")
        a.desaccords.parent.mkdir(parents=True, exist_ok=True)
        t.to_csv(a.desaccords, index=False, encoding="utf-8")
    print(f"rapport : {a.sortie / 'rapport.md'}")
    for r in res:
        print(f"{r['paire']}: n={r['n']} graves={r['graves']} mineures={r['mineures']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
