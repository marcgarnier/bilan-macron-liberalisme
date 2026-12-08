# DECISIONS — Journal des choix de nettoyage, de codage et d'analyse

Une entrée par décision, la plus récente en haut. Ne jamais réécrire une entrée : en
ajouter une nouvelle qui la remplace et y renvoyer.

## Modèle d'entrée

```markdown
## AAAA-MM-JJ — Titre court (D-NNN)

- **Session** : NN
- **Contexte** : problème rencontré.
- **Options envisagées** : A, B, C.
- **Décision** : option retenue.
- **Justification** : pourquoi.
- **Conséquences** : fichiers, scripts ou résultats touchés.
- **Remplace** : D-NNN (le cas échéant).
```

## Décisions

## 2026-12-07 — Amendements XVe et XVIe pris sur le miroir Tricoteuses (D-006)

- **Session** : 02
- **Contexte** : le serveur de l'AN coupe les archives d'amendements XVe (649 Mo) et
  XVIe (363 Mo) après quelques Mo, par script comme par navigateur (D-005). Le chercheur a
  récupéré les archives « opendata » du projet Tricoteuses, qui republie les données
  ouvertes de l'AN (`Amendements_XV_opendata.zip`, `Amendements_XVI_opendata.zip`,
  téléchargées le 2026-12-07).
- **Vérifications** :
  - XVIIe (archive officielle du jour en référence) : 156 618 amendements communs,
    aucun manquant ; sur 5 000 tirés au hasard, 4 986 identiques au champ près, les 14
    autres modifiés par l'AN entre les deux instantanés (`chronotag`, date de
    publication). 6 amendements en plus dans le miroir, déposés entre-temps.
  - XVe et XVIe : les 1 428 et 1 619 amendements lisibles au début des archives
    officielles sont strictement identiques dans le miroir.
  - Seules différences de forme : l'enveloppe JSON `{"amendement": …}` est retirée et
    l'arborescence ne contient pas le niveau « dossier ».
- **Décision** : importer les archives XVe et XVIe du miroir (`importer-miroir`), avec
  leur provenance au manifeste ; le parseur lit les deux formats et retrouve le dossier
  par le texte amendé (`textes.dossier_ref`). La XVIIe reste officielle. Les entrées du
  miroir n'ont pas de date de version : `telecharger` retente l'archive officielle et la
  substitue au miroir dès qu'elle est servie entière.
- **Conséquences** : provenance à mentionner dans la documentation des données ; les
  amendements XV/XVI ne portent pas l'indicateur `incorrect_data` (arborescence
  différente). À remplacer par les archives officielles quand le serveur le permettra.
- **Complète** : D-005.

## 2026-12-07 — Téléchargement des grosses archives : reprise et essais (D-005)

- **Session** : 02
- **Contexte** : lors du premier téléchargement complet, le serveur a coupé la connexion
  au bout de 0,5 à 16 Mo sur toutes les grosses archives des XVe et XVIe (amendements,
  comptes rendus), à chaque essai. Les requêtes partielles (`Range`) au-delà de ~18 Mo
  renvoient une réponse vide. Le serveur indique « Not cacheable: too big ». Les petites
  archives et celles de la XVIIe (383 Mo, plus tôt dans la journée) sont passées.
- **Décision** : (1) le fichier `.part` d'une coupure est conservé et la suite est
  demandée par requête partielle avec `If-Range` (même version garantie) ; (2) si la
  plage revient vide, l'essai suivant relit le fichier entier en sautant les octets déjà
  reçus ; (3) un essai qui progresse ne compte pas dans la limite ; seuls les essais sans
  progrès sont limités (`essais: 12` dans `config.yaml`) et espacés (jusqu'à 2 min).
  L'intégrité est vérifiée à la fin (taille, CRC du ZIP).
- **Conséquences** : la commande de téléchargement peut être relancée à tout moment,
  elle reprend où elle s'est arrêtée. Le 2026-12-07, les archives XVe et XVIe
  d'amendements et de comptes rendus n'ont pas pu être récupérées (à retenter plus tard).
- **Complète** : D-003 (point 1).

## 2026-12-07 — Avis du gouvernement sur les amendements : absent des données structurées (D-004)

- **Session** : 02
- **Contexte** : tâche 5 de la session 02 ; la couche 2 du codebook (section 4) croise les
  amendements discutés en séance avec l'avis du gouvernement.
- **Constat** : les 156 618 amendements de la XVIIe (archive du 2026-12-07) ont été
  balayés : 178 champs distincts, aucun ne porte l'avis de la commission ou du
  gouvernement. Les seuls champs liés au gouvernement sont l'auteur (`typeAuteur =
  Gouvernement`, 1 574 amendements, `gouvernementRef`) et
  `accordGouvernementDepotHorsDelai`. Les extraits XVe et XVIe ont la même structure.
- **Où se trouve l'avis** : dans les comptes rendus de séance (`syceronbrut`, XML), en
  texte libre. Chaque paragraphe y porte des attributs `adt` (numéro d'amendement),
  `art`, `bibard` (numéro du texte), `id_acteur` de l'orateur et `code_grammaire` ; la
  réponse du ministre (« Défavorable », « Sagesse », « Avis favorable »…) suit la
  question du président. L'avis est donc récupérable par analyse des comptes rendus
  (règles textuelles, éventuellement contrôlées par LLM), mais pas comme une variable
  prête à l'emploi.
- **Décision** : rien d'implémenté dans cette session (consigne). Les comptes rendus sont
  téléchargés pour permettre ce travail plus tard. À arbitrer par le chercheur : méthode
  d'extraction de l'avis et session qui s'en charge.
- **Conséquences** : la table `amendements` n'a pas de colonne d'avis.

## 2026-12-07 — Collecteur AN : choix techniques et limites des données (D-003)

- **Session** : 02
- **Décision** :
  1. **Idempotence** : un fichier n'est retéléchargé que si le serveur annonce une date
     `Last-Modified` plus récente que celle du manifeste (`data/raw/an/manifeste.json`),
     ou si le fichier local n'a plus la taille enregistrée. Raison : le domaine répartit
     les requêtes entre deux serveurs non synchronisés (ETag différents, l'un en retard de
     2 h, observé le 2026-12-07) ; comparer les ETag ferait retélécharger sans cesse, et
     parfois remplacer un fichier par une version plus ancienne. Écriture via `.part`,
     contrôle de taille et d'intégrité ZIP, 4 essais avec attente croissante (503 et
     coupures observés).
  2. **Doublons entre législatures** : le fichier « dossiers » d'une législature contient
     aussi des dossiers et documents d'autres législatures. On garde, pour chaque `uid`,
     la version du fichier le plus récent (colonne `fichier_legislature`).
  3. **Amendements mal rattachés** : l'AN range certains amendements dans
     `json/incorrect_data/` ; ils sont conservés avec `rattachement_incorrect = true` et
     `dossier_ref` vide (1,2 % de l'échantillon de mars 2026).
  4. **Aucun filtrage** par période ou par type à ce stade : tout est gardé, le
     périmètre (codebook, section 4) s'applique à la normalisation (session 04).
  5. **Échantillon de développement** : mars 2026, XVIIe (4 108 amendements, 129
     scrutins, 116 dossiers, 576 documents, 13 comptes rendus).
- **Limites constatées** :
  - Les documents (`textes`) sont des **métadonnées** : l'archive ne contient pas le
    texte des articles des projets ou propositions de loi. Le texte par article viendra
    d'une autre source (Légifrance, session 03, ou pages HTML de l'AN).
  - Dans l'échantillon, 85 % des amendements n'ont ni sort ni date de sort huit mois
    après leur dépôt (états « À discuter » ou « En traitement », surtout en séance) : à
    vérifier sur l'ensemble avant toute analyse fondée sur le sort.
  - Entre le 14 mai et le 27 juin 2017, l'AN de la XIVe législature ne siège plus et
    celle de la XVe n'est pas encore installée : aucune donnée AN pertinente n'est
    attendue ; la XIVe n'est pas collectée.
- **Conséquences** : `src/collect/an.py`, `src/collect/an_parse.py`, `config.yaml`
  (section `collecte.an`).

## 2026-12-07 — Sources de l'Assemblée nationale et licence (D-002)

- **Session** : 02
- **Contexte** : collecter dossiers législatifs, textes, amendements et scrutins des XVe,
  XVIe et XVIIe législatures.
- **Sources retenues** (portail `data.assemblee-nationale.fr`, archives ZIP de fichiers
  JSON, un fichier par objet ; chemins dans `config.yaml`) :

  | Jeu | Contenu | Taille (XV / XVI / XVII) |
  | --- | --- | --- |
  | Dossiers législatifs | dossiers (actes, promulgation, NOR) et documents (métadonnées des textes) | 15 / 9 / 12 Mo |
  | Amendements | auteur, cosignataires, article visé, dispositif, exposé, état et sort | 649 / 363 / 383 Mo |
  | Scrutins | scrutins publics, décompte global et par groupe, votes nominatifs | 9 / 10 / 32 Mo |
  | Comptes rendus de séance (Syceron, XML) | débats en séance, paragraphes rattachés aux amendements | 149 / 58 / 65 Mo |
  | Acteurs et organes (historique, AMO30) | identifiants des députés, groupes, gouvernements | 14 Mo (une seule archive) |

  Total : environ 1,8 Go compressé. Les archives des XVe et XVIe sont figées (juin 2022,
  juin 2024) ; celles de la XVIIe sont mises à jour chaque jour.
- **Licence** : Licence Ouverte / Open Licence (Etalab), indiquée sur le portail ;
  réutilisation libre avec mention de la source (« Assemblée nationale ») et de la date
  de mise à jour. Version exacte à reporter dans la documentation des données.
- **Décision** : collecter ces cinq jeux ; seuls les quatre premiers sont parsés pour
  l'instant (dossiers, textes, amendements, scrutins) ; comptes rendus et acteurs sont
  conservés bruts pour les sessions suivantes.
- **Conséquences** : extraits fixes de ces fichiers versionnés dans `tests/fixtures/an/`
  (licence compatible avec la redistribution).

## 2026-12-07 — Mise en place du dépôt (D-001)

- **Session** : 01
- **Contexte** : conventions initiales du dépôt.
- **Décision** : (1) environnement figé avec `uv` (`pyproject.toml` + `uv.lock`, Python
  3.12) ; style vérifié par `ruff`. (2) `data/raw`, `data/interim`, `data/sample` et `logs`
  ignorés par Git, sauf leur `.gitkeep`. (3) Dans `config.yaml`, un gouvernement court de
  la nomination de son Premier ministre à celle du suivant (affaires courantes comprises) ;
  dates saisies de mémoire, à vérifier sur Légifrance. (4) Licences : MIT pour le code,
  CC BY 4.0 pour le codebook, les données dérivées et les textes.
- **Justification** : reproductibilité, données brutes non versionnées (CLAUDE.md),
  choix de licence validé par le chercheur.
- **Conséquences** : la CI installe l'environnement avec `uv sync --locked`.
