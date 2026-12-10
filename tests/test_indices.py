"""Tests du calcul des indices (src/analysis/indices.py)."""

import pandas as pd
import pytest

from src.analysis.indices import aplatir, couverture, indices


def _rep(id_, pert, eco, int_eco, conf=2, lib="NC", conteste="aucun"):
    return {
        "id": id_,
        "valide": True,
        "reponse": {
            "pertinent": pert,
            "confiance": conf,
            "domaine_conteste": conteste,
            "contrainte_externe": "aucune",
            "temporalite": "permanente",
            "dimensions": {
                "economique": {"direction": eco, "intensite": int_eco},
                "libertes_publiques": {"direction": lib, "intensite": 1 if lib != "NC" else 0},
                "societale": {"direction": "NC", "intensite": 0},
            },
        },
    }


def _table():
    enr = [
        _rep("a", True, 1, 2, conf=3),
        _rep("b", True, -1, 1),
        _rep("c", True, 0, 0, lib=-1),
        _rep("d", True, "NC", 0, lib=1),
        _rep("e", False, "NC", 0),
        {"id": "f", "valide": False, "reponse": None},
    ]
    t = aplatir(enr)
    t["gouvernement"] = ["G1", "G1", "G1", "G2", "G2"]
    return t


def test_aplatir_ignore_invalides_et_nc():
    t = _table()
    assert list(t.id) == ["a", "b", "c", "d", "e"]
    assert t.loc[t.id == "e", "dir_economique"].isna().all()  # non pertinent → hors indice
    assert t.loc[t.id == "d", "dir_economique"].isna().all()  # NC → hors indice


def test_indice_moyenne_direction_intensite_sur_articles_touches():
    ind = indices(_table(), "gouvernement").set_index(["valeur", "dimension"])
    # G1, économie : (+1×2) + (−1×1) + (0×0) sur 3 articles touchés
    assert ind.loc[("G1", "economique"), "n"] == 3
    assert ind.loc[("G1", "economique"), "indice"] == pytest.approx(1 / 3)
    assert ind.loc[("G1", "economique"), "part_plus"] == pytest.approx(1 / 3)
    assert ("G2", "economique") not in ind.index  # aucun article touché
    assert ind.loc[("G2", "libertes_publiques"), "indice"] == 1


def test_variantes():
    t = _table()
    d = indices(t, "gouvernement", "direction").set_index(["valeur", "dimension"])
    assert d.loc[("G1", "economique"), "indice"] == pytest.approx(0)  # (+1 −1 +0) / 3
    c = indices(t, "gouvernement", "confiance3").set_index(["valeur", "dimension"])
    assert c.loc[("G1", "economique"), "n"] == 1 and c.loc[("G1", "economique"), "indice"] == 2
    cov = couverture(t, "gouvernement").set_index(["valeur", "dimension"])
    assert cov.loc[("G1", "economique"), "part_confiance3"] == pytest.approx(1 / 3)
    assert isinstance(cov, pd.DataFrame)
