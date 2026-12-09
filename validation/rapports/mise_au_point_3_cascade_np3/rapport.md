# Validation LLM – humain : mise_au_point_3

> Validation à codeur unique : le chercheur est le seul codeur humain ; la reproductibilité entre codeurs humains n'est pas établie (codebook, section 12).

Calculé le 2026-12-09 sur 150 dispositions codées par le chercheur et validement codées par le LLM (150 rendues). Seuls les codes d'origine, à l'aveugle, entrent dans ces mesures.

## Accord par variable

Seuils : alpha ≥ 0.8 ; conclusions provisoires entre 0.667 et 0.8.

| variable | niveau | n | accord_brut | alpha | kappa |
| --- | --- | --- | --- | --- | --- |
| pertinent | nominal | 150 | 0.887 | 0.767 | 0.766 |
| dir_economique | nominal | 150 | 0.860 | 0.721 | 0.721 |
| int_economique | ordinal | 150 | 0.860 | 0.744 | 0.796 |
| signe_economique | intervalle | 150 | 0.847 | 0.784 | 0.783 |
| dir_libertes_publiques | nominal | 150 | 0.947 | 0.648 | 0.647 |
| int_libertes_publiques | ordinal | 150 | 0.967 | 0.793 | 0.830 |
| signe_libertes_publiques | intervalle | 150 | 0.967 | 0.839 | 0.839 |
| dir_societale | nominal | 150 | 1.000 | 1.000 | 1.000 |
| int_societale | ordinal | 150 | 1.000 | 1.000 | 1.000 |
| signe_societale | intervalle | 150 | 1.000 | 1.000 | 1.000 |
| saillance | ordinal | 53 | 0.887 | 0.747 | 0.807 |

![Alpha par variable](alpha.png)

## Erreurs de direction

- Erreurs graves (+1 contre −1) : 2 dispositions, soit 0.013 (seuil : < 0.02).
- Erreurs mineures (autre désaccord de direction ou de pertinence) : 26 dispositions, soit 0.173.

![Matrices de confusion des directions](confusion_directions.png)

## Précision et rappel par code (référence : codeur humain)

### pertinent

| humain | oui | non |
| --- | --- | --- |
| oui | 53 | 5 |
| non | 12 | 80 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| oui | 0.815 | 0.914 | 58 |
| non | 0.941 | 0.870 | 92 |

### dir_economique

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 9 | 1 | 1 | 1 |
| 0 | 1 | 3 | 3 | 0 |
| -1 | 1 | 1 | 23 | 2 |
| NC | 1 | 1 | 8 | 94 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.750 | 0.750 | 12 |
| 0 | 0.500 | 0.429 | 7 |
| -1 | 0.657 | 0.852 | 27 |
| NC | 0.969 | 0.904 | 104 |

### dir_libertes_publiques

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 3 | 0 | 0 | 0 |
| 0 | 0 | 0 | 0 | 1 |
| -1 | 0 | 0 | 5 | 3 |
| NC | 1 | 3 | 0 | 134 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.750 | 1.000 | 3 |
| 0 | 0.000 | 0.000 | 1 |
| -1 | 1.000 | 0.625 | 8 |
| NC | 0.971 | 0.971 | 138 |

### dir_societale

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 1 | 0 | 0 | 0 |
| 0 | 0 | 0 | 0 | 0 |
| -1 | 0 | 0 | 0 | 0 |
| NC | 0 | 0 | 0 | 149 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 1.000 | 1.000 | 1 |
| 0 | — | — | 0 |
| -1 | — | — | 0 |
| NC | 1.000 | 1.000 | 149 |

## Accord de direction selon la confiance du LLM

| confiance_l | size | mean |
| --- | --- | --- |
| 1.000 | 36.000 | 0.778 |
| 2.000 | 180.000 | 0.883 |
| 3.000 | 234.000 | 1.000 |

## Biais systématiques

Accord de direction et écart signé moyen (LLM − humain, direction × intensité), IC 95 % par bootstrap de grappes (2000 répétitions). « Différence » : accord du groupe moins accord du reste.

### gouvernement

| gouvernement | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Attal | 3 | 0.889 | [0.667 ; 1.000] | -0.048 | [-0.265 ; 0.079] | False | 0.111 | [0.000 ; 0.333] | False |
| Barnier | 3 | 1.000 | [1.000 ; 1.000] | 0.066 | [0.043 ; 0.088] | True | 0.000 | [0.000 ; 0.000] | False |
| Bayrou | 11 | 0.970 | [0.909 ; 1.000] | 0.037 | [-0.033 ; 0.084] | False | 0.030 | [0.000 ; 0.091] | False |
| Borne | 24 | 0.958 | [0.917 ; 1.000] | 0.027 | [-0.023 ; 0.073] | False | -0.042 | [-0.111 ; 0.014] | False |
| Castex | 38 | 0.930 | [0.877 ; 0.974] | -0.008 | [-0.063 ; 0.045] | False | -0.009 | [-0.053 ; 0.035] | False |
| Lecornu II | 26 | 0.910 | [0.846 ; 0.962] | -0.031 | [-0.097 ; 0.029] | False | 0.026 | [-0.051 ; 0.115] | False |
| Philippe II | 45 | 0.933 | [0.896 ; 0.970] | -0.003 | [-0.055 ; 0.042] | False | 0.000 | [-0.052 ; 0.059] | False |

### periode

| periode | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L15 | 83 | 0.932 | [0.900 ; 0.960] | -0.009 | [-0.053 ; 0.033] | False | -0.004 | [-0.040 ; 0.036] | False |
| L16 | 26 | 0.949 | [0.897 ; 0.987] | 0.016 | [-0.038 ; 0.066] | False | -0.026 | [-0.103 ; 0.038] | False |
| L17 | 40 | 0.933 | [0.892 ; 0.975] | -0.003 | [-0.055 ; 0.043] | False | 0.025 | [-0.025 ; 0.083] | False |
| hors_legislature | 1 | 1.000 | [1.000 ; 1.000] | 0.065 | [0.045 ; 0.087] | True | 0.000 | [0.000 ; 0.000] | False |

### type

| type | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decret | 38 | 0.965 | [0.930 ; 0.991] | 0.039 | [-0.005 ; 0.081] | False | 0.000 | [-0.061 ; 0.070] | False |
| loi | 38 | 0.921 | [0.877 ; 0.965] | -0.019 | [-0.069 ; 0.031] | False | 0.026 | [-0.026 ; 0.088] | False |
| ordonnance | 37 | 0.910 | [0.865 ; 0.955] | -0.034 | [-0.091 ; 0.020] | False | -0.036 | [-0.090 ; 0.027] | False |
| projet_initial | 37 | 0.946 | [0.892 ; 0.991] | 0.014 | [-0.049 ; 0.064] | False | 0.009 | [-0.036 ; 0.054] | False |

### dimension

| dimension | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| economique | 150 | 0.860 | [0.800 ; 0.913] | -0.113 | [-0.170 ; -0.053] | True | -0.040 | [-0.113 ; 0.033] | False |
| libertes_publiques | 150 | 0.947 | [0.907 ; 0.980] | 0.017 | [-0.030 ; 0.063] | False | 0.040 | [0.007 ; 0.080] | True |
| societale | 150 | 1.000 | [1.000 ; 1.000] | 0.097 | [0.067 ; 0.130] | True | 0.000 | [0.000 ; 0.000] | False |

### theme

Non disponible pour cet échantillon.

![Accord par gouvernement](accord_gouvernements.png)

