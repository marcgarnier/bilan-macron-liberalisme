# PROGRESS — Note de passation entre sessions

## Dernière session : 02 — Collecteur Assemblée nationale (2026-12-07)

## Fait
- `src/collect/an.py` (téléchargement idempotent avec reprise, `enregistrer` pour les fichiers manuels) et `src/collect/an_parse.py` (échantillon mensuel, 6 tables Parquet) ; 30 tests.
- Échantillon mars 2026 dans `data/sample/an/17/` ; tables `data/interim/an/` produites sans les amendements XV/XVI.
- DECISIONS D-002 à D-005 (sources, choix techniques, avis du gouvernement absent des données structurées, reprise des téléchargements).

## En suspens
- Manquent amendements XV et XVI, comptes rendus XV (serveur qui coupe) : relancer `telecharger`, ou télécharger à la main puis `enregistrer` ; ensuite `parser --source brut`.
- Avis du gouvernement : méthode d'extraction depuis les comptes rendus à arbitrer.
- Sort manquant pour 45 % des amendements XVII (59 % en séance) ; dates des gouvernements à vérifier.

## Prochaine session
Session 03 — Collecteurs Sénat et Journal officiel (issue #2, branche `session-03/collecte-senat-jorf`).
