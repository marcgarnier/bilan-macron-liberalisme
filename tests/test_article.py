"""Cohérence du manuscrit (article/) : chaque chiffre appelé existe, chaque fichier inclus
existe, chaque citation est dans la bibliographie. Sans Quarto ni données."""

import re
from pathlib import Path

import pandas as pd
import pytest
import yaml

from src.analysis.article import nb, pct

ART = Path(__file__).resolve().parents[1] / "article"
QMD = (ART / "article.qmd").read_text(encoding="utf-8")


def _cle(v: dict, chemin: str):
    for k in chemin.split("."):
        v = v[k]
    return v


def test_variables_existent():
    v = yaml.safe_load((ART / "_variables.yml").read_text(encoding="utf-8"))
    appels = set(re.findall(r"\{\{< var ([\w.]+) >\}\}", QMD))
    assert appels
    for c in appels:
        assert _cle(v, c) not in (None, ""), c


def test_inclusions_et_figures_existent():
    for f in re.findall(r"\{\{< include ([\w/.]+) >\}\}", QMD):
        assert (ART / f).exists(), f
    for f in re.findall(r"\]\((figures/[\w.]+)\)", QMD):
        assert (ART / f).exists(), f


def test_citations_dans_bibliographie():
    bib = set(re.findall(r"^@\w+\{([^,]+),", (ART / "references.bib").read_text("utf-8"), re.M))
    cites = set(re.findall(r"@([a-z][\w]+\d{4})", QMD))
    assert cites and cites <= bib, cites - bib


def test_aucun_chiffre_saisi_dans_les_resultats():
    """Hors titres, années et échelles du codebook, les sections Résultats et Robustesse
    n'ont pas de nombre décimal tapé à la main."""
    s = QMD.split("# Résultats")[1].split("# Discussion")[0]
    s = re.sub(r"\{\{<.*?>\}\}", "", s)
    assert not re.findall(r"\d+,\d+", s)


@pytest.mark.parametrize(
    ("x", "k", "signe", "attendu"),
    [(-0.6043, 2, True, "−0,60"), (0.0, 2, True, "+0,00"), (22412, 0, False, "22 412"),
     (float("nan"), 2, False, "—")],
)  # fmt: skip
def test_nb(x, k, signe, attendu):
    assert nb(x, k, signe) == attendu


def test_pct():
    assert pct(0.0301, 1) == "3,0 %"
    assert pct(pd.NA if False else 0.5) == "50 %"
