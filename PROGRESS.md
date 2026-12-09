# PROGRESS — Note de passation entre sessions

## Dernière session : 07 — Outils de validation humaine (2026-12-09)

## Fait
- `src/validation/` : export Excel à l'aveugle (mise au point, test, retest, audit), contrôle
  d'intégrité et scores (alpha, kappa, confusion, erreurs graves, biais avec IC bootstrap,
  rapport et graphiques, arbitrage séparé), correction DSL. Choix consignés (D-021).
- 14 tests sur données factices (fichier rendu avec cellule vide, valeur interdite, texte
  modifié) ; 164 tests verts. Coût API : 0.

## En suspens
- À confirmer : part des amendements dans les échantillons (0 par défaut) et parts égales
  entre types de texte (`validation.parts_types`).

## Prochaine session
Session 08 (squelettes du site et de l'article), puis 09 : tirage réel de la mise au point,
codage Haiku des 150 (≈ 0,03 $, accord requis), export Excel à coder.
