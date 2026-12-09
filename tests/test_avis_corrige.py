"""Tests du tirage et de l'export à l'aveugle du corrigé des avis (sans API)."""

import pandas as pd
from openpyxl import load_workbook

from src.validation import avis_corrige as ac

CFG = {
    "avis_llm": {"test_taille": 8, "test_longueur_min": 10, "graine": 1},
    "validation_avis": {"graine": 2, "depuis_test": 1, "indetermines": 2, "mixtes": 1},
}


def _avis() -> pd.DataFrame:
    lignes = []
    for i, code in enumerate("FFFDDDSSSRRRIIIMM"):
        for numero in (f"{i}a", f"{i}b"):
            lignes.append(
                {
                    "compte_rendu": "CR1",
                    "numero": numero,
                    "intervention": f"intervention numéro {i} assez longue",
                    "avis_gouvernement": code,
                    "source_avis": "intervention",
                    "avis_commission": "D",
                }
            )
    return pd.DataFrame(lignes)


def test_tirer_respecte_les_strates():
    ech = ac.tirer(_avis(), CFG)
    assert ech.strate.value_counts().to_dict() == {
        "I": 2,
        "M": 1,
        "test_D": 1,
        "test_F": 1,
        "test_R": 1,
        "test_S": 1,
    }
    assert ech.code.tolist() == [f"A{i:03d}" for i in range(1, 8)]
    assert ech.id.is_unique


def test_tirer_est_reproductible():
    assert ac.tirer(_avis(), CFG).id.tolist() == ac.tirer(_avis(), CFG).id.tolist()


def test_export_sans_aucune_reponse(tmp_path):
    ech = ac.tirer(_avis(), CFG)
    chemin = tmp_path / "a_coder.xlsx"
    ac.exporter(ech, chemin)
    wb = load_workbook(chemin)
    assert wb.sheetnames == ["Consignes", "A coder"]
    ws = wb["A coder"]
    entetes = [c.value for c in ws[1]]
    assert entetes[4:] == ["AVIS", "DETAIL", "REMARQUE"]
    # colonnes à remplir vides ; ni strate, ni avis des règles, ni identifiant source
    for ligne in ws.iter_rows(min_row=2, values_only=True):
        assert ligne[4:] == (None, None, None)
        assert not any(isinstance(v, str) and (v.startswith("test_") or "CR1" in v) for v in ligne)
    assert ws.max_row == len(ech) + 1
    assert ws.data_validations.dataValidation[0].formula1 == '"' + ",".join(ac.CHOIX) + '"'
