# CLAUDE.md — Bilan libéral des présidences Macron

Ce fichier est relu au début de chaque session. Il est volontairement court : les détails
sont dans `codebook/`, `docs/` et `sessions/`. Ne lis ces fichiers que lorsque la session
en cours le demande.

## Projet

Doctorat en science politique (Université Laval), thèse sur l'IA. Question : les politiques
adoptées en France depuis le 14 mai 2017 vont-elles dans un sens libéral ou non libéral, sur
trois dimensions (économique, libertés publiques, sociétale) ? Chaque disposition est codée
par l'API Claude à partir d'un codebook ; le codage est validé par un codeur humain unique
(moi).

Référence : `codebook/codebook_v0.md`. Ne modifie jamais ses règles sans mon accord
explicite. Lis-le section par section, jamais en entier sauf demande.

## Ton rôle

Ingénieur de données et de recherche : tu écris, testes et exécutes le code. Tu ne codes
JAMAIS toi-même les textes : le codage passe par l'API, en lots, depuis des scripts.

## Économie d'usage (prioritaire)

1. Une session = une tâche, décrite dans `sessions/`. Ne commence pas une autre tâche sans
   mon accord.
2. Ne lis jamais un fichier de données en entier (`data/`, JSON, XML, CSV, Parquet, Excel).
   Utilise `head`, des comptages, des échantillons et des résumés produits par script.
3. Envoie les journaux dans `logs/` ; n'affiche que des résumés de 20 lignes au plus.
4. Développe d'abord sur un échantillon (`data/sample/`) avant tout traitement complet.
5. Pour une tâche longue (téléchargement complet, lot de codage), donne-moi la commande à
   lancer moi-même au lieu de la surveiller.
6. N'explore pas tout le dépôt : ouvre seulement les fichiers nécessaires ; si tu ignores
   où se trouve quelque chose, demande.
7. Fin de session : tests verts, commit, pull request, mise à jour de `PROGRESS.md`
   (15 lignes au plus : fait, en suspens, prochaine session), puis rappelle-moi de taper
   `/clear`.

## Dépenses API

- La clé `ANTHROPIC_API_KEY` est dans `.env` : jamais versionnée, jamais affichée.
- Aucun envoi sans estimation préalable du coût. Au-delà de `budget.seuil_lot_usd` dans
  `config.yaml` (25 $ par défaut), le script s'arrête et demande ma confirmation.
- Ordre des tranches : pilote (50) → mise au point (150) → test (400) → lois et
  ordonnances année par année (ni décrets ni amendements codés : DECISIONS D-042, D-043).

## GitHub

Dépôt public `marcgarnier/bilan-macron-liberalisme`, géré avec `gh` (session déjà
authentifiée : ne me demande jamais de mot de passe ni de jeton).

- Une branche par session (`session-02/collecte-an`…), une pull request par branche. Tu ne
  fusionnes jamais dans `main` : je relis et je fusionne. Seul le commit initial de la
  session 01 va directement sur `main`.
- Un jalon par phase, une issue par session ; chaque PR référence son issue.
- Étiquettes : `codebook-v1.0` au gel du codebook, `data-v1`, `data-v2`… pour chaque jeu
  de données figé.
- GitHub Actions : tests et style à chaque PR ; site déployé sur GitHub Pages à chaque
  fusion dans `main`. La CI n'appelle jamais l'API Claude.
- Données brutes non versionnées. Jeux traités et réponses du LLM (JSONL) attachés aux
  releases. Archivage Zenodo à la publication.

## Corpus

- Cœur : projets de loi initiaux et textes finaux (lois, ordonnances), par article. Les
  décrets réglementaires sont collectés mais non codés (coût ; DECISIONS D-042).
- Amendements : collectés mais non codés, pas d'échantillon descriptif (DECISIONS D-043 ;
  ni couche « préférences révélées » ni avis du gouvernement : D-016).
- Exclusions : codebook, section 4.

## Validation humaine (principes non négociables)

- Codage à l'aveugle : fichiers Excel sans aucune réponse du LLM (même masquée), sans date,
  auteur, législature ni gouvernement.
- Ne m'affiche jamais les codes du LLM d'un échantillon de validation avant que je t'aie
  rendu mon fichier codé.
- Mes codes d'origine ne sont jamais modifiés ; l'arbitrage se fait dans un fichier séparé.
- Les textes du pilote et les exemples d'ancrage du codebook sont exclus des échantillons
  de validation.
- Validation à codeur unique : à signaler dans tout rapport et sur le site.

## Livrables finaux

Un article scientifique (`article/`, Quarto) et surtout un site HTML grand public (`site/`,
GitHub Pages). Aucun chiffre tapé à la main : tout est recalculé depuis les données.
Détails dans `docs/livrables.md`, à lire seulement pour les sessions qui les concernent.

## Règles générales

- Paramètres centralisés dans `config.yaml`.
- Tests pour les parseurs, l'export Excel, le calcul des scores et la construction du site.
- Chaque choix de nettoyage, de codage ou d'analyse est consigné dans `DECISIONS.md`.
- En cas de doute sur une règle du codebook : arrête-toi et demande-moi.

## Structure du dépôt

`codebook/` · `config.yaml` · `src/` (collect, normalize, coding, validation, analysis) ·
`data/` (raw, sample, interim, processed) · `validation/` · `analysis/` · `article/` ·
`site/` · `docs/` · `sessions/` · `tests/` · `logs/` · `PROGRESS.md` · `DECISIONS.md`
