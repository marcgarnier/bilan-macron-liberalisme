"""Squelettes du site et de l'article (session 08) : navigation, données de démonstration,
accessibilité de la palette (WCAG 2.1 AA, daltonisme), bibliographie."""

from __future__ import annotations

import re
from copy import deepcopy
from itertools import combinations

import numpy as np
import pytest
import yaml

from src.normalize.commun import RACINE, charger_config
from src.site import donnees

SITE = RACINE / "site"
ARTICLE = RACINE / "article"


def _hrefs(noeud) -> list[str]:
    if isinstance(noeud, dict):
        return ([noeud["href"]] if "href" in noeud else []) + _hrefs(list(noeud.values()))
    if isinstance(noeud, list):
        return [h for x in noeud for h in _hrefs(x)]
    return []


def test_navigation_complete():
    cfg = yaml.safe_load((SITE / "_quarto.yml").read_text(encoding="utf-8"))
    assert cfg["lang"] == "fr"
    liens = _hrefs(cfg["website"]["navbar"])
    pages = sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob("*.qmd"))
    assert sorted(liens) == pages  # chaque page est dans le menu, chaque lien a sa page
    # les neuf pages de docs/livrables.md (la page 3 se décline par dimension), plus la démo
    assert len(pages) == 9 + 2 + 1


def test_accueil_neutre_et_projet_annexe():
    accueil = (SITE / "index.qmd").read_text(encoding="utf-8")
    assert "ni compliment, ni critique" in accueil
    for f in [*SITE.rglob("*.qmd"), SITE / "_quarto.yml", ARTICLE / "article.qmd"]:
        assert "thèse" not in f.read_text(encoding="utf-8").lower(), f


def test_demo_donnees_fictives():
    cfg = charger_config()
    a, b = donnees.demo(cfg), donnees.demo(deepcopy(cfg))
    assert a.equals(b)  # graine fixe
    assert a.donnees.eq("fictives").all() and a.gouvernement.notna().all()
    assert (
        a.indice.between(-1, 1).all() and (a.bas <= a.indice).all() and (a.indice <= a.haut).all()
    )
    assert set(a.dimension) == set(cfg["site"]["palette"]["dimensions"])
    page = (SITE / "demo.qmd").read_text(encoding="utf-8")
    assert page.count("Données fictives") >= 2 and "Comment lire ce graphique" in page
    assert 'FileAttachment("donnees/demo.csv")' in page


def test_ecriture_donnees(tmp_path):
    cfg = charger_config()
    dossier = donnees.ecrire(cfg, tmp_path)
    assert (dossier / "demo.csv").exists() and (dossier / "palette.json").exists()


# --- accessibilité ---------------------------------------------------------------------------


def _lineaire(hexa: str) -> np.ndarray:
    c = np.array([int(hexa[i : i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def contraste(a: str, b: str) -> float:
    """Rapport de contraste WCAG 2.1 entre deux couleurs hexadécimales."""
    la, lb = (float(_lineaire(x) @ [0.2126, 0.7152, 0.0722]) for x in (a, b))
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def test_contraste_wcag_aa():
    p = charger_config()["site"]["palette"]
    assert contraste("#000000", "#ffffff") == pytest.approx(21)
    assert contraste(p["texte"], p["fond"]) >= 4.5
    assert contraste(p["lien"], p["fond"]) >= 4.5
    for c in [*p["dimensions"].values(), *p["directions"].values()]:
        assert contraste(c, p["fond"]) >= 3, c  # éléments graphiques (critère 1.4.11)


def test_theme_reprend_la_palette():
    p = charger_config()["site"]["palette"]
    scss = (SITE / "theme.scss").read_text(encoding="utf-8")
    for var, cle in (("body-bg", "fond"), ("body-color", "texte"), ("link-color", "lien")):
        assert re.search(rf"\${var}:\s*{re.escape(p[cle])};", scss, re.IGNORECASE), var


# Simulation du daltonisme (Machado, Oliveira et Fernandes, 2009 ; sévérité maximale).
MACHADO = {
    "protanopie": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216],
                   [-0.003882, -0.048116, 1.051998]],
    "deuteranopie": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413],
                     [-0.011820, 0.042940, 0.968881]],
    "tritanopie": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602],
                   [0.004733, 0.691367, 0.303900]],
}  # fmt: skip


@pytest.mark.parametrize("vision", list(MACHADO))
def test_palette_distincte_pour_les_daltoniens(vision):
    p = charger_config()["site"]["palette"]
    m = np.array(MACHADO[vision])
    for groupe in ("dimensions", "directions"):
        simulees = [np.clip(m @ _lineaire(c), 0, 1) for c in p[groupe].values()]
        for a, b in combinations(simulees, 2):
            assert np.linalg.norm(a - b) > 0.1, (vision, groupe)


# --- article ---------------------------------------------------------------------------------


def test_bibliographie_et_citations():
    bib = (ARTICLE / "references.bib").read_text(encoding="utf-8")
    cles = set(re.findall(r"^@\w+\{([^,]+),", bib, re.MULTILINE))
    codebook = (RACINE / "codebook/codebook_v0.md").read_text(encoding="utf-8")
    section = codebook.split("## 16. Références")[1]
    assert len(cles) == len(re.findall(r"^- ", section, re.MULTILINE))
    citees = set(re.findall(r"@([a-z]+\d{4})", (ARTICLE / "article.qmd").read_text("utf-8")))
    assert citees and citees <= cles
    fmt = yaml.safe_load((ARTICLE / "_quarto.yml").read_text(encoding="utf-8"))["format"]
    assert {"typst", "docx"} <= set(fmt)


def test_workflow_pages():
    wf = (RACINE / ".github/workflows/site.yml").read_text(encoding="utf-8")
    for etape in ("python -m src.site.donnees", "quarto render site", "quarto render article",
                  "actions/deploy-pages"):  # fmt: skip
        assert etape in wf
    assert "anthropic" not in wf.lower()
