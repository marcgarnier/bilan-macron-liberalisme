# Validation LLM – humain : test

> Validation à codeur unique : le chercheur est le seul codeur humain ; la reproductibilité entre codeurs humains n'est pas établie (codebook, section 12).

Calculé le 2026-12-10 sur 299 dispositions codées par le chercheur et validement codées par le LLM (400 rendues). Seuls les codes d'origine, à l'aveugle, entrent dans ces mesures.

## Accord par variable

Seuils : alpha ≥ 0.8 ; conclusions provisoires entre 0.667 et 0.8.

| variable | niveau | n | accord_brut | alpha | kappa |
| --- | --- | --- | --- | --- | --- |
| pertinent | nominal | 299 | 0.766 | 0.530 | 0.537 |
| dir_economique | nominal | 299 | 0.729 | 0.458 | 0.461 |
| int_economique | ordinal | 299 | 0.749 | 0.555 | 0.567 |
| signe_economique | intervalle | 299 | 0.722 | 0.449 | 0.450 |
| dir_libertes_publiques | nominal | 299 | 0.900 | 0.618 | 0.619 |
| int_libertes_publiques | ordinal | 299 | 0.856 | 0.653 | 0.620 |
| signe_libertes_publiques | intervalle | 299 | 0.856 | 0.633 | 0.635 |
| dir_societale | nominal | 299 | 0.980 | 0.244 | 0.244 |
| int_societale | ordinal | 299 | 0.980 | 0.281 | 0.395 |
| signe_societale | intervalle | 299 | 0.980 | 0.399 | 0.398 |
| saillance | ordinal | 104 | 0.663 | 0.520 | 0.543 |

![Alpha par variable](alpha.png)

## Erreurs de direction

- Erreurs graves (+1 contre −1) : 9 dispositions, soit 0.030 (seuil : < 0.02).
- Erreurs mineures (autre désaccord de direction ou de pertinence) : 97 dispositions, soit 0.324.

![Matrices de confusion des directions](confusion_directions.png)

## Précision et rappel par code (référence : codeur humain)

### pertinent

| humain | oui | non |
| --- | --- | --- |
| oui | 104 | 16 |
| non | 54 | 125 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| oui | 0.658 | 0.867 | 120 |
| non | 0.887 | 0.698 | 179 |

### dir_economique

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 6 | 4 | 5 | 5 |
| 0 | 1 | 0 | 2 | 0 |
| -1 | 4 | 2 | 45 | 11 |
| NC | 8 | 13 | 26 | 167 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.316 | 0.300 | 20 |
| 0 | 0.000 | 0.000 | 3 |
| -1 | 0.577 | 0.726 | 62 |
| NC | 0.913 | 0.780 | 214 |

### dir_libertes_publiques

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 1 | 0 | 0 | 1 |
| 0 | 3 | 0 | 2 | 0 |
| -1 | 0 | 0 | 26 | 2 |
| NC | 4 | 6 | 12 | 242 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.125 | 0.500 | 2 |
| 0 | 0.000 | 0.000 | 5 |
| -1 | 0.650 | 0.929 | 28 |
| NC | 0.988 | 0.917 | 264 |

### dir_societale

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 1 | 0 | 0 | 1 |
| 0 | 0 | 0 | 0 | 0 |
| -1 | 0 | 0 | 0 | 0 |
| NC | 2 | 1 | 2 | 292 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.333 | 0.500 | 2 |
| 0 | 0.000 | — | 0 |
| -1 | 0.000 | — | 0 |
| NC | 0.997 | 0.983 | 297 |

## Accord de direction selon la confiance du LLM

| confiance_l | size | mean |
| --- | --- | --- |
| 1.000 | 24.000 | 0.625 |
| 2.000 | 525.000 | 0.804 |
| 3.000 | 348.000 | 0.986 |

## Biais systématiques

Accord de direction et écart signé moyen (LLM − humain, direction × intensité), IC 95 % par bootstrap de grappes (2000 répétitions). « Différence » : accord du groupe moins accord du reste.

### gouvernement

| gouvernement | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Attal | 10 | 0.867 | [0.700 ; 1.000] | -0.003 | [-0.152 ; 0.121] | False | 0.000 | [-0.133 ; 0.133] | False |
| Barnier | 6 | 0.889 | [0.778 ; 1.000] | 0.020 | [-0.110 ; 0.137] | False | 0.111 | [0.000 ; 0.222] | False |
| Bayrou | 17 | 0.882 | [0.804 ; 0.961] | 0.014 | [-0.064 ; 0.086] | False | -0.118 | [-0.235 ; 0.020] | False |
| Borne | 45 | 0.889 | [0.837 ; 0.941] | 0.023 | [-0.032 ; 0.076] | False | -0.052 | [-0.141 ; 0.030] | False |
| Castex | 64 | 0.917 | [0.880 ; 0.953] | 0.060 | [0.016 ; 0.105] | True | -0.042 | [-0.099 ; 0.021] | False |
| Lecornu II | 58 | 0.833 | [0.776 ; 0.885] | -0.045 | [-0.103 ; 0.012] | False | -0.103 | [-0.190 ; -0.023] | True |
| Philippe II | 99 | 0.848 | [0.808 ; 0.886] | -0.032 | [-0.077 ; 0.014] | False | -0.077 | [-0.152 ; -0.007] | True |

### periode

| periode | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L15 | 164 | 0.876 | [0.848 ; 0.902] | 0.014 | [-0.026 ; 0.058] | False | -0.063 | [-0.116 ; -0.014] | True |
| L16 | 51 | 0.876 | [0.824 ; 0.922] | 0.008 | [-0.050 ; 0.062] | False | -0.039 | [-0.124 ; 0.046] | False |
| L17 | 82 | 0.850 | [0.805 ; 0.890] | -0.028 | [-0.078 ; 0.020] | False | -0.093 | [-0.159 ; -0.024] | True |
| hors_legislature | 2 | 1.000 | [1.000 ; 1.000] | 0.131 | [0.110 ; 0.152] | True | 0.000 | [0.000 ; 0.000] | False |

### type

| type | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| loi | 100 | 0.850 | [0.810 ; 0.887] | -0.029 | [-0.076 ; 0.012] | False | -0.053 | [-0.127 ; 0.013] | False |
| ordonnance | 99 | 0.906 | [0.875 ; 0.936] | 0.054 | [0.014 ; 0.096] | True | -0.054 | [-0.101 ; -0.007] | True |
| projet_initial | 100 | 0.853 | [0.813 ; 0.890] | -0.024 | [-0.071 ; 0.021] | False | -0.093 | [-0.160 ; -0.030] | True |

### dimension

| dimension | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| economique | 299 | 0.729 | [0.679 ; 0.776] | -0.211 | [-0.264 ; -0.154] | True | -0.100 | [-0.187 ; -0.013] | True |
| libertes_publiques | 299 | 0.900 | [0.863 ; 0.933] | 0.045 | [0.000 ; 0.092] | False | -0.100 | [-0.157 ; -0.043] | True |
| societale | 299 | 0.980 | [0.963 ; 0.993] | 0.166 | [0.130 ; 0.201] | True | 0.000 | [-0.017 ; 0.017] | False |

### theme

Non disponible pour cet échantillon.

![Accord par gouvernement](accord_gouvernements.png)

