"""Tests de base : environnement et configuration."""

from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]


def test_factice():
    assert 1 + 1 == 2


def test_config_charge_et_seuil_budget():
    config = yaml.safe_load((RACINE / "config.yaml").read_text(encoding="utf-8"))
    assert config["budget"]["seuil_lot_usd"] == 25
    assert config["periode"]["debut"].isoformat() == "2017-05-14"
