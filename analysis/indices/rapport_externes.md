# Comparaison aux indices externes

Calculé par `src/analysis/externes.py` (DECISIONS D-047). Notre indice mesure le sens des changements adoptés dans l'année ; il se compare à la **variation** annuelle des indices externes, orientée pour que « plus libéral » soit positif.

| année | économie (nous) | EPL OCDE | variation EPL (libérale +) | libertés publiques (nous) | V-Dem libertés civiles | variation V-Dem |
| --- | --- | --- | --- | --- | --- | --- |
| 2017 | -0.48 | 2.85 | +0.02 | -0.91 | 0.950 | +0.001 |
| 2018 | -0.53 | 2.68 | +0.18 | -0.55 | 0.946 | -0.004 |
| 2019 | -0.44 | 2.68 | +0.00 | -0.25 | 0.942 | -0.004 |
| 2020 | -0.69 | 2.68 | +0.00 | -0.67 | 0.917 | -0.025 |
| 2021 | -0.71 | 2.68 | +0.00 | -0.86 | 0.916 | -0.001 |
| 2022 | -0.68 | 2.68 | +0.00 | -0.58 | 0.920 | +0.004 |
| 2023 | -0.59 | 2.68 | +0.00 | -1.13 | 0.916 | -0.004 |
| 2024 | -0.71 | 2.68 | +0.00 | -0.93 | 0.915 | -0.001 |
| 2025 | -0.60 | 2.68 | +0.00 | -1.13 | 0.917 | +0.002 |
| 2026 | -0.56 |  |  | -1.01 |  |  |

- Corrélation économie / variation EPL : +0.32 (9 années).
- Corrélation libertés publiques / variation V-Dem : -0.21 (9 années).
- PMR OCDE (marchés de produits) : 1.26 en 2018, 1.23 en 2023 (baisse = plus libéral) ; notre indice économique moyen 2018–2023 : -0.61.

## Cas témoin : ordonnances « travail » de 2017

Seule baisse de l'EPL française sur la période. Codes économiques du LLM :

| texte | articles | touchés | +1 | −1 | indice |
| --- | --- | --- | --- | --- | --- |
| LOI n° 2018-217 | 19 | 12 | 5 | 5 | +0.25 |
| Ordonnance n° 2017-1385 | 17 | 8 | 4 | 3 | +0.38 |
| Ordonnance n° 2017-1386 | 13 | 4 | 0 | 3 | -1.50 |
| Ordonnance n° 2017-1387 | 41 | 28 | 14 | 12 | +0.18 |
| Ordonnance n° 2017-1388 | 6 | 4 | 0 | 3 | -1.00 |
| Ordonnance n° 2017-1389 | 7 | 3 | 0 | 2 | -1.33 |
| ensemble | 103 | 59 | 23 | 28 | -0.05 |

Limites : peu d'années ; les indices externes ne couvrent qu'une partie de chaque dimension (licenciement, marchés de produits, libertés civiles) et changent rarement ; nos indices portent sur tous les articles adoptés. La comparaison vérifie la cohérence des tendances, pas la mesure.
