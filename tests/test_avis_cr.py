"""Tests de l'extraction de l'avis du gouvernement depuis les comptes rendus (D-012).

Compte rendu synthétique reproduisant la structure Syceron (espace de noms, attributs
`adt`/`bibard`, balise `qualite`, paragraphes répétés dans `interExtraction`).
"""

import pytest

from src.normalize.avis_cr import avis_formule, avis_par_numero, classer_avis, extraire_compte_rendu


@pytest.mark.parametrize(
    "texte, attendu",
    [
        ("Avis défavorable.", "D"),
        ("Défavorable.", "D"),
        ("Favorable.", "F"),
        ("Je m'en remets à la sagesse de l'Assemblée.", "S"),
        ("Demande de retrait ; à défaut, avis défavorable.", "R"),
        ("Je vous invite à le retirer, sinon avis défavorable.", "R"),
        ("Même avis.", "MEME"),
        ("Je rejoins l'avis de Mme la rapporteure.", "MEME"),
        ("Je ne suis pas favorable à cet amendement.", "D"),
        ("Favorable à l'amendement, défavorable au sous-amendement.", "M"),
        ("Cet amendement est satisfait par la rédaction actuelle.", "I"),
        # Intervention longue : la formule explicite est cherchée dans tout le texte.
        (
            "Vous proposez une mesure intéressante. " * 5 + "C'est pourquoi j'émets un avis "
            "défavorable. Le dispositif existe déjà. Nous en reparlerons.",
            "D",
        ),
        ("", "I"),
    ],
)
def test_classer_avis(texte, attendu):
    assert classer_avis(texte) == attendu


def test_avis_formule():
    assert avis_formule(
        "(L’amendement no 7, repoussé par la commission et le gouvernement, n’est pas adopté.)"
    ) == (["7"], "D")
    assert avis_formule(
        "(Les amendements nos 9 et 12, acceptés par le gouvernement, sont successivement adoptés.)"
    ) == (["9", "12"], "F")
    assert avis_formule(
        "(L’amendement no 4, repoussé par la commission, accepté par le gouvernement, est adopté.)"
    ) == (["4"], "F")
    # Les numéros après « en conséquence » ne sont pas ceux du vote.
    assert avis_formule(
        "(L’amendement no 5, accepté par le gouvernement, est adopté ; en conséquence, "
        "l’amendement no 8 tombe.)"
    ) == (["5"], "F")
    assert avis_formule("(L’amendement no 6 n’est pas adopté.)") is None
    # Listes à virgules : tous les numéros du sujet (D-013).
    assert avis_formule(
        "(Les amendements nos 967, 968, 969, 971 et 972, acceptés par le Gouvernement, "
        "sont successivement adoptés.)"
    ) == (["967", "968", "969", "971", "972"], "F")
    # « amendements identiques nos » (D-013).
    assert avis_formule(
        "(Les amendements identiques nos 194 et 922, repoussés par le Gouvernement, "
        "ne sont pas adoptés.)"
    ) == (["194", "922"], "D")
    assert avis_formule(
        "(Les amendements identiques nos 221, 348, 846 et 990, le Gouvernement s’en étant "
        "remis à la sagesse de l’Assemblée, sont adoptés.)"
    ) == (["221", "348", "846", "990"], "S")
    assert avis_formule(
        "(L ' amendement no 4645 rectifié, repoussé par la commission et le Gouvernement, "
        "n'est pas adopté.)"
    ) == (["4645"], "D")
    assert avis_formule(
        "(Les amendements nos 12 deuxième rectification, 13 rectifié bis et 14, acceptés par "
        "le Gouvernement, sont successivement adoptés.)"
    ) == (["12", "13", "14"], "F")
    # « no X et identiques » : seul X est lu (les identiques ne sont pas énumérés).
    assert avis_formule(
        "(Les amendements no 36071 et identiques, repoussés par le Gouvernement, "
        "ne sont pas adoptés.)"
    ) == (["36071"], "D")
    assert avis_formule("Avis défavorable.") is None


def test_avis_par_numero():
    t = (
        "Avis défavorable aux amendements identiques nos 49 et 391 "
        "et favorable à l’amendement no 872."
    )
    assert avis_par_numero(t) == {"49": "D", "391": "D", "872": "F"}


NS = "http://schemas.assemblee-nationale.fr/referentiel"


def _p(ordre, texte, code="PAROLE_GENERIQUE", president=False, qualite=None, adt="", nom="X"):
    role = ' roledebat="president"' if president else ""
    attrs = f'id_syceron="{ordre}" ordre_absolu_seance="{ordre}" code_grammaire="{code}"{role}'
    if adt:
        attrs += f' adt=" {adt}" bibard=" (n[[o]] 2520)"'
    q = f"<qualite>{qualite}</qualite>" if qualite else "<qualite/>"
    return (
        f"<paragraphe {attrs}><orateurs><orateur><nom>{nom}</nom><id>1</id>{q}</orateur>"
        f"</orateurs><texte>{texte}</texte></paragraphe>"
    )


def _cr(paragraphes: list[str]) -> bytes:
    corps = "".join(paragraphes)
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><compteRendu xmlns="{NS}">'
        "<uid>CRSANR5L17S2026O1N182</uid><metadonnees><dateSeance>20260324150000000</dateSeance>"
        f"<legislature>17</legislature></metadonnees><contenu>{corps}</contenu></compteRendu>"
    ).encode()


def test_extraire_compte_rendu():
    pres = "Mme la présidente"
    paras = [
        # Amendement 6 : avis oral après la question du président.
        _p(
            1,
            "La parole est à M. Martin, pour soutenir l’amendement no 6.",
            "DISC_ARTICLES_3_1",
            president=True,
            adt="6",
            nom=pres,
        ),
        _p(2, "Cet amendement de repli vise à sécuriser…", "DISC_ARTICLES_3_4_1", adt="6"),
        _p(3, "Quel est l’avis de la commission ?", president=True, nom=pres),
        _p(4, "Défavorable.", qualite="rapporteur"),
        _p(5, "Quel est l’avis du gouvernement ?", president=True, nom=pres),
        _p(6, "Dommage !", "INTERRUPTION_1_10", qualite="ministre délégué"),
        _p(7, "Même avis.", qualite="ministre délégué"),
        _p(8, "Je mets aux voix l’amendement no 6.", "SCRUT_PUB_ADT_1_2", president=True, nom=pres),
        # Amendements 12 et 13 en discussion commune, avis différenciés.
        _p(
            9,
            "La parole est à Mme Feld, pour soutenir l’amendement no 12.",
            "DISC_ARTICLES_3_1",
            president=True,
            adt="12",
            nom=pres,
        ),
        _p(
            10,
            "La parole est à M. Weber, pour soutenir l’amendement no 13.",
            "DISC_ARTICLES_3_1",
            president=True,
            adt="13",
            nom=pres,
        ),
        _p(11, "Quel est l’avis du gouvernement ?", president=True, nom=pres),
        _p(12, "Favorable au no 12 et défavorable au no 13.", qualite="ministre"),
        _p(13, "(L’amendement no 12 est adopté.)", "ADOP_ADT"),
        # Amendements 9 et 14 votés sans débat : seule la formule donne l'avis.
        _p(
            14,
            "(Les amendements nos 9 et 14, repoussés par la commission et le gouvernement, "
            "successivement mis aux voix, ne sont pas adoptés.)",
            "ADT_SORTS_DIRECT_1_20",
        ),
    ]
    lignes = {r["numero"]: r for r in extraire_compte_rendu(_cr(paras))}
    assert set(lignes) == {"6", "12", "13", "9", "14"}
    assert lignes["6"]["avis_gouvernement"] == "D"  # « même avis » que la commission
    assert lignes["6"]["source_avis"] == "intervention"
    assert lignes["6"]["bibard"] == "2520" and lignes["6"]["legislature"] == 17
    assert lignes["6"]["date_seance"] == "2026-03-24"
    assert lignes["12"]["avis_gouvernement"] == "F"
    assert lignes["13"]["avis_gouvernement"] == "D"
    assert lignes["12"]["taille_groupe"] == 2
    assert lignes["9"]["avis_gouvernement"] == "D" and lignes["9"]["source_avis"] == "formule"


def test_ancien_format_xv_adt_sur_les_interventions():
    """XVe (2017-2021) : `adt` figure aussi sur les interventions (`DISC_ARTICLES_1_*`).

    La réponse du ministre ne doit pas ouvrir un nouveau groupe (D-013).
    """
    pres = "M. le président"
    i = "DISC_ARTICLES_1_30_1"
    paras = [
        _p(
            1,
            "Je suis saisi de deux amendements identiques, nos 194 et 922.",
            "DISC_ARTICLES_3_9_1",
            president=True,
            adt="194",
            nom=pres,
        ),
        _p(2, "Il vise la suppression de l’alinéa 6.", "DISC_ARTICLES_3_9", adt="194"),
        _p(
            3,
            "La parole est à Mme Ménard, pour soutenir l’amendement no 922.",
            "DISC_ARTICLES_3_1",
            president=True,
            adt="922",
            nom=pres,
        ),
        _p(4, "Je propose également de supprimer cet alinéa.", "DISC_ARTICLES_3_4_1", adt="922"),
        _p(5, "Quel est l’avis de la commission ?", i, adt="922", nom=pres),
        _p(6, "Avis défavorable.", i, qualite="rapporteure", adt="922"),
        _p(7, "Quel est l’avis du Gouvernement ?", i, adt="922", nom=pres),
        _p(8, "Même avis.", i, qualite="garde des sceaux", adt="922"),
        _p(9, "La parole est à Mme Ménard.", i, adt="922", nom=pres),
        _p(10, "Je maintiens mon amendement.", i, adt="922"),
        _p(11, "(Les amendements identiques nos 194 et 922 ne sont pas adoptés.)", "REJET_ADT"),
        _p(
            12,
            "La parole est à M. Terlier, pour soutenir l’amendement no 1446.",
            "DISC_ARTICLES_3_1",
            president=True,
            adt="1446",
            nom=pres,
        ),
        _p(13, "Quel est l’avis du Gouvernement ?", i, adt="1446", nom=pres),
        _p(14, "Favorable : je l’ai moi-même défendu.", i, qualite="garde des sceaux", adt="1446"),
        # Annonce du président sous un code d'intervention : ouvre bien un groupe.
        _p(
            15,
            "La parole est à M. Bouloux, pour soutenir l’amendement no 81.",
            i,
            adt="81",
            nom=pres,
        ),
        _p(16, "Quel est l’avis du Gouvernement ?", i, adt="81", nom=pres),
        _p(17, "Défavorable.", i, qualite="ministre", adt="81"),
    ]
    lignes = {r["numero"]: r for r in extraire_compte_rendu(_cr(paras))}
    assert set(lignes) == {"194", "922", "1446", "81"}
    assert lignes["81"]["avis_gouvernement"] == "D" and lignes["1446"]["taille_groupe"] == 1
    assert lignes["194"]["taille_groupe"] == 2
    assert lignes["194"]["avis_gouvernement"] == "D"  # « même avis » que la commission
    assert lignes["922"]["avis_gouvernement"] == "D"
    assert lignes["922"]["source_avis"] == "intervention"
    assert lignes["1446"]["avis_gouvernement"] == "F"


def test_avis_formule_longue_liste_rapide():
    """Pas de retour arrière exponentiel sur les longues listes (réforme des retraites, XVe)."""
    import time

    liste = ", ".join(str(n) for n in range(30000, 31500))
    debut = time.perf_counter()
    assert (
        avis_formule(f"(Les amendements nos {liste} ne sont pas adoptés par le Gouvernement.)")
        is None
    )
    assert avis_formule(
        f"(Les amendements identiques nos {liste}, repoussés par le Gouvernement, "
        "ne sont pas adoptés.)"
    ) == ([str(n) for n in range(30000, 31500)], "D")
    assert time.perf_counter() - debut < 2
