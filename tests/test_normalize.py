"""Tests de la normalisation (src/normalize) : périodes, exclusions, dédoublonnage, couches.

Données synthétiques uniquement (la CI n'a pas accès à data/).
"""

import pandas as pd
import pytest

from src.normalize import dispositions as D
from src.normalize import exclusions as ex
from src.normalize.commun import (
    Periodes,
    alea,
    charger_config,
    colonne_jour,
    normaliser_texte,
    sort_an,
    sort_senat,
)


@pytest.fixture(scope="module")
def per():
    return Periodes(charger_config())


# --- Périodes -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "d, gouv, regime, leg",
    [
        ("2017-05-14", None, None, 14),  # gouvernement Cazeneuve, hors liste
        ("2017-05-15", "Philippe I", None, 14),
        ("2017-06-21", "Philippe II", "majorite_absolue", 15),  # borne : début du suivant
        ("2020-07-02", "Philippe II", "majorite_absolue", 15),
        ("2022-06-22", "Borne", "majorite_relative", 16),
        ("2024-06-20", "Attal", "sans_assemblee", None),
        ("2024-12-13", "Bayrou", "sans_majorite", 17),
        ("2026-03-01", "Lecornu II", "sans_majorite", 17),
    ],
)
def test_periodes(per, d, gouv, regime, leg):
    assert per.gouvernement(d) == gouv
    assert per.regime(d) == regime
    assert per.legislature(d) == leg


def test_annoter_garde_la_legislature_existante(per):
    df = pd.DataFrame({"date": ["2022-07-01", "2022-07-01", None], "legislature": [15, None, None]})
    out = per.annoter(df)
    assert out.gouvernement.tolist()[:2] == ["Borne", "Borne"]
    assert out.legislature.tolist()[:2] == [15, 16]  # la valeur de la source prime
    assert pd.isna(out.gouvernement.iloc[2])


def test_colonne_jour():
    s = pd.Series(["20260324090000000", "2026-03-24T10:00:00", None])
    out = colonne_jour(s).tolist()
    assert out[:2] == ["2026-03-24", "2026-03-24"] and pd.isna(out[2])
    t = pd.Series(pd.to_datetime(["2023-10-19 09:24:03", None]))
    assert colonne_jour(t).tolist()[0] == "2023-10-19"


# --- Sorts, clés ------------------------------------------------------------------------


def test_sorts():
    assert sort_an("Rejeté", "Discuté") == "rejete"
    assert sort_an(None, "Irrecevable 40") == "irrecevable"
    assert sort_an(None, "A discuter") == "non_renseigne"
    assert sort_senat("J", None) == "rejete"
    assert sort_senat("2", None) == "adopte"
    assert sort_senat(None, 1) == "irrecevable"
    assert sort_senat(None, None) == "non_renseigne"


def test_alea_reproductible():
    a = alea("an:AMANR5L17X", 20170514)
    assert a == alea("an:AMANR5L17X", 20170514)
    assert 0 <= a < 1
    assert a != alea("an:AMANR5L17X", 1)


def test_normaliser_texte():
    assert normaliser_texte("Supprimer  cet article.") == normaliser_texte("supprimer cet ARTICLE")
    assert normaliser_texte("À l’alinéa 3") == "a l alinea 3"
    assert normaliser_texte(None) == ""


# --- Exclusions ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "titre, nature, motif",
    [
        (
            "LOI n° 2021-1 du 4 janvier 2021 autorisant la ratification de l'accord entre la "
            "France et le Japon",
            "LOI",
            "ratification_traite",
        ),
        (
            "Projet de loi autorisant l’approbation de la convention d’extradition",
            None,
            "ratification_traite",
        ),
        (
            "LOI n° 2023-1 relative aux résultats de la gestion et portant approbation des "
            "comptes de l'année 2022",
            "LOI",
            "loi_reglement",
        ),
        (
            "Ordonnance n° 2019-1 portant partie législative du code de la commande publique",
            "ORDONNANCE",
            "codification",
        ),
        (
            "Décret n° 2020-1 relatif à la partie réglementaire du code minier",
            "DECRET",
            "codification",
        ),
        (
            "Décret n° 2026-1 portant publication de l'accord entre la France et le Chili",
            "DECRET",
            "publication_traite",
        ),
        ("LOI n° 2023-270 de financement rectificative de la sécurité sociale", "LOI", None),
        ("Décret n° 2026-2 relatif au code minier", "DECRET", None),
    ],
)
def test_motif_titre(titre, nature, motif):
    assert ex.motif_titre(titre, nature) == motif


@pytest.mark.parametrize(
    "texte, motif",
    [
        (
            "Dans les conditions prévues à l'article 38 de la Constitution, le Gouvernement est "
            "autorisé à prendre par ordonnances, dans un délai de six mois, toute mesure relevant "
            "du domaine de la loi visant à simplifier…",
            "habilitation_ordonnance",
        ),
        (
            "Le Gouvernement est habilité, dans un délai de douze mois, à prendre par voie "
            "d'ordonnance les mesures nécessaires…",
            "habilitation_ordonnance",
        ),
        (
            "L'ordonnance n° 2021-1605 du 8 décembre 2021 relative à la sécurité est ratifiée.",
            "ratification_ordonnance",
        ),
        (
            "I. – L'ordonnance n° 2020-1 du 1er janvier 2020 est ratifiée. II. – L'ordonnance "
            "n° 2020-2 du 2 janvier 2020 est ratifiée.",
            "ratification_ordonnance",
        ),
        (
            "L'ordonnance n° 2020-1 du 1er janvier 2020 est ratifiée. L'article 3 de la même "
            "ordonnance est ainsi modifié : les mots « six » sont remplacés par « neuf ».",
            None,
        ),
        (
            "Le ministre de l'intérieur est chargé de l'exécution du présent décret, qui sera "
            "publié au Journal officiel de la République française.",
            "entree_vigueur_execution",
        ),
        (
            "Le Premier ministre et la ministre du travail sont responsables, chacun en ce qui le "
            "concerne, de l'application de la présente ordonnance.",
            None,
        ),
        ("Le présent décret entre en vigueur le 1er janvier 2027.", "entree_vigueur_execution"),
        ("Le présent décret entre en vigueur le lendemain de sa publication. " + "x " * 300, None),
        ("Le taux de la taxe est porté à 20 %.", None),
    ],
)
def test_motif_article(texte, motif):
    assert ex.motif_article(texte) == motif


def test_premier_motif_suit_l_ordre():
    assert ex.premier_motif(None, "entree_vigueur_execution", "hors_periode") == "hors_periode"
    assert ex.premier_motif(None, None) is None


# --- Tables : couches et dédoublonnage ---------------------------------------------------


def _amendements():
    return pd.DataFrame(
        {
            "id": ["an:1", "an:2", "an:3", "an:4", "an:5", "an:6"],
            "source": ["an"] * 6,
            "texte_id": ["T1", "T1", "T1", "T1", "T2", "T1"],
            "article_vise": [
                "Article 2",
                "ARTICLE 2",
                "Article 2",
                "Article 3",
                "Article 2",
                "Article 2",
            ],
            "texte": [
                "Supprimer cet article.",
                "Supprimer  cet article",
                "Supprimer cet article.",
                "Supprimer cet article.",
                "Supprimer cet article.",
                None,
            ],
            "auteurs": [["PA1"], ["PA2", "PA1"], ["Gouvernement"], ["PA4"], ["PA5"], ["PA6"]],
            "auteurs_libelle": [[], [], [], [], [], []],
            "sort": ["rejete", "non_renseigne", "non_renseigne", "tombe", "rejete", "rejete"],
            "avis_gouvernement": [None, "defavorable", None, None, None, None],
            "source_avis": [None, "compte_rendu_formule", None, None, None, None],
            "_discute_cr": [False] * 6,
            "_gouvernement": [False, False, True, False, False, False],
            "_seance": [True, True, True, True, False, True],
            "_ordre": [1, 2, 3, 4, 5, 6],
        }
    )


def test_couches_amendements():
    df = D.couches_amendements(_amendements())
    assert df.couche.tolist() == [2, 2, 2, 3, 3, 2]
    assert df.motif_couche.tolist()[:3] == [
        "discute_seance",
        "discute_seance",
        "amendement_gouvernement",
    ]


def test_dedoublonner_garde_tous_les_auteurs():
    df = D.dedoublonner(D.couches_amendements(_amendements()))
    assert len(df) == 4  # an:1, an:2, an:3 fusionnés ; an:4 (autre article), an:5, an:6
    rep = df[df.nb_identiques == 3].iloc[0]
    assert rep.id == "an:3"  # l'amendement du gouvernement représente le groupe
    # ordre : représentant, puis identiques par priorité (an:2 a un avis, an:1 non)
    assert rep.auteurs == ["Gouvernement", "PA2", "PA1"]
    assert sorted(rep.ids_identiques) == ["an:1", "an:2"]
    assert rep.avis_gouvernement == "defavorable"  # repris chez un identique
    assert rep.couche == 2
    seul = df[df.id == "an:6"].iloc[0]  # dispositif vide : jamais fusionné
    assert seul.nb_identiques == 1 and seul.ids_identiques == []


def test_num_loi_et_initiative():
    assert D.num_loi("2023-1196", None) == "2023-1196"
    assert D.num_loi("289", pd.Timestamp("2000-12-13")) == "2000-289"
    assert D.num_loi(None, None) is None
    assert D.initiative_typloi("pjlf") == "gouvernement"
    assert D.initiative_typloi("ppl") == "parlementaire"
    assert D.initiative_texte_an("PRJLANR5L16B0273") == "gouvernement"
    assert D.initiative_texte_an("PIONANR5L17B1655") == "parlementaire"


def test_avis_an_plusieurs_bibards_et_seances(tmp_path):
    """Un amendement vu dans deux séances : la dernière mention avec avis l'emporte."""
    chemin = tmp_path / "avis_cr.parquet"
    pd.DataFrame(
        {
            "legislature": [17, 17, 17],
            "bibards": [["273", "292"], ["0273"], ["273"]],
            "numero": ["5", "5", "5"],
            "avis_gouvernement": ["D", "F", None],
            "source_avis": ["intervention", "formule", None],
            "date_seance": ["2026-01-10", "2026-01-12", "2026-01-15"],
        }
    ).to_parquet(chemin)

    class Ch:
        avis_cr = chemin

    av = D.avis_an(Ch())
    ligne = av[(av.bibard == "273") & (av.numero == "5")]
    assert len(ligne) == 1 and ligne.avis_gouvernement.iloc[0] == "F"
    assert set(av.bibard) == {"273", "292"}


def test_apparier_avis_direct_puis_par_dossier():
    av = pd.DataFrame(
        {
            "legislature": [16, 16, 16],
            "bibard": ["2436", "2436", "100"],
            "numero": ["5", "7", "5"],
            "avis_gouvernement": ["D", "F", "S"],
            "source_avis": ["intervention", "formule", "intervention"],
            "date_seance": ["2024-05-16", "2024-05-16", "2023-01-10"],
        }
    )
    dossiers = pd.DataFrame(
        {"legislature": [16, 16], "bibard": ["2436", "2600"], "dossier_ref": ["DLA", "DLA"]}
    )
    cle = pd.DataFrame(
        {
            "legislature": [16, 16, 16, 16],
            "bibard": ["100", "2600", "2600", "2600"],
            "numero": ["5", "5", "7", "9"],
            "dossier_ref": ["DLB", "DLA", "DLA", "DLA"],
            "date_depot": ["2023-01-02", "2024-05-01", "2024-06-01", "2024-05-01"],
        },
        index=[10, 11, 12, 13],
    )
    out = D.apparier_avis(cle, av, dossiers)
    assert out.loc[10, "avis_gouvernement"] == "S" and out.loc[10, "appariement"] == "texte"
    # Texte de la commission (2600) : retrouvé par le dossier du projet (2436).
    assert out.loc[11, "avis_gouvernement"] == "D" and out.loc[11, "appariement"] == "dossier"
    # Séance antérieure au dépôt : pas d'appariement (autre lecture).
    assert pd.isna(out.loc[12, "appariement"])
    assert pd.isna(out.loc[13, "appariement"])  # numéro absent du compte rendu


def test_identiques_ni_entre_organes_ni_entre_alineas():
    df = _amendements().iloc[:2].copy()
    df["_organe"] = ["AN", "CION-SOC"]  # même texte, séance et commission
    df["_alinea"] = ["", ""]
    assert len(D.dedoublonner(D.couches_amendements(df))) == 2
    df["_organe"] = ["AN", "AN"]
    df["_alinea"] = ["Alinéa 2", "Alinéa 3"]  # « L'alinéa est supprimé. » sur deux alinéas
    assert len(D.dedoublonner(D.couches_amendements(df))) == 2
    df["_alinea"] = ["Alinéa 2", "alinea 2"]
    assert len(D.dedoublonner(D.couches_amendements(df))) == 1
