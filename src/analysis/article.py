"""Chiffres, figures et tableaux de l'article (session 20, DECISIONS D-048).

Aucun chiffre n'est saisi à la main dans `article/article.qmd` : le texte les appelle par
le raccourci Quarto `{{< var cle >}}`, lu dans `article/_variables.yml` écrit ici. Les
figures (PNG) vont dans `article/figures/`, les tableaux (Markdown, inclus par
`{{< include >}}`) dans `article/tableaux/`.

Entrées : `data/processed/codes_lois.parquet`, les manifestes de codage (coût réel),
`analysis/indices/*.csv`, le fichier humain du test et les réponses du LLM sans décrets.

Usage :
    uv run python -m src.analysis.article
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

from src.analysis.externes import cas_temoin  # noqa: E402
from src.analysis.indices import DIMENSIONS  # noqa: E402
from src.normalize.commun import RACINE, charger_config  # noqa: E402

NOMS = {"economique": "Économie", "libertes_publiques": "Libertés publiques",
        "societale": "Sociétal"}  # fmt: skip
REGIMES = {"majorite_absolue": "majorité absolue", "majorite_relative": "majorité relative",
           "sans_majorite": "sans majorité", "sans_assemblee": "sans Assemblée"}  # fmt: skip
# Palette de référence (validée : CVD ΔE 26,6 ; l'orange est toujours étiqueté).
BLEU, ORANGE, ENCRE, ENCRE2, GRILLE = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
N_MIN = 20  # en dessous, point affiché creux (« effectif faible »)


# --- mise en forme française -------------------------------------------------------------


def nb(x, k: int = 2, signe: bool = False) -> str:
    """Nombre à la française : virgule décimale, espace fine insécable pour les milliers,
    vrai signe moins."""
    if x is None or pd.isna(x):
        return "—"
    x = round(float(x), k) + 0.0
    s = f"{x:+,.{k}f}" if signe else f"{x:,.{k}f}"
    return s.replace(",", " ").replace(".", ",").replace("-", "−")


def pct(x, k: int = 0) -> str:
    return f"{nb(100 * x, k)} %"


# --- chiffres ----------------------------------------------------------------------------


def cout_reel(donnees: Path, cfg: dict) -> float:
    base = donnees / cfg["codage"]["dossier"]
    modele = cfg["codage"]["modele_production"]
    total = 0.0
    for f in base.glob(f"lois_*/{modele}/manifeste.json"):
        m = json.loads(f.read_text(encoding="utf-8"))
        total += sum(lot.get("cout_reel_usd") or 0 for lot in m.get("lots", []))
    return total


def fiabilite(cfg: dict, donnees: Path) -> tuple[pd.DataFrame, float, int]:
    """Accords LLM / chercheur sur le test sans décrets (D-045) et part d'erreurs graves."""
    from src.validation.commun import codes_llm, lire_jsonl
    from src.validation.export_validation import chemins
    from src.validation.score_validation import accords, ajouter_signes, controler, erreurs

    cle = pd.read_parquet(chemins(cfg, donnees, "test")["cle"])
    _, humain = controler(RACINE / cfg["validation"]["dossier"] / "test.xlsx", cle, "test", cfg)
    llm = codes_llm(lire_jsonl(donnees / "data/interim/codage/test/resultats_sans_decrets.jsonl"))
    t = humain.merge(llm, on="id", suffixes=("_h", "_l"))
    t = ajouter_signes(ajouter_signes(t, "_h"), "_l")
    return accords(t), erreurs(t).grave.mean(), len(t)


def chiffres(cfg: dict, donnees: Path, codes: pd.DataFrame, ind: pd.DataFrame,
             dsl: pd.DataFrame, ext: pd.DataFrame, acc: pd.DataFrame, graves: float,
             n_test: int) -> dict:  # fmt: skip
    a = codes[codes.adopte]
    base = ind[(ind.variante == "base") & (ind.periode == "gouvernement")]
    v: dict = {}
    v["corpus"] = {
        "codes": nb(len(codes), 0),
        "adoptes": nb(len(a), 0),
        "pertinents": nb(int(a.pertinent.sum()), 0),
        "part_pertinents": pct(a.pertinent.mean()),
        "textes": nb(a.texte_id.nunique(), 0),
        "cout_usd": nb(cout_reel(donnees, cfg), 2),
        "modele": cfg["codage"]["modele_production"],
        "annee_debut": str(int(a.annee.min())),
        "annee_fin": str(int(a.annee.max())),
    }
    for d in DIMENSIONS:
        touches = a[f"dir_{d}"].notna()
        v["corpus"][f"touches_{d}"] = nb(int(touches.sum()), 0)
        v["corpus"][f"conf3_{d}"] = pct((a.confiance[touches] == 3).mean())
        v["corpus"][f"moins_{d}"] = pct((a[f"dir_{d}"] == -1).sum() / touches.sum())
        v["corpus"][f"plus_{d}"] = pct((a[f"dir_{d}"] == 1).sum() / touches.sum())
    al = acc.set_index("variable").alpha
    v["fiabilite"] = {
        "n_test": nb(n_test, 0),
        "graves": pct(graves, 1),
        **{f"alpha_{k}": nb(al.get(k), 2) for k in
           ["pertinent", "dir_economique", "dir_libertes_publiques", "dir_societale",
            "saillance"]},
    }  # fmt: skip
    b = base.set_index(["valeur", "dimension"])
    v["indices"] = {}
    for d in DIMENSIONS:
        x = b.xs(d, level="dimension")
        x = x[x.n >= N_MIN]
        v["indices"][d] = {
            "min": nb(x.indice.min(), 2, True), "max": nb(x.indice.max(), 2, True),
            "gouv_min": x.indice.idxmin(), "gouv_max": x.indice.idxmax(),
        }  # fmt: skip
    ens = dsl[(dsl.periode == "ensemble") & (dsl.dimension == "economique")].iloc[0]
    v["dsl"] = {
        "llm": nb(ens.indice_llm, 2, True), "corrige": nb(ens.indice_dsl, 2, True),
        "ic_bas": nb(ens.ic_bas, 2, True), "ic_haut": nb(ens.ic_haut, 2, True),
        "n_humain_touche": nb(ens.n_humain_touche, 0),
        "seuil": str(cfg["analyse"]["dsl_min_humain"]),
    }  # fmt: skip
    cas = cas_temoin(codes).loc["ensemble"]
    v["externes"] = {
        "epl_2017": nb(ext.loc[2017, "epl"], 2), "epl_2018": nb(ext.loc[2018, "epl"], 2),
        "vdem_2019": nb(ext.loc[2019, "vdem_civlib"], 3),
        "vdem_2020": nb(ext.loc[2020, "vdem_civlib"], 3),
        "lib_2019": nb(ext.loc[2019, "libertes_publiques"], 2, True),
        "lib_2020": nb(ext.loc[2020, "libertes_publiques"], 2, True),
        "cas_articles": nb(cas.articles, 0), "cas_plus": nb(cas.plus, 0),
        "cas_moins": nb(cas.moins, 0), "cas_indice": nb(cas.indice, 2, True),
    }  # fmt: skip
    return v


# --- figures -----------------------------------------------------------------------------


def _axes(ax, titre: str) -> None:
    ax.set_title(titre, loc="left", fontsize=10, color=ENCRE, fontweight="bold")
    ax.axvline(0, color=ENCRE2, lw=0.8)
    ax.grid(axis="x", color=GRILLE, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(ENCRE2)
    ax.tick_params(colors=ENCRE2, labelsize=8, length=0)


def fig_gouvernements(ind: pd.DataFrame, ordre: list[str], sortie: Path) -> None:
    """Points et IC 95 % par gouvernement, un panneau par dimension (indice de base)."""
    b = ind[(ind.variante == "base") & (ind.periode == "gouvernement")]
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.2), sharey=True, sharex=True)
    for ax, d in zip(axs, DIMENSIONS, strict=True):
        x = b[b.dimension == d].set_index("valeur").reindex(ordre).dropna(subset=["indice"])
        y = [ordre.index(g) for g in x.index]
        ax.hlines(y, x.ic_bas.clip(-3, 3), x.ic_haut.clip(-3, 3), color=BLEU, lw=2)
        plein = x.n >= N_MIN
        ax.scatter(x.indice[plein], [yy for yy, p in zip(y, plein, strict=True) if p],
                   s=36, color=BLEU, zorder=3, edgecolor="white", linewidth=0.8)  # fmt: skip
        ax.scatter(x.indice[~plein], [yy for yy, p in zip(y, plein, strict=True) if not p],
                   s=36, facecolor="white", edgecolor=BLEU, linewidth=1.5, zorder=3)  # fmt: skip
        _axes(ax, NOMS[d])
        ax.set_xlim(-2.2, 2.2)
    axs[0].set_yticks(range(len(ordre)), ordre)
    axs[0].invert_yaxis()
    fig.supxlabel("Indice (−3 : changements illibéraux ; +3 : libéraux)", fontsize=8,
                  color=ENCRE2)  # fmt: skip
    fig.tight_layout()
    fig.savefig(sortie, dpi=200)
    plt.close(fig)


def fig_annees(ind: pd.DataFrame, sortie: Path) -> None:
    """Indice annuel et IC 95 %, un panneau par dimension."""
    b = ind[(ind.variante == "base") & (ind.periode == "annee")].copy()
    b["valeur"] = b.valeur.astype(int)
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.8), sharey=True)
    for ax, d in zip(axs, DIMENSIONS, strict=True):
        x = b[(b.dimension == d) & (b.n >= N_MIN)].sort_values("valeur")
        ax.fill_between(x.valeur, x.ic_bas, x.ic_haut, color=BLEU, alpha=0.15, lw=0)
        ax.plot(x.valeur, x.indice, color=BLEU, lw=2, marker="o", ms=4,
                markeredgecolor="white", markeredgewidth=1)  # fmt: skip
        ax.set_title(NOMS[d], loc="left", fontsize=10, color=ENCRE, fontweight="bold")
        ax.axhline(0, color=ENCRE2, lw=0.8)
        ax.grid(axis="y", color=GRILLE, lw=0.6)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=ENCRE2, labelsize=8, length=0)
        ax.set_xticks([2017, 2020, 2023, 2026])
    axs[0].set_ylim(-2, 2)
    fig.tight_layout()
    fig.savefig(sortie, dpi=200)
    plt.close(fig)


def fig_robustesse(ind: pd.DataFrame, ordre: list[str], sortie: Path) -> None:
    """Indice de base et indice sur les seuls codes de confiance 3, par gouvernement."""
    b = ind[(ind.periode == "gouvernement") & ind.variante.isin(["base", "confiance3"])]
    b = b[b.n >= N_MIN]
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.2), sharey=True, sharex=True)
    for ax, d in zip(axs, DIMENSIONS, strict=True):
        for var, coul, dy in (("base", BLEU, -0.15), ("confiance3", ORANGE, 0.15)):
            x = b[(b.dimension == d) & (b.variante == var)].set_index("valeur")
            x = x.reindex([g for g in ordre if g in x.index])
            ax.scatter(x.indice, [ordre.index(g) + dy for g in x.index], s=30, color=coul,
                       edgecolor="white", linewidth=1.2, zorder=3)  # fmt: skip
        _axes(ax, NOMS[d])
        ax.set_xlim(-2.4, 2.4)
    axs[0].set_yticks(range(len(ordre)), ordre)
    axs[0].invert_yaxis()
    h = [plt.Line2D([], [], ls="", marker="o", color=c, ms=6) for c in (BLEU, ORANGE)]
    fig.legend(h, ["Tous les codes", "Codes de confiance 3"], loc="upper right", ncol=2,
               fontsize=8, frameon=False)  # fmt: skip
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(sortie, dpi=200)
    plt.close(fig)


# --- tableaux ----------------------------------------------------------------------------


def tab_gouvernements(ind: pd.DataFrame, ordre: list[str]) -> str:
    b = ind[(ind.variante == "base") & (ind.periode == "gouvernement")]
    lignes = ["| Gouvernement | " + " | ".join(f"{NOMS[d]} (n)" for d in DIMENSIONS) + " |",
              "| :--- | " + " | ".join("---:" for _ in DIMENSIONS) + " |"]  # fmt: skip
    for g in ordre:
        x = b[b.valeur == g].set_index("dimension")
        if x.empty:
            continue
        cel = [f"{nb(x.loc[d, 'indice'], 2, True)} ({nb(x.loc[d, 'n'], 0)})"
               if d in x.index else "—" for d in DIMENSIONS]  # fmt: skip
        lignes.append(f"| {g} | " + " | ".join(cel) + " |")
    return "\n".join(lignes) + "\n"


def tab_fiabilite(acc: pd.DataFrame) -> str:
    noms = {"pertinent": "Pertinence", "dir_economique": "Direction, économie",
            "dir_libertes_publiques": "Direction, libertés publiques",
            "dir_societale": "Direction, sociétal", "saillance": "Saillance"}  # fmt: skip
    lignes = [
        "| Variable | n | Accord brut | Alpha de Krippendorff |",
        "| :--- | ---: | ---: | ---: |",
    ]
    for _, r in acc[acc.variable.isin(noms)].iterrows():
        lignes.append(f"| {noms[r.variable]} | {nb(r.n, 0)} | {pct(r.accord_brut)} | "
                      f"{nb(r.alpha, 2)} |")  # fmt: skip
    return "\n".join(lignes) + "\n"


def tab_regimes(ind: pd.DataFrame) -> str:
    b = ind[(ind.variante == "base") & (ind.periode == "regime_majoritaire")]
    lignes = ["| Régime | " + " | ".join(NOMS[d] for d in DIMENSIONS) + " |",
              "| :--- | " + " | ".join("---:" for _ in DIMENSIONS) + " |"]  # fmt: skip
    for r in ["majorite_absolue", "majorite_relative", "sans_majorite"]:
        x = b[b.valeur == r].set_index("dimension")
        cel = [f"{nb(x.loc[d, 'indice'], 2, True)} [{nb(x.loc[d, 'ic_bas'], 2, True)} ; "
               f"{nb(x.loc[d, 'ic_haut'], 2, True)}]" if d in x.index else "—"
               for d in DIMENSIONS]  # fmt: skip
        lignes.append(f"| {REGIMES[r]} | " + " | ".join(cel) + " |")
    return "\n".join(lignes) + "\n"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    src = RACINE / "analysis" / "indices"
    codes = pd.read_parquet(args.donnees / "data/processed/codes_lois.parquet")
    ind = pd.read_csv(src / "indices.csv")
    dsl = pd.read_csv(src / "dsl.csv")
    ext = pd.read_csv(src / "externes.csv", index_col=0)
    acc, graves, n_test = fiabilite(cfg, args.donnees)
    ordre = [g["nom"] for g in cfg["gouvernements"]]
    ordre = [g for g in ordre if g in set(ind[ind.periode == "gouvernement"].valeur)]
    g_n = ind[(ind.periode == "gouvernement") & (ind.variante == "base")].groupby("valeur").n.max()
    ordre_fig = [g for g in ordre if g_n.get(g, 0) >= N_MIN]  # sans Philippe I (un mois)
    art = RACINE / "article"
    (art / "figures").mkdir(exist_ok=True)
    (art / "tableaux").mkdir(exist_ok=True)
    v = chiffres(cfg, args.donnees, codes, ind, dsl, ext, acc, graves, n_test)
    (art / "_variables.yml").write_text(
        "# Écrit par src/analysis/article.py : ne pas modifier à la main.\n"
        + yaml.safe_dump(v, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    fig_gouvernements(ind, ordre_fig, art / "figures" / "gouvernements.png")
    fig_annees(ind, art / "figures" / "annees.png")
    fig_robustesse(ind, ordre_fig, art / "figures" / "robustesse.png")
    (art / "tableaux" / "gouvernements.md").write_text(tab_gouvernements(ind, ordre), "utf-8")
    (art / "tableaux" / "regimes.md").write_text(tab_regimes(ind), "utf-8")
    (art / "tableaux" / "fiabilite.md").write_text(tab_fiabilite(acc), "utf-8")
    print(f"variables, 3 figures, 3 tableaux → {art}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
