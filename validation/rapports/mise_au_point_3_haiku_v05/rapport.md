# Validation LLM – humain : mise_au_point_3

> Validation à codeur unique : le chercheur est le seul codeur humain ; la reproductibilité entre codeurs humains n'est pas établie (codebook, section 12).

Calculé le 2026-12-09 sur 146 dispositions codées par le chercheur et validement codées par le LLM (150 rendues). Seuls les codes d'origine, à l'aveugle, entrent dans ces mesures.

## Accord par variable

Seuils : alpha ≥ 0.8 ; conclusions provisoires entre 0.667 et 0.8.

| variable | niveau | n | accord_brut | alpha | kappa |
| --- | --- | --- | --- | --- | --- |
| pertinent | nominal | 146 | 0.856 | 0.700 | 0.699 |
| dir_economique | nominal | 146 | 0.815 | 0.610 | 0.609 |
| int_economique | ordinal | 146 | 0.808 | 0.657 | 0.680 |
| signe_economique | intervalle | 146 | 0.788 | 0.617 | 0.616 |
| dir_libertes_publiques | nominal | 146 | 0.911 | 0.547 | 0.548 |
| int_libertes_publiques | ordinal | 146 | 0.911 | 0.632 | 0.726 |
| signe_libertes_publiques | intervalle | 146 | 0.911 | 0.741 | 0.741 |
| dir_societale | nominal | 146 | 0.993 | 0.665 | 0.664 |
| int_societale | ordinal | 146 | 1.000 | 1.000 | 1.000 |
| signe_societale | intervalle | 146 | 1.000 | 1.000 | 1.000 |
| saillance | ordinal | 47 | 0.638 | 0.412 | 0.524 |

![Alpha par variable](alpha.png)

## Erreurs de direction

- Erreurs graves (+1 contre −1) : 4 dispositions, soit 0.027 (seuil : < 0.02).
- Erreurs mineures (autre désaccord de direction ou de pertinence) : 35 dispositions, soit 0.240.

![Matrices de confusion des directions](confusion_directions.png)

## Précision et rappel par code (référence : codeur humain)

### pertinent

| humain | oui | non |
| --- | --- | --- |
| oui | 47 | 9 |
| non | 12 | 78 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| oui | 0.797 | 0.839 | 56 |
| non | 0.897 | 0.867 | 90 |

### dir_economique

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 6 | 2 | 2 | 1 |
| 0 | 2 | 1 | 3 | 1 |
| -1 | 2 | 2 | 17 | 5 |
| NC | 3 | 1 | 3 | 95 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.462 | 0.545 | 11 |
| 0 | 0.167 | 0.143 | 7 |
| -1 | 0.680 | 0.654 | 26 |
| NC | 0.931 | 0.931 | 102 |

### dir_libertes_publiques

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 2 | 0 | 0 | 1 |
| 0 | 0 | 1 | 0 | 0 |
| -1 | 0 | 0 | 6 | 2 |
| NC | 1 | 4 | 5 | 124 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.667 | 0.667 | 3 |
| 0 | 0.200 | 1.000 | 1 |
| -1 | 0.545 | 0.750 | 8 |
| NC | 0.976 | 0.925 | 134 |

### dir_societale

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 1 | 0 | 0 | 0 |
| 0 | 0 | 0 | 0 | 0 |
| -1 | 0 | 0 | 0 | 0 |
| NC | 0 | 1 | 0 | 144 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 1.000 | 1.000 | 1 |
| 0 | 0.000 | — | 0 |
| -1 | — | — | 0 |
| NC | 1.000 | 0.993 | 145 |

## Accord de direction selon la confiance du LLM

| confiance_l | size | mean |
| --- | --- | --- |
| 1.000 | 9.000 | 0.667 |
| 2.000 | 171.000 | 0.801 |
| 3.000 | 258.000 | 0.984 |

## Biais systématiques

Accord de direction et écart signé moyen (LLM − humain, direction × intensité), IC 95 % par bootstrap de grappes (2000 répétitions). « Différence » : accord du groupe moins accord du reste.

### gouvernement

| gouvernement | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Attal | 3 | 0.889 | [0.667 ; 1.000] | -0.018 | [-0.231 ; 0.112] | False | 0.111 | [0.000 ; 0.333] | False |
| Barnier | 3 | 0.889 | [0.667 ; 1.000] | -0.018 | [-0.238 ; 0.112] | False | 0.000 | [-0.333 ; 0.333] | False |
| Bayrou | 10 | 0.867 | [0.767 ; 0.967] | -0.043 | [-0.148 ; 0.060] | False | 0.100 | [0.033 ; 0.200] | True |
| Borne | 24 | 0.889 | [0.819 ; 0.944] | -0.021 | [-0.090 ; 0.046] | False | 0.056 | [-0.069 ; 0.194] | False |
| Castex | 37 | 0.919 | [0.856 ; 0.973] | 0.017 | [-0.058 ; 0.080] | False | -0.027 | [-0.090 ; 0.045] | False |
| Lecornu II | 26 | 0.910 | [0.846 ; 0.962] | 0.005 | [-0.062 ; 0.063] | False | -0.051 | [-0.141 ; 0.038] | False |
| Philippe II | 43 | 0.915 | [0.868 ; 0.953] | 0.012 | [-0.041 ; 0.065] | False | 0.016 | [-0.039 ; 0.078] | False |

### periode

| periode | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L15 | 80 | 0.917 | [0.879 ; 0.950] | 0.023 | [-0.029 ; 0.074] | False | -0.004 | [-0.050 ; 0.046] | False |
| L16 | 26 | 0.885 | [0.821 ; 0.949] | -0.026 | [-0.097 ; 0.043] | False | 0.064 | [-0.051 ; 0.192] | False |
| L17 | 39 | 0.897 | [0.846 ; 0.940] | -0.012 | [-0.067 ; 0.048] | False | -0.009 | [-0.077 ; 0.060] | False |
| hors_legislature | 1 | 1.000 | [1.000 ; 1.000] | 0.094 | [0.069 ; 0.124] | True | 0.000 | [0.000 ; 0.000] | False |

### type

| type | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decret | 38 | 0.912 | [0.842 ; 0.965] | 0.008 | [-0.068 ; 0.070] | False | -0.018 | [-0.079 ; 0.044] | False |
| loi | 38 | 0.886 | [0.833 ; 0.930] | -0.028 | [-0.087 ; 0.032] | False | 0.096 | [0.018 ; 0.184] | True |
| ordonnance | 36 | 0.898 | [0.843 ; 0.944] | -0.011 | [-0.075 ; 0.045] | False | 0.028 | [-0.037 ; 0.102] | False |
| projet_initial | 34 | 0.931 | [0.882 ; 0.971] | 0.033 | [-0.025 ; 0.085] | False | -0.088 | [-0.157 ; -0.029] | True |

### dimension

| dimension | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| economique | 146 | 0.815 | [0.747 ; 0.870] | -0.137 | [-0.205 ; -0.072] | True | 0.055 | [-0.048 ; 0.158] | False |
| libertes_publiques | 146 | 0.911 | [0.863 ; 0.952] | 0.007 | [-0.051 ; 0.065] | False | -0.034 | [-0.096 ; 0.027] | False |
| societale | 146 | 0.993 | [0.979 ; 1.000] | 0.130 | [0.092 ; 0.175] | True | 0.000 | [0.000 ; 0.000] | False |

### theme

Non disponible pour cet échantillon.

![Accord par gouvernement](accord_gouvernements.png)

