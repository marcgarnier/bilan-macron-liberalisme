"""Tests du lecteur de dumps PostgreSQL (src/collect/pgdump.py)."""

import zipfile
from datetime import datetime
from pathlib import Path

import pyarrow.parquet as pq

from src.collect import pgdump

FIX = Path(__file__).parent / "fixtures" / "senat"

DUMP = """--
-- PostgreSQL database dump
--

SET client_encoding = 'UTF8';

CREATE TABLE txt (
    id integer NOT NULL,
    "int" character varying(720),
    code character(6),
    sesann numeric(4,0),
    datdep timestamp without time zone,
    taux numeric(5,2),
    actif boolean DEFAULT false NOT NULL
);

CREATE TABLE ref (
    cod character(1) NOT NULL,
    lib text
);

COPY txt (id, "int", code, sesann, datdep, taux, actif) FROM stdin;
1\tProjet de loi\\tavec tabulation\tA     \t2025\t2026-03-02 00:00:00\t1.50\tt
2\t\\N\tB     \t2025\t2026-04-10 14:44:17\t\\N\tf
3\tLigne\\nsur deux\tC     \t2026\t\\N\t2\tt
\\.

COPY ref (cod, lib) FROM stdin;
F\tFavorable
D\tDéfavorable
\\.
"""


def ecrire(tmp_path: Path, texte: str = DUMP, encodage: str = "utf-8") -> Path:
    chemin = tmp_path / "base.sql"
    chemin.write_bytes(texte.encode(encodage))
    return chemin


def test_decoder_champ():
    assert pgdump.decoder_champ(r"\N") is None
    assert pgdump.decoder_champ(r"a\tb\nc\\d") == "a\tb\nc\\d"
    assert pgdump.decoder_champ(r"caf\351") == "café"
    assert pgdump.decoder_champ("") == ""


def test_encoder_est_l_inverse_de_decoder():
    for valeur in ["a\tb", "ligne\nsuite", "barre \\ oblique", None, "simple"]:
        assert pgdump.decoder_champ(pgdump.encoder_champ(valeur)) == valeur


def test_schema_et_blocs(tmp_path):
    with pgdump.ouvrir(ecrire(tmp_path)) as f:
        dump = pgdump.Dump(f)
        blocs = {t: (cols, list(lignes)) for t, cols, lignes in dump.blocs()}
    assert dump.schemas["txt"]["int"] == "character varying(720)"  # nom de colonne entre guillemets
    assert dump.schemas["txt"]["actif"].startswith("boolean")
    cols, lignes = blocs["txt"]
    assert cols == ["id", "int", "code", "sesann", "datdep", "taux", "actif"]
    assert lignes[0][1] == "Projet de loi\tavec tabulation"
    assert lignes[1][1] is None
    assert len(blocs["ref"][1]) == 2


def test_vers_parquet_types(tmp_path):
    comptes = pgdump.vers_parquet(ecrire(tmp_path), tmp_path / "pq")
    assert comptes == {"txt": 3, "ref": 2}
    t = pq.read_table(tmp_path / "pq" / "txt.parquet")
    types = {f.name: str(f.type) for f in t.schema}
    assert types["id"] == "int64"
    assert types["sesann"] == "int64"  # numeric(4,0) : entier
    assert types["taux"] == "double"
    assert types["datdep"] == "timestamp[ms]"
    assert types["actif"] == "bool"
    lignes = t.to_pylist()
    assert lignes[0]["code"] == "A"  # character(6) dé-bourré
    assert lignes[0]["datdep"] == datetime(2026, 3, 2)
    assert lignes[2]["int"] == "Ligne\nsur deux"
    assert [x["actif"] for x in lignes] == [True, False, True]


def test_vers_parquet_filtre_et_selection(tmp_path):
    comptes = pgdump.vers_parquet(
        ecrire(tmp_path), tmp_path / "pq", tables=["txt"], filtres={"txt": lambda r: r["id"] > 1}
    )
    assert comptes == {"txt": 2}
    assert not (tmp_path / "pq" / "ref.parquet").exists()


def test_table_vide_donne_un_parquet_vide(tmp_path):
    comptes = pgdump.vers_parquet(
        ecrire(tmp_path), tmp_path / "pq", filtres={"ref": lambda r: False}
    )
    assert comptes["ref"] == 0
    assert pq.read_table(tmp_path / "pq" / "ref.parquet").num_rows == 0


def test_encodage_latin1_dans_un_zip(tmp_path):
    """Ameli est un dump LATIN1 dans un ZIP ; l'encodage est lu dans `SET client_encoding`."""
    texte = DUMP.replace("'UTF8'", "'LATIN1'")
    archive = tmp_path / "ameli.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("var/opt/opendata/ameli.sql", texte.encode("latin-1"))
    tables = pgdump.lire_tables(archive, ["ref"])
    assert tables["ref"][1]["lib"] == "Défavorable"


def test_lire_tables_retire_le_bourrage(tmp_path):
    tables = pgdump.lire_tables(ecrire(tmp_path), ["txt"])
    assert [r["code"] for r in tables["txt"]] == ["A", "B", "C"]


def test_dump_reduit_relisible(tmp_path):
    source = ecrire(tmp_path)
    sortie = tmp_path / "reduit.sql"
    comptes = pgdump.ecrire_dump_reduit(
        source, sortie, {"txt": lambda r: r["datdep"] and r["datdep"].startswith("2026-03")}
    )
    assert comptes == {"txt": 1, "ref": 2}  # `ref` absente des filtres : recopiée en entier
    tables = pgdump.lire_tables(sortie, ["txt", "ref"])
    assert [r["id"] for r in tables["txt"]] == ["1"]
    assert len(tables["ref"]) == 2
    # Le dump réduit garde les types : la conversion Parquet donne le même schéma
    pgdump.vers_parquet(sortie, tmp_path / "pq")
    assert str(pq.read_table(tmp_path / "pq" / "txt.parquet").schema.field("datdep").type) == (
        "timestamp[ms]"
    )
