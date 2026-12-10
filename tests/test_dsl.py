"""Tests de l'estimateur DSL (src/analysis/dsl.py)."""

import numpy as np
import pandas as pd
import pytest

from src.analysis.dsl import comparaison, estimer, tableau


def _pop(llm, humain, r, pi=0.5):
    """Population à une dimension (économique) ; les deux autres restent NC."""
    t = pd.DataFrame({"dir_economique": llm, "int_economique": [1] * len(llm)})
    t["h_dir_economique"] = humain
    t["h_int_economique"] = [1] * len(llm)
    for d in ("libertes_publiques", "societale"):
        t[f"dir_{d}"], t[f"int_{d}"] = None, 0
        t[f"h_dir_{d}"], t[f"h_int_{d}"] = None, 0
    t["R"], t["pi"] = r, pi
    return t


def test_sans_echantillon_humain_egal_llm():
    t = _pop([1, -1, -1, None], [None] * 4, [0, 0, 0, 0])
    e = estimer(t, "economique")
    assert e["indice_dsl"] == pytest.approx(e["indice_llm"]) == pytest.approx(-1 / 3)


def test_llm_parfait_aucune_correction():
    t = _pop([1, -1, -1, None], [1, -1, -1, None], [1, 1, 0, 0])
    e = estimer(t, "economique")
    assert e["indice_dsl"] == pytest.approx(-1 / 3)
    assert e["n_humain"] == 2 and e["n_humain_touche"] == 2


def test_recensement_humain_donne_moyenne_humaine():
    # π = 1 et tout est codé par l'humain : l'estimateur rend exactement la moyenne humaine.
    t = _pop([-1, -1, -1, -1], [1, 1, -1, None], [1, 1, 1, 1], pi=1.0)
    e = estimer(t, "economique")
    assert e["indice_dsl"] == pytest.approx(1 / 3)
    assert e["ic_bas"] <= e["indice_dsl"] <= e["ic_haut"]


def test_sans_biais_en_moyenne():
    # Le LLM se trompe de signe une fois sur quatre ; tirages répétés avec π = 0,2.
    rng = np.random.default_rng(1)
    n = 2000
    vrai = rng.choice([-1, 1], n, p=[0.7, 0.3])
    llm = np.where(rng.random(n) < 0.25, -vrai, vrai)
    ests = []
    for _ in range(200):
        r = (rng.random(n) < 0.2).astype(int)
        ests.append(estimer(_pop(list(llm), list(vrai), r, pi=0.2), "economique")["indice_dsl"])
    assert np.mean(ests) == pytest.approx(vrai.mean(), abs=0.02)


def test_seuil_et_comparaison():
    t = _pop([1, -1, -1, None], [1, 1, -1, None], [1, 1, 1, 0], pi=0.75)
    t["gouvernement"] = "G"
    t["regime_majoritaire"] = "R"
    res = tableau(t, seuil=4).set_index(["periode", "dimension"])
    assert not res.loc[("ensemble", "economique"), "estimable"]  # 3 touchés < 4
    assert res.loc[("ensemble", "economique"), "n_humain_touche"] == 3
    res2 = tableau(t, seuil=3).set_index(["periode", "dimension"])
    assert res2.loc[("ensemble", "economique"), "estimable"]
    c = comparaison(t).set_index("dimension")
    assert c.loc["economique", "indice_humain"] == pytest.approx(1 / 3)
    assert c.loc["economique", "indice_llm"] == pytest.approx(-1 / 3)
