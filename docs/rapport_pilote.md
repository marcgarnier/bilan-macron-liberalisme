# Rapport du pilote (session 06, run « pilote »)

## Questions en attente de réponse du chercheur

Détail : `docs/ambiguites_codebook.md`. Aucune n'est tranchée dans `codebook/codebook.yaml`.

1. Amendement de suppression (règle 5) : joindre le texte de l'article visé, ou coder 0 / confiance 1 ?
2. Confiance : définir les niveaux 2 et 3 (proposition dans le document).
3. Instrument de Hood : valider ou remplacer les gloses proposées.
4. Sanitaire : quelle dimension quand libertés publiques et sociétal sont touchées ?
5. Disposition non pertinente : convention NC / 0, saillance et confiance 1 à 3, `instrument` vide.
6. Domaine contesté : priorité entre deux domaines ; définition de « autre ».
7. Extrait cité : toujours tiré du dispositif, jamais de l'exposé sommaire (règle 1) ?
8. Règle 9 : retrait de l'en-tête « Nature n° AAAA-NNN du JJ mois AAAA » des titres ; dates dans le corps.
9. Obligations pesant sur les entreprises : toute règle générale est −1 en économique.
10. Mineurs : rien sur la dimension libertés publiques.
11. Exemples d'ancrage : désigner les textes réels à écarter (`codage.pilote.exclure_ids`).
12. Pilote : codes montrés ici (section 12 du codebook compte le pilote dans la mise au point).

Choix d'ingénierie provisoires (D-019) : titres sans numéro ni date ; tirage à parts égales entre
lois, projets initiaux, ordonnances et décrets ; réflexion désactivée ; un seul réessai.

## Résultats — claude-haiku-5-5

- Dispositions : 50 ; réponses définitives valides : 49 (98%).
- Valides au premier essai : 35 (70%) ; réessais : 15.
- Extrait retrouvé tel quel dans le texte : 49 sur 49 (100%).
- Durée (envoi → fin du dernier lot) : 3.2 min ; lots : 2.
- Coût réel (Batch API) : 0.0134 $ ; estimation plafond 0.0309 $, centrale 0.0105 $.
- Jetons : entrée 76000, lecture de cache 497344, écriture de cache 7771, sortie 26583.
- Modèle(s) renvoyé(s) : claude-haiku-5-5 ; codebook v0.

Erreurs de validation observées :

- justification : plus de 50 mots (7)
- dimensions/economique : intensité 1 avec direction 0 (5)
- dimensions/economique/direction : '0' is not one of [-1, 0, 1, 'NC'] (2)
- aucun objet JSON dans la réponse (1)
- extrait_cite : vide (1)

### Répartition des codes

| pertinent | n |
| --- | ---: |
| False | 21 |
| True | 28 |

| motif | n |
| --- | ---: |
| (pertinent) | 28 |
| autre | 13 |
| codification | 4 |
| coordination | 4 |

**economique** (direction en lignes, intensité en colonnes, dispositions pertinentes)

| dimensions | 0 | 1 | 2 | 3 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0 | 2 | 1 | 0 |
| 0 | 8 | 0 | 0 | 0 |
| -1 | 0 | 4 | 3 | 1 |
| NC | 9 | 0 | 0 | 0 |

**libertes_publiques** (direction en lignes, intensité en colonnes, dispositions pertinentes)

| dimensions | 0 | 1 | 2 |
| --- | ---: | ---: | ---: |
| 1 | 0 | 1 | 0 |
| 0 | 4 | 0 | 0 |
| -1 | 0 | 0 | 3 |
| NC | 20 | 0 | 0 |

**societale** (direction en lignes, intensité en colonnes, dispositions pertinentes)

| dimensions | 0 | 2 |
| --- | ---: | ---: |
| 1 | 0 | 0 |
| 0 | 0 | 0 |
| -1 | 0 | 1 |
| NC | 27 | 0 |

| saillance | n |
| --- | ---: |
| 1 | 22 |
| 2 | 4 |
| 3 | 2 |

| confiance | n |
| --- | ---: |
| 1 | 9 |
| 2 | 19 |

| instrument | n |
| --- | ---: |
| autorite | 5 |
| autorite+organisation | 3 |
| autorite+organisation+tresor | 1 |
| autorite+tresor+organisation | 1 |
| information | 1 |
| organisation | 6 |
| organisation+autorite | 1 |
| tresor | 8 |
| tresor+autorite | 2 |

| contrainte externe | n |
| --- | ---: |
| aucune | 24 |
| transposition_ue | 4 |

| domaine contesté | n |
| --- | ---: |
| aucun | 23 |
| environnement | 3 |
| mineurs | 1 |
| sanitaire | 1 |

| temporalité | n |
| --- | ---: |
| experimentation | 1 |
| permanente | 24 |
| temporaire | 3 |

### Par type de texte

| strate | non pertinent | pertinent |
| --- | ---: | ---: |
| decret | 5 | 7 |
| loi | 5 | 8 |
| ordonnance | 8 | 4 |
| projet_initial | 3 | 9 |

### Observations

- Le niveau de confiance 3 n'est jamais utilisé (parmi les 28 pertinentes : 9 × 1, 19 × 2) : les niveaux 2 et 3 ne sont pas définis (question 2).
- 21 dispositions sur 49 sont jugées non pertinentes, dont 13 avec le motif « autre » : la liste des motifs du codebook ne couvre pas les dispositions de procédure, d'information du Parlement ou de gestion de carrière.
- Le modèle code parfois « direction 0 » avec une intensité 1 (5 réponses sur 65), contrairement à la convention du codebook (intensité 0 si direction 0 ou NC) ; il dépasse 50 mots de justification dans 9 réponses et renvoie la direction en chaîne (« 0 ») dans 2. Le réessai corrige ces cas (49 valides sur 50) ; un cas reste invalide (`extrait_cite` vide, `akn:pjl18-288:120`).
- Sur les 15 réponses réessayées, 14 sont devenues valides au second essai. Les commentaires sous les trois exemples sont rédigés à la main : régénérer le rapport les efface.

### Trois réponses

**Réponse pertinente, extrait retrouvé** — `jorf:JORFARTI000038496894` (decret)

Titre : relatif à l'occupation par des résidents temporaires de locaux vacants en vue de leur protection et préservation en application de l'article 29 de la loi n° 2018-1021 du 23 novembre 2018 portant évolution du logement, de l'aménagement et du numérique — article 1

> La demande de l'agrément prévu par le deuxième alinéa de l'article 29 de la loi du 23 novembre 2018 susvisée est présentée par l'organisme ou l'association intéressé au préfet du département où se situe une des opérations d'occupation temporaire envisagée. La demande est adressée par lettre recommandée avec demande d'avis de réception ou par voie électronique. Elle précise la dénomination ou la raison sociale, la forme juridique et l'adresse du siège de l'organisme ou de l'association ainsi que la qualité du signataire. Elle est accompagnée d'un dossier comportant les éléments suivants : - un document attestant de la compétence de l'organisme ou de l'association à mener des travaux d'aménage […]

Extrait cité : « L'agrément est délivré pour la période de l'expérimentation prévue à l'article 29 de la loi du 23 novembre 2018 susvisée et fait l'objet d'un arrêté préfectoral. » — retrouvé dans le texte : oui

Justification : Procédure d'agrément d'organismes pour une expérimentation d'occupation temporaire de locaux vacants : contrôle administratif, engagements d'accueil et d'orientation, retrait possible. Aucune redistribution de ressources ni nouvelle contrainte de droit commun ; sens libéral et non libéral se compensent ou sont indéterminés.

Codes : economique NC/0, libertes_publiques 0/0, societale NC/0 ; saillance 1 ; confiance 1 ; domaine aucun ; contrainte aucune ; temporalité experimentation

Commentaire : L'extrait est la dernière phrase de l'article, recopiée mot pour mot. La justification décrit bien le dispositif (agrément préfectoral, engagements d'accueil, retrait possible). Codage `économique NC`, `libertés publiques 0/0`, confiance 1 : prudent, mais un agrément préalable pourrait aussi se lire comme une autorisation administrative (libertés publiques ou économique) : cas à regarder au codage humain.

**Réponse non pertinente** — `jorf:JORFARTI000043805939` (loi)

Titre : de finances rectificative pour 2021 (1) — article 29

> I. - De la promulgation de la présente loi au 31 décembre 2021, le ministre chargé de l'économie et des finances informe, avant de l'autoriser, les présidents et les rapporteurs généraux des commissions de l'Assemblée nationale et du Sénat chargées des finances de toute opération d'investissement mobilisant les autorisations d'engagements et crédits de paiement du compte d'affectation spéciale « Participations financières de l'Etat » résultant d'un versement préalable du programme 358 « Renforcement exceptionnel des participations financières de l'Etat dans le cadre de la crise sanitaire » de la mission « Plan d'urgence face à la crise sanitaire » ou du programme 367 « Financement des opérat […]

Extrait cité : « I. - De la promulgation de la présente loi au 31 décembre 2021, le ministre chargé de l'économie et des finances informe, avant de l'autoriser, les présidents et les rapporteurs généraux des commissions de l'Assemblée nationale et du Sénat chargées des finances de toute opération d'investissement mobilisant les autorisations d'engagements et crédits de paiement du compte d'affectation spéciale « Participations financières de l'Etat » » — retrouvé dans le texte : oui

Justification : Disposition procédurale d'information du Parlement sur des opérations budgétaires de l'État. Ne modifie ni la fiscalité, ni la protection sociale, ni les droits ou libertés. Pas de contenu directionnel au sens du codebook.

Codes : economique NC/0, libertes_publiques NC/0, societale NC/0 ; saillance 1 ; confiance 2 ; domaine aucun ; contrainte aucune ; temporalité temporaire

Commentaire : L'extrait de 437 caractères reprend tout le I de l'article (citation exacte mais longue : le modèle cite le passage en entier plutôt que le passage décisif). Le motif est « autre » : l'obligation d'informer le Parlement n'entre dans aucun motif listé par le codebook, d'où les 13 « autre » du pilote (voir questions).

**Réponse à la plus faible confiance (autre disposition)** — `jorf:JORFARTI000043343741` (decret)

Titre : modifiant divers décrets relatifs aux corps dits « de reclassement » de fonctionnaires de La Poste — article 40

> A la date d'entrée en vigueur du présent décret, les contremaîtres régis par le décret n° 92-942 du 7 septembre 1992 susvisé justifiant d'une durée d'ancienneté de quatre ans ou plus dans le 13e échelon de leur grade bénéficient d'un avancement au 14e échelon.

Extrait cité : « les contremaîtres régis par le décret n° 92-942 du 7 septembre 1992 susvisé justifiant d'une durée d'ancienneté de quatre ans ou plus dans le 13e échelon de leur grade bénéficient d'un avancement au 14e échelon » — retrouvé dans le texte : oui

Justification : Disposition de gestion de carrière : avancement d'échelon accordé à une catégorie de fonctionnaires à l'ancienneté. Ni prélèvement, ni prestation générale, ni contrainte sur les libertés ou les mœurs. Mesure ponctuelle de rattrapage catégoriel, codée sans direction nette sur les trois dimensions.

Codes : economique NC/0, libertes_publiques NC/0, societale NC/0 ; saillance 1 ; confiance 1 ; domaine aucun ; contrainte aucune ; temporalité permanente

Commentaire : L'extrait est exact et ciblé (la clause d'avancement d'échelon). Le modèle juge la disposition pertinente mais sans direction nette, avec confiance 1. On pourrait aussi la coder non pertinente (gestion de carrière), ou −1 économique (nouvelle dépense catégorielle) : le codebook ne dit pas si une mesure de carrière individuelle est « pertinente ».
