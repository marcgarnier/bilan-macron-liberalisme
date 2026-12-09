# Estimation du coût du codage par l'API

Document généré par `src/coding/estimation.py` (session 05) ; ne pas le modifier à la main. Aucune requête facturée : les jetons viennent de l'endpoint gratuit `messages.count_tokens` (`src/coding/jetons.py`, résultats dans `analysis/jetons.json`).

## Hypothèses

- **Modèles comparés** : `claude-haiku-5-5` et `claude-sonnet-5-5`. Tarifs (dollars par million de jetons, entrée / sortie, `config.yaml`) : `claude-haiku-5-5` 0.1 / 0.5 ; `claude-sonnet-5-5` 2.0 / 10.0.
- **Batch API** : remise de 50% sur l'entrée et la sortie. **Codebook mis en cache** : écriture 1.25 × l'entrée, lecture 0.1 × (claude-haiku-5-5) / 0.05 × (claude-sonnet-5-5) (Haiku 5.5 : taux de lecture non confirmé, 0,1 par prudence). Dans un lot, les accès au cache sont best-effort : le scénario **haut** suppose qu'aucun n'aboutit.
- **Message système** : codebook v0 intégral (19 948 jetons mesurés pour 49 669 caractères) + 1 000 jetons de consigne supposés. Le codebook opérationnel de la session 06 (exemples d'ancrage) sera plus long : le coût du codebook croît proportionnellement.
- **Message utilisateur** (provisoire, `construire_message`) : titre du texte, numéro d'article (ou article visé), texte de la disposition, exposé sommaire pour les amendements. Ni date, ni auteur, ni gouvernement.
- **Sortie** : un objet JSON du codebook (section 13), 342 jetons mesurés pour une disposition pertinente, plus 0 jetons de raisonnement (hypothèse à confirmer au pilote). Sensibilité en fin de document.
- **Dispositions comptées** : non exclues (colonne `exclusion` nulle), amendements identiques fusionnés. Les trois tranches aléatoires (pilote, mise au point, test) sont des tirages au hasard dans la couche 1 ; leur coût est une espérance.

## Étalonnage caractères → jetons (200 dispositions, graine 20170514)

| strate | mesurées | jetons / caractère | R² | caractères / disposition (population) | jetons / disposition |
| --- | --- | --- | --- | --- | --- |
| lois (y compris organiques et constitutionnelles) | 34 | 0,41 | 1,00 | 2 526 | 1 026 |
| projets de loi initiaux | 34 | 0,42 | 0,99 | 2 804 | 1 175 |
| ordonnances | 33 | 0,41 | 1,00 | 1 329 | 550 |
| décrets réglementaires | 33 | 0,41 | 1,00 | 1 483 | 600 |
| amendements de l'Assemblée nationale | 33 | 0,40 | 1,00 | 1 294 | 522 |
| amendements du Sénat | 33 | 0,39 | 1,00 | 1 764 | 694 |

Les deux modèles comptent exactement les mêmes jetons sur l'échantillon.

## Coût par strate (pour 1 000 dispositions)

| tranche | dispositions | claude-haiku-5-5 (central) | claude-haiku-5-5 (haut) | claude-sonnet-5-5 (central) | claude-sonnet-5-5 (haut) |
| --- | --- | --- | --- | --- | --- |
| lois (y compris organiques et constitutionnelles) | 1 000 | 0,24 $ | 1,18 $ | 3,81 $ | 23,68 $ |
| projets de loi initiaux | 1 000 | 0,25 $ | 1,19 $ | 3,96 $ | 23,83 $ |
| ordonnances | 1 000 | 0,22 $ | 1,16 $ | 3,33 $ | 23,21 $ |
| décrets réglementaires | 1 000 | 0,22 $ | 1,16 $ | 3,38 $ | 23,26 $ |
| amendements de l'Assemblée nationale | 1 000 | 0,22 $ | 1,16 $ | 3,30 $ | 23,18 $ |
| amendements du Sénat | 1 000 | 0,23 $ | 1,17 $ | 3,48 $ | 23,35 $ |

## Tranches de validation (tirages aléatoires dans la couche 1)

| tranche | dispositions | claude-haiku-5-5 (central) | claude-haiku-5-5 (haut) | claude-sonnet-5-5 (central) | claude-sonnet-5-5 (haut) |
| --- | --- | --- | --- | --- | --- |
| pilote (50) | 50 | 0,01 $ | 0,06 $ | 0,20 $ | 1,17 $ |
| mise au point (150) | 150 | 0,03 $ | 0,17 $ | 0,54 $ | 3,50 $ |
| test (400) | 400 | 0,09 $ | 0,47 $ | 1,39 $ | 9,32 $ |

Population de tirage : 102 171 dispositions de la couche 1 à coder.
Si le chercheur stratifie le tirage, recomposer le coût avec le tableau par strate.

## Lois et ordonnances, année par année (couche 1)

| tranche | dispositions | claude-haiku-5-5 (central) | claude-haiku-5-5 (haut) | claude-sonnet-5-5 (central) | claude-sonnet-5-5 (haut) |
| --- | --- | --- | --- | --- | --- |
| 2017 | 868 | 0,22 $ | 1,04 $ | 3,48 $ | 20,72 $ |
| 2018 | 2 101 | 0,51 $ | 2,49 $ | 7,99 $ | 49,77 $ |
| 2019 | 2 475 | 0,59 $ | 2,93 $ | 9,29 $ | 58,51 $ |
| 2020 | 2 672 | 0,61 $ | 3,12 $ | 9,34 $ | 62,49 $ |
| 2021 | 3 062 | 0,72 $ | 3,61 $ | 11,23 $ | 72,14 $ |
| 2022 | 2 155 | 0,51 $ | 2,54 $ | 7,93 $ | 50,79 $ |
| 2023 | 2 241 | 0,55 $ | 2,67 $ | 8,75 $ | 53,32 $ |
| 2024 | 787 | 0,19 $ | 0,93 $ | 2,90 $ | 18,53 $ |
| 2025 | 6 905 | 1,48 $ | 7,98 $ | 22,30 $ | 159,69 $ |
| 2026 | 2 528 | 0,58 $ | 2,96 $ | 8,89 $ | 59,17 $ |
| Total | 25 794 | 5,94 $ | 30,26 $ | 91,86 $ | 605,15 $ |

## Décrets réglementaires (couche 1)

| tranche | dispositions | claude-haiku-5-5 (central) | claude-haiku-5-5 (haut) | claude-sonnet-5-5 (central) | claude-sonnet-5-5 (haut) |
| --- | --- | --- | --- | --- | --- |
| 2017 | 3 926 | 0,86 $ | 4,56 $ | 13,08 $ | 91,19 $ |
| 2018 | 6 149 | 1,34 $ | 7,14 $ | 20,43 $ | 142,77 $ |
| 2019 | 8 358 | 1,85 $ | 9,73 $ | 28,34 $ | 194,65 $ |
| 2020 | 8 714 | 1,93 $ | 10,15 $ | 29,52 $ | 202,91 $ |
| 2021 | 10 052 | 2,23 $ | 11,70 $ | 34,03 $ | 234,04 $ |
| 2022 | 9 016 | 1,99 $ | 10,49 $ | 30,45 $ | 209,85 $ |
| 2023 | 8 004 | 1,76 $ | 9,31 $ | 26,87 $ | 186,13 $ |
| 2024 | 8 838 | 1,92 $ | 10,25 $ | 29,13 $ | 204,98 $ |
| 2025 | 7 556 | 1,66 $ | 8,78 $ | 25,22 $ | 175,56 $ |
| 2026 | 5 764 | 1,28 $ | 6,71 $ | 19,61 $ | 134,29 $ |
| Total | 76 377 | 16,82 $ | 88,82 $ | 256,46 $ | 1 776,38 $ |

## Amendements (couche 2, échantillon aléatoire)

Le taux de tirage n'est pas fixé (`normalisation.description.taux`) : plusieurs taux sont chiffrés, sans en choisir un. Population : 604 370 amendements à coder.

| tranche | dispositions | claude-haiku-5-5 (central) | claude-haiku-5-5 (haut) | claude-sonnet-5-5 (central) | claude-sonnet-5-5 (haut) |
| --- | --- | --- | --- | --- | --- |
| 0,5 % | 3 022 | 0,66 $ | 3,51 $ | 10,06 $ | 70,17 $ |
| 1,0 % | 6 044 | 1,32 $ | 7,02 $ | 20,09 $ | 140,34 $ |
| 2,0 % | 12 087 | 2,64 $ | 14,03 $ | 40,15 $ | 280,67 $ |
| 5,0 % | 30 218 | 6,60 $ | 35,08 $ | 100,34 $ | 701,68 $ |
| 100 % (pour mémoire) | 604 370 | 131,97 $ | 701,68 $ | 2 006,34 $ | 14 033,64 $ |

## Récapitulatif

| tranche | dispositions | claude-haiku-5-5 (central) | claude-haiku-5-5 (haut) | claude-sonnet-5-5 (central) | claude-sonnet-5-5 (haut) |
| --- | --- | --- | --- | --- | --- |
| Pilote + mise au point + test | 600 | 0,13 $ | 0,70 $ | 2,07 $ | 13,99 $ |
| Lois et ordonnances (toutes années) | 25 794 | 5,94 $ | 30,26 $ | 91,86 $ | 605,15 $ |
| Décrets | 76 377 | 16,82 $ | 88,82 $ | 256,46 $ | 1 776,38 $ |
| Amendements à 0,5 % | 3 022 | 0,66 $ | 3,51 $ | 10,06 $ | 70,17 $ |
| Amendements à 1,0 % | 6 044 | 1,32 $ | 7,02 $ | 20,09 $ | 140,34 $ |
| Amendements à 2,0 % | 12 087 | 2,64 $ | 14,03 $ | 40,15 $ | 280,67 $ |
| Amendements à 5,0 % | 30 218 | 6,60 $ | 35,08 $ | 100,34 $ | 701,68 $ |

Hors amendements, tranches de validation comprises, le scénario central coûte 22,90 $ avec `claude-haiku-5-5` et 350,43 $ avec `claude-sonnet-5-5` ; le seuil de confirmation (`budget.seuil_lot_usd`) est de 25 $ par lot.

## Sensibilité : jetons de raisonnement par disposition

| ensemble | claude-haiku-5-5, sans raisonnement | claude-haiku-5-5, +1000 jetons | claude-sonnet-5-5, sans raisonnement | claude-sonnet-5-5, +1000 jetons |
| --- | --- | --- | --- | --- |
| Lois et ordonnances | 5,94 $ | 12,39 $ | 91,86 $ | 220,83 $ |
| Décrets | 16,82 $ | 35,92 $ | 256,46 $ | 638,34 $ |
| Amendements à 1 % | 1,32 $ | 2,83 $ | 20,09 $ | 50,31 $ |

## Limites

- Le gabarit de message et la sortie sont ceux de la session 05 ; le prompt de la session 06 les remplacera. Le pilote donnera les jetons réels (`usage`) à comparer à cette estimation.
- 5 dispositions dépassent 100 000 jetons estimés (maximum : 491 684 caractères) ; elles sont comptées telles quelles, la règle de découpage ou de troncature reste à fixer.
- Les tarifs viennent de `config.yaml` (relevés le 2026-11-03) ; à revérifier avant tout envoi. Haiku 5.5 : au-delà de 100 000 jetons par prompt, le tarif est plus élevé (non modélisé ; effet négligeable vu le petit nombre de dispositions concernées).
- Pas de second passage (retest) ni de reprise des réponses invalides.

