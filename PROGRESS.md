# PROGRESS — Note de passation entre sessions

## Dernière session : 03 — Collecteurs Sénat et Journal officiel (2026-12-08)

## Fait
- Sénat (`senat.py`, `senat_parse.py`, `pgdump.py`, `akn.py`) : Dosleg, Ameli (dumps PostgreSQL lus sans serveur) et textes Akoma Ntoso par article depuis déc. 2019. Échantillon 2026-03.
- JORF et LEGI (`jorf.py`, `jorf_parse.py`) : archives ouvertes DILA (D-008, D-009) ; textes, articles ordonnés, versions avant/après des articles modifiés. Échantillon 2026-11.
- Collecte complète téléchargée et convertie dans `data/interim/` : Sénat 82 tables + 5 002 textes AKN ; JORF 37 346 textes, 160 340 articles ; LEGI 222 467 liens, 283 780 versions. Durées : téléchargements 51 min (DILA) et 1 h 29 (Sénat), conversions 84 s (Sénat) et 2 h 27 (JORF + LEGI).
- DECISIONS D-007 à D-010 (D-010 : durées, anomalies des sources, auteur « Gouvernement » = `nomentid 5` dans Ameli) ; 73 tests.

## En suspens
- Projets de loi initiaux (couche 1) : pas de source par article avant déc. 2019 ni pour ceux déposés à l'AN.
- Normalisation : décrets réglementaires / individuels, rattachement JORF ↔ dossiers AN/Sénat (NOR), dates aberrantes (AKN, dates d'effet LEGI), 2 fichiers AKN tronqués à la source.

## Prochaine session
Session 04 — Normalisation de la table des dispositions (`sessions/session_04.md`), après fusion de la PR de la session 03.
