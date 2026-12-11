"""Explorateur des textes et jeu « À vous de coder » (session 24, DECISIONS D-052)."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.normalize.commun import RACINE, charger_config
from src.site import explorateur as ex
from src.site.donnees import DIMENSIONS

SITE = RACINE / "site"
CORPUS = SITE / "corpus"
P_JEU = {"par_sens": 2, "longueur_min": 10, "longueur_max": 200}


def _art(**k) -> dict:
    """Un article codé fictif : économique −1, intensité 1, éligible au jeu par défaut."""
    a = {"id": "a", "texte_id": "T1", "texte_titre": "LOI n° 2020-1 du 1er janvier 2020 (1)",
         "type_texte": "loi", "date": "2020-01-01", "gouvernement": "Philippe II",
         "adopte": True, "pertinent": True, "confiance": 3, "masque": False,
         "extrait_trouve": True, "numero_article": "1", "ordre": 1,
         "texte": "Un texte d'article assez long pour le jeu.", "lien": "https://x/a",
         "extrait_cite": "extrait", "justification": "pourquoi", "motif": None,
         "contrainte_externe": "aucune", "temporalite": "permanente",
         "dir_economique": -1.0, "int_economique": 1, "dir_libertes_publiques": np.nan,
         "int_libertes_publiques": 0, "dir_societale": np.nan, "int_societale": 0}  # fmt: skip
    a.update(k)
    return a


def test_titre_et_nom_de_fichier():
    titre = ex.titre_court("LOI n° 2020-1  du 1er janvier 2020 (1)")
    assert titre == "LOI n° 2020-1 du 1er janvier 2020"
    assert ex.nom_fichier("pjl18-369") == "pjl18-369.json"
    assert ex.nom_fichier("a:b/c") == "a_b_c.json"


def test_masque_leve_apres_le_retest(monkeypatch):
    meta = pd.DataFrame({"id": ["x", "y"]})
    monkeypatch.setattr(ex, "exclus", lambda cfg, m: pd.Series([True, False], index=m.index))
    cfg = {"site": {"explorateur": {"retest_fait": False}}}
    assert ex.masque(cfg, meta).tolist() == [True, False]
    cfg["site"]["explorateur"]["retest_fait"] = True
    assert ex.masque(cfg, meta).tolist() == [False, False]


def test_textes_masques_sans_aucun_code():
    c = pd.DataFrame([
        _art(id="a1"),
        _art(id="a2", ordre=2, numero_article="2", dir_economique=1.0, int_economique=2,
             dir_societale=0.0, int_societale=1, temporalite="experimentation"),
        _art(id="a3", ordre=3, numero_article="3", pertinent=False, motif="coordination",
             dir_economique=np.nan, int_economique=0),
        _art(id="b1", texte_id="T2", masque=False),
        _art(id="b2", texte_id="T2", masque=True, ordre=2),
        _art(id="c1", texte_id="pjl-1", type_texte="projet_de_loi", adopte=False),
    ])  # fmt: skip
    liste, fichiers = ex.textes(c)
    par_id = {t["id"]: t for t in liste}
    t1 = par_id["T1"]
    assert t1["titre"] == "LOI n° 2020-1 du 1er janvier 2020" and not t1["masque"]
    assert t1["u"] == "https://x/a"  # pas un texte du JO : lien du premier article
    assert t1["n"] == 3 and t1["np"] == 2
    assert t1["d"] == {"economique": [1, 1, 0], "libertes_publiques": [0, 0, 0],
                       "societale": [0, 0, 1]}  # fmt: skip
    arts = fichiers[t1["f"]]
    assert [a["n"] for a in arts] == ["1", "2", "3"]
    assert arts[1]["d"] == [[1, 2], [None, 0], [0, 1]] and arts[1]["t"] == "experimentation"
    assert arts[2]["m"] == "coordination" and not arts[2]["p"]
    # un seul article masqué suffit à masquer tout le texte, sans décompte ni fichier
    t2 = par_id["T2"]
    assert t2["masque"] and "d" not in t2 and "f" not in t2
    assert ex.nom_fichier("T2") not in fichiers
    assert par_id["pjl-1"]["type"] == "projet" and par_id["pjl-1"]["u"] == "https://x/a"


def test_lien_legifrance_du_texte():
    liste, _ = ex.textes(pd.DataFrame([_art(texte_id="JORFTEXT000000000001")]))
    assert liste[0]["u"] == "https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000000000001"


def test_paquet_du_jeu_equilibre():
    lignes = []
    for i in range(5):  # économique : 5 non libéraux, 3 libéraux
        lignes.append(_art(id=f"n{i}", texte_id=f"N{i}"))
    for i in range(3):
        lignes.append(_art(id=f"l{i}", texte_id=f"L{i}", dir_economique=1.0))
    lignes += [
        _art(id="masque", texte_id="M", dir_economique=1.0, masque=True),
        _art(id="deux_dims", texte_id="D", dir_economique=1.0, dir_societale=1.0),
        _art(id="zero", texte_id="Z", dir_economique=0.0),
        _art(id="conf2", texte_id="C", dir_economique=1.0, confiance=2),
        _art(id="long", texte_id="G", dir_economique=1.0, texte="x" * 500),
        _art(id="sans_extrait", texte_id="E", dir_economique=1.0, extrait_trouve=False),
        _art(id="non_adopte", texte_id="A", dir_economique=1.0, adopte=False),
        _art(id="meme_texte", texte_id="L0", dir_economique=1.0),
        _art(id="soc_seul", texte_id="S", dir_economique=np.nan, dir_societale=1.0,
             int_societale=2),
    ]  # fmt: skip
    c = pd.DataFrame(lignes)
    paquet = ex.tirer_jeu(c, P_JEU, 1)
    exclus = {"masque", "deux_dims", "zero", "conf2", "long", "sans_extrait", "non_adopte"}
    assert not exclus & set(paquet.id)
    n = Counter(zip(paquet.dim, paquet.sens, strict=True))
    assert n == {("economique", -1): 2, ("economique", 1): 2}
    assert paquet.texte_id.is_unique
    # sociétale : un seul sens disponible, donc aucune mesure (autant dans chaque sens)
    assert "societale" not in set(paquet.dim)
    assert ex.tirer_jeu(c, P_JEU, 1).id.tolist() == paquet.id.tolist()  # graine fixe
    m = ex.mesure_jeu(next(paquet.itertuples()))
    assert m["regle"] and m["intensite"] and m["s"] in (-1, 1) and m["dim"] == "economique"


# --- fichiers versionnés ---------------------------------------------------------------------


@pytest.fixture(scope="module")
def corpus():
    return json.loads((CORPUS / "textes.json").read_text(encoding="utf-8"))


def _ids_validation(cfg) -> set[str]:
    ids = set(cfg["codage"]["pilote"]["exclure_ids"])
    for f in (RACINE / cfg["validation"]["dossier"]).glob("*_ids.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        ids |= set(d.get("ids") or [x["id"] for x in d.get("items", [])])
    return ids


def _cle(ident: str) -> str:
    """« jorf:JORFARTI… » → « JORFARTI… », tel qu'il figure dans les liens."""
    return ident.split(":", 1)[-1]


def test_corpus_coherent(corpus):
    cfg = charger_config()
    assert corpus["retest_fait"] == cfg["site"]["explorateur"]["retest_fait"]
    fichiers = {p.name for p in (CORPUS / "textes").glob("*.json")}
    attendus = {t["f"] for t in corpus["textes"] if not t["masque"]}
    assert fichiers == attendus
    for t in corpus["textes"]:
        if t["masque"]:
            assert set(t) == {"id", "titre", "type", "date", "gouv", "adopte", "n", "np", "u",
                              "masque"}  # fmt: skip
        assert t["type"] in ("loi", "ordonnance", "projet")
    assert set(corpus["regles"]) == {f"{d}:{s}" for d in DIMENSIONS for s in (-1, 1)}


def test_aucun_article_de_validation_montre_avant_le_retest(corpus):
    """Avant le retest, aucun article du pilote, de l'ancrage ou d'un échantillon de
    validation n'apparaît dans les fichiers de textes ni dans le jeu (CLAUDE.md)."""
    cfg = charger_config()
    if cfg["site"]["explorateur"]["retest_fait"]:
        pytest.skip("retest fait : les textes de validation sont rouverts")
    cles = {_cle(i) for i in _ids_validation(cfg)}
    liens = set()
    for p in (CORPUS / "textes").glob("*.json"):
        liens |= {_cle(a["u"].rsplit("/", 1)[-1]) for a in json.loads(p.read_text("utf-8"))}
    jeu = json.loads((CORPUS / "jeu.json").read_text(encoding="utf-8"))
    assert not cles & liens
    assert not cles & {_cle(m["id"]) for m in jeu}


def test_jeu_versionne_equilibre(corpus):
    jeu = json.loads((CORPUS / "jeu.json").read_text(encoding="utf-8"))
    p = charger_config()["site"]["jeu"]
    assert jeu
    n = Counter((m["dim"], m["s"]) for m in jeu)
    for d in DIMENSIONS:
        assert n[(d, -1)] == n[(d, 1)] <= p["par_sens"]
    titres_ouverts = {t["titre"] for t in corpus["textes"] if not t["masque"]}
    for m in jeu:
        assert m["titre"] in titres_ouverts
        assert p["longueur_min"] <= len(m["texte"]) and m["x"] and m["j"] and m["regle"]


@pytest.mark.parametrize("script", ["commun.js", "explorateur.js", "jeu.js"])
def test_scripts_sans_html_injecte(script):
    """Les textes de l'IA et des lois sont insérés comme texte, jamais comme HTML."""
    js = (SITE / "js" / script).read_text(encoding="utf-8")
    assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write", js)


def test_pages_chargent_leurs_scripts():
    quarto = (SITE / "_quarto.yml").read_text(encoding="utf-8")
    for motif in ("corpus/*.json", "corpus/textes/*.json", "js/*.js"):
        assert motif in quarto
    for page, conteneur in (("explorateur.qmd", "explorateur"), ("jeu.qmd", "jeu")):
        texte = (SITE / page).read_text(encoding="utf-8")
        assert f'id="{conteneur}"' in texte
        assert texte.index('src="js/commun.js"') < texte.index(f'src="js/{conteneur}.js"')
        assert "construction" not in texte  # plus une page en construction


def test_corpus_dans_le_depot():
    """Les fichiers du corpus sont versionnés (la CI ne peut pas les produire) : ils ne sont
    pas sous un dossier ignoré par Git."""
    ignore = (RACINE / ".gitignore").read_text(encoding="utf-8")
    assert "site/corpus" not in ignore
    assert Path(CORPUS / "jeu.json").exists()
