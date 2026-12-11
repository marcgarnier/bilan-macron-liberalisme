"""Squelettes du site et de l'article (session 08) : navigation, données de démonstration,
accessibilité de la palette (WCAG 2.1 AA, daltonisme), bibliographie."""

from __future__ import annotations

import json
import re
from copy import deepcopy
from itertools import combinations

import numpy as np
import pandas as pd
import pytest
import yaml

from src.normalize.commun import RACINE, charger_config
from src.site import donnees, exemple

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
    dossier = donnees.ecrire(cfg, RACINE, sortie=tmp_path)
    for f in ("demo.csv", "palette.json", "boussole.csv"):
        assert (dossier / f).exists(), f
    assert (tmp_path / "site/_variables.yml").exists()


# --- accueil et méthode (session 21, D-049) -----------------------------------------------------


def _articles(rng, n, moyenne):
    return np.clip(np.round(rng.normal(moyenne, 1.2, n)), -3, 3)


def test_ensemble_agrege_exactement():
    """L'indice et l'IC d'ensemble, tirés des seuls agrégats par gouvernement, égalent ceux
    calculés directement sur les articles."""
    rng = np.random.default_rng(0)
    groupes = {
        "A": _articles(rng, 50, -0.5),
        "B": _articles(rng, 7, 0.4),
        "C": _articles(rng, 1, 2),
    }
    lignes = []
    for g, v in groupes.items():
        et = v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else np.nan
        lignes.append(
            {
                "valeur": g,
                "dimension": "economique",
                "n": len(v),
                "indice": v.mean(),
                "ic_bas": v.mean() - 1.96 * et,
                "ic_haut": v.mean() + 1.96 * et,
                "part_plus": (v > 0).mean(),
                "part_zero": (v == 0).mean(),
                "part_moins": (v < 0).mean(),
            }
        )
    gouv = pd.DataFrame(lignes)
    gouv = pd.concat([gouv.assign(dimension=d) for d in donnees.DIMENSIONS], ignore_index=True)
    e = donnees.ensemble(gouv).set_index("dimension").loc["economique"]
    tout = np.concatenate(list(groupes.values()))
    demi = 1.96 * tout.std(ddof=1) / np.sqrt(len(tout))
    assert e.n == len(tout)
    assert e.indice == pytest.approx(tout.mean())
    assert e.ic_bas == pytest.approx(tout.mean() - demi)
    assert e.part_moins == pytest.approx((tout < 0).mean())


def _ens(**ic):
    return pd.DataFrame(
        [{"dimension": d, "n": n, "ic_bas": b, "ic_haut": h} for d, (n, b, h) in ic.items()]
    )


def test_reponse_suit_les_signes():
    v, p = donnees.reponse(
        _ens(
            economique=(800, -0.6, -0.5),
            libertes_publiques=(300, -0.8, -0.6),
            societale=(50, 0.1, 0.4),
        ),
        1000,
        0.1,
    )
    assert v == "Plutôt non libéral"
    assert p.startswith(
        "Les articles qui touchent l'économie et les libertés publiques vont "
        "surtout dans le sens non libéral ; ceux qui touchent les questions de "
        "société penchent plutôt dans le sens libéral, sur un petit nombre"
    )
    v, p = donnees.reponse(
        _ens(
            economique=(800, 0.1, 0.3),
            libertes_publiques=(300, -0.2, 0.1),
            societale=(200, 0.2, 0.4),
        ),
        1000,
        0.1,
    )
    assert v == "Contrasté" and "aucune direction nette" in p and "petit nombre" not in p


def test_boussole_ordre_et_effectifs():
    cfg = charger_config()
    gouv = donnees.lire_indices()
    b = donnees.boussole(cfg, gouv)
    ens = b[b.niveau == "ensemble"]
    assert list(ens.dimension) == donnees.DIMENSIONS
    for d, n in ens.set_index("dimension").n.items():
        assert n == gouv[gouv.dimension == d].n.sum()
    ordre = [g["nom"] for g in cfg["gouvernements"]]
    vus = list(dict.fromkeys(b[b.niveau == "gouvernement"].valeur))
    assert vus == [g for g in ordre if g in vus]
    assert (b.effectif_faible == (b.n < cfg["site"]["effectif_min"])).all()


def test_variables_du_site_a_jour():
    """`site/_variables.yml` (versionné) correspond aux fichiers d'indices actuels."""
    attendu = donnees.variables(charger_config())
    fichier = yaml.safe_load((SITE / "_variables.yml").read_text(encoding="utf-8"))
    assert fichier == attendu
    art = yaml.safe_load((ARTICLE / "_variables.yml").read_text(encoding="utf-8"))
    for d in donnees.DIMENSIONS:  # mêmes effectifs et parts que l'article
        assert fichier[d]["n"].replace("\u202f", " ") == art["corpus"][f"touches_{d}"].replace(
            "\u202f", " "
        )
        assert fichier[d]["part_moins"].replace("\u00a0", " ") == art["corpus"][
            f"moins_{d}"
        ].replace("\u00a0", " ")


def _cles(noeud, prefixe=""):
    if isinstance(noeud, dict):
        return {c for k, v in noeud.items() for c in _cles(v, f"{prefixe}{k}.")}
    return {prefixe[:-1]}


@pytest.mark.parametrize("page", ["index.qmd", "methode.qmd"])
def test_pages_sans_chiffre_tape(page):
    """Les chiffres de résultat viennent de `_variables.yml` : chaque variable appelée
    existe, et aucun pourcentage n'est écrit en dur."""
    texte = (SITE / page).read_text(encoding="utf-8")
    cles = _cles(yaml.safe_load((SITE / "_variables.yml").read_text(encoding="utf-8")))
    appels = set(re.findall(r"\{\{< var ([\w.]+) >\}\}", texte))
    assert appels and appels <= cles, appels - cles
    sans_var = re.sub(r"\{\{<.*?>\}\}|confiance à 95\s?%", "", texte)  # 95 % : niveau fixe
    assert not re.search(r"\d+(,\d+)?\s?%", sans_var)
    assert "thèse" not in texte.lower()


def test_exemple_methode():
    cfg = charger_config()
    ident = cfg["site"]["exemple_methode"]
    # hors pilote et échantillons de validation (les textes et dossiers sont vérifiés par
    # src.site.exemple, qui a besoin des données brutes)
    for f in (RACINE / cfg["validation"]["dossier"]).glob("*_ids.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        assert ident not in set(d.get("ids") or [x["id"] for x in d.get("items", [])]), f
    md = (SITE / "exemples/_methode.md").read_text(encoding="utf-8")
    assert ident.split(":")[1] in md and "Extrait cité" in md and "Justification" in md
    assert "{{< include exemples/_methode.md >}}" in (SITE / "methode.qmd").read_text("utf-8")


def test_rediger_exemple():
    meta = {
        "texte_titre": "LOI n° 1 du 2 janvier 2020 relative aux essais (1)",
        "numero_article": "3",
        "texte": "1° Le *montant* est doublé ;\n2° # fin",
        "lien": "https://example.org/a",
    }
    rep = {
        "pertinent": True,
        "confiance": 2,
        "extrait_cite": "le montant",
        "justification": "Hausse.",
        "dimensions": {
            "economique": {"direction": -1, "intensite": 1},
            "libertes_publiques": {"direction": "NC", "intensite": 0},
            "societale": {"direction": 0, "intensite": 0},
        },
    }
    md = exemple.rediger(meta, rep)
    assert "relative aux essais]" in md and "(1)" not in md
    assert "\\*montant\\*" in md  # syntaxe Markdown neutralisée
    assert "| Économique | −1 (intensité 1) |" in md and "| Libertés publiques | NC |" in md
    assert "| Sociétale | 0 |" in md and "sens non libéral" in md and "Confiance de l'IA : 2" in md
    assert all(x.endswith("{.unlisted}") for x in md.splitlines() if x.startswith("### "))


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
