# Session 26 — Site : refonte visuelle sur le modèle (récit plein écran, thème sombre)

Modèle conseillé : Opus · Coût API : 0 · Branche : `session-26/site-recit-theme-sombre` · Issue #57

## À lire

`CLAUDE.md`, `PROGRESS.md`, `docs/livrables.md` (section Site). Ouvrir le site modèle
<https://ou-va-largent.fr/> et comparer par capture. Pas le codebook.

## Tâches

1. Choix du chercheur (2026-12-11) : récit plein écran en page d'accueil et thème sombre sur
   toutes les pages, au plus près de l'allure du modèle, sans son ton militant ni ses images.
2. Polices libres (SIL OFL) servies par le site : Instrument Serif (phrases), Archivo très
   gras (chiffres géants), Geist Mono en petites capitales (étiquettes, sources).
3. Palette sombre (fond bleu nuit, texte crème) ; couleurs des dimensions et des sens
   revues pour le contraste WCAG AA et le daltonisme (tests existants).
4. Accueil : chapitres plein écran, frise des chapitres en bas, chiffres qui s'animent, grille
   de 100 points par dimension, graphique par gouvernement ; aucun chiffre tapé à la main ;
   animations coupées si le lecteur l'a demandé (`prefers-reduced-motion`).
5. Toutes les autres pages : même thème ; graphiques lisibles sur fond sombre.

## Fin de session

Tests verts, PR liée à l'issue, `PROGRESS.md` mis à jour, rappel de `/clear`.
