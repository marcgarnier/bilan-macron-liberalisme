"""Exclusions du codebook (section 4) et périmètre du corpus, par règles textuelles.

Aucune ligne n'est supprimée : chaque disposition exclue reçoit un motif (colonne
`exclusion`), le premier dans l'ordre de `MOTIFS`. Les règles sont volontairement
étroites : un cas douteux reste dans le corpus et sera codé (au besoin « non pertinent »).

Motifs tirés du tableau des exclusions du codebook :
    ratification_traite        loi (ou projet) autorisant la ratification ou l'approbation
                               d'un traité, d'un accord ou d'une convention ;
    loi_reglement              loi de règlement / d'approbation des comptes ;
    codification               ordonnance ou décret portant partie législative ou
                               réglementaire d'un code (codification à droit constant) ;
    habilitation_ordonnance    article habilitant le Gouvernement à légiférer par
                               ordonnance (article 38 de la Constitution) ;
    ratification_ordonnance    article qui ne fait que ratifier une ou plusieurs ordonnances ;
    entree_vigueur_execution   article d'exécution (« … est chargé de l'exécution du présent
                               décret ») ou d'entrée en vigueur pure et brève.

Motifs de périmètre (codebook, section 4, définition des couches et de la période) :
    hors_periode               publié (ou déposé) avant le 14 mai 2017 ;
    decret_individuel          décret non numéroté (nominations, naturalisations…) : seuls
                               les décrets réglementaires font partie de la couche 1 ;
    publication_traite         décret portant publication d'un accord international ou d'un
                               acte d'une organisation internationale (résolution, mesure,
                               liste officielle) (analogue de la ratification ; D-011, D-040) ;

Motifs tirés de la règle 11 (v0.5, gestion interne de l'administration ; D-040), décrets :
    statut_agents_publics      statut particulier, corps, cadre d'emplois, emplois de
                               direction, échelonnement ou classement indiciaire ;
    organisation_ministeres    attributions d'un ministre, organisation de l'administration
                               centrale.
    texte_non_legislatif       amendement à une proposition de résolution ou au règlement ;
    motion                     motion de procédure enregistrée parmi les amendements (Sénat).
"""

from __future__ import annotations

import re

MOTIFS = [
    "hors_periode",
    "decret_individuel",
    "texte_non_legislatif",
    "motion",
    "ratification_traite",
    "publication_traite",
    "loi_reglement",
    "codification",
    "statut_agents_publics",
    "organisation_ministeres",
    "habilitation_ordonnance",
    "ratification_ordonnance",
    "entree_vigueur_execution",
]

_APOS = re.compile(r"[’ʼ`´]")


def _n(t) -> str:
    if not isinstance(t, str):
        return ""
    return re.sub(r"\s+", " ", _APOS.sub("'", t)).strip()


# --- Règles au niveau du texte (titre) ---------------------------------------------------

RE_RATIFICATION_TRAITE = re.compile(
    r"\bautorisant (?:la ratification|l'approbation|l'adh[ée]sion|l'acceptation)\b", re.I
)
RE_LOI_REGLEMENT = re.compile(
    r"\b(?:portant r[èe]glement (?:d[ue]finitif )?du budget"
    r"|de r[èe]glement du budget"
    r"|relati(?:f|ve) aux r[ée]sultats de la gestion et portant approbation des comptes"
    r"|d'approbation des comptes)\b",
    re.I,
)
RE_CODIFICATION = re.compile(
    r"\b(?:portant|relati(?:f|ve) [àa]) (?:la )?"
    # rang de la partie : « portant sixième partie réglementaire du code » (D-025)
    r"(?:(?:premi|deuxi|troisi|quatri|cinqui|sixi|septi|huiti|neuvi)[èe]me )?"
    r"partie (?:l[ée]gislative|r[ée]glementaire)(?: \(?[^)]*\)?)? du code\b"
    # « portant réécriture du code de procédure pénale (partie législative) » (D-025)
    r"|\bportant r[ée][ée]criture du code\b[^()]*"
    r"\((?:partie )?(?:l[ée]gislative|r[ée]glementaire)\)",
    re.I,
)
RE_PUBLICATION_TRAITE = re.compile(
    r"\bportant publication (?:de l'|du |des |de la )"
    r"(?:accord|convention|trait[ée]|protocole|amendement|avenant|arrangement|[ée]change"
    r"|d[ée]cision|r[èe]glement|statuts|m[ée]morandum|charte|acte"
    # actes d'organisations internationales (D-040)
    r"|r[ée]solution|mesure|liste officielle|recommandation)",
    re.I,
)
RE_STATUT_AGENTS = re.compile(
    r"\b(?:statuts? particuliers?|dispositions statutaires|[ée]chelonnement indiciaire"
    r"|classement indiciaire|grille indiciaire|cadres? d'emplois|emplois? de direction"
    r"|corps (?:des|de l'|de la|du) )",
    re.I,
)
RE_ORGANISATION_MINISTERES = re.compile(
    r"\b(?:relatif aux attributions d"
    r"|(?:portant|relatif [àa] l') ?organisation de l'administration centrale)",
    re.I,
)


def motif_titre(titre, nature: str | None = None) -> str | None:
    """Motif d'exclusion qui vaut pour tout un texte, d'après son titre."""
    t = _n(titre)
    if not t:
        return None
    if RE_RATIFICATION_TRAITE.search(t):
        return "ratification_traite"
    if nature == "DECRET" and RE_PUBLICATION_TRAITE.search(t):
        return "publication_traite"
    if RE_LOI_REGLEMENT.search(t):
        return "loi_reglement"
    if nature in ("ORDONNANCE", "DECRET") and est_codification(t):
        return "codification"
    if nature == "DECRET" and RE_STATUT_AGENTS.search(t):
        return "statut_agents_publics"
    if nature == "DECRET" and RE_ORGANISATION_MINISTERES.search(t):
        return "organisation_ministeres"
    return None


# Codifications qui ont réformé le fond : codées comme des réformes ordinaires (D-026).
RE_CODE_REFORME = re.compile(r"\bcode de la justice p[ée]nale des mineurs\b", re.I)
# Textes mixtes : codification annoncée avec des changements de fond (D-026). Les
# « diverses mesures de coordination » restent des codifications.
RE_MIXTE = re.compile(
    r"\bet (?:transposant|portant|modifiant|fixant|adaptant|compl[ée]tant"
    r"|diverses? (?:modifications?|dispositions?))\b",
    re.I,
)
# Référence à un autre texte : « … d'application de l'ordonnance n° … portant partie
# législative du code … » ne fait pas du décret une codification (D-026).
RE_REFERENCE = re.compile(r"\b(?:de l'ordonnance|du d[ée]cret|de la loi) n\s?[°o]", re.I)


def est_codification(titre: str) -> bool:
    """Le titre annonce-t-il une codification à droit constant (pour tout le texte) ?"""
    t = RE_REFERENCE.split(titre, maxsplit=1)[0]
    if not RE_CODIFICATION.search(t):
        return False
    return not (RE_CODE_REFORME.search(t) or RE_MIXTE.search(t))


# --- Règles au niveau de l'article --------------------------------------------------------

# « Le Gouvernement est autorisé, dans les conditions prévues à l'article 38 de la
# Constitution, à prendre par ordonnances… » et variantes (« habilité », « par voie
# d'ordonnance »).
RE_HABILITATION = re.compile(
    r"\b(?:autoris|habilit)[ée]e?s?\b[^.]{0,250}?\b[àa] prendre\b[^.]{0,250}?"
    r"\bpar (?:voie d')?ordonnances?\b",
    re.I,
)

# Une phrase qui ratifie une ou plusieurs ordonnances, sans rien d'autre.
RE_PHRASE_RATIFICATION = re.compile(
    r"(?:[IVX]+\s*[.\-–]\s*[-–]?\s*)?"
    r"(?:l'|les )ordonnances? (?:n° ?[\d\-]+ )?[^.]*?(?:est|sont) ratifi[ée]e?s?\s*\.?",
    re.I,
)
RE_EXECUTION = re.compile(
    r"^(?:[^.]{0,600}?)\b(?:est|sont) charg[ée]e?s?,? (?:chacun|chacune)?[^.]{0,80}?"
    r"de l'ex[ée]cution d(?:u|e la) pr[ée]sente?s? (?:d[ée]cret|ordonnance|loi)\b",
    re.I,
)
RE_EXECUTION_LOI = re.compile(
    r"^la pr[ée]sente loi sera ex[ée]cut[ée]e comme loi de l'[ÉE]tat", re.I
)
RE_ENTREE_VIGUEUR = re.compile(
    r"^(?:le pr[ée]sent d[ée]cret|la pr[ée]sente (?:loi|ordonnance)|les dispositions du "
    r"pr[ée]sent (?:d[ée]cret|article)|les dispositions de la pr[ée]sente (?:loi|ordonnance))"
    r" entre(?:nt)? en vigueur\b",
    re.I,
)
LONGUEUR_MAX_FORMULE = 400  # au-delà, l'article contient vraisemblablement autre chose


def motif_article(texte) -> str | None:
    """Motif d'exclusion propre à un article, d'après son texte."""
    t = _n(texte)
    if not t:
        return None
    if RE_HABILITATION.search(t):
        return "habilitation_ordonnance"
    reste = RE_PHRASE_RATIFICATION.sub("", t)
    if reste != t and not re.sub(r"[\s.;,\-–IVX]+", "", reste):
        return "ratification_ordonnance"
    if len(t) <= LONGUEUR_MAX_FORMULE and (
        RE_EXECUTION.search(t) or RE_EXECUTION_LOI.search(t) or RE_ENTREE_VIGUEUR.search(t)
    ):
        return "entree_vigueur_execution"
    return None


def premier_motif(*motifs) -> str | None:
    """Le motif prioritaire (ordre de `MOTIFS`) parmi ceux fournis."""
    presents = {m for m in motifs if m}
    for m in MOTIFS:
        if m in presents:
            return m
    return None
