# Session 06 — Codebook opérationnel, script de codage et pilote

Modèle conseillé : Opus · Coût API : moins de 1 $ · Branche : `session-06/codage-pilote`

## À lire

`CLAUDE.md`, `PROGRESS.md`, sections 5 à 11 et 13 du codebook. Pas les sections
théoriques (2 et 3) ni les références.

## Tâches

1. Convertis le codebook en `codebook/codebook.yaml`, version opérationnelle pour le LLM :
   définitions, tableaux d'indicateurs, pièges, exemples d'ancrage, règles de décision,
   échelles, codage par défaut des domaines contestés, format de sortie. Sans justification
   théorique. Mesure sa taille exacte en tokens. Liste les ambiguïtés rencontrées et
   pose-moi les questions avant de trancher.
2. `src/coding/code_batch.py` :
   - Message Batches API, codebook en prompt système mis en cache ;
   - sortie JSON conforme à la section 13 du codebook, validée par un schéma (extrait cité
     et justification d'abord) ; réessai automatique pour les réponses invalides ;
   - enregistrement en JSONL avec l'identifiant exact du modèle, la version du codebook et
     la date ;
   - estimation du coût avant tout envoi ; arrêt et demande de confirmation au-delà de
     `budget.seuil_lot_usd`.
3. Pilote : 50 dispositions tirées au hasard (graine enregistrée), en excluant les exemples
   d'ancrage du codebook. Ces 50 textes seront exclus de tous les échantillons de
   validation.
4. Annonce-moi le coût estimé et attends mon accord avant l'envoi.
5. Rapport du pilote : taux de réponses valides, répartition des codes, durée et coût
   réels, et trois réponses commentées pour vérifier que le modèle cite bien le texte.

## Fin de session

Tests verts, PR ouverte, `PROGRESS.md` mis à jour, rappel de `/clear`.
