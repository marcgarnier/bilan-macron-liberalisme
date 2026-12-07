# Session 03 — Collecteurs Sénat et Journal officiel

Modèle conseillé : Sonnet · Coût API : 0 · Branche : `session-03/collecte-senat-jorf`

## À lire

`CLAUDE.md`, `PROGRESS.md`, et la section 4 du codebook seulement.

## Avant de commencer

L'API PISTE de la DILA (Légifrance) demande un compte et des identifiants. Si
`PISTE_CLIENT_ID` et `PISTE_CLIENT_SECRET` ne sont pas dans `.env`, arrête-toi et
explique-moi comment les obtenir : c'est moi qui crée le compte.

## Tâches

1. `src/collect/senat.py` : textes et amendements du Sénat, même méthode que la session 02
   (idempotence, journal, échantillon d'abord).
2. `src/collect/jorf.py` : lois, ordonnances et décrets publiés au Journal officiel depuis
   le 14 mai 2017, avec le texte de chaque article et, quand c'est possible, la version du
   droit modifié avant et après.
3. Échantillon d'un mois dans `data/sample/`, parseurs vers `data/interim/`, tests.
4. Licences des sources consignées dans `DECISIONS.md`.
5. Donne-moi les commandes de téléchargement complet, avec volume et durée estimés.

## Fin de session

Tests verts, PR ouverte et liée à l'issue, `PROGRESS.md` mis à jour, rappel de `/clear`.
