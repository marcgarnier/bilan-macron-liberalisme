"""Collecte des données ouvertes du Sénat : Dosleg, Ameli et textes Akoma Ntoso.

- Dosleg (`data.senat.fr/data/dosleg/dosleg.zip`) : dossiers législatifs, lectures,
  textes, rapports, scrutins (dump PostgreSQL, environ 16 Mo compressé) ;
- Ameli (`data.senat.fr/data/ameli/ameli.zip`) : amendements déposés au Sénat, en
  commission et en séance, avec l'avis de la commission et du gouvernement et le sort
  (dump PostgreSQL, environ 270 Mo compressé) ;
- Akoma Ntoso (« Monalisa ») : dispositif article par article de chaque texte déposé ou
  adopté au Sénat depuis le 1er décembre 2019, un fichier XML par texte.

Le téléchargement réutilise la mécanique idempotente du collecteur AN (manifeste,
reprise des fichiers partiels, essais espacés) ; le journal est `logs/collecte_senat.log`.

Usage :
    uv run python -m src.collect.senat telecharger [--jeux dosleg ameli akn]
    uv run python -m src.collect.senat echantillon --mois 2026-03
    uv run python -m src.collect.senat parser --source echantillon
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import requests
import yaml

from src.collect import an

RACINE = Path(__file__).resolve().parents[2]
JEUX = ("dosleg", "ameli", "akn")

log = logging.getLogger("collecte_senat")


def charger_config(chemin: Path | None = None) -> dict:
    chemin = chemin or RACINE / "config.yaml"
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))["collecte"]["senat"]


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
    """Les fonctions de téléchargement d'`an` écrivent aussi dans le journal du Sénat."""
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
    """Session HTTP sans compression : www.senat.fr compresse à la volée les XML, ce qui
    fausserait le contrôle de taille (Content-Length de la version compressée)."""
    s = requests.Session()
    s.headers["User-Agent"] = an.USER_AGENT
    s.headers["Accept-Encoding"] = "identity"
    return s


# --------------------------------------------------------------------------------------
# Archives Dosleg et Ameli
# --------------------------------------------------------------------------------------


def cibles_archives(config: dict, jeux: list[str]) -> list[tuple[str, Path]]:
    brut = RACINE / config["dossier_brut"]
    return [
        (f"{config['base_url']}/{config['archives'][j]}", brut / f"{j}.zip")
        for j in jeux
        if j in config["archives"]
    ]


# --------------------------------------------------------------------------------------
# Textes Akoma Ntoso
# --------------------------------------------------------------------------------------


def nom_akn(url: str) -> str:
    return url.rsplit("/", 1)[-1]


def a_jour(entree: dict | None, chemin: Path, modifie_le: str) -> bool:
    """Vrai si le fichier local correspond à la date de mise à jour annoncée par la liste.

    Évite une requête HEAD par fichier : la liste du Sénat donne la date de dernière
    modification de chaque texte (format ISO, heure de Paris).
    """
    if not entree or not chemin.exists():
        return False
    if entree.get("taille") is not None and chemin.stat().st_size != entree["taille"]:
        return False
    connu = entree.get("liste_modifie_le")
    return bool(connu and modifie_le and modifie_le <= connu)


def telecharger_listes(config: dict, manifeste: dict, session) -> list[an.Resultat]:
    brut = RACINE / config["dossier_brut"] / "akn_listes"
    sortie = []
    for nom, url in config["akn_listes"].items():
        sortie.append(
            an.telecharger_avec_reprises(
                url, brut / f"{nom}.xml", manifeste, session, config.get("essais", 4)
            )
        )
    return sortie


def entrees_listes(dossier_listes: Path) -> dict[str, dict]:
    """Union des listes de dépôts et d'adoptions, clé = nom du fichier."""
    from src.collect import akn

    entrees: dict[str, dict] = {}
    for liste in sorted(dossier_listes.glob("*.xml")):
        for e in akn.lire_liste(liste):
            nom = nom_akn(e["url"])
            if nom not in entrees or e["modifie_le"] > entrees[nom]["modifie_le"]:
                entrees[nom] = e
    return entrees


def telecharger_akn(
    config: dict,
    manifeste: dict,
    session,
    noms: set[str] | None = None,
    dossier: Path | None = None,
    sauver=None,
) -> list[an.Resultat]:
    """Télécharge les textes Akoma Ntoso annoncés dans les listes (ou ceux de `noms`).

    `sauver()` est appelé tous les 100 fichiers pour enregistrer le manifeste en cours.
    """
    dossier = dossier or RACINE / config["dossier_brut"] / "akn"
    entrees = entrees_listes(RACINE / config["dossier_brut"] / "akn_listes")
    resultats = []
    for i, (nom, e) in enumerate(sorted(entrees.items())):
        if noms is not None and nom not in noms:
            continue
        chemin = dossier / nom
        cle = f"akn/{nom}"
        if a_jour(manifeste.get(cle), chemin, e["modifie_le"]):
            resultats.append(an.Resultat(e["url"], chemin, "inchange"))
            continue
        r = an.telecharger_avec_reprises(e["url"], chemin, manifeste, session, 3)
        if r.statut != "erreur" and cle in manifeste:
            manifeste[cle]["liste_modifie_le"] = e["modifie_le"]
        resultats.append(r)
        if sauver and i % 100 == 99:
            sauver()
        time.sleep(config.get("delai_entre_requetes_s", 0))
    return resultats


def telecharger_tout(config: dict, jeux: list[str]) -> list[an.Resultat]:
    brut = RACINE / config["dossier_brut"]
    manifeste = an.lire_manifeste(brut)
    session = _session()
    resultats: list[an.Resultat] = []
    try:
        for url, chemin in cibles_archives(config, jeux):
            resultats.append(
                an.telecharger_avec_reprises(url, chemin, manifeste, session, config["essais"])
            )
            an.ecrire_manifeste(brut, manifeste)
        if "akn" in jeux:
            resultats += telecharger_listes(config, manifeste, session)
            an.ecrire_manifeste(brut, manifeste)
            resultats += telecharger_akn(
                config, manifeste, session, sauver=lambda: an.ecrire_manifeste(brut, manifeste)
            )
    finally:
        an.ecrire_manifeste(brut, manifeste)
    return resultats


def resumer(resultats: list[an.Resultat]) -> list[str]:
    """Résumé court : une ligne par archive, un décompte pour les textes Akoma Ntoso."""
    lignes, akn_comptes = [], {}
    for r in resultats:
        if r.chemin.parent.name == "akn":
            akn_comptes[r.statut] = akn_comptes.get(r.statut, 0) + 1
            if r.statut == "erreur" and akn_comptes["erreur"] <= 5:
                lignes.append(f"erreur      {r.chemin.name} {r.message}")
        else:
            taille = f"{r.octets / 1e6:.0f} Mo" if r.octets else ""
            lignes.append(f"{r.statut:<11} {r.chemin.relative_to(RACINE)} {taille} {r.message}")
    if akn_comptes:
        lignes.append(
            "textes Akoma Ntoso : " + ", ".join(f"{k} {v}" for k, v in akn_comptes.items())
        )
    return lignes


# --------------------------------------------------------------------------------------
# Ligne de commande
# --------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sp = p.add_subparsers(dest="commande", required=True)

    t = sp.add_parser("telecharger", help="télécharge Dosleg, Ameli et les textes (idempotent)")
    t.add_argument("--jeux", nargs="+", choices=JEUX, default=list(JEUX))

    e = sp.add_parser("echantillon", help="extrait un mois vers data/sample/senat")
    e.add_argument("--mois", required=True, help="AAAA-MM")

    pa = sp.add_parser("parser", help="convertit en Parquet dans data/interim/senat")
    pa.add_argument("--source", choices=["echantillon", "brut"], default="echantillon")

    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    config = charger_config()
    configurer_journal(RACINE / config["journal"])

    with journal_partage():
        if args.commande == "telecharger":
            resultats = telecharger_tout(config, args.jeux)
            for ligne in resumer(resultats)[:20]:
                print(ligne)
            return 1 if any(r.statut == "erreur" for r in resultats) else 0

        from src.collect import senat_parse

        if args.commande == "echantillon":
            resume = senat_parse.extraire_echantillon(config, args.mois, _session())
        else:
            resume = senat_parse.parser(config, args.source)
    for ligne in resume[:20]:
        print(ligne)
        log.info(ligne)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
