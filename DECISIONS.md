# DECISIONS — Journal des choix de nettoyage, de codage et d'analyse

Une entrée par décision, la plus récente en haut. Ne jamais réécrire une entrée : en
ajouter une nouvelle qui la remplace et y renvoyer.

## Modèle d'entrée

```markdown
## AAAA-MM-JJ — Titre court (D-NNN)

- **Session** : NN
- **Contexte** : problème rencontré.
- **Options envisagées** : A, B, C.
- **Décision** : option retenue.
- **Justification** : pourquoi.
- **Conséquences** : fichiers, scripts ou résultats touchés.
- **Remplace** : D-NNN (le cas échéant).
```

## Décisions

## 2026-12-07 — Mise en place du dépôt (D-001)

- **Session** : 01
- **Contexte** : conventions initiales du dépôt.
- **Décision** : (1) environnement figé avec `uv` (`pyproject.toml` + `uv.lock`, Python
  3.12) ; style vérifié par `ruff`. (2) `data/raw`, `data/interim`, `data/sample` et `logs`
  ignorés par Git, sauf leur `.gitkeep`. (3) Dans `config.yaml`, un gouvernement court de
  la nomination de son Premier ministre à celle du suivant (affaires courantes comprises) ;
  dates saisies de mémoire, à vérifier sur Légifrance. (4) Licences : MIT pour le code,
  CC BY 4.0 pour le codebook, les données dérivées et les textes.
- **Justification** : reproductibilité, données brutes non versionnées (CLAUDE.md),
  choix de licence validé par le chercheur.
- **Conséquences** : la CI installe l'environnement avec `uv sync --locked`.
