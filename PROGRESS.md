# PROGRESS — Note de passation entre sessions

## Dernière session : 02 — Collecteur Assemblée nationale (2026-12-07)

## Fait
- `src/collect/an.py` (téléchargement idempotent avec reprise, `enregistrer` pour les fichiers manuels) et `src/collect/an_parse.py` (échantillon mensuel, 6 tables Parquet) ; 34 tests.
- Tables `data/interim/an/` complètes : 632 341 amendements (XV 311 934, XVI 163 789, XVII 156 618), 11 114 dossiers, 18 885 scrutins.
- DECISIONS D-002 à D-006 ; amendements XV/XVI pris sur le miroir Tricoteuses (vérifié identique, D-006).

## En suspens
- Comptes rendus XV toujours manquants (serveur AN qui coupe) ; archives officielles XV/XVI à substituer au miroir plus tard (`telecharger`).
- Avis du gouvernement : méthode d'extraction depuis les comptes rendus à arbitrer.
- Sort manquant : 33 % (XV), 53 % (XVI), 45 % (XVII) ; dates des gouvernements à vérifier.

## Prochaine session
Session 03 — Collecteurs Sénat et Journal officiel (issue #2, branche `session-03/collecte-senat-jorf`).
