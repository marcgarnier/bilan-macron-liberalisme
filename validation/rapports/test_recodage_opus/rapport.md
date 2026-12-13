# Recodage de l'échantillon test par un second modèle

> Validation à codeur unique : le chercheur est le seul codeur humain ; la reproductibilité entre codeurs humains n'est pas établie (codebook, section 12).

> Le recodage « Opus » a été fait hors du pipeline d'API, dans une session conversationnelle, à l'aveugle (sans voir les codes du chercheur ni ceux du LLM de référence), avec le codebook v1.0 et le schéma de sortie du pipeline.

Échantillon : 400 dispositions ; recodage : 400 codes valides ; LLM de référence : 3769 codes valides.

## Alpha de Krippendorff par variable

| Variable | Marc – Opus | Marc – Haiku (rapport test publié) | Marc – Haiku (44 items communs) | Haiku – Opus (44 items communs) |
| --- | ---: | ---: | ---: | ---: |
| pertinent | 0.736 | 0.537 | 0.637 | 0.505 |
| dir_economique | 0.704 | 0.452 | 0.574 | 0.516 |
| int_economique | 0.756 | 0.541 | 0.716 | 0.598 |
| signe_economique | 0.721 | 0.428 | 0.688 | 0.698 |
| dir_libertes_publiques | 0.796 | 0.598 | 0.736 | 0.736 |
| int_libertes_publiques | 0.833 | 0.635 | 0.804 | 0.798 |
| signe_libertes_publiques | 0.859 | 0.633 | 0.699 | 0.625 |
| dir_societale | 0.498 | 0.245 | – | – |
| int_societale | 0.498 | 0.282 | – | – |
| signe_societale | 0.498 | 0.400 | – | – |
| saillance | 0.314 | 0.549 | 0.671 | 0.002 |

Seuils : 0.8 (fiable), 0.667 (conclusions provisoires).

La colonne « Marc – Haiku (rapport test publié) » reprend les chiffres de `validation/rapports/test/rapport.md` (n = 399, mêmes fonctions de calcul). Les paires calculées avec le fichier de référence fourni portent sur les seuls items qu'il a en commun avec l'échantillon test (voir n ci-dessous).

## Erreurs

| Paire | n | Erreurs graves (+1 contre −1) | Taux | Erreurs mineures | Taux |
| --- | ---: | ---: | ---: | ---: | ---: |
| Marc – Opus | 400 | 6 | 0.015 | 62 | 0.155 |
| Marc – Haiku (rapport test publié) | 399 | 10 | 0.025 | 119 | 0.298 |
| Marc – Haiku (44 items communs) | 44 | 1 | 0.023 | 11 | 0.250 |
| Haiku – Opus (44 items communs) | 44 | 0 | 0.000 | 14 | 0.318 |

## Accord brut et kappa pondéré

| Paire | Variable | n | Accord brut | Kappa |
| --- | --- | ---: | ---: | ---: |
| Marc – Opus | pertinent | 400 | 0.875 | 0.737 |
| Marc – Opus | dir_economique | 400 | 0.870 | 0.705 |
| Marc – Opus | int_economique | 400 | 0.880 | 0.764 |
| Marc – Opus | signe_economique | 400 | 0.870 | 0.721 |
| Marc – Opus | dir_libertes_publiques | 400 | 0.960 | 0.796 |
| Marc – Opus | int_libertes_publiques | 400 | 0.968 | 0.888 |
| Marc – Opus | signe_libertes_publiques | 400 | 0.965 | 0.859 |
| Marc – Opus | dir_societale | 400 | 0.995 | 0.497 |
| Marc – Opus | int_societale | 400 | 0.995 | 0.497 |
| Marc – Opus | signe_societale | 400 | 0.995 | 0.497 |
| Marc – Opus | saillance | 128 | 0.664 | 0.372 |
| Marc – Haiku (44 items communs) | pertinent | 44 | 0.818 | 0.634 |
| Marc – Haiku (44 items communs) | dir_economique | 44 | 0.795 | 0.570 |
| Marc – Haiku (44 items communs) | int_economique | 44 | 0.841 | 0.758 |
| Marc – Haiku (44 items communs) | signe_economique | 44 | 0.818 | 0.684 |
| Marc – Haiku (44 items communs) | dir_libertes_publiques | 44 | 0.932 | 0.734 |
| Marc – Haiku (44 items communs) | int_libertes_publiques | 44 | 0.886 | 0.701 |
| Marc – Haiku (44 items communs) | signe_libertes_publiques | 44 | 0.886 | 0.701 |
| Marc – Haiku (44 items communs) | dir_societale | 44 | 1.000 | – |
| Marc – Haiku (44 items communs) | int_societale | 44 | 1.000 | – |
| Marc – Haiku (44 items communs) | signe_societale | 44 | 1.000 | – |
| Marc – Haiku (44 items communs) | saillance | 16 | 0.688 | 0.661 |
| Haiku – Opus (44 items communs) | pertinent | 44 | 0.750 | 0.500 |
| Haiku – Opus (44 items communs) | dir_economique | 44 | 0.750 | 0.514 |
| Haiku – Opus (44 items communs) | int_economique | 44 | 0.750 | 0.647 |
| Haiku – Opus (44 items communs) | signe_economique | 44 | 0.750 | 0.694 |
| Haiku – Opus (44 items communs) | dir_libertes_publiques | 44 | 0.932 | 0.734 |
| Haiku – Opus (44 items communs) | int_libertes_publiques | 44 | 0.864 | 0.629 |
| Haiku – Opus (44 items communs) | signe_libertes_publiques | 44 | 0.864 | 0.629 |
| Haiku – Opus (44 items communs) | dir_societale | 44 | 1.000 | – |
| Haiku – Opus (44 items communs) | int_societale | 44 | 1.000 | – |
| Haiku – Opus (44 items communs) | signe_societale | 44 | 1.000 | – |
| Haiku – Opus (44 items communs) | saillance | 16 | 0.312 | 0.302 |
