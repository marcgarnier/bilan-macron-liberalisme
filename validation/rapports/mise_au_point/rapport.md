# Validation LLM – humain : mise_au_point

> Validation à codeur unique : le chercheur est le seul codeur humain ; la reproductibilité entre codeurs humains n'est pas établie (codebook, section 12).

Calculé le 2026-12-09 sur 147 dispositions codées par le chercheur et validement codées par le LLM (150 rendues). Seuls les codes d'origine, à l'aveugle, entrent dans ces mesures.

## Accord par variable

Seuils : alpha ≥ 0.8 ; conclusions provisoires entre 0.667 et 0.8.

| variable | niveau | n | accord_brut | alpha | kappa |
| --- | --- | --- | --- | --- | --- |
| pertinent | nominal | 147 | 0.857 | 0.699 | 0.700 |
| dir_economique | nominal | 147 | 0.748 | 0.528 | 0.531 |
| int_economique | ordinal | 147 | 0.830 | 0.641 | 0.713 |
| signe_economique | intervalle | 147 | 0.823 | 0.635 | 0.634 |
| dir_libertes_publiques | nominal | 147 | 0.884 | 0.595 | 0.596 |
| int_libertes_publiques | ordinal | 147 | 0.905 | 0.709 | 0.710 |
| signe_libertes_publiques | intervalle | 147 | 0.905 | 0.739 | 0.739 |
| dir_societale | nominal | 147 | 0.973 | 0.657 | 0.657 |
| int_societale | ordinal | 147 | 0.966 | 0.721 | 0.696 |
| signe_societale | intervalle | 147 | 0.966 | 0.702 | 0.702 |
| saillance | ordinal | 80 | 0.838 | 0.669 | 0.668 |

![Alpha par variable](alpha.png)

## Erreurs de direction

- Erreurs graves (+1 contre −1) : 1 dispositions, soit 0.007 (seuil : < 0.02).
- Erreurs mineures (autre désaccord de direction ou de pertinence) : 56 dispositions, soit 0.381.

![Matrices de confusion des directions](confusion_directions.png)

## Précision et rappel par code (référence : codeur humain)

### pertinent

| humain | oui | non |
| --- | --- | --- |
| oui | 80 | 5 |
| non | 16 | 46 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| oui | 0.833 | 0.941 | 85 |
| non | 0.902 | 0.742 | 62 |

### dir_economique

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 4 | 2 | 0 | 3 |
| 0 | 0 | 5 | 5 | 0 |
| -1 | 1 | 5 | 18 | 5 |
| NC | 0 | 15 | 1 | 83 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.800 | 0.444 | 9 |
| 0 | 0.185 | 0.500 | 10 |
| -1 | 0.750 | 0.621 | 29 |
| NC | 0.912 | 0.838 | 99 |

### dir_libertes_publiques

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 4 | 1 | 0 | 1 |
| 0 | 1 | 0 | 0 | 0 |
| -1 | 0 | 0 | 10 | 1 |
| NC | 3 | 7 | 3 | 116 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.500 | 0.667 | 6 |
| 0 | 0.000 | 0.000 | 1 |
| -1 | 0.769 | 0.909 | 11 |
| NC | 0.983 | 0.899 | 129 |

### dir_societale

| humain | +1 | 0 | -1 | NC |
| --- | --- | --- | --- | --- |
| +1 | 4 | 0 | 0 | 0 |
| 0 | 0 | 0 | 0 | 0 |
| -1 | 0 | 0 | 0 | 0 |
| NC | 1 | 1 | 2 | 139 |

| code | precision | rappel | n_humain |
| --- | --- | --- | --- |
| +1 | 0.800 | 1.000 | 4 |
| 0 | 0.000 | — | 0 |
| -1 | 0.000 | — | 0 |
| NC | 1.000 | 0.972 | 143 |

## Accord de direction selon la confiance du LLM

| confiance_l | size | mean |
| --- | --- | --- |
| 1.000 | 33.000 | 0.606 |
| 2.000 | 261.000 | 0.839 |
| 3.000 | 147.000 | 0.980 |

## Biais systématiques

Accord de direction et écart signé moyen (LLM − humain, direction × intensité), IC 95 % par bootstrap de grappes (2000 répétitions). « Différence » : accord du groupe moins accord du reste.

### gouvernement

| gouvernement | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Attal | 3 | 1.000 | [1.000 ; 1.000] | 0.134 | [0.104 ; 0.164] | True | 0.000 | [0.000 ; 0.000] | False |
| Barnier | 3 | 0.778 | [0.667 ; 1.000] | -0.093 | [-0.225 ; 0.118] | False | 0.222 | [0.000 ; 0.333] | False |
| Bayrou | 9 | 0.926 | [0.815 ; 1.000] | 0.061 | [-0.044 ; 0.147] | False | 0.148 | [-0.074 ; 0.481] | False |
| Borne | 23 | 0.870 | [0.783 ; 0.942] | 0.001 | [-0.087 ; 0.078] | False | 0.014 | [-0.087 ; 0.130] | False |
| Castex | 32 | 0.885 | [0.812 ; 0.948] | 0.022 | [-0.055 ; 0.095] | False | 0.021 | [-0.021 ; 0.062] | False |
| Lecornu I | 1 | 0.667 | [0.667 ; 0.667] | -0.203 | [-0.231 ; -0.174] | True | -0.333 | [-0.333 ; -0.333] | True |
| Lecornu II | 36 | 0.870 | [0.806 ; 0.935] | 0.003 | [-0.068 ; 0.073] | False | 0.000 | [-0.074 ; 0.074] | False |
| Philippe II | 40 | 0.842 | [0.792 ; 0.892] | -0.037 | [-0.100 ; 0.029] | False | -0.067 | [-0.142 ; 0.008] | False |

### periode

| periode | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L15 | 72 | 0.861 | [0.819 ; 0.903] | -0.014 | [-0.073 ; 0.044] | False | -0.028 | [-0.074 ; 0.014] | False |
| L16 | 25 | 0.880 | [0.800 ; 0.947] | 0.014 | [-0.069 ; 0.092] | False | 0.013 | [-0.093 ; 0.120] | False |
| L17 | 49 | 0.871 | [0.823 ; 0.918] | 0.003 | [-0.061 ; 0.065] | False | 0.034 | [-0.041 ; 0.116] | False |
| hors_legislature | 1 | 1.000 | [1.000 ; 1.000] | 0.132 | [0.103 ; 0.164] | True | 0.000 | [0.000 ; 0.000] | False |

### type

| type | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decret | 38 | 0.904 | [0.851 ; 0.947] | 0.047 | [-0.018 ; 0.111] | False | -0.009 | [-0.070 ; 0.053] | False |
| loi | 37 | 0.865 | [0.811 ; 0.910] | -0.005 | [-0.068 ; 0.056] | False | 0.054 | [-0.036 ; 0.153] | False |
| ordonnance | 37 | 0.883 | [0.820 ; 0.937] | 0.019 | [-0.047 ; 0.080] | False | -0.009 | [-0.072 ; 0.045] | False |
| projet_initial | 35 | 0.819 | [0.752 ; 0.886] | -0.065 | [-0.143 ; 0.017] | False | -0.038 | [-0.124 ; 0.048] | False |

### dimension

| dimension | dispositions | accord | accord_ic | diff_reste | diff_ic | diff_significative | ecart_signe | ecart_ic | biais_systematique |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| economique | 147 | 0.748 | [0.673 ; 0.816] | -0.180 | [-0.259 ; -0.102] | True | 0.054 | [-0.034 ; 0.150] | False |
| libertes_publiques | 147 | 0.884 | [0.823 ; 0.932] | 0.024 | [-0.044 ; 0.088] | False | -0.034 | [-0.109 ; 0.034] | False |
| societale | 147 | 0.973 | [0.946 ; 0.993] | 0.156 | [0.105 ; 0.207] | True | -0.020 | [-0.054 ; 0.007] | False |

### theme

Non disponible pour cet échantillon.

![Accord par gouvernement](accord_gouvernements.png)

