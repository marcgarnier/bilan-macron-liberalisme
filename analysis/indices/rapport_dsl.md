# Indices corrigés par l'échantillon humain (DSL)

Calculé par `src/analysis/dsl.py` (DECISIONS D-046). Correction des codes du LLM par les 198 articles adoptés de l'échantillon de test codés à l'aveugle par le chercheur (codeur unique).
Estimation corrigée publiée seulement si au moins 30 articles codés par l'humain touchent la dimension dans la période (sinon « n.e. », non estimable).

## Sur les articles du test : LLM et chercheur

| dimension | touchés (LLM) | touchés (humain) | les deux | indice LLM | indice humain |
| --- | --- | --- | --- | --- | --- |
| Économie | 73 | 51 | 41 | -0.75 | -0.80 |
| Libertés publiques | 29 | 15 | 12 | -0.97 | -0.47 |
| Sociétal | 2 | 0 | 0 | +1.00 |  |

## Par ensemble

| période | dimension | indice LLM | indice corrigé | IC 95 % | articles | dont codés par l'humain (touchant la dimension) |
| --- | --- | --- | --- | --- | --- | --- |
| 2017–2026 | Économie | -0.60 | -0.59 | [-0.90 ; -0.27] | 8304 | 198 (51) |
| 2017–2026 | Libertés publiques | -0.74 | n.e. |  | 2520 | 198 (15) |
| 2017–2026 | Sociétal | +0.27 | n.e. |  | 510 | 198 (0) |

## Par regime majoritaire

| période | dimension | indice LLM | indice corrigé | IC 95 % | articles | dont codés par l'humain (touchant la dimension) |
| --- | --- | --- | --- | --- | --- | --- |
| majorite_absolue | Économie | -0.60 | -0.67 | [-1.10 ; -0.24] | 4924 | 120 (37) |
| majorite_absolue | Libertés publiques | -0.59 | n.e. |  | 1698 | 120 (12) |
| majorite_absolue | Sociétal | +0.21 | n.e. |  | 335 | 120 (0) |
| majorite_relative | Économie | -0.66 | n.e. |  | 1420 | 29 (10) |
| majorite_relative | Libertés publiques | -0.97 | n.e. |  | 346 | 29 (1) |
| majorite_relative | Sociétal | +0.43 | n.e. |  | 79 | 29 (0) |
| sans_assemblee | Économie | +0.47 | n.e. |  | 32 | 2 (0) |
| sans_assemblee | Libertés publiques | -0.68 | n.e. |  | 19 | 2 (0) |
| sans_majorite | Économie | -0.59 | n.e. |  | 1923 | 47 (4) |
| sans_majorite | Libertés publiques | -1.09 | n.e. |  | 457 | 47 (2) |
| sans_majorite | Sociétal | +0.38 | n.e. |  | 96 | 47 (0) |

## Par gouvernement

| période | dimension | indice LLM | indice corrigé | IC 95 % | articles | dont codés par l'humain (touchant la dimension) |
| --- | --- | --- | --- | --- | --- | --- |
| Philippe I | Économie | +0.00 | n.e. |  | 5 | 0 (0) |
| Philippe II | Économie | -0.52 | n.e. |  | 2565 | 66 (22) |
| Philippe II | Libertés publiques | -0.47 | n.e. |  | 941 | 66 (7) |
| Philippe II | Sociétal | +0.17 | n.e. |  | 139 | 66 (0) |
| Castex | Économie | -0.69 | n.e. |  | 2351 | 53 (15) |
| Castex | Libertés publiques | -0.74 | n.e. |  | 750 | 53 (5) |
| Castex | Sociétal | +0.24 | n.e. |  | 196 | 53 (0) |
| Borne | Économie | -0.63 | n.e. |  | 1286 | 26 (8) |
| Borne | Libertés publiques | -1.04 | n.e. |  | 224 | 26 (0) |
| Borne | Sociétal | +0.82 | n.e. |  | 56 | 26 (0) |
| Attal | Économie | -0.68 | n.e. |  | 177 | 7 (2) |
| Attal | Libertés publiques | -0.90 | n.e. |  | 153 | 7 (2) |
| Attal | Sociétal | -0.52 | n.e. |  | 23 | 7 (0) |
| Barnier | Économie | -0.82 | n.e. |  | 60 | 1 (0) |
| Barnier | Libertés publiques | -1.62 | n.e. |  | 8 | 1 (0) |
| Barnier | Sociétal | +0.87 | n.e. |  | 15 | 1 (0) |
| Bayrou | Économie | -0.64 | n.e. |  | 481 | 11 (2) |
| Bayrou | Libertés publiques | -1.27 | n.e. |  | 190 | 11 (1) |
| Bayrou | Sociétal | -0.31 | n.e. |  | 16 | 11 (0) |
| Lecornu II | Économie | -0.56 | n.e. |  | 1379 | 34 (2) |
| Lecornu II | Libertés publiques | -0.91 | n.e. |  | 254 | 34 (0) |
| Lecornu II | Sociétal | +0.43 | n.e. |  | 65 | 34 (0) |

