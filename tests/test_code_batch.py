"""Tests du codebook opérationnel et du script de codage (aucun appel à l'API)."""

from __future__ import annotations

import copy
import json
import re
from datetime import UTC, datetime
from types import SimpleNamespace

import pandas as pd
import pytest

from src.coding import code_batch as cbt
from src.coding import codebook as cb
from src.coding.pilote import tirer_pilote
from src.normalize.commun import charger_config

CFG = charger_config()

REPONSE = {
    "id": "jorf:A1",
    "extrait_cite": "le seuil est porté de cinquante à deux cent cinquante salariés",
    "justification": "Relève un seuil d'obligation pour les employeurs (règle économique).",
    "pertinent": True,
    "motif_non_pertinent": None,
    "dimensions": {
        "economique": {"direction": 1, "intensite": 1},
        "libertes_publiques": {"direction": "NC", "intensite": 0},
        "societale": {"direction": "NC", "intensite": 0},
    },
    "saillance": 2,
    "instrument": ["autorite"],
    "contrainte_externe": "aucune",
    "domaine_conteste": "aucun",
    "temporalite": "permanente",
    "confiance": 3,
}
TEXTE = "À l'article 5, le seuil est porté de cinquante à deux cent cinquante salariés."


def variante(**chgt) -> dict:
    r = copy.deepcopy(REPONSE)
    for k, v in chgt.items():
        r[k] = v
    return r


# --- codebook -----------------------------------------------------------------------------


def test_codebook_yaml_complet():
    c = cb.charger()
    assert c["version"] == "v0.5"
    assert [e["valeur"] for e in c["echelles"]["confiance"]] == [1, 2, 3]
    assert "a_valider" not in cb.CHEMIN_CODEBOOK.read_text(encoding="utf-8")
    assert list(c["dimensions"]) == list(cb.DIMENSIONS)
    assert len(c["regles_transversales"]) == 12
    for d in c["dimensions"].values():
        assert len(d["ancrages"]) == 7 and d["tableau"] and d["pieges"]
    assert [e["valeur"] for e in c["echelles"]["intensite"]] == [0, 1, 2, 3]
    assert {r["domaine"] for r in c["domaines_contestes"]["tableau"]} == set(cb.DOMAINES) - {
        "aucun",
        "autre",
    }


def test_systeme_deterministe_et_sans_theorie():
    s = cb.rendre_systeme()
    assert s == cb.rendre_systeme()
    assert "Mill" not in s and "Hayek" not in s and "Esping" not in s
    assert "Barème plafonnant les indemnités" in s
    assert s.count("\n1. ") == 1 and "\n12. " in s


def test_schema_accepte_reponse_valide():
    assert cb.erreurs_schema(REPONSE) == []


@pytest.mark.parametrize(
    "chgt",
    [
        {"saillance": 4},
        {"confiance": 0},
        {"instrument": ["autre"]},
        {"temporalite": "durable"},
        {"domaine_conteste": "fiscal"},
        {"dimensions": {"economique": {"direction": 2, "intensite": 1}}},
        {"justification": " ".join(["mot"] * 51)},
        {"extrait_cite": "  "},
        {"motif_non_pertinent": "ratification"},  # pertinent=true avec motif
        {"pertinent": False},  # motif absent et dimensions codées
    ],
)
def test_schema_refuse(chgt):
    assert cb.erreurs_schema(variante(**chgt))


def test_coherence_direction_intensite():
    dims = copy.deepcopy(REPONSE["dimensions"])
    dims["societale"] = {"direction": "NC", "intensite": 2}
    assert any("intensité" in e for e in cb.erreurs_schema(variante(dimensions=dims)))
    dims["societale"] = {"direction": 0, "intensite": 0}
    dims["economique"] = {"direction": -1, "intensite": 0}
    assert any("intensité 0" in e for e in cb.erreurs_schema(variante(dimensions=dims)))


def test_non_pertinent_valide():
    dims = {d: {"direction": "NC", "intensite": 0} for d in cb.DIMENSIONS}
    r = variante(
        pertinent=False, motif_non_pertinent="coordination", dimensions=dims, instrument=[]
    )
    assert cb.erreurs_schema(r) == []


def test_pertinent_sans_dimension_refuse():
    dims = {d: {"direction": "NC", "intensite": 0} for d in cb.DIMENSIONS}
    erreurs = cb.erreurs_schema(variante(dimensions=dims))
    assert any("au moins une dimension" in e for e in erreurs)
    dims["economique"] = {"direction": 0, "intensite": 0}
    assert not any(
        "au moins une dimension" in e for e in cb.erreurs_schema(variante(dimensions=dims))
    )


def test_message_montre_le_texte_abroge():
    r = {"id": "x", "type_disposition": "article", "type_texte": "loi", "version": "finale",
         "source": "jorf", "texte_titre": "Loi", "numero_article": "3",
         "texte": "L'article L. 1 est abrogé.",
         "texte_abroge": "Article L. 1 : Impôt sur X."}  # fmt: skip
    m = cbt.message_utilisateur(r)
    assert "Texte abrogé par cette disposition" in m and "Impôt sur X." in m
    assert "Texte abrogé" not in cbt.message_utilisateur({**r, "texte_abroge": None})


def test_extrait_dans_texte():
    assert cb.extrait_dans_texte("le seuil est porté de cinquante", TEXTE)
    assert cb.extrait_dans_texte("« Le  seuil est porté de cinquante »", TEXTE)
    assert not cb.extrait_dans_texte("le seuil est abaissé", TEXTE)
    assert not cb.extrait_dans_texte("", TEXTE)


# --- message et requêtes ------------------------------------------------------------------


def ligne(**kw) -> dict:
    base = {
        "id": "jorf:A1",
        "type_disposition": "article",
        "type_texte": "decret",
        "version": "finale",
        "source": "jorf",
        "texte_titre": "Décret n° 2018-608 du 13 juillet 2018 relatif aux mines",
        "numero_article": "7",
        "article_vise": None,
        "texte": TEXTE,
        "expose": None,
    }
    return {**base, **kw}


def test_titre_anonymise():
    assert cbt.anonymiser_titre(
        "LOI n° 2018-778 du 10 septembre 2018 pour une immigration (1)"
    ) == ("pour une immigration (1)")
    assert cbt.anonymiser_titre("Décret n° 2020-94 du 1er février 2020 relatif au contrôle") == (
        "relatif au contrôle"
    )
    assert (
        cbt.anonymiser_titre("Projet de loi pour la confiance") == "Projet de loi pour la confiance"
    )
    assert cbt.anonymiser_titre(None) == ""


def test_message_sans_metadonnees():
    m = cbt.message_utilisateur(ligne())
    assert "2018" not in m and "juillet" not in m
    assert m.startswith(
        "Identifiant : jorf:A1\nNature : décret réglementaire\nTexte : relatif aux mines"
    )
    assert "Article : 7" in m and m.endswith(TEXTE)


def test_message_amendement():
    m = cbt.message_utilisateur(
        ligne(
            type_disposition="amendement",
            source="an",
            type_texte="amendement",
            article_vise="12",
            expose="Pour simplifier.",
        )
    )
    assert "Nature : amendement" in m and "Amendement à l'article : 12" in m
    assert m.endswith("Exposé sommaire :\nPour simplifier.")


def test_custom_id_valide_et_stable():
    a, b = cbt.custom_id("jorf:JORFARTI000001"), cbt.custom_id("jorf:JORFARTI000002")
    assert a != b and a == cbt.custom_id("jorf:JORFARTI000001")
    assert re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", a)
    assert re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", cbt.custom_id("jorf:X", 2))


def test_parametres_cache_et_reflexion():
    p = cbt.parametres(CFG, "claude-haiku-5-5", "SYS")
    assert p["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert p["thinking"] == {"type": "disabled"}
    assert cbt.parametres(CFG, "claude-sonnet-5-5", "SYS")["thinking"] == {"type": "between_tools"}
    assert "temperature" not in p


def test_messages_reessai():
    assert len(cbt.messages_requete("u")) == 1
    msgs = cbt.messages_requete("u", brute='{"id": ', erreurs=["JSON invalide"])
    assert [m["role"] for m in msgs] == ["user", "assistant", "user"]
    assert "JSON invalide" in msgs[2]["content"]
    assert len(cbt.messages_requete("u", brute="  ")) == 1  # rien à corriger : même requête


# --- lecture des réponses -----------------------------------------------------------------


def test_extraire_json():
    assert cbt.extraire_json('```json\n{"a": 1}\n```') == ({"a": 1}, None)
    assert cbt.extraire_json('Voici : {"a": 1}')[0] == {"a": 1}
    assert cbt.extraire_json("rien")[0] is None
    assert cbt.extraire_json('{"a": }')[1].startswith("JSON invalide")


def test_evaluer():
    ok = cbt.evaluer(json.dumps(REPONSE), "jorf:A1", TEXTE)
    assert ok["valide"] and ok["extrait_trouve"] and ok["reponse"]["saillance"] == 2
    faux = cbt.evaluer(json.dumps(variante(extrait_cite="invention")), "jorf:A1", TEXTE)
    assert faux["valide"] and faux["extrait_trouve"] is False
    autre_id = cbt.evaluer(json.dumps(REPONSE), "jorf:B2", TEXTE)
    assert not autre_id["valide"] and "id" in autre_id["erreurs"][0]
    assert not cbt.evaluer("pas du json", "jorf:A1", TEXTE)["valide"]


def test_cout_reel():
    e = CFG["estimation"]
    u = {
        "input_tokens": 1000,
        "output_tokens": 500,
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0,
    }
    # lot : 50 % de (1000 × 2 $ + 500 × 10 $) par million
    assert cbt.cout_reel(u, [2.0, 10.0], e, 0.05) == pytest.approx(0.0035)


def test_controle_budget(capsys):
    with pytest.raises(SystemExit):
        cbt.controle_budget(CFG, 0.5, None, False)
    with pytest.raises(SystemExit):
        cbt.controle_budget(CFG, 0.5, 0.4, False)
    with pytest.raises(SystemExit):
        cbt.controle_budget(CFG, 30.0, 40.0, False)  # au-delà du seuil de 25 $
    cbt.controle_budget(CFG, 30.0, 40.0, True)
    cbt.controle_budget(CFG, 0.5, 1.0, False)


# --- tirage du pilote ---------------------------------------------------------------------


def meta_fictive() -> pd.DataFrame:
    lignes = []
    for t, v, n in [
        ("loi", "finale", 40),
        ("loi", "initiale", 40),
        ("ordonnance", "finale", 40),
        ("decret", "finale", 80),
    ]:
        for i in range(n):
            lignes.append(
                {
                    "id": f"{t}-{v}-{i}",
                    "type_texte": t,
                    "version": v,
                    "couche": 1,
                    "exclusion": None,
                    "type_disposition": "article",
                    "source": "jorf",
                }
            )
    lignes.append(
        {
            "id": "amd-1",
            "type_texte": "amendement",
            "version": "finale",
            "couche": 2,
            "exclusion": None,
            "type_disposition": "amendement",
            "source": "an",
        }
    )
    lignes.append(
        {
            "id": "loi-finale-excl",
            "type_texte": "loi",
            "version": "finale",
            "couche": 1,
            "exclusion": "codification",
            "type_disposition": "article",
            "source": "jorf",
        }
    )
    return pd.DataFrame(lignes)


def test_tirage_pilote():
    m = meta_fictive()
    a = tirer_pilote(m, 20, 1, True, ["loi-finale-0"])
    assert len(a) == 20 and a.strate.value_counts().to_dict() == {
        "loi": 5,
        "projet_initial": 5,
        "ordonnance": 5,
        "decret": 5,
    }
    assert not a.id.isin(["amd-1", "loi-finale-excl", "loi-finale-0"]).any()
    assert a.id.tolist() == tirer_pilote(m, 20, 1, True, ["loi-finale-0"]).id.tolist()
    assert a.id.tolist() != tirer_pilote(m, 20, 2, True, ["loi-finale-0"]).id.tolist()
    assert len(tirer_pilote(m, 20, 1, False, [])) == 20


# --- flux complet avec faux client --------------------------------------------------------


class FauxClient:
    """Imite `messages.batches` ; les réponses sont fournies par `scenario[custom_id]`."""

    def __init__(self, reponses: dict[str, str]):
        self.reponses, self.lots = reponses, []
        self.messages = SimpleNamespace(
            batches=SimpleNamespace(
                create=self.create, retrieve=self.retrieve, results=self.results
            )
        )

    def create(self, requests):
        self.lots.append(requests)
        return SimpleNamespace(id=f"batch_{len(self.lots)}")

    def retrieve(self, batch_id):
        return SimpleNamespace(
            processing_status="ended",
            request_counts="{}",
            ended_at=datetime(2026, 12, 9, tzinfo=UTC),
        )

    def results(self, batch_id):
        for r in self.lots[int(batch_id.split("_")[1]) - 1]:
            brute = self.reponses[(r["custom_id"], len(r["params"]["messages"]))]
            usage = SimpleNamespace(
                input_tokens=100,
                output_tokens=50,
                cache_creation_input_tokens=0,
                cache_read_input_tokens=500,
            )
            msg = SimpleNamespace(
                content=[SimpleNamespace(type="text", text=brute)],
                usage=usage,
                model="claude-haiku-5-5",
                stop_reason="end_turn",
            )
            yield SimpleNamespace(
                custom_id=r["custom_id"], result=SimpleNamespace(type="succeeded", message=msg)
            )


def test_flux_reessai(tmp_path):
    df = pd.DataFrame([ligne(id="jorf:A1"), ligne(id="jorf:A2", texte="Autre texte.")])
    dossier = tmp_path / CFG["codage"]["dossier"] / "t"
    dossier.mkdir(parents=True)
    df.to_parquet(dossier / "dispositions.parquet")
    run = cbt.Run(CFG, tmp_path, "t", "claude-haiku-5-5")
    bon = json.dumps(REPONSE)
    bon2 = json.dumps(variante(id="jorf:A2", extrait_cite="Autre texte"))
    c1, c2 = cbt.custom_id("jorf:A1"), cbt.custom_id("jorf:A2")
    client = FauxClient(
        {
            (c1, 1): bon,
            (c2, 1): '{"id": "jorf:A2", "extrait',  # invalide : réessai
            (cbt.custom_id("jorf:A2", 2), 3): bon2,
        }
    )

    m = cbt.soumettre(client, CFG, run, None, 1, {})
    assert len(client.lots[0]) == 2 and set(m["attente"].values()) == {"jorf:A1", "jorf:A2"}
    cbt.recuperer(client, CFG, run, approuve=1.0, depasser=False)
    assert len(client.lots) == 2 and len(client.lots[1]) == 1  # un seul réessai, pour A2
    assert len(cbt.lire_jsonl(run.resultats)) == 1
    cbt.recuperer(client, CFG, run, approuve=1.0, depasser=False)

    finals = {x["id"]: x for x in cbt.lire_jsonl(run.resultats)}
    assert set(finals) == {"jorf:A1", "jorf:A2"} and all(x["valide"] for x in finals.values())
    assert finals["jorf:A2"]["tentative"] == 2
    f = finals["jorf:A1"]
    assert f["modele"] == "claude-haiku-5-5" and f["codebook_version"] == "v0.5"
    assert (
        re.match(r"\d{4}-\d{2}-\d{2}", f["date_codage"]) and f["codebook_sha256"] == cb.empreinte()
    )
    assert len(cbt.lire_jsonl(run.tentatives)) == 3
    assert run.manifeste()["lots"][0]["cout_reel_usd"] > 0


def test_reessai_epuise(tmp_path):
    df = pd.DataFrame([ligne(id="jorf:A1")])
    dossier = tmp_path / CFG["codage"]["dossier"] / "t"
    dossier.mkdir(parents=True)
    df.to_parquet(dossier / "dispositions.parquet")
    run = cbt.Run(CFG, tmp_path, "t", "claude-haiku-5-5")
    c1, c2 = cbt.custom_id("jorf:A1"), cbt.custom_id("jorf:A1", 2)
    client = FauxClient({(c1, 1): "oups", (c2, 3): "toujours pas"})
    cbt.soumettre(client, CFG, run, None, 1, {})
    cbt.recuperer(client, CFG, run, approuve=1.0, depasser=False)
    assert cbt.lire_jsonl(run.resultats) == []
    cbt.recuperer(client, CFG, run, approuve=1.0, depasser=False)
    (final,) = cbt.lire_jsonl(run.resultats)
    assert final["valide"] is False and final["tentative"] == 2 and len(client.lots) == 2


def test_rapport_tableau_markdown():
    from src.coding.rapport_pilote import QUESTIONS, _md

    df = pd.crosstab(pd.Series(["1", "0", "1"], name="d"), pd.Series([1, 0, 2], name="i"))
    assert _md(df).splitlines()[0] == "| d | 0 | 1 | 2 |"
    assert QUESTIONS.count("\n1. ") == 1 and "12. Pilote" in QUESTIONS


def test_ids_ancrage_textes_articles_et_exclusions():
    from src.coding.pilote import ids_ancrage

    meta = pd.DataFrame(
        {"id": ["a1", "a2", "b1", "c1", "c2"], "texte_id": ["TA", "TA", "TB", "TC", "TC"]}
    )
    cfg = {
        "codage": {
            "ancrage": {"textes": ["TA"], "articles": ["c2"]},
            "pilote": {"exclure_ids": ["b1"]},
        }
    }
    assert ids_ancrage(meta, cfg) == ["a1", "a2", "b1", "c2"]
    cfg["codage"]["ancrage"] = None
    assert ids_ancrage(meta, cfg) == ["b1"]


def test_textes_d_ancrage_dans_la_config():
    from src.normalize.commun import charger_config

    a = charger_config()["codage"]["ancrage"]
    assert len(a["textes"]) == 13 and len(a["articles"]) == 3
    assert all(t.startswith("JORFTEXT") for t in a["textes"])
