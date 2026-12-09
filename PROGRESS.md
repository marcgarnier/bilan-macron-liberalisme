# PROGRESS — Note de passation entre sessions

## Dernière session : 04 — Normalisation de la table des dispositions (2026-12-08)

## Fait
- `src/normalize/dispositions.py` → `data/processed/dispositions.parquet` : 770 222 lignes, 706 541 non exclues (122 s) ; `exclusions.py` (motifs, jamais de suppression) ; DECISIONS D-011, D-016 ; 108 tests.
- Couches (D-016, couche « préférences révélées » et avis du gouvernement supprimés) : 1 = 102 171 articles (JORF + 282 projets initiaux du Sénat, 275 reliés à leur loi) ; 2 = 604 370 amendements, à échantillonner sur `alea`.
- Identiques fusionnés : 266 371. Tarifs de l'API dans `config.yaml` (`api.tarifs`) pour les estimations ; SDK `anthropic` installé, clé dans `.env`.

## En suspens (à trancher par le chercheur)
- Taux de tirage de la couche 2 (`normalisation.description.taux`) ; exclusion `publication_traite` (décrets publiant un accord) à confirmer.
- Projets initiaux déposés d'abord à l'AN absents ; auteurs AN en identifiants PA… (référentiel AMO) ; formats de liens AN et Sénat à vérifier.

## Prochaine session
Session 05 (`sessions/`), après fusion de la PR #10.
