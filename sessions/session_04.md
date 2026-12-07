# Session 04 — Normalisation de la table des dispositions

Modèle conseillé : Opus (choix de conception) · Coût API : 0 · Branche : `session-04/normalisation`

## À lire

`CLAUDE.md`, `PROGRESS.md`, sections 4 et 9 du codebook.

## Objectif

Produire `data/processed/dispositions.parquet` : une ligne par disposition à coder.

## Tâches

1. Schéma : id, source, date, législature, gouvernement, régime majoritaire, type de texte,
   version (initiale ou finale), auteur, initiative (gouvernement ou parlementaire), sort,
   avis du gouvernement, recours au 49.3, couche du corpus (1, 2 ou 3), texte, article visé
   (amendements), lien. Gouvernements et régimes d'après `config.yaml`.
2. Relie chaque projet de loi initial à son texte promulgué.
3. Applique les exclusions de la section 4 du codebook et marque leur motif plutôt que de
   supprimer les lignes.
4. Dédoublonne les amendements identiques en conservant la liste de tous leurs auteurs.
5. Si l'avis du gouvernement n'est pas dans les données structurées (voir `DECISIONS.md`),
   propose une méthode d'extraction depuis les comptes rendus et teste-la sur l'échantillon
   seulement. Si elle demande un appel au LLM, estime le coût et attends mon accord.
6. Tests, puis un résumé de 20 lignes au plus : nombre de dispositions par couche, par type
   et par gouvernement, et nombre d'exclusions par motif.

## Fin de session

Tests verts, PR ouverte, `PROGRESS.md` mis à jour, rappel de `/clear`.
