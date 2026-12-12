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
from src.site import donnees, exemple, mesures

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
    pages = sorted(
        p.relative_to(SITE).as_posix() for p in SITE.rglob("*.qmd") if not p.name.startswith("_")
    )  # les fichiers « _ » sont des blocs inclus, pas des pages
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
    for f in ("demo.csv", "palette.json", "boussole.csv", "evolution.csv", "frise.csv",
              "regimes.csv", "robustesse.csv"):  # fmt: skip
        assert (dossier / f).exists(), f
    # booléens lisibles par d3.autoType (sinon « False » serait une chaîne, donc vraie)
    for f in ("boussole.csv", "evolution.csv"):
        valeurs = set(pd.read_csv(dossier / f, dtype=str).effectif_faible)
        assert valeurs <= {"true", "false"}, (f, valeurs)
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


@pytest.mark.parametrize(
    "page",
    ["index.qmd", "methode.qmd", "dimensions/economique.qmd",
     "dimensions/libertes-publiques.qmd", "dimensions/societale.qmd", "gouvernements.qmd",
     "explorateur.qmd", "jeu.qmd"],
)  # fmt: skip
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


# --- pages par dimension (session 22, D-050) ------------------------------------------------


def _periodes(lignes):
    return pd.DataFrame(lignes, columns=["valeur", "n", "indice", "ic_bas", "ic_haut"])


def test_annees_fr():
    assert donnees._annees_fr([2018]) == "2018"
    assert donnees._annees_fr([2021, 2018, 2019]) == "2018, 2019 et 2021"
    assert donnees._annees_fr([2018, 2019, 2020, 2022]) == "de 2018 à 2020 et 2022"


def test_resume_classe_les_periodes():
    neg = (40, -0.5, -0.7, -0.3)
    t = _periodes([("A", *neg), ("B", *neg)])
    assert donnees.resume(t, "gouvernement", 20) == (
        "L'indice est nettement non libéral sous chaque gouvernement."
    )
    t = _periodes([("A", 5, 0.0, -1, 1), ("B", *neg), ("C", *neg)])
    r = donnees.resume(t, "gouvernement", 20)
    assert r.startswith("A (5 articles) compte trop peu d'articles pour être classé.")
    assert r.endswith("nettement non libéral sous chacun des autres gouvernements.")
    t = _periodes([(2017, 11, 0.1, -0.7, 0.9), (2018, 40, 0.3, 0.1, 0.5),
                   (2019, 40, 0.1, -0.2, 0.4), (2020, 40, -0.4, -0.6, -0.1)])  # fmt: skip
    r = donnees.resume(t, "annee", 20)
    assert "2017 (11 articles) compte trop peu d'articles pour être classée." in r
    assert "nettement non libéral en 2020, nettement libéral en 2018 et sans direction " \
        "nette en 2019." in r  # fmt: skip
    assert donnees.extremes(t, 20) == ("2018 (+0,30)", "2020 (−0,40)")


def test_evolution_par_annee():
    cfg = charger_config()
    ev = donnees.evolution(cfg, donnees.lire_annees())
    assert list(dict.fromkeys(ev.dimension)) == donnees.DIMENSIONS
    for _, g in ev.groupby("dimension"):
        assert g.annee.is_monotonic_increasing and g.annee.is_unique
    assert ((ev.ic_bas <= ev.indice) & (ev.indice <= ev.ic_haut)).all()
    attendu = [donnees.sens(a, b) for a, b in zip(ev.ic_bas, ev.ic_haut, strict=True)]
    assert ev.sens.tolist() == attendu
    assert (ev.effectif_faible == (ev.n < cfg["site"]["effectif_min"])).all()
    ann = int(yaml.safe_load((SITE / "_variables.yml").read_text("utf-8"))["corpus"]["annee_fin"])
    assert ev.annee.max() == ann


def _codes(**kw):
    base = {"id": "a", "texte_id": "T1", "adopte": True, "pertinent": True, "confiance": 3,
            "exclu": False, "extrait_trouve": True, "dir_economique": -1.0,
            "int_economique": 1, "saillance": 0.1, "date": "2020-01-01"}  # fmt: skip
    return {**base, **kw}


def test_selection_des_mesures():
    c = pd.DataFrame([
        _codes(id="faible", confiance=2, int_economique=3),
        _codes(id="exclu", exclu=True, int_economique=3),
        _codes(id="sans_extrait", extrait_trouve=False, int_economique=3),
        _codes(id="non_adopte", adopte=False, int_economique=3),
        _codes(id="liberal", dir_economique=1.0, int_economique=3),
        _codes(id="i2_peu_saillant", texte_id="T2", int_economique=2, saillance=0.1),
        _codes(id="i2_saillant", texte_id="T3", int_economique=2, saillance=0.9),
        _codes(id="i2_meme_texte", texte_id="T3", int_economique=2, saillance=0.9,
               date="2019-01-01"),
        _codes(id="i2_ordonnance", texte_id="T4", int_economique=2, saillance=None),
        _codes(id="i1", texte_id="T5"),
    ])  # fmt: skip
    choix = mesures.selectionner(c, "economique", -1, 3)
    # intensité, puis saillance (ordonnance après les lois), un article par texte (le plus ancien)
    assert choix.id.tolist() == ["i2_meme_texte", "i2_peu_saillant", "i2_ordonnance"]
    assert mesures.selectionner(c, "economique", 1, 3).id.tolist() == ["liberal"]
    assert mesures.numero_loi("LOI n° 2020-901 du 24 juillet 2020") == "2020-901"


def _ids_validation(cfg) -> set[str]:
    ids = set(cfg["codage"]["pilote"]["exclure_ids"])
    for f in (RACINE / cfg["validation"]["dossier"]).glob("*_ids.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        ids |= set(d.get("ids") or [x["id"] for x in d.get("items", [])])
    return ids


@pytest.mark.parametrize("dim", donnees.DIMENSIONS)
def test_mesures_marquantes_ecrites(dim):
    """Fichiers versionnés écrits par src.site.mesures : autant d'articles dans chaque sens,
    aucun du pilote ni d'un échantillon de validation (textes et dossiers vérifiés par le
    script, qui a besoin des données brutes)."""
    cfg = charger_config()
    md = (SITE / f"exemples/_mesures_{dim}.md").read_text(encoding="utf-8")
    ids = re.findall(r"<!-- (\S+:\S+) -->", md)
    k = cfg["site"]["mesures"]["par_sens"]
    assert md.count("{.mesure .liberal}") == md.count("{.mesure .non-liberal}") == k
    assert len(ids) == len(set(ids)) == 2 * k
    assert not set(ids) & _ids_validation(cfg)
    assert all(x.endswith("{.unlisted}") for x in md.splitlines() if x.startswith("### "))
    assert md.count("Lire l'article sur Légifrance") == 2 * k


@pytest.mark.parametrize(
    ("page", "dim"),
    [("economique", "economique"), ("libertes-publiques", "libertes_publiques"),
     ("societale", "societale")],
)  # fmt: skip
def test_page_dimension(page, dim):
    texte = (SITE / f"dimensions/{page}.qmd").read_text(encoding="utf-8")
    assert f'dim = "{dim}"' in texte and dim in charger_config()["site"]["palette"]["dimensions"]
    for bloc in ("_donnees.qmd", "_evolution.qmd", "_gouvernements.qmd", "_mesures.qmd",
                 f"../exemples/_mesures_{dim}.md"):  # fmt: skip
        assert f"{{{{< include {bloc} >}}}}" in texte, bloc
    assert texte.index("_donnees.qmd") < texte.index("_evolution.qmd")


@pytest.mark.parametrize("bloc", ["_donnees.qmd", "_evolution.qmd", "_gouvernements.qmd",
                                  "_mesures.qmd"])  # fmt: skip
def test_blocs_dimension(bloc):
    texte = (SITE / f"dimensions/{bloc}").read_text(encoding="utf-8")
    cles = _cles(yaml.safe_load((SITE / "_variables.yml").read_text(encoding="utf-8")))
    assert set(re.findall(r"\{\{< var ([\w.]+) >\}\}", texte)) <= cles
    sans_var = re.sub(r"\{\{<.*?>\}\}|confiance à 95\s?%", "", texte)
    assert not re.search(r"\d+(,\d+)?\s?%", sans_var)
    if bloc in ("_evolution.qmd", "_gouvernements.qmd"):
        assert "Comment lire ce graphique" in texte and "**Incertitude.**" in texte
        assert "**Source :**" in texte and "fig-cap" in texte
    if bloc == "_donnees.qmd":
        for f in ("palette.json", "evolution.csv", "boussole.csv"):
            assert f'FileAttachment("../donnees/{f}")' in texte


# --- page gouvernements (session 23, D-051) ---------------------------------------------------


def test_frise():
    cfg = charger_config()
    f = donnees.frise(cfg, 2026)
    g = f[f.rangee == "Gouvernements"]
    assert g.nom.tolist() == [x["nom"] for x in cfg["gouvernements"]]
    assert (pd.to_datetime(f.debut) < pd.to_datetime(f.fin)).all()
    assert f[f.en_cours].fin.eq("2026-12-31").all() and f.en_cours.sum() == 2
    a = f[f.rangee == "Assemblée nationale"].nom.tolist()
    assert a[0] == "Fin de la XIVe législature" and "Sans majorité" in a


def test_regimes_traverses():
    cfg = charger_config()
    par_nom = {g["nom"]: g for g in cfg["gouvernements"]}
    assert donnees.regimes_traverses(par_nom["Philippe I"], cfg) == ["fin de la XIVe législature"]
    assert donnees.regimes_traverses(par_nom["Borne"], cfg) == ["majorité absolue",
                                                                "majorité relative"]  # fmt: skip
    assert donnees.regimes_traverses(par_nom["Attal"], cfg) == [
        "majorité relative", "assemblée dissoute", "sans majorité"]  # fmt: skip
    assert donnees.regimes_traverses(par_nom["Lecornu II"], cfg) == ["sans majorité"]


def test_regimes_ordre_et_effectifs():
    cfg = charger_config()
    r = donnees.regimes(cfg, donnees.lire_regimes())
    ordre = [x["regime"] for x in cfg["regimes_majoritaires"] if x["regime"]]
    for _, g in r.groupby("dimension"):
        assert g.regime.tolist() == [x for x in ordre if x in set(g.regime)]
    assert (r.effectif_faible == (r.n < cfg["site"]["effectif_min"])).all()
    # seuls les articles d'avant la XVe législature (régime inconnu) manquent
    tot = donnees.lire_indices().groupby("dimension").n.sum()
    assert (r.groupby("dimension").n.sum() <= tot).all()


def _regimes(lignes):
    return pd.DataFrame(lignes, columns=["regime", "n", "indice", "ic_bas", "ic_haut"])


def test_compare_regimes():
    t = _regimes([("majorite_absolue", 500, -0.6, -0.65, -0.55),
                  ("majorite_relative", 300, -1.0, -1.1, -0.9),
                  ("sans_assemblee", 10, 0.5, -0.5, 1.5),
                  ("sans_majorite", 300, -0.58, -0.64, -0.52)])  # fmt: skip
    p = donnees.compare_regimes(t, 20)
    assert p.startswith("Sous la majorité absolue, l'indice vaut −0,60.")
    assert "Il est nettement plus bas sous la majorité relative (−1,00)." in p
    assert "Pas d'écart net dans l'Assemblée sans majorité (−0,58)." in p
    assert "Trop peu d'articles pendant la dissolution pour comparer." in p
    assert "plus haut" not in p


def test_fiches_gouvernements_a_jour():
    cfg = charger_config()
    attendu = donnees.fiches(cfg, donnees.lire_indices())
    md = (SITE / "exemples/_gouvernements.md").read_text(encoding="utf-8")
    assert md == attendu
    assert md.count("::: {.fiche-gouv}") == len(cfg["gouvernements"])
    assert "Aucun article touchant" in md  # Lecornu I
    page = (SITE / "gouvernements.qmd").read_text(encoding="utf-8")
    assert "{{< include exemples/_gouvernements.md >}}" in page
    assert page.count("Comment lire ce graphique") == 3 and page.count("**Source :**") == 3
    assert "une coïncidence n'est pas une cause" in page
    for f in ("palette.json", "boussole.csv", "frise.csv", "regimes.csv"):
        assert f'FileAttachment("donnees/{f}")' in page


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
