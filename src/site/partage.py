"""Image de partage du site (Open Graph, 1200 × 630), session 26, DECISIONS D-056.

Affichée par Discord, WhatsApp, LinkedIn… sous le lien du site. Même allure que le récit
d'accueil : papier, encre, bande de points Ben-Day bleus (style imprimé, session 27, D-058).
Elle ne montre que la question, pas la réponse ;
les années viennent des variables calculées par `src.site.donnees`.
"""

from __future__ import annotations

import io
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

LARGEUR, HAUTEUR = 1200, 630
QUESTION = ("Macron était-il vraiment ", "libéral", " ?")  # choix du chercheur (2026-12-12)


def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def police(dossier: Path, fichier: str, taille: int) -> ImageFont.FreeTypeFont:
    """Charge une police woff2 du site (décompressée en mémoire par fontTools)."""
    f = TTFont(dossier / fichier)
    f.flavor = None
    tampon = io.BytesIO()
    f.save(tampon)
    tampon.seek(0)
    return ImageFont.truetype(tampon, taille)


def _fond(fond: str, points: tuple[int, int, int]) -> Image.Image:
    """Papier et bande de points Ben-Day en bas, comme les portraits du récit."""
    img = Image.new("RGB", (LARGEUR, HAUTEUR), _hex(fond))
    d = ImageDraw.Draw(img)
    pas, r = 18, 3.4
    for j, y in enumerate(range(HAUTEUR - 112, HAUTEUR + pas, pas)):
        for x in range((pas // 2) * (j % 2), LARGEUR + pas, pas):
            d.ellipse((x - r, y - r, x + r, y + r), fill=points)
    return img


def image_partage(v: dict, palette: dict, polices: Path, chemin: Path, adresse: str) -> Path:
    """Écrit l'image de partage ; `v` = variables du site (`donnees.variables`).

    La question seule, sans la réponse (choix du chercheur, 2026-12-12) : le lecteur la
    découvre sur le site."""
    texte, lien = _hex(palette["texte"]), _hex(palette["lien"])
    img = _fond(palette["fond"], (112, 131, 230))  # bleu Ben-Day du thème ($benday)
    d = ImageDraw.Draw(img)
    mono = police(polices, "geist-mono-latin-400-normal.woff2", 22)
    serif = police(polices, "instrument-serif-latin-400-normal.woff2", 172)
    italique = police(polices, "instrument-serif-latin-400-italic.woff2", 172)
    m = 72  # marge
    c = v["corpus"]
    d.text((m, 58), f"BILAN DES PRÉSIDENCES MACRON · {c['annee_debut']}–{c['annee_fin']}",
           font=mono, fill=texte)  # fmt: skip
    for y in (98, 104):  # double filet, comme le bandeau du site
        d.line((m, y, LARGEUR - m, y), fill=texte, width=2)
    # deux lignes : « Macron était-il » / « vraiment libéral ? », « libéral » en italique bleu
    lignes = [[(QUESTION[0].split(" vraiment")[0], serif, texte)],
              [("vraiment ", serif, texte), (QUESTION[1], italique, lien),
               (QUESTION[2], serif, texte)]]  # fmt: skip
    for k, ligne in enumerate(lignes):
        x = m
        for morceau, f, couleur in ligne:
            d.text((x, 118 + 192 * k), morceau, font=f, fill=couleur)
            x += d.textlength(morceau, font=f)
    # adresse sur un cartouche de papier posé sur la trame
    largeur = d.textlength(adresse.upper(), font=mono)
    d.rectangle((m - 14, 548, m + largeur + 14, 590), fill=_hex(palette["fond"]), outline=texte)
    d.text((m, 556), adresse.upper(), font=mono, fill=texte)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    img.save(chemin, optimize=True)
    return chemin
