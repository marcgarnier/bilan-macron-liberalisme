# Statistiques descriptives de la table des dispositions

Document généré par `src/analysis/statistiques.py` (session 05) à partir de `data/processed/dispositions.parquet` ; ne pas le modifier à la main. « À coder » = disposition non exclue (colonne `exclusion` nulle). Les amendements identiques sont fusionnés (une ligne par groupe).

## Volumes par couche et par type

| couche | strate | dispositions | a_coder | textes |
| --- | --- | --- | --- | --- |
| 1 | décrets réglementaires | 129 920 | 76 377 | 35 686 |
| 1 | lois (y compris organiques et constitutionnelles) | 12 184 | 11 608 | 695 |
| 1 | ordonnances | 18 236 | 12 590 | 459 |
| 1 | projets de loi initiaux | 1 947 | 1 596 | 282 |
| 2 | amendements de l'Assemblée nationale | 464 373 | 461 799 | 2 057 |
| 2 | amendements du Sénat | 143 562 | 142 571 | 2 133 |

## Exclusions (motif retenu en premier)

| couche | motif | n |
| --- | --- | --- |
| 1 | (aucune : à coder) | 102 171 |
| 1 | codification | 12 668 |
| 1 | decret_individuel | 32 240 |
| 1 | entree_vigueur_execution | 11 612 |
| 1 | habilitation_ordonnance | 364 |
| 1 | hors_periode | 21 |
| 1 | loi_reglement | 44 |
| 1 | publication_traite | 2 667 |
| 1 | ratification_ordonnance | 189 |
| 1 | ratification_traite | 311 |
| 2 | (aucune : à coder) | 604 370 |
| 2 | hors_periode | 72 |
| 2 | motion | 284 |
| 2 | texte_non_legislatif | 3 209 |

## Dispositions à coder par année (date du texte ou de dépôt)

| annee | lois (y compris organiques et constitutionnelles) | projets de loi initiaux | ordonnances | décrets réglementaires | amendements de l'Assemblée nationale | amendements du Sénat | total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2017 | 512 | 0 | 356 | 3 926 | 12 573 | 4 530 | 21 897 |
| 2018 | 1 522 | 244 | 335 | 6 149 | 40 200 | 14 252 | 62 702 |
| 2019 | 1 644 | 174 | 657 | 8 358 | 43 810 | 18 301 | 72 944 |
| 2020 | 1 229 | 109 | 1 334 | 8 714 | 48 680 | 10 479 | 70 545 |
| 2021 | 1 713 | 153 | 1 196 | 10 052 | 55 136 | 19 821 | 88 071 |
| 2022 | 1 152 | 93 | 910 | 9 016 | 31 750 | 10 398 | 53 319 |
| 2023 | 1 328 | 223 | 690 | 8 004 | 74 665 | 18 464 | 103 374 |
| 2024 | 505 | 116 | 166 | 8 838 | 41 631 | 11 766 | 63 022 |
| 2025 | 1 040 | 230 | 5 635 | 7 556 | 51 190 | 15 451 | 81 102 |
| 2026 | 963 | 254 | 1 311 | 5 764 | 62 164 | 19 109 | 89 565 |

## Dispositions à coder par gouvernement

| gouvernement | lois (y compris organiques et constitutionnelles) | projets de loi initiaux | ordonnances | décrets réglementaires | amendements de l'Assemblée nationale | amendements du Sénat | total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Philippe I | 0 | 0 | 8 | 147 | 0 | 0 | 155 |
| Philippe II | 4 006 | 509 | 2 216 | 22 201 | 120 642 | 40 542 | 190 116 |
| Castex | 3 234 | 172 | 2 354 | 18 833 | 82 075 | 28 744 | 135 412 |
| Borne | 1 860 | 315 | 900 | 13 157 | 104 238 | 26 968 | 147 438 |
| Attal | 467 | 42 | 58 | 4 597 | 21 537 | 5 580 | 32 281 |
| Barnier | 33 | 74 | 108 | 3 580 | 19 925 | 6 166 | 29 886 |
| Bayrou | 802 | 108 | 285 | 5 959 | 29 501 | 6 791 | 43 446 |
| Lecornu I | 0 | 0 | 0 | 104 | 1 | 48 | 153 |
| Lecornu II | 1 206 | 376 | 6 661 | 7 799 | 83 880 | 27 732 | 127 654 |

## Longueur des dispositions à coder (caractères)

Texte de la disposition seul ; pour les amendements, l'exposé sommaire est compté à part.

| strate | n | moyenne | médiane | p90 | p99 | max |
| --- | --- | --- | --- | --- | --- | --- |
| amendements de l'Assemblée nationale | 461 799 | 324 | 112 | 732 | 3 207 | 147 749 |
| amendements du Sénat | 142 571 | 633 | 360 | 1 318 | 4 825 | 106 008 |
| décrets réglementaires | 76 377 | 1 282 | 484 | 2 408 | 13 621 | 491 366 |
| lois (y compris organiques et constitutionnelles) | 11 608 | 2 395 | 813 | 5 148 | 22 261 | 214 859 |
| ordonnances | 12 590 | 1 149 | 473 | 1 972 | 13 606 | 166 674 |
| projets de loi initiaux | 1 596 | 2 658 | 1 196 | 6 008 | 23 968 | 97 034 |

Exposé sommaire des amendements :

| strate | n | moyenne | médiane | p90 | p99 | max |
| --- | --- | --- | --- | --- | --- | --- |
| amendements de l'Assemblée nationale | 461 799 | 894 | 599 | 2 243 | 4 360 | 36 880 |
| amendements du Sénat | 142 571 | 1 063 | 846 | 2 330 | 4 412 | 19 497 |

| strate | caractères (texte + exposé) |
| --- | --- |
| amendements de l'Assemblée nationale | 562 539 049 |
| amendements du Sénat | 241 800 566 |
| décrets réglementaires | 97 941 787 |
| lois (y compris organiques et constitutionnelles) | 27 804 602 |
| ordonnances | 14 461 433 |
| projets de loi initiaux | 4 242 647 |

## Saillance objective (lois de référence, D-017)

|  | count | mean | médiane | max |
| --- | --- | --- | --- | --- |
| n_amendements | 462 | 1 431 | 199 | 35 742 |
| jours_seance | 452 | 4,70 | 3 | 40 |
| saillance_indice | 462 | 0,32 | 0,25 | 0,99 |

|  | lois |
| --- | --- |
| scrutin_solennel | 127 |
| saisine_cc | 152 |
| recours_49_3 | 9 |

| saillance_classe | lois |
| --- | --- |
| 1 | 154 |
| 2 | 154 |
| 3 | 154 |

Articles à coder des lois et projets initiaux par classe de saillance (provisoire) :

| saillance_classe | articles |
| --- | --- |
| 1 | 747 |
| 2 | 3 007 |
| 3 | 9 449 |

