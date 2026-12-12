"""Pages « Fiabilité et limites », « Glossaire » et « Données et code » (session 25, D-053)."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pytest
import yaml

from src.normalize.commun import RACINE, charger_config
from src.site import donnees
from src.site import fiabilite as fi
from src.site.donnees import DIMENSIONS
from src.validation.score_validation import ajouter_signes

SITE = RACINE / "site"
SEUILS = {"alpha": 0.8, "alpha_provisoire": 0.667, "erreurs_graves": 0.02}
DIRS = ["+1", "0", "-1", "NC"]


def _table(n=60, graine=1, identiques=False) -> pd.DataFrame:
    """Codes fictifs du chercheur (_h) et de l'IA (_l), avec les strates de la clé."""
    rng = np.random.default_rng(graine)
    t = pd.DataFrame({"item": range(n), "id": [f"a{i}" for i in range(n)],
                      "gouvernement": rng.choice(["Castex", "Borne"], n),
                      "type": rng.choice(["loi", "ordonnance"], n),
                      "confiance_l": rng.choice([1, 2, 3], n)})  # fmt: skip
    for s in ("_h", "_l"):
        r = np.random.default_rng(graine if identiques else graine + len(s) + (s == "_l"))
        t[f"pertinent{s}"] = r.choice(["oui", "non"], n)
        t[f"saillance{s}"] = r.choice([1, 2, 3], n)
        for d in DIMENSIONS:
            dirs = r.choice(DIRS, n)
            t[f"dir_{d}{s}"] = dirs
            t[f"int_{d}{s}"] = [0 if x in ("0", "NC") else int(r.integers(1, 4)) for x in dirs]
    return ajouter_signes(ajouter_signes(t, "_h"), "_l")


def test_niveau_selon_les_seuils():
    assert fi.niveau(0.85, SEUILS) == "suffisant"
    assert fi.niveau(0.7, SEUILS) == "provisoire"
    assert fi.niveau(0.5, SEUILS) == "insuffisant"
    assert fi.niveau(np.nan, SEUILS) == "non défini"


def test_accord_parfait_et_intervalle():
    a = fi.accord(_table(identiques=True), SEUILS, reps=50, graine=1)
    assert list(a.variable) == [v for v, *_ in fi.VARIABLES]
    assert (a.accord_brut == 1).all() and np.allclose(a.alpha, 1)
    b = fi.accord(_table(), SEUILS, reps=200, graine=1)
    ok = b.alpha.notna()
    assert (b.alpha_bas[ok] <= b.alpha[ok]).all() and (b.alpha[ok] <= b.alpha_haut[ok]).all()


def test_confusion_complete():
    t = _table()
    c = fi.confusion(t)
    assert len(c) == len(DIMENSIONS) * len(DIRS) ** 2
    assert (c.groupby("dimension").n.sum() == len(t)).all()
    d = t[t.dir_economique_h == t.dir_economique_l]
    assert c[(c.dimension == "economique") & c.accord].n.sum() == len(d)


def test_comparaison_et_confiance():
    t = _table(identiques=True)
    c = fi.comparaison(t)
    assert np.allclose(c.indice_ia, c.indice_humain) and (c.n_ia == c.n_humain).all()
    k = fi.par_confiance(t)
    assert (k.accord == 1).all()
    # seuls les couples qu'au moins un codeur juge touchés sont comptés
    t2 = t.copy()
    for d in DIMENSIONS:
        t2[f"dir_{d}_h"] = t2[f"dir_{d}_l"] = "NC"
    assert fi.par_confiance(t2).empty


def test_biais_par_groupe():
    b = fi.biais(_table(), reps=50, graine=1)
    assert set(b.groupe) == {"dimension", "gouvernement", "type"}
    assert set(b[b.groupe == "dimension"].modalite) == set(fi.LIBELLES_DIM.values())
    assert set(b[b.groupe == "type"].modalite) <= set(fi.TYPES.values())
    assert (b.ecart_bas <= b.ecart_haut).all()


def _b(**ecarts) -> pd.DataFrame:
    """Biais fictifs : `ecarts` = {dimension: (écart, net)} ; deux gouvernements sans écart."""
    lignes = [{"groupe": "dimension", "modalite": fi.LIBELLES_DIM[d], "ecart_signe": e,
               "biais_systematique": net} for d, (e, net) in ecarts.items()]  # fmt: skip
    lignes += [{"groupe": "gouvernement", "modalite": g, "ecart_signe": 0.0,
                "biais_systematique": False} for g in ("Castex", "Borne")]  # fmt: skip
    return pd.DataFrame(lignes)


def test_phrase_biais():
    dims, gouv = donnees.phrase_biais(
        _b(economique=(-0.1, True), libertes_publiques=(-0.2, True), societale=(0.0, False))
    )
    assert "sens non libéral" in dims and "−0,10 et −0,20 point" in dims
    assert "Aucun écart net pour la dimension sociétale" in dims
    assert gouv.startswith("Aucun gouvernement")
    dims, _ = donnees.phrase_biais(
        _b(economique=(0.0, False), libertes_publiques=(0.0, False), societale=(0.0, False))
    )
    assert dims.startswith("Aucune dimension")


def _rob(sens_par_variante: dict) -> pd.DataFrame:
    return pd.DataFrame([{"variante": v, "dimension": d, "sens": s}
                         for d in DIMENSIONS for v, s in sens_par_variante.items()])  # fmt: skip


def test_phrase_robustesse():
    tout = dict.fromkeys(donnees.VARIANTES, -1)
    assert "ne dépend d'aucune de ces variantes" in donnees.phrase_robustesse(_rob(tout))
    fragile = donnees.phrase_robustesse(_rob(tout | {"confiance3": 0}))
    assert "ne tient pas dans toutes les variantes" in fragile
    assert "ne dépend" not in fragile
    nul = donnees.phrase_robustesse(_rob(dict.fromkeys(donnees.VARIANTES, 0)))
    assert nul.count("aucune variante ne dégage de direction nette") == len(DIMENSIONS)


def test_phrase_alpha():
    ch = {"seuil_alpha": 0.8, "seuil_alpha_provisoire": 0.667}
    bas = pd.DataFrame({"niveau": ["insuffisant", "insuffisant"]})
    assert donnees.phrase_alpha(bas, ch).startswith("Aucune variable")
    haut = pd.DataFrame({"niveau": ["suffisant", "suffisant"]})
    assert donnees.phrase_alpha(haut, ch).startswith("Toutes")


def test_robustesse_base_egale_indice_d_ensemble():
    cfg = charger_config()
    rob = donnees.robustesse(cfg)
    assert set(rob.variante) == set(donnees.VARIANTES)
    ens = donnees.ensemble(donnees.lire_indices()).set_index("dimension")
    base = rob[rob.variante == "base"].set_index("dimension")
    assert np.allclose(base.loc[DIMENSIONS, "indice"], ens.loc[DIMENSIONS, "indice"], atol=1e-4)
    assert not rob[rob.variante == "direction"].graphique.any()  # autre échelle : pas tracée


def test_citation():
    c = donnees.citation(RACINE)
    cff = yaml.safe_load((RACINE / "CITATION.cff").read_text(encoding="utf-8"))
    assert c["depot"] == cff["repository-code"] and cff["version"] in c["texte"]
    assert c["releases"].endswith("/releases")


def test_fichiers_versionnes_sans_code_d_article():
    """Seuls des agrégats sont publiés : aucun identifiant d'article de l'échantillon."""
    d = SITE / "fiabilite"
    for f in ("accord.csv", "biais.csv", "confusion.csv", "comparaison.csv", "confiance.csv"):
        t = pd.read_csv(d / f)
        assert not {"id", "item", "texte"} & set(t.columns), f
    biais = pd.read_csv(d / "biais.csv", dtype=str)
    assert set(biais.biais_systematique) <= {"true", "false"}  # lisible par d3.autoType
    res = yaml.safe_load((SITE / "_quarto.yml").read_text(encoding="utf-8"))["project"]
    assert {"fiabilite/*.csv", "fiabilite/*.json"} <= set(res["resources"])


@pytest.mark.parametrize("page", ["donnees.qmd"])
def test_pages_sans_chiffre_tape(page):
    texte = (SITE / page).read_text(encoding="utf-8")
    cles = {
        ".".join(k) for k in _chemins(yaml.safe_load((SITE / "_variables.yml").read_text("utf-8")))
    }
    appels = set(re.findall(r"\{\{< var ([\w.]+) >\}\}", texte))
    assert appels <= cles, appels - cles
    sans_var = re.sub(r"\{\{<.*?>\}\}|confiance à 95\s?%", "", texte)
    assert not re.search(r"\d+(,\d+)?\s?%", sans_var)
    assert "thèse" not in texte.lower()
    assert "en construction" not in texte.lower()


def _chemins(noeud, prefixe=()):
    if isinstance(noeud, dict):
        for k, v in noeud.items():
            yield from _chemins(v, (*prefixe, k))
    else:
        yield prefixe


def test_fiabilite_dit_la_limite_principale():
    texte = (SITE / "donnees.qmd").read_text(encoding="utf-8")  # fiabilité fusionnée (D-057)
    assert "codeur humain unique" in texte and "retest" in texte.lower()
    assert "Comment lire ce graphique" in texte and "**Source :**" in texte
    # chaque graphique a son encadré « Comment lire » : autant que de figures
    assert texte.count("fig-cap:") == texte.count("## Comment lire ce graphique")


def test_mots_de_la_methode():
    """Définitions de la méthode reprises de l'ancien glossaire (D-057)."""
    texte = (SITE / "donnees.qmd").read_text(encoding="utf-8")
    for terme in ("Alpha de Krippendorff", "Codebook", "Validation à codeur unique"):
        assert f"[{terme}" in texte, terme
    assert "{#retest}" in texte and "](#retest)" in texte


def test_donnees_et_code():
    texte = (SITE / "donnees.qmd").read_text(encoding="utf-8")
    assert "{{< var citation.texte >}}" in texte and "Claude Code" in texte
    assert "intelligence artificielle générative" in texte
    # le dépôt écrit en clair dans les liens est bien celui de CITATION.cff
    depot = donnees.citation(RACINE)["depot"]
    assert all(u.startswith(depot) for u in re.findall(r"\]\((https://github\.com[^)]*)\)", texte))
