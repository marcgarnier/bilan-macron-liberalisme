"""Image de partage du site (Open Graph, 1200 × 630), session 26, DECISIONS D-056.

Affichée par Discord, WhatsApp, LinkedIn… sous le lien du site. Même allure que le récit
d'accueil : papier, encre, portrait en demi-teinte sur disque Ben-Day (D-058, D-059).
Elle ne montre que la question, en grand, et le portrait : ni réponse, ni étiquette, ni adresse.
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
    """Papier et grand disque de points Ben-Day à droite, derrière le portrait."""
    img = Image.new("RGB", (LARGEUR, HAUTEUR), _hex(fond))
    d = ImageDraw.Draw(img)
    pas, r = 18, 3.4
    cx, cy, rayon = 930, 360, 300  # disque, comme le portrait de l'accueil
    for j, y in enumerate(range(0, HAUTEUR + pas, pas)):
        for x in range((pas // 2) * (j % 2), LARGEUR + pas, pas):
            if (x - cx) ** 2 + (y - cy) ** 2 <= rayon**2:
                d.ellipse((x - r, y - r, x + r, y + r), fill=points)
    return img


def _portrait(chemin: Path, hauteur: int) -> Image.Image:
    """Portrait en demi-teinte du récit (PNG transparent écrit par `src.site.photos`)."""
    with Image.open(chemin) as p:
        p = p.convert("RGBA")
        return p.resize((round(p.width * hauteur / p.height), hauteur), Image.LANCZOS)


def image_partage(palette: dict, polices: Path, chemin: Path, portrait: Path | None = None) -> Path:
    """Écrit l'image de partage.

    La question seule, en grand, sans la réponse, ni étiquette, ni adresse (choix du
    chercheur, 2026-12-12) : le lecteur découvre la réponse sur le site. Un portrait de
    Macron en demi-teinte est posé en fond, à droite (D-059) ; par défaut celui de la
    question du récit."""
    texte, lien = _hex(palette["texte"]), _hex(palette["lien"])
    papier = _hex(palette["fond"])
    img = _fond(palette["fond"], (112, 131, 230))  # bleu Ben-Day du thème ($benday)
    portrait = portrait or polices.parent / "photos" / "question.png"
    if portrait.is_file():
        p = _portrait(portrait, 560)
        img.paste(p, (LARGEUR - p.width + 40, HAUTEUR - p.height), p)
    d = ImageDraw.Draw(img)
    serif = police(polices, "instrument-serif-latin-400-normal.woff2", 132)
    italique = police(polices, "instrument-serif-latin-400-italic.woff2", 132)
    m = 56  # marge
    # le bas à gauche reste libre : X y pose le nom du site par-dessus l'aperçu (D-064)
    # quatre lignes courtes, à gauche du visage : « Macron » / « était-il » / « vraiment » /
    # « libéral ? », « libéral » en italique bleu ; liseré de papier autour des lettres
    mots = QUESTION[0].split()
    lignes = [[(mot, serif, texte)] for mot in mots]
    lignes.append([(QUESTION[1], italique, lien), (QUESTION[2], serif, texte)])
    for k, ligne in enumerate(lignes):
        x = m
        for morceau, f, couleur in ligne:
            d.text((x, 26 + 116 * k), morceau, font=f, fill=couleur,
                   stroke_width=6, stroke_fill=papier)  # fmt: skip
            x += d.textlength(morceau, font=f)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    # JPEG léger : WhatsApp n'affiche pas l'aperçu d'une image de plus de 300 Ko environ
    img.convert("RGB").save(chemin, "JPEG", quality=82, optimize=True, progressive=True)
    return chemin
