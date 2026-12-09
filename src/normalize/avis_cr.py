"""Avis du gouvernement sur les amendements, extraits des comptes rendus de l'AN (D-012).

Les données structurées de l'AN ne portent pas l'avis du gouvernement (D-004). Les
comptes rendus de séance (`syceronbrut`, XML) le donnent en texte libre ; ce module le
récupère par règles, sans appel au LLM :

1. les paragraphes sont lus dans l'ordre de la séance ; un paragraphe portant l'attribut
   `adt` (numéro d'amendement, avec `bibard`, numéro du texte) ouvre ou complète un
   « groupe » d'amendements discutés ensemble (amendement seul, identiques ou discussion
   commune ; les numéros cités par le président s'ajoutent à ceux de `adt`) ; dans
   l'ancien format de la XVe (2017-2021 surtout), `adt` est aussi posé sur toutes les
   interventions de la discussion (`DISC_ARTICLES_1_*`) : celles-ci restent des
   interventions et n'ouvrent pas de groupe (D-013) ;
2. la première intervention d'un membre du gouvernement (balise `qualite` : ministre,
   secrétaire d'État, garde des sceaux…) dans le groupe, hors présentation d'un
   amendement (`DISC_ARTICLES_3_4*`), donne l'avis du gouvernement ; la première du
   rapporteur ou du président de la commission donne l'avis de la commission ;
3. l'avis est classé par mots-clés : F favorable, D défavorable, S sagesse, R demande de
   retrait (prioritaire sur « sinon défavorable »), « même avis » = avis de la commission ;
   M mixte (plusieurs avis dans une même intervention : avis différenciés dans un groupe),
   I indéterminé (aucun mot-clé) ; pour les interventions longues, seuls la première et
   les deux dernières phrases sont lues ;
4. un vote (`ADOP_ADT`, `REJET_ADT`, `SCRUT_PUB_ADT*`, « Je mets aux voix ») ou un nouvel
   appel après l'avis ferme le groupe.

Sortie : une ligne par (compte rendu, texte, amendement) discuté, avec l'avis (éventuellement
nul) et un extrait de l'intervention du gouvernement pour contrôle.

Usage :
    uv run python -m src.normalize.avis_cr --echantillon
    uv run python -m src.normalize.avis_cr            # comptes rendus complets (XVe à XVIIe)
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterator
from pathlib import Path

import pandas as pd

from src.normalize.commun import RACINE, charger_config

NS = "{http://schemas.assemblee-nationale.fr/referentiel}"

RE_GOUV = re.compile(
    r"\bministre\b|secr[ée]taire d.[ÉéE]tat|garde des sceaux|porte-parole du gouvernement",
    re.I,
)
RE_COMMISSION = re.compile(
    r"rapporteu|pr[ée]sidente? de la commission|pr[ée]sidente? de la d[ée]l[ée]gation", re.I
)
RE_VOTE_TEXTE = re.compile(r"\bje (?:mets|vais mettre) aux voix\b", re.I)
CODES_VOTE = ("ADOP_ADT", "REJET_ADT", "SCRUT_PUB_ADT")
# Interventions au cours de la discussion d'un amendement (« Quel est l'avis… ? », réponse
# du rapporteur ou du ministre). Dans l'ancien format de la XVe, elles portent aussi `adt`.
CODES_INTERVENTION = ("DISC_ARTICLES_1_",)
# … sauf quand le président y annonce un amendement (cas rares, XVIe comprise).
RE_ANNONCE = re.compile(r"\bpour soutenir\b|\bje suis saisie?\b|\b(?:est|sont) défendus?\b", re.I)
RE_NUMEROS_CITES = re.compile(
    r"\b(?:sous-)?amendements?\s+n\s*os?\s*((?:\d+\s*(?:,|et|à)?\s*)+)", re.I
)
RE_NOMBRE = re.compile(r"\d+")

LONGUEUR_COURTE = 250
# « Je rejoins l'avis de Mme la rapporteure », « je souscris aux propos du rapporteur »…
RE_RALLIEMENT = re.compile(
    r"\b(?:je rejoins|je partage|je souscris|je m'associe|j'abonde|je suis d'accord avec)"
    r"\b[^.]{0,60}\b(?:rapporteu|commission|pr[ée]sidente? de la commission)",
    re.I,
)


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[’ʼ`´]", "'", t or "")).strip()


def _phrases_utiles(t: str) -> str:
    """Interventions longues : première et deux dernières phrases."""
    if len(t) <= LONGUEUR_COURTE:
        return t
    phrases = re.split(r"(?<=[.!?…])\s+", t)
    if len(phrases) <= 3:
        return t
    return " ".join([phrases[0], *phrases[-2:]])


# Formules explicites, cherchées dans toute l'intervention.
RE_EXPLICITE = {
    "D": re.compile(
        r"\bavis\s+(?:tr[èe]s\s+|plut[ôo]t\s+|donc\s+|tout\s+[àa]\s+fait\s+)?"
        r"d[ée]favorable|\b(?:j'[ée]mets|j'[ée]mettrai|j'[ée]mettrais|nous [ée]mettons)"
        r" (?:donc |un )?(?:un )?avis d[ée]favorable"
    ),
    "F": re.compile(
        r"\bavis\s+(?:tr[èe]s\s+|plut[ôo]t\s+|donc\s+|tout\s+[àa]\s+fait\s+)?"
        r"favorable"
    ),
    "S": re.compile(r"\bavis de sagesse|\b(?:m'en|nous en|s'en) remet\w*\s+[àa] la sagesse"),
    "R": re.compile(
        r"\bdemande de retrait|\b(?:demande|demandons|sugg[èe]re|invite|"
        r"propose)\w*[^.]{0,40}\bretir(?:er|ait|ez)\b|\bretrait,? (?:sinon|[àa] d[ée]faut)"
    ),
}


def _resoudre(trouve: set[str]) -> str:
    if trouve == {"R"} or trouve == {"R", "D"}:
        return "R"
    if len(trouve) == 1:
        return next(iter(trouve))
    return "M"


def classer_avis(texte: str) -> str:
    """Classe une intervention : F, D, S, R, MEME (même avis), M (mixte) ou I."""
    t = _norm(texte).lower()
    if not t:
        return "I"
    if re.match(r"^(?:[^.]{0,40}?)\bm[eê]me avis\b", t):
        return "MEME"
    explicite = {code for code, rx in RE_EXPLICITE.items() if rx.search(t)}
    if explicite:
        return _resoudre(explicite)
    t = _phrases_utiles(t)
    trouve: set[str] = set()
    if re.search(r"\bretrait\b|\bretirer\b|\bretire\b|\bretirez\b|\bretiriez\b", t):
        trouve.add("R")
    if re.search(r"\bsagesse\b", t):
        trouve.add("S")
    if re.search(r"d[ée]favorable|\bpas favorable\b|\bnon favorable\b", t):
        trouve.add("D")
    # `\b` exclut « défavorable » (é et f sont des caractères de mot).
    if re.search(r"(?<!pas )(?<!non )\bfavorable", t):
        trouve.add("F")
    if not trouve:
        if re.search(r"\bm[eê]me avis\b", t) or RE_RALLIEMENT.search(t):
            return "MEME"
        return "I"
    return _resoudre(trouve)


RE_AVIS_CIBLE = re.compile(
    r"(d[ée]favorable|\bfavorable|sagesse|retrait)\b[^.;:]{0,60}?"
    r"\bn\s*os?\s*((?:\d+(?:\s*(?:rectifi[ée]|deuxi[èe]me rectification))?\s*(?:,|et)?\s*)+)",
    re.I,
)
_CODE = {"defavorable": "D", "défavorable": "D", "favorable": "F", "sagesse": "S", "retrait": "R"}


def avis_par_numero(texte: str) -> dict[str, str]:
    """Avis différenciés : « défavorable aux nos 49 et 391, favorable au no 872 »."""
    sortie: dict[str, str] = {}
    for m in RE_AVIS_CIBLE.finditer(_norm(texte)):
        code = _CODE.get(m.group(1).lower())
        for n in _numeros(m.group(2)):
            sortie.setdefault(n, code)
    return sortie


def _numeros(chaine: str | None) -> list[str]:
    return RE_NOMBRE.findall(chaine or "")


def _texte(p: ET.Element) -> str:
    el = p.find(NS + "texte")
    return _norm("".join(el.itertext())) if el is not None else ""


def _qualite(p: ET.Element) -> str:
    el = p.find(f"{NS}orateurs/{NS}orateur/{NS}qualite")
    return _norm(el.text or "") if el is not None else ""


def _orateur(p: ET.Element) -> str:
    el = p.find(f"{NS}orateurs/{NS}orateur/{NS}nom")
    return _norm(el.text or "") if el is not None else ""


# Formule de vote du compte rendu : « (L'amendement no 7, repoussé par la commission et le
# gouvernement, n'est pas adopté.) », « (Les amendements identiques nos 9, 12 et 15,
# acceptés par le gouvernement, sont adoptés.) ». Seuls les numéros du sujet sont lus (pas
# ceux qui suivent « en conséquence … tombe ») : toute la liste, jusqu'à la virgule qui
# précède la suite de la formule. D-013 : auparavant, seul le premier numéro d'une liste à
# virgules était lu et « amendements identiques nos » n'était pas reconnu.
_SUJET_FORMULE = (
    r"^\(\s*(?:L\s*'\s*|Le |Les )(?:sous-)?amendements?\s+(?:identiques\s+)?n\s*os?\s*"
    # `\d++` (possessif) : un nombre ne peut pas être redécoupé, sinon le retour arrière
    # devient exponentiel sur les longues listes sans formule d'avis.
    r"((?:\d++(?:\s+(?:\w+ième\s+)?rectifi\w*(?:\s+(?:bis|ter)\b)?)?(?:\s*(?:,|\bet\b)\s*)?)+)"
    r"(?:\s*et\s+identiques)?\s*,"
)
RE_FORMULE = re.compile(
    _SUJET_FORMULE
    + r"([^()]*?)\b(repouss|accept)\w*\s+par\s+(?:la commission\s+et\s+)?le gouvernement\b",
    re.I,
)
RE_FORMULE_SAGESSE = re.compile(
    _SUJET_FORMULE + r"[^()]*?\bgouvernement s'en (?:est |sont |étant )?remis\w*\s+à la sagesse",
    re.I,
)


def avis_formule(texte: str) -> tuple[list[str], str] | None:
    """(numéros, avis F/D/S) lus dans une formule de vote, ou None."""
    t = _norm(texte)
    if not t.startswith("(") or "gouvernement" not in t.lower():
        return None
    m = RE_FORMULE.search(t)
    if m:
        return _numeros(m.group(1)), ("F" if m.group(3).lower() == "accept" else "D")
    m = RE_FORMULE_SAGESSE.search(t)
    if m:
        return _numeros(m.group(1)), "S"
    return None


RE_DEMANDE_GOUV = re.compile(r"avis du gouvernement", re.I)
RE_DEMANDE_COM = re.compile(r"avis de la commission", re.I)
MAX_INTERVENTIONS = 3  # interventions du gouvernement (ou de la commission) examinées


def choisir(interventions: list[tuple[bool, str, str]]) -> tuple[str | None, str, str]:
    """(avis, texte, orateur) retenus parmi les interventions d'un groupe.

    Priorité à l'intervention qui répond à « Quel est l'avis du gouvernement ? », puis à la
    première qui exprime un avis classable, enfin à la première intervention (« I »).
    """
    if not interventions:
        return None, "", ""
    classees = [(apres, classer_avis(t), t, o) for apres, t, o in interventions[:MAX_INTERVENTIONS]]
    for apres, avis, t, o in classees:
        if apres and avis != "I":
            return avis, t, o
    for _, avis, t, o in classees:
        if avis != "I":
            return avis, t, o
    _, avis, t, o = classees[0]
    return avis, t, o


class _Groupe:
    def __init__(self, bibard: list[str]):
        self.numeros: list[str] = []
        self.bibard = bibard
        self.gouv: list[tuple[bool, str, str]] = []
        self.com: list[tuple[bool, str, str]] = []
        self.demande_gouv = False
        self.demande_com = False
        self.ferme = False

    def ajouter(self, numeros: list[str]) -> None:
        for n in numeros:
            if n not in self.numeros:
                self.numeros.append(n)


def extraire_compte_rendu(contenu: bytes) -> list[dict]:
    """Avis par amendement discuté dans un compte rendu (contenu XML brut)."""
    racine = ET.fromstring(contenu)
    uid = (racine.findtext(NS + "uid") or "").strip()
    meta = racine.find(NS + "metadonnees")
    ds = (meta.findtext(NS + "dateSeance") if meta is not None else "") or ""
    date_seance = f"{ds[:4]}-{ds[4:6]}-{ds[6:8]}" if ds else None
    leg = meta.findtext(NS + "legislature") if meta is not None else None
    leg = int(leg) if leg and leg.strip().isdigit() else None
    fiches: dict[tuple, dict] = {}  # (bibard, numéro) -> ligne, dans l'ordre de la séance
    groupe: _Groupe | None = None
    bibard_courant: list[str] = []

    def fiche(bibard: list[str], numero: str) -> dict:
        cle = (bibard[0] if bibard else None, numero)
        if cle not in fiches:
            fiches[cle] = {
                "compte_rendu": uid,
                "date_seance": date_seance,
                "legislature": leg,
                "bibard": cle[0],
                "bibards": list(bibard),
                "numero": numero,
                "taille_groupe": 1,
                "avis_intervention": None,
                "avis_formule": None,
                "avis_commission": None,
                "orateur_gouvernement": None,
                "extrait": None,
                "intervention": None,
            }
        return fiches[cle]

    def clore(g: _Groupe | None) -> None:
        if g is None or not g.numeros:
            return
        avis_com, _, _ = choisir(g.com)
        avis, texte, orateur = choisir(g.gouv)
        if avis == "MEME":
            avis = avis_com if avis_com in ("F", "D", "S", "R") else "I"
        cibles = avis_par_numero(texte) if avis in ("M", "I") else {}
        for n in g.numeros:
            f = fiche(g.bibard, n)
            f["taille_groupe"] = len(g.numeros)
            if f["avis_intervention"] is None:
                f.update(
                    avis_intervention=cibles.get(n, avis),
                    avis_commission=avis_com,
                    orateur_gouvernement=orateur or None,
                    extrait=texte[:300] or None,
                    intervention=texte or None,
                )

    vus: set[str] = set()
    for p in racine.iter(NS + "paragraphe"):
        cle = p.get("id_syceron") or p.get("ordre_absolu_seance") or str(id(p))
        if cle in vus:  # les `interExtraction` répètent le paragraphe qui les contient
            continue
        vus.add(cle)
        code = p.get("code_grammaire") or ""
        adt = (p.get("adt") or "").strip()
        texte = _texte(p)
        if adt and code.startswith(CODES_INTERVENTION):
            # Ancien format XVe : `adt` répété sur les interventions (D-013). Seule une
            # annonce du président (sans qualité de ministre ni de rapporteur) ouvre un groupe.
            q = _qualite(p)
            annonce = RE_ANNONCE.search(texte) and not (
                q and (RE_GOUV.search(q) or RE_COMMISSION.search(q))
            )
            if not annonce:
                adt = ""
        formule = avis_formule(texte)
        if formule:
            numeros, avis = formule
            for n in numeros:
                fiche(bibard_courant, n)["avis_formule"] = avis
            if groupe is not None:
                groupe.ferme = True
            continue
        if adt:
            bib = _numeros(p.get("bibard"))
            if bib:
                bibard_courant = bib
            numeros = _numeros(adt)
            if code.startswith("DISC_ARTICLES"):
                for m in RE_NUMEROS_CITES.finditer(texte):
                    numeros += _numeros(m.group(1))
            if groupe is None or groupe.ferme or groupe.gouv:
                clore(groupe)
                groupe = _Groupe(bibard_courant)
            groupe.ajouter(numeros)
            continue
        if groupe is None or groupe.ferme:
            continue
        if code.startswith(CODES_VOTE) or (
            p.get("roledebat") == "president" and RE_VOTE_TEXTE.search(texte)
        ):
            groupe.ferme = True
            continue
        if code.startswith(("DISC_ARTICLES_3_4", "INTERRUPTION")):
            continue  # présentation d'un amendement par son auteur, interruption
        if p.get("roledebat") == "president":
            groupe.demande_gouv |= bool(RE_DEMANDE_GOUV.search(texte))
            groupe.demande_com |= bool(RE_DEMANDE_COM.search(texte))
            continue
        qualite = _qualite(p)
        if not qualite:
            continue
        if RE_GOUV.search(qualite):
            groupe.gouv.append((groupe.demande_gouv, texte, f"{_orateur(p)}, {qualite}"))
            groupe.demande_gouv = False
        elif RE_COMMISSION.search(qualite):
            groupe.com.append((groupe.demande_com, texte, _orateur(p)))
            groupe.demande_com = False
    clore(groupe)
    sorties = list(fiches.values())
    for f in sorties:
        # La formule officielle du compte rendu prime sur l'intervention orale.
        f["avis_gouvernement"] = f["avis_formule"] or f["avis_intervention"]
        f["source_avis"] = (
            "formule" if f["avis_formule"] else ("intervention" if f["avis_intervention"] else None)
        )
    return sorties


# --- Lecture des sources ------------------------------------------------------------------


def iter_echantillon(dossier: Path) -> Iterator[tuple[str, bytes]]:
    for f in sorted(dossier.rglob("*.xml")):
        yield f.name, f.read_bytes()


def iter_archive(zip_path: Path) -> Iterator[tuple[str, bytes]]:
    with zipfile.ZipFile(zip_path) as z:
        for nom in sorted(z.namelist()):
            if nom.endswith(".xml"):
                yield nom, z.read(nom)


def extraire(sources: Iterator[tuple[str, bytes]], journal) -> pd.DataFrame:
    lignes: list[dict] = []
    erreurs = 0
    for nom, contenu in sources:
        try:
            lignes += extraire_compte_rendu(contenu)
        except ET.ParseError as e:
            erreurs += 1
            print(f"XML illisible : {nom} ({e})", file=journal)
    print(f"comptes rendus illisibles : {erreurs}", file=journal)
    cols = [
        "compte_rendu",
        "date_seance",
        "legislature",
        "bibard",
        "bibards",
        "numero",
        "taille_groupe",
        "avis_gouvernement",
        "source_avis",
        "avis_formule",
        "avis_intervention",
        "avis_commission",
        "orateur_gouvernement",
        "extrait",
        "intervention",
    ]
    return pd.DataFrame(lignes, columns=cols)


def resume(df: pd.DataFrame) -> list[str]:
    r = [f"amendements discutés repérés : {len(df)} ({df.compte_rendu.nunique()} comptes rendus)"]
    vc = df.avis_gouvernement.fillna("aucun").value_counts()
    r.append("avis du gouvernement : " + ", ".join(f"{k} {v}" for k, v in vc.items()))
    return r


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--echantillon", action="store_true", help="comptes rendus de data/sample/")
    args = p.parse_args(argv)
    cfg = charger_config()
    norm = cfg["normalisation"]
    an = cfg["collecte"]["an"]
    debut = time.time()
    journal_path = (
        RACINE / "logs" / ("avis_cr_echantillon.log" if args.echantillon else "avis_cr.log")
    )
    journal_path.parent.mkdir(exist_ok=True)
    with journal_path.open("w", encoding="utf-8") as journal:
        if args.echantillon:
            sortie = RACINE / norm["avis_cr_echantillon"]
            sources = iter_echantillon(RACINE / an["dossier_echantillon"])
            df = extraire(sources, journal)
        else:
            sortie = RACINE / norm["avis_cr"]
            morceaux = []
            for leg in an["legislatures"]:
                z = RACINE / an["dossier_brut"] / str(leg) / "comptes_rendus.zip"
                if not z.exists():
                    print(f"absent : {z} (législature {leg})", file=journal)
                    continue
                morceaux.append(extraire(iter_archive(z), journal))
            df = pd.concat(morceaux, ignore_index=True) if morceaux else extraire(iter([]), journal)
        sortie.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(sortie, index=False)
        lignes = resume(df) + [
            f"durée : {time.time() - debut:.0f} s ; sortie : {sortie.relative_to(RACINE)}"
        ]
        print("\n".join(lignes), file=journal)
    print("\n".join(lignes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
