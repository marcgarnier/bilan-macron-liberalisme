# Session 05 — Saillance objective, statistiques et estimation des coûts

Modèle conseillé : Sonnet · Coût API : quasi nul · Branche : `session-05/saillance-stats`

## À lire

`CLAUDE.md`, `PROGRESS.md`, section 10 du codebook.

## Tâches

1. Indicateurs de saillance objective par texte : amendements déposés, durée des débats en
   séance, scrutin public solennel, saisine du Conseil constitutionnel, recours au 49.3.
   Combine-les en un indice et documente la méthode dans `DECISIONS.md`.
2. Statistiques descriptives : volumes par type, année, gouvernement et couche ; longueur
   des dispositions.
3. Mesure le nombre réel de tokens sur un échantillon de 200 dispositions avec l'outil de
   comptage de tokens de l'API, pour calibrer un ratio caractères → tokens.
4. Estime le coût du codage complet, tranche par tranche (pilote, mise au point, test, lois
   par année, décrets, amendements) et pour deux modèles, en Batch API avec un codebook mis
   en cache. Écris le tout dans `docs/estimation_couts.md`.

## Fin de session

Tests verts, PR ouverte, `PROGRESS.md` mis à jour, rappel de `/clear`.
