# Bilan libéral des présidences Macron

Projet de thèse (science politique, Université Laval). Question : les politiques adoptées
en France depuis le 14 mai 2017 vont-elles dans un sens libéral ou non libéral, sur trois
dimensions (économique, libertés publiques, sociétale) ?

Chaque disposition (article de loi, d'ordonnance ou de décret, amendement) est codée par
l'API Claude à partir d'un codebook (`codebook/`), puis validée par un codeur humain unique.

## Structure

| Dossier | Contenu |
| --- | --- |
| `codebook/` | Codebook de référence |
| `config.yaml` | Paramètres centralisés (période, budget, gouvernements…) |
| `src/` | Code : `collect`, `normalize`, `coding`, `validation`, `analysis` |
| `data/` | `raw`, `sample`, `interim` (non versionnés), `processed` |
| `validation/` | Fichiers de validation humaine et d'arbitrage |
| `analysis/`, `article/`, `site/` | Analyses, article (Quarto), site public (GitHub Pages) |
| `docs/`, `sessions/` | Documentation et plan de travail |
| `tests/` | Tests automatisés |

## Reproduire

Prérequis : Python 3.12 et [uv](https://docs.astral.sh/uv/).

```bash
uv sync --locked          # environnement figé (uv.lock)
cp .env.example .env      # puis renseigner ANTHROPIC_API_KEY
uv run pytest             # tests
uv run ruff check .       # style
```

Les données brutes ne sont pas versionnées ; les jeux traités et les réponses du LLM sont
attachés aux releases GitHub.

Les choix méthodologiques sont consignés dans `DECISIONS.md`.

## Licence

Code : MIT (`LICENSE`). Codebook, données dérivées et textes : CC BY 4.0 (`LICENSE-DATA.md`).
