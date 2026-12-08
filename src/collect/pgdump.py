"""Lecture des dumps PostgreSQL en texte (pg_dump sans option -Fc) sans serveur PostgreSQL.

Le Sénat publie ses bases (Dosleg, Ameli) sous cette forme : des `CREATE TABLE` qui
donnent les types des colonnes, puis un bloc `COPY table (colonnes) FROM stdin;` par table,
une ligne par enregistrement, champs séparés par des tabulations, `\\N` pour NULL, et
terminé par une ligne `\\.`.

Ce module lit ces blocs en flux (sans tout charger en mémoire), convertit les valeurs selon
le type déclaré, écrit une table Parquet par table SQL et sait réécrire un dump réduit
(même format) pour l'échantillon.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

TAILLE_LOT = 50_000

_RE_CREATE = re.compile(r"^CREATE TABLE (?:\w+\.)?(\w+) \($")
_RE_COLONNE = re.compile(r'^\s+"?(\w+)"? (.+?)(?: NOT NULL)?(?: DEFAULT .+?)?,?$')
_RE_COPY = re.compile(r"^COPY (?:\w+\.)?(\w+) \((.*)\) FROM stdin;$")
_ECHAPPEMENTS = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "v": "\v", "\\": "\\"}
_RE_ECHAPPEMENT = re.compile(r"\\(?:([0-7]{1,3})|x([0-9a-fA-F]{1,2})|(.))")


def _remplacer(m: re.Match) -> str:
    if m.group(1):
        return chr(int(m.group(1), 8))
    if m.group(2):
        return chr(int(m.group(2), 16))
    return _ECHAPPEMENTS.get(m.group(3), m.group(3))


def decoder_champ(brut: str) -> str | None:
    """Décode un champ du format texte de COPY (`\\N` = NULL, échappements à la C)."""
    if brut == r"\N":
        return None
    return _RE_ECHAPPEMENT.sub(_remplacer, brut) if "\\" in brut else brut


def encoder_champ(valeur: str | None) -> str:
    """Inverse de `decoder_champ` (utilisé pour écrire un dump réduit)."""
    if valeur is None:
        return r"\N"
    return (
        valeur.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")
    )


def decouper_ligne(ligne: str) -> list[str | None]:
    return [decoder_champ(c) for c in ligne.rstrip("\r\n").split("\t")]


# --------------------------------------------------------------------------------------
# Types
# --------------------------------------------------------------------------------------


_ENTIERS = ("integer", "smallint", "bigint", "serial")
_RE_NUMERIC_ENTIER = re.compile(r"^numeric\(\d+(?:,\s*0)?\)")


def _est_entier(t: str) -> bool:
    """Entiers SQL, y compris `numeric(n)` et `numeric(n,0)` (années de session…)."""
    return t.startswith(_ENTIERS) or bool(_RE_NUMERIC_ENTIER.match(t))


def type_arrow(type_sql: str) -> pa.DataType:
    t = type_sql.lower()
    if _est_entier(t):
        return pa.int64()
    if t.startswith(("numeric", "real", "double", "decimal")):
        return pa.float64()
    if t.startswith("timestamp"):
        return pa.timestamp("ms")  # Parquet ne connaît pas la seconde comme unité
    if t.startswith("date"):
        return pa.date32()
    if t.startswith("boolean"):
        return pa.bool_()
    return pa.string()


def convertir(valeur: str | None, type_sql: str):
    """Convertit une valeur texte selon son type SQL ; les `character(n)` sont dé-bourrés."""
    if valeur is None:
        return None
    t = type_sql.lower()
    if _est_entier(t):
        return int(valeur)
    if t.startswith(("numeric", "real", "double", "decimal")):
        return float(valeur)
    if t.startswith("timestamp"):
        return datetime.fromisoformat(valeur[:19])
    if t.startswith("date"):
        return date.fromisoformat(valeur[:10])
    if t.startswith("boolean"):
        return valeur in ("t", "true")
    if t.startswith("character(") or t == "character" or t.startswith("char("):
        return valeur.rstrip(" ")
    return valeur


# --------------------------------------------------------------------------------------
# Lecture
# --------------------------------------------------------------------------------------


_RE_ENCODAGE = re.compile(rb"SET client_encoding = '([\w-]+)';")
_ENCODAGES = {"UTF8": "utf-8", "LATIN1": "latin-1", "WIN1252": "cp1252", "SQL_ASCII": "latin-1"}


def encodage(debut: bytes) -> str:
    """Encodage déclaré par `SET client_encoding` en tête du dump (Ameli : LATIN1)."""
    m = _RE_ENCODAGE.search(debut)
    return _ENCODAGES.get(m.group(1).decode().upper(), "utf-8") if m else "utf-8"


@contextmanager
def ouvrir(source: Path):
    """Ouvre un dump en texte, qu'il soit nu (`.sql`) ou dans un ZIP à un seul membre."""
    if source.suffix == ".zip":
        with zipfile.ZipFile(source) as z:
            (membre,) = [n for n in z.namelist() if n.endswith(".sql")]
            with z.open(membre) as brut:
                enc = encodage(brut.peek(4096)[:4096])
                yield io.TextIOWrapper(brut, encoding=enc, newline="\n")
    else:
        with source.open("rb") as brut:
            enc = encodage(brut.read(4096))
        with source.open(encoding=enc, newline="\n") as f:
            yield f


class Dump:
    """Parcours d'un dump : schéma des tables puis lignes de chaque bloc COPY."""

    def __init__(self, lignes: Iterable[str]):
        self._lignes = iter(lignes)
        self.schemas: dict[str, dict[str, str]] = {}

    def blocs(self) -> Iterator[tuple[str, list[str], Iterator[list[str | None]]]]:
        """Produit (table, colonnes, itérateur des enregistrements décodés).

        L'itérateur d'un bloc doit être consommé (ou abandonné) avant de passer au suivant.
        """
        table_en_cours: str | None = None
        for ligne in self._lignes:
            if table_en_cours is None:
                m = _RE_CREATE.match(ligne.rstrip("\r\n"))
                if m:
                    table_en_cours = m.group(1)
                    self.schemas[table_en_cours] = {}
                    continue
            else:
                if ligne.startswith(");"):
                    table_en_cours = None
                    continue
                m = _RE_COLONNE.match(ligne.rstrip("\r\n"))
                if m and not m.group(1).upper() == "CONSTRAINT":
                    self.schemas[table_en_cours][m.group(1)] = m.group(2)
                continue
            m = _RE_COPY.match(ligne.rstrip("\r\n"))
            if m:
                colonnes = [c.strip().strip('"') for c in m.group(2).split(",")]
                bloc = self._lire_bloc()
                yield m.group(1), colonnes, bloc
                for _ in bloc:  # vider ce qui n'a pas été lu
                    pass

    def _lire_bloc(self) -> Iterator[list[str | None]]:
        for ligne in self._lignes:
            if ligne.startswith("\\."):
                return
            yield decouper_ligne(ligne)


# --------------------------------------------------------------------------------------
# Écriture Parquet
# --------------------------------------------------------------------------------------


Filtre = Callable[[dict], bool]


def vers_parquet(
    source: Path,
    sortie: Path,
    tables: Iterable[str] | None = None,
    filtres: dict[str, Filtre] | None = None,
) -> dict[str, int]:
    """Écrit `sortie/<table>.parquet` pour chaque table (toutes si `tables` est None).

    `filtres[table](enregistrement)` permet de ne garder qu'une partie des lignes.
    Renvoie le nombre de lignes écrites par table.
    """
    sortie.mkdir(parents=True, exist_ok=True)
    voulues = set(tables) if tables is not None else None
    filtres = filtres or {}
    comptes: dict[str, int] = {}
    with ouvrir(source) as f:
        dump = Dump(f)
        for table, colonnes, lignes in dump.blocs():
            if voulues is not None and table not in voulues:
                continue
            types = dump.schemas.get(table, {})
            schema = pa.schema([(c, type_arrow(types.get(c, "text"))) for c in colonnes])
            filtre = filtres.get(table)
            chemin = sortie / f"{table}.parquet"
            n = 0
            with pq.ParquetWriter(chemin, schema) as w:
                lot: list[dict] = []
                for champs in lignes:
                    enr = {
                        c: convertir(v, types.get(c, "text"))
                        for c, v in zip(colonnes, champs, strict=True)
                    }
                    if filtre and not filtre(enr):
                        continue
                    lot.append(enr)
                    if len(lot) >= TAILLE_LOT:
                        w.write_table(pa.Table.from_pylist(lot, schema))
                        n += len(lot)
                        lot = []
                if lot or n == 0:
                    w.write_table(pa.Table.from_pylist(lot, schema))
                    n += len(lot)
            comptes[table] = n
    return comptes


# --------------------------------------------------------------------------------------
# Dump réduit (échantillon)
# --------------------------------------------------------------------------------------


def _enregistrement(colonnes: list[str], champs: list[str | None]) -> dict:
    """Valeurs texte sans les espaces de bourrage des `character(n)` (clés de jointure)."""
    return {c: (v.rstrip(" ") if v else v) for c, v in zip(colonnes, champs, strict=True)}


def lire_tables(source: Path, tables: Iterable[str]) -> dict[str, list[dict]]:
    """Charge quelques tables en une passe (valeurs texte brutes) ; pour les petites tables."""
    voulues = set(tables)
    sortie: dict[str, list[dict]] = {t: [] for t in voulues}
    with ouvrir(source) as f:
        for nom, cols, lignes in Dump(f).blocs():
            if nom in voulues:
                sortie[nom] = [_enregistrement(cols, champs) for champs in lignes]
    return sortie


def ecrire_dump_reduit(
    source: Path, sortie: Path, garder: dict[str, Callable[[dict], bool]]
) -> dict[str, int]:
    """Réécrit un dump avec les `CREATE TABLE` et, pour chaque table, les lignes retenues.

    `garder[table](enregistrement brut)` décide de chaque ligne ; une table absente de
    `garder` est recopiée en entier (tables de référence). Renvoie les lignes gardées.
    """
    comptes: dict[str, int] = {}
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with ouvrir(source) as f, sortie.open("w", encoding="utf-8", newline="\n") as out:
        table_en_cours: str | None = None
        colonnes: list[str] = []
        dans_create = False
        for ligne in f:
            if dans_create:
                out.write(ligne)
                dans_create = not ligne.startswith(");")
                continue
            if table_en_cours is None:
                m = _RE_COPY.match(ligne.rstrip("\r\n"))
                if m:
                    table_en_cours = m.group(1)
                    colonnes = [c.strip().strip('"') for c in m.group(2).split(",")]
                    comptes[table_en_cours] = 0
                    out.write(ligne)
                elif _RE_CREATE.match(ligne.rstrip("\r\n")):
                    out.write(ligne)
                    dans_create = True
                continue
            if ligne.startswith("\\."):
                out.write(ligne)
                table_en_cours = None
                continue
            filtre = garder.get(table_en_cours)
            if filtre is not None:
                if not filtre(_enregistrement(colonnes, decouper_ligne(ligne))):
                    continue
            out.write(ligne)
            comptes[table_en_cours] += 1
    return comptes
