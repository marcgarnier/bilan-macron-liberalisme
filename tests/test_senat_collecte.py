"""Tests du téléchargement des données du Sénat (src/collect/senat.py), sans réseau."""

import logging

import responses

from src.collect import an, senat

BASE = "https://www.senat.fr/akomantoso"
LISTE = """<?xml version='1.0' encoding='UTF-8' ?><texts>
<text><url>{base}/tas26-025.akn.xml</url>
<lastModifiedDateTime>2026-11-12T15:45:42</lastModifiedDateTime></text>
<text><url>{base}/ppl25-483.akn.xml</url>
<lastModifiedDateTime>2026-03-10T09:00:00</lastModifiedDateTime></text>
</texts>"""


def config(tmp_path):
    return {
        "base_url": "https://data.senat.fr",
        "archives": {"dosleg": "data/dosleg/dosleg.zip", "ameli": "data/ameli/ameli.zip"},
        "akn_listes": {"adoptions": f"{BASE}/adoptions.xml"},
        "dossier_brut": str(tmp_path / "brut"),
        "delai_entre_requetes_s": 0,
        "essais": 1,
    }


def preparer_listes(tmp_path, texte=LISTE):
    listes = tmp_path / "brut" / "akn_listes"
    listes.mkdir(parents=True)
    (listes / "adoptions.xml").write_text(texte.format(base=BASE), encoding="utf-8")


def servir(nom: str, corps: bytes = b"<akomaNtoso/>") -> None:
    entetes = {"Last-Modified": "Thu, 12 Nov 2026 14:45:42 GMT", "ETag": '"x"'}
    responses.head(f"{BASE}/{nom}", headers={**entetes, "Content-Length": str(len(corps))})
    responses.get(f"{BASE}/{nom}", body=corps, headers=entetes)


def test_cibles_archives(tmp_path):
    cibles = senat.cibles_archives(config(tmp_path), ["dosleg", "akn"])
    assert cibles == [
        ("https://data.senat.fr/data/dosleg/dosleg.zip", tmp_path / "brut" / "dosleg.zip")
    ]


def test_session_sans_compression():
    """www.senat.fr compresse à la volée : sans `identity`, la taille annoncée serait fausse."""
    assert senat._session().headers["Accept-Encoding"] == "identity"


def test_a_jour(tmp_path):
    f = tmp_path / "t.akn.xml"
    f.write_bytes(b"abc")
    entree = {"taille": 3, "liste_modifie_le": "2026-11-12T15:45:42"}
    assert senat.a_jour(entree, f, "2026-11-12T15:45:42")
    assert not senat.a_jour(entree, f, "2026-11-20T08:00:00")  # modifié depuis
    assert not senat.a_jour({**entree, "taille": 4}, f, "2026-11-12T15:45:42")  # tronqué
    assert not senat.a_jour(None, f, "2026-11-12T15:45:42")
    assert not senat.a_jour(entree, tmp_path / "absent.xml", "2026-11-12T15:45:42")


@responses.activate
def test_telecharger_akn_puis_rien_au_second_passage(tmp_path, monkeypatch):
    monkeypatch.setattr(senat.time, "sleep", lambda s: None)
    preparer_listes(tmp_path)
    servir("tas26-025.akn.xml")
    servir("ppl25-483.akn.xml")
    cfg, manifeste = config(tmp_path), {}
    r1 = senat.telecharger_akn(cfg, manifeste, senat._session())
    assert sorted(r.statut for r in r1) == ["telecharge", "telecharge"]
    assert manifeste["akn/tas26-025.akn.xml"]["liste_modifie_le"] == "2026-11-12T15:45:42"
    appels = len(responses.calls)
    r2 = senat.telecharger_akn(cfg, manifeste, senat._session())
    assert [r.statut for r in r2] == ["inchange", "inchange"]
    assert len(responses.calls) == appels  # aucune requête : la liste suffit


@responses.activate
def test_texte_modifie_dans_la_liste_est_retelecharge(tmp_path, monkeypatch):
    monkeypatch.setattr(senat.time, "sleep", lambda s: None)
    preparer_listes(tmp_path)
    servir("tas26-025.akn.xml")
    servir("ppl25-483.akn.xml")
    cfg, manifeste = config(tmp_path), {}
    senat.telecharger_akn(cfg, manifeste, senat._session())
    (tmp_path / "brut" / "akn_listes" / "adoptions.xml").write_text(
        LISTE.format(base=BASE).replace("2026-11-12T15:45:42", "2026-12-01T10:00:00"),
        encoding="utf-8",
    )
    responses.replace(
        responses.HEAD,
        f"{BASE}/tas26-025.akn.xml",
        headers={"Last-Modified": "Tue, 01 Dec 2026 09:00:00 GMT", "Content-Length": "13"},
    )
    responses.replace(
        responses.GET,
        f"{BASE}/tas26-025.akn.xml",
        body=b"<akomaNtoso/>",
        headers={"Last-Modified": "Tue, 01 Dec 2026 09:00:00 GMT"},
    )
    r = senat.telecharger_akn(cfg, manifeste, senat._session(), noms={"tas26-025.akn.xml"})
    assert [x.statut for x in r] == ["telecharge"]
    assert manifeste["akn/tas26-025.akn.xml"]["liste_modifie_le"] == "2026-12-01T10:00:00"


def test_entrees_listes_garde_la_date_la_plus_recente(tmp_path):
    preparer_listes(tmp_path)
    (tmp_path / "brut" / "akn_listes" / "depots.xml").write_text(
        LISTE.format(base=BASE).replace("2026-03-10T09:00:00", "2026-04-01T00:00:00"),
        encoding="utf-8",
    )
    entrees = senat.entrees_listes(tmp_path / "brut" / "akn_listes")
    assert entrees["ppl25-483.akn.xml"]["modifie_le"] == "2026-04-01T00:00:00"


def test_journal_partage_ecrit_les_messages_d_an(tmp_path):
    journal = tmp_path / "senat.log"
    senat.configurer_journal(journal)
    try:
        with senat.journal_partage():
            an.log.info("message du téléchargeur commun")
        an.log.info("hors contexte")
        for h in senat.log.handlers:
            h.flush()
        contenu = journal.read_text(encoding="utf-8")
        assert "message du téléchargeur commun" in contenu
        assert "hors contexte" not in contenu
    finally:
        for h in list(senat.log.handlers):
            if getattr(h, "baseFilename", None) == str(journal):
                senat.log.removeHandler(h)
                h.close()
    assert all(getattr(h, "baseFilename", None) != str(journal) for h in an.log.handlers)
    assert logging.getLogger("collecte_senat") is senat.log
