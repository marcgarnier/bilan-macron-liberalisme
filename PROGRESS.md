# PROGRESS — Note de passation entre sessions

## Dernière session : 06 — Codebook opérationnel, codage par lots, pilote (2026-12-09)

## Fait
- `codebook/codebook.yaml` (v0, 7 769 jetons rendu en système), `src/coding/{codebook,code_batch,pilote,rapport_pilote}.py`, D-019 ; 148 tests.
- Pilote : 50 dispositions de la couche 1 (graine 20261208, `validation/pilote_ids.json`), Haiku 5.5 seul : 49 valides (35 au premier essai), coût réel 0,013 $, 3,2 min ; rapport : `docs/rapport_pilote.md`.

## En suspens (à trancher par le chercheur)
- 12 questions du codebook (`docs/ambiguites_codebook.md`, en tête du rapport) et choix D-019 provisoires ; Sonnet 5.5 non testé ; confiance 3 jamais utilisée, 13 motifs « autre ».
- La PR embarque les commits de la PR #13 (session 05), non fusionnée.

## Prochaine session
Session 07 (outils de validation humaine), après réponses aux questions et fusion des PR.
