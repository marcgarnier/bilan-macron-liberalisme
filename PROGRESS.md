# PROGRESS — Note de passation entre sessions

## Dernière session : 04 — Normalisation de la table des dispositions (2026-12-08)

## Fait
- `src/normalize/` : `dispositions.py` → `data/processed/dispositions.parquet` (770 222 lignes, 706 541 non exclues, 125 s) ; `exclusions.py` (motifs, jamais de suppression) ; `avis_cr.py` (avis du gouvernement tiré des comptes rendus AN, sans LLM, 29 s) ; DECISIONS D-011, D-012 ; 127 tests.
- Couches (non exclues) : 1 = 102 171 articles (JORF + 282 projets initiaux du Sénat, 275 reliés à leur loi) ; 2 = 188 195 amendements ; 3 = 416 175 (`alea` pour le tirage).
- Avis AN : 79 % des 45 825 amendements discutés (XVIe–XVIIe) classés ; Sénat via Ameli. Identiques fusionnés : 266 371.

## En suspens (à trancher par le chercheur)
- Taux de tirage de la couche 3 (`normalisation.couche3.taux`) ; exclusion `publication_traite` (décrets publiant un accord) à confirmer.
- Passe LLM sur les avis indéterminés (`avis_llm.py`, D-014) : test fait (0,53 $), Haiku ≈ Sonnet, corrigé humain à rendre : `validation/avis_gouvernement/avis_a_coder.xlsx` (100 interventions, D-015), puis lot complet (≈ 0,50 $).
- Pas d'avis AN pour la XVe (comptes rendus absents) ; amendements retenus au 49.3 non identifiés ; projets initiaux déposés à l'AN absents.
- Auteurs AN en identifiants PA… (référentiel AMO à brancher) ; formats de liens AN et Sénat à vérifier.

## Prochaine session
Session 05 (`sessions/`), après fusion de la PR de la session 04 et réponse aux points en suspens.
