"""Récit plein écran de l'accueil et thème sombre (session 26, DECISIONS D-054)."""

from __future__ import annotations

import re

import yaml

from src.normalize.commun import RACINE

SITE = RACINE / "site"


def test_accueil_en_chapitres():
    texte = (SITE / "index.qmd").read_text(encoding="utf-8")
    entete = yaml.safe_load(texte.split("---")[1])
    assert entete["page-layout"] == "custom" and "recit-page" in entete["body-classes"]
    chapitres = re.findall(r"^:::: \{#([\w-]+) \.chapitre[^}]*titre=\"([^\"]+)\"", texte, re.M)
    assert len(chapitres) >= 6
    assert len({c for c, _ in chapitres}) == len(chapitres)  # ancres uniques pour la frise
    assert '<script src="js/recit.js"></script>' in texte
    # une grille de points par dimension, lue dans boussole.csv par recit.js
    for d in ("economique", "libertes_publiques", "societale"):
        assert f'dimension="{d}"' in texte, d
    js = (SITE / "js/recit.js").read_text(encoding="utf-8")
    assert "prefers-reduced-motion" in js and 'fetch("donnees/boussole.csv")' in js
    assert "innerHTML" not in js  # textes insérés comme texte, jamais comme HTML


def test_polices_servies_par_le_site():
    scss = (SITE / "theme.scss").read_text(encoding="utf-8")
    # chemins relatifs à polices.css, que Quarto copie tel quel (il ne réécrit pas ceux du thème)
    css = (SITE / "polices/polices.css").read_text(encoding="utf-8")
    fichiers = re.findall(r'url\("([\w.-]+\.woff2)"\)', css)
    assert len(fichiers) == 7
    for f in fichiers:
        chemin = SITE / "polices" / f
        assert chemin.exists() and chemin.read_bytes()[:4] == b"wOF2", f
    assert "fonts.googleapis" not in scss + css and "@import url(" not in scss  # aucun tiers
    cfg = yaml.safe_load((SITE / "_quarto.yml").read_text(encoding="utf-8"))
    assert "polices/*.woff2" in cfg["project"]["resources"]
    assert cfg["format"]["html"]["css"] == "polices/polices.css"
    assert "OFL" in (SITE / "polices/LISEZMOI.txt").read_text(encoding="utf-8")


def test_animations_coupees_sur_demande():
    scss = (SITE / "theme.scss").read_text(encoding="utf-8")
    assert "@media (prefers-reduced-motion: reduce)" in scss
    # sans JavaScript, rien n'est masqué : les éléments ne sont cachés que sous .recit-js
    assert re.search(r"^\.recit-js \.apparait \{ opacity: 0", scss, re.M)
    assert not re.search(r"^\.apparait \{[^}]*opacity: 0", scss, re.M)


def test_graphiques_sans_blanc_code_en_dur():
    """Sur fond sombre, les fonds des points creux et des cases viennent de la palette."""
    for p in [*SITE.glob("*.qmd"), *SITE.glob("dimensions/*.qmd")]:
        if p.name == "demo.qmd":
            continue
        texte = p.read_text(encoding="utf-8")
        assert '"white"' not in texte and "#ffffff" not in texte.lower(), p.name
