# PROGRESS — Note de passation entre sessions
## Dernière session : 25 — Site : fiabilité et limites, glossaire, données et code (2026-12-11)

## Fait
- Les neuf pages du site sont écrites ; agrégats de validation dans `site/fiabilite/`
  (`uv run python -m src.site.fiabilite`, données locales ; D-053).

## En suspens
- Fusionner la PR de la session 24 avant celle de la session 25 (branche empilée).
- Quarto non installé : pages vérifiées hors Quarto ; relire le site en ligne.
- Dates des gouvernements (D-001) à vérifier ; relecture de l'article ; release `data-v1`.

## Prochaine session
13 : retest (au plus tôt le 2026-12-23), puis `site.explorateur.retest_fait: true`, relancer
`src.site.explorateur` et `src.site.fiabilite`, ajouter le retest à la page Fiabilité.
