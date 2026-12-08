"""Tests du collecteur JORF/LEGI (src/collect/jorf.py, jorf_parse.py), sans réseau.

Extraits fixes : le décret n° 2026-1119 du 3 décembre 2026 (14 articles, 5 sections) tel
que publié dans l'archive quotidienne JORF du 2026-12-07, et trois versions d'articles
consolidés de l'archive LEGI du même jour (voir tests/fixtures/jorf/README.md).
"""

import io
import tarfile
from pathlib import Path

import pyarrow.parquet as pq

from src.collect import jorf, jorf_parse

FIX = Path(__file__).parent / "fixtures" / "jorf"
DECRET = "JORFTEXT000055194411"
DECRET_MODIFICATEUR = "JORFTEXT000055137503"  # décret dont seule la trace LEGI est fournie
CONFIG = {
    "natures": ["LOI", "LOI_ORGANIQUE", "LOI_CONSTIT", "ORDONNANCE", "DECRET"],
    "liens_modification": [
        "MODIFIE",
        "MODIFICATION",
        "CREE",
        "CREATION",
        "ABROGE",
        "ABROGATION",
        "TRANSFERE",
        "DEPLACE",
    ],
}
TYPES = set(CONFIG["liens_modification"])

PAGE = """<a href="Freemium_jorf_global_20261108-140000.tar.gz">x</a>
<a href="Freemium_jorf_global_20261008-140000.tar.gz">x</a>
<a href="JORF_20261001-210000.tar.gz">x</a>
<a href="JORF_20261108-210452.tar.gz">x</a>
<a href="JORF_20261207-212957.tar.gz">x</a>
<a href="Freemium_legi_global_20261108-140000.tar.gz">x</a>
<a href="LEGI_20261109-212854.tar.gz">x</a>"""


# --------------------------------------------------------------------------------------
# Inventaire des archives
# --------------------------------------------------------------------------------------


def test_lister_archives_globale_recente_et_quotidiennes_suivantes():
    globale, quotidiennes = jorf.lister_archives(PAGE, "JORF")
    assert globale == "Freemium_jorf_global_20261108-140000.tar.gz"
    assert quotidiennes == ["JORF_20261108-210452.tar.gz", "JORF_20261207-212957.tar.gz"]
    assert jorf.lister_archives(PAGE, "LEGI") == (
        "Freemium_legi_global_20261108-140000.tar.gz",
        ["LEGI_20261109-212854.tar.gz"],
    )


def test_archives_locales_ignore_les_quotidiennes_anterieures(tmp_path):
    for nom in [
        "JORF_20261001-210000.tar.gz",
        "Freemium_jorf_global_20261108-140000.tar.gz",
        "JORF_20261207-212957.tar.gz",
        "JORF_20261108-210452.tar.gz",
    ]:
        (tmp_path / nom).write_bytes(b"")
    assert [p.name for p in jorf.archives_locales(tmp_path)] == [
        "Freemium_jorf_global_20261108-140000.tar.gz",
        "JORF_20261108-210452.tar.gz",
        "JORF_20261207-212957.tar.gz",
    ]


def test_archives_locales_sans_globale(tmp_path):
    for nom in ["JORF_20261207-212957.tar.gz", "JORF_20261108-210452.tar.gz"]:
        (tmp_path / nom).write_bytes(b"")
    assert [p.name for p in jorf.archives_locales(tmp_path)] == [
        "JORF_20261108-210452.tar.gz",
        "JORF_20261207-212957.tar.gz",
    ]


# --------------------------------------------------------------------------------------
# Texte brut
# --------------------------------------------------------------------------------------


def test_html_en_texte():
    fragment = "<p>\n<br/>Premier alinéa&#160;;</p><p>Second alinéa : article 375‑1</p>"
    assert jorf_parse.html_en_texte(fragment) == ("Premier alinéa ;\nSecond alinéa : article 375-1")
    assert jorf_parse.html_en_texte("<p></p>") is None
    assert jorf_parse.html_en_texte(None) is None


# --------------------------------------------------------------------------------------
# JORF
# --------------------------------------------------------------------------------------


def lire_fixture(mois=None):
    periode = jorf_parse.Periode(CONFIG["natures"], "2017-05-14", mois)
    return jorf_parse.lire_jorf([FIX / "JORF"], periode)


def test_texte_du_decret():
    jorf_ = lire_fixture()
    t = jorf_["texte"][DECRET]
    assert t["nature"] == "DECRET"
    assert t["nor"] == "ARMH2632023D"
    assert t["num"] == "2026-1119"
    assert t["date_texte"] == "2026-12-03"
    assert t["date_publi"] == "2026-12-05"
    assert t["titre_complet"].startswith("Décret n° 2026-1119 du 3 décembre 2026")
    assert "Vu le code de la défense" in t["visas"] or "Sur le rapport" in t["visas"]
    assert t["signataires"]


def test_articles_ordonnes_avec_sections():
    j = lire_fixture()
    articles = jorf_parse.ordonner_articles(j["texte"], j["struct"], j["section"], j["article"])
    assert len(articles) == 14
    assert [a["ordre"] for a in articles] == list(range(1, 15))
    assert articles[0]["num"] == "1"
    assert all(a["nor"] == "ARMH2632023D" for a in articles)
    assert sum(1 for a in articles if a["divisions"]) >= 10  # rangés dans les sections
    a2 = next(a for a in articles if a["id"] == "JORFARTI000055194418")
    assert a2["texte"].startswith("Dans le cadre des parcours définis à l'article 1er")
    assert a2["ids_legi"] == ["LEGIARTI000055195969"]


def test_filtre_du_mois_et_des_natures():
    assert lire_fixture("2026-11")["texte"] == {}
    assert DECRET in lire_fixture("2026-12")["texte"]
    periode = jorf_parse.Periode(["LOI"], "2017-05-14")
    assert jorf_parse.lire_jorf([FIX / "JORF"], periode)["article"] == {}


# --------------------------------------------------------------------------------------
# Archives : flux, préfixe horodaté, suppressions, priorité de la plus récente
# --------------------------------------------------------------------------------------


def archive(chemin: Path, fichiers: dict[str, bytes], suppressions: list[str] = ()) -> Path:
    with tarfile.open(chemin, "w:gz") as tar:
        contenu = dict(fichiers)
        if suppressions:
            contenu["20261207-212957/jorf/liste_suppression_jorf.dat"] = "\n".join(
                suppressions
            ).encode()
        for nom, octets in contenu.items():
            info = tarfile.TarInfo(nom)
            info.size = len(octets)
            tar.addfile(info, io.BytesIO(octets))
    return chemin


def fichiers_decret(prefixe: str) -> dict[str, bytes]:
    return {
        f"{prefixe}/{p.relative_to(FIX / 'JORF').as_posix()}": p.read_bytes()
        for p in (FIX / "JORF").rglob("*.xml")
    }


def test_archive_en_flux_et_suppression(tmp_path):
    a1 = archive(tmp_path / "JORF_20261205-210000.tar.gz", fichiers_decret("20261205-210000"))
    chemin_art = (
        next(n for n in fichiers_decret("x") if n.endswith("JORFARTI000055194418.xml"))
        .removeprefix("x/")
        .removesuffix(".xml")
    )
    a2 = archive(tmp_path / "JORF_20261207-212957.tar.gz", {}, [chemin_art])
    periode = jorf_parse.Periode(CONFIG["natures"], "2017-05-14")
    seul = jorf_parse.lire_jorf([a1], periode)
    assert len(seul["article"]) == 14
    avec_suppression = jorf_parse.lire_jorf([a1, a2], periode)
    assert len(avec_suppression["article"]) == 13
    assert "JORFARTI000055194418" not in avec_suppression["article"]


def test_version_la_plus_recente_l_emporte(tmp_path):
    chemin, octets = next(
        (n, o)
        for n, o in fichiers_decret("p").items()
        if n.endswith(f"version/JORF/TEXT/00/00/55/19/44/{DECRET}.xml")
    )
    nouveau = octets.replace(b"<MINISTERE>", b"<MINISTERE>NOUVEAU ")
    a1 = archive(tmp_path / "JORF_1.tar.gz", {chemin.replace("p/", "20261205-210000/"): octets})
    a2 = archive(tmp_path / "JORF_2.tar.gz", {chemin.replace("p/", "20261206-210000/"): nouveau})
    periode = jorf_parse.Periode(CONFIG["natures"], "2017-05-14")
    t = jorf_parse.lire_jorf([a1, a2], periode)["texte"][DECRET]
    assert t["ministere"].startswith("NOUVEAU")


# --------------------------------------------------------------------------------------
# LEGI : avant / après
# --------------------------------------------------------------------------------------


def test_modification_avant_apres():
    apres, avant = jorf_parse.lire_legi([FIX / "LEGI"], {DECRET_MODIFICATEUR}, TYPES)
    assert set(apres) == {"LEGIARTI000055141954"}
    assert set(avant) == {"LEGIARTI000042922291"}
    modifs, versions = jorf_parse.tables_legi(apres, avant, {DECRET_MODIFICATEUR}, TYPES)
    (m,) = modifs
    assert m["typelien"] == "MODIFIE"
    assert m["num_article_jorf"] == "52"
    assert m["titre_texte_legi"] == "Code de commerce"
    assert m["num_article_legi"] == "R22-10-20"
    assert m["id_version_avant"] == "LEGIARTI000042922291"
    assert m["id_version_apres"] == "LEGIARTI000055141954"
    textes = {v["id"]: v["texte"] for v in versions}
    assert textes["LEGIARTI000042922291"] and textes["LEGIARTI000055141954"]
    assert textes["LEGIARTI000042922291"] != textes["LEGIARTI000055141954"]


def test_abrogation_garde_le_texte_d_avant():
    apres, avant = jorf_parse.lire_legi([FIX / "LEGI"], {DECRET}, TYPES)
    modifs, _ = jorf_parse.tables_legi(apres, avant, {DECRET}, TYPES)
    (m,) = modifs
    assert m["typelien"] == "ABROGE"
    assert m["num_article_jorf"] == "12"
    assert m["id_version_avant"] == "LEGIARTI000006231464"
    assert m["id_version_apres"] is None
    assert m["date_effet"] == "2027-01-01"


def test_texte_hors_corpus_ignore():
    apres, avant = jorf_parse.lire_legi([FIX / "LEGI"], {"JORFTEXT000000000001"}, TYPES)
    assert apres == {} and avant == {}


# --------------------------------------------------------------------------------------
# Chaîne complète : échantillon puis Parquet
# --------------------------------------------------------------------------------------


def test_echantillon_puis_parquet(tmp_path):
    brut = tmp_path / "brut"
    (brut / "JORF").mkdir(parents=True)
    (brut / "LEGI").mkdir()
    archive(brut / "JORF" / "JORF_20261207-212957.tar.gz", fichiers_decret("20261207-212957"))
    archive(
        brut / "LEGI" / "LEGI_20261207-212957.tar.gz",
        {
            f"20261207-212957/{p.relative_to(FIX / 'LEGI').as_posix()}": p.read_bytes()
            for p in (FIX / "LEGI").rglob("*.xml")
        },
    )
    resume = jorf_parse.extraire_echantillon(
        CONFIG, "2026-12", "2017-05-14", brut=brut, dest=tmp_path / "ech"
    )
    assert resume[0].startswith("JORF : article 14")
    assert "1 versions liées" in resume[1]
    sortie = tmp_path / "interim"
    resume = jorf_parse.parser_vers(tmp_path / "ech", sortie, CONFIG, "2017-05-14")
    assert resume[0] == "JORF : 1 textes, 14 articles"
    assert pq.read_table(sortie / "articles.parquet").num_rows == 14
    modifs = pq.read_table(sortie / "legi_modifications.parquet").to_pylist()
    assert [m["typelien"] for m in modifs] == ["ABROGE"]
    assert pq.read_table(sortie / "textes.parquet").to_pylist()[0]["nb_articles"] == 14
