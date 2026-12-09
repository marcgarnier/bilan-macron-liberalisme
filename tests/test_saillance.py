"""Tests de la saillance objective (session 05)."""

import numpy as np
import pandas as pd
import pytest

from src.analysis import saillance as sa

TYPES = ["loi", "loi_organique", "loi_constitutionnelle"]


def _disp():
    cols = ["id", "source", "type_disposition", "type_texte", "version", "couche", "exclusion",
            "texte_id", "dossier_id", "texte_promulgue_id", "nb_identiques", "recours_49_3",
            "date"]  # fmt: skip
    lignes = [
        # lois A (2020-1, dossier AN DLR1) et B (2021-2, sans dossier connu)
        ("jorf:a1", "jorf", "article", "loi", "finale", 1, None, "CIDA", "DLR1", None, 1, True),
        ("jorf:a2", "jorf", "article", "loi", "finale", 1, None, "CIDA", "DLR1", None, 1, True),
        ("jorf:b1", "jorf", "article", "loi", "finale", 1, None, "CIDB", None, None, 1, False),
        ("jorf:d1", "jorf", "article", "decret", "finale", 1, None, "CIDD", None, None, 1, False),
        # projet initial relié à la loi B
        (
            "akn:p:1",
            "senat",
            "article",
            "projet_de_loi",
            "initiale",
            1,
            None,
            "pjl2-1",
            "pjl2",
            "CIDB",
            1,
            False,
        ),  # fmt: skip
        # amendements
        ("an:1", "an", "amendement", "amendement", None, 2, None, "T", "DLR1", None, 3, True),
        ("sen:1", "senat", "amendement", "amendement", None, 2, None, "T", "pjl1", None, 2, False),
        ("an:2", "an", "amendement", "amendement", None, 2, None, "T", "DLR9", None, 4, False),
    ]
    df = pd.DataFrame(lignes, columns=cols[:-1])
    df["date"] = "2020-06-01"
    return df


JORF = pd.DataFrame(
    {"cid": ["CIDA", "CIDB", "CIDB2"], "num": ["2020-1", "2021-2", "2021-2"], "nature": "LOI"}
)
DOSSIERS = pd.DataFrame({"uid": ["DLR1"], "code_loi": ["2020-1"]})
LOIS_SENAT = pd.DataFrame(
    {
        "signet": ["pjl1", "pjl2"],
        "signetalt": [None, None],
        "numero": ["2020-1", "2021-2"],
        "saisine_date": [pd.Timestamp("2020-02-01"), pd.NaT],
        "saisine_par": [None, None],
    }
)


def test_unite_loi_regroupe_les_rectificatifs():
    u = sa.unite_loi(pd.Series(["CIDB", "CIDB2", "INCONNU"]), JORF)
    assert u.tolist() == ["2021-2", "2021-2", "INCONNU"]


def test_liens_et_unites():
    disp = _disp()
    an, senat = sa.liens_dossiers(disp, DOSSIERS, LOIS_SENAT, JORF, TYPES)
    assert an["DLR1"] == "2020-1"
    assert senat["pjl1"] == "2020-1" and senat["pjl2"] == "2021-2"
    unite = sa.affecter_unites(disp, an, senat, JORF, TYPES)
    par_id = dict(zip(disp.id, unite, strict=True))
    assert par_id["jorf:a1"] == "2020-1" and par_id["jorf:b1"] == "2021-2"
    assert par_id["akn:p:1"] == "2021-2"  # projet initial : unité de sa loi
    assert par_id["an:1"] == "2020-1" and par_id["sen:1"] == "2020-1"
    assert par_id["an:2"] == "dossier:DLR9"  # dossier sans loi promulguée
    assert pd.isna(par_id["jorf:d1"])  # décret : saillance non applicable


def test_indicateurs():
    disp = _disp()
    an, senat = sa.liens_dossiers(disp, DOSSIERS, LOIS_SENAT, JORF, TYPES)
    unite = sa.affecter_unites(disp, an, senat, JORF, TYPES)
    actes = pd.DataFrame(
        {
            "dossier_uid": ["DLR1"] * 4,
            "code_acte": ["AN1-DEBATS-SEANCE"] * 3 + ["AN1-DEBATS-DEC"],
            "type_acte": ["DiscussionSeancePublique_Type"] * 3 + ["Decision_Type"],
            "date_acte": ["2020-03-01", "2020-03-01", "2020-03-02", "2020-03-02"],
            "vote_refs": [[], [], [], ["V1", "V2"]],
        }
    )
    scrutins = pd.DataFrame({"uid": ["V1", "V2"], "type_vote_code": ["SPO", "SPS"]})
    u = sa.indicateurs(disp, unite, an, senat, actes, scrutins, LOIS_SENAT).set_index("unite_id")
    a = u.loc["2020-1"]
    assert a.n_amendements == 5  # 3 (AN) + 2 (Sénat), identiques comptés un par un
    assert a.jours_seance == 2  # deux dates distinctes
    assert bool(a.scrutin_solennel) and bool(a.saisine_cc)  # saisine : Dosleg
    assert bool(a.recours_49_3)
    b = u.loc["2021-2"]
    assert not b.a_dossier_an and b.a_dossier_senat
    assert np.isnan(b.jours_seance) and np.isnan(b.scrutin_solennel)
    assert u.loc["dossier:DLR9"].n_amendements == 4


def test_rang_centile_mi_rang():
    ref = pd.Series([0, 0, 1, 2])
    r = sa.rang_centile(pd.Series([0, 1, 2, 3, np.nan]), ref)
    assert r.tolist()[:4] == [0.25, 0.625, 0.875, 1.0]
    assert np.isnan(r.iloc[4])


def test_indice_moyenne_ponderee_et_composantes_manquantes():
    u = pd.DataFrame(
        {
            "n_amendements": [0.0, 10.0, np.nan],
            "jours_seance": [0.0, 5.0, np.nan],
            "scrutin_solennel": [False, True, np.nan],
            "saisine_cc": [False, True, np.nan],
            "recours_49_3": [False, True, False],
        }
    )
    poids = dict.fromkeys(sa.COMPOSANTES, 1)
    r = sa.calculer_indice(u, pd.Series([True, True, False]), poids, [0.5], min_composantes=3)
    assert r.saillance_indice.iloc[0] < r.saillance_indice.iloc[1]
    assert r.saillance_indice.iloc[1] == pytest.approx(0.9)
    assert np.isnan(r.saillance_indice.iloc[2])  # une seule composante : indice non calculé
    assert r.saillance_classe.iloc[0] == 1 and r.saillance_classe.iloc[1] == 2
    poids["recours_49_3"] = 0
    r2 = sa.calculer_indice(u, pd.Series([True, True, False]), poids, [0.5])
    assert r2.saillance_indice.iloc[1] <= r.saillance_indice.iloc[1] + 1e-9
