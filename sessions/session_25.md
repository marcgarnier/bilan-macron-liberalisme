# Session 25 — Site : fiabilité et limites, glossaire, données et code

Modèle conseillé : Opus · Coût API : 0 · Branche : `session-25/site-fiabilite-glossaire-donnees` · Issue #55

## À lire

`CLAUDE.md`, `PROGRESS.md`, `docs/livrables.md` (section Site), codebook sections 12 et 14
et avant-propos seulement.

## Tâches

1. Données de fiabilité : `src.site.fiabilite` calcule, à partir du fichier humain du test
   et des réponses de l'IA sans décrets (données locales), des fichiers versionnés dans
   `site/donnees/` : accord par variable (avec un intervalle de confiance), erreurs graves,
   confusion des sens par dimension, accord selon la confiance de l'IA, biais par
   gouvernement, type de texte et dimension. La CI ne relance pas ce script.
2. Robustesse : `src.site.donnees` (relancé par la CI) produit, à partir des fichiers
   versionnés `analysis/indices/*.csv`, les indices d'ensemble selon chaque variante, la
   correction par l'échantillon humain et la comparaison aux indices externes.
3. Page « Fiabilité et limites » : accord IA–humain, biais repérés, robustesse, validation
   à codeur unique et retest en attente, limites du codebook (section 14), sans détour.
   Chaque graphique avec sa phrase, « Comment lire ce graphique », sa source et son
   incertitude ; phrases construites par règle.
4. Page « Glossaire » : termes de la fabrique de la loi et de la méthode, cohérents avec la
   page « La méthode ».
5. Page « Données et code » : fichiers téléchargeables, lien vers le dépôt et les releases,
   comment citer (depuis `CITATION.cff`), mention de l'usage de l'IA générative.

## Fin de session

Tests verts, PR liée à l'issue, `PROGRESS.md` mis à jour, rappel de `/clear`.
