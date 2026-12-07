# Session 07 — Outils de validation humaine

Modèle conseillé : Opus · Coût API : 0 · Branche : `session-07/outils-validation`

## À lire

`CLAUDE.md`, `PROGRESS.md`, sections 5 et 12 du codebook.

## Contexte

Je suis le seul codeur humain. Je code directement dans des fichiers Excel que tu génères,
puis je te les rends pour que tu vérifies et calcules la validation. Dans cette session, tu
construis et testes les outils sur des **données factices** uniquement : aucun code réel du
LLM ne doit apparaître.

## Tâches

A. `src/validation/export_validation.py` génère `validation/mise_au_point.xlsx` (150 items)
   et `validation/test.xlsx` (400 items).
   - Échantillon stratifié (type de texte, période, initiative, dimension prédite), graine
     enregistrée, ordre aléatoire ; exclus les textes du pilote et les exemples d'ancrage.
   - Aucune réponse du LLM dans le fichier, même dans des colonnes masquées.
   - Date, auteur, législature et gouvernement masqués ; correspondance id → métadonnées
     dans un fichier séparé.
   - Feuille « Codage » : id, type de texte, texte, contexte (article visé pour un
     amendement), puis mes colonnes : pertinent ; direction (−1, 0, +1, NC) et intensité
     (0 à 3) pour chacune des trois dimensions ; saillance (1 à 3) ; confiance (1 à 3) ;
     commentaire.
   - Listes déroulantes sur toutes mes colonnes ; colonnes de texte verrouillées ; retour à
     la ligne, volets figés, largeurs lisibles.
   - Feuilles « Règles » (résumé du codebook) et « Mode d'emploi ».
   - Empreinte (hash) de chaque texte pour vérifier au retour que rien n'a changé.
B. `src/validation/score_validation.py` lit le fichier que je rends et :
   - vérifie l'intégrité (ids, empreintes, valeurs autorisées, cellules vides) et me liste
     les problèmes avant tout calcul ;
   - calcule l'alpha de Krippendorff (nominal ou ordinal selon la variable), le kappa
     pondéré, les matrices de confusion, la précision et le rappel par catégorie, en
     séparant erreurs graves (+1 contre −1) et mineures ;
   - cherche les biais systématiques par gouvernement, période, dimension, thème et type de
     texte, avec intervalles de confiance par bootstrap ;
   - produit un rapport (Markdown et graphiques) et `validation/arbitrage.xlsx` des
     désaccords, où je vois la réponse et la justification du LLM et saisis un code
     arbitré. Mes codes d'origine restent intacts et seuls servent aux métriques.
C. `validation/retest.xlsx` : 60 items du test, réordonnés, à recoder au moins deux
   semaines plus tard ; calcul de mon alpha intra-codeur.
D. Export d'audit de production au même format : 2 à 3 % des items codés, plus ceux où deux
   passages du modèle divergent.
E. Prépare la correction des estimations par design-based supervised learning (Egami et
   al., 2023) : fonction et test sur données simulées.

Teste chaque outil de bout en bout sur des données factices, y compris un fichier Excel
« rendu » avec des erreurs volontaires (cellule vide, valeur interdite, texte modifié).

## Fin de session

Tests verts, PR ouverte, `PROGRESS.md` mis à jour, rappel de `/clear`.
