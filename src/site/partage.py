"""Image de partage du site (Open Graph, 1200 × 630), session 26, DECISIONS D-056.

Affichée par Discord, WhatsApp, LinkedIn… sous le lien du site. Même allure que le récit
d'accueil (fond nuit, halo, polices du site). Elle ne montre que la question, pas la réponse ;
les années viennent des variables calculées par `src.site.donnees`.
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
    """Écrit l'image de partage ; `v` = variables du site (`donnees.variables`).

    La question seule, sans la réponse (choix du chercheur, 2026-12-12) : le lecteur la
    découvre sur le site."""
    texte, lien = _hex(palette["texte"]), _hex(palette["lien"])
    gris = (180, 184, 200)
    img = _fond(palette["fond"])
    d = ImageDraw.Draw(img)
    mono = police(polices, "geist-mono-latin-400-normal.woff2", 22)
    serif = police(polices, "instrument-serif-latin-400-normal.woff2", 172)
    italique = police(polices, "instrument-serif-latin-400-italic.woff2", 172)
    m = 72  # marge
    c = v["corpus"]
    d.text((m, 58), f"BILAN DES PRÉSIDENCES MACRON · {c['annee_debut']}–{c['annee_fin']}",
           font=mono, fill=gris)  # fmt: skip
    # deux lignes : « Macron était-il » / « vraiment libéral ? », « libéral » en italique orange
    lignes = [[(QUESTION[0].split(" vraiment")[0], serif, texte)],
              [("vraiment ", serif, texte), (QUESTION[1], italique, lien),
               (QUESTION[2], serif, texte)]]  # fmt: skip
    for k, ligne in enumerate(lignes):
        x = m
        for morceau, f, couleur in ligne:
            d.text((x, 118 + 192 * k), morceau, font=f, fill=couleur)
            x += d.textlength(morceau, font=f)
    d.text((m, 548), adresse.upper(), font=mono, fill=gris)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    img.save(chemin, optimize=True)
    return chemin
