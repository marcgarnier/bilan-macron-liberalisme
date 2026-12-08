# PROGRESS — Note de passation entre sessions

## Dernière session : 03 — Collecteurs Sénat et Journal officiel (2026-12-08)

## Fait
- Sénat (`senat.py`, `senat_parse.py`, `pgdump.py`, `akn.py`) : Dosleg et Ameli (dumps PostgreSQL lus sans serveur, 82 tables Parquet, conversion complète en 43 s) ; textes Akoma Ntoso par article depuis déc. 2019 (avec NOR). Échantillon 2026-03.
- JORF et LEGI (`jorf.py`, `jorf_parse.py`) : archives ouvertes DILA (sans compte PISTE, D-008) ; textes, articles ordonnés, versions avant/après des articles modifiés. Échantillon 2026-11 (archives quotidiennes) : 187 textes, 721 articles, 578 liens de modification.
- DECISIONS D-007 (Sénat, licence) et D-008 (DILA plutôt que PISTE, licence, méthode avant/après) ; 73 tests.

## En suspens
- **À valider par le chercheur** : archives DILA à la place de l'API PISTE (D-008).
- Téléchargements complets à lancer (commandes dans la PR) ; JORF/LEGI complets jamais parsés : durée à mesurer.
- Projets de loi initiaux (couche 1) : pas de source par article avant déc. 2019 ni pour ceux déposés à l'AN.
- Tri des décrets réglementaires / individuels et rattachement JORF ↔ dossiers AN/Sénat (NOR) : normalisation.

## Prochaine session
Session 04 — Normalisation de la table des dispositions (`sessions/session_04.md`), après fusion de la PR de la session 03 et les téléchargements complets.
