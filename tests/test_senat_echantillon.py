"""Tests des règles d'échantillonnage du Sénat (src/collect/senat_parse.py).

Mini-dumps au format de Dosleg et d'Ameli (colonnes réduites aux clés utiles).
"""

from src.collect import pgdump, senat_parse

AMELI = """SET client_encoding = 'UTF8';
CREATE TABLE amd (
    id integer NOT NULL,
    txtid integer,
    datdep timestamp without time zone
);
CREATE TABLE txt_ameli (
    id integer NOT NULL,
    doslegsignet character varying(48)
);
CREATE TABLE amdsen (
    amdid integer NOT NULL,
    senid integer
);
COPY amd (id, txtid, datdep) FROM stdin;
1\t10\t2026-03-04 10:00:00
2\t10\t2026-02-27 10:00:00
3\t11\t2026-04-01 10:00:00
\\.
COPY txt_ameli (id, doslegsignet) FROM stdin;
10\tpjl25-400
11\tppl25-500
\\.
COPY amdsen (amdid, senid) FROM stdin;
1\t7
2\t7
3\t8
\\.
"""

DOSLEG = """SET client_encoding = 'UTF8';
CREATE TABLE loi (
    loicod character(12) NOT NULL,
    signet character varying(36),
    date_loi timestamp without time zone
);
CREATE TABLE lecture (
    lecidt integer NOT NULL,
    loicod character(12)
);
CREATE TABLE lecass (
    lecassidt character(12) NOT NULL,
    lecidt integer
);
CREATE TABLE texte (
    texcod integer NOT NULL,
    lecassidt character(12),
    texurl character varying(512),
    txtoritxtdat timestamp without time zone
);
CREATE TABLE lecassrap (
    lecassidt character(12),
    rapcod integer
);
CREATE TABLE scr (
    sesann integer,
    scrnum integer,
    scrdat timestamp without time zone
);
CREATE TABLE evtsea (
    evtseacle integer,
    loicod character(12)
);
COPY loi (loicod, signet, date_loi) FROM stdin;
L1          \tpjl25-400\t\\N
L2          \tppl25-600\t2026-03-20 00:00:00
L3          \tppl25-700\t\\N
L4          \tppl25-800\t\\N
\\.
COPY lecture (lecidt, loicod) FROM stdin;
100\tL1
200\tL2
300\tL3
400\tL4
\\.
COPY lecass (lecassidt, lecidt) FROM stdin;
A100        \t100
A300        \t300
A400        \t400
\\.
COPY texte (texcod, lecassidt, texurl, txtoritxtdat) FROM stdin;
1\tA100        \tpjl25-400.html\t2026-01-10 00:00:00
2\tA300        \tppl25-700.html\t2026-03-12 00:00:00
3\tA300        \thttps://www.assemblee-nationale.fr/dyn/17/textes/x.pdf\t2026-03-13 00:00:00
4\tA400        \tppl25-800.html\t2025-11-02 00:00:00
\\.
COPY lecassrap (lecassidt, rapcod) FROM stdin;
A300        \t55
\\.
COPY scr (sesann, scrnum, scrdat) FROM stdin;
2025\t90\t2026-03-11 00:00:00
2025\t91\t2026-04-02 00:00:00
\\.
COPY evtsea (evtseacle, loicod) FROM stdin;
\\.
"""


def ecrire(tmp_path, nom, texte):
    chemin = tmp_path / f"{nom}.sql"
    chemin.write_text(texte, encoding="utf-8")
    return chemin


def test_ameli_amendements_du_mois_et_dependances(tmp_path):
    source = ecrire(tmp_path, "ameli", AMELI)
    garder, signets = senat_parse.filtres_ameli(source, "2026-03")
    assert signets == {"pjl25-400"}
    comptes = pgdump.ecrire_dump_reduit(source, tmp_path / "reduit.sql", garder)
    assert comptes == {"amd": 1, "txt_ameli": 1, "amdsen": 1}


def test_dosleg_dossiers_retenus(tmp_path):
    source = ecrire(tmp_path, "dosleg", DOSLEG)
    garder, akn = senat_parse.filtres_dosleg(source, "2026-03", {"pjl25-400"})
    t = pgdump.lire_tables(source, ["loi", "texte", "scr"])
    lois = {r["loicod"] for r in t["loi"] if garder["loi"](r)}
    # L1 : amendement de l'échantillon ; L2 : promulguée dans le mois ; L3 : texte du mois
    assert lois == {"L1", "L2", "L3"}
    textes = {r["texcod"] for r in t["texte"] if garder["texte"](r)}
    assert textes == {"1", "2", "3"}  # tous les textes des dossiers retenus
    assert {r["scrnum"] for r in t["scr"] if garder["scr"](r)} == {"90"}
    # Seuls les textes du Sénat datés du mois donnent un fichier Akoma Ntoso
    assert akn == {"ppl25-700.akn.xml"}


def test_dump_reduit_dosleg_reparsable(tmp_path):
    source = ecrire(tmp_path, "dosleg", DOSLEG)
    garder, _ = senat_parse.filtres_dosleg(source, "2026-03", set())
    pgdump.ecrire_dump_reduit(source, tmp_path / "ech" / "dosleg.sql", garder)
    resume = senat_parse.parser_vers(tmp_path / "ech", tmp_path / "pq")
    assert resume[0].startswith("dosleg : 7 tables")
    assert resume[1] == f"ameli : absent de {tmp_path / 'ech'}"
