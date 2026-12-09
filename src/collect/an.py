"""Collecte des données ouvertes de l'Assemblée nationale (XVe, XVIe, XVIIe législatures).

Téléchargement idempotent des archives ZIP publiées sur data.assemblee-nationale.fr :
un fichier déjà présent n'est retéléchargé que si le serveur annonce une version
différente (ETag, date de modification ou taille). Chaque téléchargement est consigné
dans `logs/collecte_an.log` et dans un manifeste JSON à côté des fichiers bruts.

Usage :
    uv run python -m src.collect.an telecharger --legislatures 15 16 17
    uv run python -m src.collect.an echantillon --mois 2025-03 --legislature 17
    uv run python -m src.collect.an parser --source echantillon
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import re
import shutil
import sys
import time
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

import requests
import yaml

RACINE = Path(__file__).resolve().parents[2]
JEUX = ("dossiers", "amendements", "scrutins", "comptes_rendus", "acteurs")
USER_AGENT = "bilan-macron-liberalisme/0.1 (recherche universitaire)"
TAILLE_BLOC = 1 << 20

log = logging.getLogger("collecte_an")


def charger_config(chemin: Path | None = None) -> dict:
    chemin = chemin or RACINE / "config.yaml"
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))["collecte"]["an"]


def configurer_journal(chemin: Path) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if any(getattr(h, "baseFilename", None) == str(chemin) for h in log.handlers):
        return
    gestionnaire = logging.FileHandler(chemin, encoding="utf-8")
    gestionnaire.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.addHandler(gestionnaire)
    log.setLevel(logging.INFO)


# --------------------------------------------------------------------------------------
# Téléchargement idempotent
# --------------------------------------------------------------------------------------


@dataclass
class Resultat:
    url: str
    chemin: Path
    statut: str  # "telecharge", "inchange" ou "erreur"
    octets: int = 0
    message: str = ""


def _sha256(chemin: Path) -> str:
    h = hashlib.sha256()
    with chemin.open("rb") as f:
        for bloc in iter(lambda: f.read(TAILLE_BLOC), b""):
            h.update(bloc)
    return h.hexdigest()


def lire_manifeste(dossier: Path) -> dict:
    chemin = dossier / "manifeste.json"
    if chemin.exists():
        return json.loads(chemin.read_text(encoding="utf-8"))
    return {}


def ecrire_manifeste(dossier: Path, manifeste: dict) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    texte = json.dumps(manifeste, ensure_ascii=False, indent=2, sort_keys=True)
    (dossier / "manifeste.json").write_text(texte + "\n", encoding="utf-8")


def _signature(entetes: requests.structures.CaseInsensitiveDict) -> dict:
    return {
        "etag": entetes.get("ETag"),
        "last_modified": entetes.get("Last-Modified"),
        "taille": int(entetes["Content-Length"]) if "Content-Length" in entetes else None,
    }


def est_inchange(entree: dict | None, signature: dict, chemin: Path) -> bool:
    """Vrai si le fichier local est au moins aussi récent que la version du serveur.

    Le domaine data.assemblee-nationale.fr répartit les requêtes entre plusieurs
    serveurs qui ne sont pas toujours synchronisés (ETag différents, l'un en retard de
    quelques heures). On compare donc d'abord les dates de modification, pour ne jamais
    remplacer un fichier par une version plus ancienne ; l'ETag ne sert qu'à défaut.
    """
    if not entree or not chemin.exists():
        return False
    if entree.get("taille") is not None and chemin.stat().st_size != entree["taille"]:
        return False  # fichier local altéré ou tronqué
    distant, local = _date_http(signature["last_modified"]), _date_http(entree.get("last_modified"))
    if distant and local:
        return distant <= local
    if signature["etag"] and entree.get("etag"):
        return signature["etag"] == entree["etag"]
    return False


def _date_http(valeur: str | None) -> datetime | None:
    if not valeur:
        return None
    try:
        return parsedate_to_datetime(valeur)
    except (TypeError, ValueError):
        return None


def telecharger(
    url: str,
    chemin: Path,
    manifeste: dict,
    session: requests.Session | None = None,
    par_plage: bool = True,
) -> Resultat:
    """Télécharge `url` vers `chemin` sauf si la version locale est à jour.

    Le manifeste (dict clé = chemin relatif au dossier brut) est mis à jour en place.
    L'écriture passe par un fichier `.part` renommé à la fin : une interruption ne laisse
    jamais un ZIP tronqué sous le nom définitif.

    S'il existe un `.part`, la suite est demandée par une requête partielle (`par_plage`)
    ou, à défaut, en relisant le fichier entier et en sautant les octets déjà reçus : le
    serveur de l'AN renvoie parfois des plages vides au-delà de ce qu'il a en cache.
    """
    session = session or requests.Session()
    session.headers.setdefault("User-Agent", USER_AGENT)
    cle = chemin.name if not chemin.parent.name else f"{chemin.parent.name}/{chemin.name}"
    try:
        tete = session.head(url, timeout=60, allow_redirects=True)
        tete.raise_for_status()
        signature = _signature(tete.headers)
        if est_inchange(manifeste.get(cle), signature, chemin):
            manifeste[cle]["verifie_le"] = _maintenant()
            log.info("inchange %s", url)
            return Resultat(url, chemin, "inchange")

        chemin.parent.mkdir(parents=True, exist_ok=True)
        partiel = chemin.with_suffix(chemin.suffix + ".part")
        debut = time.monotonic()
        # Reprise d'un essai interrompu : If-Range garantit que la suite appartient à la
        # même version du fichier (sinon le serveur renvoie le fichier entier, code 200).
        deja = partiel.stat().st_size if partiel.exists() else 0
        version_tete = signature["last_modified"]
        entetes = {}
        if deja and par_plage and signature["last_modified"]:
            entetes = {"Range": f"bytes={deja}-", "If-Range": signature["last_modified"]}
        with session.get(url, stream=True, timeout=120, headers=entetes) as r:
            r.raise_for_status()
            if r.status_code == 206:
                plage = r.headers.get("Content-Range", "")
                m = re.fullmatch(r"bytes (\d+)-\d+/(\d+)", plage)
                if not m or int(m.group(1)) != deja:
                    partiel.unlink(missing_ok=True)
                    raise ValueError(f"plage inattendue : {plage!r}")
                signature["taille"] = int(m.group(2))
                mode = "ab"
                log.info("reprise à l'octet %d %s", deja, url)
            else:
                signature = _signature(r.headers)
                if est_inchange(manifeste.get(cle), signature, chemin):
                    # Le GET a été servi par un serveur en retard sur celui du HEAD.
                    log.info("inchange (version servie plus ancienne) %s", url)
                    return Resultat(url, chemin, "inchange")
                meme_version = signature["last_modified"] == version_tete
                if deja and not par_plage and version_tete and meme_version:
                    mode = "ab"  # même version : on saute les `deja` premiers octets
                    log.info("reprise à l'octet %d (fichier entier relu) %s", deja, url)
                else:
                    deja, mode = 0, "wb"
            a_sauter = deja if (r.status_code == 200 and mode == "ab") else 0
            with partiel.open(mode) as f:
                for bloc in r.iter_content(TAILLE_BLOC):
                    if a_sauter:
                        n = min(a_sauter, len(bloc))
                        bloc, a_sauter = bloc[n:], a_sauter - n
                    f.write(bloc)
        octets = partiel.stat().st_size
        if signature["taille"] is not None and octets < signature["taille"]:
            # Coupure sans erreur réseau : on garde le .part pour reprendre.
            raise ConnectionError(f"reçu {octets} octets sur {signature['taille']}")
        if signature["taille"] is not None and octets != signature["taille"]:
            partiel.unlink(missing_ok=True)
            raise ValueError(f"taille reçue {octets} ≠ annoncée {signature['taille']}")
        if chemin.suffix == ".zip":
            try:
                with zipfile.ZipFile(partiel) as z:
                    if z.testzip() is not None:
                        raise ValueError("archive ZIP corrompue")
            except (zipfile.BadZipFile, ValueError):
                partiel.unlink(missing_ok=True)
                raise
        shutil.move(partiel, chemin)
        manifeste[cle] = {
            **signature,
            "taille": octets,
            "url": url,
            "sha256": _sha256(chemin),
            "telecharge_le": _maintenant(),
            "verifie_le": _maintenant(),
        }
        duree = time.monotonic() - debut
        log.info("telecharge %s (%d octets, %.1f s)", url, octets, duree)
        return Resultat(url, chemin, "telecharge", octets)
    except (requests.RequestException, OSError, ValueError, zipfile.BadZipFile) as e:
        # Le .part d'une coupure réseau est gardé pour reprendre au prochain essai ;
        # celui d'un fichier invalide a déjà été supprimé ci-dessus.
        log.error("erreur %s : %s", url, e)
        return Resultat(url, chemin, "erreur", message=str(e))


def _maintenant() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def cibles(config: dict, legislatures: list[int], jeux: list[str]) -> list[tuple[str, Path]]:
    """Liste (url, chemin local) des fichiers à télécharger."""
    brut = RACINE / config["dossier_brut"]
    sortie = []
    for leg in legislatures:
        chemins = config["legislatures"][leg]
        for jeu in jeux:
            if jeu in chemins:
                url = f"{config['base_url']}/{chemins[jeu]}"
                sortie.append((url, brut / str(leg) / f"{jeu}.zip"))
    return sortie


def telecharger_avec_reprises(
    url: str,
    chemin: Path,
    manifeste: dict,
    session: requests.Session,
    essais: int = 4,
    attente_s: float = 15,
) -> Resultat:
    """Relance après une erreur (503 transitoires, connexions coupées en cours de route).

    Un essai qui a fait grossir le fichier partiel ne compte pas : on reprend aussitôt à
    l'octet atteint. Seuls les essais sans progrès sont limités à `essais` et espacés
    d'une attente croissante (plafonnée à 2 minutes).
    """
    partiel = chemin.with_suffix(chemin.suffix + ".part")
    taille = lambda: partiel.stat().st_size if partiel.exists() else 0  # noqa: E731
    echecs, attente, par_plage = 0, attente_s, True
    while True:
        avant = taille()
        resultat = telecharger(url, chemin, manifeste, session, par_plage)
        if resultat.statut != "erreur":
            return resultat
        if taille() > avant:
            echecs, attente = 0, attente_s
            log.warning("coupure à %d octets, reprise immédiate : %s", taille(), url)
            time.sleep(1)
            continue
        echecs += 1
        par_plage = not par_plage  # alterner requête partielle et relecture complète
        if echecs >= essais:
            return resultat
        log.warning("essai sans progrès %d/%d, attente %.0f s : %s", echecs, essais, attente, url)
        time.sleep(attente)
        attente = min(attente * 2, 120)


def enregistrer_fichier(
    url: str,
    source: Path,
    chemin: Path,
    manifeste: dict,
    session: requests.Session | None = None,
    origine: str = "téléchargement manuel",
) -> Resultat:
    """Inscrit un fichier téléchargé à la main, après contrôle, comme s'il venait du script.

    Le fichier doit avoir exactement la taille annoncée par le serveur et être un ZIP
    intègre (CRC de chaque membre). Il est copié vers `chemin` ; la source est laissée.
    `origine` décrit sa provenance au manifeste (par exemple une copie d'Internet Archive
    vérifiée contre l'archive officielle, D-013).
    """
    session = session or requests.Session()
    session.headers.setdefault("User-Agent", USER_AGENT)
    cle = f"{chemin.parent.name}/{chemin.name}"
    try:
        tete = session.head(url, timeout=60, allow_redirects=True)
        tete.raise_for_status()
        signature = _signature(tete.headers)
        octets = source.stat().st_size
        if signature["taille"] is not None and octets != signature["taille"]:
            raise ValueError(f"taille {octets} ≠ {signature['taille']} annoncée : fichier tronqué")
        with zipfile.ZipFile(source) as z:
            if z.testzip() is not None:
                raise ValueError("archive ZIP corrompue")
        chemin.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, chemin)
        chemin.with_suffix(chemin.suffix + ".part").unlink(missing_ok=True)
        manifeste[cle] = {
            **signature,
            "taille": octets,
            "url": url,
            "sha256": _sha256(chemin),
            "telecharge_le": _maintenant(),
            "verifie_le": _maintenant(),
            "origine": origine,
        }
        log.info("enregistre (%s) %s depuis %s", origine, url, source.name)
        return Resultat(url, chemin, "enregistre", octets)
    except (requests.RequestException, OSError, ValueError, zipfile.BadZipFile) as e:
        log.error("refus d'enregistrement %s : %s", source, e)
        return Resultat(url, chemin, "erreur", message=str(e))


def importer_miroir(source: Path, chemin: Path, url_officielle: str, manifeste: dict) -> Resultat:
    """Importe une archive d'amendements du miroir Tricoteuses (voir DECISIONS D-006).

    Contrôles : ZIP intègre (CRC), au moins un fichier JSON d'amendement de la bonne
    législature. L'entrée du manifeste n'a pas de `last_modified` : `telecharger` retentera
    donc l'archive officielle et la substituera au miroir dès qu'elle sera disponible.
    """
    cle = f"{chemin.parent.name}/{chemin.name}"
    leg = chemin.parent.name
    try:
        with zipfile.ZipFile(source) as z:
            noms = [n for n in z.namelist() if n.endswith(".json")]
            if not noms:
                raise ValueError("aucun fichier JSON dans l'archive")
            obj = json.loads(z.read(noms[0]))
            a = obj.get("amendement", obj)
            if not str(a.get("uid", "")).startswith(f"AMANR5L{leg}"):
                raise ValueError(f"pas un amendement de la législature {leg} : {a.get('uid')}")
            if z.testzip() is not None:
                raise ValueError("archive ZIP corrompue")
        chemin.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, chemin)
        manifeste[cle] = {
            "etag": None,
            "last_modified": None,
            "taille": chemin.stat().st_size,
            "url": url_officielle,
            "sha256": _sha256(chemin),
            "telecharge_le": _maintenant(),
            "verifie_le": _maintenant(),
            "origine": f"miroir Tricoteuses ({source.name}), {len(noms)} fichiers JSON",
        }
        log.info("importe (miroir) %s depuis %s : %d fichiers", cle, source.name, len(noms))
        return Resultat(
            url_officielle, chemin, "importe", chemin.stat().st_size, f"{len(noms)} JSON"
        )
    except (OSError, ValueError, zipfile.BadZipFile, json.JSONDecodeError) as e:
        log.error("refus d'import %s : %s", source, e)
        return Resultat(url_officielle, chemin, "erreur", message=str(e))


def telecharger_tout(config: dict, legislatures: list[int], jeux: list[str]) -> list[Resultat]:
    brut = RACINE / config["dossier_brut"]
    manifeste = lire_manifeste(brut)
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    resultats = []
    for url, chemin in cibles(config, legislatures, jeux):
        resultats.append(
            telecharger_avec_reprises(url, chemin, manifeste, session, config.get("essais", 4))
        )
        ecrire_manifeste(brut, manifeste)
        time.sleep(config.get("delai_entre_requetes_s", 0))
    return resultats


# --------------------------------------------------------------------------------------
# Ligne de commande
# --------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sp = p.add_subparsers(dest="commande", required=True)

    t = sp.add_parser("telecharger", help="télécharge les archives (idempotent)")
    t.add_argument("--legislatures", type=int, nargs="+", default=[15, 16, 17])
    t.add_argument("--jeux", nargs="+", choices=JEUX, default=list(JEUX))

    e = sp.add_parser("echantillon", help="extrait un mois de données vers data/sample/an")
    e.add_argument("--mois", required=True, help="AAAA-MM")
    e.add_argument("--legislature", type=int, required=True)

    pa = sp.add_parser("parser", help="convertit les JSON en Parquet dans data/interim/an")
    pa.add_argument("--source", choices=["echantillon", "brut"], default="echantillon")
    pa.add_argument("--legislatures", type=int, nargs="+", default=[15, 16, 17])

    en = sp.add_parser("enregistrer", help="contrôle et inscrit un fichier téléchargé à la main")
    en.add_argument("fichier", type=Path)
    en.add_argument("--legislature", type=int, required=True)
    en.add_argument("--jeu", choices=JEUX, required=True)
    en.add_argument("--origine", default="téléchargement manuel", help="provenance au manifeste")

    im = sp.add_parser("importer-miroir", help="importe une archive d'amendements Tricoteuses")
    im.add_argument("fichier", type=Path)
    im.add_argument("--legislature", type=int, required=True)

    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    config = charger_config()
    configurer_journal(RACINE / config["journal"])

    if args.commande == "importer-miroir":
        ((url, chemin),) = cibles(config, [args.legislature], ["amendements"])
        brut = RACINE / config["dossier_brut"]
        manifeste = lire_manifeste(brut)
        r = importer_miroir(args.fichier, chemin, url, manifeste)
        if r.statut == "importe":
            ecrire_manifeste(brut, manifeste)
        print(f"{r.statut} {r.chemin.relative_to(RACINE)} {r.message}")
        return 0 if r.statut == "importe" else 1

    if args.commande == "enregistrer":
        ((url, chemin),) = cibles(config, [args.legislature], [args.jeu])
        brut = RACINE / config["dossier_brut"]
        manifeste = lire_manifeste(brut)
        r = enregistrer_fichier(url, args.fichier, chemin, manifeste, origine=args.origine)
        if r.statut == "enregistre":
            ecrire_manifeste(brut, manifeste)
        print(f"{r.statut} {r.chemin.relative_to(RACINE)} {r.message}")
        return 0 if r.statut == "enregistre" else 1

    if args.commande == "telecharger":
        resultats = telecharger_tout(config, args.legislatures, args.jeux)
        for r in resultats:
            taille = f"{r.octets / 1e6:.0f} Mo" if r.octets else ""
            print(f"{r.statut:<11} {r.chemin.relative_to(RACINE)} {taille} {r.message}")
        return 1 if any(r.statut == "erreur" for r in resultats) else 0

    from src.collect import an_parse

    if args.commande == "echantillon":
        resume = an_parse.extraire_echantillon(config, args.legislature, args.mois)
    else:
        resume = an_parse.parser(config, args.source, args.legislatures)
    for ligne in resume[:20]:
        print(ligne)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
