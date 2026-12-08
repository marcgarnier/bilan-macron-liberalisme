"""Collecte du Journal officiel (JORF) et du droit consolidé (LEGI) : archives DILA.

La DILA publie sur `echanges.dila.gouv.fr/OPENDATA/` (Licence Ouverte 2.0, sans compte) :
- pour chaque fonds, une archive globale `Freemium_<fonds>_global_AAAAMMJJ-HHMMSS.tar.gz`
  (JORF : environ 1,6 Go ; LEGI : environ 1,2 Go), refaite périodiquement ;
- des archives quotidiennes `<FONDS>_AAAAMMJJ-HHMMSS.tar.gz` (quelques Mo) avec les
  documents créés ou modifiés depuis, et la liste des documents supprimés.

L'état à jour d'un fonds = l'archive globale la plus récente, puis les quotidiennes
postérieures dans l'ordre. Le téléchargement est idempotent (manifeste, reprise des
fichiers partiels : mécanique du collecteur AN) ; journal : `logs/collecte_jorf.log`.

Usage :
    uv run python -m src.collect.jorf telecharger [--fonds JORF LEGI] [--quotidiennes-seulement]
    uv run python -m src.collect.jorf echantillon --mois 2026-11
    uv run python -m src.collect.jorf parser --source echantillon
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import requests
import yaml

from src.collect import an

RACINE = Path(__file__).resolve().parents[2]

log = logging.getLogger("collecte_jorf")
_RE_ARCHIVE = re.compile(r'href="((Freemium_(\w+?)_global_|([A-Z]+)_)(\d{8}-\d{6})\.tar\.gz)"')


def charger_config(chemin: Path | None = None) -> dict:
    chemin = chemin or RACINE / "config.yaml"
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))["collecte"]["jorf"]


def debut_periode(chemin: Path | None = None) -> str:
    """Début de la période d'étude (`periode.debut` de config.yaml), au format AAAA-MM-JJ."""
    chemin = chemin or RACINE / "config.yaml"
    return str(yaml.safe_load(chemin.read_text(encoding="utf-8"))["periode"]["debut"])


def configurer_journal(chemin: Path) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if any(getattr(h, "baseFilename", None) == str(chemin) for h in log.handlers):
        return
    gestionnaire = logging.FileHandler(chemin, encoding="utf-8")
    gestionnaire.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.addHandler(gestionnaire)
    log.setLevel(logging.INFO)


@contextmanager
def journal_partage():
    """Les fonctions de téléchargement d'`an` écrivent aussi dans le journal du JORF."""
    ajoutes = [h for h in log.handlers if h not in an.log.handlers]
    niveau = an.log.level
    for h in ajoutes:
        an.log.addHandler(h)
    an.log.setLevel(logging.INFO)
    try:
        yield
    finally:
        for h in ajoutes:
            an.log.removeHandler(h)
        an.log.setLevel(niveau)


def _session() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = an.USER_AGENT
    s.headers["Accept-Encoding"] = "identity"
    return s


# --------------------------------------------------------------------------------------
# Inventaire des archives
# --------------------------------------------------------------------------------------


def lister_archives(page_html: str, fonds: str) -> tuple[str | None, list[str]]:
    """(archive globale la plus récente, quotidiennes postérieures triées) d'un fonds.

    Les horodatages `AAAAMMJJ-HHMMSS` des noms se comparent comme des chaînes.
    """
    globales, quotidiennes = [], []
    for m in _RE_ARCHIVE.finditer(page_html):
        nom, horodatage = m.group(1), m.group(5)
        if m.group(3) and m.group(3).upper() == fonds:
            globales.append((horodatage, nom))
        elif m.group(4) == fonds:
            quotidiennes.append((horodatage, nom))
    if not globales:
        return None, sorted(n for _, n in set(quotidiennes))
    h_globale, globale = max(globales)
    suivantes = sorted({(h, n) for h, n in quotidiennes if h > h_globale})
    return globale, [n for _, n in suivantes]


def horodatage(nom: str) -> str:
    m = re.search(r"(\d{8}-\d{6})\.tar\.gz$", nom)
    return m.group(1) if m else ""


def archives_locales(dossier: Path) -> list[Path]:
    """Archives à appliquer, dans l'ordre : la globale la plus récente puis les suivantes.

    Les archives quotidiennes antérieures à la globale (téléchargées avant qu'une nouvelle
    globale ne paraisse) sont ignorées : la globale les contient déjà.
    """
    globales = sorted(dossier.glob("Freemium_*_global_*.tar.gz"), key=lambda p: horodatage(p.name))
    quotidiennes = sorted(
        (p for p in dossier.glob("*.tar.gz") if not p.name.startswith("Freemium_")),
        key=lambda p: horodatage(p.name),
    )
    if not globales:
        return quotidiennes
    g = globales[-1]
    return [g] + [p for p in quotidiennes if horodatage(p.name) > horodatage(g.name)]


# --------------------------------------------------------------------------------------
# Téléchargement
# --------------------------------------------------------------------------------------


def cibles(
    config: dict, fonds: str, page_html: str, globale: bool = True
) -> list[tuple[str, Path]]:
    nom_globale, quotidiennes = lister_archives(page_html, fonds)
    noms = ([nom_globale] if globale and nom_globale else []) + quotidiennes
    base = f"{config['base_url']}/{fonds}"
    dossier = RACINE / config["dossier_brut"] / fonds
    return [(f"{base}/{n}", dossier / n) for n in noms]


def telecharger_tout(
    config: dict, fonds: list[str], globale: bool = True, session=None
) -> list[an.Resultat]:
    session = session or _session()
    brut = RACINE / config["dossier_brut"]
    manifeste = an.lire_manifeste(brut)
    resultats: list[an.Resultat] = []
    try:
        for f in fonds:
            page = session.get(f"{config['base_url']}/{f}/", timeout=60)
            page.raise_for_status()
            for url, chemin in cibles(config, f, page.text, globale):
                resultats.append(
                    an.telecharger_avec_reprises(url, chemin, manifeste, session, config["essais"])
                )
                an.ecrire_manifeste(brut, manifeste)
                if resultats[-1].statut == "telecharge":
                    time.sleep(config.get("delai_entre_requetes_s", 0))
    finally:
        an.ecrire_manifeste(brut, manifeste)
    return resultats


def resumer(resultats: list[an.Resultat]) -> list[str]:
    lignes, comptes, octets = [], {}, 0
    for r in resultats:
        comptes[r.statut] = comptes.get(r.statut, 0) + 1
        octets += r.octets
        if r.statut == "erreur" or "Freemium" in r.chemin.name:
            taille = f"{r.octets / 1e6:.0f} Mo" if r.octets else ""
            lignes.append(f"{r.statut:<11} {r.chemin.relative_to(RACINE)} {taille} {r.message}")
    lignes.append(
        "archives : "
        + ", ".join(f"{k} {v}" for k, v in comptes.items())
        + f" ({octets / 1e6:.0f} Mo reçus)"
    )
    return lignes


# --------------------------------------------------------------------------------------
# Ligne de commande
# --------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sp = p.add_subparsers(dest="commande", required=True)

    t = sp.add_parser("telecharger", help="télécharge les archives JORF et LEGI (idempotent)")
    t.add_argument("--fonds", nargs="+", choices=["JORF", "LEGI"], default=["JORF", "LEGI"])
    t.add_argument(
        "--quotidiennes-seulement",
        action="store_true",
        help="sans l'archive globale (pour construire l'échantillon)",
    )

    e = sp.add_parser("echantillon", help="extrait un mois de textes vers data/sample/jorf")
    e.add_argument("--mois", required=True, help="AAAA-MM (date de publication au JO)")

    pa = sp.add_parser("parser", help="convertit en Parquet dans data/interim/jorf")
    pa.add_argument("--source", choices=["echantillon", "brut"], default="echantillon")

    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    config = charger_config()
    configurer_journal(RACINE / config["journal"])

    with journal_partage():
        if args.commande == "telecharger":
            resultats = telecharger_tout(config, args.fonds, not args.quotidiennes_seulement)
            for ligne in resumer(resultats)[:20]:
                print(ligne)
            return 1 if any(r.statut == "erreur" for r in resultats) else 0

        from src.collect import jorf_parse

        if args.commande == "echantillon":
            resume = jorf_parse.extraire_echantillon(config, args.mois, debut_periode())
        else:
            resume = jorf_parse.parser(config, args.source, debut_periode())
    for ligne in resume[:20]:
        print(ligne)
        log.info(ligne)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
