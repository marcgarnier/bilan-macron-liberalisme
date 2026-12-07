# PROGRESS — Note de passation entre sessions

## Dernière session : 02 — Collecteur Assemblée nationale (2026-12-07)

## Fait
- `src/collect/an.py` : téléchargement idempotent (manifeste, journal `logs/collecte_an.log`, reprises).
- `src/collect/an_parse.py` : échantillon d'un mois + 6 tables Parquet (dossiers, actes, textes, amendements, scrutins, scrutins_groupes).
- Échantillon mars 2026 (XVIIe) dans `data/sample/an/17/` ; 23 tests sur `tests/fixtures/an/`.
- DECISIONS D-002 (sources, licence), D-003 (choix techniques, limites), D-004 (avis du gouvernement absent des données structurées, présent en texte libre dans les comptes rendus).

## En suspens
- Manquent amendements XV et XVI, comptes rendus XV (serveur qui coupe, D-005) : relancer
  `telecharger` plus tard, ou télécharger à la main puis `enregistrer`. Puis `parser --source brut`.
- Méthode d'extraction de l'avis du gouvernement depuis les comptes rendus : à arbitrer.
- Sort manquant pour 85 % des amendements de l'échantillon : à vérifier sur l'ensemble.
- Dates des gouvernements dans `config.yaml` toujours à vérifier sur Légifrance.

## Prochaine session
Session 03 — Collecteurs Sénat et Journal officiel (issue #2, branche `session-03/collecte-senat-jorf`).
