"""Outils de validation humaine (session 07), sur données entièrement factices.

Aucune réponse réelle du LLM : les « réponses » sont générées ici et portent une justification
repérable (`JUSTIF-SECRETE`) pour vérifier qu'elles ne fuient jamais dans un classeur à coder.
"""

from __future__ import annotations

import json
import zipfile
from copy import deepcopy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook

from src.coding.codebook import DIMENSIONS, erreurs_schema
from src.normalize.commun import charger_config
from src.validation import dsl
from src.validation import metriques as mq
from src.validation.commun import CLES_CODEUR, COLONNES_TEXTE, empreinte
from src.validation.export_validation import allouer, allouer_plafonne, chemins, exporter
from src.validation.score_validation import retest, score

SECRET = "JUSTIF-SECRETE"
GOUVERNEMENTS = ["Philippe II", "Castex", "Borne", "Attal"]
N_FIXES = len(COLONNES_TEXTE)


# --- données factices -----------------------------------------------------------------------


def _dispositions(n_par_type: int = 60) -> pd.DataFrame:
    rng = np.random.default_rng(1)
    lignes = []
    types = [
        ("article", "loi", "finale", "jorf", 1, "LOI n° 2018-515 du 27 juin 2018 pour un pacte"),
        ("article", "projet_de_loi", "initiale", "senat", 1, "Projet de loi relatif à l'eau"),
        ("article", "ordonnance", "finale", "jorf", 1, "Ordonnance n° 2017-1387 du 22 septembre "
         "2017 relative au travail"),
        ("article", "decret", "finale", "jorf", 1, "Décret n° 2020-1 du 2 janvier 2020 relatif"),
        ("amendement", "amendement", "amendement", "an", 2, "Projet de loi de finances"),
    ]  # fmt: skip
    for td, tt, ver, src, couche, titre in types:
        for k in range(n_par_type):
            i = len(lignes)
            leg = [15, 16, 17][k % 3]
            texte = f"Article {k}. Le code est ainsi modifié : disposition factice n° {i}."
            if i == 3:
                texte = "x" * 70_000  # texte long : feuille « Textes longs »
            lignes.append(
                {
                    "id": f"d{i:04d}", "source": src, "type_disposition": td, "type_texte": tt,
                    "version": ver, "couche": couche, "date": f"20{18 + k % 5}-01-01",
                    "gouvernement": GOUVERNEMENTS[k % 4], "legislature": leg,
                    "initiative": "gouvernement" if k % 2 else "parlementaire",
                    "exclusion": "coordination" if k % 17 == 5 else None,
                    "texte_id": "ANCRE" if (tt == "loi" and k < 3) else f"T{i // 10}",
                    "alea": rng.random() * 0.02, "texte_titre": titre, "numero_article": str(k),
                    "article_vise": "Article 2" if td == "amendement" else None,
                    "texte": texte,
                    "expose": "Exposé : précision." if td == "amendement" else None,
                }
            )  # fmt: skip
    return pd.DataFrame(lignes)


def _reponse(i: str, rng) -> dict:
    pert = rng.random() > 0.15
    dims = {}
    for d in DIMENSIONS:
        dirn = rng.choice([1, 0, -1, "NC"]) if pert else "NC"
        dirn = dirn if dirn == "NC" else int(dirn)
        dims[d] = {"direction": dirn, "intensite": int(rng.integers(1, 4)) if dirn in (1, -1)
                   else 0}  # fmt: skip
    if pert and all(v["direction"] == "NC" for v in dims.values()):
        dims["economique"] = {"direction": 0, "intensite": 0}  # cohérence v0.2 (D-025)
    return {
        "id": i, "extrait_cite": "disposition factice", "justification": f"{SECRET} {i}",
        "pertinent": bool(pert), "motif_non_pertinent": None if pert else "coordination",
        "dimensions": dims, "saillance": int(rng.integers(1, 4)),
        "instrument": ["autorite"] if pert else [], "contrainte_externe": "aucune",
        "domaine_conteste": "aucun", "temporalite": "permanente",
        "confiance": int(rng.integers(1, 4)),
    }  # fmt: skip


def _resultats(chemin: Path, ids: list[str], graine: int = 7) -> Path:
    rng = np.random.default_rng(graine)
    with open(chemin, "w", encoding="utf-8") as f:
        for i in ids:
            r = _reponse(i, rng)
            assert erreurs_schema(r) == []
            f.write(json.dumps({"id": i, "valide": True, "reponse": r}) + "\n")
    return chemin


@pytest.fixture
def env(tmp_path):
    cfg = deepcopy(charger_config())
    cfg["normalisation"]["sortie"] = "data/processed/dispositions.parquet"
    cfg["codage"]["ancrage"] = {"textes": ["ANCRE"], "articles": []}
    cfg["codage"]["pilote"]["exclure_ids"] = []
    v = cfg["validation"]
    v["dossier"] = str(tmp_path / "validation")
    v["journaux"] = str(tmp_path / "logs")
    v["tailles"] = {"mise_au_point": 40, "test": 60, "retest": 12}
    v["parts_types"] = {"loi": 0.25, "projet_initial": 0.25, "ordonnance": 0.2, "decret": 0.2,
                        "amendement": 0.1}  # fmt: skip
    v["bootstrap"]["repetitions"] = 200
    (tmp_path / "data/processed").mkdir(parents=True)
    disp = _dispositions()
    disp.to_parquet(tmp_path / cfg["normalisation"]["sortie"], index=False)
    (tmp_path / "validation").mkdir()
    pilote = {"ids": ["d0010", "d0070"]}
    (tmp_path / "validation/pilote_ids.json").write_text(json.dumps(pilote), encoding="utf-8")
    res = _resultats(tmp_path / "resultats.jsonl", disp.id.tolist())
    return {"cfg": cfg, "dir": tmp_path, "disp": disp, "res": res}


def _cle(env, nom):
    return pd.read_parquet(chemins(env["cfg"], env["dir"], nom)["cle"])


def _llm(env) -> dict[str, dict]:
    out = {}
    for ligne in env["res"].read_text(encoding="utf-8").splitlines():
        e = json.loads(ligne)
        out[e["id"]] = e["reponse"]
    return out


def remplir(source: Path, cible: Path, codes: dict[str, dict]) -> None:
    """Simule le chercheur : écrit ses codes dans les colonnes jaunes et enregistre."""
    wb = load_workbook(source)
    ws = wb["Codage"]
    for row in ws.iter_rows(min_row=2):
        c = codes[row[0].value]
        for j, cle in enumerate(CLES_CODEUR):
            row[N_FIXES + j].value = c.get(cle)
    wb.save(cible)


def codes_depuis_llm(r: dict) -> dict:
    """Codes humains identiques aux réponses factices du LLM (accord parfait)."""
    c = {"pertinent": "oui" if r["pertinent"] else "non", "saillance": r["saillance"],
         "confiance": 2}  # fmt: skip
    for d in DIMENSIONS:
        dirn = r["dimensions"][d]["direction"]
        c[f"dir_{d}"] = {1: "+1", -1: "-1", 0: "0"}.get(dirn, "NC")
        c[f"int_{d}"] = r["dimensions"][d]["intensite"]
    if not r["pertinent"]:
        for d in DIMENSIONS:
            c[f"dir_{d}"] = c[f"int_{d}"] = None
        c["saillance"] = None
    return c


# --- allocation ------------------------------------------------------------------------------


def test_allouer_plus_forts_restes():
    assert allouer({"a": 1, "b": 1, "c": 1}, 10) == {"a": 4, "b": 3, "c": 3}
    assert sum(allouer({"a": 5, "b": 3, "c": 0}, 7).values()) == 7
    assert allouer_plafonne({"a": 0.5, "b": 0.5}, {"a": 2, "b": 50}, 10) == {"a": 2, "b": 8}


# --- export ----------------------------------------------------------------------------------


def test_export_aveugle_et_stratifie(env):
    c = exporter(env["cfg"], env["dir"], "mise_au_point", resultats=env["res"])
    cle = _cle(env, "mise_au_point")
    assert len(cle) == 40 and cle["item"].is_unique and cle.id.is_unique
    # exclusions : pilote, textes d'ancrage, dispositions exclues de la normalisation
    disp = env["disp"].set_index("id")
    assert not set(cle.id) & {"d0010", "d0070"}
    assert not disp.loc[cle.id, "texte_id"].eq("ANCRE").any()
    assert disp.loc[cle.id, "exclusion"].isna().all()
    assert set(cle.type) == {"loi", "projet_initial", "ordonnance", "decret", "amendement"}
    assert cle.dimension_predite.ne("inconnue").all()
    # ordre aléatoire (identifiants opaques, pas l'ordre des dispositions)
    assert cle.id.tolist() != sorted(cle.id)

    wb = load_workbook(c["xlsx"])
    assert wb.sheetnames[:3] == ["Codage", "Règles", "Mode d'emploi"]
    assert "Textes longs" in wb.sheetnames or "d0003" not in set(cle.id)
    assert all(ws.sheet_state == "visible" for ws in wb.worksheets)
    ws = wb["Codage"]
    assert not any(d.hidden for d in ws.column_dimensions.values())
    assert ws.protection.sheet and ws.freeze_panes == "B2"
    assert len(ws.data_validations.dataValidation) == sum(1 for k in CLES_CODEUR
                                                          if k != "commentaire")  # fmt: skip
    assert ws.cell(2, 5).protection.locked and not ws.cell(2, N_FIXES + 1).protection.locked
    # aucune réponse du LLM, ni métadonnée masquée, dans tout le classeur (XML brut compris)
    with zipfile.ZipFile(c["xlsx"]) as z:
        brut = "".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist())
    for interdit in (SECRET, "dimension_predite", "inconnue", *GOUVERNEMENTS):
        assert interdit not in brut, interdit
    codage = " ".join(str(x) for row in ws.iter_rows(values_only=True) for x in row if x)
    for interdit in ("2018-515", "27 juin 2018", "2017-1387", "L15", "parlementaire", "jorf"):
        assert interdit not in codage, interdit
    assert not any(str(x).startswith("d0") for x in next(ws.iter_cols(1, 1, values_only=True)))
    # identifiants versionnés : pas de strate ni de réponse du LLM
    ids = json.loads(c["ids"].read_text(encoding="utf-8"))
    assert ids["graine"] == env["cfg"]["validation"]["graines"]["mise_au_point"]
    assert set(ids["items"][0]) == {"item", "id", "empreinte"}


def test_export_reproductible_et_test_disjoint(env):
    exporter(env["cfg"], env["dir"], "mise_au_point")
    a = _cle(env, "mise_au_point")
    with pytest.raises(FileExistsError):
        exporter(env["cfg"], env["dir"], "mise_au_point")
    exporter(env["cfg"], env["dir"], "mise_au_point", ecraser=True)
    assert _cle(env, "mise_au_point").equals(a)
    exporter(env["cfg"], env["dir"], "test")
    assert not set(_cle(env, "test").id) & set(a.id)


def test_second_tour_disjoint_et_test_exclut_les_deux(env):
    exporter(env["cfg"], env["dir"], "mise_au_point")
    env["cfg"]["validation"]["graines"]["mise_au_point_2"] = 99
    c = exporter(env["cfg"], env["dir"], "mise_au_point", nom="mise_au_point_2")
    a, b = _cle(env, "mise_au_point"), _cle(env, "mise_au_point_2")
    assert not set(a.id) & set(b.id)
    assert json.loads(c["ids"].read_text(encoding="utf-8"))["graine"] == 99
    env["cfg"]["validation"]["tailles"]["test"] = 20
    exporter(env["cfg"], env["dir"], "test")
    assert not set(_cle(env, "test").id) & (set(a.id) | set(b.id))


def test_fiche_reflexe_dans_le_mode_d_emploi(env):
    c = exporter(env["cfg"], env["dir"], "mise_au_point")
    ws = load_workbook(c["xlsx"])["Mode d'emploi"]
    texte = " ".join(str(r[0]) for r in ws.iter_rows(values_only=True) if r[0])
    for attendu in ("Fiche réflexe", "Étape 1 — Pertinence", "Liste fermée", "mineurs",
                    "saillance 1"):  # fmt: skip
        assert attendu in texte, attendu


def test_texte_long_reconstitue(env):
    env["cfg"]["validation"]["parts_types"] = {"loi": 1, "projet_initial": 0, "ordonnance": 0,
                                               "decret": 0, "amendement": 0}  # fmt: skip
    env["cfg"]["validation"]["tailles"]["mise_au_point"] = 50
    exporter(env["cfg"], env["dir"], "mise_au_point")
    cle = _cle(env, "mise_au_point")
    assert "d0003" in set(cle.id)
    from src.validation.score_validation import lire_rendu

    rendu, pb = lire_rendu(chemins(env["cfg"], env["dir"], "mise_au_point")["xlsx"])
    r = rendu.set_index("item").loc[cle.set_index("id").loc["d0003", "item"]]
    assert pb == [] and len(r.texte) == 70_000
    assert empreinte(r.texte, r.contexte) == cle.set_index("id").loc["d0003", "empreinte"]


# --- scores ----------------------------------------------------------------------------------


def test_score_bout_en_bout(env):
    c = exporter(env["cfg"], env["dir"], "mise_au_point", resultats=env["res"])
    cle = _cle(env, "mise_au_point")
    llm = _llm(env)
    codes = {r["item"]: codes_depuis_llm(llm[r.id]) for _, r in cle.iterrows()}
    rendu = env["dir"] / "rendu_parfait.xlsx"
    remplir(c["xlsx"], rendu, codes)
    dossier = score(env["cfg"], env["dir"], "mise_au_point", rendu, env["res"])
    texte = (dossier / "rapport.md").read_text(encoding="utf-8")
    assert "codeur unique" in texte
    assert (dossier / "alpha.png").exists() and (dossier / "accord_gouvernements.png").exists()
    arb = Path(env["cfg"]["validation"]["dossier"]) / "arbitrage_mise_au_point.xlsx"
    assert load_workbook(arb)["Arbitrage"].max_row == 1  # accord parfait : rien à arbitrer
    assert "| dir_economique | nominal | 40 | 1.000 | 1.000 | 1.000 |" in texte

    # désaccords volontaires : une erreur grave et une erreur mineure
    items = cle["item"].tolist()
    pertinents = [i for i in items if codes[i]["pertinent"] == "oui"]
    g, m = pertinents[0], pertinents[1]
    codes[g] = {**codes[g], "dir_economique": "-1" if llm[cle.set_index("item").loc[g, "id"]]
                ["dimensions"]["economique"]["direction"] == 1 else "+1",
                "int_economique": 2}  # fmt: skip
    codes[m] = {**codes[m], "dir_societale": "0", "int_societale": 0}
    rendu2 = env["dir"] / "rendu_desaccords.xlsx"
    remplir(c["xlsx"], rendu2, codes)
    arb.unlink()
    dossier = score(env["cfg"], env["dir"], "mise_au_point", rendu2, env["res"])
    texte = (dossier / "rapport.md").read_text(encoding="utf-8")
    assert "Erreurs graves (+1 contre −1) : " in texte
    ws = load_workbook(arb)["Arbitrage"]
    assert ws.max_row - 1 >= 1 and SECRET in str([c.value for c in ws[2]])
    # l'arbitrage existant n'est jamais écrasé
    ws.cell(2, ws.max_column).value = "mon arbitrage"
    ws.parent.save(arb)
    score(env["cfg"], env["dir"], "mise_au_point", rendu2, env["res"])
    assert load_workbook(arb)["Arbitrage"].cell(2, ws.max_column).value == "mon arbitrage"
    # rapport annexe (autre modèle) : dossier à part, rapport principal et arbitrage intacts
    avant = (dossier / "rapport.md").read_text(encoding="utf-8")
    annexe = score(env["cfg"], env["dir"], "mise_au_point", rendu, env["res"], etiquette="sonnet")
    assert annexe.name == "mise_au_point_sonnet" and (annexe / "rapport.md").exists()
    assert (dossier / "rapport.md").read_text(encoding="utf-8") == avant
    assert load_workbook(arb)["Arbitrage"].cell(2, ws.max_column).value == "mon arbitrage"
    assert not (arb.parent / "arbitrage_mise_au_point_sonnet.xlsx").exists()


def test_fichier_rendu_avec_erreurs(env, capsys):
    c = exporter(env["cfg"], env["dir"], "mise_au_point", resultats=env["res"])
    cle = _cle(env, "mise_au_point")
    llm = _llm(env)
    codes = {r["item"]: codes_depuis_llm(llm[r.id]) for _, r in cle.iterrows()}
    i1, i2, i3 = cle["item"].iloc[:3]
    codes[i1]["confiance"] = None  # cellule vide
    codes[i2]["saillance"] = 7  # valeur interdite
    rendu = env["dir"] / "rendu_erreurs.xlsx"
    remplir(c["xlsx"], rendu, codes)
    wb = load_workbook(rendu)
    ws = wb["Codage"]
    for row in ws.iter_rows(min_row=2):
        if row[0].value == i3:
            row[4].value = row[4].value + " (modifié)"  # texte modifié
    wb.save(rendu)
    with pytest.raises(SystemExit) as e:
        score(env["cfg"], env["dir"], "mise_au_point", rendu, env["res"])
    assert e.value.code == 2
    pb = pd.read_csv(Path(env["cfg"]["validation"]["journaux"])
                     / "validation_mise_au_point_problemes.csv")  # fmt: skip
    vus = set(zip(pb["item"], pb.probleme.str.split(" ").str[0], strict=True))
    assert (i1, "cellule") in vus and (i2, "valeur") in vus and (i3, "texte") in vus
    assert "aucun calcul" in capsys.readouterr().out
    assert not (Path(env["cfg"]["validation"]["dossier"]) / "arbitrage_mise_au_point.xlsx").exists()


def test_retest_intra_codeur(env):
    ct = exporter(env["cfg"], env["dir"], "test")
    cr = exporter(env["cfg"], env["dir"], "retest")
    cle_t, cle_r = _cle(env, "test"), _cle(env, "retest")
    assert len(cle_r) == 12 and set(cle_r.id) <= set(cle_t.id)
    assert cle_r["item"].str.startswith("R-").all()
    assert "pas_avant" in json.loads(cr["ids"].read_text(encoding="utf-8"))
    llm = _llm(env)
    ct_codes = {r["item"]: codes_depuis_llm(llm[r.id]) for _, r in cle_t.iterrows()}
    cr_codes = {r["item"]: codes_depuis_llm(llm[r.id]) for _, r in cle_r.iterrows()}
    remplir(ct["xlsx"], ct["xlsx"], ct_codes)
    remplir(cr["xlsx"], cr["xlsx"], cr_codes)
    dossier = retest(env["cfg"], env["dir"], ct["xlsx"], cr["xlsx"])
    texte = (dossier / "rapport.md").read_text(encoding="utf-8")
    assert "12 dispositions codées deux fois" in texte and "Attention" in texte


def test_audit_divergences(env):
    # second passage : identique au premier sauf pour 5 dispositions
    lignes = env["res"].read_text(encoding="utf-8").splitlines()
    autres = _resultats(env["dir"] / "autres.jsonl", env["disp"].id.tolist(), graine=8)
    autres = autres.read_text(encoding="utf-8").splitlines()
    changees = [k for k in range(len(lignes)) if json.loads(lignes[k]) != json.loads(autres[k])]
    for k in changees[:5]:
        lignes[k] = autres[k]
    r2 = env["dir"] / "passage2.jsonl"
    r2.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    exporter(env["cfg"], env["dir"], "audit", resultats=env["res"], resultats2=r2)
    cle = _cle(env, "audit")
    assert {"aleatoire", "divergence"} <= set(cle.origine)
    assert cle.loc[cle.origine.eq("divergence"), "pi"].eq(1).all()
    assert cle.loc[cle.origine.eq("aleatoire"), "pi"].between(0, 0.1).all()
    assert cle["item"].str.startswith("A-").all()


# --- mesures ---------------------------------------------------------------------------------

# Exemple de Krippendorff (2011, « Computing Krippendorff's alpha-reliability ») : 4 codeurs,
# 12 unités, valeurs manquantes. Valeurs publiées : nominal 0,743 ; ordinal 0,815 ;
# intervalle 0,849.
N = None
KRIPP = [
    [1, 2, 3, 3, 2, 1, 4, 1, 2, N, N, N],
    [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, N, 3],
    [N, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, N],
    [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, N],
]


@pytest.mark.parametrize(
    ("niveau", "attendu"), [("nominal", 0.743), ("ordinal", 0.815), ("intervalle", 0.849)]
)
def test_alpha_krippendorff_exemple_publie(niveau, attendu):
    assert mq.alpha_krippendorff(KRIPP, niveau) == pytest.approx(attendu, abs=5e-4)


def test_kappa_confusion_precision():
    assert mq.kappa_pondere([0, 1], [1, 0], [0, 1], None) == pytest.approx(-1)
    assert mq.kappa_pondere([0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3]) == pytest.approx(1)
    a, b = [0, 0, 1, 2, 3], [0, 1, 1, 2, 2]
    assert mq.kappa_pondere(a, b, [0, 1, 2, 3], "quadratique") > mq.kappa_pondere(
        a, b, [0, 1, 2, 3], None
    )
    c = mq.confusion(["+1", "-1", "0"], ["+1", "+1", "0"], ["+1", "0", "-1", "NC"])
    assert c.loc["-1", "+1"] == 1 and c.to_numpy().sum() == 3
    pr = mq.precision_rappel(c)
    assert pr.loc["+1", "precision"] == 0.5 and pr.loc["+1", "rappel"] == 1


# --- DSL -------------------------------------------------------------------------------------


def test_dsl_corrige_un_biais_correle():
    """Erreurs du LLM corrélées à X : l'estimation naïve est biaisée, DSL ne l'est pas et
    son IC à 95 % couvre la vraie pente dans environ 95 % des simulations."""
    rng = np.random.default_rng(2023)
    vraie, couvert, naives, corrigees = 0.5, 0, [], []
    reps, n, pi = 300, 2000, 0.1
    for _ in range(reps):
        x = rng.integers(0, 2, n)
        y = vraie * x + rng.normal(0, 1, n)
        y_llm = y + 0.3 * x + rng.normal(0, 0.5, n)  # erreur systématique liée à X
        r = rng.random(n) < pi
        y_h = np.where(r, y, np.nan)
        est = dsl.dsl_regression(x, y_llm, y_h, r, pi)
        lo, hi = est.ic[1]
        couvert += lo <= vraie <= hi
        corrigees.append(est.coef[1])
        naives.append(np.polyfit(x, y_llm, 1)[0])
    assert abs(np.mean(naives) - vraie) > 0.25
    assert abs(np.mean(corrigees) - vraie) < 0.02
    assert 0.92 <= couvert / reps <= 0.98


def test_dsl_moyenne_et_garde_fous():
    y_llm = np.array([1.0, 1.0, 0.0, 0.0])
    y_h = np.array([0.0, np.nan, 0.0, np.nan])
    r = np.array([True, False, True, False])
    yt = dsl.pseudo_resultats(y_llm, y_h, r, 0.5)
    assert yt.tolist() == [-1.0, 1.0, 0.0, 0.0]
    assert dsl.dsl_moyenne(y_llm, y_h, r, 0.5).coef[0] == 0
    with pytest.raises(ValueError):
        dsl.pseudo_resultats(y_llm, y_h, r, 0.0)
