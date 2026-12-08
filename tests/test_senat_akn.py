"""Tests du parseur Akoma Ntoso du Sénat (src/collect/akn.py) sur des textes réels."""

from pathlib import Path

import pyarrow.parquet as pq

from src.collect import akn, senat_parse

FIX = Path(__file__).parent / "fixtures" / "senat"


def test_metadonnees_texte_adopte():
    texte, articles = akn.parser_fichier(FIX / "akn" / "tas24-124.akn.xml")
    assert texte["fichier"] == "tas24-124"
    assert texte["nature"] == "ppl"
    assert texte["nor"] == "ANAT2412421L"
    assert texte["signet_dossier"] == "ppl24-343"
    assert texte["date_presentation"] == "2024-10-15"
    assert texte["date_version"] == "2025-05-19"
    assert texte["evenement_version"] == "adoption"
    assert texte["auteurs"] == ["gabriel-attal"]
    assert len(texte["etapes"]) == 9
    assert texte["etapes"][0]["resultat"].startswith("déposé à l'Assemblée")
    assert texte["nb_articles"] == len(articles) == 16


def test_ordre_de_lecture_des_alineas_imbriques():
    """Le contenu d'un alinéa parent précède le texte cité de ses sous-alinéas."""
    _, articles = akn.parser_fichier(FIX / "akn" / "tas24-124.akn.xml")
    art1 = articles[0]
    assert art1["numero"] == "Article 1er"
    lignes = art1["texte"].split("\n")
    assert lignes[0] == "Le code pénal est ainsi modifié :"
    assert lignes[1].startswith("1° L’article 227-17 est ainsi modifié")
    assert lignes[2].startswith("a) Après le premier alinéa, il est inséré")
    assert lignes[3].startswith("« Lorsque cette soustraction")


def test_numero_non_repete():
    """« I. – » figure dans le num et au début du contenu : une seule fois dans le texte."""
    _, articles = akn.parser_fichier(FIX / "akn" / "tas24-124.akn.xml")
    assert articles[1]["texte"].startswith("I. – L’article 375-1 du code civil")
    assert "I. – I. –" not in articles[1]["texte"]


def test_articles_supprimes_et_ordre():
    texte, articles = akn.parser_fichier(FIX / "akn" / "tas26-025.akn.xml")
    assert texte["nor"] == "SENA0002553L"
    assert [a["ordre"] for a in articles] == list(range(1, len(articles) + 1))
    assert "1° (Supprimé)" in articles[0]["texte"]
    assert all(a["nor"] == "SENA0002553L" for a in articles)


def test_parser_akn_ecrit_deux_tables(tmp_path):
    n_textes, n_articles, erreurs = senat_parse.parser_akn(FIX / "akn", tmp_path)
    assert erreurs == []
    textes = pq.read_table(tmp_path / "textes.parquet").to_pylist()
    articles = pq.read_table(tmp_path / "articles.parquet")
    assert n_textes == len(textes) and n_articles == articles.num_rows
    assert {t["nor"] for t in textes} >= {"ANAT2412421L", "SENA0002553L"}


def test_fichier_mal_forme_signale_sans_arreter(tmp_path):
    dossier = tmp_path / "akn"
    dossier.mkdir()
    (dossier / "casse.akn.xml").write_text("<akomaNtoso><bill>", encoding="utf-8")
    (dossier / "tas26-025.akn.xml").write_bytes((FIX / "akn" / "tas26-025.akn.xml").read_bytes())
    n_textes, _, erreurs = senat_parse.parser_akn(dossier, tmp_path / "sortie")
    assert n_textes == 1
    assert len(erreurs) == 1 and erreurs[0].startswith("casse.akn.xml")


def test_lire_liste(tmp_path):
    liste = tmp_path / "adoptions.xml"
    liste.write_text(
        "<?xml version='1.0' encoding='UTF-8' ?><texts><text>"
        "<url>https://www.senat.fr/akomantoso/tas26-025.akn.xml</url>"
        "<lastModifiedDateTime>2026-11-12T15:45:42</lastModifiedDateTime></text></texts>",
        encoding="utf-8",
    )
    assert akn.lire_liste(liste) == [
        {
            "url": "https://www.senat.fr/akomantoso/tas26-025.akn.xml",
            "modifie_le": "2026-11-12T15:45:42",
        }
    ]
