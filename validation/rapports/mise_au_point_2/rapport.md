# Validation LLM – humain : mise_au_point_2

> Validation à codeur unique : le chercheur est le seul codeur humain ; la reproductibilité entre codeurs humains n'est pas établie (codebook, section 12).

Calculé le 2026-12-09 sur 150 dispositions codées par le chercheur et validement codées par le LLM (150 rendues). Seuls les codes d'origine, à l'aveugle, entrent dans ces mesures.

## Accord par variable

Seuils : alpha ≥ 0.8 ; conclusions provisoires entre 0.667 et 0.8.

| variable | niveau | n | accord_brut | alpha | kappa |
| --- | --- | --- | --- | --- | --- |
| pertinent | nominal | 150 | 0.773 | 0.497 | 0.509 |
| dir_economique | nominal | 150 | 0.753 | 0.448 | 0.449 |
| int_economique | ordinal | 150 | 0.767 | 0.506 | 0.490 |
| signe_economique | intervalle | 150 | 0.753 | 0.381 | 0.379 |
| dir_libertes_publiques | nominal | 150 | 0.887 | 0.219 | 0.240 |
| int_libertes_publiques | ordinal | 150 | 0.933 | 0.383 | 0.497 |
| signe_libertes_publiques | intervalle | 150 | 0.933 | 0.495 | 0.499 |
| dir_societale | nominal | 150 | 0.973 | 0.193 | 0.194 |
| int_societale | ordinal | 150 | 0.973 | -0.010 | -0.010 |
| signe_societale | intervalle | 150 | 0.973 | 0.000 | -0.003 |
| saillance | ordinal | 34 | 0.794 | 0.707 | 0.672 |

![Alpha par variable](alpha.png)

## Erreurs de direction

- Erreurs graves (+1 contre −1) : 3 dispositions, soit 0.020 (seuil : < 0.02).
- Erreurs mineures (autre désaccord de direction ou de pertinence) : 45 dispositions, soit 0.300.

![Matrices de confusion des directions](confusion_directions.png)

## Précision et rappel par code (référence : codeur humain)

### pertinent

| humain | oui | non |
| --- | --- | --- |
| oui | 34 | 5 |
| non | 29 | 82 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| oui | 0.540 | 0.872 | 39 |
| non | 0.943 | 0.739 | 111 |

### dir_economique

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 4 | 0 | 2 | 3 |
| 0 | 1 | 0 | 1 | 0 |
| -1 | 1 | 2 | 16 | 6 |
| NC | 8 | 6 | 7 | 93 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.286 | 0.444 | 9 |
| 0 | 0.000 | 0.000 | 2 |
| -1 | 0.615 | 0.640 | 25 |
| NC | 0.912 | 0.816 | 114 |

### dir_libertes_publiques

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 0 | 0 | 0 | 0 |
| 0 | 0 | 0 | 0 | 0 |
| -1 | 0 | 0 | 3 | 0 |
| NC | 1 | 8 | 8 | 130 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.000 | — | 0 |
| 0 | 0.000 | — | 0 |
| -1 | 0.273 | 1.000 | 3 |
| NC | 1.000 | 0.884 | 147 |

### dir_societale

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 0 | 1 | 0 | 0 |
| 0 | 0 | 0 | 0 | 0 |
| -1 | 0 | 0 | 0 | 0 |
| NC | 2 | 0 | 1 | 146 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.000 | 0.000 | 1 |
| 0 | 0.000 | — | 0 |
| -1 | 0.000 | — | 0 |
| NC | 1.000 | 0.980 | 149 |

## Accord de direction selon la confiance du LLM

| confiance_l | size | mean |
| --- | --- | --- |
| 1.000 | 18.000 | 0.500 |
| 2.000 | 207.000 | 0.773 |
| 3.000 | 225.000 | 0.991 |

## Biais systématiques

Accord de direction et écart signé moyen (LLM − humain, direction × intensité), IC 95 % par bootstrap de grappes (2000 répétitions). « Différence » : accord du groupe moins accord du reste.

### gouvernement

| gouvernement | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Attal | 7 | 0.762 | [0.524 ; 0.952] | -0.115 | [-0.342 ; 0.092] | False | -0.095 | [-0.429 ; 0.143] | False |
| Barnier | 5 | 0.933 | [0.800 ; 1.000] | 0.064 | [-0.069 ; 0.156] | False | 0.067 | [0.000 ; 0.200] | False |
| Bayrou | 11 | 0.758 | [0.606 ; 0.880] | -0.123 | [-0.281 ; 0.022] | False | 0.121 | [-0.030 ; 0.273] | False |
| Borne | 23 | 0.913 | [0.812 ; 0.986] | 0.050 | [-0.056 ; 0.135] | False | 0.014 | [-0.116 ; 0.130] | False |
| Castex | 42 | 0.881 | [0.817 ; 0.937] | 0.014 | [-0.060 ; 0.083] | False | -0.024 | [-0.119 ; 0.063] | False |
| Lecornu II | 22 | 0.848 | [0.758 ; 0.939] | -0.027 | [-0.126 ; 0.070] | False | -0.061 | [-0.152 ; 0.015] | False |
| Philippe II | 40 | 0.892 | [0.842 ; 0.942] | 0.028 | [-0.037 ; 0.092] | False | -0.017 | [-0.117 ; 0.067] | False |

### periode

| periode | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L15 | 83 | 0.888 | [0.851 ; 0.924] | 0.037 | [-0.031 ; 0.110] | False | -0.020 | [-0.084 ; 0.040] | False |
| L16 | 26 | 0.859 | [0.756 ; 0.949] | -0.015 | [-0.123 ; 0.085] | False | -0.013 | [-0.154 ; 0.115] | False |
| L17 | 40 | 0.842 | [0.767 ; 0.908] | -0.040 | [-0.120 ; 0.036] | False | 0.008 | [-0.058 ; 0.075] | False |
| hors_legislature | 1 | 1.000 | [1.000 ; 1.000] | 0.130 | [0.096 ; 0.163] | True | 0.000 | [0.000 ; 0.000] | False |

### type

| type | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decret | 38 | 0.939 | [0.877 ; 0.991] | 0.090 | [0.017 ; 0.158] | True | 0.035 | [-0.009 ; 0.088] | False |
| loi | 38 | 0.877 | [0.825 ; 0.930] | 0.008 | [-0.063 ; 0.076] | False | -0.009 | [-0.123 ; 0.096] | False |
| ordonnance | 37 | 0.883 | [0.820 ; 0.946] | 0.016 | [-0.065 ; 0.088] | False | 0.000 | [-0.072 ; 0.072] | False |
| projet_initial | 37 | 0.784 | [0.712 ; 0.856] | -0.116 | [-0.200 ; -0.038] | True | -0.072 | [-0.198 ; 0.045] | False |

### dimension

| dimension | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| economique | 150 | 0.753 | [0.687 ; 0.820] | -0.177 | [-0.250 ; -0.103] | True | 0.040 | [-0.080 ; 0.153] | False |
| libertes_publiques | 150 | 0.887 | [0.833 ; 0.933] | 0.023 | [-0.043 ; 0.087] | False | -0.073 | [-0.133 ; -0.020] | True |
| societale | 150 | 0.973 | [0.947 ; 0.993] | 0.153 | [0.103 ; 0.207] | True | 0.000 | [-0.027 ; 0.027] | False |

### theme

Non disponible pour cet échantillon.

![Accord par gouvernement](accord_gouvernements.png)

