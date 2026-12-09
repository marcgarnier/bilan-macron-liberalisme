# Validation LLM – humain : test

> Validation à codeur unique : le chercheur est le seul codeur humain ; la reproductibilité entre codeurs humains n'est pas établie (codebook, section 12).

Calculé le 2026-12-09 sur 399 dispositions codées par le chercheur et validement codées par le LLM (400 rendues). Seuls les codes d'origine, à l'aveugle, entrent dans ces mesures.

## Accord par variable

Seuils : alpha ≥ 0.8 ; conclusions provisoires entre 0.667 et 0.8.

| variable | niveau | n | accord_brut | alpha | kappa |
| --- | --- | --- | --- | --- | --- |
| pertinent | nominal | 399 | 0.777 | 0.537 | 0.543 |
| dir_economique | nominal | 399 | 0.749 | 0.452 | 0.456 |
| int_economique | ordinal | 399 | 0.777 | 0.541 | 0.545 |
| signe_economique | intervalle | 399 | 0.754 | 0.428 | 0.429 |
| dir_libertes_publiques | nominal | 399 | 0.910 | 0.598 | 0.600 |
| int_libertes_publiques | ordinal | 399 | 0.880 | 0.635 | 0.618 |
| signe_libertes_publiques | intervalle | 399 | 0.880 | 0.633 | 0.634 |
| dir_societale | nominal | 399 | 0.985 | 0.245 | 0.246 |
| int_societale | ordinal | 399 | 0.985 | 0.282 | 0.396 |
| signe_societale | intervalle | 399 | 0.985 | 0.400 | 0.399 |
| saillance | ordinal | 116 | 0.690 | 0.549 | 0.571 |

![Alpha par variable](alpha.png)

## Erreurs de direction

- Erreurs graves (+1 contre −1) : 10 dispositions, soit 0.025 (seuil : < 0.02).
- Erreurs mineures (autre désaccord de direction ou de pertinence) : 119 dispositions, soit 0.298.

![Matrices de confusion des directions](confusion_directions.png)

## Précision et rappel par code (référence : codeur humain)

### pertinent

| humain | oui | non |
| --- | --- | --- |
| oui | 116 | 20 |
| non | 69 | 194 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| oui | 0.627 | 0.853 | 136 |
| non | 0.907 | 0.738 | 263 |

### dir_economique

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 7 | 4 | 6 | 5 |
| 0 | 1 | 1 | 2 | 0 |
| -1 | 4 | 4 | 49 | 15 |
| NC | 9 | 18 | 32 | 242 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.333 | 0.318 | 22 |
| 0 | 0.037 | 0.250 | 4 |
| -1 | 0.551 | 0.681 | 72 |
| NC | 0.924 | 0.804 | 301 |

### dir_libertes_publiques

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 2 | 0 | 0 | 2 |
| 0 | 3 | 0 | 2 | 0 |
| -1 | 0 | 0 | 27 | 2 |
| NC | 7 | 7 | 13 | 334 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.167 | 0.500 | 4 |
| 0 | 0.000 | 0.000 | 5 |
| -1 | 0.643 | 0.931 | 29 |
| NC | 0.988 | 0.925 | 361 |

### dir_societale

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 1 | 0 | 0 | 1 |
| 0 | 0 | 0 | 0 | 0 |
| -1 | 0 | 0 | 0 | 0 |
| NC | 2 | 1 | 2 | 392 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.333 | 0.500 | 2 |
| 0 | 0.000 | — | 0 |
| -1 | 0.000 | — | 0 |
| NC | 0.997 | 0.987 | 397 |

## Accord de direction selon la confiance du LLM

| confiance_l | size | mean |
| --- | --- | --- |
| 1.000 | 30.000 | 0.633 |
| 2.000 | 636.000 | 0.807 |
| 3.000 | 531.000 | 0.985 |

## Biais systématiques

Accord de direction et écart signé moyen (LLM − humain, direction × intensité), IC 95 % par bootstrap de grappes (2000 répétitions). « Différence » : accord du groupe moins accord du reste.

### gouvernement

| gouvernement | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Attal | 13 | 0.897 | [0.769 ; 1.000] | 0.017 | [-0.109 ; 0.116] | False | 0.000 | [-0.103 ; 0.103] | False |
| Barnier | 9 | 0.926 | [0.852 ; 1.000] | 0.046 | [-0.057 ; 0.126] | False | 0.074 | [0.000 ; 0.185] | False |
| Bayrou | 24 | 0.889 | [0.819 ; 0.944] | 0.008 | [-0.059 ; 0.070] | False | -0.097 | [-0.208 ; 0.000] | False |
| Borne | 61 | 0.902 | [0.858 ; 0.940] | 0.024 | [-0.024 ; 0.068] | False | -0.038 | [-0.104 ; 0.027] | False |
| Castex | 90 | 0.926 | [0.896 ; 0.952] | 0.058 | [0.022 ; 0.091] | True | -0.026 | [-0.070 ; 0.019] | False |
| Lecornu II | 73 | 0.849 | [0.804 ; 0.890] | -0.039 | [-0.089 ; 0.009] | False | -0.110 | [-0.183 ; -0.041] | True |
| Philippe II | 129 | 0.853 | [0.819 ; 0.886] | -0.042 | [-0.083 ; -0.005] | True | -0.052 | [-0.114 ; 0.008] | False |

### periode

| periode | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L15 | 220 | 0.883 | [0.859 ; 0.908] | 0.004 | [-0.030 ; 0.040] | False | -0.041 | [-0.082 ; -0.003] | True |
| L16 | 68 | 0.892 | [0.853 ; 0.931] | 0.013 | [-0.035 ; 0.058] | False | -0.029 | [-0.093 ; 0.029] | False |
| L17 | 107 | 0.866 | [0.829 ; 0.903] | -0.021 | [-0.062 ; 0.019] | False | -0.093 | [-0.150 ; -0.040] | True |
| hors_legislature | 4 | 1.000 | [1.000 ; 1.000] | 0.120 | [0.103 ; 0.138] | True | 0.000 | [0.000 ; 0.000] | False |

### type

| type | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decret | 100 | 0.917 | [0.883 ; 0.947] | 0.047 | [0.009 ; 0.083] | True | -0.010 | [-0.050 ; 0.027] | False |
| loi | 100 | 0.850 | [0.810 ; 0.887] | -0.042 | [-0.084 ; 0.000] | False | -0.053 | [-0.123 ; 0.017] | False |
| ordonnance | 99 | 0.906 | [0.875 ; 0.936] | 0.032 | [-0.005 ; 0.070] | False | -0.054 | [-0.104 ; -0.010] | True |
| projet_initial | 100 | 0.853 | [0.813 ; 0.890] | -0.037 | [-0.081 ; 0.006] | False | -0.093 | [-0.163 ; -0.030] | True |

### dimension

| dimension | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| economique | 399 | 0.749 | [0.707 ; 0.792] | -0.198 | [-0.244 ; -0.154] | True | -0.085 | [-0.153 ; -0.015] | True |
| libertes_publiques | 399 | 0.910 | [0.880 ; 0.935] | 0.043 | [0.008 ; 0.079] | True | -0.073 | [-0.118 ; -0.030] | True |
| societale | 399 | 0.985 | [0.972 ; 0.995] | 0.155 | [0.127 ; 0.184] | True | 0.000 | [-0.013 ; 0.013] | False |

### theme

Non disponible pour cet échantillon.

![Accord par gouvernement](accord_gouvernements.png)

