"""Tests des tranches de production (src/coding/tranches.py)."""

import pandas as pd
import pytest

from src.coding.pilote import CHAMPS_MESSAGE
from src.coding.tranches import _annees, ecrire, lire


def _table(tmp_path):
    lignes = []
    for i, (typ, date, couche, excl) in enumerate(
        [
            ("loi", "2018-03-01", 1, None),
            ("ordonnance", "2018-09-01", 1, None),
            ("projet_de_loi", "2019-01-10", 1, None),
            ("loi", "2019-05-02", 1, "codification"),
            ("decret", "2018-04-04", 1, None),
            ("amendement", "2018-04-04", 2, None),
        ]
    ):
        lignes.append(
            {c: f"x{i}" for c in CHAMPS_MESSAGE}
            | {
                "id": f"d{i}",
                "type_texte": typ,
                "date": date,
                "couche": couche,
                "exclusion": excl,
                "type_disposition": "article",
                "version": "finale",
                "source": "legi",
            }  # fmt: skip
        )
    f = tmp_path / "dispositions.parquet"
    pd.DataFrame(lignes).to_parquet(f, index=False)
    return f


def test_tranches_par_groupe_et_annee(tmp_path):
    t = lire(_table(tmp_path), "lois")
    assert set(t.id) == {"d0", "d1", "d2"}  # ni exclusion, ni décret, ni amendement
    faits = ecrire(t, "lois", _annees("2017-2019"), tmp_path / "codage")
    assert faits == {"lois_2018": 2, "lois_2019": 1}
    x = pd.read_parquet(tmp_path / "codage/lois_2018/dispositions.parquet")
    assert list(x.columns) == CHAMPS_MESSAGE + ["strate"]
    with pytest.raises(FileExistsError):
        ecrire(t, "lois", [2018], tmp_path / "codage")
    assert ecrire(t, "lois", [2018], tmp_path / "codage", ecraser=True) == {"lois_2018": 2}
    assert set(lire(_table(tmp_path), "decrets").id) == {"d4"}


def test_annees():
    assert _annees("2019") == [2019] and _annees("2017-2019") == [2017, 2018, 2019]
