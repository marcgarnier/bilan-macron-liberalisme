# Session 22 — Site : pages par dimension

Modèle conseillé : Opus · Coût API : 0 · Branche : `session-22/site-dimensions` · Issue #49

## À lire

`CLAUDE.md`, `PROGRESS.md`, `docs/livrables.md` (section Site). Pas le codebook.

## Tâches

1. Données : `src.site.donnees` produit, à partir de `analysis/indices/indices.csv`
   (versionné), l'évolution année par année de chaque dimension et les phrases qui la
   résument (années et gouvernements nettement libéraux, non libéraux ou sans direction).
2. Mesures marquantes : un script lit les codes de production (données non versionnées) et
   écrit, pour chaque dimension, un fichier Markdown versionné inclus par la page. Règle de
   sélection écrite dans `DECISIONS.md`, équilibrée entre les deux sens, et exclusion du
   pilote, de l'ancrage et des échantillons de validation (le retest n'a pas eu lieu).
3. Trois pages (économique, libertés publiques, sociétale) : grand chiffre, évolution dans
   le temps, par gouvernement, mesures marquantes ; chaque graphique avec sa phrase,
   « Comment lire ce graphique », sa source et son incertitude.

## Fin de session

Tests verts, PR liée à l'issue, `PROGRESS.md` mis à jour, rappel de `/clear`.
