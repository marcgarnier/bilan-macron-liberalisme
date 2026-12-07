"""Tests des parseurs AN sur des extraits fixes (tests/fixtures/an, Licence Ouverte 2.0)."""

import json
import shutil
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from src.collect import an_parse as p

FIXTURES = Path(__file__).parent / "fixtures" / "an"


def charger(leg: int, jeu: str, uid: str) -> tuple[str, dict]:
    for nom, obj in p.iter_json(FIXTURES / str(leg) / jeu):
        if nom.endswith(f"/{uid}.json"):
            return nom, obj
    raise KeyError(uid)


# --- utilitaires -----------------------------------------------------------------------


def test_val_et_liste_gerent_les_nils_xml():
    nil = {"@xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance", "@xsi:nil": "true"}
    assert p.val(nil) is None and p.val("x") == "x"
    assert p.liste(None) == [] and p.liste("a") == ["a"] and p.liste(["a", "b"]) == ["a", "b"]
    assert p.get({"a": {"b": nil}}, "a", "b", "c") is None


def test_html_en_texte():
    html = '<p style="x">I.&nbsp;&#x2013;&nbsp;Après&#160;le mot</p><p>« <b>deux</b> »</p>'
    assert p.html_en_texte(html) == "I. – Après le mot\n« deux »"
    assert p.html_en_texte("<p></p>") is None


# --- amendements -------------------------------------------------------------------------


def test_amendement_du_gouvernement():
    nom, obj = charger(17, "amendements", "AMANR5L17PO838901BTC2250P0D1N001083")
    a = p.parser_amendement(obj, nom)
    assert a["est_gouvernement"] and a["type_auteur"] == "Gouvernement"
    assert a["auteur_gouvernement_ref"] == "PO873634"
    assert a["auteur_acteur_ref"] is None and a["cosignataires"] == []
    assert a["dossier_ref"] == "DLR5L17N52985" and a["texte_ref"] == "PRJLANR5L17BTC2250"
    assert a["article_designation_courte"] == "APRÈS ART. 12 BIS A"
    assert a["article_additionnel"] is True
    assert a["etat_libelle"] == "Retiré" and a["sort"] is None
    assert a["dispositif"].startswith("L’article L. 1226-23 du code du travail")


def test_amendement_depute_adopte_avec_cosignataires():
    nom, obj = charger(17, "amendements", "AMANR5L17PO419865B1502P0D1N000012")
    a = p.parser_amendement(obj, nom)
    assert a["sort"] == "Adopté" and a["date_depot"] == "2026-03-27"
    assert a["auteur_groupe_ref"] == "PO845413" and len(a["cosignataires"]) == 70
    assert a["article_designation_courte"] == "ART. 3"
    assert a["discussion_commune"] == "37479"
    assert a["rattachement_incorrect"] is False


def test_amendement_range_dans_incorrect_data():
    nom, obj = charger(17, "amendements", "AMANR5L17PO838901B2526P0D1N000002")
    a = p.parser_amendement(obj, nom)
    assert a["rattachement_incorrect"] is True and a["dossier_ref"] is None
    assert a["etat_libelle"] == "Irrecevable 40"


def test_amendement_xve_legislature():
    nom, obj = charger(15, "amendements", "AMANR5L15PO757134B1088P0D1N000003")
    a = p.parser_amendement(obj, nom)
    assert a["legislature"] == 15 and a["date_depot"] == "2018-07-23"
    assert a["sort"] == "Non soutenu" and a["loi_reference_code"] == "ordo 2005-722"
    assert a["etat_libelle"] == "Discuté"


# --- dossiers, actes, textes ---------------------------------------------------------------


def test_dossier_projet_de_loi_promulgue():
    _, obj = charger(17, "dossiers", "DLR5L17N53600")
    d, actes = p.parser_dossier(obj)
    assert d["procedure_libelle"] == "Projet de loi ordinaire"
    assert d["texte_initial"] == "PRJLSNR5S479B0283"  # déposé d'abord au Sénat
    assert d["date_depot"] == "2026-01-19" and d["procedure_acceleree"] is True
    assert (d["code_loi"], d["date_promulgation"], d["date_jo"]) == (
        "2026-574",
        "2026-06-30",
        "2026-07-01",
    )
    assert d["nor"] == "MOMO2535016L"
    assert len(actes) == d["nb_actes"] == 25
    assert actes[0]["profondeur"] == 0 and actes[0]["parent_uid"] is None
    assert {a["dossier_uid"] for a in actes} == {"DLR5L17N53600"}


def test_document_projet_de_loi():
    _, obj = charger(17, "dossiers", "PRJLANR5L17B2609")
    t = p.parser_document(obj)
    assert t["type_code"] == "PRJL" and t["dossier_ref"] == "DLR5L17N53600"
    assert t["date_depot"] == "2026-03-31" and t["auteurs_organes"] == ["PO838901"]


# --- scrutins --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("leg", "uid", "attendu", "nb_groupes"),
    [
        (17, "VTANR5L17V5895", ("2026-03-30", "rejeté", 8, 21, 29), 12),
        (15, "VTANR5L15V1200", ("2018-10-05", "rejeté", 3, 21, 24), 8),
    ],
)
def test_scrutin(leg, uid, attendu, nb_groupes):
    _, obj = charger(leg, "scrutins", uid)
    s, groupes = p.parser_scrutin(obj)
    assert (s["date_scrutin"], s["sort_code"], s["pour"], s["contre"], s["votants"]) == attendu
    assert len(groupes) == nb_groupes
    assert sum(g["pour"] for g in groupes) == s["pour"]


# --- chaîne complète vers Parquet ------------------------------------------------------------


def test_parser_vers_parquet(tmp_path):
    resume = p.parser_vers(FIXTURES, tmp_path, [15, 16, 17])
    assert any(ligne.startswith("amendements") for ligne in resume)
    am = pd.read_parquet(tmp_path / "amendements.parquet")
    assert len(am) == 4 and am["est_gouvernement"].sum() == 1
    assert list(am.columns) == p.SCHEMAS["amendements"].names
    assert pd.read_parquet(tmp_path / "scrutins.parquet")["uid"].is_unique
    assert len(pd.read_parquet(tmp_path / "dossiers.parquet")) == 2
    assert len(pd.read_parquet(tmp_path / "textes.parquet")) == 2
    assert len(pd.read_parquet(tmp_path / "scrutins_groupes.parquet")) == 20


def test_doublon_entre_legislatures_garde_le_fichier_le_plus_recent(tmp_path):
    base = tmp_path / "src"
    for leg, titre in ((16, "ancien"), (17, "récent")):
        nom, obj = charger(17, "dossiers", "DLR5L17N53600")
        obj = json.loads(json.dumps(obj))
        obj["dossierParlementaire"]["titreDossier"]["titre"] = titre
        cible = base / str(leg) / "dossiers" / nom
        cible.parent.mkdir(parents=True)
        cible.write_text(json.dumps(obj), encoding="utf-8")
    p.parser_vers(base, tmp_path / "out", [16, 17])
    d = pd.read_parquet(tmp_path / "out" / "dossiers.parquet")
    actes = pd.read_parquet(tmp_path / "out" / "actes.parquet")
    assert d["titre"].tolist() == ["récent"] and d["fichier_legislature"].tolist() == [17]
    assert len(actes) == 25 and set(actes["fichier_legislature"]) == {17}


# --- échantillon d'un mois ---------------------------------------------------------------------


def test_extraire_echantillon_depuis_archives(tmp_path):
    brut = tmp_path / "raw"
    for jeu in ("amendements", "scrutins", "dossiers"):
        (brut / "17").mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(brut / "17" / f"{jeu}.zip", "w") as z:
            for leg in (15, 17):  # mélange de dates : 2018 (XVe) et 2026 (XVIIe)
                src = FIXTURES / str(leg) / jeu
                for f in src.rglob("*.json") if src.exists() else []:
                    z.write(f, f.relative_to(src).as_posix())
    dest = tmp_path / "sample"
    resume = p.extraire_echantillon({}, 17, "2026-03", brut=brut, dest=dest)
    assert len(list((dest / "amendements").rglob("*.json"))) == 3
    assert len(list((dest / "scrutins").rglob("*.json"))) == 1
    assert (dest / "dossiers" / "json" / "dossierParlementaire" / "DLR5L17N53600.json").exists()
    assert (dest / "dossiers" / "json" / "document" / "PRJLANR5L17B2609.json").exists()
    assert not (dest / "dossiers" / "json" / "dossierParlementaire" / "DLR5L15N36415.json").exists()
    assert any("amendements" in ligne for ligne in resume)
    shutil.rmtree(dest)
    with pytest.raises(ValueError):
        p.extraire_echantillon({}, 17, "mars 2026", brut=brut, dest=dest)


# --- miroir Tricoteuses (enveloppe retirée, pas de niveau dossier dans le chemin) ------------


def test_amendement_au_format_miroir(tmp_path):
    nom, obj = charger(17, "amendements", "AMANR5L17PO419865B1502P0D1N000012")
    officiel = p.parser_amendement(obj, nom)
    miroir = p.parser_amendement(
        obj["amendement"], "amendements_xvii_opendata/PIONANR5L17B1502/" + nom.rsplit("/", 1)[1]
    )
    assert miroir["dossier_ref"] is None
    assert {**miroir, "dossier_ref": officiel["dossier_ref"]} == officiel


def test_parser_vers_retrouve_le_dossier_par_le_texte(tmp_path):
    base = tmp_path / "src"
    shutil.copytree(FIXTURES / "17" / "dossiers", base / "17" / "dossiers")
    nom, obj = charger(17, "amendements", "AMANR5L17PO838901BTC2250P0D1N001083")
    # Le texte amendé doit figurer dans les documents pour que le dossier soit retrouvé.
    doc = {"document": {"uid": "PRJLANR5L17BTC2250", "dossierRef": "DLR5L17N52985"}}
    (base / "17" / "dossiers" / "json" / "document" / "PRJLANR5L17BTC2250.json").write_text(
        json.dumps(doc), encoding="utf-8"
    )
    cible = base / "17" / "amendements" / "amendements_xvii_opendata" / "PRJLANR5L17BTC2250"
    cible.mkdir(parents=True)
    (cible / "AMANR5L17PO838901BTC2250P0D1N001083.json").write_text(
        json.dumps(obj["amendement"]), encoding="utf-8"
    )
    p.parser_vers(base, tmp_path / "out", [17])
    am = pd.read_parquet(tmp_path / "out" / "amendements.parquet")
    assert am["dossier_ref"].tolist() == ["DLR5L17N52985"]
