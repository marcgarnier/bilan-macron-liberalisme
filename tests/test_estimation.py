"""Tests de la mesure des jetons, des statistiques et de l'estimation des coûts."""

import pandas as pd
import pytest

from src.analysis.statistiques import STRATES, distribution, fmt, md, strate
from src.coding import estimation as es
from src.coding.jetons import construire_message, tirer

LIGNES = [
    {"type_disposition": "article", "texte_titre": "Loi X", "numero_article": "3",
     "texte": "Le texte.", "article_vise": None, "expose": None},
    {"type_disposition": "article", "texte_titre": None, "numero_article": None,
     "texte": "", "article_vise": None, "expose": None},
    {"type_disposition": "amendement", "texte_titre": "PJL Y", "numero_article": None,
     "texte": "Supprimer.", "article_vise": "Article 2", "expose": "Car inutile."},
    {"type_disposition": "amendement", "texte_titre": "PJL Y", "numero_article": None,
     "texte": "Ajouter.", "article_vise": None, "expose": None},
    {"type_disposition": "amendement", "texte_titre": "PJL Y", "numero_article": None,
     "texte": "Ajouter.", "article_vise": float("nan"), "expose": float("nan")},
]  # fmt: skip


def test_longueur_message_suit_le_gabarit():
    df = pd.DataFrame(LIGNES)
    for c in ["texte", "expose", "texte_titre", "numero_article", "article_vise"]:
        df["n_" + c] = df[c].map(lambda x: len(x) if isinstance(x, str) else 0)
    attendu = [len(construire_message(r)) for r in LIGNES]
    assert es.longueur_message(df).tolist() == attendu


def _meta():
    n = 600
    s = pd.DataFrame(
        {
            "id": [f"i{k}" for k in range(n)],
            "source": ["jorf"] * 300 + ["senat"] * 100 + ["an"] * 100 + ["senat"] * 100,
            "type_disposition": ["article"] * 400 + ["amendement"] * 200,
            "type_texte": ["loi"] * 100 + ["decret"] * 100 + ["ordonnance"] * 100
            + ["projet_de_loi"] * 100 + ["amendement"] * 200,
            "version": ["finale"] * 300 + ["initiale"] * 100 + [None] * 200,
        }
    )  # fmt: skip
    s["exclusion"] = None
    return s


def test_strates_et_tirage_reproductible():
    m = _meta()
    assert set(strate(m)) == set(STRATES)
    t1, t2 = tirer(m, 200, 1), tirer(m, 200, 1)
    assert t1.id.tolist() == t2.id.tolist() and len(t1) == 200
    assert strate(t1).value_counts().between(33, 34).all()
    assert tirer(m, 200, 2).id.tolist() != t1.id.tolist()


def test_tirage_exclut_les_dispositions_exclues():
    m = _meta()
    exclus = m.index[m.type_texte.eq("decret")][:60]
    m.loc[exclus, "exclusion"] = "decret_individuel"
    t = tirer(m, 200, 1)
    assert not set(t.id) & set(m.loc[exclus, "id"])


def test_cout_formule():
    e = {"remise_lot": 0.5, "cache_ecriture": 1.25}
    c = es.cout([2.0, 10.0], 100, 50_000, 20_000, 300, e, 0.05)
    entree = 0.5 * 50_000 * 2.0 / 1e6
    sortie = 0.5 * 100 * 300 * 10.0 / 1e6
    assert c["haut"] == pytest.approx(entree + sortie + 0.5 * 2.0 * 20_000 * 100 / 1e6)
    assert c["central"] == pytest.approx(
        entree + sortie + 0.5 * 2.0 * 20_000 * (1.25 + 99 * 0.05) / 1e6
    )
    assert c["central"] < c["haut"]


def test_affichage():
    assert fmt(1234567) == "1 234 567" and fmt(0.256) == "0,26" and fmt(None) == ""
    assert es.dollars(1234.5) == "1 234,50 $"
    d = distribution(pd.Series([1, 2, 3, 4, 100]))
    assert d["médiane"] == 3 and d["max"] == 100
    tableau = md(pd.DataFrame({"a": [1], "b": ["x"]}), index=False).splitlines()
    assert tableau[0] == "| a | b |" and tableau[2] == "| 1 | x |"
