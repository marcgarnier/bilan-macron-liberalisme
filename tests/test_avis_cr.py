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
