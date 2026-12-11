# Session 24 — Site : explorateur des textes et jeu « À vous de coder »

Modèle conseillé : Opus · Coût API : 0 · Branche : `session-24/site-explorateur-jeu` · Issue #53

## À lire

`CLAUDE.md`, `PROGRESS.md`, `docs/livrables.md` (section Site). Pas le codebook.

## Tâches

1. Données : `src.site.explorateur` produit, à partir des codes de production et des
   réponses de l'IA (données locales), des fichiers JSON versionnés dans `site/corpus/` :
   la liste des textes, un fichier par texte (articles, codes, extrait cité, justification,
   lien Légifrance) et le paquet de mesures du jeu. La CI ne relance pas ce script.
2. Masquage (choix du chercheur, 2026-12-11) : même règle que D-050 jusqu'au retest. Les
   textes qui contiennent un article du pilote, de l'ancrage ou d'un échantillon de
   validation restent listés, sans aucun code ; un réglage de `config.yaml` les rouvre
   après le retest.
3. Page « Explorateur » : recherche par titre, filtres (type, gouvernement, dimension),
   fiche d'un texte avec ses articles, leurs codes, la justification et l'extrait cité.
4. Page « À vous de coder » : une mesure tirée au hasard dans un paquet équilibré (autant
   dans chaque sens), le lecteur choisit le sens, puis voit le code, la règle du codebook
   appliquée, l'extrait et la justification ; score de la partie.
5. Accessibilité (sens jamais signalé par la seule couleur, clavier, téléphone) ; textes de
   l'IA insérés comme texte, jamais comme HTML.

## Fin de session

Tests verts, PR liée à l'issue, `PROGRESS.md` mis à jour, rappel de `/clear`.
