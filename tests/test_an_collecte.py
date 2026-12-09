"""Tests du téléchargement idempotent (src/collect/an.py), sans accès réseau."""

import io
import zipfile

import requests
import responses

from src.collect import an

URL = "https://data.example.test/Scrutins.json.zip"
LUNDI = "Mon, 07 Dec 2026 11:16:33 GMT"
DIMANCHE = "Sun, 06 Dec 2026 09:00:00 GMT"
MARDI = "Tue, 08 Dec 2026 09:00:00 GMT"


def zip_octets(contenu: str = "{}") -> bytes:
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr("json/VT1.json", contenu)
    return tampon.getvalue()


def enregistrer(corps: bytes, last_modified: str, etag: str = '"a"') -> None:
    entetes = {"Last-Modified": last_modified, "ETag": etag}
    responses.head(URL, headers={**entetes, "Content-Length": str(len(corps))})
    responses.get(URL, body=corps, headers=entetes)


def nb_get() -> int:
    return sum(1 for c in responses.calls if c.request.method == "GET")


@responses.activate
def test_premier_telechargement_ecrit_fichier_et_manifeste(tmp_path):
    corps = zip_octets()
    enregistrer(corps, LUNDI)
    manifeste = {}
    r = an.telecharger(URL, tmp_path / "17" / "scrutins.zip", manifeste)
    assert r.statut == "telecharge"
    assert (tmp_path / "17" / "scrutins.zip").read_bytes() == corps
    entree = manifeste["17/scrutins.zip"]
    assert entree["last_modified"] == LUNDI and entree["taille"] == len(corps)
    assert len(entree["sha256"]) == 64 and "telecharge_le" in entree


@responses.activate
def test_fichier_inchange_pas_retelecharge(tmp_path):
    corps = zip_octets()
    enregistrer(corps, LUNDI)
    manifeste = {}
    chemin = tmp_path / "17" / "scrutins.zip"
    an.telecharger(URL, chemin, manifeste)
    r = an.telecharger(URL, chemin, manifeste)
    assert r.statut == "inchange"
    assert nb_get() == 1


@responses.activate
def test_version_plus_recente_retelechargee(tmp_path):
    chemin = tmp_path / "17" / "scrutins.zip"
    manifeste = {}
    enregistrer(zip_octets("{}"), LUNDI, '"a"')
    an.telecharger(URL, chemin, manifeste)
    responses.reset()
    nouveau = zip_octets('{"v": 2}')
    enregistrer(nouveau, MARDI, '"b"')
    r = an.telecharger(URL, chemin, manifeste)
    assert r.statut == "telecharge"
    assert chemin.read_bytes() == nouveau
    assert manifeste["17/scrutins.zip"]["etag"] == '"b"'


@responses.activate
def test_serveur_en_retard_ne_remplace_pas_version_recente(tmp_path):
    """Deux serveurs non synchronisés : une version plus ancienne n'écrase rien."""
    chemin = tmp_path / "17" / "scrutins.zip"
    manifeste = {}
    corps = zip_octets()
    enregistrer(corps, LUNDI, '"a"')
    an.telecharger(URL, chemin, manifeste)
    responses.reset()
    enregistrer(zip_octets('{"vieux": 1}'), DIMANCHE, '"z"')
    r = an.telecharger(URL, chemin, manifeste)
    assert r.statut == "inchange"
    assert chemin.read_bytes() == corps


@responses.activate
def test_fichier_local_altere_retelecharge(tmp_path):
    chemin = tmp_path / "17" / "scrutins.zip"
    manifeste = {}
    enregistrer(zip_octets(), LUNDI)
    an.telecharger(URL, chemin, manifeste)
    chemin.write_bytes(b"tronque")
    r = an.telecharger(URL, chemin, manifeste)
    assert r.statut == "telecharge"
    assert zipfile.is_zipfile(chemin)


@responses.activate
def test_archive_corrompue_rejetee_sans_fichier_partiel(tmp_path):
    chemin = tmp_path / "17" / "scrutins.zip"
    enregistrer(b"pas un zip", LUNDI)
    r = an.telecharger(URL, chemin, {})
    assert r.statut == "erreur"
    assert not chemin.exists()
    assert not chemin.with_suffix(".zip.part").exists()


@responses.activate
def test_reprise_apres_erreur_503(tmp_path, monkeypatch):
    monkeypatch.setattr(an.time, "sleep", lambda s: None)
    corps = zip_octets()
    responses.head(URL, status=503)
    enregistrer(corps, LUNDI)
    r = an.telecharger_avec_reprises(URL, tmp_path / "s.zip", {}, requests.Session(), essais=2)
    assert r.statut == "telecharge"


def test_cibles_construit_urls_depuis_config():
    config = an.charger_config()
    cibles = an.cibles(config, [15, 17], ["amendements"])
    attendu = [("15", "amendements.zip"), ("17", "amendements.zip")]
    assert [c[1].parts[-2:] for c in cibles] == attendu
    assert cibles[0][0].endswith("15/loi/amendements_legis/Amendements_XV.json.zip")
    assert all(c[0].startswith("https://data.assemblee-nationale.fr/") for c in cibles)


@responses.activate
def test_reprise_a_partir_du_fichier_partiel(tmp_path):
    corps = zip_octets('{"long": "' + "x" * 5000 + '"}')
    chemin = tmp_path / "17" / "scrutins.zip"
    chemin.parent.mkdir(parents=True)
    moitie = len(corps) // 2
    chemin.with_suffix(".zip.part").write_bytes(corps[:moitie])
    responses.head(URL, headers={"Last-Modified": LUNDI, "Content-Length": str(len(corps))})
    responses.get(
        URL,
        status=206,
        body=corps[moitie:],
        headers={"Content-Range": f"bytes {moitie}-{len(corps) - 1}/{len(corps)}"},
        match=[responses.matchers.header_matcher({"Range": f"bytes={moitie}-", "If-Range": LUNDI})],
    )
    manifeste = {}
    r = an.telecharger(URL, chemin, manifeste)
    assert r.statut == "telecharge"
    assert chemin.read_bytes() == corps
    assert manifeste["17/scrutins.zip"]["taille"] == len(corps)


@responses.activate
def test_reprise_refusee_recommence_depuis_le_debut(tmp_path):
    """Si la version a changé, le serveur ignore la plage (200) : on réécrit tout."""
    corps = zip_octets()
    chemin = tmp_path / "17" / "scrutins.zip"
    chemin.parent.mkdir(parents=True)
    chemin.with_suffix(".zip.part").write_bytes(b"debut d'une ancienne version")
    enregistrer(corps, LUNDI)
    r = an.telecharger(URL, chemin, {})
    assert r.statut == "telecharge" and chemin.read_bytes() == corps


def test_essais_avec_progres_ne_comptent_pas(tmp_path, monkeypatch):
    """Coupures répétées mais avec progrès : on continue au-delà de la limite d'essais."""
    monkeypatch.setattr(an.time, "sleep", lambda s: None)
    chemin = tmp_path / "f.zip"
    partiel = chemin.with_suffix(".zip.part")
    appels = []

    def faux_telecharger(url, chemin_, manifeste, session, par_plage=True):
        appels.append(1)
        if len(appels) < 5:
            with partiel.open("ab") as f:
                f.write(b"x")
            return an.Resultat(url, chemin_, "erreur")
        return an.Resultat(url, chemin_, "telecharge")

    monkeypatch.setattr(an, "telecharger", faux_telecharger)
    r = an.telecharger_avec_reprises(URL, chemin, {}, requests.Session(), essais=2)
    assert r.statut == "telecharge" and len(appels) == 5


def test_essais_sans_progres_limites(tmp_path, monkeypatch):
    monkeypatch.setattr(an.time, "sleep", lambda s: None)
    appels = []

    def echec(url, chemin_, manifeste, session, par_plage=True):
        appels.append(1)
        return an.Resultat(url, chemin_, "erreur")

    monkeypatch.setattr(an, "telecharger", echec)
    r = an.telecharger_avec_reprises(URL, tmp_path / "f.zip", {}, requests.Session(), essais=3)
    assert r.statut == "erreur" and len(appels) == 3


@responses.activate
def test_reprise_par_relecture_complete_saute_les_octets_recus(tmp_path):
    corps = zip_octets('{"long": "' + "y" * 5000 + '"}')
    chemin = tmp_path / "17" / "scrutins.zip"
    chemin.parent.mkdir(parents=True)
    chemin.with_suffix(".zip.part").write_bytes(corps[:1000])
    enregistrer(corps, LUNDI)
    r = an.telecharger(URL, chemin, {}, par_plage=False)
    assert r.statut == "telecharge" and chemin.read_bytes() == corps
    assert "Range" not in responses.calls[-1].request.headers


@responses.activate
def test_enregistrer_fichier_manuel(tmp_path):
    corps = zip_octets()
    source = tmp_path / "telecharge.xml"
    source.write_bytes(corps)
    responses.head(URL, headers={"Last-Modified": LUNDI, "Content-Length": str(len(corps))})
    manifeste = {}
    chemin = tmp_path / "16" / "comptes_rendus.zip"
    r = an.enregistrer_fichier(URL, source, chemin, manifeste)
    assert r.statut == "enregistre" and chemin.read_bytes() == corps
    assert manifeste["16/comptes_rendus.zip"]["origine"] == "téléchargement manuel"
    # Le script considère ensuite le fichier comme à jour.
    assert an.est_inchange(
        manifeste["16/comptes_rendus.zip"],
        an._signature(requests.structures.CaseInsensitiveDict({"Last-Modified": LUNDI})),
        chemin,
    )


@responses.activate
def test_enregistrer_fichier_avec_origine(tmp_path):
    corps = zip_octets()
    source = tmp_path / "copie.zip"
    source.write_bytes(corps)
    responses.head(URL, headers={"Last-Modified": LUNDI, "Content-Length": str(len(corps))})
    manifeste = {}
    chemin = tmp_path / "15" / "comptes_rendus.zip"
    origine = "Internet Archive (capture du 2026-04-26), vérifiée"
    r = an.enregistrer_fichier(URL, source, chemin, manifeste, origine=origine)
    assert r.statut == "enregistre"
    assert manifeste["15/comptes_rendus.zip"]["origine"] == origine


@responses.activate
def test_enregistrer_refuse_fichier_tronque(tmp_path):
    corps = zip_octets()
    source = tmp_path / "tronque.zip"
    source.write_bytes(corps[:-10])
    responses.head(URL, headers={"Last-Modified": LUNDI, "Content-Length": str(len(corps))})
    manifeste = {}
    r = an.enregistrer_fichier(URL, source, tmp_path / "16" / "c.zip", manifeste)
    assert r.statut == "erreur" and "tronqué" in r.message
    assert manifeste == {} and not (tmp_path / "16" / "c.zip").exists()


def _zip_miroir(chemin, uid="AMANR5L16PO1B1P0D1N000001"):
    with zipfile.ZipFile(chemin, "w") as z:
        z.writestr(f"amendements_xvi_opendata/PIONANR5L16B0001/{uid}.json", f'{{"uid": "{uid}"}}')


def test_importer_miroir(tmp_path):
    source = tmp_path / "Amendements_XVI_opendata.zip"
    _zip_miroir(source)
    manifeste = {}
    chemin = tmp_path / "raw" / "16" / "amendements.zip"
    r = an.importer_miroir(source, chemin, URL, manifeste)
    assert r.statut == "importe" and chemin.read_bytes() == source.read_bytes()
    entree = manifeste["16/amendements.zip"]
    assert entree["origine"].startswith("miroir Tricoteuses") and entree["url"] == URL
    # Sans date de version, le script retentera l'archive officielle.
    sig = {"etag": '"x"', "last_modified": LUNDI, "taille": 1}
    assert not an.est_inchange(entree, sig, chemin)


def test_importer_miroir_refuse_mauvaise_legislature(tmp_path):
    source = tmp_path / "x.zip"
    _zip_miroir(source, uid="AMANR5L15PO1B1P0D1N000001")
    manifeste = {}
    r = an.importer_miroir(source, tmp_path / "raw" / "16" / "amendements.zip", URL, manifeste)
    assert r.statut == "erreur" and manifeste == {}
