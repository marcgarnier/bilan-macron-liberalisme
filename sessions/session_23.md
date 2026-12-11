# Session 23 — Site : gouvernement par gouvernement

Modèle conseillé : Opus · Coût API : 0 · Branche : `session-23/site-gouvernements` · Issue #51

## À lire

`CLAUDE.md`, `PROGRESS.md`, `docs/livrables.md` (section Site). Pas le codebook.

## Tâches

1. Données : `src.site.donnees` produit, à partir de `config.yaml` (dates des gouvernements
   et des législatures) et de `analysis/indices/indices.csv` (versionnés), la frise des
   gouvernements et des régimes majoritaires, les indices par régime et une fiche par
   gouvernement (fichier Markdown versionné, à jour vérifié par un test).
2. Page « Gouvernements » : frise chronologique ; les trois dimensions côte à côte pour
   chaque gouvernement ; comparaison des régimes majoritaires (majorité absolue, relative,
   sans majorité) avec une phrase construite par règle et la mise en garde qu'une
   coïncidence dans le temps n'est pas une cause ; une fiche par gouvernement.
3. Chaque graphique avec sa phrase, « Comment lire ce graphique », sa source et son
   incertitude.

## Fin de session

Tests verts, PR liée à l'issue, `PROGRESS.md` mis à jour, rappel de `/clear`.
