# Ambiguïtés rencontrées en convertissant le codebook v0 (session 06)

**Toutes tranchées par le chercheur le 2026-12-09 (DECISIONS D-020, codebook v0.1).** Le texte
ci-dessous décrit les questions telles qu'elles se posaient au pilote.

## Bloquantes pour le sens des codes

1. **Amendement de suppression (règle 5).** La règle suppose de lire l'article visé, mais la
   table des dispositions ne donne à l'amendement que le numéro de l'article visé, pas son
   texte. Sans ce texte, la direction d'un amendement de suppression est indéterminable.
   Ne concerne pas la couche 1 ni le pilote. Options : joindre le texte de l'article visé au
   message (coût en jetons), ou coder ces amendements « 0, confiance 1 ».
2. **Confiance (1 à 3).** Seul le niveau 1 est défini (règles 4 et 12). Que signifient 2 et 3 ?
   Proposition : 3 = texte clair et règle applicable sans hésitation ; 2 = application d'une
   règle qui demande une interprétation.
3. **Instrument de Hood.** Le codebook donne les quatre valeurs mais aucune définition
   opérationnelle (section 3 non reprise). Les gloses de `champs_secondaires.instrument` sont
   une proposition : à valider ou remplacer.
4. **Sanitaire.** Défaut « −1 (libertés publiques ou sociétal) » : quelle dimension quand le
   texte touche les deux ? Le modèle choisira seul tant que ce n'est pas précisé.

## Mineures

5. **Disposition non pertinente.** La section 5 dit qu'elle n'est pas codée sur les
   dimensions ; la section 13 impose pourtant l'objet `dimensions`, `saillance`, `confiance`
   et `instrument`. Convention retenue : NC / 0 partout, saillance et confiance 1 à 3,
   `instrument` vide.
6. **Domaine contesté.** Une seule valeur par disposition, sans règle de priorité si deux
   domaines se recouvrent ; « autre » n'est pas défini.
7. **Extrait cité.** « Citation exacte du passage décisif » : pour un amendement, la
   consigne impose de citer le dispositif, jamais l'exposé sommaire (règle 1). Le script
   vérifie que l'extrait figure dans le texte (`extrait_trouve`) sans rejeter la réponse.
8. **Règle 9 et titres.** Les titres contiennent le numéro et la date du texte. Le script
   retire l'en-tête « Nature n° AAAA-NNN du JJ mois AAAA » ; les titres de type « loi de
   finances pour 2019 » ou les références à d'autres textes datés dans le corps restent.
   À confirmer, et à décider pour les dates citées dans le corps du texte.
9. **Anti-discrimination.** « Obligations pour les employeurs » : le tableau économique
   classe en −1 toute « nouvelle obligation pesant sur les entreprises » ; une règle générale
   (consommation, concurrence, sécurité) est donc aussi −1, sans lien avec le domaine contesté.
10. **Mineurs.** Protection NC en sociétal ; rien sur la dimension libertés publiques
    (restriction d'accès pour mineurs).
11. **Exemples d'ancrage.** Ce sont des formulations stylisées sans identifiant de texte réel :
    aucun texte ne peut être écarté du tirage tant que `codage.pilote.exclure_ids` est vide.
    Faut-il désigner les textes réels (retraites, ISF, loi travail, etc.) ?
12. **Pilote et mise au point.** La section 12 compte les 50 du pilote dans les 150 de la mise
    au point ; CLAUDE.md et session 07 les excluent des échantillons de validation. Les codes
    du pilote sont donc montrés dans le rapport (échantillon non destiné à la validation à
    l'aveugle). À confirmer.
