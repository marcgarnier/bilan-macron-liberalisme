"""Image de partage du site (Open Graph, 1200 × 630), session 26, DECISIONS D-056.

Affichée par Discord, WhatsApp, LinkedIn… sous le lien du site. Même allure que le récit
d'accueil : papier, encre, portrait en demi-teinte sur disque Ben-Day (D-058, D-059).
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


def image_partage(v: dict, palette: dict, polices: Path, chemin: Path, adresse: str,
                  portrait: Path | None = None) -> Path:  # fmt: skip
    """Écrit l'image de partage ; `v` = variables du site (`donnees.variables`).

    La question seule, sans la réponse (choix du chercheur, 2026-12-12) : le lecteur la
    découvre sur le site. Un portrait de Macron en demi-teinte est posé en fond, à droite
    (choix du chercheur, 2026-12-12, D-059) ; par défaut celui de la question du récit."""
    texte, lien = _hex(palette["texte"]), _hex(palette["lien"])
    papier = _hex(palette["fond"])
    img = _fond(palette["fond"], (112, 131, 230))  # bleu Ben-Day du thème ($benday)
    portrait = portrait or polices.parent / "photos" / "question.png"
    if portrait.is_file():
        p = _portrait(portrait, 560)
        img.paste(p, (LARGEUR - p.width + 40, HAUTEUR - p.height), p)
    d = ImageDraw.Draw(img)
    mono = police(polices, "geist-mono-latin-400-normal.woff2", 22)
    serif = police(polices, "instrument-serif-latin-400-normal.woff2", 122)
    italique = police(polices, "instrument-serif-latin-400-italic.woff2", 122)
    m = 64  # marge
    c = v["corpus"]
    etiquette = f"BILAN DES PRÉSIDENCES MACRON · {c['annee_debut']}–{c['annee_fin']}"
    d.rectangle((m - 10, 48, m + d.textlength(etiquette, font=mono) + 10, 88), fill=papier)
    d.text((m, 56), etiquette, font=mono, fill=texte)
    # quatre lignes courtes, à gauche du visage : « Macron » / « était-il » / « vraiment » /
    # « libéral ? », « libéral » en italique bleu ; liseré de papier autour des lettres
    mots = QUESTION[0].split()
    lignes = [[(mot, serif, texte)] for mot in mots]
    lignes.append([(QUESTION[1], italique, lien), (QUESTION[2], serif, texte)])
    for k, ligne in enumerate(lignes):
        x = m
        for morceau, f, couleur in ligne:
            d.text((x, 96 + 108 * k), morceau, font=f, fill=couleur,
                   stroke_width=6, stroke_fill=papier)  # fmt: skip
            x += d.textlength(morceau, font=f)
    # adresse sur un cartouche de papier
    largeur = d.textlength(adresse.upper(), font=mono)
    d.rectangle((m - 14, 556, m + largeur + 14, 598), fill=papier, outline=texte)
    d.text((m, 564), adresse.upper(), font=mono, fill=texte)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    img.save(chemin, optimize=True)
    return chemin
