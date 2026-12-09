"""Tests du classement des avis par LLM (sans aucun appel à l'API)."""

from types import SimpleNamespace

import pandas as pd

from src.normalize import avis_llm as al

CFG = {
    "api": {"tarifs": {"claude-haiku-5-5": [0.10, 0.50], "claude-sonnet-5-5": [2.0, 10.0]}},
    "avis_llm": {
        "test_taille": 8,
        "test_longueur_min": 10,
        "graine": 1,
        "effort": "low",
        "max_tokens": 256,
        "sortie_estimee": 300,
    },
}


def _avis() -> pd.DataFrame:
    lignes = []
    for i, code in enumerate("FFFDDDSSSRRRIIM"):
        texte = f"intervention numéro {i} assez longue"
        # deux amendements discutés ensemble partagent la même intervention
        for numero in (f"{i}a", f"{i}b"):
            lignes.append(
                {
                    "compte_rendu": "CR1",
                    "numero": numero,
                    "intervention": texte,
                    "avis_gouvernement": code,
                    "source_avis": "intervention",
                    "avis_commission": "D",
                }
            )
    lignes.append({**lignes[0], "numero": "99", "source_avis": "formule"})
    return pd.DataFrame(lignes)


def test_interventions_regroupe_les_amendements():
    it = al.interventions(_avis())
    assert len(it) == 15
    assert it.numeros.iloc[0] == ["0a", "0b"]
    assert it.id.is_unique


def test_selection_test_equilibree_par_avis():
    sel = al.selection(_avis(), "test", CFG)
    assert sel.avis_regles.value_counts().to_dict() == {"D": 2, "F": 2, "R": 2, "S": 2}


def test_selection_complet_indetermines_et_mixtes():
    sel = al.selection(_avis(), "complet", CFG)
    assert sorted(sel.avis_regles) == ["I", "I", "M"]


def test_estimer_proportionnel_aux_tarifs():
    sel = al.selection(_avis(), "test", CFG)
    c = al.estimer(sel, ["claude-haiku-5-5", "claude-sonnet-5-5"], CFG)
    assert 0 < c["claude-haiku-5-5"] < c["claude-sonnet-5-5"]


def test_message_reprend_l_avis_de_la_commission():
    m = al.message(["12", "15"], "S", "Même avis.")
    assert "no 12, no 15" in m and "sagesse" in m and "Même avis." in m


class _Client:
    def __init__(self, texte, stop="end_turn"):
        r = SimpleNamespace(
            stop_reason=stop,
            model="claude-haiku-5-5",
            content=[SimpleNamespace(type="text", text=texte)],
            usage=SimpleNamespace(input_tokens=500, output_tokens=40),
        )
        self.appels = []

        def creer(**kw):
            self.appels.append(kw)
            return r

        self.messages = SimpleNamespace(create=creer)


def _ligne():
    return SimpleNamespace(id="CR1:abc", numeros=["1"], avis_commission="D", intervention="x")


def test_classer_lit_un_avis_par_amendement():
    client = _Client('{"avis": [{"numero": "1", "avis": "retrait"}]}')
    res = al.classer(client, "claude-haiku-5-5", _ligne(), CFG)
    assert res["avis_llm"] == {"1": "retrait"} and res["jetons_entree"] == 500
    props = client.appels[0]["output_config"]["format"]["schema"]["properties"]
    item = props["avis"]["items"]["properties"]
    assert item["numero"]["enum"] == ["1"] and item["avis"]["enum"] == al.ETIQUETTES


def test_par_amendement_compare_numero_par_numero():
    sel = al.interventions(_avis()).iloc[:1]
    rep = pd.DataFrame([{"id": sel.id.iloc[0], "avis_llm": {"0a": "favorable"}}])
    a = al.par_amendement(sel, rep)
    assert a.to_dict("list") == {
        "id": [sel.id.iloc[0]] * 2,
        "numero": ["0a", "0b"],
        "regles": ["favorable", "favorable"],
        "llm": ["favorable", "non_classe"],
    }


def test_classer_signale_un_refus():
    res = al.classer(_Client("", stop="refusal"), "claude-haiku-5-5", _ligne(), CFG)
    assert res["avis_llm"] == "refus"


def test_main_sans_envoyer_n_appelle_pas_l_api(monkeypatch, capsys, tmp_path):
    chemin = tmp_path / "avis.parquet"
    _avis().to_parquet(chemin)
    cfg = {
        **CFG,
        "budget": {"seuil_lot_usd": 25},
        "normalisation": {"avis_cr": str(chemin)},
    }
    monkeypatch.setattr(al, "charger_config", lambda: cfg)
    monkeypatch.setattr(al, "envoyer", lambda *a, **k: (_ for _ in ()).throw(AssertionError))
    assert al.main(["test", "--modeles", "claude-haiku-5-5"]) == 0
    assert "Rien n'a été envoyé" in capsys.readouterr().out
