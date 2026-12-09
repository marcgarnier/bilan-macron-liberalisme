# Validation LLM – humain : mise_au_point_3

> Validation à codeur unique : le chercheur est le seul codeur humain ; la reproductibilité entre codeurs humains n'est pas établie (codebook, section 12).

Calculé le 2026-12-09 sur 148 dispositions codées par le chercheur et validement codées par le LLM (150 rendues). Seuls les codes d'origine, à l'aveugle, entrent dans ces mesures.

## Accord par variable

Seuils : alpha ≥ 0.8 ; conclusions provisoires entre 0.667 et 0.8.

| variable | niveau | n | accord_brut | alpha | kappa |
| --- | --- | --- | --- | --- | --- |
| pertinent | nominal | 148 | 0.811 | 0.618 | 0.623 |
| dir_economique | nominal | 148 | 0.777 | 0.576 | 0.577 |
| int_economique | ordinal | 148 | 0.845 | 0.702 | 0.746 |
| signe_economique | intervalle | 148 | 0.804 | 0.575 | 0.574 |
| dir_libertes_publiques | nominal | 148 | 0.892 | 0.490 | 0.493 |
| int_libertes_publiques | ordinal | 148 | 0.932 | 0.623 | 0.693 |
| signe_libertes_publiques | intervalle | 148 | 0.932 | 0.711 | 0.710 |
| dir_societale | nominal | 148 | 0.993 | 0.664 | 0.664 |
| int_societale | ordinal | 148 | 0.993 | 0.664 | 0.664 |
| signe_societale | intervalle | 148 | 0.993 | 0.664 | 0.664 |
| saillance | ordinal | 52 | 0.654 | 0.367 | 0.489 |

![Alpha par variable](alpha.png)

## Erreurs de direction

- Erreurs graves (+1 contre −1) : 6 dispositions, soit 0.041 (seuil : < 0.02).
- Erreurs mineures (autre désaccord de direction ou de pertinence) : 41 dispositions, soit 0.277.

![Matrices de confusion des directions](confusion_directions.png)

## Précision et rappel par code (référence : codeur humain)

### pertinent

| humain | oui | non |
| --- | --- | --- |
| oui | 52 | 5 |
| non | 23 | 68 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| oui | 0.693 | 0.912 | 57 |
| non | 0.932 | 0.747 | 91 |

### dir_economique

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 7 | 2 | 3 | 0 |
| 0 | 2 | 3 | 1 | 0 |
| -1 | 3 | 1 | 19 | 4 |
| NC | 1 | 7 | 9 | 86 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.538 | 0.583 | 12 |
| 0 | 0.231 | 0.500 | 6 |
| -1 | 0.594 | 0.704 | 27 |
| NC | 0.956 | 0.835 | 103 |

### dir_libertes_publiques

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 3 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 | 0 |
| -1 | 0 | 0 | 5 | 3 |
| NC | 1 | 7 | 5 | 123 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.750 | 1.000 | 3 |
| 0 | 0.125 | 1.000 | 1 |
| -1 | 0.500 | 0.625 | 8 |
| NC | 0.976 | 0.904 | 136 |

### dir_societale

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 1 | 0 | 0 | 0 |
| 0 | 0 | 0 | 0 | 0 |
| -1 | 0 | 0 | 0 | 0 |
| NC | 1 | 0 | 0 | 146 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.500 | 1.000 | 1 |
| 0 | — | — | 0 |
| -1 | — | — | 0 |
| NC | 1.000 | 0.993 | 147 |

## Accord de direction selon la confiance du LLM

| confiance_l | size | mean |
| --- | --- | --- |
| 1.000 | 12.000 | 0.750 |
| 2.000 | 231.000 | 0.814 |
| 3.000 | 201.000 | 0.980 |

## Biais systématiques

Accord de direction et écart signé moyen (LLM − humain, direction × intensité), IC 95 % par bootstrap de grappes (2000 répétitions). « Différence » : accord du groupe moins accord du reste.

### gouvernement

| gouvernement | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Attal | 3 | 0.889 | [0.667 ; 1.000] | 0.002 | [-0.211 ; 0.131] | False | 0.111 | [0.000 ; 0.333] | False |
| Barnier | 3 | 1.000 | [1.000 ; 1.000] | 0.115 | [0.087 ; 0.143] | True | 0.000 | [0.000 ; 0.000] | False |
| Bayrou | 10 | 0.833 | [0.700 ; 0.967] | -0.058 | [-0.217 ; 0.071] | False | 0.000 | [-0.167 ; 0.133] | False |
| Borne | 24 | 0.889 | [0.819 ; 0.944] | 0.002 | [-0.070 ; 0.071] | False | 0.028 | [-0.069 ; 0.125] | False |
| Castex | 38 | 0.886 | [0.825 ; 0.939] | -0.002 | [-0.069 ; 0.057] | False | -0.044 | [-0.114 ; 0.026] | False |
| Lecornu II | 26 | 0.833 | [0.756 ; 0.910] | -0.066 | [-0.151 ; 0.012] | False | -0.077 | [-0.179 ; 0.026] | False |
| Philippe II | 44 | 0.924 | [0.879 ; 0.962] | 0.052 | [-0.005 ; 0.104] | False | 0.045 | [-0.023 ; 0.129] | False |

### periode

| periode | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L15 | 82 | 0.907 | [0.874 ; 0.939] | 0.043 | [-0.015 ; 0.100] | False | 0.004 | [-0.045 ; 0.057] | False |
| L16 | 26 | 0.885 | [0.821 ; 0.949] | -0.003 | [-0.076 ; 0.064] | False | 0.038 | [-0.051 ; 0.128] | False |
| L17 | 39 | 0.846 | [0.786 ; 0.906] | -0.056 | [-0.124 ; 0.010] | False | -0.051 | [-0.128 ; 0.026] | False |
| hors_legislature | 1 | 1.000 | [1.000 ; 1.000] | 0.113 | [0.086 ; 0.141] | True | 0.000 | [0.000 ; 0.000] | False |

### type

| type | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decret | 38 | 0.904 | [0.851 ; 0.947] | 0.022 | [-0.034 ; 0.081] | False | -0.018 | [-0.088 ; 0.053] | False |
| loi | 38 | 0.851 | [0.789 ; 0.904] | -0.049 | [-0.114 ; 0.013] | False | 0.070 | [-0.026 ; 0.184] | False |
| ordonnance | 36 | 0.889 | [0.833 ; 0.935] | 0.002 | [-0.062 ; 0.062] | False | 0.000 | [-0.065 ; 0.065] | False |
| projet_initial | 36 | 0.907 | [0.843 ; 0.963] | 0.026 | [-0.047 ; 0.090] | False | -0.074 | [-0.148 ; -0.009] | True |

### dimension

| dimension | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| economique | 148 | 0.777 | [0.709 ; 0.845] | -0.166 | [-0.237 ; -0.098] | True | 0.000 | [-0.108 ; 0.115] | False |
| libertes_publiques | 148 | 0.892 | [0.838 ; 0.939] | 0.007 | [-0.057 ; 0.064] | False | -0.020 | [-0.081 ; 0.034] | False |
| societale | 148 | 0.993 | [0.980 ; 1.000] | 0.159 | [0.115 ; 0.203] | True | 0.007 | [0.000 ; 0.020] | False |

### theme

Non disponible pour cet échantillon.

![Accord par gouvernement](accord_gouvernements.png)

