# Plan de travail en sessions

## Comment lancer une session

1. Ouvre un terminal dans le dossier du projet et lance `claude`.
2. Choisis le modèle conseillé en tête du fichier de session (commande `/model`).
3. Tape simplement : `Exécute sessions/session_0N.md`.
4. À la fin, relis la pull request sur GitHub, fusionne-la si elle te convient, puis tape
   `/clear` avant la session suivante.
5. Vérifie ta consommation avec `/usage` quand tu veux.

Une session ne dépasse pas une tâche. Si elle déborde, demande à Claude Code de s'arrêter,
de mettre à jour `PROGRESS.md` et de committer : la suite se fera dans une nouvelle session.

## Plan d'ensemble

| Session | Phase | Objectif | Qui travaille | Coût API |
| --- | --- | --- | --- | --- |
| 01 | 1 | Mise en place du dépôt GitHub | Claude Code | 0 |
| 02 | 1 | Collecteur Assemblée nationale | Claude Code, puis toi (téléchargement complet) | 0 |
| 03 | 1 | Collecteurs Sénat et Journal officiel | Claude Code, puis toi | 0 |
| 04 | 1 | Normalisation de la table des dispositions | Claude Code | 0 |
| 05 | 1 | Saillance objective, statistiques, estimation des coûts | Claude Code | ≈ 0 |
| 06 | 1 | Codebook opérationnel, script de codage, pilote de 50 textes | Claude Code | < 1 $ |
| 07 | 1 | Outils de validation (Excel, scores, retest, audit) | Claude Code | 0 |
| 08 | 1 | Squelettes du site et de l'article | Claude Code | 0 |
| 09 | 2 | Échantillon de mise au point (150) : codage LLM masqué + Excel | Claude Code, puis toi (codage) | < 2 $ |
| 10 | 2 | Scores, corrections du codebook (boucle jusqu'aux seuils) | Claude Code + toi | < 2 $ par tour |
| 11 | 2 | Gel du codebook v1.0, échantillon de test (400) | Claude Code, puis toi (codage) | < 5 $ |
| 12 | 2 | Scores du test, fichier d'arbitrage | Claude Code, puis toi | 0 |
| 13 | 2 | Retest (60 textes, deux semaines plus tard) | Toi, puis Claude Code | 0 |
| 14 | 3 | Codage des lois et ordonnances, année par année | Toi (commandes), Claude Code (contrôles) | selon estimation |
| 15 | 3 | ~~Codage des décrets~~ : abandonné (D-042) | — | 0 |
| 16 | 3 | Codage de l'échantillon d'amendements (description) | Idem | selon estimation |
| 17 | 3 | Audit de production (2 à 3 %) | Claude Code, puis toi | 0 |
| 18 | 3 | Indices par dimension et analyses de robustesse | Claude Code | 0 |
| 19 | 3 | Correction DSL et validation externe (OCDE, V-Dem) | Claude Code | 0 |
| 20 | 4 | Article : figures, tableaux, manuscrit | Claude Code + toi | 0 |
| 21–25 | 4 | Site : une ou deux pages par session | Claude Code | 0 |

Les prompts des sessions 09 et suivantes seront rédigés au moment venu, à partir des
résultats des sessions précédentes.
