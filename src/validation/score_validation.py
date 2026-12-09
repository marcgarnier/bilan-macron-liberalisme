"""Scores de validation : intégrité du fichier rendu, accord LLM–humain, biais, arbitrage.

Sous-commandes :
    score   lit `validation/<nom>.xlsx` rendu par le chercheur, vérifie son intégrité (items,
            empreintes, valeurs autorisées, cellules vides, cohérence) et s'arrête en listant
            les problèmes ; sinon calcule l'alpha de Krippendorff, le kappa pondéré, les
            matrices de confusion, la précision et le rappel, les erreurs graves (+1 contre −1)
            et mineures, les biais par gouvernement, période, type, dimension (et thème s'il
            existe), avec IC bootstrap ; écrit `validation/rapports/<nom>/` (Markdown et
            graphiques) et `validation/arbitrage_<nom>.xlsx` (désaccords, sans jamais modifier
            les codes d'origine).
    retest  alpha intra-codeur entre le test et son retest (mêmes dispositions).

Les réponses du LLM ne sont lues qu'après un contrôle d'intégrité réussi.

Usage :
    uv run python -m src.validation.score_validation score mise_au_point --resultats R.jsonl
    uv run python -m src.validation.score_validation retest
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill, Protection
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from src.coding.codebook import DIMENSIONS
from src.normalize.commun import RACINE, charger_config
from src.validation import metriques as mq
from src.validation.commun import (
    CLES_CODEUR,
    COLONNES_CODEUR,
    COLONNES_TEXTE,
    DIRECTIONS,
    ECHELLE_1_3,
    INTENSITES,
    LIBELLES_DIM,
    PERTINENCE,
    codes_llm,
    empreinte,
    lire_jsonl,
    norm_direction,
    norm_entier,
    norm_pertinent,
    score_signe,
    vide,
)
from src.validation.export_validation import SUITE, chemins

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SIGNES = [-3, -2, -1, 0, 1, 2, 3]
GROUPES = ["gouvernement", "periode", "type", "dimension", "theme"]
AVERTISSEMENT = (
    "Validation à codeur unique : le chercheur est le seul codeur humain ; la "
    "reproductibilité entre codeurs humains n'est pas établie (codebook, section 12)."
)


# --- lecture et intégrité -------------------------------------------------------------------


def lire_rendu(chemin: Path) -> tuple[pd.DataFrame, list[dict]]:
    """Feuille Codage (textes réassemblés avec la feuille Textes longs) et problèmes de forme."""
    wb = load_workbook(chemin, data_only=True)
    if "Codage" not in wb.sheetnames:
        return pd.DataFrame(), [{"item": "", "colonne": "", "probleme": "feuille Codage absente"}]
    ws = wb["Codage"]
    lignes = list(ws.iter_rows(values_only=True))
    entetes = [h for _, h in COLONNES_TEXTE] + [h for _, h, _ in COLONNES_CODEUR]
    cles = [c for c, _ in COLONNES_TEXTE] + CLES_CODEUR
    lues = list(lignes[0][: len(entetes)]) if lignes else []
    if lues != entetes:
        manquantes = [h for h in entetes if h not in lues]
        msg = f"en-têtes modifiés (attendus : {', '.join(manquantes) or 'ordre d’origine'})"
        return pd.DataFrame(), [{"item": "", "colonne": "", "probleme": msg}]
    corps = [lg[: len(cles)] for lg in lignes[1:] if any(not vide(x) for x in lg)]
    df = pd.DataFrame(corps, columns=cles)
    for c in ("texte", "contexte"):
        df[c] = df[c].map(lambda x: "" if vide(x) else str(x))
    if "Textes longs" in wb.sheetnames:
        suites: dict[str, list] = {}
        for item, partie, t in list(wb["Textes longs"].iter_rows(values_only=True))[1:]:
            suites.setdefault(item, []).append((partie, t or ""))
        for i, r in df.iterrows():
            if r["item"] in suites and r.texte.endswith(SUITE):
                parts = [t for _, t in sorted(suites[r["item"]])]
                df.at[i, "texte"] = r.texte[: -len(SUITE)] + "".join(parts)
    return df, []


def verifier(rendu: pd.DataFrame, cle: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """Codes normalisés et liste des problèmes (vide si le fichier est exploitable)."""
    pb: list[dict] = []

    def ajoute(item, col, msg):
        pb.append({"item": item, "colonne": col, "probleme": msg})

    attendus = set(cle["item"])
    dup = rendu["item"][rendu["item"].duplicated()]
    for it in sorted(set(dup)):
        ajoute(it, "Item", "item en double")
    for it in sorted(set(rendu["item"]) - attendus):
        ajoute(it, "Item", "item inconnu")
    for it in sorted(attendus - set(rendu["item"])):
        ajoute(it, "Item", "item manquant")
    ref = cle.set_index("item")["empreinte"]
    lignes = []
    for _, r in rendu.drop_duplicates("item").iterrows():
        it = r["item"]
        if it not in attendus:
            continue
        if empreinte(r.texte, r.contexte) != ref[it]:
            ajoute(it, "Texte", "texte ou contexte modifié (empreinte différente)")
        if str(r.empreinte) != ref[it]:
            ajoute(it, "Empreinte", "empreinte modifiée")
        c = {"item": it, "commentaire": "" if vide(r.commentaire) else str(r.commentaire)}
        c["pertinent"] = norm_pertinent(r.pertinent)
        if c["pertinent"] is None:
            ajoute(it, "pertinent", "cellule vide" if vide(r.pertinent) else "valeur interdite")
        for d in DIMENSIONS:
            c[f"dir_{d}"] = norm_direction(r[f"dir_{d}"])
            c[f"int_{d}"] = norm_entier(r[f"int_{d}"], INTENSITES)
        for k in ("saillance", "confiance"):
            c[k] = norm_entier(r[k], ECHELLE_1_3)
        for k in [*(f"{x}_{d}" for d in DIMENSIONS for x in ("dir", "int")), "saillance",
                  "confiance"]:  # fmt: skip
            if c[k] is None and not vide(r[k]):
                ajoute(it, k, f"valeur interdite : {r[k]!r}")
        if c["confiance"] is None and vide(r.confiance):
            ajoute(it, "confiance", "cellule vide")
        if c["pertinent"] == "non":
            for d in DIMENSIONS:
                dd, ii = c[f"dir_{d}"], c[f"int_{d}"]
                if (dd not in (None, "NC")) or (ii not in (None, 0)):
                    ajoute(it, f"dir_{d}", "non pertinent : dimensions attendues vides ou NC/0")
                c[f"dir_{d}"], c[f"int_{d}"] = "NC", 0
        elif c["pertinent"] == "oui":
            for d in DIMENSIONS:
                dd, ii = c[f"dir_{d}"], c[f"int_{d}"]
                for k, v in ((f"dir_{d}", r[f"dir_{d}"]), (f"int_{d}", r[f"int_{d}"])):
                    if vide(v):
                        ajoute(it, k, "cellule vide")
                if dd in ("0", "NC") and ii not in (None, 0):
                    ajoute(it, f"int_{d}", f"intensité {ii} avec direction {dd} (attendu 0)")
                if dd in ("+1", "-1") and ii == 0:
                    ajoute(it, f"int_{d}", "intensité 0 avec une direction nette")
            if vide(r.saillance):
                ajoute(it, "saillance", "cellule vide")
        lignes.append(c)
    codes = pd.DataFrame(lignes)
    if len(codes):
        codes = codes.merge(cle[["item", "id"]], on="item")
    return codes, pb


def ajouter_signes(df: pd.DataFrame, suffixe: str = "") -> pd.DataFrame:
    for d in DIMENSIONS:
        df[f"signe_{d}{suffixe}"] = [
            score_signe(a, b)
            for a, b in zip(df[f"dir_{d}{suffixe}"], df[f"int_{d}{suffixe}"], strict=True)
        ]
    return df


# --- mesures --------------------------------------------------------------------------------


def variables() -> list[tuple[str, str, list, str | None]]:
    """(variable, niveau de l'alpha, valeurs, pondération du kappa)."""
    v = [("pertinent", "nominal", PERTINENCE, None)]
    for d in DIMENSIONS:
        v += [
            (f"dir_{d}", "nominal", DIRECTIONS, None),
            (f"int_{d}", "ordinal", INTENSITES, "quadratique"),
            (f"signe_{d}", "intervalle", SIGNES, "quadratique"),
        ]
    return v + [("saillance", "ordinal", ECHELLE_1_3, "quadratique")]


def _propre(x):
    return None if vide(x) else x


def accords(t: pd.DataFrame, sh: str = "_h", sl: str = "_l") -> pd.DataFrame:
    """Accord brut, alpha et kappa par variable entre deux colonnes suffixées."""
    out = []
    for var, niveau, valeurs, pond in variables():
        a, b = t[f"{var}{sh}"], t[f"{var}{sl}"]
        if var == "saillance":  # saillance comparée sur les dispositions pertinentes des deux côtés
            garde = t[f"pertinent{sh}"].eq("oui") & t[f"pertinent{sl}"].eq("oui")
            a, b = a[garde], b[garde]
        a = [_propre(x) for x in a]
        b = [_propre(x) for x in b]
        paires = [(x, y) for x, y in zip(a, b, strict=True) if x is not None and y is not None]
        out.append(
            {
                "variable": var,
                "niveau": niveau,
                "n": len(paires),
                "accord_brut": np.mean([x == y for x, y in paires]) if paires else np.nan,
                "alpha": mq.alpha_krippendorff([a, b], niveau, valeurs),
                "kappa": mq.kappa_pondere(a, b, valeurs, pond),
            }
        )
    return pd.DataFrame(out)


def erreurs(t: pd.DataFrame) -> pd.DataFrame:
    """Par disposition : erreur grave (+1 contre −1 sur une dimension) ou mineure (autre
    désaccord de direction ou de pertinence)."""
    grave = np.zeros(len(t), dtype=bool)
    mineure = (t.pertinent_h != t.pertinent_l).to_numpy().copy()
    for d in DIMENSIONS:
        h, m = t[f"dir_{d}_h"], t[f"dir_{d}_l"]
        g = ((h == "+1") & (m == "-1")) | ((h == "-1") & (m == "+1"))
        grave |= g.to_numpy()
        mineure |= ((h != m) & ~g).to_numpy()
    return pd.DataFrame({"item": t["item"], "grave": grave, "mineure": mineure & ~grave})


def format_long(t: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par disposition et dimension : accord de direction, écart signé LLM − humain."""
    parts = []
    for d in DIMENSIONS:
        p = t[["item", *[g for g in GROUPES if g in t.columns]]].copy()
        p["dimension"] = d
        p["accord"] = (t[f"dir_{d}_h"] == t[f"dir_{d}_l"]).astype(float)
        p["ecart"] = t[f"signe_{d}_l"] - t[f"signe_{d}_h"]
        parts.append(p)
    return pd.concat(parts, ignore_index=True)


def _ic_ratio(num: np.ndarray, den: np.ndarray, reps: int, rng) -> tuple[float, float]:
    n = len(num)
    if n == 0:
        return (np.nan, np.nan)
    idx = rng.integers(0, n, (reps, n))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = num[idx].sum(axis=1) / den[idx].sum(axis=1)
    return tuple(np.nanquantile(r, [0.025, 0.975]))


def _ic_diff(n1, d1, n2, d2, reps, rng) -> tuple[float, float]:
    if len(n1) == 0 or len(n2) == 0:
        return (np.nan, np.nan)
    i1 = rng.integers(0, len(n1), (reps, len(n1)))
    i2 = rng.integers(0, len(n2), (reps, len(n2)))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = n1[i1].sum(1) / d1[i1].sum(1) - n2[i2].sum(1) / d2[i2].sum(1)
    return tuple(np.nanquantile(r, [0.025, 0.975]))


def biais(long: pd.DataFrame, groupe: str, reps: int, graine: int) -> pd.DataFrame:
    """Par modalité du groupe : accord de direction et écart signé moyen (LLM − humain), avec
    IC bootstrap par grappes (dispositions) ; différence d'accord avec le reste et son IC."""
    rng = np.random.default_rng(graine)
    agr = (
        long.dropna(subset=["ecart"])
        .groupby(["item", groupe], dropna=False)
        .agg(n=("accord", "size"), accord=("accord", "sum"), ecart=("ecart", "sum"))
        .reset_index()
    )
    out = []
    for g, s in agr.groupby(groupe, dropna=False):
        reste = agr[agr[groupe] != g] if not pd.isna(g) else agr[agr[groupe].notna()]
        n, a, e = (s[c].to_numpy(float) for c in ("n", "accord", "ecart"))
        rn, ra = reste.n.to_numpy(float), reste.accord.to_numpy(float)
        acc = a.sum() / n.sum()
        diff = _ic_diff(a, n, ra, rn, reps, rng)
        ic_e = _ic_ratio(e, n, reps, rng)
        out.append(
            {
                groupe: "non renseigné" if pd.isna(g) else g,
                "dispositions": len(s),
                "accord": acc,
                "accord_ic": _ic_ratio(a, n, reps, rng),
                "diff_reste": acc - (ra.sum() / rn.sum() if rn.sum() else np.nan),
                "diff_ic": diff,
                "diff_significative": bool(diff[0] > 0 or diff[1] < 0),
                "ecart_signe": e.sum() / n.sum(),
                "ecart_ic": ic_e,
                "biais_systematique": bool(ic_e[0] > 0 or ic_e[1] < 0),
            }
        )
    return pd.DataFrame(out)


# --- rapport --------------------------------------------------------------------------------


def _f(x, k=3) -> str:
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{k}f}"


def _ic(ic) -> str:
    return f"[{_f(ic[0])} ; {_f(ic[1])}]"


def _tableau(df: pd.DataFrame) -> list[str]:
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + " --- |" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for x in r:
            if isinstance(x, tuple):
                cells.append(_ic(x))
            elif isinstance(x, float):
                cells.append(_f(x))
            else:
                cells.append(str(x))
        out.append("| " + " | ".join(cells) + " |")
    return out


def figures(acc: pd.DataFrame, t: pd.DataFrame, b_gouv: pd.DataFrame, dossier: Path, seuils):
    dossier.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(acc.variable[::-1], acc.alpha[::-1], color="#4C72B0")
    ax.axvline(seuils["alpha"], color="#2a2a2a", lw=1)
    ax.axvline(seuils["alpha_provisoire"], color="#2a2a2a", lw=1, ls="--")
    ax.set_xlabel("Alpha de Krippendorff (LLM – humain)")
    ax.set_xlim(min(0, np.nanmin(acc.alpha.to_numpy(float), initial=0)), 1)
    fig.tight_layout()
    fig.savefig(dossier / "alpha.png", dpi=120)
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, d in zip(axes, DIMENSIONS, strict=True):
        c = mq.confusion(t[f"dir_{d}_h"], t[f"dir_{d}_l"], DIRECTIONS)
        ax.imshow(c.to_numpy(), cmap="Blues")
        for (i, j), v in np.ndenumerate(c.to_numpy()):
            ax.text(j, i, str(v), ha="center", va="center", fontsize=9)
        ax.set_xticks(range(4), DIRECTIONS)
        ax.set_yticks(range(4), DIRECTIONS)
        ax.set_title(LIBELLES_DIM[d])
        ax.set_xlabel("LLM")
        ax.set_ylabel("humain")
    fig.tight_layout()
    fig.savefig(dossier / "confusion_directions.png", dpi=120)
    plt.close(fig)

    if len(b_gouv):
        fig, ax = plt.subplots(figsize=(7, 0.5 * len(b_gouv) + 1.5))
        y = np.arange(len(b_gouv))
        lo = b_gouv.accord - b_gouv.accord_ic.map(lambda x: x[0])
        hi = b_gouv.accord_ic.map(lambda x: x[1]) - b_gouv.accord
        ax.errorbar(b_gouv.accord, y, xerr=[lo, hi], fmt="o", color="#4C72B0")
        ax.set_yticks(y, b_gouv.gouvernement.astype(str))
        ax.set_xlabel("Accord de direction (IC 95 % bootstrap)")
        ax.set_xlim(0, 1)
        fig.tight_layout()
        fig.savefig(dossier / "accord_gouvernements.png", dpi=120)
        plt.close(fig)


def rapport(nom: str, t: pd.DataFrame, cfg: dict, dossier: Path, n_rendu: int) -> list[str]:
    v = cfg["validation"]
    reps, graine, seuils = v["bootstrap"]["repetitions"], v["bootstrap"]["graine"], v["seuils"]
    acc = accords(t)
    err = erreurs(t)
    long = format_long(t)
    out = [
        f"# Validation LLM – humain : {nom}",
        "",
        f"> {AVERTISSEMENT}",
        "",
        f"Calculé le {datetime.now(UTC).date().isoformat()} sur {len(t)} dispositions "
        f"codées par le chercheur et validement codées par le LLM ({n_rendu} rendues). "
        "Seuls les codes d'origine, à l'aveugle, entrent dans ces mesures.",
        "",
        "## Accord par variable",
        "",
        f"Seuils : alpha ≥ {seuils['alpha']} ; conclusions provisoires entre "
        f"{seuils['alpha_provisoire']} et {seuils['alpha']}.",
        "",
        *_tableau(acc),
        "",
        "![Alpha par variable](alpha.png)",
        "",
        "## Erreurs de direction",
        "",
        f"- Erreurs graves (+1 contre −1) : {int(err.grave.sum())} dispositions, soit "
        f"{_f(err.grave.mean())} (seuil : < {seuils['erreurs_graves']}).",
        f"- Erreurs mineures (autre désaccord de direction ou de pertinence) : "
        f"{int(err.mineure.sum())} dispositions, soit {_f(err.mineure.mean())}.",
        "",
        "![Matrices de confusion des directions](confusion_directions.png)",
        "",
        "## Précision et rappel par code (référence : codeur humain)",
        "",
    ]
    for var, vals in [("pertinent", PERTINENCE)] + [(f"dir_{d}", DIRECTIONS) for d in DIMENSIONS]:
        c = mq.confusion(t[f"{var}_h"], t[f"{var}_l"], vals)
        pr = mq.precision_rappel(c).reset_index(names="code")
        out += [f"### {var}", "", *_tableau(c.reset_index()), "", *_tableau(pr), ""]
    par_conf = long.merge(t[["item", "confiance_l"]], on="item").groupby("confiance_l").accord
    out += ["## Accord de direction selon la confiance du LLM", ""]
    out += _tableau(par_conf.agg(["size", "mean"]).reset_index())
    out += ["", "## Biais systématiques", "",
            "Accord de direction et écart signé moyen (LLM − humain, direction × intensité), "
            f"IC 95 % par bootstrap de grappes ({reps} répétitions). « Différence » : accord du "
            "groupe moins accord du reste.", ""]  # fmt: skip
    b_gouv = pd.DataFrame()
    for g in GROUPES:
        if g not in long.columns or long[g].isna().all():
            out += [f"### {g}", "", "Non disponible pour cet échantillon.", ""]
            continue
        b = biais(long, g, reps, graine)
        if g == "gouvernement":
            b_gouv = b
        out += [f"### {g}", "", *_tableau(b), ""]
    figures(acc, t, b_gouv, dossier, seuils)
    if len(b_gouv):
        out += ["![Accord par gouvernement](accord_gouvernements.png)", ""]
    return out


# --- arbitrage ------------------------------------------------------------------------------


def desaccords(t: pd.DataFrame) -> pd.DataFrame:
    """Dispositions à arbitrer : pertinence ou direction différente, ou intensité écartée de 2+."""
    m = t.pertinent_h != t.pertinent_l
    for d in DIMENSIONS:
        m |= t[f"dir_{d}_h"] != t[f"dir_{d}_l"]
        m |= (t[f"int_{d}_h"] - t[f"int_{d}_l"]).abs() >= 2
    return t[m]


def ecrire_arbitrage(d: pd.DataFrame, chemin: Path) -> None:
    """Désaccords avec la réponse et la justification du LLM ; colonnes « arbitré » à remplir.
    Les codes d'origine sont recopiés pour lecture seule ; ils ne sont jamais modifiés."""
    codes = [c for c, _, v in COLONNES_CODEUR if v is not None and c != "confiance"]
    entetes = ["Item", "Type de texte", "Texte", "Contexte", "Extrait cité (LLM)",
               "Justification (LLM)"]  # fmt: skip
    for c in codes:
        entetes += [f"{c} : humain", f"{c} : LLM"]
    arb = [(c, f"{c} : arbitré") for c in codes] + [("commentaire", "Commentaire d'arbitrage")]
    entetes += [h for _, h in arb]
    wb = Workbook()
    ws = wb.active
    ws.title = "Arbitrage"
    ws.append(entetes)
    for _, r in d.iterrows():
        ligne = [r["item"], r.nature, r.texte[:32000], r.contexte[:32000], r.extrait_cite,
                 r.justification]  # fmt: skip
        for c in codes:
            ligne += [r[f"{c}_h"], r[f"{c}_l"]]
        ws.append(ligne + [None] * len(arb))
    valeurs = {c: v for c, _, v in COLONNES_CODEUR}
    debut = len(entetes) - len(arb) + 1
    for j, (c, _) in enumerate(arb, debut):
        lettre = get_column_letter(j)
        for i in range(2, len(d) + 2):
            ws.cell(i, j).protection = Protection(locked=False)
            ws.cell(i, j).fill = PatternFill("solid", fgColor="FFF8DC")
            ws.cell(i, j).number_format = "@"
        if valeurs.get(c):
            liste = ",".join(str(x) for x in valeurs[c])
            dv = DataValidation(type="list", formula1=f'"{liste}"', allow_blank=True)
            dv.add(f"{lettre}2:{lettre}{max(len(d) + 1, 2)}")
            ws.add_data_validation(dv)
    for j in range(1, len(entetes) + 1):
        ws.column_dimensions[get_column_letter(j)].width = {3: 70, 4: 30, 5: 40, 6: 40}.get(j, 12)
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "C2"
    ws.protection.sheet = True
    ws.protection.formatColumns = False
    ws.protection.formatRows = False
    chemin.parent.mkdir(parents=True, exist_ok=True)
    wb.save(chemin)


# --- commandes ------------------------------------------------------------------------------


def controler(
    rendu_chemin: Path, cle: pd.DataFrame, nom: str, cfg: dict
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Lit et vérifie un fichier rendu ; lève SystemExit(2) en listant les problèmes."""
    rendu, pb = lire_rendu(rendu_chemin)
    codes = pd.DataFrame()
    if not pb:
        codes, pb = verifier(rendu, cle)
    if pb:
        journal = RACINE / cfg["validation"]["journaux"] / f"validation_{nom}_problemes.csv"
        journal.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(pb).to_csv(journal, index=False, encoding="utf-8")
        print(f"{len(pb)} problème(s) dans {rendu_chemin.name} ; aucun calcul fait.")
        for x in pb[:15]:
            print(f"  {x['item']:>8} | {x['colonne']:<24} | {x['probleme']}")
        if len(pb) > 15:
            print(f"  … liste complète : {journal}")
        raise SystemExit(2)
    return rendu, codes


def score(
    cfg: dict, donnees: Path, nom: str, rendu_chemin: Path, resultats: Path, etiquette=None
) -> Path:
    """`etiquette` : rapport annexe (ex. autre modèle) dans rapports/<nom>_<etiquette>/, sans
    fichier d'arbitrage (l'arbitrage porte sur le modèle de référence)."""
    c = chemins(cfg, donnees, nom)
    cle = pd.read_parquet(c["cle"])
    rendu, humain = controler(rendu_chemin, cle, nom, cfg)
    llm = codes_llm(lire_jsonl(resultats))
    t = humain.merge(llm, on="id", suffixes=("_h", "_l"))
    t = t.merge(cle.drop(columns=["empreinte"]), on=["item", "id"])
    t = t.merge(rendu[["item", "nature", "texte", "contexte"]], on="item")
    t = ajouter_signes(ajouter_signes(t, "_h"), "_l")
    dossier = RACINE / cfg["validation"]["dossier"] / "rapports" / nom
    if etiquette:
        dossier = dossier.with_name(f"{nom}_{etiquette}")
    lignes = rapport(nom, t, cfg, dossier, len(humain))
    (dossier / "rapport.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    arb = RACINE / cfg["validation"]["dossier"] / f"arbitrage_{nom}.xlsx"
    d = desaccords(t)
    if etiquette:
        pass
    elif arb.exists():
        print(f"{arb.name} existe déjà : non remplacé (ton arbitrage est conservé).")
    else:
        ecrire_arbitrage(d, arb)
    print(f"rapport : {dossier / 'rapport.md'} ; {len(d)} désaccords")
    return dossier


def retest(cfg: dict, donnees: Path, rendu_test: Path, rendu_retest: Path) -> Path:
    cle_t = pd.read_parquet(chemins(cfg, donnees, "test")["cle"])
    cle_r = pd.read_parquet(chemins(cfg, donnees, "retest")["cle"])
    ids_r = json.loads(chemins(cfg, donnees, "retest")["ids"].read_text(encoding="utf-8"))
    _, h1 = controler(rendu_test, cle_t, "test", cfg)
    _, h2 = controler(rendu_retest, cle_r, "retest", cfg)
    t = h1.merge(h2, on="id", suffixes=("_h", "_r"))
    t = ajouter_signes(ajouter_signes(t, "_h"), "_r")
    acc = accords(t, "_h", "_r")
    pas_avant = ids_r.get("pas_avant")
    modif = date.fromtimestamp(os.path.getmtime(rendu_retest))
    out = [
        "# Stabilité intra-codeur (test – retest)",
        "",
        f"> {AVERTISSEMENT}",
        "",
        f"{len(t)} dispositions codées deux fois ; seuil : alpha ≥ "
        f"{cfg['validation']['seuils']['alpha']}.",
        "",
    ]
    if pas_avant and modif < date.fromisoformat(pas_avant):
        out += [f"**Attention** : retest enregistré le {modif}, avant le {pas_avant}.", ""]
    out += _tableau(acc)
    dossier = RACINE / cfg["validation"]["dossier"] / "rapports" / "retest"
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "rapport.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"rapport : {dossier / 'rapport.md'}")
    return dossier


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sp = p.add_subparsers(dest="commande", required=True)
    s = sp.add_parser("score")
    s.add_argument("nom", help="mise_au_point, test, audit…")
    s.add_argument("--resultats", type=Path, required=True, help="resultats.jsonl du LLM")
    s.add_argument("--rendu", type=Path, help="fichier rendu (défaut : validation/<nom>.xlsx)")
    s.add_argument("--etiquette", help="rapport annexe rapports/<nom>_<etiquette>, sans arbitrage")
    r = sp.add_parser("retest")
    r.add_argument("--test", type=Path, help="défaut : validation/test.xlsx")
    r.add_argument("--retest", type=Path, help="défaut : validation/retest.xlsx")
    for x in (s, r):
        x.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    if args.commande == "score":
        rendu = args.rendu or chemins(cfg, args.donnees, args.nom)["xlsx"]
        score(cfg, args.donnees, args.nom, rendu, args.resultats, args.etiquette)
    else:
        rt = args.test or chemins(cfg, args.donnees, "test")["xlsx"]
        rr = args.retest or chemins(cfg, args.donnees, "retest")["xlsx"]
        retest(cfg, args.donnees, rt, rr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
