# Codebook v0 — Le libéralisme des politiques publiques sous Emmanuel Macron (2017– )

Dec 7, 2026 · @Marc

## Avant-propos : utilisation de l'intelligence artificielle générative

Ce codebook a été élaboré avec l'assistance de l'intelligence artificielle générative (Claude, Anthropic). La question de recherche, les orientations du projet et les choix retenus sont les miens. L'outil a contribué à la structuration et à la formulation du texte, a proposé des options théoriques et méthodologiques que j'ai examinées, modifiées ou écartées, et a servi à vérifier une partie des références. Le code d'analyse sera développé avec l'assistance de Claude Code. Je relis, révise et valide chaque section, et j'assume l'entière responsabilité de l'exactitude et de la validité scientifique de ce document.

Demeurer maître de son propos face à des outils capables de rédiger à partir de quelques consignes exige une vigilance constante. Cette exigence fait pleinement partie du travail de recherche assistée.

## 1. Objet et question de recherche

Ce codebook mesure la direction et l'intensité des changements de politique publique adoptés en France depuis le 14 mai 2017, sur trois dimensions du libéralisme : économique, libertés publiques et sociétale. Il sert au codage humain comme au codage automatisé par un LLM.

**Question de recherche.** Dans quelle mesure les politiques adoptées sous les présidences d'Emmanuel Macron vont-elles dans un sens libéral, et ce sens est-il le même selon les dimensions et les périodes ?

**Ce que le codebook mesure**

- La direction du changement qu'introduit chaque disposition par rapport au droit antérieur : plus libéral, moins libéral, ou sans direction.
- Son intensité : simple ajustement, nouvel instrument ou changement de paradigme.
- Sa saillance, et quelques variables de contexte : type d'instrument, contrainte externe, domaine théoriquement contesté.

**Ce qu'il ne mesure pas**

- L'efficacité, l'opportunité ou la légitimité d'une mesure. « Libéral » est ici une catégorie analytique, pas un jugement de valeur.
- Les intentions affichées. On code ce que le texte fait juridiquement, pas ce qu'il annonce dans son titre ou son exposé des motifs.
- La mise en œuvre effective (décrets non pris, application réelle), traitée hors codebook.

## 2. Fondements théoriques : le libéralisme comme concept multidimensionnel

Le libéralisme ne désigne pas une position unique mais une famille de doctrines. L'approche morphologique de Freeden (1996) décrit les idéologies comme des configurations de concepts dont le sens dépend de leur agencement : le libéralisme articule notamment la liberté, l'individualité, le progrès et un pouvoir limité et responsable. Mesurer « le » libéralisme sur une seule échelle reviendrait à supposer que ces composantes varient ensemble. Or c'est précisément ce que notre recherche doit établir empiriquement, et non postuler.

La distinction entre libéralisme économique et libéralisme politique est ancienne. Dans l'Italie de l'entre-deux-guerres, Benedetto Croce opposait le *liberalismo*, éthique de la liberté et des institutions, au *liberismo*, doctrine du libre marché, et soutenait contre Luigi Einaudi que le premier n'impliquait pas le second (Croce et Einaudi, 1957). Le français ne dispose que d'un seul mot pour ces deux réalités, ce qui nourrit une bonne part de l'ambiguïté des débats sur le caractère « libéral » d'un gouvernement. Audier (2012) montre d'ailleurs que même le néolibéralisme, dès le colloque Lippmann de 1938, recouvre des courants hétérogènes.

La science politique comparée a tiré de ce constat des conséquences de mesure. Depuis Kitschelt (1994), l'espace de la compétition politique en Europe occidentale est décrit par au moins deux axes : un axe économique opposant l'État et le marché, et un axe socioculturel opposant positions libertaires et autoritaires. Hooghe, Marks et Wilson (2002) ont formalisé ce second axe sous le nom de GAL–TAN, aujourd'hui utilisé par la Chapel Hill Expert Survey. Benoit et Laver (2006) ont montré qu'une échelle gauche–droite unique fait perdre une information substantielle sur les positions. Notre codebook reprend cette logique multidimensionnelle et l'applique non plus aux programmes ou aux partis, mais aux décisions publiques elles-mêmes.

Nous scindons toutefois l'axe GAL–TAN en deux dimensions distinctes, car il fusionne deux objets que la théorie libérale sépare. Le premier est la protection de l'individu contre le pouvoir de contrainte de l'État : c'est la tradition de Montesquieu (1748) sur la limitation du pouvoir par le pouvoir, et de Constant (1819) sur la « liberté des modernes » comme jouissance paisible de l'indépendance privée garantie par des institutions. Le second est l'autonomie morale de l'individu dans ses choix de vie, que Mill (1859) fonde sur le principe de non-nuisance : la société ne peut contraindre un individu que pour empêcher un tort fait à autrui, jamais pour son propre bien. Un gouvernement peut élargir l'une tout en restreignant l'autre, par exemple en étendant les droits reproductifs tout en renforçant les pouvoirs de police. Agréger les deux dans un même score effacerait exactement le type de configuration que l'étude cherche à détecter.

Cette séparation rend aussi testable une thèse présente dans la littérature, celle du « libéralisme autoritaire ». Heller (1933) forge l'expression pour décrire, à la fin de la république de Weimar, un État qui se retire de l'économie tout en renforçant son autorité politique. Chamayou (2018) la réactualise pour analyser le néolibéralisme contemporain. Le codebook ne présuppose pas cette thèse : il permet de la confronter aux données, puisqu'elle prédit des directions opposées sur la dimension économique et sur la dimension des libertés publiques. Une configuration inverse, ou un alignement des trois dimensions, la réfuterait.

Enfin, la dimension économique ne peut pas être réduite à l'opposition naïve entre « plus d'État » et « moins d'État ». Les travaux sur l'ordolibéralisme et le néolibéralisme (Foucault, 2004 ; Dardot et Laval, 2009) montrent que le libéralisme économique contemporain n'est pas un laisser-faire : l'État y construit et entretient activement la concurrence. Il en découle une règle de codage importante : une mesure qui crée ou protège un marché concurrentiel est libérale même si elle ajoute des règles. De même, Hayek (1960) distingue les règles générales et abstraites, compatibles avec l'ordre libéral, des commandements spécifiques qui orientent les choix des agents. Cette distinction fonde notre traitement différencié des mesures générales et des interventions ciblées.

D'autres clivages structurent la vie politique française, comme l'intégration européenne, l'écologie ou la décentralisation. Ils ne sont pas codés comme des dimensions autonomes, car ce ne sont pas des dimensions du libéralisme en tant que tel. Leurs effets sont captés à travers les trois dimensions retenues, et signalés par des variables de contexte (contrainte européenne, domaine contesté) qui permettent de les isoler dans l'analyse.

## 3. Fondements théoriques : coder le changement, son intensité et sa saillance

L'unité d'observation est un *output* de politique publique, c'est-à-dire une décision de l'autorité publique, et non un *outcome* ou un impact. Knill, Schulze et Tosun (2012) montrent que la relation entre les deux est complexe et qu'il faut les mesurer séparément. Un bilan gouvernemental porte d'abord sur ce que le pouvoir a décidé ; ses effets économiques ou sociaux relèvent d'une autre enquête.

Nous codons la direction du changement par rapport au statu quo, et non le contenu absolu du droit. Un bilan est par définition une somme de changements : une mesure qui assouplit une réglementation très stricte va dans le sens libéral, même si le régime qui en résulte reste très encadré. Le niveau absolu de libéralisme du droit français est déjà mesuré par des indices existants, comme les indicateurs de l'OCDE sur la protection de l'emploi et sur la réglementation des marchés de produits, ou l'indice des libertés civiles de V-Dem. Ces indices serviront de validation externe. Les travaux sur le démantèlement des politiques publiques (Bauer, Jordan, Green-Pedersen et Héritier, 2012) justifient aussi ce choix : la libéralisation prend souvent la forme d'une suppression d'instruments ou d'un abaissement de leur intensité, ce qu'un codage de l'état du droit ne verrait pas.

L'intensité du changement s'appuie sur la typologie de Hall (1993). Hall distingue trois ordres de changement : le recalibrage d'un instrument existant (premier ordre), le remplacement ou la création d'un instrument (deuxième ordre), et la transformation de la hiérarchie des objectifs qui guident l'action publique dans un domaine (troisième ordre). Cette typologie offre une échelle ordinale théoriquement fondée et intelligible pour un codeur. Elle impose une contrainte : les changements de troisième ordre sont rares et souvent reconnus après coup, si bien que le niveau 3 doit être réservé aux cas où le texte modifie explicitement les objectifs d'une politique.

Toutes les décisions n'ont pas le même poids : sans pondération, un décret technique compterait autant qu'une réforme des retraites. Mayhew (1991) a montré qu'on pouvait identifier les « lois importantes » en croisant les jugements contemporains et rétrospectifs. Nous combinons deux mesures de la saillance. La première est codée (de 1 à 3) à partir du contenu du texte. La seconde est calculée automatiquement à partir des données parlementaires : nombre d'amendements déposés, durée des débats, scrutin public solennel, saisine du Conseil constitutionnel, recours au 49.3. Cette mesure objective échappe à la subjectivité du codeur et permet des analyses de robustesse.

Nous enregistrons enfin le type d'instrument mobilisé, selon la typologie de Hood (1983) : information, autorité, trésor et organisation. Le libéralisme ne concerne pas seulement l'ampleur de l'action publique mais aussi ses modalités. Un même objectif peut être poursuivi par une interdiction, une taxe, une subvention ou un service public, et ces choix n'ont pas la même signification au regard des distinctions de Hayek entre règles générales et commandements spécifiques.

Ce codebook est enfin conçu pour un codage par LLM, ce qui impose une exigence particulière de validité. Adcock et Collier (2001) distinguent le concept d'arrière-plan, c'est-à-dire l'ensemble des sens qu'un concept porte dans le débat, du concept systématisé, défini explicitement pour la mesure. Halterman et Keith (2026) montrent qu'un LLM, même muni d'un codebook, risque de produire des étiquettes qui reflètent sa compréhension générale du concept plutôt que la définition opérationnelle qu'on lui fournit. « Libéral » est un concept d'arrière-plan particulièrement chargé. C'est pourquoi les consignes au modèle ne lui demandent jamais si une mesure est « libérale » : elles lui demandent d'appliquer des critères précis, dimension par dimension, et de citer le passage du texte qui justifie chaque code.

## 4. Unités d'analyse et périmètre du corpus

L'unité de codage est la disposition : un article de loi, d'ordonnance ou de décret, ou un amendement. Une loi entière ne peut pas servir d'unité, car un même texte mêle souvent des mesures de sens opposés ; c'est le cas typique des lois de finances, qui contiennent des centaines de dispositions fiscales hétérogènes. Coder au niveau de l'article préserve cette information, et l'agrégation par loi, par gouvernement ou par période se fait ensuite par le calcul.

Le corpus est organisé en couches, parce que toutes les dispositions n'ont pas le même statut. Les textes adoptés mesurent ce qui a été décidé. La comparaison entre le projet de loi initial et le texte promulgué mesure ce que le Parlement a modifié, sans qu'il soit nécessaire de coder tous les amendements. Le projet mesure les politiques adoptées, non les intentions du gouvernement : les amendements adoptés figurent déjà dans les textes promulgués, et les autres amendements ne sont codés que sur un échantillon aléatoire, à titre descriptif (décision du 2026-12-08, DECISIONS D-016).

| Couche | Contenu | Ce qu'elle mesure |
| --- | --- | --- |
| 1. Cœur | Projets de loi initiaux et textes finaux (lois promulguées, ordonnances, décrets réglementaires), par article | Ce qui a été décidé, et l'effet du Parlement (écart initial–final) |
| 2. Description | Échantillon aléatoire des amendements | Le paysage des propositions, à titre descriptif seulement |

La période couvre les textes publiés à partir du 14 mai 2017. Chaque disposition est rattachée à un gouvernement (Philippe, Castex, Borne, Attal, Barnier, Bayrou, Lecornu) et à un régime majoritaire : majorité absolue (2017–2022), majorité relative (2022–2024), absence de majorité depuis la dissolution de 2024. Ce découpage est indispensable pour ne pas attribuer au président des compromis imposés par l'Assemblée.

Certaines dispositions sont exclues, parce qu'elles n'ont pas de contenu directionnel propre ou parce que les coder reviendrait à compter deux fois la même décision.

| Exclu | Raison |
| --- | --- |
| Lois autorisant la ratification de traités | Pas de contenu normatif interne codable ; le traité relève d'une autre analyse |
| Décrets portant publication d'un traité ou d'un accord | Même raison : ils rendent applicable en droit interne un engagement déjà pris (ajout v0.1) |
| Habilitations à légiférer par ordonnance | La substance est codée sur l'ordonnance elle-même |
| Ratifications d'ordonnances sans modification | Double compte de l'ordonnance |
| Codifications à droit constant, repérées par le titre du texte (« portant partie législative du code… », « portant réécriture du code… (partie législative) ») et écartées avant le codage (v0.2). Sont codés comme des réformes ordinaires : le code de la justice pénale des mineurs, qui a réformé le fond, et les textes mixtes dont le titre annonce aussi des modifications ou une transposition (v0.3) | Aucun changement du droit |
| Lois de règlement et d'approbation des comptes | Constat comptable, pas de décision de politique |
| Dispositions d'entrée en vigueur, de coordination, rédactionnelles ; demandes de rapport au Parlement ; réorganisations entre acteurs publics (v0.2) | Aucun effet propre ; codées « non pertinent » |

Pour un texte censuré en partie par le Conseil constitutionnel, on code la version promulguée. Pour un amendement, le statu quo de référence est le texte en discussion qu'il modifie, et non le droit en vigueur : on mesure ce que l'amendement aurait changé s'il avait été adopté.

## 5. Variables à coder

Chaque disposition reçoit un filtre de pertinence, trois couples direction–intensité (un par dimension), une saillance et des variables de contexte. Les variables principales sont validées par le codage humain ; les variables de contexte le sont sur un sous-échantillon.

**Pertinence : liste fermée (v0.4).** Est pertinente toute disposition qui change ce qu'un acteur peut, doit ou ne doit pas faire (droit, obligation, interdiction, pouvoir, prélèvement, dépense), même modestement : un délai, une définition, une procédure, un critère d'accès. Un changement modeste reçoit une saillance de 1 et, s'il a une direction, une intensité de 1. Un domaine contesté (§ 11) ou une expérimentation (règle 7) n'est pas un motif de non-pertinence. Seules sont non pertinentes les catégories du § 4 et de la règle 11 : ratification, habilitation, ratification d'ordonnance sans modification, codification à droit constant, entrée en vigueur, coordination, disposition rédactionnelle, mise à jour de référence, revalorisation par indexation, demande de rapport au Parlement, réorganisation entre acteurs publics, organisation interne des administrations et des juridictions, gestion de leurs agents (v0.5).

| Variable | Valeurs | Codée par | Validation humaine |
| --- | --- | --- | --- |
| Pertinence | oui / non | LLM | Oui |
| Direction économique | +1 / 0 / −1 / NC | LLM | Oui |
| Intensité économique | 0 à 3 | LLM | Oui |
| Direction libertés publiques | +1 / 0 / −1 / NC | LLM | Oui |
| Intensité libertés publiques | 0 à 3 | LLM | Oui |
| Direction sociétale | +1 / 0 / −1 / NC | LLM | Oui |
| Intensité sociétale | 0 à 3 | LLM | Oui |
| Saillance codée | 1 à 3 | LLM | Oui |
| Confiance | 1 à 3 | LLM | Oui (la sienne) |
| Saillance objective | indice calculé | Automatique (données parlementaires) | Non |
| Instrument (Hood) | information / autorité / trésor / organisation (plusieurs possibles) | LLM | Sous-échantillon |
| Contrainte externe | aucune / transposition UE / décision de justice / autre | LLM + métadonnées | Sous-échantillon |
| Domaine contesté | aucun / environnement / immigration / sanitaire / religion et laïcité / anti-discrimination / mineurs / autre | LLM | Sous-échantillon |
| Temporalité | permanente / temporaire / expérimentation | LLM | Sous-échantillon |
| Justification et extrait cité | texte libre (≤ 50 mots) + citation exacte | LLM | Lue en arbitrage |
| Thème (Comparative Agendas Project) | 21 grands thèmes | LLM, passe séparée | Sous-échantillon |

Deux conventions s'appliquent partout. « NC » (non concernée) signifie que la disposition ne touche pas la dimension ; « 0 » signifie qu'elle la touche sans direction nette, parce que ses effets se compensent ou restent indéterminés. L'intensité vaut 0 lorsque la direction est 0 ou NC, et 1 à 3 sinon. Une disposition non pertinente n'est pas codée sur les dimensions : toutes sont NC, d'intensité 0, et l'instrument reste vide.

L'instrument suit la typologie de Hood (1983), avec une ou plusieurs valeurs : **information** (communication, recommandation, publication, collecte de données) ; **autorité** (règle, interdiction, autorisation, obligation, sanction) ; **trésor** (impôt, subvention, prestation, dépense, exonération) ; **organisation** (création ou modification de services, d'organismes, d'effectifs, de procédures administratives).

## 6. Dimension économique

La dimension économique porte sur le partage entre l'État et le marché dans l'allocation des ressources et la coordination des activités économiques. Une disposition va dans le sens libéral lorsqu'elle étend le rôle du marché, de la concurrence et de la liberté contractuelle, ou réduit les prélèvements et la dépense publics. Elle va dans le sens non libéral lorsqu'elle étend l'allocation, la propriété ou l'encadrement publics.

Les catégories du Manifesto Project fournissent l'ancrage opérationnel de cette dimension (Werner, Lacewell et Volkens, 2015). Les catégories « libre entreprise », « orthodoxie économique » et « limitation de l'État-providence » correspondent au pôle libéral ; « régulation du marché », « planification », « économie contrôlée », « nationalisation » et « expansion de l'État-providence » au pôle non libéral. Reprendre ces catégories rend nos codes comparables aux mesures existantes des positions partisanes, et permet de confronter ce que les programmes annoncent à ce que les gouvernements décident.

Le traitement de la protection sociale suit Esping-Andersen (1990). La démarchandisation désigne le degré auquel un individu peut maintenir son niveau de vie indépendamment de sa participation au marché du travail. Une réforme qui durcit les conditions d'accès à une prestation, réduit son montant ou retarde son ouverture remarchandise le travail et va donc dans le sens libéral ; une réforme qui étend la couverture va dans le sens inverse. Ce codage ne préjuge ni de la justice ni de l'efficacité de ces réformes.

Deux règles découlent des fondements posés plus haut. Conformément à la tradition ordolibérale, une mesure qui crée ou protège un marché concurrentiel (ouverture à la concurrence, fin d'un monopole, renforcement du droit de la concurrence) est codée +1, même si elle ajoute des règles. Conformément à la distinction de Hayek, une baisse générale de prélèvement est codée +1, tandis qu'un avantage fiscal ciblé sur un secteur ou conditionné à un comportement est une intervention d'orientation, codée −1.

| Sens libéral (+1) | Sens non libéral (−1) |
| --- | --- |
| Baisse générale d'impôts ou de cotisations | Hausse de prélèvements ; nouvel impôt |
| Réduction d'une dépense ou d'un transfert | Nouvelle dépense, subvention ou aide sectorielle ; avantage fiscal ciblé |
| Assouplissement du droit du travail (licenciement, temps de travail, négociation d'entreprise) | Nouvelle protection de l'emploi ou des salariés |
| Ouverture à la concurrence, fin d'un monopole ou d'une profession réglementée, renforcement du droit de la concurrence | Nouvelle obligation ou interdiction pesant sur les entreprises (voir ci-dessous) |
| Privatisation, cession de participations publiques | Nationalisation, prise de participation, création d'opérateur public |
| Durcissement des conditions ou baisse d'une prestation sociale | Extension de la couverture ou hausse d'une prestation |
| Suppression d'un contrôle de prix ou d'un tarif réglementé | Encadrement ou plafonnement des prix (loyers, énergie) |
| Libéralisation des échanges et des investissements | Protectionnisme, contrôle des investissements étrangers |
| Simplification des obligations administratives des entreprises | Planification, programmation publique d'un secteur |

**Pièges fréquents**

- Une revalorisation automatique prévue par la loi (indexation) n'est pas une décision : elle est « non pertinente ». Un « coup de pouce » discrétionnaire au-delà de l'indexation est codé −1.
- Une norme environnementale contraignante est codée −1 et signalée en domaine contesté « environnement » (section 11).
- Une dépense de crise temporaire est codée selon son effet, avec la temporalité « temporaire » ; on ne réduit pas son intensité pour autant.
- Une mesure qui mêle baisse d'impôt et subvention est codée selon son effet dominant ; à défaut, 0 avec une confiance de 1.
- Une obligation nouvelle pesant sur des acteurs privés, même limitée (transmettre une information, accomplir une formalité, respecter un délai), est −1 d'intensité 1 ; un allègement de même nature (délai prolongé, formalité supprimée, envoi électronique admis) est +1 d'intensité 1. Une obligation faite à l'administration elle-même est NC (v0.2).
- Un allègement de prélèvement ou une aide réservé à un secteur, un territoire, une catégorie ou un événement est une aide publique ciblée : −1, intensité 1. Seule une baisse qui s'applique à tous est +1 (v0.2).
- Les pouvoirs de contrôle d'une autorité publique sur des activités économiques (accès aux locaux professionnels, communication de documents) se codent en économique (−1) seulement ; la dimension libertés publiques est réservée aux mesures qui visent des personnes (v0.2).
- Rappel : une mesure anti-discrimination qui impose des obligations aux employeurs est −1 en économique, en plus du +1 en sociétal (§ 8 et § 11).

**Exemples d'ancrage** (formulations stylisées ; les textes réels correspondants sont exclus de l'échantillon de test)

| Disposition | Direction | Intensité | Raison |
| --- | --- | --- | --- |
| Barème plafonnant les indemnités pour licenciement sans cause réelle et sérieuse | +1 | 2 | Nouvel instrument qui réduit le coût de la rupture du contrat |
| Remplacement de l'impôt sur la fortune par un impôt limité au patrimoine immobilier | +1 | 2 | Changement d'instrument, baisse générale du prélèvement |
| Report de l'âge légal d'ouverture des droits à la retraite | +1 | 1 | Recalibrage paramétrique qui retarde l'accès à une prestation |
| Ouverture du transport ferroviaire de voyageurs à la concurrence | +1 | 2 | Fin d'un monopole, création d'un marché |
| Plafonnement temporaire des tarifs de l'énergie pour les ménages | −1 | 2 | Encadrement des prix, temporalité « temporaire » |
| Rachat par l'État de la totalité du capital d'un énergéticien | −1 | 2 | Extension de la propriété publique |
| Crédit d'impôt réservé à un secteur industriel désigné | −1 | 1 | Avantage ciblé qui oriente l'investissement |

## 7. Dimension libertés publiques

La dimension libertés publiques porte sur la relation entre l'individu et le pouvoir de contrainte de l'État : police, justice pénale, police administrative, surveillance. Une disposition va dans le sens libéral lorsqu'elle limite ce pouvoir, renforce les garanties qui l'encadrent ou étend les libertés civiles. Elle va dans le sens non libéral lorsqu'elle étend les prérogatives de contrainte, allège leur contrôle ou restreint l'exercice d'une liberté.

Cette dimension procède de la tradition du constitutionnalisme libéral. Montesquieu (1748) fait de la limitation du pouvoir par le pouvoir la condition de la liberté politique, et Constant (1819) définit la liberté des modernes comme la sûreté de l'indépendance privée face à l'autorité. En droit français, cette exigence trouve une traduction directe dans l'article 66 de la Constitution, qui fait de l'autorité judiciaire la gardienne de la liberté individuelle. C'est pourquoi le codebook accorde une importance particulière aux garanties procédurales : transférer un pouvoir de contrainte du juge vers l'administration va dans le sens non libéral, même si la mesure de fond reste identique.

Le principe de non-nuisance de Mill (1859) fixe une limite essentielle à cette dimension. Pour la théorie libérale, protéger autrui contre un tort est une fonction légitime de l'État. Une nouvelle infraction qui réprime une atteinte à des tiers (violences, escroqueries, harcèlement) n'est donc pas, en elle-même, une restriction libérale : elle est codée NC sur cette dimension. Elle n'est codée −1 que si elle restreint l'exercice d'une liberté civile (expression, réunion, association) ou si elle réduit des garanties procédurales. Sans cette règle, toute l'activité pénale serait mécaniquement codée comme non libérale.

L'indice des libertés civiles de V-Dem servira de point de comparaison externe pour cette dimension.

| Sens libéral (+1) | Sens non libéral (−1) |
| --- | --- |
| Renforcement du contrôle du juge, des droits de la défense, des voies de recours | Pouvoirs administratifs sans autorisation préalable du juge (assignations, perquisitions, fermetures de lieux) |
| Limitation d'un pouvoir de police ou d'une durée de privation de liberté | Allongement d'une garde à vue, d'une détention ou d'une rétention |
| Encadrement plus strict de la surveillance et des fichiers ; protection des données face à l'État | Nouvelles techniques de surveillance (algorithmes, drones, fichiers, interceptions) |
| Élargissement des libertés d'expression, de réunion, d'association, de culte, d'aller et venir | Nouvelle restriction ou condition posée à ces libertés |
| Fin d'un régime d'exception ; contrôle parlementaire ou juridictionnel renforcé | Création, prolongation ou banalisation d'un régime d'exception |
| Renforcement de la transparence et du contrôle de l'action administrative | Restriction de l'accès aux documents ou du contrôle de l'administration |

**Pièges fréquents**

- Une infraction protégeant des tiers est NC, sauf si elle restreint une liberté civile ou des garanties (voir ci-dessus).
- Les droits des personnes sous le contrôle de l'État, étrangers compris (rétention, recours, assignation), sont codés normalement. Seuls les critères d'admission sur le territoire relèvent du domaine contesté « immigration » (section 11).
- Les mesures sanitaires restrictives sont codées −1 sur cette dimension (NC en sociétal, sauf effet propre) et signalées en domaine contesté « sanitaire », avec leur temporalité.
- Les mesures de protection visant spécifiquement les mineurs (par exemple une restriction d'accès à un service) sont NC aussi sur cette dimension et signalées en domaine contesté « mineurs ».
- Une mesure qui présente une restriction comme une protection (« pour la sécurité de tous ») est codée d'après ce qu'elle permet à l'État de faire, non d'après sa justification.
- Une obligation ou un contrôle pesant sur l'activité d'une entreprise se code en économique seulement (NC ici), sauf s'il touche une liberté civile : données personnelles, expression, vie privée (v0.5).

**Exemples d'ancrage** (formulations stylisées ; les textes réels correspondants sont exclus de l'échantillon de test)

| Disposition | Direction | Intensité | Raison |
| --- | --- | --- | --- |
| Transfert dans le droit commun de mesures administratives réservées jusque-là à l'état d'urgence | −1 | 2 | Nouveaux instruments permanents sans autorisation préalable du juge |
| Autorisation de l'usage de drones de captation d'images par les forces de l'ordre | −1 | 2 | Nouvelle technique de surveillance |
| Conditionnement des subventions aux associations à la signature d'un contrat d'engagement | −1 | 2 | Nouvelle condition posée à la liberté d'association |
| Allongement de la durée maximale de rétention administrative | −1 | 1 | Recalibrage d'une durée de privation de liberté |
| Obligation de présenter un justificatif sanitaire pour accéder à certains lieux | −1 | 2 | Nouvelle restriction ; domaine contesté « sanitaire », temporaire |
| Création d'un recours juridictionnel contre une mesure administrative jusque-là non contestable | +1 | 2 | Nouvelle garantie procédurale |
| Nouvelle circonstance aggravante pour des violences conjugales | NC | 0 | Protection de tiers (principe de non-nuisance) |

## 8. Dimension sociétale

La dimension sociétale porte sur l'autonomie morale des individus dans leurs choix de vie : corps, sexualité, procréation, famille, fin de vie, consommation personnelle, mœurs. Une disposition va dans le sens libéral lorsqu'elle élargit l'éventail des choix permis ou reconnaît également des modes de vie différents. Elle va dans le sens non libéral lorsqu'elle impose ou privilégie une conception particulière de la vie bonne, ou interdit un comportement qui ne nuit qu'à son auteur.

Le fondement principal est à nouveau le principe de non-nuisance de Mill (1859), qui rejette à la fois le moralisme juridique, c'est-à-dire l'usage du droit pour imposer une morale, et le paternalisme, c'est-à-dire la contrainte exercée sur un individu pour son propre bien. Rawls (1993) prolonge cette exigence par l'idée de neutralité de l'État libéral à l'égard des conceptions raisonnables du bien. Dans les mesures de l'espace politique, cette dimension correspond au pôle « GAL » de Hooghe, Marks et Wilson (2002), opposé aux valeurs traditionnelles.

La frontière avec la dimension libertés publiques est la suivante. Les libertés publiques concernent les moyens dont l'État dispose pour contraindre, surveiller ou punir, et les libertés civiles qu'il garantit, y compris l'expression religieuse. La dimension sociétale concerne le contenu moral des règles qui encadrent la vie privée. Une même disposition peut toucher les deux : la pénalisation d'un comportement privé est codée −1 en sociétal pour son contenu, et −1 en libertés publiques si elle crée en outre de nouveaux pouvoirs de contrôle.

Mill exclut explicitement les enfants du principe de non-nuisance, et la théorie libérale admet largement la protection des mineurs. Les mesures de protection visant spécifiquement les mineurs sont donc codées NC sur cette dimension et signalées en domaine contesté « mineurs ».

| Sens libéral (+1) | Sens non libéral (−1) |
| --- | --- |
| Extension des droits reproductifs et des choix de procréation | Restriction de ces droits |
| Reconnaissance juridique égale de formes de famille, de couple ou d'identité | Privilège accordé à une forme de famille ou d'identité |
| Ouverture de choix en fin de vie | Restriction de ces choix |
| Dépénalisation ou allègement de la répression d'un comportement sans tort à autrui | Nouvelle interdiction ou pénalisation d'un comportement sans tort à autrui |
| Simplification des démarches d'état civil (nom, prénom, mention du sexe) | Obligation de se conformer à une norme de comportement ou d'apparence |
| Renforcement de l'égalité de traitement et de la lutte contre les discriminations | Paternalisme : contrainte sur un adulte pour son propre bien |

**Pièges fréquents**

- Une restriction justifiée par un tort important à des tiers n'est pas du paternalisme : elle est NC sur cette dimension.
- La constitutionnalisation d'un droit déjà reconnu est +1 avec une intensité 1 : elle consolide sans élargir les choix.
- Une mesure anti-discrimination est +1 en sociétal ; si elle impose des obligations aux employeurs, elle est aussi −1 en économique, et signalée en domaine contesté « anti-discrimination ».
- Les restrictions à l'expression religieuse relèvent des libertés publiques, pas de cette dimension (domaine contesté « religion et laïcité »).

**Exemples d'ancrage** (formulations stylisées ; les textes réels correspondants sont exclus de l'échantillon de test)

| Disposition | Direction | Intensité | Raison |
| --- | --- | --- | --- |
| Ouverture de l'assistance médicale à la procréation aux couples de femmes et aux femmes seules | +1 | 2 | Élargissement des choix de procréation par l'extension d'un dispositif |
| Allongement du délai légal d'interruption volontaire de grossesse | +1 | 1 | Recalibrage d'un paramètre existant |
| Inscription dans la Constitution de la liberté de recourir à l'IVG | +1 | 1 | Consolidation d'un droit existant |
| Création d'un droit à une aide à mourir encadrée | +1 | 3 | Changement des objectifs de la politique de fin de vie |
| Simplification de la procédure de changement de prénom | +1 | 1 | Allègement d'une contrainte d'état civil |
| Nouvelle interdiction d'une pratique privée entre adultes consentants | −1 | 2 | Moralisme juridique |
| Restriction de l'accès des mineurs à un service numérique pour leur protection | NC | 0 | Protection des mineurs ; domaine contesté « mineurs » |

## 9. Règles de décision transversales

Ces douze règles s'appliquent à toutes les dimensions et priment sur l'intuition du codeur, humain ou LLM.

1. **Coder l'effet juridique, pas l'affichage.** Le titre, l'exposé des motifs ou l'exposé sommaire d'un amendement ne sont pas des preuves : seul compte ce que le dispositif permet, impose ou interdit.
2. **Le statu quo est la référence.** Pour un texte adopté, c'est le droit en vigueur la veille ; pour un amendement, c'est le texte en discussion qu'il modifie.
3. **Chaque dimension est codée séparément.** NC si la disposition ne la touche pas, 0 si elle la touche sans direction nette. Une disposition pertinente touche au moins une dimension (+1, −1 ou 0) ; si les trois sont NC, elle est non pertinente (v0.2).
4. **Effets opposés dans une même dimension.** On code l'effet dominant ; si aucun ne domine, 0 avec une confiance de 1 et un commentaire.
5. **Amendement de suppression.** Sa direction est l'inverse de celle de la disposition qu'il supprime, ce qui suppose de lire l'article visé. Le texte de l'article supprimé n'étant pas fourni au codeur, on code 0 (intensité 0) sur la ou les dimensions que l'article visé semble toucher, NC sur les autres, avec une confiance de 1, et on le signale dans la justification (D-020).
6. **Abrogation.** Supprimer un instrument est un changement à part entière, codé selon sa propre direction : supprimer un impôt est +1, supprimer une garantie procédurale est −1. Le texte de l'article abrogé, tiré de la base LEGI, est fourni au codeur quand il existe (v0.2).
7. **Mesures temporaires et expérimentations.** Direction et intensité sont codées normalement ; la temporalité est notée à part.
8. **Contraintes externes.** Une transposition de directive ou une mise en conformité avec une décision de justice est codée normalement et signalée dans la variable « contrainte externe ».
9. **Coder à l'aveugle.** Ni l'auteur, ni le groupe politique, ni le gouvernement, ni la date, ni ce que l'on sait du débat public autour du texte n'entrent dans le codage. Le titre montré au LLM est privé de son en-tête « Nature n° … du … » ; les dates citées dans le corps du texte restent.
10. **Renvoi à un décret.** Une disposition qui pose un principe et renvoie ses modalités à un décret est codée sur ce qu'elle fixe elle-même ; le décret sera codé à part.
11. **Application mécanique.** Une revalorisation par indexation, une mise à jour de référence, une coordination, une demande de rapport au Parlement ou une réorganisation entre acteurs publics (transfert de compétences ou de biens entre administrations ou collectivités, gouvernance d'un organisme public), y compris l'organisation interne des administrations et des juridictions (composition, élections internes, procédures internes) et la gestion de leurs agents (congés, carrière, rémunération), est « non pertinente » (v0.2 pour les deux derniers cas, v0.5 pour l'organisation interne et les agents). En revanche, un pouvoir d'une autorité publique sur des personnes privées (information, contrôle, sanction) n'est jamais une réorganisation entre acteurs publics, et étendre une règle existante à de nouvelles personnes est pertinent (intensité 1, recalibrage du périmètre ; v0.5).
12. **En cas de doute.** Confiance 1 et commentaire ; ne jamais compléter le texte par des suppositions sur ce qu'il « veut dire ».

Une question reste ouverte pour la v1 : les états législatifs annexés aux lois de finances (répartition des crédits par mission) ne sont pas codés dans cette version. Seuls les articles de ces lois sont codés, notamment les mesures fiscales. Une mesure des variations de crédits pourrait être ajoutée à partir des données budgétaires, hors codage textuel.

## 10. Échelles d'intensité et de saillance

L'intensité traduit les trois ordres de changement de Hall (1993) ; la saillance distingue l'ajustement technique de la réforme majeure.

| Intensité | Ordre de Hall | Critère | Exemple générique |
| --- | --- | --- | --- |
| 0 | — | Direction 0 ou NC | — |
| 1 | Premier ordre | Recalibrage d'un instrument existant : taux, seuil, durée, montant, périmètre | Modification d'un taux d'imposition |
| 2 | Deuxième ordre | Création, suppression ou remplacement d'un instrument | Création d'un nouveau régime juridique |
| 3 | Troisième ordre | Modification explicite des objectifs ou de la logique d'ensemble d'un domaine ; usage rare, toujours justifié en commentaire | Passage d'un système à un autre dans tout un domaine |

| Saillance codée | Critère |
| --- | --- |
| 1 | Technique ou ciblée : public restreint ou aspect secondaire d'une politique |
| 2 | Sectorielle : modification visible pour un secteur ou une catégorie importante de la population |
| 3 | Majeure : réforme structurante touchant une large partie de la population ou un principe fondamental |

| Confiance | Critère |
| --- | --- |
| 1 | Doute sérieux ; effets opposés sans effet dominant ; texte insuffisant pour coder |
| 2 | Application d'une règle qui demande une interprétation |
| 3 | Texte clair, règle applicable sans hésitation |

La saillance objective est calculée au niveau du texte, puis attribuée à chacun de ses articles. Elle combine le nombre d'amendements déposés, la durée des débats en séance, l'existence d'un scrutin public solennel, la saisine du Conseil constitutionnel et le recours au 49.3. La saillance codée, elle, distingue les articles d'un même texte ; les deux mesures sont donc complémentaires.

L'indice de base d'une dimension *d* sur une période *p* (gouvernement, année) est la moyenne pondérée des changements codés, où *s* est la direction, *k* l'intensité et *w* le poids de saillance de la disposition *i*. Les analyses de robustesse font varier la pondération (section 11).

```latex
I_{d,p} = \frac{\sum_{i \in p} s_{i,d} \, k_{i,d} \, w_i}{\sum_{i \in p} w_i}
```

## 11. Domaines contestés et analyses de robustesse

Dans certains domaines, la théorie libérale elle-même ne permet pas de dire sans débat quelle direction est libérale. Plutôt que de trancher ces débats par une convention silencieuse, le codebook applique une règle par défaut, signale la disposition comme relevant d'un domaine contesté, et prévoit une variante de codage. Les conclusions de l'étude ne seront tenues pour solides que si elles résistent à ces variantes.

L'environnement en offre l'exemple le plus net. Une norme qui contraint les entreprises réduit leur liberté économique, mais la théorie économique libérale admet depuis Pigou (1920) que l'État corrige les externalités, et Coase (1960) montre que la définition des droits de propriété peut elle-même produire un marché. L'immigration divise de même la philosophie libérale entre l'universalisme des droits, qui plaide pour l'ouverture (Carens, 2013), et la souveraineté d'une communauté politique sur son appartenance (Walzer, 1983). Les mesures sanitaires restrictives peuvent être défendues par le principe de non-nuisance lui-même, puisque la contagion est un tort fait à autrui. La laïcité à la française est conçue par ses défenseurs comme une garantie de la liberté de conscience, ce qui rend discutable le codage de certaines restrictions de l'expression religieuse.

| Domaine | Codage par défaut | Variante de robustesse |
| --- | --- | --- |
| Environnement | Contrainte sur les entreprises : −1 en économique | Instruments de marché (taxe, quotas) codés 0 ; ou domaine exclu |
| Immigration (critères d'admission) | Restriction : −1 en libertés publiques ; ouverture : +1 | Domaine exclu |
| Sanitaire et santé publique | Restriction : −1 en libertés publiques ; NC en sociétal sauf effet propre | Codé NC quand la mesure vise à empêcher la transmission à des tiers |
| Religion et laïcité | Restriction de l'expression religieuse : −1 en libertés publiques | Codé 0 |
| Anti-discrimination | +1 en sociétal ; −1 en économique si obligations pour les employeurs | Économique codé NC |
| Mineurs | Protection : NC en sociétal et en libertés publiques | Codé −1 en sociétal |

Une disposition reçoit un seul domaine contesté. Si deux domaines se recouvrent, on retient le plus spécifique, celui qui explique la direction du code, et l'on cite l'autre dans la justification. « Autre » désigne un domaine contesté hors liste, à nommer dans la justification.

**Analyses de robustesse prévues**

1. Exclure toutes les dispositions des domaines contestés, puis appliquer leurs variantes de codage.
2. Faire varier la pondération : sans pondération, saillance codée, saillance objective, intensité seule.
3. Exclure les dispositions soumises à une contrainte externe, pour isoler les choix propres du gouvernement.
4. Estimer séparément chaque régime majoritaire (2017–2022, 2022–2024, depuis 2024).
5. Corriger les estimations issues du LLM à l'aide de l'échantillon codé à la main (section 12).
6. Comparer les tendances aux indices externes : OCDE (protection de l'emploi, réglementation des marchés de produits) et V-Dem (libertés civiles).

## 12. Protocole de validation humaine à codeur unique

La validation repose sur un seul codeur humain, le chercheur. Krippendorff (2018) distingue trois formes de fiabilité : la stabilité (un même codeur reproduit-il ses codes dans le temps ?), la reproductibilité (des codeurs différents aboutissent-ils aux mêmes codes ?) et l'exactitude (les codes correspondent-ils à un standard connu ?). Avec un seul codeur, la reproductibilité entre humains ne peut pas être établie, et cette limite sera déclarée. Le protocole mesure en revanche la stabilité, par un test-retest, et l'accord entre le LLM et le codage humain de référence.

Deux biais menacent un codeur unique qui est aussi l'auteur des hypothèses. Le premier est le biais de confirmation : savoir qu'un texte date de tel gouvernement peut orienter le code dans le sens attendu. Le second est le biais d'automatisation : voir la réponse du LLM avant de coder pousse à s'y aligner. Le protocole neutralise les deux en masquant les métadonnées qui révèlent l'auteur, la date ou le gouvernement, et en ne montrant jamais la réponse du modèle avant que le code humain soit fixé. Lors de l'arbitrage des désaccords, le code initial à l'aveugle est conservé tel quel : seul lui sert au calcul des mesures d'accord.

La séparation entre un ensemble de mise au point et un ensemble de test suit la logique de l'apprentissage supervisé. Si le prompt et le codebook étaient ajustés sur les mêmes textes que ceux qui servent à les évaluer, la performance mesurée serait optimiste. Le codebook est donc gelé et versé avant l'évaluation sur l'ensemble de test, qui n'est jamais consulté pendant la mise au point.

Enfin, un bon accord moyen ne suffit pas. Egami, Hinck, Stewart et Wei (2023) montrent que des étiquettes produites par un modèle peuvent biaiser les analyses en aval, même avec une exactitude de 80 à 90 %, si leurs erreurs sont corrélées aux variables d'intérêt. C'est pourquoi le protocole cherche spécifiquement les erreurs systématiques par gouvernement, par période et par dimension, et prévoit de corriger les estimations finales avec leur méthode (*design-based supervised learning*), qui combine les codes du LLM et l'échantillon codé à la main.

| Échantillon | Taille | Usage | Moment |
| --- | --- | --- | --- |
| Mise au point | 150 (hors pilote) | Comparer LLM et humain, corriger le codebook et le prompt | Avant le gel du codebook |
| Test | 400, stratifié | Évaluation finale du LLM | Après le gel |
| Retest | 60, tirés du test | Stabilité intra-codeur | Au moins deux semaines après le test |
| Audit de production | 2 à 3 % des codes + divergences entre deux passages | Contrôle continu | Pendant le codage complet |

| Mesure | Seuil visé |
| --- | --- |
| Alpha de Krippendorff intra-codeur (retest) | ≥ 0,80 |
| Alpha de Krippendorff LLM–humain | ≥ 0,80 ; entre 0,667 et 0,80, conclusions provisoires seulement (Krippendorff, 2018) |
| Erreurs graves (+1 codé −1 ou l'inverse) | Moins de 2 % des dispositions |
| Écart d'accord entre gouvernements ou périodes | Aucune différence significative |

Le schéma ci-dessous résume l'enchaînement des étapes.

&#91;embedded content: protocole de validation · boucle de mise au point, puis évaluation\]

La boucle de mise au point se répète jusqu'à ce que les seuils soient atteints ; le test, le retest et l'arbitrage n'interviennent qu'après le gel du codebook.

## 13. Format de sortie attendu du LLM

Le modèle répond par un objet JSON unique par disposition, validé par un schéma avant enregistrement. L'extrait cité et la justification viennent en premier : le modèle doit ancrer son raisonnement dans le texte avant de produire ses codes, ce qui réduit le recours à sa compréhension générale du mot « libéral ».

```json
{
  "id": "identifiant de la disposition",
  "extrait_cite": "citation exacte du passage décisif",
  "justification": "50 mots au plus (limite stricte), qui renvoient aux règles du codebook",
  "pertinent": true,
  "motif_non_pertinent": null,
  "dimensions": {
    "economique": {"direction": 1, "intensite": 2},
    "libertes_publiques": {"direction": "NC", "intensite": 0},
    "societale": {"direction": "NC", "intensite": 0}
  },
  "saillance": 2,
  "instrument": ["autorite"],
  "contrainte_externe": "aucune",
  "domaine_conteste": "aucun",
  "temporalite": "permanente",
  "confiance": 3
}
```

| Champ | Valeurs autorisées |
| --- | --- |
| motif\_non\_pertinent | null, ratification, habilitation, ratification\_ordonnance, codification, coordination, indexation, autre |
| direction | −1, 0, 1, "NC" |
| intensite | 0 à 3 (0 si direction 0 ou NC) |
| saillance, confiance | 1 à 3 |
| instrument | une ou plusieurs valeurs parmi information, autorite, tresor, organisation |
| contrainte\_externe | aucune, transposition\_ue, decision\_justice, autre |
| domaine\_conteste | aucun, environnement, immigration, sanitaire, religion\_laicite, anti\_discrimination, mineurs, autre |
| temporalite | permanente, temporaire, experimentation |

Chaque enregistrement conserve aussi l'identifiant exact du modèle, la version du codebook et la date du codage, ajoutés par le script et non par le modèle.

## 14. Limites connues

Toute opérationnalisation du libéralisme reste contestable. Le choix de trois dimensions, la frontière entre libertés publiques et sociétal, et les règles retenues pour les domaines contestés sont des décisions théoriques, et non des constats. Les analyses de robustesse permettent de savoir si les conclusions en dépendent, mais pas de faire disparaître ces choix. Le codebook doit donc être lu comme une définition explicite et discutable, ce qui vaut mieux qu'une définition implicite.

Le dispositif ne voit que les décisions prises. Bachrach et Baratz (1962) ont montré que le pouvoir s'exerce aussi par les non-décisions, c'est-à-dire par ce qui n'est jamais inscrit à l'agenda. Une réforme abandonnée avant dépôt, ou un décret d'application jamais publié, échappe à la mesure. Le codage de la couche des préférences révélées atténue cette limite sans la lever.

Coder le changement par rapport au statu quo rend les périodes difficiles à comparer lorsque les circonstances diffèrent fortement. Une crise sanitaire ou énergétique suscite des interventions que la plupart des gouvernements auraient adoptées, quelle que soit leur orientation. L'indice mesure des choix en partie contraints par le contexte ; la variable de temporalité et la comparaison avec d'autres pays, hors du périmètre de ce codebook, permettent seulement de le nuancer.

L'attribution des décisions au pouvoir exécutif devient fragile après 2024. Sans majorité, de nombreux textes résultent de compromis, et certaines propositions de loi d'origine parlementaire sont soutenues ou combattues par le gouvernement sans qu'il en soit l'auteur. La comparaison entre projet initial et texte promulgué et la périodisation par régime majoritaire limitent ce problème sans le résoudre.

La validation repose sur un codeur unique, ce qui interdit de mesurer la reproductibilité entre humains. Le codage par LLM ajoute ses propres risques. Les modèles évoluent et sont retirés, ce qui impose d'archiver toutes les réponses avec l'identifiant exact du modèle. Plusieurs études ont aussi relevé des orientations politiques dans les réponses des grands modèles de langage (par exemple Motoki, Pinho Neto et Rodrigues, 2024). La recherche de biais systématiques par période et par dimension vise directement ce risque.

## 15. Journal des versions

Toute modification du codebook est consignée ici avec sa raison, puis reportée dans le fichier `codebook/codebook.yaml` du dépôt et dans `DECISIONS.md`. La version 1.0 est gelée, et marquée par une étiquette Git, avant toute évaluation sur l'échantillon de test.

| Version | Date | Changement | Raison |
| --- | --- | --- | --- |
| v0 | 7 décembre 2026 | Première version : trois dimensions, échelles, règles, domaines contestés, protocole de validation | Rédaction initiale |
| v0 | 8 décembre 2026 | Suppression de la couche « préférences révélées » et de l'avis du gouvernement | Le projet mesure les politiques adoptées (D-016) |
| v0.1 | 9 décembre 2026 | Sanitaire en libertés publiques ; obligations des entreprises ; mineurs NC en libertés publiques ; amendements de suppression ; échelle de confiance ; instrument de Hood ; priorité entre domaines contestés ; titres sans en-tête ; pilote hors validation ; exclusion des décrets de publication des traités | Ambiguïtés relevées au pilote, tranchées par le chercheur (D-020) |
| v0.2 | 9 décembre 2026 | Codifications repérées par le titre ; texte des articles abrogés fourni ; pertinence = au moins une dimension touchée ; demandes de rapport et réorganisations publiques non pertinentes ; petites obligations et allègements (intensité 1) ; aides ciblées −1 ; contrôles sur les entreprises en économique | Désaccords de la mise au point, tranchés par le chercheur (D-025) |
| v0.3 | 9 décembre 2026 | Code de la justice pénale des mineurs et textes mixtes codés ; décrets d'application d'une codification codés ; consigne des 50 mots renforcée ; citation possible du texte abrogé joint | Points ouverts de la v0.2, tranchés par le chercheur (D-026) |
| v0.4 | 9 décembre 2026 | Pertinence définie par une liste fermée ; petits changements pertinents (intensité et saillance 1) ; domaines contestés et expérimentations jamais non pertinents | Désaccords de pertinence du 2e tour, tranchés par le chercheur (D-029) |
| v0.5 | 9 décembre 2026 | Règle 11 étendue à l'organisation interne des administrations et à la gestion de leurs agents ; pouvoirs sur des personnes privées et extension d'une règle à de nouvelles personnes toujours pertinents ; obligations des entreprises codées en économique seulement | Erreurs de Haiku au 3e tour que Sonnet et le chercheur évitent, tranchées par le chercheur (D-035) |
| v1.0 | 9 décembre 2026 | Gel : règles de la v0.5 inchangées, étiquette Git `codebook-v1.0`. Les seuils de la section 12 n'étant pas atteints après trois tours, le gel est décidé par le chercheur, et les scores obtenus seront publiés tels quels | Fin de la mise au point (D-036) |

## 16. Références

Les références suivies d'un lien ont été vérifiées en ligne le 7 décembre 2026. Les autres sont citées de mémoire : leurs pages et éditions sont à contrôler avant toute citation dans un texte.

- Adcock, R. et Collier, D. (2001). Measurement Validity: A Shared Standard for Qualitative and Quantitative Research. *American Political Science Review*, 95(3), 529–546.
- Audier, S. (2012). *Néo-libéralisme(s). Une archéologie intellectuelle*. Paris : Grasset.
- Bachrach, P. et Baratz, M. S. (1962). Two Faces of Power. *American Political Science Review*, 56(4), 947–952.
- Bauer, M. W., Jordan, A., Green-Pedersen, C. et Héritier, A. (dir.) (2012). *Dismantling Public Policy: Preferences, Strategies, and Effects*. Oxford University Press. [Notice](https://cadmus.eui.eu/entities/publication/4718ba40-7d13-5251-8bcc-d00de54c83a1/full)
- Benoit, K. et Laver, M. (2006). *Party Policy in Modern Democracies*. Londres : Routledge.
- Bevan, S. (2019). Gone Fishing: The Creation of the Comparative Agendas Project Master Codebook. Dans F. Baumgartner, C. Breunig et E. Grossman (dir.), *Comparative Policy Agendas*. Oxford University Press.
- Carens, J. (2013). *The Ethics of Immigration*. Oxford University Press.
- Chamayou, G. (2018). *La société ingouvernable. Une généalogie du libéralisme autoritaire*. Paris : La Fabrique.
- Coase, R. H. (1960). The Problem of Social Cost. *Journal of Law and Economics*, 3, 1–44.
- Constant, B. (1819). *De la liberté des Anciens comparée à celle des Modernes*.
- Croce, B. et Einaudi, L. (1957). *Liberismo e liberalismo* (P. Solari, éd.). Milan et Naples : Ricciardi.
- Dardot, P. et Laval, C. (2009). *La nouvelle raison du monde. Essai sur la société néolibérale*. Paris : La Découverte.
- Egami, N., Hinck, M., Stewart, B. M. et Wei, H. (2023). Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning for Social Science Applications of Large Language Models. *Advances in Neural Information Processing Systems*, 36. [Article](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d862f7f5445255090de13b825b880d59-Abstract.html)
- Esping-Andersen, G. (1990). *The Three Worlds of Welfare Capitalism*. Princeton University Press.
- Foucault, M. (2004). *Naissance de la biopolitique. Cours au Collège de France, 1978-1979*. Paris : Gallimard et Seuil.
- Freeden, M. (1996). *Ideologies and Political Theory: A Conceptual Approach*. Oxford : Clarendon Press.
- Hall, P. A. (1993). Policy Paradigms, Social Learning, and the State. *Comparative Politics*, 25(3), 275–296. [DOI](https://doi.org/10.2307/422246)
- Halterman, A. et Keith, K. A. (2026). Codebook LLMs: Evaluating LLMs as Measurement Tools for Political Science Concepts. *Political Analysis*, 34, 188–204. [DOI](https://doi.org/10.1017/pan.2025.10017)
- Hayek, F. A. (1960). *The Constitution of Liberty*. University of Chicago Press.
- Heller, H. (1933). Autoritärer Liberalismus? *Die Neue Rundschau*, 44, 289–298.
- Hood, C. (1983). *The Tools of Government*. Londres : Macmillan.
- Hooghe, L., Marks, G. et Wilson, C. J. (2002). Does Left/Right Structure Party Positions on European Integration? *Comparative Political Studies*, 35(8), 965–989.
- Kitschelt, H. (1994). *The Transformation of European Social Democracy*. Cambridge University Press.
- Knill, C., Schulze, K. et Tosun, J. (2012). Regulatory Policy Outputs and Impacts: Exploring a Complex Relationship. *Regulation & Governance*, 6(4), 427–444. [DOI](https://doi.org/10.1111/j.1748-5991.2012.01150.x)
- Krippendorff, K. (2018). *Content Analysis: An Introduction to Its Methodology* (4e éd.). Thousand Oaks : Sage.
- Mayhew, D. R. (1991). *Divided We Govern: Party Control, Lawmaking, and Investigations, 1946–1990*. Yale University Press.
- Mill, J. S. (1859). *On Liberty*.
- Montesquieu (1748). *De l'esprit des lois*.
- Motoki, F., Pinho Neto, V. et Rodrigues, V. (2024). More Human than Human: Measuring ChatGPT Political Bias. *Public Choice*, 198, 3–23.
- Pigou, A. C. (1920). *The Economics of Welfare*. Londres : Macmillan.
- Rawls, J. (1993). *Political Liberalism*. Columbia University Press.
- Walzer, M. (1983). *Spheres of Justice*. New York : Basic Books.
- Werner, A., Lacewell, O. et Volkens, A. (2015). *Manifesto Coding Instructions* (5e éd.). Berlin : WZB.
