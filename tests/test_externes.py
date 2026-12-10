"""Tests de la comparaison aux indices externes (src/analysis/externes.py)."""

import pandas as pd
import pytest

from src.analysis.externes import assembler, cas_temoin, correlations


def test_variations_orientees_liberal_positif():
    nos = pd.DataFrame(
        {"economique": [-1.0, 0.5, -0.5], "libertes_publiques": [-0.2, -0.4, 0.1]},
        index=[2017, 2018, 2019],
    )
    epl = pd.Series([3.0, 2.8, 2.8, 2.9], index=[2016, 2017, 2018, 2019])
    vdem = pd.Series([0.95, 0.94, 0.93, 0.95], index=[2016, 2017, 2018, 2019])
    t = assembler(nos, epl, vdem)
    # baisse de l'EPL = plus libéral ; hausse de V-Dem = plus libéral
    assert t.loc[2017, "delta_epl_liberal"] == pytest.approx(0.2)
    assert t.loc[2019, "delta_epl_liberal"] == pytest.approx(-0.1)
    assert t.loc[2019, "delta_vdem_liberal"] == pytest.approx(0.02)
    c = correlations(t)
    assert c["n_annees_epl"] == 3 and c["n_annees_vdem"] == 3


def test_cas_temoin():
    codes = pd.DataFrame(
        {
            "texte_titre": [
                "Ordonnance n° 2017-1387 du 22 septembre 2017 relative à …",
                "Ordonnance n° 2017-1387 du 22 septembre 2017 relative à …",
                "LOI n° 2018-217 du 29 mars 2018 ratifiant …",
                "Ordonnance n° 2017-1347 du 15 septembre 2017 sans rapport",
            ],
            "dir_economique": [1.0, -1.0, None, 1.0],
            "int_economique": [2, 1, 0, 1],
        }
    )
    t = cas_temoin(codes)
    assert list(t.index) == ["LOI n° 2018-217", "Ordonnance n° 2017-1387", "ensemble"]
    assert t.loc["Ordonnance n° 2017-1387", "indice"] == pytest.approx(0.5)
    assert t.loc["ensemble", "articles"] == 3 and t.loc["ensemble", "touches"] == 2
