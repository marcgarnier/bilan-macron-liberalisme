"""Portraits du site en style imprimé : détourage, puis demi-teinte (session 26, D-058).

Entrée : `photo macron/` (photos fournies par le chercheur, qui en détient les droits ; non
versionnées). Sortie : `site/photos/<nom>.png`, silhouette détourée rendue en points noirs
(demi-teinte à 45°, taille du point selon l'ombre) sur fond transparent ; la trame de points
bleus (Ben-Day) est dessinée par le CSS du site, derrière.

Le détourage utilise rembg (modèle bria-rmbg 2.0, licence CC BY-NC 4.0, usage non
commercial), outil local qui n'est pas une dépendance du
projet ni de la CI :

    uv run --with "rembg[cpu]" python -m src.site.photos
"""

from __future__ import annotations

import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from src.normalize.commun import RACINE

SOURCE = RACINE / "photo macron"
SORTIE = RACINE / "site" / "photos"

# nom de sortie -> (début du nom du fichier source, largeur de sortie en pixels, recadrage
# en fractions gauche, haut, droite, bas ; la mention de copyright incrustée est retirée de
# l'image et reprise dans les crédits du site)
PHOTOS = {
    "question": ("images.jpeg", 900, (0, 0, 1, 1)),
    "en-bref": ("images (1).jpeg", 700, (0, 0, 1, 1)),
    "economie": ("B9730338100Z", 900, (0.12, 0, 1, 1)),
    "societe": ("newsmlafp-com", 900, (0, 0, 1, 1)),
    "fiabilite": ("82720731", 800, (0, 0, 1, 0.95)),
    "reponse": ("e5cd424aa03e", 800, (0, 0, 1, 1)),
}


def detourer(img: Image.Image) -> Image.Image:
    """Silhouette sur fond transparent (rembg, modèle bria-rmbg)."""
    from rembg import new_session, remove  # outil local, voir la docstring du module

    tampon = io.BytesIO()
    img.convert("RGB").save(tampon, format="PNG")
    # modèle nommé explicitement : le modèle par défaut de rembg change selon les versions
    session = new_session("bria-rmbg")
    return Image.open(io.BytesIO(remove(tampon.getvalue(), session=session))).convert("RGBA")


def demi_teinte(rgba: Image.Image, largeur: int, pas: int = 6, angle: float = 45.0) -> Image.Image:
    """Points noirs dont l'aire suit l'ombre, grille tournée de `angle` degrés.

    Dessin en ×3 puis réduction, pour des points lissés."""
    k = 3
    h = round(rgba.height * largeur / rgba.width)
    rgba = rgba.resize((largeur * k, h * k), Image.LANCZOS)
    gris = ImageOps.autocontrast(rgba.convert("L"), cutoff=1)
    gris = gris.filter(ImageFilter.GaussianBlur(k * pas / 5))
    alpha = np.asarray(rgba.getchannel("A"), float) / 255
    # courbe qui éclaircit les tons moyens, pour garder un visage lisible
    sombre = ((255 - np.asarray(gris, float)) / 255) ** 1.35 * alpha
    W, H = rgba.size
    toile = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(toile)
    p = pas * k
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    diag = int(math.hypot(W, H) / p) + 2
    for i in range(-diag, diag):
        for j in range(-diag, diag):
            x = (i * ca - j * sa) * p + W / 2
            y = (i * sa + j * ca) * p + H / 2
            if not (0 <= x < W and 0 <= y < H):
                continue
            s = sombre[int(y), int(x)]
            if s < 0.04:
                continue
            r = p * 0.66 * math.sqrt(s)  # aire du point proportionnelle à l'ombre
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    toile = toile.resize((largeur, h), Image.LANCZOS)
    noir = Image.new("RGBA", (largeur, h), (26, 29, 30, 0))
    noir.putalpha(toile)
    return noir


def trouver(debut: str) -> Path:
    for p in SOURCE.iterdir():
        if p.name.startswith(debut):
            return p
    raise FileNotFoundError(f"{debut}* introuvable dans {SOURCE}")


def main() -> int:
    SORTIE.mkdir(parents=True, exist_ok=True)
    for nom, (debut, largeur, (g, h, d, b)) in PHOTOS.items():
        img = Image.open(trouver(debut)).convert("RGB")
        img = img.crop((round(g * img.width), round(h * img.height),
                        round(d * img.width), round(b * img.height)))  # fmt: skip
        sortie = SORTIE / f"{nom}.png"
        demi_teinte(detourer(img), largeur).save(sortie, optimize=True)
        print(f"{sortie.relative_to(RACINE)} ({sortie.stat().st_size // 1024} Ko)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
