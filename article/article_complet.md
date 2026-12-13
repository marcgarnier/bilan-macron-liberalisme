# Le macronisme au prisme des lois : bilan libéral des quinquennats Macron

Version du 13 décembre 2026, rédigée à partir des résultats du dépôt. Le Claude Doc partagé contient la figure.

## Résumé

Le « macronisme » est devenu une catégorie courante du commentaire politique, sans qu'on sache toujours s'il désigne un style de pouvoir, une communication ou une orientation des politiques publiques. Cet article propose de le saisir par ce que l'État a effectivement adopté. Nous codons 20 859 articles de lois et d'ordonnances adoptés depuis le 14 mai 2017 (946 textes), selon un codebook qui situe chaque disposition sur trois dimensions du libéralisme : économique, libertés publiques et sociétale. Le codage est réalisé par un petit modèle de langage (Claude Haiku 5.5) et validé sur un échantillon codé à l'aveugle par le chercheur. Les résultats ne confirment pas l'image d'un pouvoir uniformément libéral. Sur l'économie, l'indice moyen est négatif sous chaque gouvernement doté d'un nombre suffisant de dispositions (de −0,52 à −0,82 sur une échelle de −3 à +3) : le flux législatif ajoute plus de contraintes qu'il n'en retire, ce qui n'empêche pas des réformes libérales ciblées. Sur les libertés publiques, l'indice est négatif et se creuse après 2022 (jusqu'à −1,27 sous Bayrou). Sur le plan sociétal, il est plutôt positif mais repose sur peu de dispositions. La fiabilité du codage reste en deçà des seuils usuels (alpha de Krippendorff de 0,24 à 0,62 selon les dimensions), ce qui invite à lire ces résultats comme des ordres de grandeur. Nous discutons ce que ces mesures disent du macronisme et les limites d'un dispositif construit avec un seul codeur humain et un modèle choisi pour son coût.

**Mots-clés** : macronisme ; politiques publiques ; libéralisme ; production législative ; analyse de contenu ; modèles de langage ; France.

## Introduction

Depuis 2017, le mot « macronisme » circule dans la presse comme dans la bouche des acteurs politiques. Ses soutiens l'emploient pour nommer un dépassement du clivage gauche-droite, ses adversaires pour désigner un pouvoir jugé néolibéral ou autoritaire. Le terme a survécu à la perte de la majorité absolue en 2022, à la dissolution de 2024 et à la succession rapide des gouvernements qui a suivi. Il reste pourtant rarement défini. On peut donc poser une question simple : quand on parle de macronisme, de quoi parle-t-on réellement ?

Deux réponses se dessinent dans la littérature. La première fait du macronisme une affaire de personne et de style. Elle insiste sur la présidence « jupitérienne », la verticalité du pouvoir, le recours aux ordonnances et à l'article 49.3 (Dolatabadi 2025), et sur la formule du « en même temps », qui promet de concilier des orientations opposées (Palma 2023). Luc Rouban (2018) montre que la « disruption » annoncée relève largement du mythe et qu'un discours horizontal accompagne en pratique un renforcement de la verticalité. Dans cette lecture, le macronisme est d'abord une communication et une manière de gouverner.

La seconde réponse fait du macronisme un projet de politique publique et une coalition sociale. Bruno Amable et Stefano Palombarini (2021) y voient la tentative d'unir un « bloc bourgeois » autour de réformes néolibérales. Jérôme Sainte-Marie (2021) décrit, dans des termes gramsciens, un « bloc élitaire » doté d'un projet idéologique. Alistair Cole (2019) consacre un ouvrage aux deux premières années du quinquennat et aux transformations qu'elles ont engagées. Ces travaux lisent le macronisme comme une orientation, celle de la libéralisation de l'économie.

Ces deux lectures reposent souvent sur des réformes emblématiques : les ordonnances travail de 2017, la transformation de l'ISF en IFI, la réforme des retraites de 2023, les lois sur la sécurité et l'immigration. Or une poignée de réformes, même centrales, ne fait pas un bilan. Les études comparées sur les promesses électorales et la production législative montrent que les gouvernements font une grande partie de ce qu'ils annoncent (Thomson et al. 2017) et que les thèmes de campagne se retrouvent dans les lois votées (Grossman et Guinaudeau 2021). Elles invitent à juger un pouvoir sur l'ensemble de ses décisions, pas seulement sur celles qui ont fait la une.

Cet article adopte cette perspective. Il ne cherche pas à mesurer la communication d'Emmanuel Macron, mais les politiques publiques adoptées sous ses deux mandats, telles qu'elles apparaissent dans les lois et les ordonnances publiées depuis le 14 mai 2017. Il pose une question de bilan : **dans quel sens les politiques publiques adoptées sous Emmanuel Macron ont-elles fait évoluer le degré de libéralisme de l'État français ?** Le libéralisme sert ici de fil conducteur parce qu'il est au cœur des deux lectures du macronisme et parce que la théorie politique invite à le distinguer selon ses domaines (Freeden 1996 ; Bell 2014). Nous retenons trois dimensions : économique, libertés publiques et sociétale.

Cinq questions de recherche organisent l'analyse.

1. **QR1, la direction d'ensemble** : sur chaque dimension, le flux des dispositions adoptées depuis 2017 va-t-il dans un sens libéral ou non libéral ?
2. **QR2, la cohérence entre dimensions** : les trois dimensions évoluent-elles ensemble, ou observe-t-on une combinaison de libéralisation économique et de restriction des libertés publiques, comme le suggère la thèse du libéralisme autoritaire (Chamayou 2018 ; Wilkinson 2021) ?
3. **QR3, les configurations politiques** : la direction change-t-elle selon les gouvernements et selon que l'exécutif dispose d'une majorité absolue (2017-2022), d'une majorité relative (2022-2024) ou d'aucune majorité (depuis 2024) ?
4. **QR4, le discours et les actes** : le profil des décisions correspond-il à l'image d'un pouvoir libéral en économie et progressiste en matière de mœurs, que porte le « en même temps » ?
5. **QR5, la question de méthode** : un petit modèle de langage, validé par un seul codeur humain, peut-il produire une mesure utilisable de ces orientations, et avec quelle marge d'erreur ?

L'article est organisé comme suit. Nous présentons d'abord l'état de l'art sur le macronisme, sur la mesure des politiques publiques et sur l'annotation de textes par des modèles de langage. Nous décrivons ensuite le corpus, le codebook et la procédure de validation, en justifiant chaque choix par la littérature. Les résultats sont présentés dimension par dimension, puis selon les gouvernements et les régimes de majorité. La discussion revient sur ce que ces mesures disent du macronisme, avant un exposé des limites du dispositif.

## État de l'art

### Le macronisme : un style, une coalition ou une politique ?

La science politique a d'abord lu l'élection de 2017 comme une recomposition du système partisan. Florent Gougou et Simon Persico (2017) montrent qu'elle installe un système structuré par un clivage principal opposant une offre anti-immigration et autoritaire à une offre libérale sur le plan culturel, et par un clivage secondaire entre interventionnisme écologiste et orientation productiviste ou néolibérale. Cette lecture rejoint les travaux comparatifs sur le déplacement de la compétition politique vers une dimension culturelle, distincte de l'axe gauche-droite économique (Hooghe, Marks et Wilson 2002), puis vers un clivage transnational (Hooghe et Marks 2018).

Une deuxième série de travaux porte sur le pouvoir présidentiel. Rouban (2018) souligne le décalage entre un discours de renouvellement et une pratique verticale. Dolatabadi (2025) analyse la présidence « jupitérienne » comme une pratique descendante et symbolique, qui s'appuie sur les ordonnances et l'article 49.3. Palma (2023) étudie le « en même temps » comme une tentative rhétorique de concilier des orientations opposées. Ces travaux décrivent un style de gouvernement plus qu'un contenu de politiques.

Une troisième série interprète le macronisme par sa base sociale et son projet. Amable et Palombarini (2021) en font la tentative d'unir un « bloc bourgeois » autour d'un programme néolibéral. Sainte-Marie (2021) parle d'un « bloc élitaire » au sens gramscien. Ces analyses s'appuient sur des réformes choisies, ce qui laisse ouverte la question de leur poids dans l'ensemble de la production normative.

Quelques évaluations quantitatives existent pour des domaines précis. Pour le premier quinquennat, l'Institut des politiques publiques estime que les mesures socio-fiscales ont augmenté le niveau de vie moyen des ménages de 1,9 %, avec un gain de 3,3 % pour le 1 % le plus aisé et de 0,8 % pour les 5 % les plus modestes (Dutronc-Postel et al. 2022). Le comité d'évaluation des ordonnances travail observe que les nouveaux dispositifs sont largement utilisés, mais que la pratique montre plus de continuité que de rupture (France Stratégie 2021). Le comité d'évaluation des réformes de la fiscalité du capital a publié son rapport final en 2023 (France Stratégie 2023). Ces évaluations portent sur des réformes isolées. Aucune, à notre connaissance, ne couvre l'ensemble des lois adoptées depuis 2017.

### Le libéralisme, un concept à plusieurs dimensions

Parler de bilan « libéral » suppose de définir le libéralisme. Michael Freeden (1996) décrit les idéologies comme des configurations de concepts dont le sens dépend de leur agencement, ce qui interdit de réduire le libéralisme à une seule propriété. Duncan Bell (2014) défend une définition contextualiste : est libéral ce qui a été reconnu comme tel dans une tradition donnée. Ces deux auteurs justifient qu'on ne mesure pas un « degré de libéralisme » unique, mais des orientations distinctes selon les domaines.

La littérature sur les systèmes de partis fournit la distinction la plus utilisée : un axe économique, qui oppose le marché à la redistribution, et un axe culturel, qui oppose les valeurs libérales et libertaires aux valeurs traditionnelles et autoritaires (Hooghe, Marks et Wilson 2002 ; Hooghe et Marks 2018). Notre codebook reprend cette séparation et dédouble l'axe culturel, en distinguant les libertés publiques, qui concernent le rapport entre l'individu et l'appareil répressif de l'État, et les questions sociétales, qui concernent les choix de vie et les mœurs. Cette distinction suit les travaux sur les politiques morales, dans lesquelles le conflit de valeurs l'emporte sur les arguments instrumentaux (Knill 2013).

La dimension économique pose un problème connu. Les marchés ne naissent pas de l'abstention de l'État : selon Steven Vogel (2018), ils sont toujours construits, et renforcer la concurrence demande en général plus de règles, pas moins. Pierre Dardot et Christian Laval (2009) font une analyse proche du néolibéralisme comme rationalité qui mobilise l'État pour instituer la concurrence. Kathleen Thelen (2014) montre que les économies riches partagent une tendance à la libéralisation, qui prend des formes différentes selon les pays. Bruno Palier (2010) retrace les réformes graduelles des systèmes de protection sociale bismarckiens, dont la France. Ces travaux justifient de coder comme libérale une règle qui organise la concurrence, et de ne pas confondre libéralisation et diminution du nombre de normes.

Enfin, la thèse du libéralisme autoritaire décrit l'association d'une économie de marché protégée et d'un État fort face à la contestation. Grégoire Chamayou (2018) en propose une généalogie, et Michael Wilkinson (2021) l'applique à la transformation de l'Europe contemporaine. Cette thèse fournit une hypothèse testable pour notre QR2 : une lecture autoritaire-libérale du macronisme prédit un indice économique positif et un indice de libertés publiques négatif.

### Mesurer les politiques plutôt que les discours

Plusieurs traditions mesurent l'orientation des politiques publiques à partir des décisions elles-mêmes. Devin Caughey et Christopher Warshaw (2016) construisent un indicateur dynamique du libéralisme des politiques des États américains à partir de 148 politiques. Les travaux sur les promesses électorales montrent que les gouvernements, surtout lorsqu'un seul parti contrôle l'exécutif, tiennent une large part de leurs engagements (Thomson et al. 2017). Emiliano Grossman et Isabelle Guinaudeau (2021) établissent que les thèmes de campagne se retrouvent dans les lois adoptées en Europe de l'Ouest, sans déclin depuis les années 1980.

Ces mesures soulèvent trois questions que notre codebook doit trancher. La première est celle de l'objet mesuré. Christoph Knill, Kai Schulze et Jale Tosun (2012) distinguent les productions de politiques (les règles adoptées) de leurs effets. Nous mesurons les premières. La deuxième est celle de l'ampleur du changement. Peter Hall (1993) distingue trois ordres de changement, du réglage des instruments au changement des objectifs. Michael Bauer et ses coauteurs (2012) étudient le démantèlement des politiques, c'est-à-dire la réduction de leur nombre ou de leur intensité. Pierre Lascoumes et Patrick Le Galès (2007) invitent à lire les politiques par leurs instruments. La troisième question est celle de l'accumulation. Christian Adam et ses coauteurs (2019) montrent que la réponse des démocraties aux demandes sociales conduit à une accumulation de politiques. Mads Leth Jakobsen et Peter Bjerre Mortensen (2015) étudient la croissance des règles comme un phénomène politique. Cette littérature prévient un biais : un indice fondé sur le flux des dispositions sera mécaniquement tiré vers l'ajout de contraintes.

Les indicateurs externes servent de point de comparaison. L'OCDE mesure la protection de l'emploi et la réglementation des marchés de produits, et le projet V-Dem mesure les libertés civiles et la qualité démocratique, notamment pour suivre les épisodes d'autocratisation (Lührmann et Lindberg 2019). Ces indices mesurent des stocks de règles ou des pratiques, et non le flux de lois. La comparaison est donc un test de cohérence, pas une validation au sens strict.

### Les méthodologies proches : coder des textes avec des modèles de langage

L'analyse de contenu automatisée est désormais un outil classique de la science politique (Grimmer, Roberts et Stewart 2022). L'arrivée des grands modèles de langage a déplacé la question. Fabrizio Gilardi, Meysam Alizadeh et Maël Kubli (2023) trouvent que ChatGPT dépasse les annotateurs recrutés en ligne d'environ 25 points de précision, pour un coût environ trente fois moindre. Gaël Le Mens et Aina Gallego (2025) obtiennent des positions politiques corrélées à plus de 0,90 avec les mesures de référence. Michael Heseltine et Bernhard Clemm von Hohenberg (2024) trouvent une précision d'environ 95 % sur des tweets, plus faible sur des textes longs.

D'autres travaux sont plus prudents. Caleb Ziems et ses coauteurs (2024) comparent 13 modèles sur 25 tâches et concluent qu'ils ne dépassent pas les systèmes entraînés pour une tâche précise, tout en atteignant un accord raisonnable avec les annotations humaines. Andrew Halterman et Katherine Keith (2026) montrent que des modèles ouverts de 7 à 12 milliards de paramètres, utilisés sans exemples, suivent mal les définitions d'un codebook et s'appuient sur le sens courant des étiquettes. Petter Törnberg (2024) en tire des recommandations : valider sur des données codées par des humains, documenter les consignes et vérifier leur stabilité. Naoki Egami et ses coauteurs (2023) montrent enfin que des étiquettes produites par un modèle biaisent les estimations, même avec 80 à 90 % de précision, et proposent un estimateur corrigé (DSL) qui combine les étiquettes du modèle et un échantillon codé par des humains.

Ces travaux fixent le cadre de notre validation. Ils imposent un échantillon de test codé indépendamment, une mesure d'accord corrigée du hasard (Krippendorff 2018), une réflexion sur la validité de la mesure (Adcock et Collier 2001) et une correction des estimations. À notre connaissance, aucune étude n'applique encore cette démarche à l'ensemble de la production législative d'un pays pour mesurer l'orientation libérale de ses politiques.

## Données et méthode

### Le corpus

Le corpus réunit les lois ordinaires, organiques et constitutionnelles et les ordonnances publiées au *Journal officiel* depuis le 14 mai 2017, découpées en articles. Les dispositions sans contenu normatif propre ont été écartées avant le codage : codification à droit constant, publication de traités, statuts d'agents publics et organisation interne des ministères. Au total, 22 412 articles ont reçu un code valide, dont 20 859 articles de textes adoptés, issus de 946 textes, entre 2017 et 2026. Les indices portent sur ces seuls textes adoptés.

Les décrets et les amendements ont été collectés, mais ils ne sont pas codés. Coder les 67 353 articles de décrets aurait coûté environ 13 dollars de plus, et plus de 600 000 amendements ont été recueillis. Le bilan porte donc sur le niveau législatif, ordonnances comprises. Ce choix suit la distinction entre les règles adoptées et leurs effets (Knill, Schulze et Tosun 2012) : nous mesurons des décisions, non leurs conséquences.

### Le codebook et ses fondements

L'unité de codage est l'article. Pour chacune des trois dimensions, le codeur indique si l'article la touche, puis dans quel sens il modifie le statu quo : +1 s'il élargit la liberté individuelle ou le jeu du marché, −1 s'il la restreint, 0 s'il est neutre, et « non concerné » s'il ne touche pas la dimension. Chaque choix renvoie à la littérature présentée plus haut.

1. **Trois dimensions plutôt qu'une.** La séparation entre économie et culture suit Hooghe, Marks et Wilson (2002) et Hooghe et Marks (2018). La distinction entre libertés publiques et questions sociétales suit les travaux sur les politiques morales (Knill 2013) et s'appuie sur la définition du libéralisme comme configuration de concepts (Freeden 1996 ; Bell 2014).
2. **La direction par rapport au statu quo.** Nous codons le changement, pas l'état du droit. C'est la logique des indicateurs de libéralisme des politiques (Caughey et Warshaw 2016) et des études de démantèlement (Bauer et al. 2012).
3. **L'intensité selon les ordres de Hall.** L'intensité va de 1 à 3 : recalibrage d'un instrument, création ou suppression d'un instrument, changement des objectifs d'un domaine (Hall 1993). L'instrument est noté séparément, dans la ligne de Lascoumes et Le Galès (2007).
4. **Une règle pro-concurrence est libérale.** Une règle qui crée ou organise un marché concurrentiel est codée +1, même si elle ajoute des obligations. Cette règle traduit l'idée que les marchés sont construits par l'État (Vogel 2018 ; Dardot et Laval 2009).
5. **Une nouvelle obligation est codée −1, sauf protection des tiers.** Toute obligation ou interdiction nouvelle est codée −1 dans la dimension qu'elle touche, sauf lorsqu'elle protège des tiers contre un tort, selon le principe de Mill (1859), ou crée un marché concurrentiel. Cette règle pèse beaucoup sur les résultats, comme on le verra.
6. **Les prestations sociales.** Durcir les conditions d'une prestation est codé +1 en économie, parce que cela réduit la démarchandisation au sens d'Esping-Andersen (1990). Ce choix est discutable et nous y revenons dans les limites.
7. **Les domaines contestés.** L'immigration, l'environnement, la santé, la laïcité, la lutte contre les discriminations et les mineurs font l'objet de règles explicites, et chaque article qui en relève est marqué. Le marquage permet de vérifier que les résultats ne tiennent pas à ces seuls domaines.
8. **Les contraintes externes.** Le codeur signale les dispositions qui transposent une directive ou appliquent une décision de justice. Le marquage permet d'isoler ce qui relève d'un choix national.

Le codebook a été mis au point sur un pilote de 50 dispositions puis sur trois tours de 150 dispositions, avant d'être gelé en version 1.0. Les règles n'ont plus été modifiées après le gel.

### Le codage par un modèle de langage

Chaque article a été envoyé au modèle Claude Haiku 5.5 avec le codebook comme consigne, par l'interface de traitement par lots d'Anthropic. Le modèle renvoie, pour chaque article, la pertinence, la direction et l'intensité par dimension, l'instrument, la présence d'une contrainte externe, le domaine contesté, un niveau de confiance de 1 à 3, une justification et un extrait cité. Le codage complet a coûté 4,69 dollars.

Le choix du modèle tient au budget. Lors du troisième tour de mise au point, un modèle plus grand de la même famille, Claude Sonnet 5.5, a été testé sur les mêmes 150 dispositions. Son alpha atteignait 0,75 sur la pertinence et 0,71 sur la direction économique, contre 0,62 et 0,58 pour Haiku, et ses erreurs graves tombaient de 4,1 % à 1,3 %. Coder le corpus avec Sonnet aurait coûté environ 320 dollars, contre environ 20 dollars estimés pour Haiku. Faute de budget, nous avons retenu le petit modèle. Ce choix rend la validation d'autant plus nécessaire que les petits modèles suivent mal les définitions d'un codebook (Halterman et Keith 2026).

### La validation

Un échantillon de test de 400 dispositions, tiré au hasard et stratifié par type de texte, a été codé à l'aveugle par l'auteur. Les fichiers ne contenaient ni la réponse du modèle, ni la date, ni l'auteur, ni le gouvernement. Après retrait des décrets, 299 dispositions sont comparables. Nous mesurons l'accord par l'alpha de Krippendorff (2018), qui corrige l'accord dû au hasard, et nous comptons les erreurs graves, c'est-à-dire les cas où l'un code +1 et l'autre −1.

| Variable | Accord brut | Alpha de Krippendorff |
| --- | --- | --- |
| Pertinence | 0,77 | 0,53 |
| Direction, économie | 0,73 | 0,46 |
| Direction, libertés publiques | 0,90 | 0,62 |
| Direction, sociétal | 0,98 | 0,24 |

L'accord est modéré. Aucun alpha n'atteint le seuil de 0,667 que Krippendorff (2018) retient pour des conclusions provisoires, même si la direction en libertés publiques s'en approche. L'alpha sociétal est faible parce que les dispositions sociétales sont rares, alors que l'accord brut y est élevé. Les erreurs graves concernent 9 dispositions, soit 3,0 %. Les désaccords viennent d'abord de la pertinence : 54 dispositions jugées non pertinentes par le codeur humain l'ont été par le modèle, contre 16 dans l'autre sens.

### Les indices et les tests de robustesse

L'indice d'une dimension sur une période est la moyenne, sur les articles qui touchent cette dimension, du produit de la direction par l'intensité. Il va de −3 à +3. Chaque article compte autant, quelle que soit sa portée. Les intervalles de confiance à 95 % reposent sur l'approximation normale et ne tiennent pas compte de l'erreur de codage.

Trois tests complètent l'indice principal. Le premier recalcule les indices sur les seuls codes de confiance maximale. Le deuxième applique l'estimateur DSL d'Egami et al. (2023), qui corrige l'indice à partir de l'échantillon codé par l'humain. Il n'est estimable que là où au moins 30 dispositions humaines touchent la dimension, ce qui n'est le cas que pour l'économie. Le troisième compare les variations annuelles de nos indices à celles des indicateurs de l'OCDE sur la protection de l'emploi et la réglementation des marchés de produits, et à l'indice de libertés civiles de V-Dem (Lührmann et Lindberg 2019).

## Résultats

### Ce que touchent les lois

Sur les 20 859 articles adoptés, 10 441, soit la moitié, touchent au moins une des trois dimensions. L'économie domine nettement : 8 304 articles la touchent, contre 2 520 pour les libertés publiques et 510 pour les questions sociétales. Le bilan se joue donc d'abord sur l'économie, et les résultats sociétaux reposent sur peu de dispositions.

| Dimension | Articles touchés | Part codée −1 | Part codée +1 |
| --- | --- | --- | --- |
| Économie | 8 304 | 62 % | 20 % |
| Libertés publiques | 2 520 | 63 % | 23 % |
| Sociétal | 510 | 27 % | 49 % |

### QR1 : une direction non libérale en économie et en libertés publiques

*Figure 1. Indice annuel par dimension, 2017-2026 (lois et ordonnances adoptées). Source : `analysis/indices/rapport.md`.*

Sur l'économie, l'indice est négatif chaque année, entre −0,44 en 2019 et −0,71 en 2021 et 2024. Il ne montre ni rupture en 2017 ni inflexion nette ensuite. Cela ne signifie pas que les grandes réformes économiques du premier quinquennat n'étaient pas libérales. Cela signifie qu'elles s'inscrivent dans un flux plus large d'obligations nouvelles : sur l'ensemble de la période, environ trois fois plus d'articles économiques sont codés −1 que +1.

Sur les libertés publiques, l'indice est lui aussi négatif chaque année. Il varie fortement avant 2022, avec un point haut en 2019. À partir de 2023, il ne remonte plus au-dessus de −0,93. Sur le plan sociétal, l'indice est positif presque chaque année, avec des pointes en 2022 et 2023, mais il repose sur quelques dizaines d'articles par an et sur 27 articles seulement en 2025, seule année négative.

### QR2 : un profil qui ne correspond pas au libéralisme autoritaire

La thèse du libéralisme autoritaire prédit une économie libéralisée et des libertés publiques restreintes. Nos données confirment la seconde moitié seulement. Les deux indices sont négatifs, et l'écart entre eux se creuse après 2022, quand les libertés publiques reculent plus que l'économie. Le profil observé combine donc des contraintes nouvelles sur l'économie, des restrictions plus fortes des libertés publiques et une relative ouverture sur les questions de mœurs.

### QR3 : les gouvernements et les régimes de majorité

Le tableau suivant donne l'indice par gouvernement, avec entre parenthèses le nombre d'articles qui touchent la dimension.

| Gouvernement | Économie | Libertés publiques | Sociétal |
| --- | --- | --- | --- |
| Philippe I | +0,00 (5) | — | — |
| Philippe II | −0,52 (2 565) | −0,47 (941) | +0,17 (139) |
| Castex | −0,69 (2 351) | −0,74 (750) | +0,24 (196) |
| Borne | −0,63 (1 286) | −1,04 (224) | +0,82 (56) |
| Attal | −0,68 (177) | −0,90 (153) | −0,52 (23) |
| Barnier | −0,82 (60) | −1,62 (8) | +0,87 (15) |
| Bayrou | −0,64 (481) | −1,27 (190) | −0,31 (16) |
| Lecornu II | −0,56 (1 379) | −0,91 (254) | +0,43 (65) |

L'indice économique varie peu d'un gouvernement à l'autre, de −0,52 sous Philippe II à −0,69 sous Castex pour les gouvernements qui comptent plus de mille articles. Les libertés publiques séparent davantage les périodes : −0,47 sous Philippe II, −0,74 sous Castex, puis −1,04 sous Borne et −1,27 sous Bayrou. Les valeurs de Barnier reposent sur trop peu d'articles pour être interprétées, en particulier les 8 articles de libertés publiques.

Le regroupement par régime de majorité donne le même résultat avec des intervalles de confiance à 95 %.

| Régime | Économie | Libertés publiques | Sociétal |
| --- | --- | --- | --- |
| Majorité absolue (2017-2022) | −0,60 \[−0,64 ; −0,57\] | −0,59 \[−0,66 ; −0,53\] | +0,21 \[+0,07 ; +0,35\] |
| Majorité relative (2022-2024) | −0,66 \[−0,73 ; −0,59\] | −0,97 \[−1,11 ; −0,83\] | +0,43 \[+0,15 ; +0,71\] |
| Sans majorité (depuis 2024) | −0,59 \[−0,64 ; −0,53\] | −1,09 \[−1,20 ; −0,97\] | +0,38 \[+0,12 ; +0,63\] |

L'économie ne varie pas selon le régime : les intervalles se recouvrent. Les libertés publiques, en revanche, sont nettement plus restreintes depuis la perte de la majorité absolue, et les intervalles ne se recouvrent pas. C'est le résultat le plus net de l'analyse. Il faut toutefois rappeler que ces intervalles ne tiennent pas compte de l'erreur de codage, et que le modèle code les libertés publiques plus sévèrement que le codeur humain (voir ci-dessous).

### La robustesse des résultats

Plusieurs tests précisent la portée de ces résultats. Restreints aux codes de confiance maximale, qui couvrent moins d'un quart des articles, les indices s'éloignent de zéro sans changer de sens : ils deviennent plus négatifs en économie et en libertés publiques, par exemple −1,04 en économie sous Philippe II et −1,78 en libertés publiques sous Bayrou, et plus positifs sur le plan sociétal. La seule exception est la courte période sans Assemblée de l'été 2024, qui ne compte que 32 articles économiques. Retirer les domaines contestés ou les dispositions dictées par une contrainte externe change peu les résultats : en libertés publiques, l'indice reste de −0,59 sous la majorité absolue et passe à −0,93 et −1,07 ensuite hors domaines contestés. L'écart entre régimes ne tient donc pas aux seules lois sur l'immigration ou aux transpositions européennes.

L'estimateur DSL corrige l'indice économique de −0,60 à −0,59, avec un intervalle de \[−0,90 ; −0,27\] : le signe négatif résiste à la correction. Il n'est pas estimable pour les libertés publiques, faute de dispositions codées par l'humain (15 dans l'échantillon). Sur cet échantillon, le modèle donne −0,97 en libertés publiques là où le codeur humain donne −0,47. Le sens est le même, mais le niveau publié est probablement exagéré.

La comparaison avec les indices externes est faible. Orientées pour qu'une valeur positive signifie une évolution libérale, les corrélations sont de +0,32 entre notre indice économique et la variation de l'indice de protection de l'emploi de l'OCDE, et de −0,21 entre notre indice de libertés publiques et la variation de l'indice de libertés civiles de V-Dem, sur neuf années. L'indice de l'OCDE ne change qu'une fois sur la période, en 2018, quand il passe de 2,85 à 2,68 après les ordonnances travail. Notre codage de ces ordonnances donne un indice de −0,05 sur 103 articles, dont 23 codés +1 et 28 codés −1. L'ordonnance sur la sécurisation des relations de travail est codée positivement (+0,18), celle qui crée le comité social et économique négativement (−1,50). Une réforme jugée libéralisante par l'OCDE apparaît ainsi neutre dans notre mesure, parce que le codebook compte aussi les obligations nouvelles qu'elle crée.

## Discussion

### Ce que les lois disent du macronisme

La question de départ opposait deux lectures du macronisme : une communication et un style, ou un ensemble de politiques publiques. Nos résultats ne tranchent pas cette opposition, mais ils la déplacent. Si le macronisme désigne un programme de libéralisation économique (Amable et Palombarini 2021), on devrait en voir la trace dans la masse des décisions. Ce n'est pas le cas : le flux des articles économiques ajoute plus de contraintes qu'il n'en retire sous chaque gouvernement, et l'indice ne varie presque pas entre 2017 et 2026. Les grandes réformes libérales existent, mais elles sont des exceptions dans une production législative qui encadre davantage qu'elle ne dérégule.

Ce constat ne contredit pas les évaluations sectorielles. L'Institut des politiques publiques montre que les mesures socio-fiscales du premier quinquennat ont surtout bénéficié aux ménages les plus aisés (Dutronc-Postel et al. 2022). Notre mesure ne pèse pas les articles selon leur coût ou leur effet : la transformation de l'ISF compte autant qu'une obligation d'affichage. Elle répond donc à une autre question, celle du sens de la masse des décisions, pas celle de leur poids budgétaire ou redistributif. Les deux lectures sont compatibles : un pouvoir peut concentrer ses réformes libérales sur quelques leviers décisifs, comme la fiscalité du capital et le droit du licenciement, tout en continuant à produire des règles dans le reste de l'économie.

### QR4 : le « en même temps » à l'épreuve des décisions

Le « en même temps » promettait de concilier libéralisme économique et progressisme sur les mœurs (Palma 2023). Les décisions confirment la seconde promesse plus que la première. L'indice sociétal est positif sous la plupart des gouvernements, avec un pic sous Borne, ce qui correspond à l'image d'un pouvoir libéral sur les choix de vie. Cette dimension reste toutefois marginale dans le volume législatif, avec 510 articles sur plus de 20 000. Ce qui domine, ce sont des lois économiques qui encadrent et des lois de libertés publiques qui restreignent.

La dimension la plus discriminante est celle des libertés publiques, que le discours du « en même temps » ne mettait pas en avant. Leur recul s'accentue après la perte de la majorité absolue, et ce résultat résiste au retrait des domaines contestés et des contraintes externes. Il est compatible avec les travaux qui décrivent une pratique verticale du pouvoir (Rouban 2018 ; Dolatabadi 2025), mais il porte sur le contenu des lois et non sur la manière de gouverner. Nous ne pouvons pas, avec ces données, dire s'il reflète un changement de préférences de l'exécutif, la dépendance à des partenaires parlementaires situés plus à droite, ou un agenda imposé par des événements. Tester ces explications demanderait de coder les amendements et les projets de loi initiaux, que le corpus contient déjà.

### QR2 : libéralisme autoritaire ou accumulation de règles ?

La thèse du libéralisme autoritaire (Chamayou 2018 ; Wilkinson 2021) n'est pas confirmée sous la forme où nous l'avons opérationnalisée, puisque l'indice économique n'est jamais positif. Mais ce résultat tient en partie à la mesure. Le codebook code −1 toute obligation nouvelle, sauf protection des tiers ou création d'un marché. Or les démocraties contemporaines accumulent les politiques publiques (Adam et al. 2019 ; Jakobsen et Mortensen 2015), et les marchés eux-mêmes demandent des règles (Vogel 2018). Un indice de flux est donc mécaniquement tiré vers le négatif. Le cas des ordonnances travail le montre : réforme libéralisante pour l'OCDE, elle est presque neutre dans notre mesure, parce qu'elle crée aussi de nouvelles obligations, comme le comité social et économique.

Il faut en tirer une règle de lecture. Les niveaux absolus de nos indices disent peu de chose, et un indice économique de −0,6 ne signifie pas que l'économie française est moins libérale en 2026 qu'en 2017. Les comparaisons relatives sont plus solides : entre dimensions, entre gouvernements et entre régimes de majorité, puisque le même biais s'applique partout. Sous cette règle, le résultat le plus robuste est l'écart croissant entre l'économie, stable, et les libertés publiques, en recul après 2022. Une version faible de la thèse du libéralisme autoritaire, qui insisterait sur la restriction des libertés plutôt que sur la libéralisation économique, trouve donc un appui dans nos données.

### QR5 : ce que peut un petit modèle

Le dispositif produit une mesure exploitable pour le sens des décisions économiques : le signe négatif résiste à la correction DSL et à la restriction aux codes les plus sûrs. Il est moins fiable pour les libertés publiques, où le modèle code plus sévèrement que le codeur humain, et pour les questions sociétales, trop rares pour être validées. Ces résultats rejoignent la littérature : les grands modèles peuvent approcher le codage humain (Gilardi, Alizadeh et Kubli 2023 ; Le Mens et Gallego 2025), mais les petits modèles suivent mal un codebook complexe (Halterman et Keith 2026), et l'inférence doit corriger leurs erreurs (Egami et al. 2023). Le test de Sonnet 5.5 suggère que la limite tient surtout au modèle : avec un budget d'environ 320 dollars, la fiabilité aurait probablement dépassé le seuil provisoire de 0,667 sur la plupart des variables.

## Limites

Cinq limites principales encadrent la portée de ces résultats.

**Un seul codeur humain, qui est aussi le chercheur.** Toute la validation repose sur le codage d'une seule personne, l'auteur de l'étude. Le codage a été fait à l'aveugle, sans la réponse du modèle, la date ni le gouvernement. Cela réduit les biais de confirmation, mais ne permet pas de mesurer l'accord entre codeurs humains. Krippendorff (2018) distingue la stabilité d'un codeur dans le temps, la reproductibilité entre codeurs et l'exactitude par rapport à une norme : nous n'établissons aucune des trois au sens strict. Les accords rapportés mesurent la proximité entre le modèle et la lecture d'un seul chercheur, qui a aussi écrit le codebook. Un retest de 60 dispositions par le même codeur est prévu après le 25 décembre 2026 pour mesurer la stabilité. Un second codeur indépendant serait nécessaire pour la reproductibilité.

**Un petit modèle, retenu faute de budget.** Le codage a été fait par Claude Haiku 5.5, le plus petit modèle de la famille Claude utilisée. Un modèle plus grand, Claude Sonnet 5.5, obtenait de meilleurs accords lors de la mise au point, mais aurait coûté environ 320 dollars contre environ 20 dollars estimés pour Haiku. Faute de budget, nous n'avons pas pu l'utiliser. La littérature montre que les petits modèles s'appuient sur le sens courant des étiquettes plus que sur les définitions du codebook (Halterman et Keith 2026), et c'est sans doute ce que traduit la tendance du modèle à juger pertinentes des dispositions que le chercheur jugeait hors champ.

**Une fiabilité inférieure aux seuils usuels.** Aucun alpha n'atteint 0,667, et les erreurs graves (3,0 %) dépassent le seuil de 2 % fixé dans le codebook. Aucun audit du codage de production n'a été fait. La correction DSL n'est possible que pour l'économie. Les intervalles de confiance publiés ne tiennent pas compte de l'erreur de codage. Les résultats doivent donc être lus comme des ordres de grandeur et des comparaisons relatives, pas comme des mesures précises.

**Une mesure qui compte des articles.** L'indice ne pèse pas les articles selon leur portée, leur coût ou leurs effets. Il code le changement des règles, pas leur application. La règle qui code −1 toute obligation nouvelle tire les indices vers le négatif, et celle qui code +1 le durcissement d'une prestation sociale est discutable : d'autres lectures du libéralisme la coderaient autrement. Ces choix sont explicites et documentés, mais ils conditionnent les niveaux observés.

**Un périmètre limité aux lois et aux ordonnances.** Les décrets, qui portent une large part de l'action gouvernementale, et les amendements, qui permettraient de mesurer le rôle du Parlement, ont été collectés mais pas codés, là encore pour des raisons de coût. Les décisions budgétaires et les pratiques administratives échappent aussi à la mesure. Le bilan présenté est celui de la production législative, pas de l'ensemble des politiques publiques.

## Conclusion

Cet article demandait de quoi l'on parle quand on parle de macronisme, et proposait de le juger sur ses décisions plutôt que sur sa communication. Le codage de 20 859 articles de lois et d'ordonnances adoptés depuis 2017 donne une image plus nuancée que les deux lectures dominantes. Le macronisme législatif n'est pas un mouvement de libéralisation générale : le flux des décisions économiques encadre plus qu'il ne dérégule, de façon remarquablement stable d'un gouvernement à l'autre. Il n'est pas non plus un libéralisme autoritaire au sens strict. Son trait le plus net est un recul des libertés publiques, qui s'accentue après la perte de la majorité absolue en 2022, accompagné d'une ouverture modeste sur les questions de mœurs.

Ces résultats invitent à distinguer deux objets que le mot « macronisme » confond. Le premier est un ensemble de réformes libérales ciblées et très visibles, sur la fiscalité du capital ou le droit du travail, que les évaluations sectorielles documentent. Le second est la production législative ordinaire, dont l'orientation varie aussi avec les configurations parlementaires. Le bilan des politiques publiques d'Emmanuel Macron se lit dans le second autant que dans le premier, et ce bilan est moins libéral que l'image qu'en donnent ses partisans comme ses adversaires.

Ces conclusions restent provisoires. Elles reposent sur un petit modèle de langage et sur un seul codeur humain, et leur fiabilité est inférieure aux standards de l'analyse de contenu. Trois prolongements renforceraient la démonstration : un second codeur indépendant, un recodage avec un modèle plus grand, et l'extension du codage aux décrets, aux amendements et aux projets de loi initiaux, qui permettrait de comparer ce que l'exécutif proposait à ce que le Parlement a adopté.

### Déclaration sur l'usage de l'intelligence artificielle

Le codage des dispositions a été réalisé par le modèle Claude Haiku 5.5 d'Anthropic, selon le codebook et la procédure décrits plus haut. La rédaction de cette version de l'article a été assistée par Claude, à partir des résultats du dépôt du projet. L'auteur reste responsable du contenu, des choix de codage et de l'interprétation.

## Références

Chaque référence a été vérifiée en ligne le 13 décembre 2026. Le lien indique la page consultée pour la vérification.

- Adam, C., Hurka, S., Knill, C. et Steinebach, Y. (2019). *Policy Accumulation and the Democratic Responsiveness Trap*. Cambridge University Press. [Notice IDEAS](https://ideas.repec.org/b/cup/cbooks/9781108481199.html)
- Adcock, R. et Collier, D. (2001). Measurement Validity: A Shared Standard for Qualitative and Quantitative Research. *American Political Science Review*, 95(3), 529-546. [doi:10.1017/S0003055401003100](https://www.doi.org/10.1017/S0003055401003100)
- Amable, B. et Palombarini, S. (2021). *The Last Neoliberal: Macron and the Origins of France's Political Crisis*. Verso. [Présentation](https://newbooksnetwork.com/the-last-neoliberal)
- Bauer, M. W., Jordan, A., Green-Pedersen, C. et Héritier, A. (dir.) (2012). *Dismantling Public Policy: Preferences, Strategies, and Effects*. Oxford University Press. [Notice EUI](https://cadmus.eui.eu/handle/1814/25217)
- Bell, D. (2014). What Is Liberalism? *Political Theory*, 42(6), 682-715. doi:10.1177/0090591714535103
- Caughey, D. et Warshaw, C. (2016). The Dynamics of State Policy Liberalism, 1936-2014. *American Journal of Political Science*, 60(4), 899-913. doi:10.1111/ajps.12219
- Chamayou, G. (2018). *La société ingouvernable. Une généalogie du libéralisme autoritaire*. La Fabrique. [Compte rendu, Terrains/Théories](https://doaj.org/article/c928f64fe53e4069b3c05ac6ba1ddf19)
- Cole, A. (2019). *Emmanuel Macron and the Two Years that Changed France*. Manchester University Press. [Notice ORCA](https://orca.cardiff.ac.uk/id/eprint/122593)
- Dardot, P. et Laval, C. (2009). *La nouvelle raison du monde. Essai sur la société néolibérale*. La Découverte. [Recension, La Vie des idées](https://laviedesidees.fr/Genealogie-de-la-morale)
- Dolatabadi, H. (2025). Jupiterian Presidency and Representative Democracy: Presidential Authority between Symbolic Assertion and Sociopolitical Constraints under Macron. *French Politics, Culture & Society*, 43(2). doi:10.3167/fpcs.2025.430204
- Dutronc-Postel, P., Fabre, B., Lallemand, C., Loisel, N. et Puschnig, L. (2022). Effets redistributifs des mesures socio-fiscales du quinquennat 2017-2022 à destination des ménages. *Note IPP*, 81. Institut des politiques publiques.
- Egami, N., Hinck, M., Stewart, B. et Wei, H. (2023). Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning for Social Science Applications of Large Language Models. *Advances in Neural Information Processing Systems*, 36.
- Esping-Andersen, G. (1990). *The Three Worlds of Welfare Capitalism*. Princeton University Press. [Page de l'éditeur](https://press.princeton.edu/node/28277)
- France Stratégie (2021). *Comité d'évaluation des ordonnances travail. Rapport 2021*. [PDF](https://www.vie-publique.fr/files/rapport/pdf/283002.pdf)
- France Stratégie (2023). *Comité d'évaluation des réformes de la fiscalité du capital. Rapport final*. [Page de présentation](https://www.strategie-plan.gouv.fr/en/publications/committee-evaluation-capital-tax-reforms-final-report-committees-opinion)
- Freeden, M. (1996). *Ideologies and Political Theory: A Conceptual Approach*. Clarendon Press. [Notice Open Library](https://openlibrary.org/works/OL3289822W)
- Gilardi, F., Alizadeh, M. et Kubli, M. (2023). ChatGPT Outperforms Crowd Workers for Text-Annotation Tasks. *PNAS*, 120(30), e2305016120. doi:10.1073/pnas.2305016120
- Gougou, F. et Persico, S. (2017). A New Party System in the Making? The 2017 French Presidential Election. *French Politics*, 15, 303-321. doi:10.1057/s41253-017-0044-7
- Grimmer, J., Roberts, M. E. et Stewart, B. M. (2022). *Text as Data*. Princeton University Press.
- Grossman, E. et Guinaudeau, I. (2021). *Do Elections (Still) Matter? Mandates, Institutions, and Policies in Western Europe*. Oxford University Press.
- Hall, P. A. (1993). Policy Paradigms, Social Learning, and the State: The Case of Economic Policymaking in Britain. *Comparative Politics*, 25(3), 275-296. [PDF de l'auteur](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/hall/files/hall1993_paradigms.pdf)
- Halterman, A. et Keith, K. A. (2026). Codebook LLMs: Evaluating LLMs as Measurement Tools for Political Science Concepts. *Political Analysis*, 34, 188-204. doi:10.1017/pan.2025.10017
- Heseltine, M. et Clemm von Hohenberg, B. (2024). Large Language Models as a Substitute for Human Experts in Annotating Political Text. *Research & Politics*, 11(1). doi:10.1177/20531680241236239
- Hooghe, L. et Marks, G. (2018). Cleavage Theory Meets Europe's Crises: Lipset, Rokkan, and the Transnational Cleavage. *Journal of European Public Policy*, 25(1). [Notice EUI](https://cadmus.eui.eu/handle/1814/60052)
- Hooghe, L., Marks, G. et Wilson, C. J. (2002). Does Left/Right Structure Party Positions on European Integration? *Comparative Political Studies*, 35(8). [Notice Scilit](https://scilit.com/publications/8e7ce9d30d3d7cf992161ca44400dd0f)
- Jakobsen, M. L. F. et Mortensen, P. B. (2015). How Politics Shapes the Growth of Rules. *Governance*, 28(4). doi:10.1111/gove.12118
- Knill, C. (2013). The Study of Morality Policy: Analytical Implications from a Public Policy Perspective. *Journal of European Public Policy*, 20(3), 309-317. doi:10.1080/13501763.2013.761494
- Knill, C., Schulze, K. et Tosun, J. (2012). Regulatory Policy Outputs and Impacts: Exploring a Complex Relationship. *Regulation & Governance*, 6(4), 427-444. [Notice IDEAS](https://ideas.repec.org/a/wly/reggov/v6y2012i4p427-444.html)
- Krippendorff, K. (2018). *Content Analysis: An Introduction to Its Methodology* (4e éd.). Sage. [Page de l'éditeur](https://www.sagepub.com/en-us/nam/content-analysis/book258450)
- Lascoumes, P. et Le Galès, P. (2007). Introduction: Understanding Public Policy through Its Instruments. *Governance*, 20(1), 1-21. doi:10.1111/j.1468-0491.2007.00342.x
- Le Mens, G. et Gallego, A. (2025). Positioning Political Texts with Large Language Models by Asking and Averaging. *Political Analysis*, 33(3), 274-282. doi:10.1017/pan.2024.29
- Lührmann, A. et Lindberg, S. I. (2019). A Third Wave of Autocratization Is Here: What Is New about It? *Democratization*, 26(7). doi:10.1080/13510347.2019.1582029
- Mill, J. S. (1859). *On Liberty*. John W. Parker and Son. [Notice WorldCat](https://search.worldcat.org/title/2469480)
- Palier, B. (dir.) (2010). *A Long Goodbye to Bismarck? The Politics of Welfare Reform in Continental Europe*. Amsterdam University Press. [Notice OAPEN](https://library.oapen.org/handle/20.500.12657/34852)
- Palma, S. (2023). « En même temps »: How to Try to Reconcile the Irreconcilable. *Çédille*, 23, 123-134. doi:10.25145/j.cedille.2023.23.08
- Rouban, L. (2018). *Le paradoxe du macronisme*. Presses de Sciences Po.
- Sainte-Marie, J. (2021). Le projet idéologique du bloc élitaire. *Parlement\[s\]*, 35, 131-142.
- Thelen, K. (2014). *Varieties of Liberalization and the New Politics of Social Solidarity*. Cambridge University Press.
- Thomson, R. et al. (2017). The Fulfillment of Parties' Election Pledges: A Comparative Study on the Impact of Power Sharing. *American Journal of Political Science*, 61(3), 527-542. doi:10.1111/ajps.12313
- Törnberg, P. (2024). Best Practices for Text Annotation with Large Language Models. *Sociologica*, 18(2), 67-85. doi:10.6092/issn.1971-8853/19461
- Vogel, S. K. (2018). *Marketcraft: How Governments Make Markets Work*. Oxford University Press.
- Wilkinson, M. A. (2021). *Authoritarian Liberalism and the Transformation of Modern Europe*. Oxford University Press. [Notice LSE](https://researchonline.lse.ac.uk/113611)
- Ziems, C., Held, W., Shaikh, O., Chen, J., Zhang, Z. et Yang, D. (2024). Can Large Language Models Transform Computational Social Science? *Computational Linguistics*, 50(1), 237-291. doi:10.1162/coli\_a\_00502

### Points à contrôler par l'auteur

- L'usage du mot « macronisme » dans les médias et par les acteurs politiques est décrit en termes généraux. Aucun article de presse n'est cité, faute d'avoir pu en vérifier un.
- Pour Cole (2019) et France Stratégie (2023), seule la notice ou la page de présentation a été lue. L'article ne leur attribue rien au-delà de leur objet.
- Pour les ouvrages classiques (Mill, Esping-Andersen, Freeden, Dardot et Laval, Chamayou, Palier, Krippendorff), l'existence et l'édition ont été vérifiées en ligne, mais le texte n'a pas été relu.
- Pour Hooghe et Marks (2018), Hooghe, Marks et Wilson (2002), Jakobsen et Mortensen (2015) et Lührmann et Lindberg (2019), les pages des articles sont à compléter.
- Le fichier de références du dépôt contient encore des entrées marquées « À vérifier » qui ne sont pas reprises ici.
