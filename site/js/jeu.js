// Jeu « À vous de coder » (session 24, DECISIONS D-052). Paquet : site/corpus/jeu.json, écrit
// par src.site.explorateur (autant de mesures dans chaque sens pour une même dimension).
(() => {
  const { DIMENSIONS, el, dateFr, pluriel } = window.BilanSite;
  const racine = document.getElementById("jeu");
  if (!racine) return;
  const base = racine.dataset.base || "corpus/";
  const LIBELLE = Object.fromEntries(DIMENSIONS);

  let paquet = [], regles = {}, i = 0, accords = 0, repondues = 0;

  racine.replaceChildren(el("p", {}, "Chargement des mesures…"));
  Promise.all([base + "jeu.json", base + "textes.json"].map((u) =>
    fetch(u).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })))
    .then(([jeu, textes]) => {
      paquet = jeu;
      regles = textes.regles;
      if (!paquet.length) {
        racine.replaceChildren(el("p", {}, "Aucune mesure n'est disponible pour l'instant."));
        return;
      }
      nouvellePartie();
    })
    .catch(() => racine.replaceChildren(el("p", { class: "explo-erreur" },
      "Les mesures n'ont pas pu être chargées. Rechargez la page.")));

  function melanger(t) {
    const a = t.slice();
    for (let k = a.length - 1; k > 0; k--) {
      const j = Math.floor(Math.random() * (k + 1));
      [a[k], a[j]] = [a[j], a[k]];
    }
    return a;
  }

  function nouvellePartie() {
    paquet = melanger(paquet);
    i = 0; accords = 0; repondues = 0;
    afficher();
  }

  function score() {
    return el("p", { class: "jeu-score", "aria-live": "polite" },
      `Mesure ${Math.min(i + 1, paquet.length)} sur ${paquet.length}`,
      repondues ? ` · vous avez codé comme l'IA ${accords} fois sur ${repondues}` : "");
  }

  function afficher() {
    const m = paquet[i];
    const nomDim = LIBELLE[m.dim];
    const rappel = el("details", { class: "jeu-rappel" },
      el("summary", {}, `Rappel des règles du codebook pour la dimension ${nomDim.toLowerCase()}`),
      el("p", {}, el("strong", {}, "Libéral : "), `la mesure ${regles[`${m.dim}:1`]}.`),
      el("p", {}, el("strong", {}, "Non libéral : "), `la mesure ${regles[`${m.dim}:-1`]}.`));
    const reponse = el("div", { class: "jeu-reponse", "aria-live": "polite" });
    const boutons = el("div", { class: "jeu-boutons", role: "group",
      "aria-label": "Votre réponse" },
      el("button", { type: "button", class: "btn btn-outline-primary jeu-choix",
        onclick: () => repondre(-1) }, "← Non libéral"),
      el("button", { type: "button", class: "btn btn-outline-primary jeu-choix",
        onclick: () => repondre(1) }, "Libéral →"));
    const carte = el("article", { class: "jeu-carte" },
      el("p", { class: "jeu-question" }, "Sur la dimension ", el("strong", {}, nomDim.toLowerCase()),
        ", cette mesure va-t-elle dans le sens libéral ou non libéral ?"),
      el("div", { class: "article-loi" },
        el("span", { class: "article-loi-titre" }, m.titre),
        el("p", {}, el("strong", {}, `Article ${m.n}`),
          el("span", { class: "explo-meta" }, `${dateFr(m.date)} · gouvernement ${m.gouv}`)),
        m.texte.split("\n").map((l) => el("p", {}, l))),
      rappel, boutons, reponse);
    racine.replaceChildren(score(), carte);

    function repondre(choix) {
      for (const b of boutons.querySelectorAll("button")) b.disabled = true;
      boutons.children[choix > 0 ? 1 : 0].classList.add("jeu-choisi");
      const accord = choix === m.s;
      repondues += 1;
      if (accord) accords += 1;
      racine.firstChild.replaceWith(score());
      const nom = m.s > 0 ? "libéral" : "non libéral";
      const suivant = el("button", { type: "button", class: "btn btn-primary jeu-suivant",
        onclick: () => { i += 1; if (i < paquet.length) afficher(); else fin(); } },
        i + 1 < paquet.length ? "Mesure suivante" : "Voir mon résultat");
      reponse.replaceChildren(
        el("p", { class: `jeu-verdict ${accord ? "jeu-accord" : "jeu-desaccord"}` },
          accord ? "✓ Vous avez codé comme l'IA." : "✗ L'IA a codé dans l'autre sens."),
        el("p", {}, el("strong", {}, "Code de l'IA : "),
          `${m.s > 0 ? "+1" : "−1"}, sens ${nom}, intensité ${m.k} sur 3 (${m.intensite}).`),
        el("p", {}, el("strong", {}, "Règle appliquée : "),
          `selon le codebook, une mesure va dans le sens ${nom} lorsqu'elle ${m.regle}.`),
        el("blockquote", { class: "explo-extrait" }, el("strong", {}, "Passage cité par l'IA : "),
          `« ${m.x} »`),
        el("p", {}, el("em", {}, "Pourquoi ce code, selon l'IA : "), m.j),
        el("p", { class: "explo-lien" }, el("a", { href: m.u }, "Lire l'article sur Légifrance")),
        suivant);
      suivant.focus();
    }
  }

  function fin() {
    racine.replaceChildren(el("div", { class: "jeu-carte jeu-fin" },
      el("p", { class: "jeu-fin-chiffre" }, `${accords} sur ${repondues}`),
      el("p", {}, `Vous avez codé ${pluriel(accords, "mesure")} comme l'IA, sur `
        + `${pluriel(repondues, "mesure")}.`),
      el("p", {}, "Un désaccord n'est pas forcément une erreur de votre part : c'est en "
        + "comparant les deux codes, puis la règle, qu'on repère ce qui est clair et ce qui "
        + "demande une interprétation."),
      el("button", { type: "button", class: "btn btn-primary", onclick: nouvellePartie },
        "Rejouer")));
    racine.querySelector("button").focus();
  }
})();
