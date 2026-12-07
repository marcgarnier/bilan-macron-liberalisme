# Session 01 — Mise en place du dépôt

Modèle conseillé : Sonnet · Coût API : 0 · Branche : aucune (commit initial sur `main`)

## À lire

`CLAUDE.md` et `PROGRESS.md`. Rien d'autre, et surtout pas le codebook.

## Tâches

1. Vérifie `gh auth status`. Si je ne suis pas authentifié, arrête-toi et demande-moi de
   lancer `gh auth login`.
2. Initialise Git dans ce dossier et crée le dépôt privé :
   `gh repo create marcgarnier/bilan-macron-liberalisme --private --source=. --remote=origin`.
3. Crée la structure de dossiers décrite à la fin de `CLAUDE.md`, avec un `.gitkeep` dans
   les dossiers vides.
4. Ajoute :
   - `.gitignore` : `data/raw/`, `data/interim/`, `data/sample/`, `.env`, `logs/`,
     `_archives/`, caches Python, fichiers temporaires d'Excel (`~$*.xlsx`) ;
   - `.env.example` (sans valeur réelle) ;
   - `config.yaml` avec au moins `budget.seuil_lot_usd: 25` et les dates de début et de
     fin de chaque gouvernement et de chaque régime majoritaire (laisse-les vides si tu
     n'es pas sûr : je les compléterai) ;
   - environnement Python reproductible (dépendances figées), `pytest` avec un test
     factice ;
   - `README.md` court (objectif, structure, comment reproduire), `DECISIONS.md` vide
     avec un modèle d'entrée, `CITATION.cff` ;
   - une GitHub Action qui lance les tests et une vérification de style à chaque PR.
5. Propose-moi une licence (par exemple MIT pour le code, CC BY 4.0 pour les données
   dérivées) et attends ma réponse avant de l'ajouter.
6. Fais le commit initial et pousse-le sur `main`.
7. Crée les jalons « Phase 1 » à « Phase 4 », et une issue par session 02 à 08 dans le
   jalon « Phase 1 », avec pour description le titre et l'objectif du fichier de session
   (pas son contenu complet).

## Fin de session

Dépôt visible sur GitHub, Action verte, issues créées. Mets à jour `PROGRESS.md`, committe,
pousse, puis rappelle-moi de taper `/clear`.
