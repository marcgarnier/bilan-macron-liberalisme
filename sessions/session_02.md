# Session 02 — Collecteur Assemblée nationale

Modèle conseillé : Sonnet · Coût API : 0 · Branche : `session-02/collecte-an`

## À lire

`CLAUDE.md`, `PROGRESS.md`, et la section 4 du codebook seulement.

## Objectif

Collecter les données ouvertes de l'Assemblée nationale pour les XVe, XVIe et XVIIe
législatures : dossiers législatifs, textes, amendements, scrutins.

## Tâches

1. Identifie les jeux de données ouverts pertinents (dossiers législatifs, amendements,
   scrutins, comptes rendus de séance) et leur licence ; consigne-les dans `DECISIONS.md`.
2. Écris `src/collect/an.py` : téléchargement idempotent (ne retélécharge pas un fichier
   déjà présent et inchangé), journal des dates de téléchargement dans `logs/`.
3. Travaille d'abord sur un échantillon : un mois de données copié dans `data/sample/an/`.
4. Écris les parseurs vers `data/interim/` (Parquet) : dossiers, textes, amendements (avec
   auteur, sort, article visé, avis du gouvernement s'il existe), scrutins.
5. Vérifie si l'avis du gouvernement sur les amendements figure dans les données
   structurées. Note la réponse dans `DECISIONS.md`, sans rien implémenter d'autre.
6. Tests sur des extraits fixes de l'échantillon.
7. Donne-moi la commande exacte pour lancer moi-même le téléchargement complet, avec une
   estimation du volume et de la durée.

## Fin de session

Tests verts, PR ouverte et liée à l'issue, `PROGRESS.md` mis à jour. Rappelle-moi de
lancer le téléchargement complet puis de taper `/clear`.
