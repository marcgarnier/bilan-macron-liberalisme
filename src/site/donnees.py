"""Données du site : fichiers lus par les pages.

Deux sources, toutes deux versionnées, pour que la CI reconstruise le site sans les données
brutes :
- `analysis/indices/indices.csv` (session 18) : indices par gouvernement, d'où l'on tire
  l'indice d'ensemble de chaque dimension, sans approximation (agrégation exacte des
  moyennes et des variances par gouvernement) ;
- `article/_variables.yml` (session 20) : taille du corpus, coût, accords IA–humain.

Sorties :
- `site/_variables.yml` (versionné) : chiffres appelés dans les pages par `{{< var … >}}` ;
- dans `site.dossier_donnees` (non versionné) : `boussole.csv` (accueil et pages par
  dimension), `evolution.csv` (indices par année, pages par dimension), `demo.csv`
  (données FICTIVES de la session 08) et `palette.json` (seule source des couleurs des
  graphiques).

Aucun chiffre n'est tapé à la main dans les pages (DECISIONS D-049).

Usage :
    uv run python -m src.site.donnees
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.normalize.commun import RACINE, charger_config

LIBELLES = {
    "economique": "Économique",
    "libertes_publiques": "Libertés publiques",
    "societale": "Sociétale",
}
DIMENSIONS = list(LIBELLES)
# Ce que touche chaque dimension, en mots simples (accueil).
SUJETS = {
    "economique": "l'économie",
    "libertes_publiques": "les libertés publiques",
    "societale": "les questions de société",
}
SENS = {1: "libéral", -1: "non libéral", 0: "sans direction nette"}
Z = 1.96


# --- mise en forme française -----------------------------------------------------------------


def nb(x, k: int = 2, signe: bool = False) -> str:
    """Nombre à la française : virgule décimale, espace fine insécable pour les milliers, vrai
    signe moins."""
    if x is None or pd.isna(x):
        return "—"
    x = round(float(x), k) + 0.0
    signe = signe and x != 0  # « 0,00 », pas « +0,00 »
    s = f"{x:+,.{k}f}" if signe else f"{x:,.{k}f}"
    return s.replace(",", "\u202f").replace(".", ",").replace("-", "\u2212")


def pct(x) -> str:
    return f"{nb(100 * x, 0)}\u00a0%"


# --- gouvernements et démonstration --------------------------------------------------------


def gouvernement(dates: pd.Series, gouvernements: list[dict]) -> pd.Series:
    """Gouvernement en fonction à chaque date (début inclus, fin exclue)."""
    out = pd.Series(pd.NA, index=dates.index, dtype="object")
    for g in gouvernements:
        debut = pd.Timestamp(g["debut"])
        fin = pd.Timestamp(g["fin"]) if g["fin"] else pd.Timestamp.max
        out[(dates >= debut) & (dates < fin)] = g["nom"]
    return out


def demo(cfg: dict) -> pd.DataFrame:
    """Indice fictif par trimestre et par dimension, avec bornes d'incertitude."""
    rng = np.random.default_rng(cfg["site"]["graine_demo"])
    trimestres = pd.period_range(cfg["periode"]["debut"], "2026-12-31", freq="Q")
    dates = pd.Series(trimestres.end_time.normalize())
    lignes = []
    for cle, libelle in LIBELLES.items():
        pas = rng.normal(0, 0.08, len(dates))
        indice = np.clip(np.cumsum(pas), -0.9, 0.9)
        n = rng.integers(40, 400, len(dates))
        demi = 1.96 * 0.5 / np.sqrt(n)
        lignes.append(
            pd.DataFrame(
                {
                    "date": dates.dt.strftime("%Y-%m-%d"),
                    "dimension": cle,
                    "dimension_libelle": libelle,
                    "indice": indice.round(3),
                    "bas": (indice - demi).round(3),
                    "haut": (indice + demi).round(3),
                    "dispositions": n,
                    "gouvernement": gouvernement(dates, cfg["gouvernements"]),
                    "donnees": "fictives",
                }
            )
        )
    return pd.concat(lignes, ignore_index=True)


# --- indices réels ---------------------------------------------------------------------------


def lire_indices(racine: Path = RACINE) -> pd.DataFrame:
    """Indices de base par gouvernement (`analysis/indices/indices.csv`)."""
    ind = pd.read_csv(racine / "analysis/indices/indices.csv")
    return ind[(ind.variante == "base") & (ind.periode == "gouvernement")].reset_index(drop=True)


def ensemble(gouv: pd.DataFrame) -> pd.DataFrame:
    """Indice d'ensemble par dimension, agrégé exactement à partir des gouvernements.

    Chaque article appartient à un seul gouvernement : la moyenne d'ensemble est la moyenne
    des indices pondérée par les effectifs, et la variance d'ensemble se reconstitue à partir
    de l'écart type de chaque gouvernement, tiré de la demi-largeur de son IC à 95 %."""
    lignes = []
    for d, g in gouv.groupby("dimension", sort=False):
        n = g.n.to_numpy(float)
        m = g.indice.to_numpy(float)
        et = ((g.ic_haut - g.ic_bas) / (2 * Z)).fillna(0).to_numpy(float)
        sd2 = np.where(n > 1, et**2 * n, 0.0)  # variance (ddof = 1) de chaque gouvernement
        N = n.sum()
        moy = (n * m).sum() / N
        sc = ((n - 1) * sd2 + n * m**2).sum()  # somme des carrés
        var = (sc - N * moy**2) / (N - 1)
        demi = Z * np.sqrt(var / N)
        x = {"dimension": d, "n": int(N), "indice": moy, "ic_bas": moy - demi,
             "ic_haut": moy + demi}  # fmt: skip
        for p in ("part_plus", "part_zero", "part_moins"):
            x[p] = (n * g[p]).sum() / N
        lignes.append(x)
    return pd.DataFrame(lignes).set_index("dimension").loc[DIMENSIONS].reset_index()


def sens(ic_bas: float, ic_haut: float) -> int:
    """+1 si tout l'IC est positif, −1 s'il est tout négatif, 0 sinon."""
    return 1 if ic_bas > 0 else -1 if ic_haut < 0 else 0


def boussole(cfg: dict, gouv: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par dimension pour l'ensemble, puis pour chaque gouvernement (ordre
    chronologique de `config.yaml`)."""
    ens = ensemble(gouv).assign(niveau="ensemble", valeur="Ensemble 2017–2026")
    ordre = [g["nom"] for g in cfg["gouvernements"]]
    g = gouv.assign(niveau="gouvernement", rang=gouv.valeur.map(ordre.index))
    g = g.sort_values(["rang", "dimension"]).drop(columns="rang")
    cols = ["niveau", "valeur", "dimension", "n", "indice", "ic_bas", "ic_haut", "part_plus",
            "part_zero", "part_moins"]  # fmt: skip
    t = pd.concat([ens[cols], g[cols]], ignore_index=True)
    t["dimension_libelle"] = t.dimension.map(LIBELLES)
    t["effectif_faible"] = t.n < cfg["site"]["effectif_min"]
    for c in ("indice", "ic_bas", "ic_haut", "part_plus", "part_zero", "part_moins"):
        t[c] = t[c].round(4)
    return t


def _liste(mots: list[str]) -> str:
    return mots[0] if len(mots) == 1 else ", ".join(mots[:-1]) + " et " + mots[-1]


# --- pages par dimension (session 22, D-050) ---------------------------------------------------

QUALIFICATIFS = {-1: "nettement non libéral", 1: "nettement libéral", 0: "sans direction nette"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
        "octobre", "novembre", "décembre"]  # fmt: skip


def date_fr(d) -> str:
    d = pd.Timestamp(d)
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"


def lire_annees(racine: Path = RACINE) -> pd.DataFrame:
    """Indices de base par année civile (`analysis/indices/indices.csv`)."""
    ind = pd.read_csv(racine / "analysis/indices/indices.csv")
    t = ind[(ind.variante == "base") & (ind.periode == "annee")].copy()
    t["valeur"] = t.valeur.astype(int)
    return t.sort_values(["dimension", "valeur"]).reset_index(drop=True)


def evolution(cfg: dict, annees: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par dimension et par année : indice, IC à 95 %, effectif, sens."""
    t = annees.rename(columns={"valeur": "annee"})
    t["dimension_libelle"] = t.dimension.map(LIBELLES)
    t["effectif_faible"] = t.n < cfg["site"]["effectif_min"]
    t["sens"] = [sens(a, b) for a, b in zip(t.ic_bas, t.ic_haut, strict=True)]
    cols = ["dimension", "dimension_libelle", "annee", "n", "indice", "ic_bas", "ic_haut",
            "part_plus", "part_zero", "part_moins", "sens", "effectif_faible"]  # fmt: skip
    t = t.set_index("dimension").loc[DIMENSIONS].reset_index()[cols]
    for c in ("indice", "ic_bas", "ic_haut", "part_plus", "part_zero", "part_moins"):
        t[c] = t[c].round(4)
    return t


def _annees_fr(annees: list[int]) -> str:
    """« 2018, 2019 et 2021 », ou « de 2018 à 2023 » pour trois années consécutives ou plus."""
    blocs: list[list[int]] = []
    for a in sorted(annees):
        if blocs and a == blocs[-1][-1] + 1:
            blocs[-1].append(a)
        else:
            blocs.append([a])
    mots = [m for b in blocs for m in ([f"de {b[0]} à {b[-1]}"] if len(b) >= 3 else map(str, b))]
    return _liste(mots)


def resume(t: pd.DataFrame, unite: str, effectif_min: int) -> str:
    """Phrase qui classe les années (`unite="annee"`) ou les gouvernements (`"gouvernement"`)
    selon le sens de leur indice : un sens n'est donné que si l'IC à 95 % exclut zéro ; une
    période sous `effectif_min` articles n'est pas classée. `t` est dans l'ordre
    chronologique (colonnes `valeur`, `n`, `ic_bas`, `ic_haut`)."""
    ok = t[t.n >= effectif_min]
    faibles = t[t.n < effectif_min]
    s = {v: [r.valeur for r in ok.itertuples() if sens(r.ic_bas, r.ic_haut) == v]
         for v in (-1, 1, 0)}  # fmt: skip
    morceaux = []
    for v in (-1, 1, 0):
        if not s[v]:
            continue
        if len(s[v]) == len(ok):
            tous = {("annee", False): "chaque année", ("annee", True): "chacune des autres années",
                    ("gouvernement", False): "sous chaque gouvernement",
                    ("gouvernement", True): "sous chacun des autres gouvernements"}  # fmt: skip
            qui = tous[(unite, len(faibles) > 0)]
        elif unite == "annee":
            qui = f"en {_annees_fr(s[v])}"
        else:
            qui = f"sous {_liste([str(x) for x in s[v]])}"
        morceaux.append(f"{QUALIFICATIFS[v]} {qui}")
    phrase = ""
    if len(faibles):
        noms = [f"{r.valeur} ({nb(r.n, 0)} article{'s' if r.n > 1 else ''})"
                for r in faibles.itertuples()]  # fmt: skip
        pluriel = len(noms) > 1
        accord = ("classé" if unite == "gouvernement" else "classée") + ("s" if pluriel else "")
        phrase = (f"{_liste(noms)} {'comptent' if pluriel else 'compte'} trop peu d'articles "
                  f"pour être {accord}. ")  # fmt: skip
    if morceaux:
        phrase += f"L'indice est {_liste(morceaux)}."
    return phrase.strip()


def extremes(t: pd.DataFrame, effectif_min: int) -> tuple[str, str]:
    """Années à l'indice le plus haut et le plus bas, parmi celles assez fournies."""
    ok = t[t.n >= effectif_min]
    haut, bas = ok.loc[ok.indice.idxmax()], ok.loc[ok.indice.idxmin()]
    return (f"{int(haut.valeur)} ({nb(haut.indice, 2, True)})",
            f"{int(bas.valeur)} ({nb(bas.indice, 2, True)})")  # fmt: skip


# --- page gouvernements (session 23, D-051) --------------------------------------------------

# Libellé court et locution de chaque régime majoritaire (`regimes_majoritaires`, config.yaml).
REGIMES = {
    "majorite_absolue": ("Majorité absolue", "sous la majorité absolue"),
    "majorite_relative": ("Majorité relative", "sous la majorité relative"),
    "sans_assemblee": ("Assemblée dissoute", "pendant la dissolution"),
    "sans_majorite": ("Sans majorité", "dans l'Assemblée sans majorité"),
}


def _fin(x, annee_fin: int) -> pd.Timestamp:
    """Fin d'une période ; `null` (en cours) devient le 31 décembre de la dernière année."""
    return pd.Timestamp(x) if x else pd.Timestamp(f"{annee_fin}-12-31")


def frise(cfg: dict, annee_fin: int) -> pd.DataFrame:
    """Gouvernements et législatures sur une même frise (fin exclue pour les gouvernements,
    incluse pour les législatures, comme dans config.yaml)."""
    lignes = []
    for g in cfg["gouvernements"]:
        lignes.append({"rangee": "Gouvernements", "nom": g["nom"], "debut": g["debut"],
                       "fin": _fin(g["fin"], annee_fin), "en_cours": not g["fin"]})  # fmt: skip
    for r in cfg["regimes_majoritaires"]:
        nom = REGIMES[r["regime"]][0] if r["regime"] else r["nom"][0].upper() + r["nom"][1:]
        lignes.append({"rangee": "Assemblée nationale", "nom": nom, "debut": r["debut"],
                       "fin": _fin(r["fin"], annee_fin), "en_cours": not r["fin"]})  # fmt: skip
    t = pd.DataFrame(lignes)
    for c in ("debut", "fin"):
        t[c] = pd.to_datetime(t[c]).dt.strftime("%Y-%m-%d")
    return t


def regimes_traverses(g: dict, cfg: dict) -> list[str]:
    """Régimes majoritaires en vigueur pendant un gouvernement, dans l'ordre."""
    debut = pd.Timestamp(g["debut"])
    fin = pd.Timestamp(g["fin"]) if g["fin"] else pd.Timestamp.max
    noms = []
    for r in cfg["regimes_majoritaires"]:
        r_fin = pd.Timestamp(r["fin"]) if r["fin"] else pd.Timestamp.max
        if debut <= r_fin and fin > pd.Timestamp(r["debut"]):
            noms.append(REGIMES[r["regime"]][0].lower() if r["regime"] else r["nom"])
    return noms


def lire_regimes(racine: Path = RACINE) -> pd.DataFrame:
    """Indices de base par régime majoritaire (`analysis/indices/indices.csv`)."""
    ind = pd.read_csv(racine / "analysis/indices/indices.csv")
    return ind[(ind.variante == "base") & (ind.periode == "regime_majoritaire")].reset_index(
        drop=True
    )


def regimes(cfg: dict, t: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par régime et par dimension, dans l'ordre chronologique des régimes."""
    ordre = [r["regime"] for r in cfg["regimes_majoritaires"] if r["regime"]]
    t = t.assign(rang=t.valeur.map(ordre.index), drang=t.dimension.map(DIMENSIONS.index))
    t = t.sort_values(["drang", "rang"]).rename(columns={"valeur": "regime"})
    t["regime_libelle"] = t.regime.map(lambda r: REGIMES[r][0])
    t["dimension_libelle"] = t.dimension.map(LIBELLES)
    t["effectif_faible"] = t.n < cfg["site"]["effectif_min"]
    cols = ["dimension", "dimension_libelle", "regime", "regime_libelle", "n", "indice",
            "ic_bas", "ic_haut", "effectif_faible"]  # fmt: skip
    t = t[cols].reset_index(drop=True)
    for c in ("indice", "ic_bas", "ic_haut"):
        t[c] = t[c].round(4)
    return t


def compare_regimes(t: pd.DataFrame, effectif_min: int) -> str:
    """Phrase qui compare chaque régime à la majorité absolue (XVe législature) pour une
    dimension : un écart n'est dit net que si les deux IC à 95 % ne se chevauchent pas (règle
    prudente). Les régimes sous `effectif_min` articles ne sont pas comparés."""
    t = t.set_index("regime")
    b = t.loc["majorite_absolue"]
    phrase = f"Sous la majorité absolue, l'indice vaut {nb(b.indice, 2, True)}."
    ecarts: dict[str, list[str]] = {"plus bas": [], "plus haut": [], "comparable": []}
    for r, x in t.drop(index="majorite_absolue").iterrows():
        if x.n < effectif_min:
            continue
        cle = ("plus bas" if x.ic_haut < b.ic_bas else "plus haut" if x.ic_bas > b.ic_haut
               else "comparable")  # fmt: skip
        ecarts[cle].append(f"{REGIMES[r][1]} ({nb(x.indice, 2, True)})")
    for cle, debut in (("plus bas", "Il est nettement plus bas"),
                       ("plus haut", "Il est nettement plus haut")):  # fmt: skip
        if ecarts[cle]:
            phrase += f" {debut} {_liste(ecarts[cle])}."
    if c := ecarts["comparable"]:
        ni = c[0] if len(c) == 1 else ", ".join(c[:-1]) + " ni " + c[-1]
        phrase += f" Pas d'écart net {ni}."
    faibles = [REGIMES[r][1] for r, x in t.iterrows() if x.n < effectif_min]
    if faibles:
        phrase += f" Trop peu d'articles {_liste(faibles)} pour comparer."
    return phrase


def fiches(cfg: dict, gouv: pd.DataFrame) -> str:
    """Une fiche Markdown par gouvernement, dans l'ordre chronologique."""
    emin = cfg["site"]["effectif_min"]
    o = ["<!-- Écrit par src/site/donnees.py : ne pas modifier à la main. -->", ""]
    for g in cfg["gouvernements"]:
        if g["fin"]:
            quand = f"Du {date_fr(g['debut'])} au {date_fr(g['fin'])}"
        else:
            quand = f"Depuis le {date_fr(g['debut'])} (en fonction à la date de collecte)"
        rg = regimes_traverses(g, cfg)
        o += ["::: {.fiche-gouv}", f"### {g['nom']}", "",
              f"[{quand} · Assemblée : {' puis '.join(rg)}]{{.fiche-meta}}", ""]  # fmt: skip
        t = gouv[gouv.valeur == g["nom"]].set_index("dimension")
        if t.empty:
            o += ["Aucun article touchant l'une des trois dimensions n'a été publié sous ce "
                  "gouvernement.", ":::", ""]  # fmt: skip
            continue
        o += ["| Dimension | Articles | Indice | Intervalle à 95 % | Sens |",
              "| --- | --: | --: | --: | --- |"]  # fmt: skip
        for d in DIMENSIONS:
            if d not in t.index:
                o.append(f"| {LIBELLES[d]} | 0 | — | — | aucun article |")
                continue
            r = t.loc[d]
            s = ("trop peu d'articles" if r.n < emin
                 else QUALIFICATIFS[sens(r.ic_bas, r.ic_haut)])  # fmt: skip
            o.append(f"| {LIBELLES[d]} | {nb(r.n, 0)} | {nb(r.indice, 2, True)} | "
                     f"{nb(r.ic_bas, 2, True)} à {nb(r.ic_haut, 2, True)} | {s} |")  # fmt: skip
        o += [":::", ""]
    return "\n".join(o)


def reponse(ens: pd.DataFrame, n_pertinents: int, part_peu: float) -> tuple[str, str]:
    """Verdict court et réponse en une phrase, construits à partir des signes des indices.

    Une dimension n'a de sens que si son IC à 95 % exclut zéro ; une dimension qui touche
    moins de `part_peu` des articles pertinents est dite « peu touchée »."""
    e = ens.set_index("dimension")
    s = {d: sens(e.loc[d, "ic_bas"], e.loc[d, "ic_haut"]) for d in DIMENSIONS}
    peu = {d: e.loc[d, "n"] < part_peu * n_pertinents for d in DIMENSIONS}
    # verdict : sens des dimensions bien fournies, s'il est unanime
    poids = [s[d] for d in DIMENSIONS if not peu[d]] or list(s.values())
    verdict = ("Plutôt non libéral" if all(x == -1 for x in poids)
               else "Plutôt libéral" if all(x == 1 for x in poids) else "Contrasté")  # fmt: skip
    morceaux = []
    for v in (-1, 1, 0):
        ds = [d for d in DIMENSIONS if s[d] == v]
        if not ds:
            continue
        sujet = _liste([SUJETS[d] for d in ds])
        if v == 0:
            txt = f"pour {sujet}, aucune direction nette ne se dégage"
        else:
            qui, verbe = (
                ("les articles", "vont surtout") if not morceaux else ("ceux", "penchent plutôt")
            )
            txt = f"{qui} qui touchent {sujet} {verbe} dans le sens {SENS[v]}"
        if all(peu[d] for d in ds):
            txt += ", sur un petit nombre d'articles"
        morceaux.append(txt)
    phrase = " ; ".join(morceaux) + "."
    return verdict, phrase[0].upper() + phrase[1:]


def variables(cfg: dict, racine: Path = RACINE) -> dict:
    """Chiffres de `site/_variables.yml`."""
    art = yaml.safe_load((racine / "article/_variables.yml").read_text(encoding="utf-8"))
    gouv = lire_indices(racine)
    ens = ensemble(gouv)
    n_pert = int(re.sub(r"\D", "", str(art["corpus"]["pertinents"])))
    verdict, phrase = reponse(ens, n_pert, cfg["site"]["part_peu_touchee"])
    c = art["corpus"]
    seuils = cfg["validation"]["seuils"]
    v: dict = {
        "verdict": verdict,
        "reponse": phrase,
        "corpus": {k: str(c[k]) for k in
                   ("adoptes", "pertinents", "part_pertinents", "textes", "cout_usd",
                    "annee_debut", "annee_fin")},
        "modele": "Claude Haiku" if "haiku" in c["modele"] else c["modele"],
        "gouvernements": str(gouv.valeur.nunique()),
        "effectif_min": str(cfg["site"]["effectif_min"]),
        "fiabilite": {k: str(x) for k, x in art["fiabilite"].items()},
        "seuils": {"alpha": nb(seuils["alpha"], 2),
                   "alpha_provisoire": nb(seuils["alpha_provisoire"], 2),
                   "erreurs_graves": pct(seuils["erreurs_graves"])},
    }  # fmt: skip
    for _, r in ens.iterrows():
        s = sens(r.ic_bas, r.ic_haut)
        dominant = "moins" if r.part_moins >= r.part_plus else "plus"
        autre = "plus" if dominant == "moins" else "moins"
        v[r.dimension] = {
            "n": nb(r.n, 0),
            "indice": nb(r.indice, 2, True),
            "ic_bas": nb(r.ic_bas, 2, True),
            "ic_haut": nb(r.ic_haut, 2, True),
            "part_plus": pct(r.part_plus),
            "part_moins": pct(r.part_moins),
            "part_zero": pct(r.part_zero),
            "sens": SENS[s],
            "part_dominante": pct(r[f"part_{dominant}"]),
            "sens_dominant": SENS[1 if dominant == "plus" else -1],
            "autres": f"{pct(r[f'part_{autre}'])} dans le sens "
            f"{SENS[1 if autre == 'plus' else -1]} et {pct(r.part_zero)} sans direction nette",
        }
    # pages par dimension (session 22, D-050)
    emin = cfg["site"]["effectif_min"]
    annees = lire_annees(racine)
    ordre = [g["nom"] for g in cfg["gouvernements"]]
    gouv = gouv.assign(rang=gouv.valeur.map(ordre.index)).sort_values("rang")
    v["periode_debut"] = date_fr(cfg["periode"]["debut"])
    e = ens.set_index("dimension")
    for d in DIMENSIONS:
        a = annees[annees.dimension == d]
        haut, bas = extremes(a, emin)
        sd = sens(e.loc[d, "ic_bas"], e.loc[d, "ic_haut"])
        v[d] |= {
            "bilan": f"Sur l'ensemble de la période, les articles qui touchent {SUJETS[d]} "
            + (f"vont dans le sens {SENS[sd]}." if sd else "ne vont dans aucune direction nette."),
            "annees": resume(a, "annee", emin),
            "annee_haute": haut,
            "annee_basse": bas,
            "gouvernements": resume(gouv[gouv.dimension == d], "gouvernement", emin),
        }
    # page gouvernements (session 23, D-051)
    reg = regimes(cfg, lire_regimes(racine))
    v["gouvernements_config"] = str(len(cfg["gouvernements"]))
    v["regimes"] = {d: compare_regimes(reg[reg.dimension == d], emin) for d in DIMENSIONS}
    return v


# --- écriture --------------------------------------------------------------------------------


def csv(t: pd.DataFrame, chemin: Path) -> None:
    """CSV lu par les pages : booléens en `true`/`false`, seuls reconnus par `d3.autoType`
    (`FileAttachment(…).csv({typed: true})`)."""
    t = t.copy()
    for c in t.select_dtypes("bool").columns:
        t[c] = t[c].map({True: "true", False: "false"})
    t.to_csv(chemin, index=False, encoding="utf-8")


def ecrire(cfg: dict, racine: Path = RACINE, sortie: Path | None = None) -> Path:
    """Écrit les fichiers du site ; `racine` est lue, `sortie` (par défaut `racine`) écrite."""
    sortie = sortie or racine
    dossier = sortie / cfg["site"]["dossier_donnees"]
    dossier.mkdir(parents=True, exist_ok=True)
    csv(demo(cfg), dossier / "demo.csv")
    csv(boussole(cfg, lire_indices(racine)), dossier / "boussole.csv")
    csv(evolution(cfg, lire_annees(racine)), dossier / "evolution.csv")
    annee_fin = int(lire_annees(racine).valeur.max())
    csv(frise(cfg, annee_fin), dossier / "frise.csv")
    csv(regimes(cfg, lire_regimes(racine)), dossier / "regimes.csv")
    exemples = sortie / cfg["site"]["dossier"] / "exemples"
    exemples.mkdir(parents=True, exist_ok=True)
    (exemples / "_gouvernements.md").write_text(fiches(cfg, lire_indices(racine)),
                                                encoding="utf-8")  # fmt: skip
    palette = {**cfg["site"]["palette"], "libelles": LIBELLES}
    (dossier / "palette.json").write_text(
        json.dumps(palette, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    texte = "# Écrit par src/site/donnees.py : ne pas modifier à la main.\n" + yaml.safe_dump(
        variables(cfg, racine), allow_unicode=True, sort_keys=False, width=1000
    )
    (sortie / cfg["site"]["dossier"] / "_variables.yml").write_text(texte, encoding="utf-8")
    return dossier


def main() -> int:
    cfg = charger_config()
    dossier = ecrire(cfg)
    print(f"écrit : {cfg['site']['dossier']}/_variables.yml ; dans {dossier} : "
          "boussole.csv, evolution.csv, frise.csv, regimes.csv, demo.csv, palette.json ; "
          f"{cfg['site']['dossier']}/exemples/_gouvernements.md")  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
