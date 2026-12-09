"""Dossier de codage d'un échantillon de validation (session 09)."""

import json

import pandas as pd
import pytest

from src.coding.depuis_validation import ids_echantillon, preparer
from src.coding.pilote import CHAMPS_MESSAGE


def dispositions_fictives(chemin):
    lignes = []
    for t, v in [("loi", "finale"), ("loi", "initiale"), ("ordonnance", "finale"),
                 ("decret", "finale")]:  # fmt: skip
        for i in range(3):
            d = {c: None for c in CHAMPS_MESSAGE}
            d.update(id=f"{t}-{v}-{i}", type_texte=t, version=v, source="jorf",
                     type_disposition="article", texte=f"Article {i} de {t}.",
                     auteur="secret", gouvernement="secret")  # fmt: skip
            lignes.append(d)
    pd.DataFrame(lignes).to_parquet(chemin, index=False)


def test_preparer_extrait_les_ids_sans_metadonnees(tmp_path):
    src = tmp_path / "dispositions.parquet"
    dispositions_fictives(src)
    ids = ["decret-finale-2", "loi-initiale-0", "ordonnance-finale-1"]
    t = preparer(src, ids, tmp_path / "run")
    assert sorted(t.id) == sorted(ids)
    assert dict(zip(t.id, t.strate, strict=True))["loi-initiale-0"] == "projet_initial"
    lu = pd.read_parquet(tmp_path / "run" / "dispositions.parquet")
    assert "auteur" not in lu.columns and "gouvernement" not in lu.columns
    assert len(lu) == 3


def test_preparer_refuse_ids_manquants_ou_doubles(tmp_path):
    src = tmp_path / "dispositions.parquet"
    dispositions_fictives(src)
    with pytest.raises(ValueError, match="introuvables"):
        preparer(src, ["loi-finale-0", "absent"], tmp_path / "run")
    with pytest.raises(ValueError, match="double"):
        preparer(src, ["loi-finale-0", "loi-finale-0"], tmp_path / "run")


def test_ids_echantillon(tmp_path):
    f = tmp_path / "x_ids.json"
    f.write_text(json.dumps({"items": [{"item": "V-1", "id": "b"}, {"item": "V-2", "id": "a"}]}))
    assert ids_echantillon(f) == ["b", "a"]
