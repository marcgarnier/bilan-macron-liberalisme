"""Texte des articles abrogés (D-025)."""

import pandas as pd

from src.normalize.abrogations import borner, textes_abroges


def tables():
    articles = pd.DataFrame(
        {
            "id": ["JORFARTI1", "JORFARTI2", "JORFARTI3"],
            "ids_legi": [["LEGIARTI1"], ["LEGIARTI2"], []],
        }
    )
    modifications = pd.DataFrame(
        {
            "typelien": ["ABROGE", "ABROGE", "MODIFIE", "ABROGATION"],
            "id_article_modificateur_legi": ["LEGIARTI1", "LEGIARTI1", "LEGIARTI2", "LEGIARTI2"],
            "id_version_avant": ["V1", "V2", "V3", "V4"],
        }
    )
    versions = pd.DataFrame(
        {
            "id": ["V1", "V2", "V3", "V4"],
            "num": ["L. 1", "L. 2", "L. 3", "R. 4"],
            "titre_texte_legi": ["Code du travail"] * 3 + ["Code rural"],
            "texte": ["Impôt sur X.", "Garantie Y.", "Modifié.", "Taxe Z."],
        }
    )
    return articles, modifications, versions


def test_textes_abroges_seulement_les_abrogations():
    s = textes_abroges(*tables(), max_car=1000)
    assert set(s.index) == {"JORFARTI1", "JORFARTI2"}
    assert "Article L. 1 (Code du travail) :\nImpôt sur X." in s["JORFARTI1"]
    assert "Garantie Y." in s["JORFARTI1"]
    assert "Modifié." not in s["JORFARTI2"] and "Taxe Z." in s["JORFARTI2"]


def test_borner_signale_les_articles_omis():
    t = borner(["a" * 10, "b" * 10, "c" * 10], max_car=15)
    assert t.startswith("a" * 10) and "b" * 10 not in t
    assert "2 autre(s) article(s) abrogé(s)" in t
    assert borner(["x" * 50], max_car=10).startswith("x" * 10 + " […]")
