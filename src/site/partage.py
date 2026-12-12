"""Image de partage du site (Open Graph, 1200 × 630), session 26, DECISIONS D-056.

Affichée par Discord, WhatsApp, LinkedIn… sous le lien du site. Même allure que le récit
d'accueil (fond nuit, halo, trois polices du site) ; la réponse (« Non. ») et le nombre
d'articles viennent des variables calculées par `src.site.donnees`, jamais tapés.
"""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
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


def _fond(fond: str) -> Image.Image:
    """Fond nuit et halo braise en bas, comme le chapitre « En bref »."""
    y, x = np.mgrid[0:HAUTEUR, 0:LARGEUR].astype(float)
    d = np.sqrt(
        ((x - LARGEUR / 2) / (0.75 * LARGEUR)) ** 2 + ((y - 1.12 * HAUTEUR) / (0.7 * HAUTEUR)) ** 2
    )
    a = np.clip(1 - d, 0, 1) ** 1.6
    base = np.array(_hex(fond), float)
    braise = np.array((122, 58, 20), float)
    img = base + a[..., None] * (braise - base)
    return Image.fromarray(img.astype(np.uint8), "RGB")


def image_partage(v: dict, palette: dict, polices: Path, chemin: Path, adresse: str) -> Path:
    """Écrit l'image de partage ; `v` = variables du site (`donnees.variables`)."""
    texte, lien = _hex(palette["texte"]), _hex(palette["lien"])
    gris = (180, 184, 200)
    img = _fond(palette["fond"])
    d = ImageDraw.Draw(img)
    mono = police(polices, "geist-mono-latin-400-normal.woff2", 22)
    serif = police(polices, "instrument-serif-latin-400-normal.woff2", 72)
    italique = police(polices, "instrument-serif-latin-400-italic.woff2", 72)
    gras = police(polices, "archivo-latin-900-normal.woff2", 230)
    phrase = police(polices, "instrument-serif-latin-400-normal.woff2", 40)
    m = 72  # marge
    c = v["corpus"]
    d.text((m, 58), f"BILAN DES PRÉSIDENCES MACRON · {c['annee_debut']}–{c['annee_fin']}",
           font=mono, fill=gris)  # fmt: skip
    x = m
    for morceau, f in zip(QUESTION, (serif, italique, serif), strict=True):
        d.text((x, 105), morceau, font=f, fill=texte)
        x += d.textlength(morceau, font=f)
    mot = v["accroche"]["mot"].upper()
    d.text((m - 8, 185), mot, font=gras, fill=lien)
    n = str(c["adoptes"]).replace("\u202f", " ").replace("\u00a0", " ")  # glyphes absents
    d.text((m, 440), f"D’après {n} articles de loi adoptés depuis {c['annee_debut']}.",
           font=phrase, fill=texte)  # fmt: skip
    d.text((m, 548), adresse.upper(), font=mono, fill=gris)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    img.save(chemin, optimize=True)
    return chemin
