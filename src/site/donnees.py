"""Données du site : fichiers lus par les pages.

Deux sources, toutes deux versionnées, pour que la CI reconstruise le site sans les données
brutes :
- `analysis/indices/indices.csv` (session 18) : indices par gouvernement, d'où l'on tire
  l'indice d'ensemble de chaque dimension, sans approximation (agrégation exacte des
  moyennes et des variances par gouvernement) ;
- `article/_variables.yml` (session 20) : taille du corpus, coût, accords IA–humain ;
- `site/fiabilite/` (session 25) : agrégats de validation écrits par `src.site.fiabilite`,
  et `analysis/indices/dsl.csv`, `externes.csv`, `CITATION.cff` (page « Données et code »).

Sorties :
- `site/_variables.yml` (versionné) : chiffres appelés dans les pages par `{{< var … >}}` ;
- dans `site.dossier_donnees` (non versionné) : `boussole.csv` (accueil et pages par
  dimension), `evolution.csv` (indices par année, pages par dimension), `robustesse.csv`
  (indices d'ensemble selon chaque variante, page « Données et code »), `partage.jpg` (image
  de partage du lien) et `palette.json` (seule source des couleurs des graphiques).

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


EFFET = {-1: "donnent plus de place à la puissance publique",
         1: "font reculer la puissance publique"}  # fmt: skip
ACCROCHES = {
    "Plutôt non libéral": ("Non.", "Pas d'après les lois adoptées sous sa présidence."),
    "Plutôt libéral": ("Oui.", "Du moins d'après les lois adoptées sous sa présidence."),
    "Contrasté": ("Ça dépend.", "D'après ses lois, la réponse change selon le domaine."),
}  # fmt: skip


# Ce que veut dire, en mots simples, la direction la plus fréquente d'un domaine (codebook,
# sections 6 à 8) : l'accueil prend la phrase qui correspond au sens calculé (D-066).
EN_CLAIR = {
    "economique": {
        -1: "l'État dépense, possède ou encadre davantage",
        1: "le marché gagne du terrain, ou les impôts et la dépense publique reculent",
    },
    "libertes_publiques": {
        -1: "l'État gagne en pouvoir de contrainte, est moins contrôlé, ou une liberté recule",
        1: "le pouvoir de l'État est mieux encadré, ou une liberté s'étend",
    },
    "societale": {
        -1: "la loi impose davantage une façon de vivre",
        1: "la loi laisse à chacun plus de choix dans sa façon de vivre",
    },
}


def resume_simple(t: pd.DataFrame, effectif_min: int) -> str:
    """Les années en une phrase courte pour l'accueil, sans parler d'indice (D-066). Même
    classement que `resume`."""
    ok = t[t.n >= effectif_min]
    compte = {v: sum(sens(r.ic_bas, r.ic_haut) == v for r in ok.itertuples()) for v in (-1, 1, 0)}
    presents = [v for v in (-1, 1, 0) if compte[v]]
    if not presents:
        return "Trop peu d'articles pour comparer les années."
    vers = {-1: "vers le non libéral", 1: "vers le libéral"}
    reserve = " (Une ou plusieurs années ont trop peu d'articles pour juger.)" * (len(ok) < len(t))
    if len(presents) == 1:
        v = presents[0]
        return (f"Chaque année penche {vers[v]}." if v
                else "Aucune année n'a de direction nette.") + reserve  # fmt: skip
    bouts = []
    for v in presents:
        k, s = compte[v], compte[v] > 1
        nom = f"{k} année{'s' if s else ''}" if not bouts else str(k)
        bouts.append(f"{nom} {'penchent' if s else 'penche'} {vers[v]}" if v
                     else f"{nom} {'n’ont' if s else 'n’a'} pas de direction nette")  # fmt: skip
    return " ; ".join(bouts).replace("’", "'") + "." + reserve


def accroche(ens: pd.DataFrame, n_pertinents: int, part_peu: float) -> dict:
    """Ouverture du récit (session 26, D-055) : « Non. » / « Oui. » / « Ça dépend. », suivi
    d'une phrase et du détail par dimension, tirés du même verdict que `reponse`."""
    verdict, phrase = reponse(ens, n_pertinents, part_peu)
    mot, suite = ACCROCHES[verdict]
    if verdict == "Contrasté":
        return {"mot": mot, "suite": suite, "detail": phrase}
    v = -1 if verdict == "Plutôt non libéral" else 1
    e = ens.set_index("dimension")
    s = {d: sens(e.loc[d, "ic_bas"], e.loc[d, "ic_haut"]) for d in DIMENSIONS}
    peu = {d: e.loc[d, "n"] < part_peu * n_pertinents for d in DIMENSIONS}
    maj = [d for d in DIMENSIONS if s[d] == v]
    detail = f"Pour {_liste([SUJETS[d] for d in maj])}, les lois {EFFET[v]}."
    autres = []
    for d in DIMENSIONS:
        if s[d] == v:
            continue
        txt = (f"{SUJETS[d]}, où aucune direction nette ne se dégage" if s[d] == 0
               else f"{SUJETS[d]}, qui penchent dans le sens {SENS[s[d]]}")  # fmt: skip
        autres.append(txt + (", sur un petit nombre d'articles" if peu[d] else ""))
    if autres:
        detail += " Seule exception : " if len(autres) == 1 else " Exceptions : "
        detail += " ; ".join(autres) + "."
    return {"mot": mot, "suite": suite, "detail": detail}


def quotas(ens: pd.DataFrame, total: int) -> dict[tuple[str, int], int]:
    """Nombre de lignes par dimension et par sens, proportionnel au nombre d'articles codés dans
    ce sens (plus fort reste) : le tableau est à l'échelle de l'ensemble. `ens` : une ligne par
    dimension (`n`, `part_moins`, `part_plus`)."""
    poids = {}
    for r in ens.itertuples():
        poids[(r.dimension, -1)] = r.n * r.part_moins
        poids[(r.dimension, 1)] = r.n * r.part_plus
    somme = sum(poids.values())
    exact = {k: total * x / somme for k, x in poids.items()}
    q = {k: int(x) for k, x in exact.items()}
    for k in sorted(exact, key=lambda k: q[k] - exact[k])[: total - sum(q.values())]:
        q[k] += 1
    return q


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
        "accroche": accroche(ens, n_pert, cfg["site"]["part_peu_touchee"]),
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
            "en_clair": EN_CLAIR[r.dimension][1 if dominant == "plus" else -1],
        }
    # tableau « 100 mesures » de l'accueil (D-066)
    q = quotas(ens, cfg["site"]["mesures"]["tableau"]["lignes"])
    v["tableau"] = {
        "total": str(sum(q.values())),
        "liberal": str(sum(k for (_, s), k in q.items() if s == 1)),
        "non_liberal": str(sum(k for (_, s), k in q.items() if s == -1)),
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
            "annees_simple": resume_simple(a, emin),
            "annee_haute": haut,
            "annee_basse": bas,
            "gouvernements": resume(gouv[gouv.dimension == d], "gouvernement", emin),
        }
    # page gouvernements (session 23, D-051)
    reg = regimes(cfg, lire_regimes(racine))
    v["gouvernements_config"] = str(len(cfg["gouvernements"]))
    v["regimes"] = {d: compare_regimes(reg[reg.dimension == d], emin) for d in DIMENSIONS}
    # fiabilité et limites, données et code (session 25, D-053)
    v["fiab"] = variables_fiabilite(cfg, racine)
    v["citation"] = citation(racine)
    v["modele_id"] = c["modele"]
    return v


# --- fiabilité et limites (session 25, D-053) ------------------------------------------------

VARIANTES = {
    "base": "Indice de base",
    "confiance3": "Codes les plus sûrs seulement (confiance 3)",
    "hors_conteste": "Sans les domaines contestés",
    "hors_contrainte": "Sans les mesures imposées de l'extérieur",
    "direction": "Sens seul, sans l'intensité",
}
# Variantes sur la même échelle (−3 à +3) que l'indice de base, donc tracées ensemble.
VARIANTES_GRAPHIQUE = ["base", "confiance3", "hors_conteste", "hors_contrainte"]
NOMS_DIM = {"economique": "économique", "libertes_publiques": "des libertés publiques",
            "societale": "sociétale"}  # fmt: skip


def robustesse(cfg: dict, racine: Path = RACINE) -> pd.DataFrame:
    """Indice d'ensemble de chaque dimension selon chaque variante (`indices.csv`), agrégé
    exactement à partir des gouvernements comme l'indice de base."""
    ind = pd.read_csv(racine / "analysis/indices/indices.csv")
    lignes = []
    for v, lib in VARIANTES.items():
        g = ind[(ind.variante == v) & (ind.periode == "gouvernement") & (ind.n > 0)]
        e = ensemble(g.reset_index(drop=True))
        e.insert(0, "variante", v)
        e.insert(1, "variante_libelle", lib)
        e["dimension_libelle"] = e.dimension.map(LIBELLES)
        e["sens"] = [sens(b, h) for b, h in zip(e.ic_bas, e.ic_haut, strict=True)]
        e["graphique"] = v in VARIANTES_GRAPHIQUE
        lignes.append(e)
    t = pd.concat(lignes, ignore_index=True)
    return t[["variante", "variante_libelle", "dimension", "dimension_libelle", "n", "indice",
              "ic_bas", "ic_haut", "sens", "graphique"]].round(4)  # fmt: skip


def _la_dimension(noms: list[str]) -> str:
    """« la dimension sociétale », « les dimensions économique et sociétale »."""
    return f"{'la dimension' if len(noms) == 1 else 'les dimensions'} {_liste(noms)}"


def phrase_robustesse(rob: pd.DataFrame) -> str:
    """Pour chaque dimension, les variantes qui gardent le sens de l'indice de base."""
    stables, fragiles = [], []
    for d in DIMENSIONS:
        r = rob[rob.dimension == d].set_index("variante")
        s0 = r.loc["base", "sens"]
        autres = [v for v in VARIANTES if v != "base" and v in r.index]
        ecarts = [VARIANTES[v].lower() for v in autres if r.loc[v, "sens"] != s0]
        if s0 != 0 and not ecarts:
            stables.append(f"{NOMS_DIM[d]} (sens {SENS[s0]})")
        else:
            dim = f"pour la dimension {NOMS_DIM[d]}"
            if not ecarts:  # aucune direction nette, quelle que soit la variante
                fragiles.append(f"{dim}, aucune variante ne dégage de direction nette")
            else:
                quoi = (f"le sens {SENS[s0]} de l'indice de base" if s0
                        else "l'absence de direction nette")  # fmt: skip
                fragiles.append(f"{dim}, {quoi} ne tient pas dans toutes les variantes "
                                f"({_liste(ecarts)})")  # fmt: skip
    phr = []
    if stables:
        dims = _liste(stables)
        phr.append(f"La conclusion ne dépend d'aucune de ces variantes pour la dimension "
                   f"{dims} : toutes vont dans le même sens que l'indice de base."
                   if len(stables) == 1 else
                   f"La conclusion ne dépend d'aucune de ces variantes pour les dimensions "
                   f"{dims} : toutes vont dans le même sens que l'indice de base.")  # fmt: skip
    for f in fragiles:
        phr.append(f[0].upper() + f[1:] + ".")
    return " ".join(phr)


def _lire_fiabilite(racine: Path) -> tuple[dict, pd.DataFrame, pd.DataFrame, pd.DataFrame,
                                            pd.DataFrame]:  # fmt: skip
    d = racine / "site" / "fiabilite"
    ch = json.loads((d / "chiffres.json").read_text(encoding="utf-8"))
    lire = lambda f: pd.read_csv(d / f)  # noqa: E731
    return ch, lire("accord.csv"), lire("biais.csv"), lire("comparaison.csv"), lire("confiance.csv")


def phrase_biais(b: pd.DataFrame) -> tuple[str, str]:
    """Biais par dimension et par gouvernement, d'après le signe et l'IC de l'écart IA − humain."""
    dim = b[b.groupe == "dimension"]
    neg = dim[dim.biais_systematique & (dim.ecart_signe < 0)]
    pos = dim[dim.biais_systematique & (dim.ecart_signe > 0)]
    noms = lambda t: _liste([x.lower() for x in t.modalite])  # noqa: E731
    morceaux = []
    for t, s in ((neg, "non libéral"), (pos, "libéral")):
        if len(t):
            vals = [nb(x, 2, True) for x in t.ecart_signe]
            ecarts = (
                f"{vals[0]} point" + (" dans chaque cas" if len(vals) > 1 else "")
                if len(set(vals)) == 1
                else f"{_liste(vals)} point"
            )
            dims = f"la dimension {noms(t)}" if len(t) == 1 else f"les dimensions {noms(t)}"
            morceaux.append(f"Sur {dims}, l'IA code en moyenne un peu plus dans le sens {s} que "
                            f"le chercheur (écart moyen de {ecarts}, sur une échelle de "
                            "−3 à +3, un écart qui ne s'explique pas par le hasard).")  # fmt: skip
    sans = dim[~dim.biais_systematique]
    if len(sans):
        morceaux.append(f"Aucun écart net pour la dimension {noms(sans)}." if len(sans) == 1
                        else f"Aucun écart net pour les dimensions {noms(sans)}.")  # fmt: skip
    if not len(neg) and not len(pos):
        morceaux = ["Aucune dimension ne montre d'écart net entre l'IA et le chercheur."]
    gv = b[b.groupe == "gouvernement"]
    sys_g = gv[gv.biais_systematique]
    if len(sys_g):
        s = "non libéral" if (sys_g.ecart_signe < 0).all() else "libéral"
        g = (
            f"L'écart est net pour {_liste(list(sys_g.modalite))} (dans le sens {s}) ; pour les "
            "autres gouvernements, il ne se distingue pas de zéro. Les différences entre "
            "gouvernements sont à lire avec cette marge en tête."
        )
        if (sys_g.ecart_signe > 0).any() and (sys_g.ecart_signe < 0).any():
            g = (
                f"L'écart est net pour {_liste(list(sys_g.modalite))}, mais pas dans le même "
                "sens : la comparaison entre ces gouvernements est à lire avec prudence."
            )
    else:
        g = "Aucun gouvernement ne montre d'écart net entre l'IA et le chercheur."
    return " ".join(morceaux), g


def phrase_alpha(acc: pd.DataFrame, ch: dict) -> str:
    n_suff = int((acc.niveau == "suffisant").sum())
    n_prov = int((acc.niveau == "provisoire").sum())
    seuil, prov = nb(ch["seuil_alpha"], 2), nb(ch["seuil_alpha_provisoire"], 2)
    if n_suff == len(acc):
        return f"Toutes les variables atteignent le seuil de {seuil} fixé par le protocole."
    if n_suff == 0 and n_prov == 0:
        return (
            f"Aucune variable n'atteint le seuil de {seuil} fixé par le protocole, ni même "
            f"le seuil de {prov} qui autoriserait des conclusions provisoires : l'accord "
            "entre l'IA et le chercheur est modéré."
        )
    return (
        f"{n_suff} variable(s) sur {len(acc)} atteignent le seuil de {seuil} et {n_prov} "
        f"le seuil provisoire de {prov}."
    )


def phrase_externes(racine: Path) -> dict:
    ext = pd.read_csv(racine / "analysis/indices/externes.csv")
    out = {}
    for nom, a, b in (("epl", "economique", "delta_epl_liberal"),
                      ("vdem", "libertes_publiques", "delta_vdem_liberal")):  # fmt: skip
        x = ext[[a, b]].dropna()
        out[f"correlation_{nom}"] = nb(x[a].corr(x[b]), 2, True)
        out[f"annees_{nom}"] = str(len(x))
    return out


def citation(racine: Path) -> dict:
    """Référence à citer, tirée de `CITATION.cff`."""
    c = yaml.safe_load((racine / "CITATION.cff").read_text(encoding="utf-8"))
    a = c["authors"][0]
    annee = str(c["date-released"])[:4] if c.get("date-released") else "s. d."
    depot = c["repository-code"]
    return {
        "texte": f"{a['family-names']}, {a['given-names']} ({annee}). {c['title']}, version "
        f"{c['version']} [code et données]. {a['affiliation']}. {depot}",
        "depot": depot,
        "releases": f"{depot}/releases",
        "version": str(c["version"]),
    }


def variables_fiabilite(cfg: dict, racine: Path = RACINE) -> dict:
    """Chiffres et phrases des pages « Fiabilité et limites » et « Données et code »."""
    ch, acc, b, comp, conf = _lire_fiabilite(racine)
    a = acc.set_index("variable")
    v: dict = {
        "n": nb(ch["n"], 0),
        "n_echantillon": nb(ch["n_echantillon"], 0),
        "graves_n": nb(ch["graves"], 0),
        "graves": f"{nb(100 * ch['part_graves'], 1)} %",
        "mineures": pct(ch["part_mineures"]),
        "repetitions": nb(ch["repetitions"], 0),
        "phrase_alpha": phrase_alpha(acc, ch),
        "graves_au_dessus": "au-dessus"
        if ch["part_graves"] >= ch["seuil_graves"]
        else "en dessous",
    }
    for var, r in a.iterrows():
        v[f"alpha_{var}"] = nb(r.alpha, 2)
        v[f"accord_{var}"] = pct(r.accord_brut)
    v["biais_dimensions"], v["biais_gouvernements"] = phrase_biais(b)
    c = comp.set_index("dimension")
    for d in DIMENSIONS:
        v[f"ia_{d}"] = nb(c.loc[d, "indice_ia"], 2, True)
        v[f"humain_{d}"] = nb(c.loc[d, "indice_humain"], 2, True)
        v[f"n_ia_{d}"] = nb(c.loc[d, "n_ia"], 0)
        v[f"n_humain_{d}"] = nb(c.loc[d, "n_humain"], 0)
    peu = [LIBELLES[d].lower() for d in DIMENSIONS
           if c.loc[d, "n_humain"] < cfg["site"]["effectif_min"]]  # fmt: skip
    v["comparaison_peu"] = (
        f"Pour {'la dimension' if len(peu) == 1 else 'les dimensions'} {_liste(peu)}, trop peu "
        "d'articles de l'échantillon sont concernés pour comparer." if peu else "")  # fmt: skip
    k = conf.set_index("confiance")
    v["accord_conf3"] = pct(k.loc[3, "accord"])
    v["accord_conf_moins"] = pct(
        (k.loc[k.index < 3, "accord"] * k.loc[k.index < 3, "n"]).sum()
        / k.loc[k.index < 3, "n"].sum()
    )
    rob = robustesse(cfg, racine)
    v["robustesse"] = phrase_robustesse(rob)
    # même sens de l'indice avec les codes de l'IA et du chercheur (dimensions assez fournies)
    assez = [d for d in DIMENSIONS if c.loc[d, "n_humain"] >= cfg["site"]["effectif_min"]]
    meme = [
        LIBELLES[d].lower()
        for d in assez
        if np.sign(c.loc[d, "indice_ia"]) == np.sign(c.loc[d, "indice_humain"])
    ]
    autre = [LIBELLES[d].lower() for d in assez if LIBELLES[d].lower() not in meme]
    v["meme_sens"] = " ".join(
        (
            [
                "Avec les codes de l'IA comme avec ceux du chercheur, l'indice va dans le même "
                f"sens pour {_la_dimension(meme)}."
            ]
            if meme
            else []
        )
        + (
            [
                f"Pour {'la dimension' if len(autre) == 1 else 'les dimensions'} {_liste(autre)}, "
                "l'IA et le chercheur ne donnent pas le même sens à l'indice."
            ]
            if autre
            else []
        )
    )
    # chapeau de la page, construit à partir des mêmes résultats
    dim_b = b[b.groupe == "dimension"]
    neg = (dim_b.biais_systematique & (dim_b.ecart_signe < 0)).any()
    pos = (dim_b.biais_systematique & (dim_b.ecart_signe > 0)).any()
    stable = all(
        (r := rob[rob.dimension == d].set_index("variante")).loc["base", "sens"] != 0
        and (r.sens == r.loc["base", "sens"]).all() for d in DIMENSIONS)  # fmt: skip
    n_suff = int((acc.niveau == "suffisant").sum())
    constat = [
        "L'IA et le chercheur s'accordent au niveau fixé à l'avance." if n_suff == len(acc) else
        "L'IA et le chercheur s'accordent souvent, mais pas assez pour atteindre le seuil fixé "
        "à l'avance." if n_suff == 0 else
        "L'accord entre l'IA et le chercheur n'atteint le seuil fixé à l'avance que pour une "
        "partie des questions.",
        "L'IA penche légèrement plus que le chercheur vers le sens non libéral." if neg and not pos
        else "L'IA penche légèrement plus que le chercheur vers le sens libéral." if pos and not neg
        else "L'IA s'écarte du chercheur dans des sens différents selon la dimension." if pos
        else "Aucun penchant net de l'IA n'apparaît.",
        ("Les grandes conclusions résistent pourtant à tous les tests de robustesse."
         if neg or pos else "Les grandes conclusions résistent à tous les tests de robustesse.")
        if stable else "Certaines conclusions dépendent des choix de calcul.",
    ]  # fmt: skip
    v["chapeau"] = " ".join(["En partie, et cette page dit pourquoi sans détour.", *constat])
    v["accueil"] = " ".join(constat)  # chapitre « Peut-on s'y fier ? » de l'accueil
    dsl = pd.read_csv(racine / "analysis/indices/dsl.csv")
    e = dsl[dsl.periode == "ensemble"].set_index("dimension")
    v["dsl_seuil"] = str(cfg["analyse"]["dsl_min_humain"])
    v["dsl_eco"] = nb(e.loc["economique", "indice_dsl"], 2, True)
    v["dsl_eco_llm"] = nb(e.loc["economique", "indice_llm"], 2, True)
    v["dsl_eco_bas"] = nb(e.loc["economique", "ic_bas"], 2, True)
    v["dsl_eco_haut"] = nb(e.loc["economique", "ic_haut"], 2, True)
    ecart = abs(e.loc["economique", "indice_dsl"] - e.loc["economique", "indice_llm"])
    base_eco = rob[(rob.variante == "base") & (rob.dimension == "economique")].iloc[0]
    plus_large = (e.loc["economique", "ic_haut"] - e.loc["economique", "ic_bas"]) > (
        base_eco.ic_haut - base_eco.ic_bas
    )
    v["dsl_phrase"] = (
        ("la correction change peu l'indice" if ecart < 0.1 else "la correction modifie l'indice")
        + (", mais l'incertitude réelle est bien plus large que ne le laisse croire le grand "
           "nombre d'articles." if plus_large else "."))  # fmt: skip
    non_est = [LIBELLES[d].lower() for d in DIMENSIONS if not e.loc[d, "estimable"]]
    v["dsl_non_estimables"] = (
        f"Pour {'la dimension' if len(non_est) == 1 else 'les dimensions'} {_liste(non_est)}, "
        "trop peu d'articles codés par le chercheur sont concernés : la correction n'est pas "
        "estimable." if non_est else "")  # fmt: skip
    v |= phrase_externes(racine)
    val = cfg["validation"]
    v["retest_n"] = str(val["tailles"]["retest"])
    v["retest_jours"] = str(val["retest_delai_jours"])
    v["retest"] = ("Le retest est fait : ses résultats figurent dans le rapport de validation."
                   if cfg["site"]["explorateur"]["retest_fait"] else
                   "Le retest est en cours : ses résultats seront ajoutés ici.")  # fmt: skip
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
    csv(boussole(cfg, lire_indices(racine)), dossier / "boussole.csv")
    csv(evolution(cfg, lire_annees(racine)), dossier / "evolution.csv")
    annee_fin = int(lire_annees(racine).valeur.max())
    csv(frise(cfg, annee_fin), dossier / "frise.csv")
    csv(regimes(cfg, lire_regimes(racine)), dossier / "regimes.csv")
    csv(robustesse(cfg, racine), dossier / "robustesse.csv")
    exemples = sortie / cfg["site"]["dossier"] / "exemples"
    exemples.mkdir(parents=True, exist_ok=True)
    (exemples / "_gouvernements.md").write_text(fiches(cfg, lire_indices(racine)),
                                                encoding="utf-8")  # fmt: skip
    palette = {**cfg["site"]["palette"], "libelles": LIBELLES}
    (dossier / "palette.json").write_text(
        json.dumps(palette, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    v = variables(cfg, racine)
    texte = "# Écrit par src/site/donnees.py : ne pas modifier à la main.\n" + yaml.safe_dump(
        v, allow_unicode=True, sort_keys=False, width=1000
    )
    # image de partage (Open Graph), recalculée avec les chiffres (D-056)
    from src.site.partage import image_partage

    image_partage(cfg["site"]["palette"], racine / cfg["site"]["dossier"] / "polices",
                  dossier / "partage.jpg")  # fmt: skip
    (sortie / cfg["site"]["dossier"] / "_variables.yml").write_text(texte, encoding="utf-8")
    return dossier


def main() -> int:
    cfg = charger_config()
    dossier = ecrire(cfg)
    print(f"écrit : {cfg['site']['dossier']}/_variables.yml ; dans {dossier} : "
          "boussole.csv, evolution.csv, frise.csv, regimes.csv, robustesse.csv, "
          "palette.json ; "
          f"{cfg['site']['dossier']}/exemples/_gouvernements.md")  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
