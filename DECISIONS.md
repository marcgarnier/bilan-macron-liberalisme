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

## 2026-12-22 — Portrait géant en feuilles, à l'ouverture et à la fin (D-071)

- **Session** : 28d
- **Contexte** : le chercheur veut une animation « encore plus spectaculaire ».
- **Décision** :
  1. L'ouverture remplace la presse : la caméra descend du ciel sur un Paris en papier qui se
     déplie, et une nuée de feuilles s'assemble en portrait géant. Une feuille = un article adopté ;
     le mur prend le plus grand rectangle possible, les feuilles en trop volent autour.
  2. Chaque feuille a deux faces. Le doigt ou la souris les retourne, un clic retourne tout le mur.
     Au verso de l'ouverture : « ? ».
  3. Le bilan reprend le même mur : il se retourne et montre le verdict calculé (`var verdict`),
     jamais écrit dans le dessin. Les balances, avec les parts par domaine, viennent juste après.
  4. Le portrait est la photo déjà utilisée (`site/photos/question.png`), réduite à une case par
     feuille, sans retouche du visage.
- **Limites** : les monuments sont des dessins stylisés, sans plan réel de Paris. La fluidité n'a pu
  être comparée qu'à la version précédente, sur un ordinateur occupé ; aucun essai sur un vrai téléphone.
- **Conséquences** : `site/js/feuilles.js` (type `fresque`), `site/js/maquette.js`,
  `site/js/decors.js`, `site/js/recit.js`, `site/index.qmd`, `tests/test_site_recit.py`.

## 2026-12-22 — « On entend souvent dire… » (D-070)

- **Session** : 28c
- **Contexte** : le chercheur veut, au début du récit, rappeler que Macron est souvent dit
  « libéral, voire ultralibéral », avec des articles de presse ou du web.
- **Décision** :
  1. Un écran juste après la question et avant « Non. » : un kiosque à journaux d'où sortent cinq
     titres réels, chacun relié à son article. La question avec le portrait reste la couverture.
  2. Articles retenus seulement si la page a pu être ouverte et son titre, sa date et son sens
     relus (consultation du 2026-12-22) : Politis (2018), Révolution Permanente (2018),
     The Conversation (2022), Public Sénat (2018), Le Vent Se Lève (2017, republié par L'Intégrale).
  3. Un avis contraire est cité à côté : Contrepoints (2024), qui décrit ce refrain et le conteste.
  4. La page dit que ce sont des exemples choisis, pas un comptage de la presse.
  5. Les titres sont composés dans la mise en page du site, jamais avec le logo ni la maquette du journal.
- **Limites** : Le Monde, Le Figaro, Libération, L'Humanité, Slate et d'autres refusent la lecture
  automatique ; ils ne sont donc pas cités. Les titres retenus viennent surtout de médias
  critiques, et emploient plus souvent « néolibéral » que « libéral ».
- **Conséquences** : `site/index.qmd`, `site/js/decors.js` (scène `kiosque`), `site/js/recit.js`,
  `site/theme.scss`, `tests/test_site_recit.py`.

## 2026-12-22 — Accueil en maquette animée (D-069)

- **Session** : 28b
- **Contexte** : le chercheur veut de vraies animations, plus créatives, « pas juste des photos ou
  des points qui bougent ».
- **Décision** :
  1. Les points deviennent des feuilles de papier (une par article) dans une maquette en 3D au
     rendu imprimé : traits d'encre, ombres en trame, couleurs du site. Une scène par étape : une
     presse sort la une, un tampon frappe « Non. », un mur avance et recule entre chacun et l'État,
     une machine trie, trois piles se construisent, un convoi passe sur les années, trois balances
     donnent le bilan.
  2. Les effectifs dessinés viennent toujours de `boussole.csv` et `evolution.csv`. Dans les
     balances seulement, une feuille vaut un article sur cent du domaine (dit à l'écran).
  3. Les décors (usine, caméra, barrière, maisons) rappellent le sujet et ne portent aucun
     résultat. La scène du mur reprend les mots de la page : liberté de chacun, pouvoir de l'État.
  4. La maquette s'efface derrière le texte ; un clic refait frapper le tampon ou sauter les
     feuilles. Le titre de la une est lu dans la page.
  5. Optimisation : position des feuilles calculée une fois par image par la carte graphique,
     raccord des scènes dans un fil séparé, définition réduite sur appareil lent.
- **Options écartées** : bibliothèque 3D (poids, dépendance) ; vidéos ou images de synthèse
  (lourdes, sans lien avec les données).
- **Justification** : un objet familier (balance, tri, mur) s'explique tout seul ; chiffres, textes
  et règles ne changent pas.
- **Conséquences** : `site/js/feuilles.js`, `maquette.js`, `decors.js` remplacent `points.js` ;
  `recit.js`, `theme.scss`, `index.qmd`, tests. Sans WebGL 2 ou avec les animations réduites, la
  page simple reste en place.
- **Remplace** : D-065 et D-068 pour le dessin des scènes ; leurs autres points restent.

## 2026-12-22 — Animations de l'accueil refaites (D-068)

- **Session** : 28b
- **Contexte** : le chercheur demande des animations bien meilleures et optimisées. Avant, les
  points changeaient de place au hasard et leur mouvement était collé à la molette : passages
  brouillés, souvent arrêtés à mi-chemin ; le chargement bloquait la page près d'une seconde.
- **Décision** :
  1. Le défilement choisit la scène ; le mouvement va ensuite toujours au bout. Interrompu, il
     repart de la position et de la vitesse de chaque point.
  2. Chaque point garde son identité : il va vers une place proche, dans son groupe, puis dans son
     domaine. Les articles « libéraux » de l'économie sont les mêmes points d'une scène à l'autre.
  3. Le fond change de couleur par un front en demi-teinte, parti du disque du domaine quand il
     est à l'écran ; titres révélés mot à mot, chiffres à rouleaux, courbes qui se tracent.
  4. Optimisation : appariement dans un fil de calcul séparé, photos décodées hors du fil
     principal, images préparées pendant les temps morts, 30 images par seconde au repos,
     définition réduite sur appareil lent. Toujours sans bibliothèque.
- **Options écartées** : bibliothèque d'animation (poids, dépendance) ; défilement détourné
  (gêne la lecture et l'accessibilité).
- **Justification** : un point suivi des yeux rend les passages compréhensibles ; les chiffres et
  les effectifs dessinés ne changent pas.
- **Conséquences** : `site/js/points.js`, `site/js/recit.js`, `site/theme.scss`, tests. Sans
  WebGL ou avec les animations réduites, la page simple reste en place.
- **Remplace** : D-065 pour l'enchaînement des scènes seulement.

## 2026-12-22 — Définitions par domaine déplacées dans la Méthode (D-067)

- **Session** : 28b
- **Contexte** : le chercheur demande de retirer de l'accueil l'écran « Trois domaines, trois
  questions » et de le mettre dans la méthode.
- **Décision** : les trois définitions du codebook (texte inchangé) et la mention « ni un
  compliment, ni une critique » passent dans `site/methode.qmd`, section 1. L'accueil nomme les
  trois domaines en une phrase, avec un lien vers ces définitions ; chaque chapitre garde sa
  question simple.
- **Justification** : récit plus court, sans perdre l'ordre « expliquer avant d'utiliser ».
- **Conséquences** : `site/index.qmd`, `site/methode.qmd`, `site/theme.scss`, tests du site.
- **Remplace** : D-060 et D-066 pour la place des définitions seulement.

## 2026-12-22 — Accueil guidé pas à pas et tableau de 100 mesures (D-066)

- **Session** : 28b
- **Contexte** : le chercheur juge le récit difficile à suivre, les trois dimensions étant citées
  avant d'être présentées ; il demande aussi un tableau défilant, mesures libérales d'un côté et
  non libérales de l'autre.
- **Décision** :
  1. Ordre : question, réponse courte, le mot « libéral » et les trois domaines, ce qui a été lu
     (lecture, tri, classement), un chapitre par domaine, gouvernements, 100 mesures, bilan.
     Aucune notion ne sert avant d'être expliquée ; « indice » n'apparaît qu'au chapitre des
     gouvernements, « dimension » devient « domaine ». Les définitions du codebook sont inchangées.
  2. Tableau de 100 mesures à l'échelle de l'ensemble : le nombre de lignes par domaine et par
     sens est proportionnel aux articles codés (plus fort reste), hors articles sans direction.
  3. Choix par la règle des mesures marquantes déjà en place (confiance, intensité, saillance),
     une fois par article ; textes réservés à la validation humaine exclus.
  4. Quatre articles écartés (`site.mesures.tableau.ecartes`), car la justification de l'IA
     contredit son propre code : JORFARTI000036526065, 000042665457, 000048678306, 000054707029.
     Leurs codes ne sont pas modifiés.
  5. Noms et raisons rédigés pour le site (`site/exemples/tableau_mesures.yml`) à partir du code,
     de sa justification et de l'extrait ; à relire par le chercheur.
- **Justification** : un lecteur sans connaissance préalable doit pouvoir suivre ; des proportions
  respectées évitent qu'une liste choisie à la main donne une fausse impression.
- **Conséquences** : `site/index.qmd`, `site/js/recit.js`, `site/theme.scss`,
  `src/site/donnees.py`, `src/site/mesures.py`, `config.yaml`, `tests/test_site_recit.py`.
  Écarter ces quatre articles est une intervention manuelle : elle touche les exemples affichés,
  pas les proportions ni les résultats.

## 2026-12-22 — Accueil : récit dessiné par les articles (D-065)

- **Session** : 28
- **Contexte** : le chercheur veut un vrai site-récit, avec un graphisme aussi fort que celui
  du site modèle (ou-va-largent.fr).
- **Décision** : l'accueil devient une suite de scènes plein écran. Un point = un article
  adopté ; les mêmes points dessinent le portrait, le mot « Non. », puis se rangent en disques
  et en colonnes par année. Fond de couleur par dimension, règle graduée des chapitres en bas.
  Le style imprimé (D-058) est gardé ; aucune image du site modèle n'est reprise.
- **Exemples** : les six exemples (D-061, D-062) sont inchangés mais placés dans le chapitre
  de leur dimension, donc un fichier par dimension.
- **Données** : seuls les totaux déjà publiés (`boussole.csv`, `evolution.csv`) servent à
  placer les points. Un point ne désigne aucun article précis : rien des échantillons de
  validation n'est révélé. Les articles sans direction nette ne sont pas dans les colonnes.
- **Repli** : sans JavaScript, sans WebGL ou avec les animations réduites, la page simple
  reste entière et lisible.
- **Conséquences** : `site/index.qmd`, `site/js/points.js` (sans bibliothèque),
  `site/js/recit.js`, `site/theme.scss`, `src/site/mesures.py`. Remplace la mise en page de
  l'accueil de D-058 et la place des exemples de D-060.

## 2026-12-12 — Image de partage : bas à gauche libre (D-064)

- **Session** : 27
- **Contexte** : X affiche le nom du site dans une étiquette posée en bas à gauche de
  l'aperçu, qui cachait le mot « libéral ».
- **Décision** : la question est un peu plus petite et remonte ; le bas à gauche de l'image
  reste vide (vérifié par un test).
- **Conséquence** : un lien déjà partagé garde l'ancien aperçu tant que X ne l'a pas relu ;
  pour un nouveau partage, ajouter un paramètre neuf à l'adresse (`?v=3`).

## 2026-12-12 — Image de partage en JPEG léger (D-063)

- **Session** : 27
- **Contexte** : avec le portrait tramé, l'image de partage en PNG pesait 465 Ko ; WhatsApp
  n'affiche pas l'aperçu d'un lien dont l'image dépasse environ 300 Ko.
- **Décision** : l'image est écrite en JPEG (`site/donnees/partage.jpg`, qualité 82, environ
  160 Ko) ; un test vérifie qu'elle reste sous 250 Ko.
- **Conséquence** : le nom du fichier change, ce qui force aussi les applications à
  recharger l'image.

## 2026-12-12 — Explication « En clair » sous chaque exemple de l'accueil (D-062)

- **Session** : 27
- **Contexte** : le chercheur trouve les extraits de loi difficiles à comprendre seuls.
- **Décision** : chaque exemple de l'accueil reçoit une explication en mots simples, écrite
  pour le site (`site.mesures.exemples_accueil`, config.yaml) et relue par le chercheur.
  Elle redit ce que fait l'article et pourquoi le code de l'IA le range dans ce sens, selon
  la règle du codebook ; elle ne change aucun code et ne juge pas la mesure. Le texte de
  loi reste affiché en dessous, en plus petit.
- **Conséquence** : le site signale que ces explications ont été écrites pour lui.

## 2026-12-12 — Exemples de l'accueil choisis par le chercheur (D-061)

- **Session** : 27
- **Contexte** : les premiers articles de la règle automatique (D-060) n'étaient pas
  parlants (abrogations, changements de montants). Les lois les plus connues (séparatisme,
  sécurité globale, SILT, asile-immigration 2018, retraites) contiennent des articles des
  échantillons de validation : leurs codes restent cachés jusqu'au retest.
- **Décision** : le chercheur choisit un article par dimension et par sens
  (`site.mesures.exemples_accueil`), parmi ceux qu'admet la règle des mesures marquantes
  (adopté, pertinent, confiance 3, extrait retrouvé, hors validation, sens du code) ;
  `src.site.mesures` refuse tout autre article. Le site le dit sous les exemples.
- **Conséquence** : remplace la sélection automatique de D-060 pour l'accueil seulement ;
  les pages Dimensions gardent la règle de D-050. À revoir après le retest.

## 2026-12-12 — Accueil : définition du codebook et exemples marquants (D-060)

- **Session** : 27
- **Contexte** : le chercheur veut, à la place de la phrase « libéral décrit une direction,
  pas un jugement », la définition retenue par le codebook, une courte section d'exemples
  libéraux et non libéraux, et retirer de l'accueil le chapitre des articles recodés à
  l'aveugle (gardé sur « Données et code »).
- **Décision** : le chapitre « La définition » reprend le codebook (section 2 : trois
  dimensions séparées ; sections 6 à 8 : sens libéral et non libéral de chacune), en
  abrégé, sans changer ses règles. Le chapitre « Des exemples » montre, pour chaque
  dimension et chaque sens, le premier article de la règle des mesures marquantes (D-050),
  écrit par `src.site.mesures` dans `site/exemples/_exemples_accueil.md` (versionné).
  Le portrait de ce chapitre passe en haut de « Données et code ».
- **Conséquence** : aucun exemple choisi à la main ; les exemples de l'accueil sont toujours
  les premiers de ceux des pages Dimensions.

## 2026-12-12 — Image de partage avec un portrait en fond (D-059)

- **Session** : 27
- **Contexte** : le chercheur veut, sur l'image de partage, la question et une photo de
  Macron en fond (remplace la présentation de D-056, qui n'avait que la question).
- **Décision** : la question reste seule, sans la réponse, en grand sur quatre lignes à
  gauche, sans étiquette ni adresse (le lien partagé affiche déjà l'adresse) ; le
  portrait en demi-teinte de la question du récit (`site/photos/question.png`) est posé à
  droite sur un disque de points Ben-Day, sans que le texte couvre le visage.
- **Conséquence** : l'image dépend du portrait versionné dans `site/photos/` ; sans lui,
  elle reste lisible avec le seul texte.

## 2026-12-12 — Style imprimé : papier, demi-teinte, trame Ben-Day (D-058)

- **Session** : 27
- **Contexte** : le chercheur demande de reprendre le style de son site personnel
  (marcgarnier.github.io : papier blanc, Times New Roman, filets fins) avec un style de
  journal imprimé (demi-teinte, points Ben-Day, détourage) et des photos de Macron dont il
  détient les droits.
- **Décision** : le thème sombre (D-054) est remplacé par un papier clair (#f4f1ea, grain
  SVG léger), de l'encre (#1a1d1e) et un bleu d'encre (#2338b0) ; Times New Roman pour le
  texte, Archivo très gras pour les chiffres d'affiche ; double filet sous le bandeau.
  Six portraits (sur sept fournis) sont détourés localement par rembg (modèle bria-rmbg,
  meilleur que u2net sur les mains et les profils) puis tramés en demi-teinte noire
  (`src/site/photos.py`) ; la trame bleue Ben-Day est dessinée en CSS derrière eux. La
  photo de boxe n'est pas utilisée : elle pourrait se lire comme un commentaire. Les
  originaux ne sont pas versionnés ; les crédits figurent sur « Données et code ».
  Couleurs des dimensions : #2338b0, #c45200, #00906a (contraste et daltonisme testés).
- **Conséquence** : la mention de copyright incrustée dans une photo est retirée de
  l'image et reprise dans les crédits ; rembg reste hors des dépendances du projet (le
  script se lance avec `uv run --with "rembg[cpu]"`), la CI ne régénère pas les photos.

## 2026-12-12 — Site : menu simplifié, fiabilité fusionnée dans « Données et code » (D-057)

- **Session** : 26 (suite)
- **Contexte** : le chercheur juge le menu trop chargé.
- **Décision** : menu réduit à Accueil, La méthode, Dimensions, Gouvernements, Données et
  code. La page « Fiabilité et limites » est fusionnée en tête de « Données et code » (mêmes
  ancres, liens du site redirigés) ; les définitions de la méthode du glossaire y sont
  reprises (« Les mots de la méthode ») ; la page Glossaire (mots de la fabrique de la loi
  compris) et la page Démo (données fictives de la session 08, avec `donnees.demo`) sont
  supprimées. L'explorateur et le jeu restent en ligne, hors menu, atteints depuis la fin
  du récit d'accueil et les pages Dimensions.
- **Justification** : choix du chercheur (2026-12-12) ; le code supprimé reste dans
  l'historique Git.
- **Conséquences** : `site/_quarto.yml`, `site/donnees.qmd`, liens de toutes les pages,
  `src/site/donnees.py`, `config.yaml` (`graine_demo` retirée), tests. La liste des pages
  de `docs/livrables.md` est dépassée sur ce point.
- **Remplace** : en partie D-053 (pages Fiabilité et Glossaire séparées).

## 2026-12-12 — Site : image de partage du lien (Open Graph) (D-056)

- **Session** : 26 (suite)
- **Contexte** : partagé sur Discord, le lien du site n'affichait qu'un titre et une phrase.
- **Décision** : image 1200 × 630 au style du récit, avec la seule question choisie par le
  chercheur (« Macron était-il vraiment libéral ? »), sans la réponse (le chercheur l'a
  retirée le jour même : le lecteur la découvre sur le site), écrite par `src.site.partage` lors de
  `src.site.donnees` (donc recalculée par la CI) dans `site/donnees/partage.png` ; balises
  Open Graph et Twitter déclarées dans `site/_quarto.yml` (`site-url`, `image`). Polices
  woff2 du site lues par fontTools, ce qui ajoute la dépendance `brotli`. Adresse publique
  centralisée dans `config.yaml` (`site.url`). Description de l'accueil reformulée autour de
  la même question.
- **Justification** : demande du chercheur ; aucun chiffre tapé à la main (D-049).
- **Conséquences** : `src/site/partage.py`, `src/site/donnees.py`, `config.yaml`,
  `pyproject.toml`, `uv.lock`, `site/_quarto.yml`, `site/index.qmd` ; test
  `test_image_de_partage`.

## 2026-12-12 — Site : ouverture du récit par la question et une réponse courte (D-055)

- **Session** : 26 (suite)
- **Contexte** : le chercheur veut une ouverture plus accrocheuse : « Macron est-il un
  président libéral ? » puis, au défilement, « Non, pas d'après… ».
- **Décision** : premier chapitre « Emmanuel Macron est-il un président libéral ? » (au
  présent : son mandat court jusqu'en 2027) ; deuxième chapitre « En bref » : un mot
  géant (« Non. », « Oui. » ou « Ça dépend. »), une phrase (« Pas d'après les lois adoptées
  sous sa présidence. ») et le détail par dimension. Le mot et le détail sont calculés par
  `src.site.donnees.accroche` à partir du même verdict que `reponse` (D-049), jamais tapés.
- **Justification** : demande du chercheur ; la réponse porte sur les lois de la période, pas
  sur la personne, et renvoie au chapitre « Le mot » (« libéral » décrit une direction, pas
  un jugement) pour garder la neutralité.
- **Conséquences** : `site/index.qmd`, `site/theme.scss`, `src/site/donnees.py`, test
  `test_accroche_suit_le_verdict`.

## 2026-12-11 — Site : refonte visuelle sur le modèle, récit plein écran et thème sombre (D-054)

- **Session** : 26
- **Contexte** : le chercheur juge que le site des sessions 21 à 25 (thème Quarto clair, en
  colonne) n'a pas l'allure du modèle qu'il avait désigné (ou-va-largent.fr : récit plein
  écran, fond sombre, très gros caractères).
- **Options envisagées** : (a) thème sombre seul ; (b) accueil en récit plein écran et thème
  sombre partout ; (c) site entièrement refait hors Quarto.
- **Décision** : (b), choix du chercheur (2026-12-11). Accueil en chapitres plein écran
  (frise des chapitres en bas, repère en haut, chiffres qui défilent, grille de 100 points
  par dimension, graphique par gouvernement), construit par `site/js/recit.js` sur des
  chiffres écrits par Quarto ; thème sombre pour toutes les pages ; trois polices libres
  (SIL OFL) servies par le site (`site/polices/`) : Archivo, Instrument Serif, Geist Mono.
  Palette : fond `#0a0e22`, texte `#f5f0e6`, lien `#f2b880` ; dimensions bleu ciel
  `#56B4E9`, orange `#E69F00`, vert `#009E73` (Okabe et Ito, contraste ≥ 5,6:1 sur le
  fond, distinctes pour les trois daltonismes). Le ton militant et les images du modèle ne
  sont pas repris. Grille de points : non libéral plein, sans direction pointillé, libéral
  creux, pour ne pas dépendre de la couleur.
- **Justification** : demande du chercheur ; accessibilité (WCAG AA, daltonisme, animations
  coupées par `prefers-reduced-motion`, tout reste lisible sans JavaScript) ; aucun chiffre
  tapé à la main (D-049) ; aucune police chargée depuis un serveur tiers.
- **Conséquences** : `config.yaml` (palette), `site/theme.scss`, `site/polices/polices.css`
  (Quarto ne réécrit pas les chemins `url()` du thème), `site/index.qmd`, `site/js/recit.js`,
  couleurs des graphiques ; tests `tests/test_site_recit.py`. Le premier rendu Quarto réel
  (1.11.9) a révélé qu'une apostrophe droite entre deux variables `{{< var >}}` d'une même
  ligne casse la lecture des variables : apostrophe typographique sur ces lignes (5 pages).
- **Remplace** : la palette claire de D-022.

## 2026-12-11 — Site : fiabilité et limites, glossaire, données et code (D-053)

- **Session** : 25
- **Contexte** : la page « Fiabilité » doit montrer l'accord IA–humain, les biais et la
  robustesse ; les codes du chercheur (`validation/test.xlsx`) et les réponses de l'IA sont
  locaux, alors que la CI reconstruit le site sans eux.
- **Options envisagées** : (a) relire le rapport de validation Markdown ; (b) recalculer
  depuis les données locales vers des fichiers versionnés ; (c) se limiter aux alphas de
  `article/_variables.yml`.
- **Décision** : (b). `src.site.fiabilite` (non relancé par la CI) écrit dans
  `site/fiabilite/` des agrégats seulement : accord brut et alpha par variable avec un IC à
  95 % par bootstrap des articles (graine et répétitions de `validation.bootstrap`),
  matrices de confusion des sens, indice IA et indice chercheur sur les mêmes articles,
  accord selon la confiance de l'IA (couples article × dimension touchés par au moins un
  des deux codeurs, pour ne pas gonfler l'accord par les « non touchée » communs), biais par
  dimension, gouvernement et type (même calcul que le rapport). `src.site.donnees` (relancé
  par la CI) en tire les phrases de la page par règle, et calcule `robustesse.csv` (indice
  d'ensemble de chaque variante, agrégé exactement comme l'indice de base ; la variante
  « sens seul », sur une autre échelle, n'est pas tracée mais compte dans la phrase).
  Référence à citer tirée de `CITATION.cff` (« s. d. » tant qu'il n'a pas de
  `date-released`). Le glossaire ne contient aucun chiffre de résultat.
- **Justification** : aucun chiffre tapé à la main (D-049) ; publier des agrégats ne révèle
  aucun code d'article de l'échantillon (D-052) ; dire sans détour que l'accord n'atteint
  pas le seuil et que l'IA penche légèrement vers le sens non libéral.
- **Conséquences** : après le retest ou un nouveau codage, relancer
  `uv run python -m src.site.fiabilite` puis committer `site/fiabilite/`. Pages
  `fiabilite.qmd`, `glossaire.qmd`, `donnees.qmd` ; tests `tests/test_site_fiabilite.py`.

## 2026-12-11 — Site : explorateur des textes et jeu « À vous de coder » (D-052)

- **Session** : 24.
- **Contexte** : l'explorateur montre, texte par texte, les codes, l'extrait cité et la
  justification de l'IA (`docs/livrables.md`) ; ces réponses ne sont que dans les données
  locales, que la CI n'a pas. La règle de D-050 (masquer tout texte ou dossier qui contient
  un article du pilote, de l'ancrage ou de la validation) masque 293 textes sur 1 049, soit
  74 % des articles codés.
- **Options envisagées** (masquage) : même règle jusqu'au retest ; masquer les seuls
  articles de validation ; tout afficher.
- **Décision** : (1) choix du chercheur (2026-12-11) : même règle que D-050 jusqu'au retest.
  Les textes concernés restent listés (titre, date, effectifs) sans aucun code ; le réglage
  `site.explorateur.retest_fait` les rouvre après le retest. (2) `src.site.explorateur` écrit
  des JSON versionnés dans `site/corpus/` : la liste des textes, un fichier par texte non
  masqué (chargé à la demande) et le paquet du jeu ; la CI ne les recalcule pas.
  (3) Paquet du jeu, règle fixe (`site.jeu`) : articles adoptés, pertinents, confiance 3,
  extrait cité retrouvé, non masqués, qui touchent une seule dimension avec un sens net,
  de 80 à 1 000 caractères ; un article par texte ; tirage par graine ; autant de mesures
  dans chaque sens pour une dimension (au plus 8). Le jeu dit « vous avez codé comme
  l'IA », pas « bonne réponse ». (4) Pages en JavaScript sans bibliothèque
  (`site/js/`), et non en OJS : logique testable hors Quarto, données chargées à la
  demande ; textes de l'IA et des lois insérés comme texte, jamais comme HTML (test).
- **Justification** : protection du retest et du codage à l'aveugle (CLAUDE.md) ;
  neutralité (paquet équilibré, rappel qu'il ne dit rien des proportions réelles) ;
  aucun chiffre tapé à la main (effectifs lus dans les fichiers).
- **Conséquences** : avant le retest, le paquet du jeu est mince (2 mesures sociétales).
  Après le retest, passer `site.explorateur.retest_fait` à `true`, relancer
  `uv run python -m src.site.explorateur` et committer `site/corpus/`. Les réponses de
  l'IA ainsi publiées (extrait, justification) sont versionnées dans le dépôt public, en
  plus des JSONL attachés aux releases.

## 2026-12-11 — Site : page gouvernement par gouvernement (D-051)

- **Session** : 23.
- **Contexte** : page « Gouvernements » (`docs/livrables.md`) : de Philippe à Lecornu, avec
  le régime majoritaire ; la CI construit le site sans les données brutes.
- **Décision** : (1) frise lue dans `config.yaml` (gouvernements : fin exclue ;
  législatures : fin incluse) ; une période en cours s'arrête, sur la frise, au 31 décembre
  de la dernière année du corpus et est marquée « en cours ». (2) Trois dimensions par
  gouvernement et par régime majoritaire, lues dans `analysis/indices/indices.csv`
  (variante de base). (3) Comparaison des régimes construite par règle : chaque régime est
  comparé à la majorité absolue (XVe législature) ; un écart n'est dit « net » que si les
  deux IC à 95 % ne se chevauchent pas (règle prudente) ; un régime sous
  `site.effectif_min` articles n'est pas comparé. La page rappelle qu'une coïncidence dans
  le temps n'est pas une cause, et que les articles publiés pendant la dissolution viennent
  de textes adoptés avant elle ou d'ordonnances. (4) Une fiche par gouvernement
  (`site/exemples/_gouvernements.md`, écrite par `src.site.donnees`, versionnée, à jour
  vérifiée par un test), Lecornu I compris (aucun article pertinent). (5) Échelle
  automatique des graphiques (pages par dimension et gouvernements) : elle contient tous
  les points, et les intervalles des seules périodes assez fournies.
- **Justification** : neutralité et prudence d'interprétation ; aucun chiffre tapé à la main
  (D-049).
- **Conséquences** : les dates de `config.yaml`, saisies de mémoire (D-001), sont désormais
  affichées sur le site : à vérifier sur Légifrance avant publication.

## 2026-12-11 — Site : pages par dimension et mesures marquantes (D-050)

- **Session** : 22.
- **Contexte** : une page par dimension (évolution dans le temps, par gouvernement, mesures
  marquantes, `docs/livrables.md`) ; la CI construit le site sans les données brutes.
- **Options envisagées** (mesures marquantes) : choix à la main ; tirage au hasard ; règle
  fixe fondée sur les codes et la saillance objective.
- **Décision** : (1) évolution par année civile et par gouvernement lue dans
  `analysis/indices/indices.csv` (variante de base) ; `src.site.donnees` écrit
  `evolution.csv` et, dans `site/_variables.yml`, des phrases construites par règle : une
  période n'a un sens que si son IC à 95 % exclut zéro ; sous `site.effectif_min` (20)
  articles, elle n'est pas classée et le dit. (2) Mesures marquantes choisies par
  `src.site.mesures`, règle fixe (`site.mesures`) : articles adoptés, pertinents, codés
  ±1 sur la dimension avec confiance 3 et extrait cité retrouvé ; hors pilote, ancrage,
  échantillons de validation et tout texte ou dossier qui en contient un (le retest n'a pas
  eu lieu) ; classés par intensité, puis saillance objective du texte (D-017 ; les
  ordonnances, sans saillance, après les lois), puis date ; un article par texte ; trois
  par sens, autant dans chaque sens. Codes, extrait et justification de l'IA sans retouche ;
  fichiers `site/exemples/_mesures_<dimension>.md` versionnés. (3) Ce classement est un
  usage de présentation de la saillance : il ne touche ni les indices ni leurs variantes
  (D-045 inchangé). (4) CSV du site : booléens écrits `true`/`false` (seuls reconnus par
  `d3.autoType`) ; corrige la boussole de l'accueil, où tous les gouvernements apparaissaient
  « effectif faible ».
- **Justification** : neutralité (autant d'exemples dans chaque sens, la proportion réelle
  étant donnée par les graphiques), reproductibilité (aucun choix à la main), protection du
  retest et du codage à l'aveugle (CLAUDE.md).
- **Conséquences** : après un nouveau codage ou un nouveau calcul des indices, relancer
  `uv run python -m src.site.donnees` puis `uv run python -m src.site.mesures`, et committer
  `site/_variables.yml` et `site/exemples/`.

## 2026-12-11 — Site : style, accueil et méthode (D-049)

- **Session** : 21.
- **Contexte** : premières pages réelles du site ; la CI construit le site sans les
  données brutes (non versionnées).
- **Décision** : (1) chiffres des pages appelés par `{{< var … >}}` depuis
  `site/_variables.yml` (versionné), écrit par `src.site.donnees` à partir de deux fichiers
  versionnés : `analysis/indices/indices.csv` et `article/_variables.yml` ; un test vérifie
  qu'il est à jour et qu'aucun pourcentage n'est tapé dans les pages. (2) Indice d'ensemble
  2017–2026 obtenu par agrégation exacte des indices par gouvernement (moyenne pondérée par
  les effectifs, variance reconstituée depuis les IC) ; il égale celui de l'article
  (−0,60 en économie). (3) Réponse en une phrase construite par règle : une dimension a un
  sens si son IC à 95 % exclut zéro ; elle est dite « peu touchée » sous
  `site.part_peu_touchee` (10 %) des articles pertinents ; le verdict est le sens commun
  des dimensions bien fournies, sinon « Contrasté ». (4) Les trois chiffres clés sont un
  par dimension (part des articles dans le sens dominant), pour ne privilégier aucune
  dimension. (5) Exemple de la page méthode : article 8 de la loi 2020-901 (démarchage
  téléphonique), fixé dans `site.exemple_methode` ; `src.site.exemple` refuse tout article
  du pilote, de l'ancrage, d'un échantillon de validation ou d'un texte ou dossier qui en
  contient un ; codes, extrait et justification de l'IA montrés sans retouche.
  (6) Style inspiré d'ou-va-largent.fr (un grand chiffre par idée, source sous chaque
  chiffre), sans son cadrage militant ; polices du système, aucune ressource tierce.
- **Justification** : CLAUDE.md (aucun chiffre tapé à la main, validation à codeur unique
  signalée), neutralité de `docs/livrables.md`.
- **Conséquences** : après un nouveau calcul des indices, relancer
  `uv run python -m src.site.donnees` (et `src.site.exemple` si l'exemple change), puis
  committer `site/_variables.yml` et `site/exemples/_methode.md`.

## 2026-12-10 — Article : premier jet et chiffres générés (D-048)

- **Session** : 20.
- **Chiffres** : aucun nombre saisi à la main. `src/analysis/article.py` écrit
  `article/_variables.yml` (appelé par `{{< var … >}}`), trois figures PNG
  (`article/figures/`) et trois tableaux Markdown (`article/tableaux/`, inclus par
  `{{< include … >}}`) ; format français (virgule décimale, vrai signe moins).
  `tests/test_article.py` vérifie que chaque variable, inclusion, figure et citation
  existe, et qu'aucun nombre décimal n'est tapé dans les résultats.
- **Figures** : points et IC 95 % par gouvernement (Philippe I, un mois, omis ; point creux
  sous 20 articles) ; séries annuelles ; base contre confiance 3. Palette de référence
  (bleu `#257de0`, orange `#f47230`, validée pour le daltonisme).
- **Texte** : premier jet rédigé avec Claude Code, à relire et réécrire par l'auteur ;
  il présente l'indice économique négatif comme « la plupart des articles ajoutent des
  règles » (D-047) et restreint les conclusions solides à l'économie d'ensemble (D-046).
  Mot « thèse » proscrit (projet annexe, test existant). Bibliographie : seules des clés
  de `references.bib` sont citées ; les notices restent à vérifier avant soumission.
- **Rendu** : Quarto n'est pas installé sur le poste ; PDF (Typst) et Word non produits
  dans cette session.

## 2026-12-10 — Comparaison aux indices externes (D-047)

- **Session** : 19 (suite ; codebook, § 11, analyse de robustesse 6), téléchargement
  autorisé par le chercheur.
- **Sources** (brutes, hors Git, `data/raw/externes/`) : OCDE, protection de l'emploi
  (EPL_OV, version 4, API SDMX `OECD.ELS.JAI,DSD_EPL@DF_EPL`) ; OCDE, réglementation des
  marchés de produits (PMR, 2018 et 2023, `OECD.ECO.GCRD,DSD_PMR@DF_PMR`) ; V-Dem,
  libertés civiles (v2x_civlib, republié par Our World in Data, `civil-liberties-index-vdem`).
- **Méthode** : notre indice annuel (un flux) est comparé à la variation annuelle de
  l'indice externe (un niveau), orientée « plus libéral = positif » ; cas témoin : les
  ordonnances « travail » de septembre 2017 et leur loi de ratification (seule baisse de
  l'EPL sur la période). `src/analysis/externes.py`, `tests/test_externes.py`.
- **Résultats** (`analysis/indices/rapport_externes.md`) :
  - EPL : une seule variation (2017 → 2018, −0,17, libéralisation), puis stable ; PMR :
    1,26 → 1,23 (légère libéralisation). Notre indice économique est négatif toutes les
    années ; les tendances externes ne le confirment pas en niveau.
  - Cas témoin : indice économique du LLM −0,05 sur les 103 articles (23 à +1, 28 à −1) ;
    +0,18 pour l'ordonnance 2017-1387 (barème prud'homal, ruptures conventionnelles
    collectives), qui est la principale source de la baisse de l'EPL. Le LLM ne voit pas
    cette réforme comme nettement libérale : il code −1 les obligations nouvelles qu'elle
    contient, conformément au codebook, ce qui compense les assouplissements.
  - V-Dem : plus forte baisse en 2020 (−0,025, état d'urgence sanitaire), année où notre
    indice des libertés publiques baisse aussi (−0,25 en 2019, −0,67 en 2020) ; sinon
    V-Dem varie très peu.
  - Corrélations sur 9 années : +0,32 (économie / EPL), −0,21 (libertés / V-Dem) ; sans
    portée statistique.
- **Conséquence** : limite majeure à exposer dans l'article et sur le site : l'indice
  compte les articles sans peser leur portée, si bien qu'une réforme libérale importante
  mais assortie d'obligations nouvelles ressort neutre ; le niveau négatif de l'indice
  économique doit être présenté comme « la plupart des articles ajoutent des règles »,
  non comme « la politique économique a été anti-libérale ». Aucune modification du
  codebook (gelé, D-036).

## 2026-12-10 — Indices corrigés par l'échantillon humain : DSL (D-046)

- **Session** : 19 (codebook, § 11, analyse de robustesse 5).
- **Méthode** : estimateur DSL (Egami et al., 2023). Les codes du LLM couvrent les 20 859
  articles adoptés ; les 198 articles adoptés de l'échantillon de test, codés à l'aveugle
  par le chercheur, corrigent leur erreur moyenne, avec les probabilités d'inclusion du
  tirage (100 par type sur la base d'avant D-040 : 11 608 articles de lois, 9 348
  d'ordonnances). Numérateur et dénominateur de l'indice (D-045) corrigés séparément ; IC
  95 % par linéarisation du ratio. `src/analysis/dsl.py`, `tests/test_dsl.py`.
- **Seuil de publication** : une estimation corrigée n'est publiée que si au moins 30
  articles codés par l'humain touchent la dimension dans la période
  (`analyse.dsl_min_humain`) ; en dessous, le ratio est instable (valeurs hors de [−3, +3]
  observées) et la case vaut « n.e. ».
- **Résultats** (`analysis/indices/rapport_dsl.md`) : seul l'indice économique est
  estimable, sur l'ensemble (LLM −0,60 ; corrigé −0,59 [−0,90 ; −0,27]) et en majorité
  absolue (−0,60 ; −0,67). Sur les articles du test, l'indice économique du LLM (−0,75)
  et celui du chercheur (−0,80) concordent ; en libertés publiques, le LLM est plus négatif
  (−0,97 contre −0,47, 15 articles humains seulement) ; en sociétal, aucun article humain.
  Le LLM juge plus d'articles touchés que le chercheur (73 contre 51 en économie).
- **Conséquences** : la conclusion économique est confirmée par la correction ; les
  écarts entre gouvernements et les dimensions libertés publiques et sociétale reposent
  sur les seuls codes du LLM (avec la robustesse D-045), à dire dans l'article et sur le
  site. Comparaison aux indices externes (OCDE, V-Dem) non faite à ce stade.

## 2026-12-10 — Indices de libéralisme : méthode et premiers résultats (D-045)

- **Session** : 18.
- **Décisions du chercheur** (le codebook, § 10, ne fixait ni le poids ni le dénominateur) :
  indice de base **sans pondération** ; moyenne de direction × intensité (−3 à +3) sur les
  seuls articles qui **touchent la dimension** (+1, 0 ou −1 ; NC et non pertinents exclus),
  effectif publié à côté ; **la saillance n'est utilisée nulle part**, ni dans l'indice de
  base ni dans les variantes (les variantes « saillance codée » et « saillance objective »
  du § 11 sont abandonnées ; les codes de saillance restent dans les données, inutilisés).
- **Périmètre** : textes adoptés (lois, lois organiques et constitutionnelles,
  ordonnances), 20 859 articles codés valides, dont 10 441 pertinents ; projets de loi
  initiaux hors indice (comparaison projet / texte adopté à faire à part).
- **Variantes** : confiance 3 (avec couverture, D-039), direction seule, hors domaines
  contestés, hors contraintes externes ; périodes : gouvernement, année, régime majoritaire.
- **Premiers résultats** (`analysis/indices/rapport.md`) : économie et libertés publiques
  négatives pour tous les gouvernements (économie de −0,52 à −0,82 ; libertés publiques de
  −0,47 à −1,62) ; sociétal plutôt positif mais sur de petits effectifs. Les variantes vont
  dans le même sens. **Précaution d'interprétation** : le codebook code −1 toute nouvelle
  obligation ou interdiction, si bien que légiférer tire mécaniquement l'indice vers le bas ;
  le niveau absolu se lit donc moins bien que les écarts entre périodes. Biais signé du LLM
  pour Lecornu II (D-038) à rappeler.
- **Fiabilité sur le périmètre retenu** : scores du test recalculés sans les 100 décrets
  (299 dispositions) : alpha pertinence 0,53, direction économique 0,46, libertés
  publiques 0,62, sociétale 0,24 ; erreurs graves 3,0 % ; accord 0,986 à confiance 3
  (`validation/rapports/test_sans_decrets/`).
- **Conséquences** : `src/analysis/indices.py`, `tests/test_indices.py`, `analysis/indices/`,
  `data/processed/codes_lois.parquet` (hors Git).

## 2026-12-10 — Pas d'audit de production (D-044)

- **Session** : 17.
- **Décision** (choix du chercheur) : l'audit de production prévu par le § 12 (2,5 % des
  codes, soit 560 articles, plus les divergences entre deux passages) n'est pas réalisé.
  La fiabilité publiée repose sur le seul échantillon de test (D-038), recalculé sur le
  périmètre retenu (D-045), et sur le retest du chercheur. Écart au protocole à signaler
  dans l'article.

## 2026-12-10 — Amendements non codés (D-043)

- **Session** : 15 (suite).
- **Contexte** : la couche 2 « description » prévoyait un échantillon aléatoire de 1 % des
  604 370 amendements (≈ 6 000, ≈ 1,30 $ avec Haiku ; D-016, D-018), pour décrire le débat
  parlementaire, hors indice principal.
- **Décision** (chercheur : « pas les débats ») : aucun amendement n'est codé ; la couche 2
  reste collectée et normalisée, hors codage. Le bilan porte sur les textes adoptés et les
  projets initiaux.
- **Conséquences** : CLAUDE.md (ordre des tranches, corpus) et `sessions/README.md`
  (session 16) mis à jour ; l'article et le site ne décrivent pas le débat parlementaire.

## 2026-12-10 — Décrets non codés : bilan limité au niveau législatif (D-042)

- **Session** : 15.
- **Contexte** : les 67 353 articles de décrets de couche 1 (10 tranches annuelles préparées
  par `src.coding.tranches decrets`) étaient estimés à 13,34 $ (haut : 46,82 $). Le
  chercheur juge ce coût trop élevé ; un échantillon pondéré de décrets (10 à 33 %) lui a été
  proposé.
- **Décision** (choix du chercheur) : aucun décret n'est codé. Le bilan porte sur les lois,
  lois organiques et constitutionnelles, ordonnances et projets de loi initiaux (D-041). Les
  décrets restent collectés et normalisés, mais hors codage.
- **Conséquences** : la question de recherche est traitée au niveau législatif et
  quasi législatif (ordonnances) ; l'article et le site le disent explicitement. Les scores de
  fiabilité du test (D-038) portent sur un échantillon dont un quart est fait de décrets :
  ils seront recalculés sur les seules lois, ordonnances et projets pour la publication
  (session d'analyse). CLAUDE.md (corpus, ordre des tranches) et `sessions/README.md`
  (session 15) mis à jour.

## 2026-12-10 — Codage de production : lois et ordonnances, 2017–2026 (D-041)

- **Session** : 14.
- **Méthode** : `src/coding/tranches.py` prépare une tranche par année (colonne `date` :
  signature, ou dépôt pour un projet) pour les lois, lois organiques et constitutionnelles,
  projets de loi initiaux et ordonnances de couche 1 non exclus (22 552 articles). Haiku 5.5,
  codebook gelé v1.0, API Batch (remise de 50 %, codebook en cache).
- **Coût** : estimation 4,80 $ (haut : 16,01 $). Accord du chercheur sur 2,67 $ au plus par
  tranche ; envoi lancé par Claude Code à la demande explicite du chercheur. Coût réel :
  4,70 $, relances comprises.
- **Résultats** : 22 412 réponses valides sur 22 552 (99,4 %) ; 140 restent invalides après
  le réessai automatique (format de la dimension économique 46, extrait cité 40, absence de
  JSON 14…) et sont traitées comme manquantes. Extrait cité retrouvé dans 96 à 98 % des
  réponses selon l'année ; confiance 3 : 31 % à 52 % selon l'année.
- **Conséquences** : réponses dans `data/interim/codage/lois_<année>/` (hors Git ; à joindre à
  une release `data-v1`) ; `src/coding/tranches.py`, `tests/test_tranches.py`.

## 2026-12-09 — Exclusion par le titre des textes administratifs internes (D-040)

- **Session** : 12 (suite).
- **Contexte** : le chercheur demande de retirer du corpus ce qui ne sert à rien. Trois
  familles de décrets sont non pertinentes selon le codebook gelé v1.0 (règle 11 v0.5 :
  gestion interne de l'administration et de ses agents ; § 4 : publication d'accords
  internationaux, analogue de la ratification) et sont reconnaissables à leur titre.
- **Décision** (accord du chercheur) : nouveaux motifs `statut_agents_publics` (statut
  particulier, corps, cadre d'emplois, emplois de direction, échelonnement ou classement
  indiciaire) et `organisation_ministeres` (attributions d'un ministre, organisation de
  l'administration centrale), décrets seulement ; `publication_traite` étendu aux actes
  d'organisations internationales (résolutions, mesures, listes officielles,
  recommandations). Aucune règle du codebook ne change : c'est l'application automatique
  de règles existantes, comme pour la codification (D-025). Restent codées : création
  d'organismes et de commissions (pouvoirs possibles sur des personnes privées), outre-mer,
  élections, primes et indemnités.
- **Effet** : 7 997 articles de couche 1 exclus (statut 5 891, organisation 1 727,
  publication 379), aucun réintégré ; couche 1 non exclue : 89 905 articles (contre
  97 902). Contrôle : les 10 dispositions concernées déjà codées dans le test et le 3e tour
  avaient été jugées non pertinentes à la fois par le chercheur et par le LLM. Les
  échantillons de validation ne sont pas retirés.
- **Conséquences** : `src/normalize/exclusions.py`, `tests/test_normalize.py`,
  `data/processed/dispositions.parquet` (sauvegarde : `data/interim/dispositions_avant_D040.parquet`).

## 2026-12-09 — Analyse de robustesse sur les codes sûrs (D-039)

- **Session** : 12 (suite).
- **Décision** (choix du chercheur) : chaque résultat de fond (indices par gouvernement,
  période, dimension) est publié deux fois : sur tous les codes, puis sur les seuls codes de
  confiance 3 du LLM, avec la part des dispositions retenues. Une conclusion n'est dite
  solide que si les deux versions vont dans le même sens. Paramètre :
  `analyse.robustesse.confiance_min: 3`.
- **Correction d'une affirmation antérieure** : l'accord de 0,985 à confiance 3 (D-038) vaut
  pour toutes les variables, mais il est porté surtout par les dispositions non pertinentes,
  faciles. Au test, parmi les dispositions que le LLM juge pertinentes, 15 % seulement ont une
  confiance de 3. Quand le chercheur et le LLM les jugent toutes deux pertinentes, l'accord
  de direction est de 0,89 à confiance 3 (27 codes) contre 0,59 à confiance 2 (107).
- **Limite** : le sous-ensemble de confiance 3 est petit et formé des cas les plus nets ; il
  peut ne pas représenter l'ensemble. La couverture sera publiée à côté de chaque résultat.
- **Conséquences** : `config.yaml` (section `analyse`).

## 2026-12-09 — Scores de l'échantillon de test (D-038)

- **Session** : 12.
- **Contexte** : `validation/test.xlsx` rendu complet (intégrité vérifiée ; copies figées,
  vierge et rendue, dans `data/interim/validation/rendus/`), saisi comme aux tours de mise
  au point (codes décidés par le chercheur dans un autre fichier puis saisis par un
  programme, D-028) ; rendu environ 20 minutes après l'export.
- **Résultats** (399 dispositions, Haiku 5.5, codebook v1.0 ; chiffres de référence pour
  l'article et le site) : alpha pertinence 0,54 (accord brut 0,78) ; direction économique
  0,45 (signe 0,43) ; direction libertés publiques 0,60 (signe 0,63) ; direction sociétale
  0,25 (signe 0,40 ; dimension presque toujours NC, alpha instable) ; saillance 0,55
  (n = 116). Aucun alpha ≥ 0,80 ni ≥ 0,667. Erreurs graves : 10 sur 399 (2,5 %, seuil
  < 2 %). Accord de 0,985 quand le LLM déclare une confiance de 3, 0,81 à 2, 0,63 à 1.
- **Pertinence** : 69 dispositions non pertinentes pour le chercheur et pertinentes pour le
  LLM, 20 dans l'autre sens (le chercheur juge 263 sur 399 non pertinentes).
- **Biais** : écart signé (LLM − humain) significatif pour Lecornu II (−0,11 ; LLM plus
  sévère, c'est-à-dire codant moins libéral) et pour la XVe législature (−0,04) ; accord de
  direction significativement plus haut pour Castex et plus bas pour Philippe II. À
  signaler dans toute comparaison entre gouvernements.
- **Erreurs graves, lecture rapide** : environ 3 où le LLM contredit une règle du codebook
  (baisse ou durcissement d'une prestation, aide ciblée), 2 où le chercheur la contredit
  (avantage fiscal ciblé, nouvelles obligations de prestataires régulés), les autres
  discutables. Arbitrage dans `validation/arbitrage_test.xlsx` (non versionné, 129
  désaccords).
- **Conséquences** : `validation/rapports/test/`. Les conclusions de fond devront reposer
  aussi sur l'analyse de robustesse limitée aux codes de confiance 3 (D-034).

## 2026-12-09 — Échantillon de test : tirage et codage Haiku (D-037)

- **Session** : 11.
- **Décision** : tirage `test` (graine 20261211, `validation.graines.test`) de 400
  dispositions, 100 par type (loi, projet initial, ordonnance, décret ; pas d'amendement,
  D-023), stratifiées comme la mise au point ; aucune du pilote, de l'ancrage ni des trois
  tours. Classeur `validation/test.xlsx` avec la fiche réflexe v1.0 ; clé hors Git.
- **Codage** : Haiku 5.5, codebook gelé v1.0, accord du chercheur sur 0,2847 $ au plus.
  399 réponses valides sur 400 (359 au premier passage, 1 invalide après réessai, exclue des
  scores) ; extrait cité retrouvé 393 fois ; coût réel 0,085 $. Codes non montrés au
  chercheur avant le retour de son fichier.
- **Suite** : session 12 (scores du test, arbitrage) ; retest de 60 au plus tôt 14 jours
  après l'export (session 13).
- **Conséquences** : `validation/test_ids.json`.

## 2026-12-09 — Gel du codebook v1.0 (D-036)

- **Session** : 10 (fin).
- **Décision** (chercheur : « Fusionne et gèle ») : le codebook v0.5 est gelé sans changement
  de règle sous le numéro v1.0 (`codebook/codebook.yaml`, § 15 de `codebook_v0.md`) ;
  étiquette Git `codebook-v1.0` sur le commit de fusion dans `main`.
- **Écart au protocole** : le § 12 prévoit de boucler jusqu'aux seuils. Après trois tours,
  Haiku reste sous le seuil de 0,80 et au-dessus de 2 % d'erreurs graves (D-031, D-035).
  Le chercheur choisit de geler quand même ; l'article et le site publieront les scores de
  l'échantillon de test tels quels, avec cet écart, la comparaison Sonnet (D-032) et
  l'analyse de robustesse sur les codes de confiance 3 (D-034).
- **Suite** : l'échantillon de test (400) est tiré et codé avec la v1.0 ; aucune règle ne
  change plus avant la fin du test.

## 2026-12-09 — Codebook v0.5 et recodage Haiku du troisième tour (D-035)

- **Session** : 10 (suite).
- **Contexte** : le chercheur demande une dernière mise à jour avant le gel. Les erreurs de
  Haiku au troisième tour que Sonnet et le chercheur évitent tous deux portent surtout sur
  la gestion interne de l'administration, les pouvoirs sur des personnes privées et les
  obligations des entreprises codées en libertés publiques.
- **Décision** (choix du chercheur, une question par point) : règle 11 étendue à
  l'organisation interne des administrations et des juridictions et à la gestion de leurs
  agents (non pertinent) ; un pouvoir public sur des personnes privées n'est jamais une
  réorganisation entre acteurs publics, et étendre une règle à de nouvelles personnes est
  pertinent (intensité 1) ; une obligation ou un contrôle pesant sur une entreprise se code en
  économique seulement, sauf atteinte à une liberté civile.
- **Mesure** : mêmes 150 dispositions recodées par Haiku 5.5 avec la v0.5 (accord sur
  0,105 $ au plus ; coût réel 0,029 $ ; 146 valides), comparées aux codes inchangés du
  chercheur. Alpha v0.4 → v0.5 : pertinence 0,62 → 0,70 ; direction économique 0,58 → 0,61 ;
  signe économique 0,58 → 0,62 ; signe libertés publiques 0,71 → 0,74 ; signe sociétal
  0,66 → 1,00 ; saillance 0,37 → 0,41. Erreurs graves 4,1 % → 2,7 %.
- **Limite** : gain mesuré sur l'échantillon qui a servi à formuler les précisions, donc
  optimiste ; la mesure qui fait foi sera l'échantillon de test.
- **Conséquences** : `codebook/codebook.yaml` (`version: v0.5`), `codebook/codebook_v0.md`
  (§ 5, § 7, règle 11, § 15), tests ; `validation/rapports/mise_au_point_3_haiku_v05/`.

## 2026-12-09 — Modèle de production : Haiku 5.5 seul (D-034)

- **Session** : 10 (suite).
- **Décision** (choix du chercheur, après D-032 et D-033) : tout le corpus est codé par
  Haiku 5.5 (≈ 20 $ pour la couche 1). Ni Sonnet seul (≈ 320 $), ni cascade (≈ 195 $), ni
  tirage des décrets. `codage.modele_production: claude-haiku-5-5` devient le modèle par
  défaut de `code_batch`.
- **Conséquences pour les résultats** : la fiabilité publiée est celle de Haiku au troisième
  tour (D-031) — aucun alpha ≥ 0,80, erreurs graves 4,1 % (au-dessus du seuil de 2 %) —
  puis celle de l'échantillon de test. L'article et le site le disent tels quels, avec la
  comparaison Sonnet (D-032) en annexe de méthode. Analyse de robustesse prévue, sans coût :
  résultats restreints aux codes de confiance 3 (accord de 0,98 avec le chercheur aux trois
  tours).
- **Fichiers** : `config.yaml`, `src/coding/code_batch.py`.

## 2026-12-09 — Cascade Haiku → Sonnet simulée sur le troisième tour (D-033)

- **Session** : 10 (suite).
- **Contexte** : réduire le coût du codage avec Sonnet (≈ 320 $ pour la couche 1, D-032).
  Sonnet coûte ≈ 0,0033 $ par disposition, dont environ 60 % pour les jetons de sortie ; le
  message système (codebook) est déjà mis en cache et le lot déjà remisé de 50 %.
- **Simulation** (sans appel à l'API, réponses déjà payées) : on garde la réponse de Haiku
  quand il déclare une confiance de 3 (67 dispositions sur 150), Sonnet sinon (83). Contre
  les codes du chercheur : pertinence 0,77 ; direction économique 0,72 ; signe économique
  0,79 ; signe libertés publiques 0,81 ; signe sociétal 1,00 ; saillance 0,65 ; erreurs
  graves 1,3 % — au niveau de Sonnet seul. Variante (Haiku gardé seulement s'il est sûr et
  non pertinent, 55 sur 150) : identique à Sonnet seul, saillance comprise.
- **Limite** : mesure sur l'échantillon qui a servi à choisir la règle (150 dispositions) ;
  le seuil « confiance 3 » était déjà le plus fiable aux tours 1 et 2 (0,98 et 0,99). À
  confirmer sur l'échantillon de test.
- **Ordre de grandeur, couche 1** (97 902 articles, dont 75 350 de décrets) : Sonnet seul
  ≈ 320 $ ; cascade ≈ 195 $ (Haiku partout ≈ 20 $ + Sonnet sur ≈ 55 %). Choix en attente.
- **Conséquences** : `data/interim/codage/mise_au_point_3/cascade/` (hors Git),
  `validation/rapports/mise_au_point_3_cascade*/`.

## 2026-12-09 — Troisième tour recodé par Sonnet 5.5 (D-032)

- **Session** : 10 (suite).
- **Contexte** : au troisième tour, Haiku reste sous les seuils, et 3 de ses 6 erreurs graves
  enfreignent une règle existante (D-031). Le chercheur demande, à titre d'exception à
  l'usage de Haiku seul, de recoder les mêmes dispositions avec Sonnet 5.5 pour savoir si
  la limite vient du modèle ou du codebook.
- **Codage** : mêmes 150 dispositions, même codebook v0.4, Sonnet 5.5 en lot ; estimation
  0,54 $ (haut : 2,0528 $, plafond accordé) ; coût réel 0,489 $ ; 150 réponses valides
  (147 au premier passage), extrait retrouvé 148 fois.
- **Résultats** (alpha, Haiku → Sonnet, contre les mêmes codes humains) : pertinence 0,62 →
  0,75 ; direction économique 0,58 → 0,71 ; signe économique 0,58 → 0,76 ; signe libertés
  publiques 0,71 → 0,84 ; signe sociétal 0,66 → 1,00 ; saillance 0,37 → 0,75. Erreurs
  graves : 4,1 % → 1,3 % (seuil < 2 % atteint). Accord de 1,00 quand Sonnet déclare une
  confiance de 3. Le seuil de 0,80 n'est atteint que pour le signe en libertés publiques et
  le sociétal ; le seuil provisoire de 0,667 l'est partout sauf la direction en libertés
  publiques (0,65).
- **Conclusion** : la limite venait surtout du modèle. Ordre de grandeur pour la couche 1
  (97 902 articles), au coût par disposition observé : environ 20 $ avec Haiku, 320 $ avec
  Sonnet (hors amendements). Choix du modèle de production en attente du chercheur.
- **Conséquences** : `src/validation/score_validation.py` (option `--etiquette` : rapport
  annexe sans arbitrage) et test ; `validation/rapports/mise_au_point_3_sonnet/`.

## 2026-12-09 — Scores du troisième tour de mise au point (D-031)

- **Session** : 10 (suite).
- **Contexte** : fichier `mise_au_point_3.xlsx` rendu complet (intégrité vérifiée ; copies
  figées dans `data/interim/validation/rendus/`), saisi comme au deuxième tour (codes décidés
  par le chercheur dans un autre fichier, puis saisis par un programme : D-028).
- **Résultats** (148 dispositions, Haiku 5.5, codebook v0.4) — alpha, tours 1 / 2 / 3 :
  pertinence 0,70 / 0,50 / 0,62 ; direction économique 0,53 / 0,45 / 0,58 ; signe libertés
  publiques — / 0,50 / 0,71 ; signe sociétal — / 0,00 / 0,66 ; saillance 0,67 / 0,71 / 0,37
  (n = 52). Accord brut sur la pertinence : 0,81. Aucun alpha ≥ 0,80 ; seul le signe en
  libertés publiques dépasse le seuil provisoire de 0,667. Erreurs graves : 6 sur 148
  (4,1 %, seuil < 2 %), toutes en économique. Accord de 0,98 quand le LLM déclare une
  confiance de 3.
- **Lecture des erreurs graves** (codes du LLM consultés après le rendu) : 3 erreurs du LLM
  contre une règle existante (aide ciblée −1, extension d'une prestation −1, renforcement du
  droit de la concurrence +1) ; 1 cas où le codebook donne plutôt raison au LLM (exclusion
  d'une obligation d'ouverture à la concurrence) ; 2 cas discutables.
- **Pertinence** : 23 dispositions « non pertinentes » pour le chercheur et pertinentes pour
  le LLM ; dans 13 des 92 non pertinentes, le commentaire du chercheur décrit un prélèvement,
  une exonération, une rémunération ou une prestation, pertinents selon la liste fermée v0.4.
- **Conséquences** : `validation/rapports/mise_au_point_3/`,
  `validation/arbitrage_mise_au_point_3.xlsx` (non versionné). Décision de gel en attente.

## 2026-12-09 — Troisième et dernier tour de mise au point (D-030)

- **Session** : 10 (suite).
- **Contexte** : le chercheur fait de ce tour le dernier avant le gel du codebook.
- **Décision** : tirage `mise_au_point_3` (graine 20261215) de 150 dispositions (38 lois,
  37 projets initiaux, 37 ordonnances, 38 décrets), disjoint des tours 1 et 2. Le classeur
  contient une « fiche réflexe » (onglet « Mode d'emploi ») : la procédure v0.4 en quatre
  étapes, générée depuis `codebook.yaml` (aucune règle nouvelle).
- **Codage** : Haiku 5.5, codebook v0.4, accord du chercheur sur 0,11 $ au plus. 148 réponses
  valides sur 150 (131 au premier passage, 2 invalides après réessai, exclues des scores).
  Extrait cité retrouvé : 144. Coût réel : 0,031 $. Codes non montrés au chercheur.
- **Si les seuils ne sont pas atteints** : gel quand même, sur décision du chercheur, avec
  les scores obtenus publiés tels quels ; à consigner au moment des scores.
- **Conséquences** : `src/validation/export_validation.py` (`lignes_fiche`), `config.yaml`,
  `tests/test_validation.py`, `validation/mise_au_point_3_ids.json`.

## 2026-12-09 — Codebook v0.4 : pertinence par liste fermée (D-029)

- **Session** : 10 (suite).
- **Contexte** : désaccords de pertinence du deuxième tour (D-028).
- **Décision** (choix du chercheur) :
  - *Domaines contestés et expérimentations* : le codebook est appliqué tel quel (codage par
    défaut du § 11 et signalement ; règle 7). La phrase « un domaine contesté ou une
    expérimentation n'est pas un motif de non-pertinence » le rappelle, sans changer la règle.
  - *Frontière de la pertinence* : liste fermée. Est pertinente toute disposition qui change
    ce qu'un acteur peut, doit ou ne doit pas faire, même modestement (délai, définition,
    procédure, critère d'accès) ; un changement modeste reçoit une saillance de 1 et, s'il a
    une direction, une intensité de 1. Seules les catégories du § 4 et de la règle 11 sont non
    pertinentes.
- **Correction** : la règle de pertinence de `codebook.yaml` (v0.2) enchaînait « Une
  disposition pertinente touche au moins une dimension » et « Dans ce cas : pertinent=false »,
  ce qui prêtait à confusion ; réécrite.
- **Conséquences** : `codebook/codebook_v0.md` (§ 5, § 15), `codebook/codebook.yaml`
  (`version: v0.4`), tests. Les codes d'origine des deux premiers tours ne changent pas.

## 2026-12-09 — Scores du deuxième tour de mise au point (D-028)

- **Session** : 10 (suite).
- **Contexte** : fichier `mise_au_point_2.xlsx` rendu complet (intégrité vérifiée ; copies
  figées, vierge et rendue, dans `data/interim/validation/rendus/`). Selon le chercheur, il
  a décidé lui-même de chaque code dans un autre fichier, puis les a fait saisir
  automatiquement. Ce mode de saisie est à mentionner dans la méthode.
- **Résultats** (150 dispositions, Haiku 5.5, codebook v0.3) : accord brut proche du premier
  tour (pertinence 0,77 ; direction économique 0,75, libertés publiques 0,89, sociétale
  0,97), alphas en baisse (pertinence 0,50, direction économique 0,45 ; libertés publiques
  et sociétale peu interprétables, ces dimensions étant presque toujours NC). Erreurs graves :
  3 sur 150 (2,0 %, seuil < 2 %). Accord de 0,99 quand le LLM déclare une confiance de 3.
- **Constat** : le chercheur juge 111 dispositions sur 150 non pertinentes (63 sur 150 au
  premier tour) ; 29 désaccords « non pertinent (humain) / pertinent (LLM) », dont 12 où le
  commentaire du chercheur cite un domaine contesté (§ 11), qui prévoit un codage par défaut
  et non une exclusion. La frontière de la pertinence est à clarifier avec le chercheur.
- **Conséquences** : `validation/rapports/mise_au_point_2/`,
  `validation/arbitrage_mise_au_point_2.xlsx` (non versionné). Aucun changement de règle.

## 2026-12-09 — Deuxième tour de mise au point (D-027)

- **Session** : 10 (suite).
- **Contexte** : vérifier l'effet du codebook v0.3 sur l'accord LLM–humain (codebook, § 12 :
  boucle jusqu'aux seuils).
- **Décision** : chaque tour de mise au point porte un nom et une graine propres
  (`mise_au_point_2`, graine 20261214, `validation.graines`) ; tout échantillon déjà tiré
  (`validation/*_ids.json`) est exclu des tirages suivants, test compris. 150 dispositions
  (38 lois, 37 projets initiaux, 37 ordonnances, 38 décrets), aucune du premier tour.
- **Codage** : Haiku 5.5, codebook v0.3, accord du chercheur sur 0,11 $ au plus. 150 réponses
  valides sur 150, dont 136 au premier passage (contre 104 au premier tour) ; 6 justifications
  trop longues au premier passage (contre 44). Extrait cité retrouvé : 143 sur 150. Coût
  réel : 0,032 $. Codes non montrés au chercheur avant le retour de son fichier.
- **Conséquences** : `src/validation/export_validation.py` (`ids_exclus`, graine par nom),
  `config.yaml`, `tests/test_validation.py`, `validation/mise_au_point_2_ids.json` ;
  classeur `validation/mise_au_point_2.xlsx` non versionné.

## 2026-12-09 — Codebook v0.3 : points ouverts de la v0.2 tranchés (D-026)

- **Session** : 10 (suite).
- **Contexte** : trois points laissés ouverts par D-025.
- **Décision** (choix du chercheur) :
  - *Code de la justice pénale des mineurs* (2019, parties législative et réglementaire) :
    réintégré et codé comme une réforme ordinaire, car il a réformé le fond.
  - *Textes mixtes* : codés en entier quand le titre annonce, en plus de la codification,
    des modifications ou une transposition (« et transposant », « et portant », « et
    diverses modifications »…). Les « diverses mesures de coordination » restent des
    codifications. Correction liée : un décret qui cite une ordonnance de codification
    (« … d'application de l'ordonnance n° … portant partie législative du code … ») n'est
    plus pris pour une codification ; seul le titre propre du texte compte.
  - *Justification* : la limite de 50 mots est gardée ; la consigne au modèle est renforcée
    (limite stricte, deux phrases courtes, réponse invalide au-delà). L'extrait cité peut
    venir du texte abrogé joint (D-025).
- **Effet** : 1 447 articles réintégrés (code de la justice pénale des mineurs, 634 ; partie
  législative du code des impositions sur les biens et services, 728 ; décrets
  d'application, 85). Couche 1 non exclue : 97 902 articles.
- **Conséquences** : `src/normalize/exclusions.py` (`est_codification`), tests,
  `codebook/codebook.yaml` (`version: v0.3`), `codebook/codebook_v0.md` (§ 4, § 13, § 15) ;
  `data/processed/dispositions.parquet` régénéré.

## 2026-12-09 — Codebook v0.2 : règles tranchées après la mise au point (D-025)

- **Session** : 10.
- **Contexte** : sources de désaccord relevées par D-024.
- **Décision** (choix du chercheur, une règle à la fois) :
  - *Codifications* : écartées avant codage d'après le titre. La règle `codification` couvre
    aussi « portant <rang> partie réglementaire du code » et « portant réécriture du code …
    (partie législative) » ; 5 707 articles de la couche 1 nouvellement exclus (réécriture du
    code de procédure pénale, 4 247 ; sixième partie réglementaire du code des transports,
    1 459). Couche 1 non exclue : 96 464 articles.
  - *Abrogations* : le texte de l'article abrogé (version « avant » de LEGI, liens `ABROGE` et
    `ABROGATION`) est joint au message du modèle et à la colonne « Contexte » du classeur
    (`texte_abroge`, 4 000 caractères au plus, `normalisation.texte_abroge_max_car`) ; 4 518
    articles de la couche 1 en bénéficient (`src/normalize/abrogations.py`).
  - *Cohérence* : une disposition pertinente touche au moins une dimension (+1, −1 ou 0) ; le
    contrôle des réponses refuse « pertinent » avec trois NC.
  - *Non pertinentes* : demandes de rapport au Parlement et réorganisations entre acteurs
    publics (règle 11).
  - *Économie* : petites obligations pesant sur des acteurs privés −1 et allègements +1,
    intensité 1 ; obligations de l'administration NC ; allègement ou aide réservé à un
    secteur, un territoire, une catégorie ou un événement −1 ; pouvoirs de contrôle sur des
    activités économiques en économique seulement.
  - *Non-discrimination* : la règle existante est maintenue (+1 en sociétal, et −1 en
    économique si des obligations pèsent sur les employeurs) ; elle est rappelée au § 6. La
    première présentation de la question l'avait omise ; corrigée avant toute écriture.
- **Conséquences** : `codebook/codebook_v0.md` (§ 4, § 6, § 9, § 15), `codebook/codebook.yaml`
  (`version: v0.2`), `src/normalize/exclusions.py`, `src/normalize/dispositions.py`,
  `src/coding/code_batch.py`, `src/coding/codebook.py`, `src/validation/export_validation.py`,
  `config.yaml`, tests. `data/processed/dispositions.parquet` régénéré (copie de la version
  précédente : `data/interim/dispositions_avant_D025.parquet`).
- **Points ouverts pour le chercheur** : (1) le code de la justice pénale des mineurs (2019)
  est exclu comme codification alors qu'il a réformé le fond ; (2) des textes mixtes
  (« recodification … et diverses modifications ») restent codés ; (3) limite de 50 mots
  de la justification, cause de la plupart des réponses invalides au premier passage.

## 2026-12-09 — Scores de la mise au point (D-024)

- **Session** : 10.
- **Contexte** : fichier `validation/mise_au_point.xlsx` rendu complet (150 lignes, intégrité
  vérifiée, copie figée hors Git dans `data/interim/validation/rendus/`). Le fichier n'a pas
  été enregistré par Excel : selon le chercheur, il a lui-même décidé des codes et les a fait
  saisir par un programme. Ce mode de saisie est à mentionner dans la méthode.
- **Résultats** (147 dispositions codées des deux côtés, Haiku 5.5, codebook v0.1) : aucune
  variable n'atteint l'alpha de 0,80 ; zone provisoire (0,667 à 0,80) pour la pertinence
  (0,70), l'intensité et le score des libertés publiques et de la dimension sociétale, et la
  saillance (0,67) ; en dessous pour la direction économique (0,53) et la direction des
  libertés publiques (0,60). Erreurs graves : 1 sur 147 (0,7 %, seuil 2 %). Pas de biais
  significatif par gouvernement, période ou type sur les groupes de taille utile. L'accord
  croît avec la confiance déclarée du LLM (0,61 à 1, 0,98 à 3).
- **Sources de désaccord repérées** : (1) le LLM juge pertinentes des codifications, des
  abrogations dont le contenu n'est pas fourni et des coordinations, tout en ne leur donnant
  aucune direction ; (2) la frontière NC / 0 / −1 en économie pour les mesures
  d'organisation, de procédure et d'obligation d'information ; (3) l'allègement ciblé de
  prélèvements (aide ou baisse de prélèvement), source de l'erreur grave ; (4) le choix de la
  dimension pour des pouvoirs de contrôle administratif ou des règles d'égalité.
- **Conséquences** : rapport `validation/rapports/mise_au_point/`, fichier d'arbitrage
  `validation/arbitrage_mise_au_point.xlsx`. Corrections du codebook soumises au chercheur.

## 2026-12-09 — Mise au point : tirage, codage Haiku, dépôt public, site en dernier (D-023)

- **Session** : 09.
- **Contexte** : premier échantillon de validation réel (codebook, section 12) ; choix laissés
  ouverts par D-021.
- **Décision** :
  - *Amendements* : aucun dans les échantillons de validation (`parts_types.amendement: 0`),
    sur décision du chercheur ; la couche 2 « description » reste dans le plan (D-016, D-018).
  - *Types* : parts égales entre lois, projets initiaux, ordonnances et décrets, confirmées par
    le chercheur. Tirage : graine 20261210, 150 dispositions (38 lois, 37 projets initiaux,
    37 ordonnances, 38 décrets), hors pilote et ancrage (`validation/mise_au_point_ids.json`).
  - *Ordre* : tirage et classeur Excel produits avant tout codage du LLM ; la strate
    « dimension prédite » vaut donc « inconnue » pour la mise au point (coder toute la
    population pour stratifier coûterait le codage complet).
  - *Codage* : Haiku 5.5 seul (Batch API), codebook v0.1, accord du chercheur sur 0,10 $ au
    plus. 150 réponses : 104 valides au premier passage, 147 après le réessai, 3 invalides
    (2 justifications de plus de 50 mots, 1 champ vide) ; extrait cité retrouvé dans 143 des
    147 réponses valides. Coût réel : 0,038 $. Les codes du LLM ne sont pas montrés au
    chercheur avant le retour de son fichier codé.
  - *Dépôt* : rendu public le 2026-12-09 à la demande du chercheur (historique vérifié : ni
    clé, ni jeton, ni donnée) ; GitHub Pages n'exige donc plus de compte payant.
  - *Site* : construit en dernier, une fois tous les résultats obtenus (plan inchangé,
    sessions 21 à 25).
- **Constat pour la session 10** : 44 des 46 réponses invalides au premier passage avaient une
  justification de plus de 50 mots ; la consigne de longueur est à renforcer ou la limite à
  revoir (règle du format de sortie : accord du chercheur requis).
- **Conséquences** : `src/coding/depuis_validation.py` (dossier de codage d'un échantillon
  tiré), `tests/test_depuis_validation.py`, sortie console UTF-8 dans les scripts ;
  `validation/mise_au_point.xlsx` non versionné tant qu'il n'est pas codé.

## 2026-12-09 — Outils du site et de l'article (D-022)

- **Session** : 08.
- **Contexte** : choisir l'outil du site grand public et du manuscrit (`docs/livrables.md`).
- **Options envisagées** : Quarto ; générateur statique dédié (Astro, Eleventy) ; Shiny.
- **Décision** : Quarto pour les deux. Site : graphiques interactifs en Observable Plot
  (OJS, intégré à Quarto), qui lisent des fichiers produits par `src.site.donnees` ; aucun
  Python ni Jupyter à la construction. Palette Okabe-Ito (bleu, vermillon, vert bleuté)
  dans `config.yaml` (`site.palette`), contrastes WCAG AA et lisibilité sous trois formes de
  daltonisme vérifiés par les tests. Publication par GitHub Actions sur GitHub Pages à
  chaque fusion dans `main` ; construction vérifiée à chaque PR. Article : PDF par Typst
  (fourni avec Quarto, sans installation de LaTeX) et Word.
- **Justification** : un seul outil, en français, pour le site et l'article ; rendu
  statique hébergeable gratuitement ; interactivité côté navigateur sans serveur.
- **Conséquences** : `site/`, `article/`, `src/site/`, `.github/workflows/site.yml`,
  `tests/test_site.py`. Quarto n'est pas installé sur le poste local : la construction est
  vérifiée en CI. GitHub Pages sur un dépôt privé exige un compte payant (Pro ou Team).

## 2026-12-09 — Outils de validation humaine : tirage, aveugle, mesures (D-021)

- **Session** : 07 (outils seulement, testés sur données factices ; aucun code réel du LLM).
- **Contexte** : construire l'export Excel à l'aveugle, le calcul des scores, le retest,
  l'audit de production et la correction DSL (codebook, section 12).
- **Décision** :
  - *Tirage* : parts fixes par type de texte (`validation.parts_types`, par défaut parts
    égales entre lois, projets initiaux, ordonnances et décrets, amendements à 0, comme au
    pilote), puis allocation proportionnelle (plus forts restes) entre les strates croisées
    période (législature de l'AN) × initiative × dimension prédite par le LLM (« inconnue »
    sans réponses du LLM). Graines dans `config.yaml` ; ordre aléatoire ; identifiants
    opaques (V-, R-, A-). Exclus : pilote, textes d'ancrage, dispositions exclues à la
    normalisation et l'autre échantillon (mise au point et test disjoints).
  - *Aveugle* : le classeur ne contient ni réponse du LLM ni strate qui en dérive ; titre
    sans l'en-tête « Nature n° … du … » (règle 9, comme pour le modèle) ; ni date, auteur,
    législature ou gouvernement. La clé item → disposition et métadonnées reste hors Git
    (`data/interim/validation/`) ; `validation/<nom>_ids.json` (versionné) ne porte que
    graine, items, identifiants et empreintes.
  - *Saisie* : non pertinent → dimensions laissées vides (lues NC, intensité 0), confiance
    seule exigée ; pertinent → six cases de dimension, saillance et confiance. Empreinte
    SHA-256 (16 caractères) du texte et du contexte ; textes de plus de 32 000 caractères
    continués dans la feuille « Textes longs ».
  - *Mesures* : alpha nominal (pertinence, direction avec NC comme catégorie), ordinal
    (intensité, saillance), d'intervalle (score signé direction × intensité) ; kappa non
    pondéré pour les variables nominales, quadratique sinon ; saillance comparée sur les
    dispositions jugées pertinentes des deux côtés. Erreur grave : +1 contre −1 sur une
    dimension ; mineure : tout autre désaccord de direction ou de pertinence. Biais par
    gouvernement, période, type, dimension (et thème quand la passe CAP existera) :
    accord et écart signé LLM − humain, IC 95 % par bootstrap de grappes (2 000 tirages),
    différence d'accord avec le reste.
  - *Arbitrage* : pertinence ou direction différente, ou intensité écartée de 2 ou plus ;
    fichier séparé jamais écrasé ; les codes d'origine seuls servent aux mesures.
  - *Retest* : 60 items du test, nouveaux identifiants et nouvel ordre, « à coder au plus
    tôt » 14 jours après l'export ; avertissement si le fichier est enregistré avant.
  - *Audit* : 2,5 % des dispositions codées (π connu) et toutes celles où deux passages
    divergent (π = 1) ; π conservé pour la correction DSL.
  - *DSL* : pseudo-résultat Ŷ + R/π (Y − Ŷ), moyenne ou MCO avec variance sandwich (HC0) ;
    pas de *cross-fitting*, les codes du LLM n'étant pas ajustés sur les codes humains.
- **Justification** : codebook, section 12 ; CLAUDE.md (aveugle, codes d'origine intacts) ;
  Krippendorff (2011) pour l'alpha (valeurs publiées retrouvées par les tests) ; Egami et
  al. (2023) pour DSL.
- **À confirmer par le chercheur** : part des amendements dans les échantillons (0 par
  défaut) ; parts égales entre types plutôt que proportionnelles à leur poids.
- **Conséquences** : `src/validation/`, section `validation` de `config.yaml`,
  `tests/test_validation.py`, dépendance `matplotlib`.

## 2026-12-09 — Codebook v0.1 : ambiguïtés du pilote tranchées par le chercheur (D-020)

- **Session** : 06 bis, sur décision explicite du chercheur (réponses données une à une en
  conversation aux 12 questions de `docs/ambiguites_codebook.md`).
- **Décisions de fond** :
  - sanitaire : restriction −1 en **libertés publiques**, NC en sociétal sauf effet propre ;
  - entreprises : toute nouvelle obligation ou interdiction pesant sur les entreprises est −1
    en économique, règles générales comprises (consommation, sécurité, étiquetage,
    déclaration) ; le renforcement du droit de la concurrence reste +1 ;
  - mineurs : la protection visant spécifiquement les mineurs est NC aussi en libertés
    publiques ;
  - amendement de suppression : le texte de l'article supprimé n'étant pas fourni, 0
    (intensité 0) sur la ou les dimensions que l'article semble toucher, NC ailleurs,
    confiance 1, signalé dans la justification.
- **Décisions techniques** :
  - confiance : 3 = texte clair, règle applicable sans hésitation ; 2 = règle qui demande une
    interprétation ; 1 = doute (inchangé) ;
  - instrument de Hood : définitions proposées en session 06 validées ;
  - domaine contesté : une seule valeur ; si deux se recouvrent, le plus spécifique (celui qui
    explique la direction), l'autre cité dans la justification ; « autre » = hors liste, nommé ;
  - pilote exclu des échantillons de validation (CLAUDE.md prévaut ; section 12 corrigée :
    mise au point de 150 hors pilote) ;
  - conventions de la session 06 validées : disposition non pertinente → dimensions NC et
    instrument vide ; extrait cité tiré du dispositif ; titres sans en-tête « Nature n° … du … ».
- **Exclusion** : les décrets portant publication d'un traité ou d'un accord
  (`publication_traite`, déjà marqués en D-011) sont une exclusion explicite du codebook
  (section 4), au même titre que les lois de ratification.
- **Amendements** : taux de 1 % confirmé (D-018), tirage stratifié par chambre et législature
  (`normalisation.description.strates`).
- **Exemples d'ancrage** : 13 textes réels et 3 articles de la LF 2018 (IFI) sont écartés de
  tous les tirages de validation (`codage.ancrage`, 440 dispositions), liste validée par le
  chercheur. Les exemples génériques (crédit d'impôt sectoriel, circonstance aggravante,
  bouclier tarifaire, rachat d'EDF…) ne renvoient à aucun texte sûr et ne sont pas écartés.
- **Fichiers** : `codebook/codebook_v0.md` (journal des versions : v0.1), `codebook/codebook.yaml`
  (`version: v0.1`, plus aucun `a_valider`), `src/coding/codebook.py` (rendu de l'échelle de
  confiance), `src/coding/pilote.py` (`ids_ancrage`), `config.yaml`.
- **Remplace** : les points en suspens de D-019 sur le codebook.

## 2026-12-09 — Codebook opérationnel, message envoyé au modèle et pilote (D-019)

- **Session** : 06.
- **Contexte** : le codebook v0 (Markdown, avec ses fondements théoriques) ne peut pas servir
  tel quel de prompt ; le codage passe par l'API en lots (CLAUDE.md).
- **Décision** : (1) `codebook/codebook.yaml` convertit les sections 5 à 11 et 13 sans changer
  aucune règle ; le message système en est un rendu déterministe (`src/coding/codebook.py`),
  mis en cache. (2) Le message utilisateur ne contient ni auteur, ni date, ni législature, ni
  gouvernement ; l'en-tête « Nature n° AAAA-NNN du JJ mois AAAA » est retiré des titres
  (règle 9 : le numéro porte l'année). (3) Réponse en JSON validée par schéma (section 13) et
  par des contrôles de cohérence (direction 0 ou NC ⇒ intensité 0, non pertinent ⇒ NC partout,
  50 mots au plus) ; un seul réessai automatique avec la liste des erreurs ; l'extrait cité est
  vérifié contre le texte (`extrait_trouve`), sans rejet. (4) Réflexion désactivée
  (`codage.reflexion`). (5) Pilote : 50 dispositions de la couche 1, non exclues, à parts égales
  entre lois, projets initiaux, ordonnances et décrets, graine 20261208
  (`validation/pilote_ids.json`), exclues de tous les échantillons de validation. (6) Aucun envoi
  sans `--approuve-usd` au moins égal au coût estimé ; arrêt au-delà de `budget.seuil_lot_usd`. (7) Le pilote est
  codé par Haiku 5.5 seul, sur instruction du chercheur ; aucun lot Sonnet 5.5 n'a été créé (rien
  de facturé pour ce modèle) et le rapport ne compare pas les deux modèles.
- **Justification** : voir `docs/ambiguites_codebook.md` pour les points que le codebook v0 ne
  tranche pas ; les points (2), (4) et (5) sont des choix d'ingénierie à confirmer.
- **Conséquences** : `config.yaml` (section `codage`) ; dépendance `jsonschema`.
- **Remplace** : néant.

## 2026-12-08 — Taux de tirage des amendements : 1 % (D-018)

- **Session** : 05 (suite), sur décision explicite du chercheur.
- **Contexte** : `normalisation.description.taux` était nul ; `docs/estimation_couts.md` chiffre
  les taux de 0,5, 1, 2 et 5 %.
- **Décision** : la couche 2 (description) est codée sur 1 % des amendements à coder, soit
  environ 6 044 amendements, tirés sur `alea` (graine 20170514). Elle reste secondaire et sans
  effet sur l'indice principal (D-016). Le modèle n'est pas encore choisi (après le pilote).
- **Conséquences** : `config.yaml` (`taux: 0.01`) ; coût estimé de cette couche : 1,32 $ avec
  Haiku 5.5, 20,09 $ avec Sonnet 5.5 (scénario central).
- **Remplace** : néant.

## 2026-12-08 — Saillance objective des textes, mesure des jetons, estimation des coûts (D-017)

- **Session** : 05
- **Contexte** : le codebook (section 10) fixe cinq indicateurs de saillance objective,
  calculés au niveau du texte puis attribués à ses articles, mais pas leur combinaison. La
  table des dispositions ne porte que `recours_49_3`.
- **Unité de saillance** : la loi promulguée, identifiée par son numéro « AAAA-N » (un
  rectificatif au JORF partage le numéro) ; à défaut, le dossier législatif lui-même (texte
  non promulgué, utile aux amendements de la couche 2). Articles des lois et des projets de
  loi initiaux (via `texte_promulgue_id`) héritent de l'unité de leur loi. **Décrets et
  ordonnances : saillance non applicable** (pas de débat parlementaire), aucune valeur.
- **Rattachement** : dossier AN → loi par `code_loi` du dossier (616 dossiers, tous retrouvés
  au JORF), complété par le lien NOR de D-011 ; signet du Sénat → loi par `numero` de Dosleg
  (numéro JORF), complété par les projets initiaux. `loinumjo` est le numéro de la loi dans la
  série du Sénat, non le numéro JORF : D-011 l'utilise à tort comme numéro JORF (voir
  conséquences).
- **Indicateurs** (colonnes de `saillance_textes.parquet`) : `n_amendements` (amendements
  déposés à l'AN et au Sénat, identiques comptés un par un) ; `jours_seance` (jours distincts
  d'actes « discussion en séance publique » du dossier AN, qui couvre aussi les lectures du
  Sénat et la CMP) ; `scrutin_solennel` (un acte du dossier renvoie à un scrutin AN de type
  SPS) ; `saisine_cc` (acte « saisine du Conseil constitutionnel » du dossier AN, ou saisine
  renseignée dans Dosleg) ; `recours_49_3` (table des dispositions).
- **Durée des débats** : les comptes rendus de séance ne portent aucun horodatage (seulement
  la date) ; la durée en minutes n'est pas disponible. Le nombre de jours de séance en est la
  mesure retenue. Un dossier sans acte de séance a 0 jour ; un texte absent des dossiers AN
  a une valeur manquante.
- **Indice** (`saillance_indice`, dans [0, 1]) : moyenne pondérée des composantes
  disponibles, poids égaux (`saillance.poids`). `n_amendements` et `jours_seance` sont
  ramenés à leur rang centile « à mi-rang » parmi les lois de référence (lois promulguées
  depuis le 14 mai 2017 ayant au moins un article non exclu : 463, dont 462 avec un indice) ; les trois indicateurs
  binaires valent 0 ou 1. Indice non calculé si moins de trois composantes sont disponibles
  (`saillance.min_composantes`). `saillance_classe` (1, 2, 3 : tiers de l'indice parmi les
  lois de référence) est **provisoire** ; seuils et poids sont des paramètres de robustesse
  (section 11), à fixer par le chercheur.
- **Limites** : le scrutin public solennel et la durée sont ceux de l'AN (pas de scrutin du
  Sénat) ; les 49.3 portent sur 9 lois seulement (le marquage ne couvre que l'AN, D-011) ; le
  rang centile fait peser les gros textes (lois de finances) sur le haut de l'échelle.
- **Jetons** : 200 dispositions non exclues, graine 20170514, 33 ou 34 par strate (lois,
  projets initiaux, ordonnances, décrets, amendements AN, amendements Sénat), comptées avec
  `messages.count_tokens` (gratuit). Rapport mesuré : 0,39 à 0,42 jeton par caractère
  (R² ≥ 0,99), identique pour Haiku 5.5 et Sonnet 5.5. Détail : `analysis/jetons.json`.
- **Estimation** : `docs/estimation_couts.md` (Batch API, codebook en cache, deux modèles,
  scénarios central et haut, taux de 0,5, 1, 2 et 5 % pour les amendements, sans choisir). Les
  trois tranches aléatoires (50, 150, 400) sont tirées dans la couche 1.
- **Conséquences** : `src/analysis/saillance.py`, `statistiques.py`, `src/coding/jetons.py`,
  `estimation.py` ; `config.yaml` (sections `saillance` et `estimation`) ; sorties non
  versionnées `data/processed/saillance_*.parquet`, `longueurs.parquet`,
  `jetons_echantillon.parquet`. À corriger plus tard dans `dispositions.py` : le lien projet
  initial → loi par `loinumjo` (D-011) devrait utiliser `numero` ; 34 articles de projets
  initiaux restent sans loi.
- **Remplace** : néant.

## 2026-12-08 — Suppression de la couche « préférences révélées » et de l'avis du gouvernement (D-016)

- **Session** : 04 (suite), sur décision explicite du chercheur.
- **Décision** : le projet mesure les politiques adoptées, non ce que le gouvernement
  voulait. La couche 2 du codebook v0 (« préférences révélées » : amendements du
  gouvernement, amendements discutés en séance croisés avec l'avis du gouvernement,
  amendements retenus au 49.3) est supprimée, ainsi que la variable « Avis du
  gouvernement ».
- **Nouvelles couches** : 1 = cœur (inchangée : projets initiaux et textes finaux, par
  article) ; 2 = description, un échantillon aléatoire de tous les amendements (l'ancienne
  couche 3), tiré sur `alea` (`normalisation.description` dans `config.yaml`, taux à fixer).
- **Justification** : les amendements adoptés figurent déjà dans les textes promulgués,
  codés en couche 1 ; l'effet du Parlement reste mesuré par l'écart entre projet initial
  et loi promulguée. L'ancienne couche 2 (188 195 amendements) était le premier poste de
  dépense API prévu.
- **Modifications** :
  - codebook v0 (section des couches, tableau des variables, limites), CLAUDE.md
    (Corpus), `sessions/README.md` (session 16) ;
  - `dispositions.py` : plus de colonnes `avis_gouvernement`, `source_avis`,
    `motif_couche` ; tous les amendements en couche 2 ; le représentant d'un groupe
    d'identiques est le plus petit numéro (union des auteurs inchangée) ;
  - retrait de `avis_cr.py`, `avis_llm.py`, `avis_corrige.py`, de leurs tests et du
    fichier de codage `validation/avis_gouvernement/avis_a_coder.xlsx` (restent dans
    l'historique git). PR #12 (comptes rendus XV) fermée sans fusion.
- **Remplace** : D-004 (avis), D-012, D-013 (PR #12), D-014, D-015. La colonne
  `recours_49_3` reste, comme attribut descriptif des textes.
- **Résultat** : 770 222 dispositions, 706 541 non exclues ; couche 1 = 102 171,
  couche 2 = 604 370 amendements (fusions d'identiques inchangées : 266 371).
- **Limite** : le site et l'article ne distinguent plus ce que le gouvernement voulait de
  ce que le Parlement lui a imposé, sauf par l'écart projet initial / loi promulguée.

## 2026-12-08 — Corrigé humain des avis du gouvernement, à l'aveugle (D-015)

- **Session** : 04 (suite)
- **Contexte** : D-014 montre que l'accord avec les règles ne permet pas de choisir la
  méthode de classement des avis, puisque les règles se trompent elles aussi. Le chercheur
  code donc un échantillon à l'aveugle.
- **Échantillon** (`src/validation/avis_corrige.py`, graine 20171121) : 100 interventions,
  238 amendements.
  - 60 viennent de l'échantillon du test D-014 (15 par avis F/D/S/R des règles), pour
    comparer règles, Haiku v1, Sonnet v1 et Haiku v2 sur les mêmes cas.
  - 40 viennent des interventions que les règles n'ont pas classées (30 indéterminées,
    10 mixtes), cible du lot complet. Les deux consignes LLM y seront appliquées après le
    codage (≈ 0,02 $).
  - Ordre mélangé, codes opaques A001–A100.
- **Aveugle** : le fichier `validation/avis_gouvernement/avis_a_coder.xlsx` ne contient
  que le texte de l'intervention, les numéros d'amendements et l'avis de la commission
  repéré automatiquement (information aussi donnée au LLM, nécessaire pour les « même
  avis »). Il ne contient ni réponse des règles ou du LLM, ni date, législature,
  gouvernement ou orateur. La strate est dans un manifeste non versionné
  (`data/interim/an/avis_llm/corrige_manifeste.parquet`).
- **Codage** : un avis par intervention (favorable, defavorable, sagesse, retrait,
  aucun_avis) ou « differencie » avec un avis par numéro. Le fichier codé rendu n'est
  jamais modifié ; un arbitrage éventuel se fait dans un fichier séparé.
- **Critère proposé** : retenir pour le lot complet la méthode la plus juste sur les 40
  cas non classés, si elle atteint au moins 90 % ; les 60 cas du test mesurent l'erreur des
  règles sur les avis qu'elles classent déjà.
- **Limites** : codeur unique ; 40 cas cibles seulement (intervalle de confiance large).

## 2026-12-08 — Test du classement des avis par LLM : non concluant sans corrigé humain (D-014)

- **Session** : 04 (suite)
- **Contexte** : D-012 laisse environ 7 100 amendements AN sans avis net (indéterminé ou
  mixte). Option prévue : les faire classer par l'API Claude, après un test d'accord avec
  les avis déjà classés par les règles.
- **Méthode** : `src/normalize/avis_llm.py`. 200 interventions longues (≥ 250 caractères,
  50 par avis F/D/S/R), tirées avec la graine 20170514, sorties structurées (schéma JSON),
  effort `low`. Le script n'envoie rien sans `--envoyer`, contrôle le seuil de
  `config.yaml` et journalise la consommation réelle par requête
  (`data/interim/an/avis_llm/`).
- **Résultats**, coût réel total 0,53 $ :
  - **v1** (une étiquette par intervention, dont « mixte ») : Haiku 5.5 85,5 % d'accord
    avec les règles, Sonnet 5.5 84,5 %, Haiku-Sonnet 92,5 %. Sur les interventions qui
    portent sur un seul amendement : 92 à 93 %. Sur les 19 cas où les deux modèles
    contredisent ensemble les règles, la plupart sont des erreurs des règles : « avis
    favorable » visant un avis médical, « retirer » visant un contenu, « retrait, sinon
    sagesse » codé sagesse, « même avis défavorable » codé sagesse. Les autres sont des avis
    différenciés que l'étiquette « mixte » ne peut pas rendre.
  - **v2** (une étiquette par amendement) : Haiku 79,3 % sur 469 amendements. Le modèle
    devient trop prudent : 54 « aucun avis », dont plusieurs fautifs (« Avis favorable aux
    deux amendements »), mais d'autres justes (avis visant un amendement non listé).
- **Décision** : pas de lot complet pour l'instant. L'accord avec les règles n'est pas un
  bon critère, puisque les règles se trompent elles aussi sur les interventions longues. Il
  faut un corrigé humain, à l'aveugle, sur un échantillon d'avis avant de choisir entre
  règles, Haiku v1 et Haiku v2. Haiku 5.5 suffit : il est aussi bon que Sonnet 5.5, pour un
  vingtième du coût.
- **Limites** : interventions longues seulement, donc les cas difficiles. Le test a tourné
  après l'ajout des comptes rendus XV (D-013) : l'échantillon compte 110 interventions de
  la XVe, 44 de la XVIe et 46 de la XVIIe ; les tests v1 et v2 portent sur les mêmes 200.
- **Fichiers** : `src/normalize/avis_llm.py`, `tests/test_avis_llm.py`, `config.yaml`
  (`api.tarifs`, `avis_llm`).

## 2026-12-08 — Avis du gouvernement extrait des comptes rendus de l'AN par règles (D-012)

- **Session** : 04
- **Contexte** : D-004 (avis absent des données structurées de l'AN). Le Sénat le donne
  dans Ameli (`avgid` : F, D, S, R ; « N » néant = sans avis).
- **Options envisagées** : (A) règles textuelles sur les comptes rendus Syceron ;
  (B) LLM sur toutes les interventions ; (C) A puis LLM sur le seul reliquat.
- **Décision** : (A), sans appel à l'API (`src/normalize/avis_cr.py`). (C) reste possible
  sur accord du chercheur (estimation ci-dessous).
- **Méthode** : paragraphes lus dans l'ordre ; ceux qui portent `adt` (numéro) et `bibard`
  (numéro du texte) ouvrent un groupe d'amendements discutés ensemble (numéros cités par le
  président ajoutés) ; l'avis vient (1) de la **formule de vote** du compte rendu
  (« repoussé par la commission et le gouvernement », « accepté par le gouvernement »,
  « … s'en remet à la sagesse »), qui prime ; sinon (2) de l'**intervention d'un membre du
  gouvernement** (balise `qualite`), de préférence celle qui suit « Quel est l'avis du
  gouvernement ? », hors interruptions et présentation d'un amendement. Classement : formules
  explicites (« avis défavorable », « demande de retrait »…) cherchées dans tout le texte,
  sinon mots-clés dans la première et les deux dernières phrases ; « même avis » ou « je
  rejoins la rapporteure » = avis de la commission ; R prime sur « sinon défavorable » ;
  avis différenciés dans un groupe lus par numéro (« défavorable aux nos 49 et 391,
  favorable au no 872 »). Codes de sortie : favorable, defavorable, sagesse, retrait,
  `mixte`, `indetermine` ; `source_avis` = `compte_rendu_formule`, `compte_rendu_intervention`
  ou `ameli`. Pas d'avis pour les amendements dont le gouvernement est l'auteur.
- **Résultats** (comptes rendus XVIe et XVIIe, 976 séances, 29 s) : 45 825 amendements
  discutés repérés ; avis net pour 79 % (D 23 951, F 5 800, R 4 749, S 1 849),
  indéterminé 6 083, mixte 1 023, aucune intervention du gouvernement 2 370. Contrôle
  ponctuel des extraits (`logs/s04_controle_avis*.txt`, non versionnés) : classements
  cohérents ; les indéterminés sont surtout des réponses argumentées sans formule d'avis.
- **Limites** : pas de comptes rendus de la XVe (D-005) : aucun avis AN de juin 2017 à
  juin 2022 ; groupe en discussion commune parfois approximatif (un avis donné pour le
  sous-amendement peut être appliqué à l'amendement) ; seul `taille_groupe` le signale.
- **Option LLM (C), non lancée** : 2 406 interventions distinctes (7 106 amendements
  indéterminés ou mixtes), ≈ 1,3 M jetons d'entrée : Claude Haiku 5.5 ≈ 0,16 $ (Batch
  0,08 $) ; Sonnet 5.5 ≈ 3,3 $ (1,6 $) ; Opus 5.5 ≈ 6,6 $ (3,3 $). Tarifs au 2026-11-03.
- **Conséquences** : `data/interim/an/avis_cr.parquet` (une ligne par compte rendu, texte
  et amendement, avec l'intervention complète pour contrôle), colonnes `avis_gouvernement`
  et `source_avis` de la table des dispositions.
- **Remplace** : la décision en suspens de D-004.

## 2026-12-08 — Table des dispositions : schéma, couches, exclusions, identiques (D-011)

- **Session** : 04
- **Sortie** : `data/processed/dispositions.parquet` (`src/normalize/dispositions.py`),
  une ligne par disposition ; colonnes : `id`, `source` (an, senat, jorf),
  `type_disposition` (article, amendement), `type_texte`, `version` (initiale, finale),
  `stade` (séance, commission), `date`, `date_publication`, `legislature`, `gouvernement`,
  `regime_majoritaire`, `initiative`, `auteurs`, `auteurs_libelle`, `nb_identiques`,
  `ids_identiques`, `sort`, `avis_gouvernement`, `source_avis`, `recours_49_3`, `couche`,
  `motif_couche`, `exclusion`, `texte_id`, `texte_titre`, `dossier_id`, `nor`,
  `numero_article`, `ordre`, `article_vise`, `texte`, `expose`, `lien`,
  `texte_promulgue_id`, `projet_initial_id`, `alea`.
- **Dates et rattachements** : date = signature du texte (JORF ; à défaut publication),
  dépôt (projet, amendement). Gouvernement, régime et législature d'après `config.yaml`,
  intervalle `[début, fin)` ; ajout du numéro de législature aux régimes. Avant le
  15 mai 2017 (gouvernement Cazeneuve) : `gouvernement` nul. Les amendements gardent la
  législature de la source ; ceux du Sénat reçoivent celle de l'AN à leur date.
- **Couche 1** : articles des lois, ordonnances et décrets du JORF (version finale) ;
  articles des projets de loi **déposés au Sénat** (Akoma Ntoso, première étape « déposé au
  Sénat », premier fichier de dépôt du dossier ; version initiale). Lien projet → loi :
  signet du dossier → Dosleg (`loinumjo`, `date_loi` → « AAAA-N ») → JORF, sinon NOR ;
  lien inverse sur les articles de la loi (`projet_initial_id`). Projets déposés à l'AN :
  pas de version initiale (lacune D-008).
- **Couche 2** : amendements du gouvernement (AN `est_gouvernement` ; Sénat `nomentid 5`,
  D-010), commission comprise ; amendements de séance « discutés » : sort adopté, rejeté
  ou retiré, avis du gouvernement connu, ou repérés dans un compte rendu (D-012).
  **Couche 3** : tous les autres amendements ; aucun tirage ici : `alea` (SHA-256 de
  l'identifiant et d'une graine, `normalisation.couche3.graine`) permet un tirage
  reproductible au taux `normalisation.couche3.taux`, **à fixer par le chercheur**.
- **49.3** : un dossier AN est marqué s'il porte une décision « considéré comme adopté…
  article 49, alinéa 3 » ou une motion de censure hors dossiers « Engagement de la
  responsabilité gouvernementale » (motions de l'article 49, alinéa 2) ; la marque passe aux
  amendements du dossier et à la loi (par le NOR du dossier). Les amendements **retenus**
  par le gouvernement dans le texte soumis au 49.3 ne sont pas identifiables dans les
  données structurées : ils restent à repérer (comptes rendus, liste annexée).
- **Exclusions marquées, jamais supprimées** (`exclusion`, premier motif dans l'ordre de
  `src/normalize/exclusions.py`) : `hors_periode` (publié avant le 14 mai 2017 ou sans
  date de publication, ex. textes anciens remontés par LEGI) ; `decret_individuel` (décret
  sans numéro : nominations, naturalisations… ; couche 1 = décrets réglementaires) ;
  `ratification_traite` (« autorisant la ratification / l'approbation / l'adhésion ») ;
  `publication_traite` (décret « portant publication » d'un accord international,
  **assimilé à la ratification de traité : à confirmer**) ; `loi_reglement` ;
  `codification` (ordonnance ou décret « portant partie législative / réglementaire du
  code ») ; `habilitation_ordonnance` (article d'habilitation, art. 38 C.) ;
  `ratification_ordonnance` (article qui ne fait que ratifier) ; `entree_vigueur_execution`
  (article d'exécution « … est chargé de l'exécution » ou d'entrée en vigueur pure, 400
  caractères au plus ; les autres dispositions de coordination ou rédactionnelles restent
  au codage, « non pertinent ») ; `texte_non_legislatif` (amendement à une proposition de
  résolution, AN `PNRE`, Sénat PPR) ; `motion` (motions enregistrées dans Ameli). Les
  amendements portant sur un texte exclu ne sont pas marqués. Ameli est filtré à la
  lecture sur les dépôts depuis le 14 mai 2017 (base historique complète).
- **Identiques** : même source, même organe d'examen (séance ou commission), même texte
  amendé, même article visé, même alinéa et même dispositif (minuscules, sans accents ni
  ponctuation) ; dispositifs vides jamais fusionnés. L'organe et l'alinéa ont été ajoutés
  après contrôle : sans eux, des « L'alinéa est supprimé. » visant des alinéas différents
  (réforme des retraites 2020) et des amendements de commission et de séance sur le même
  texte (PLFRSS 2023) étaient fusionnés.
  Représentant : amendement du gouvernement, puis couche la plus basse, avis connu, plus
  petit numéro ; `auteurs` = union ordonnée, `ids_identiques` = les autres, avis repris
  d'un identique si besoin. Auteurs AN = identifiants PA… (auteur et cosignataires), à
  résoudre avec le référentiel AMO ; Sénat = noms (Ameli `amdsen`), commission ou
  « Gouvernement ».
- **Liens** : Légifrance (`/jorf/article_jo/<id>`), Sénat (`/leg/<fichier>.html`,
  `/amendements/[commissions/]<session>/<texte>/Amdt_<num>.html`), AN
  (`/dyn/<lég.>/amendements/<texte>/<organe>/<numéro>`) : formats AN et Sénat à vérifier
  sur quelques cas.
- **Résultats** (2026-12-08, 125 s) : 770 222 dispositions, 706 541 non exclues ; couche 1
  102 171 (articles), couche 2 188 195 (175 446 discutés en séance, 12 749 du
  gouvernement), couche 3 416 175 ; 266 371 amendements fusionnés avec un identique ;
  exclusions : `decret_individuel` 32 240, `codification` 12 668 (34 textes),
  `entree_vigueur_execution` 11 612, `texte_non_legislatif` 3 209, `publication_traite`
  2 667, `habilitation_ordonnance` 364, `ratification_traite` 311, `motion` 284,
  `ratification_ordonnance` 189, `hors_periode` 93, `loi_reglement` 44. Les données
  traitées (`data/processed/`) ne sont plus versionnées (`.gitignore`) : elles iront dans
  les releases.
- **Appariement des avis AN** : sur (législature, numéro du texte, numéro), puis, à défaut,
  sur (législature, dossier, numéro) avec la première séance postérieure au dépôt : le
  compte rendu cite souvent le numéro du projet alors que les amendements de séance portent
  sur le texte de la commission (ex. projet de loi agricole 2024). Premier passage seul :
  67 % des amendements des comptes rendus retrouvés.
- **Questions au chercheur** : taux de tirage de la couche 3 ; `publication_traite` ;
  sort des décrets numérotés mais individuels (dissolutions, déclarations d'utilité
  publique : gardés, codés « non pertinent » le cas échéant).

## 2026-12-08 — Collecte complète : durées, anomalies des sources, repères pour la normalisation (D-010)

- **Session** : 03
- **Durées mesurées** (2026-12-08, connexion domestique) : téléchargement JORF + LEGI
  3,0 Go en 51 min (≈ 1 Mo/s côté DILA) ; Sénat (Dosleg, Ameli, 5 004 textes Akoma
  Ntoso, 329 Mo) en 1 h 29 ; conversion Sénat 84 s ; conversion JORF 7 min pour les
  textes et articles, puis LEGI en deux lectures de l'archive : 2 h 27 au total (pic
  mémoire ≈ 8,7 Go pendant la première). Les estimations de la PR (20 à 45 min) étaient
  trop basses.
- **Anomalies des sources (laissées telles quelles, signalées)** :
  - deux fichiers Akoma Ntoso sont tronqués sur le serveur du Sénat lui-même
    (`pjl22-220`, `tas22-035` : même taille en ligne et en local, XML coupé) ; le parseur
    les signale et continue. À retélécharger plus tard ou à remplacer par le texte HTML ;
  - quelques dates aberrantes dans Akoma Ntoso (ex. « 0202-03-26 ») : 9 textes datés
    avant 2019 alors que la base commence en décembre 2019 ; à traiter à la normalisation ;
  - 10 % des textes Akoma Ntoso sans NOR, presque tous des propositions de résolution
    (hors corpus) ou de loi.
- **Repères Ameli pour la normalisation** (pas de modification de code) :
  - l'auteur « Gouvernement » est l'entité `nomentid = 5` (table `ent`, type `B` ; table
    `cab`). La table `gvt` liste les membres du gouvernement intervenants, pas les
    auteurs : ne pas l'utiliser pour repérer les amendements du gouvernement ;
  - depuis le 14 mai 2017 : 242 560 amendements (196 756 hors commission), dont 5 430 du
    gouvernement ; avis du gouvernement renseigné sur ≈ 36 % des amendements de séance,
    stable d'une année sur l'autre (D 49 853, F 12 258, R 5 407, S 3 204) ;
  - le préfixe `COM-` du numéro distingue les amendements de commission.
- **Volumes JORF** : 37 346 textes publiés du 2017-05-16 au 2026-12-08 (846 lois,
  19 lois organiques, 1 loi constitutionnelle, 511 ordonnances, 35 969 décrets dont
  13 719 numérotés), 160 340 articles.
- **Volumes LEGI** : 222 467 liens de modification venant de 10 253 textes du corpus
  (9 450 décrets, 424 lois, 362 ordonnances, 16 lois organiques, 1 loi constitutionnelle),
  283 780 versions d'articles, aucune version « avant » introuvable. Types : MODIFIE
  114 354, CREE 54 335, ABROGE 47 764, TRANSFERE 3 202, DEPLACE 2 293, et quelques
  centaines de MODIFICATION, ABROGATION, CREATION. Pas de version « avant » pour 57 653
  liens (créations surtout ; 924 MODIFIE dont l'article n'a pas de version antérieure
  dans LEGI) ; pas de version « après » pour les 47 935 abrogations, comme prévu (D-008).
  Dates d'effet aberrantes : 2 879 avant le 14 mai 2017 et 577 après 2030 (jusqu'à
  2222-02-22, vraisemblablement une date conventionnelle d'entrée en vigueur différée), 529 nulles ; à traiter à la normalisation.
- **Conséquences** : résumés dans `logs/controle_senat_complet.txt`,
  `logs/controle_legi_complet.txt` et `logs/parsing_*_complet.txt` (non versionnés) ; PROGRESS et PR mis à jour.

## 2026-12-08 — Remplacement de l'API PISTE par les archives DILA validé (D-009)

- **Session** : 03
- **Contexte** : D-008 adoptait les archives ouvertes de la DILA pour `jorf.py` sous
  réserve de validation, `sessions/session_03.md` prévoyant l'API Légifrance (PISTE).
- **Décision** : le chercheur valide le remplacement (réponse « Oui », 2026-12-08). L'API
  PISTE n'est pas utilisée ; aucun identifiant PISTE n'est requis dans `.env`.
- **Source** : `https://echanges.dila.gouv.fr/OPENDATA/` (fonds JORF et LEGI : archive
  globale la plus récente puis archives quotidiennes postérieures).
- **Licence** : Licence Ouverte / Open Licence 2.0 (Etalab) ; mention « DILA » et date de
  mise à jour.
- **Justification** : aucun compte ni quota ; source officielle (la DILA édite le JORF et
  Légifrance) ; collecte exhaustive de tous les textes publiés depuis le 14 mai 2017 et
  de l'historique des versions consolidées, au lieu d'appels texte par texte.
- **Méthode** : développement sur échantillon (archives quotidiennes, mois 2026-11) ; les
  archives globales (JORF ≈ 1,6 Go, LEGI ≈ 1,2 Go) sont téléchargées par le chercheur avec
  `uv run python -m src.collect.jorf telecharger`.
- **Remplace** : la réserve de validation de D-008 (le reste de D-008 s'applique).

## 2026-12-08 — Journal officiel et droit consolidé : archives DILA plutôt que l'API PISTE (D-008)

- **Session** : 03
- **Contexte** : `sessions/session_03.md` prévoyait l'API Légifrance (PISTE), qui demande un
  compte et des identifiants absents de `.env`. La DILA publie aussi, sans compte, les
  fonds complets du JORF et de LEGI sur `echanges.dila.gouv.fr/OPENDATA/`.
- **Options envisagées** : (A) attendre le compte PISTE et interroger l'API texte par
  texte (quotas, des dizaines de milliers d'appels) ; (B) archives ouvertes DILA ;
  (C) moissonner le site Légifrance (exclu : conditions d'utilisation).
- **Décision** : (B), sous réserve de validation par le chercheur (question posée en
  session ; aucune réponse à l'ouverture de la PR). Rien n'empêche d'ajouter PISTE plus
  tard pour des vérifications ciblées.
- **Sources** : pour chaque fonds, la dernière archive globale
  (`Freemium_jorf_global_*`, 1,6 Go ; `Freemium_legi_global_*`, 1,2 Go, refaites
  périodiquement) puis les archives quotidiennes postérieures (≈ 2 à 18 Mo chacune), avec
  les listes `liste_suppression_*.dat`. Lecture en flux, sans extraction sur disque.
- **Périmètre** : natures `LOI`, `LOI_ORGANIQUE`, `LOI_CONSTIT`, `ORDONNANCE`, `DECRET`
  (`config.yaml`), publiées depuis `periode.debut`. Tous les décrets sont gardés, y
  compris individuels (nominations) : le tri « décret réglementaire » (codebook, section 4)
  se fera à la normalisation (indices : numéro, titre « portant nomination »).
- **Avant / après** : dans LEGI, une version d'article consolidé porte des liens
  `MODIFIE`, `CREE`, `ABROGE`… (sens « cible ») vers le texte publié qui l'a produite.
  Pour chaque lien vers un texte JORF retenu : version « après » = cette version,
  « avant » = la version qui la précède dans la liste `VERSIONS` ; création : pas
  d'avant ; abrogation : la version liée est le dernier texte en vigueur (« avant »),
  pas d'après. Le rattachement à l'article JORF modificateur se fait par
  (identifiant du texte, numéro d'article) à la normalisation.
- **Texte** : contenus HTML de la DILA ramenés à du texte (un paragraphe ou `<br/>` par
  ligne, espaces insécables → espace, trait d'union insécable → « - »).
- **Échantillon** : mois de publication **2026-11**, tiré des seules archives
  quotidiennes (≈ 280 Mo) pour éviter 2,8 Go de téléchargement en développement ; le
  mois de l'AN et du Sénat (2026-03) exigerait les archives globales. Les versions
  « avant » antérieures à la dernière globale manquent dans l'échantillon (compte dans
  le résumé) ; elles seront présentes après le téléchargement complet.
- **Licence** : Licence Ouverte / Open Licence 2.0 (Etalab), mention « Direction de
  l'information légale et administrative (DILA) » et date de mise à jour. La DILA
  rappelle (`AVERTISSEMENT-Donnees_a_caractere_personnel.pdf`) que certains textes
  contiennent des données personnelles : pas de réindexation nominative ; à rappeler
  sur le site.
- **Lacune** : les projets de loi **initiaux** (couche 1 du codebook) ne sont ni dans le
  JORF ni dans les données AN ; le Sénat ne les fournit, article par article, que depuis
  décembre 2019 et pour les textes déposés ou transmis au Sénat (D-007). Source à
  trouver pour 2017-2019 et pour les projets déposés à l'AN (session à prévoir).
- **Conséquences** : `src/collect/jorf.py`, `src/collect/jorf_parse.py`, section
  `collecte.jorf` de `config.yaml`, tables `data/interim/jorf/` (`textes`, `articles`,
  `legi_modifications`, `legi_versions`), extraits fixes `tests/fixtures/jorf/`.

## 2026-12-08 — Sources du Sénat et licence (D-007)

- **Session** : 03
- **Sources retenues** (`config.yaml`, section `collecte.senat`) :

  | Jeu | Contenu | Format, taille |
  | --- | --- | --- |
  | Dosleg | dossiers législatifs, lectures, textes (métadonnées), rapports, scrutins et votes nominatifs | dump PostgreSQL, 16 Mo compressé (130 Mo) |
  | Ameli | amendements (commission et séance) : dispositif, objet, auteurs, **avis de la commission et du gouvernement**, sort | dump PostgreSQL LATIN1, 270 Mo compressé (1,25 Go) |
  | Akoma Ntoso (« Monalisa ») | dispositif article par article de chaque texte déposé ou adopté au Sénat depuis le 1er décembre 2019, avec le NOR | un XML par texte (≈ 5 000 fichiers, ≈ 200 Mo) |

- **Choix techniques** : les dumps sont lus sans serveur PostgreSQL (`src/collect/pgdump.py` :
  blocs `COPY`, types tirés des `CREATE TABLE`, encodage lu dans `SET client_encoding`),
  une table Parquet par table SQL, **sans filtre de période** (le filtrage se fera à la
  normalisation : coût faible, aucune perte). Téléchargement par la mécanique de l'AN
  (manifeste, reprise) ; les textes Akoma Ntoso ne sont retéléchargés que si la date
  de mise à jour annoncée par `depots.xml` / `adoptions.xml` a changé. `www.senat.fr`
  compresse à la volée : requêtes en `Accept-Encoding: identity` pour que la taille
  annoncée soit celle du fichier.
- **Texte des articles (Akoma Ntoso)** : ordre de lecture rétabli (dans le XML, le
  contenu d'un alinéa suit ses sous-alinéas) ; numéros d'alinéa (« 1° », « a) ») gardés
  une fois ; mention de l'article conservée à part (« (Supprimé) », « (Non modifié) ») ;
  espaces et traits d'union insécables normalisés comme pour le JORF.
- **Apport pour D-004** : Ameli donne l'avis du gouvernement (`avgid`) et de la commission
  (`avcid`) sur chaque amendement du Sénat ; l'échantillon de mars 2026 : 55 avis du
  gouvernement sur 475 amendements (les autres sont des amendements de commission).
- **Échantillon** : mois **2026-03** (même mois que l'AN) : amendements déposés dans le
  mois ; dossiers ayant un texte daté du mois, une loi promulguée dans le mois ou un
  amendement de l'échantillon (dossier complet) ; scrutins du mois ; textes Akoma Ntoso
  du Sénat datés du mois. Dumps réduits au même format que les dumps complets.
- **Licence** : licence de réutilisation du Sénat (`data.senat.fr/licence/`), calquée sur
  la Licence Ouverte : réutilisation libre, y compris commerciale, avec mention de la
  source (« Sénat ») et de la date de mise à jour ; compatible CC-BY 2.0 et OGL. Les
  extraits fixes de `tests/fixtures/senat/` peuvent donc être versionnés.
- **Conséquences** : `src/collect/senat.py`, `senat_parse.py`, `pgdump.py`, `akn.py` ;
  tables `data/interim/senat/{dosleg,ameli,akn}/`.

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
