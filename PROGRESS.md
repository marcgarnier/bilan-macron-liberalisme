# PROGRESS — Note de passation entre sessions

## Dernière session : 04 bis — Comptes rendus de séance XVe et avis du gouvernement (2026-12-08)

## Fait
- Comptes rendus XVe : serveur AN toujours coupé ; copie Internet Archive vérifiée identique à l'officielle (taille, ETag, SHA-1, 12,6 Mo officiels identiques) et enregistrée (D-013).
- `avis_cr.py` : ancien format XVe (`adt` sur les interventions) ; formules de vote à listes et « amendements identiques nos » lues ; tests ajoutés.
- Avis AN XVe : 84 563 amendements discutés, avis net 82,4 % ; table reconstruite (couche 2 = 190 174 ; 40 806 avis AN XVe).
- Session 04 : `dispositions.parquet` (770 222 lignes) ; Sénat via Ameli (D-011, D-012).

## En suspens (à trancher par le chercheur)
- Taux de tirage de la couche 3 ; exclusion `publication_traite` à confirmer.
- Passe LLM sur les avis indéterminés ou mixtes (18 315 amendements XVe-XVIIe) : à réestimer avant tout envoi.
- Amendements retenus au 49.3 non identifiés ; projets initiaux déposés à l'AN absents ; auteurs AN en identifiants PA….

## Prochaine session
Session 05 (`sessions/`), après fusion des PR de la session 04 et de la 04 bis.
