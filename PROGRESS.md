# PROGRESS — Note de passation entre sessions

## Dernière session : 05 — Saillance, statistiques, estimation des coûts (2026-12-08)

## Fait
- `src/analysis/saillance.py` : indice de saillance objective par loi (D-017) → `data/processed/saillance_textes.parquet` (+ `saillance_dispositions.parquet`) ; 463 lois de référence, 462 avec indice ; décrets et ordonnances : non applicable.
- `docs/statistiques_descriptives.md` (volumes, années, gouvernements, longueurs) et `docs/estimation_couts.md` (deux modèles, Batch API, codebook en cache, taux 0,5 / 1 / 2 / 5 %) : tous deux générés par script.
- Jetons mesurés sur 200 dispositions (`analysis/jetons.json`, endpoint gratuit) : ≈ 0,40 jeton par caractère ; codebook v0 = 19 948 jetons. 118 tests.

## En suspens (à trancher par le chercheur)
- Modèle de codage (après le pilote) ; taux des amendements fixé à 1 % (D-018) ; poids, seuils des classes et traitement des décrets dans l'indice (D-017) ; durée de débat = jours de séance faute d'horodatage.
- Reste de la session 04 : `publication_traite`, auteurs AN en PA…, lien projet → loi par `loinumjo` (devrait être `numero`, 34 articles sans loi).

## Prochaine session
Session 06 : codebook opérationnel, script de codage, pilote de 50 dispositions ; confirmer le coût de chaque lot au-delà de 25 $.
