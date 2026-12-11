# Session 21 — Site : style, pages accueil et méthode

Modèle conseillé : Opus · Coût API : 0 · Branche : `session-21/site-accueil-methode` · Issue #47

## À lire

`CLAUDE.md`, `PROGRESS.md`, `docs/livrables.md` (section Site). Pas le codebook.

## Tâches

1. Style du site inspiré d'ou-va-largent.fr (un grand chiffre par section, phrases courtes,
   source sous chaque chiffre), sans en reprendre le cadrage politique : le ton reste neutre.
2. Chiffres de l'accueil et données de la boussole produits par `src.site.donnees` à partir
   des fichiers versionnés (`analysis/indices/`), pour que la CI puisse reconstruire le site
   sans les données brutes. Aucun chiffre tapé à la main.
3. Accueil : la question, la réponse en une phrase, trois chiffres clés, la « boussole »
   des trois dimensions (graphique interactif, « Comment lire ce graphique », source,
   incertitude).
4. Méthode : codebook, ce que fait l'IA, ce que fait l'humain (validation à codeur unique),
   un article de loi codé pas à pas. L'exemple ne doit appartenir à aucun échantillon de
   validation ni au pilote.

## Fin de session

Tests verts, PR liée à l'issue, `PROGRESS.md` mis à jour, rappel de `/clear`.
