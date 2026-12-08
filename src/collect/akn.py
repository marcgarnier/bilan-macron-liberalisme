"""Parseur des textes du Sénat au format Akoma Ntoso (base « Monalisa »).

Le Sénat publie depuis le 1er décembre 2019 le dispositif de chaque projet ou proposition
de loi déposé ou adopté au Sénat, un fichier XML par texte
(`https://www.senat.fr/akomantoso/<signet>.akn.xml`). Le NOR du texte figure dans
l'URI de l'œuvre (`/akn/fr/pjl/SFHA2608924L`), ce qui permet le lien avec le JORF.

Deux tables :
    textes_akn   : une ligne par fichier (NOR, signet du dossier, nature, date, étapes) ;
    articles_akn : une ligne par article, texte des alinéas dans l'ordre du document.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"
NS_PARLEMENT = "{http://data.parlement.fr/v1}"
DIVISIONS = ("book", "part", "title", "chapter", "section", "subsection", "paragraph")
_RE_NOR = re.compile(r"^[A-Z]{4}\d{7}[A-Z]$")
# Espaces (dont insécables U+00A0, U+202F, U+2007) ramenés à une espace simple ; trait
# d'union insécable U+2011 ramené à « - » (références « article 375-1 » comparables au JORF).
_RE_ESPACES = re.compile(r"[ \t\r\f\v   ]+")
_TIRETS = str.maketrans({"‑": "-"})


def _compact(s: str) -> str:
    return re.sub(r"\s", "", s)


def _local(tag: str) -> str:
    return tag.split("}", 1)[-1]


def _texte(e: ET.Element | None) -> str | None:
    if e is None:
        return None
    t = _RE_ESPACES.sub(" ", "".join(e.itertext())).translate(_TIRETS).strip()
    return t or None


def _alias(work: ET.Element, nom: str) -> str | None:
    for a in work.iter(NS + "FRBRalias"):
        if a.get("name") == nom:
            return a.get("value")
    return None


def _date(parent: ET.Element | None) -> tuple[str | None, str | None]:
    if parent is None:
        return None, None
    d = parent.find(NS + "FRBRdate")
    return (d.get("date"), (d.get("name") or "").lstrip("#")) if d is not None else (None, None)


def texte_article(article: ET.Element) -> str:
    """Texte d'un article : chaque `p` sur sa ligne, numéros d'alinéa (1°, a)…) conservés.

    Dans le XML du Sénat, un alinéa contient son numéro (`num`), ses sous-alinéas puis
    son propre contenu (`content`) : « 1° » > « a) » > texte cité, puis « a) Après le
    premier alinéa, il est inséré… ». L'ordre de lecture est rétabli : numéro, contenu
    propre, puis sous-alinéas. Le numéro n'est pas répété quand le contenu commence déjà
    par lui ; il est collé au contenu sinon, ou laissé seul si l'alinéa n'a pas de contenu.
    """
    lignes: list[str] = []

    def contenu(e: ET.Element) -> list[str]:
        sortie = []
        for x in e.iter():
            nom = _local(x.tag)
            if nom == "p":
                t = _texte(x)
                if t:
                    sortie.append(t)
            elif nom == "tr":
                cellules = [_texte(c) or "" for c in x if _local(c.tag) in ("td", "th")]
                sortie.append(" | ".join(cellules))
        return sortie

    def visiter(e: ET.Element, racine: bool = False) -> None:
        num = None if racine else _texte(e.find(NS + "num"))
        propres: list[str] = []
        for c in e.findall(NS + "content"):
            propres.extend(contenu(c))
        if num:
            if propres and _compact(propres[0]).startswith(_compact(num)):
                pass
            elif propres:
                propres[0] = f"{num} {propres[0]}"
            else:
                propres = [num]
        lignes.extend(propres)
        for enfant in e:
            if _local(enfant.tag) not in ("num", "heading", "content"):
                if _local(enfant.tag) in ("p", "table"):
                    lignes.extend(contenu(enfant))
                else:
                    visiter(enfant)

    visiter(article, racine=True)
    return "\n".join(lignes)


def parser_fichier(chemin: Path) -> tuple[dict, list[dict]]:
    racine = ET.parse(chemin).getroot()
    doc = next(iter(racine))
    work = racine.find(f".//{NS}FRBRWork")
    expr = racine.find(f".//{NS}FRBRExpression")
    uri = work.find(NS + "FRBRuri").get("value") if work is not None else None
    nor = uri.rsplit("/", 1)[-1] if uri else None
    date_expr, evt_expr = _date(expr)
    date_work, _ = _date(work)
    etapes = [
        {
            "date": s.get("date"),
            "resultat": s.get("outcome"),
            "par": (s.get("by") or "").lstrip("#"),
            "lecture": (s.get("refersTo") or "").lstrip("#"),
            "href": s.get("href"),
        }
        for s in racine.iter(NS + "step")
    ]
    fichier = chemin.name.removesuffix(".akn.xml")
    texte = {
        "fichier": fichier,
        "type_document": _local(doc.tag),
        "nature": doc.get("name"),
        "uri_oeuvre": uri,
        "nor": nor if nor and _RE_NOR.match(nor) else None,
        "uri_expression": expr.find(NS + "FRBRuri").get("value") if expr is not None else None,
        "date_presentation": date_work,
        "date_version": date_expr,
        "evenement_version": evt_expr,
        "intitule_court": _alias(work, "intitule-court") if work is not None else None,
        "signet_dossier": _alias(work, "signet-dossier-legislatif-senat")
        if work is not None
        else None,
        "url_dossier_senat": _alias(work, "url-senat") if work is not None else None,
        "url_dossier_an": _alias(work, "url-AN") if work is not None else None,
        "auteurs": [
            (a.get("href") or "").lstrip("#")
            for a in (work.iter(NS + "FRBRauthor") if work is not None else [])
        ],
        "titre": _texte(racine.find(f".//{NS}docTitle")),
        "etapes": etapes,
    }

    articles: list[dict] = []
    corps = racine.find(f".//{NS}body")
    if corps is not None:

        def parcourir(e: ET.Element, chemin_divisions: list[str]) -> None:
            for enfant in e:
                nom = _local(enfant.tag)
                if nom == "article":
                    articles.append(
                        {
                            "fichier": fichier,
                            "nor": texte["nor"],
                            "ordre": len(articles) + 1,
                            "eid": enfant.get("eId"),
                            "guid": enfant.get("GUID"),
                            "numero": _texte(enfant.find(NS + "num")),
                            "intitule": _texte(enfant.find(NS + "heading")),
                            "mention": enfant.get(NS_PARLEMENT + "mention"),
                            "divisions": " > ".join(chemin_divisions) or None,
                            "nb_alineas": sum(1 for _ in enfant.iter(NS + "alinea")),
                            "texte": texte_article(enfant),
                        }
                    )
                elif nom in DIVISIONS:
                    titre = " ".join(
                        t
                        for t in (
                            _texte(enfant.find(NS + "num")),
                            _texte(enfant.find(NS + "heading")),
                        )
                        if t
                    )
                    parcourir(enfant, chemin_divisions + ([titre] if titre else []))
                else:
                    parcourir(enfant, chemin_divisions)

        parcourir(corps, [])
    texte["nb_articles"] = len(articles)
    return texte, articles


def lire_liste(chemin: Path) -> list[dict]:
    """Liste publiée par le Sénat (`depots.xml`, `adoptions.xml`) : URL et date de mise à jour."""
    racine = ET.parse(chemin).getroot()
    sortie = []
    for t in racine.iter("text"):
        url = (t.findtext("url") or "").strip()
        if url:
            sortie.append(
                {"url": url, "modifie_le": (t.findtext("lastModifiedDateTime") or "").strip()}
            )
    return sortie
