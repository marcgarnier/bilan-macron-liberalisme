// Explorateur des textes (session 24, DECISIONS D-052). Données : site/corpus/, écrites par
// src.site.explorateur. Lien direct vers un texte : explorateur.html#texte=<identifiant>.
(() => {
  const { DIMENSIONS, el, dateFr, nb, pluriel, sens, normaliser } = window.BilanSite;
  const racine = document.getElementById("explorateur");
  if (!racine) return;
  const base = racine.dataset.base || "corpus/";
  const PAR_PAGE = 25;
  const ARTICLES_PAR_PAGE = 40;

  const TYPES = { loi: "Loi", ordonnance: "Ordonnance", projet: "Projet de loi (texte initial)" };
  const MOTIFS = {
    coordination: "coordination entre textes",
    codification: "codification à droit constant",
    habilitation: "habilitation à légiférer par ordonnance",
    indexation: "revalorisation automatique",
    ratification: "ratification",
    ratification_ordonnance: "ratification d'une ordonnance",
    autre: "sans effet sur ce que chacun peut ou doit faire",
  };
  const CONTRAINTES = {
    transposition_ue: "Transpose le droit européen",
    decision_justice: "Fait suite à une décision de justice",
    autre: "Contrainte extérieure",
  };
  const TEMPORALITES = { temporaire: "Mesure temporaire", experimentation: "Expérimentation" };

  let donnees = null;
  let resultats = [];
  let affiches = PAR_PAGE;

  racine.replaceChildren(el("p", { class: "explo-chargement" }, "Chargement des textes…"));
  fetch(base + "textes.json")
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then((d) => { donnees = d; construire(); })
    .catch(() => racine.replaceChildren(el("p", { class: "explo-erreur" },
      "Les textes n'ont pas pu être chargés. Rechargez la page.")));

  // --- formulaire et liste ------------------------------------------------------------------

  const champ = el("input", { type: "search", id: "explo-recherche", autocomplete: "off",
    placeholder: "ex. : climat, sécurité, retraites, 2020-901" });
  const choixType = el("select", { id: "explo-type" },
    el("option", { value: "" }, "Tous les textes"),
    el("option", { value: "loi" }, "Lois"),
    el("option", { value: "ordonnance" }, "Ordonnances"),
    el("option", { value: "projet" }, "Projets de loi (textes initiaux)"));
  const choixGouv = el("select", { id: "explo-gouv" }, el("option", { value: "" }, "Tous"));
  const choixDim = el("select", { id: "explo-dim" },
    el("option", { value: "" }, "Toutes"),
    DIMENSIONS.map(([d, l]) => el("option", { value: d }, l)));
  const choixTri = el("select", { id: "explo-tri" },
    el("option", { value: "recent" }, "Les plus récents d'abord"),
    el("option", { value: "ancien" }, "Les plus anciens d'abord"),
    el("option", { value: "pertinents" }, "Le plus d'articles qui changent le droit"));
  const compte = el("p", { class: "explo-compte", "aria-live": "polite" });
  const liste = el("ol", { class: "explo-liste" });
  const plus = el("button", { type: "button", class: "btn btn-outline-primary explo-plus",
    onclick: () => { affiches += PAR_PAGE; afficherListe(); } }, "Afficher plus de textes");
  const vueListe = el("div", { class: "explo-vue-liste" });
  const vueTexte = el("section", { class: "explo-texte", hidden: true, tabindex: "-1",
    "aria-label": "Texte choisi" });

  function champLabel(id, texte, controle) {
    return el("div", { class: "explo-champ" }, el("label", { for: id }, texte), controle);
  }

  function construire() {
    const gouvs = [...new Set(donnees.textes.map((t) => t.gouv))];
    choixGouv.append(...gouvs.map((g) => el("option", { value: g }, g)));
    const form = el("form", { class: "explo-filtres", role: "search",
      onsubmit: (e) => e.preventDefault() },
      champLabel("explo-recherche", "Chercher dans les titres", champ),
      champLabel("explo-type", "Type", choixType),
      champLabel("explo-gouv", "Gouvernement", choixGouv),
      champLabel("explo-dim", "Touche la dimension", choixDim),
      champLabel("explo-tri", "Ordre", choixTri));
    const masques = donnees.textes.filter((t) => t.masque).length;
    const avis = donnees.retest_fait || !masques ? null : el("p", { class: "explo-avis" },
      `${pluriel(masques, "texte")} sur ${nb(donnees.textes.length)} sont listés sans leurs `
      + "codes : ils contiennent des articles que le chercheur a codés lui-même pour vérifier "
      + "l'IA, et une dernière vérification (le « retest ») n'a pas encore eu lieu. Leurs codes "
      + "seront affichés ensuite.");
    vueListe.replaceChildren(form, avis || "", compte, liste, plus);
    racine.replaceChildren(vueListe, vueTexte);
    for (const c of [choixType, choixGouv, choixDim, choixTri]) c.addEventListener("change", filtrer);
    champ.addEventListener("input", filtrer);
    window.addEventListener("hashchange", depuisAdresse);
    filtrer();
    depuisAdresse();
  }

  function touche(t, d) {
    return t.d && t.d[d].some((x) => x > 0);
  }

  function filtrer() {
    const mots = normaliser(champ.value).split(/\s+/).filter(Boolean);
    const type = choixType.value, gouv = choixGouv.value, dim = choixDim.value;
    resultats = donnees.textes.filter((t) => {
      if (type && t.type !== type) return false;
      if (gouv && t.gouv !== gouv) return false;
      if (dim && !touche(t, dim)) return false;
      const titre = normaliser(t.titre);
      return mots.every((m) => titre.includes(m));
    });
    const tri = choixTri.value;
    resultats.sort((a, b) => tri === "pertinents" ? b.np - a.np || b.date.localeCompare(a.date)
      : tri === "ancien" ? a.date.localeCompare(b.date) : b.date.localeCompare(a.date));
    affiches = PAR_PAGE;
    afficherListe();
  }

  function resumeDimensions(t) {
    if (t.masque) return el("p", { class: "explo-resume" }, "Codes affichés après le retest");
    const parts = DIMENSIONS.filter(([d]) => touche(t, d)).map(([d, l]) => {
      const [lib, non, zero] = t.d[d];
      const morceaux = [];
      if (non) morceaux.push(`${nb(non)} non libéral${non > 1 ? "s" : ""}`);
      if (lib) morceaux.push(`${nb(lib)} libéral${lib > 1 ? "s" : ""}`);
      if (zero) morceaux.push(`${nb(zero)} sans direction`);
      return el("li", { class: `explo-dim explo-dim-${d}` }, el("strong", {}, `${l} : `),
        morceaux.join(", "));
    });
    if (!parts.length) return el("p", { class: "explo-resume" }, "Aucune des trois dimensions n'est touchée");
    return el("ul", { class: "explo-resume" }, parts);
  }

  function afficherListe() {
    const n = resultats.length;
    compte.textContent = n ? `${pluriel(n, "texte trouvé", "textes trouvés")}`
      : "Aucun texte ne correspond. Essayez un autre mot ou retirez un filtre.";
    liste.replaceChildren(...resultats.slice(0, affiches).map((t) => el("li", {},
      el("a", { href: `#texte=${encodeURIComponent(t.id)}`, class: "explo-item" },
        el("span", { class: "explo-item-titre" }, t.titre),
        el("span", { class: "explo-meta" }, [TYPES[t.type], dateFr(t.date), t.gouv,
          pluriel(t.n, "article"), t.np ? `${nb(t.np)} qui change${t.np > 1 ? "nt" : ""} le droit`
            : "aucun ne change le droit"]
          .join(" · ")),
        resumeDimensions(t)))));
    plus.hidden = affiches >= n;
  }

  // --- fiche d'un texte ---------------------------------------------------------------------

  function depuisAdresse() {
    const m = location.hash.match(/^#texte=(.+)$/);
    const t = m && donnees.textes.find((x) => x.id === decodeURIComponent(m[1]));
    if (t) ouvrir(t); else fermer(false);
  }

  function fermer(versListe = true) {
    vueTexte.hidden = true;
    vueListe.hidden = false;
    if (versListe && location.hash) {
      history.replaceState(null, "", location.pathname + location.search);
      champ.focus();
    }
  }

  function ouvrir(t) {
    vueListe.hidden = true;
    vueTexte.hidden = false;
    racine.scrollIntoView({ block: "start" });
    const retour = el("button", { type: "button", class: "btn btn-link explo-retour",
      onclick: () => fermer() }, "← Retour à la liste");
    const entete = [retour, el("h2", {}, t.titre),
      el("p", { class: "explo-meta" }, [TYPES[t.type], dateFr(t.date), `gouvernement ${t.gouv}`,
        pluriel(t.n, "article")].join(" · ")),
      el("p", {}, el("a", { href: t.u }, t.type === "projet" ? "Lire le projet de loi"
        : "Lire le texte sur Légifrance"))];
    if (t.masque) {
      vueTexte.replaceChildren(...entete, el("div", { class: "callout callout-style-simple callout-note" },
        el("p", {}, "Les codes de ce texte seront affichés après la dernière étape de "
          + "validation. Il contient des articles que le chercheur a codés lui-même, à "
          + "l'aveugle, pour mesurer la fiabilité de l'IA ; il doit les coder une seconde "
          + "fois (le « retest ») sans avoir vu les codes de l'IA.")));
      vueTexte.focus();
      return;
    }
    const corps = el("div", {}, el("p", { class: "explo-chargement" }, "Chargement des articles…"));
    vueTexte.replaceChildren(...entete, corps);
    vueTexte.focus();
    fetch(base + "textes/" + t.f)
      .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then((articles) => afficherArticles(t, articles, corps))
      .catch(() => corps.replaceChildren(el("p", { class: "explo-erreur" },
        "Les articles n'ont pas pu être chargés.")));
  }

  function tableauResume(t) {
    const lignes = DIMENSIONS.map(([d, l]) => {
      const [lib, non, zero] = t.d[d];
      return el("tr", {}, el("th", { scope: "row" }, l), el("td", {}, nb(non)), el("td", {}, nb(zero)),
        el("td", {}, nb(lib)));
    });
    return el("table", { class: "table table-sm explo-tableau" },
      el("caption", {}, `Codes de l'IA des ${pluriel(t.np, "article")} qui changent le droit`
        + " (un article peut toucher plusieurs dimensions)"),
      el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Dimension"),
        el("th", { scope: "col" }, "← Non libéral"), el("th", { scope: "col" }, "Sans direction"),
        el("th", { scope: "col" }, "Libéral →"))),
      el("tbody", {}, lignes));
  }

  function carte(a) {
    const etiquettes = [];
    if (!a.p) {
      etiquettes.push(el("li", { class: "explo-code explo-np" },
        `Ne change pas le droit${a.m && MOTIFS[a.m] ? ` (${MOTIFS[a.m]})` : ""}`));
    } else {
      DIMENSIONS.forEach(([, l], i) => {
        const [s, k] = a.d[i];
        if (s === null) return;
        etiquettes.push(el("li", { class: `explo-code explo-code-${DIMENSIONS[i][0]}` },
          el("strong", {}, `${l} : `), sens(s), s ? ` · intensité ${k} sur 3` : ""));
      });
      if (a.p) etiquettes.push(el("li", { class: "explo-code explo-conf" }, `Confiance ${a.c} sur 3`));
    }
    if (a.ce) etiquettes.push(el("li", { class: "explo-tag" }, CONTRAINTES[a.ce] || a.ce));
    if (a.t) etiquettes.push(el("li", { class: "explo-tag" }, TEMPORALITES[a.t] || a.t));
    return el("li", { class: "explo-article" },
      el("h3", { class: "explo-article-titre" }, `Article ${a.n}`),
      el("ul", { class: "explo-codes" }, etiquettes),
      a.x ? el("blockquote", { class: "explo-extrait" }, `« ${a.x} »`) : null,
      a.j ? el("p", {}, el("em", {}, "Pourquoi ce code, selon l'IA : "), a.j) : null,
      el("p", { class: "explo-lien" }, el("a", { href: a.u }, `Lire l'article ${a.n}`)));
  }

  function afficherArticles(t, articles, corps) {
    const seulsPertinents = el("input", { type: "checkbox", id: "explo-pertinents", checked: t.np > 0 });
    const filtreDim = el("select", { id: "explo-art-dim" }, el("option", { value: "" }, "Toutes"),
      DIMENSIONS.map(([d, l]) => el("option", { value: d }, l)));
    const compteArt = el("p", { class: "explo-compte", "aria-live": "polite" });
    const listeArt = el("ol", { class: "explo-articles" });
    const plusArt = el("button", { type: "button", class: "btn btn-outline-primary explo-plus" },
      "Afficher plus d'articles");
    let n = ARTICLES_PAR_PAGE, choisis = [];
    function rendre() {
      listeArt.replaceChildren(...choisis.slice(0, n).map(carte));
      plusArt.hidden = n >= choisis.length;
    }
    function trier() {
      const i = DIMENSIONS.findIndex(([d]) => d === filtreDim.value);
      choisis = articles.filter((a) => (!seulsPertinents.checked || a.p)
        && (i < 0 || (a.p && a.d[i][0] !== null)));
      compteArt.textContent = `${pluriel(choisis.length, "article affiché", "articles affichés")}`
        + ` sur ${nb(articles.length)}`;
      n = ARTICLES_PAR_PAGE;
      rendre();
    }
    plusArt.addEventListener("click", () => { n += ARTICLES_PAR_PAGE; rendre(); });
    seulsPertinents.addEventListener("change", trier);
    filtreDim.addEventListener("change", trier);
    corps.replaceChildren(
      t.np ? tableauResume(t) : el("p", {}, "Aucun article de ce texte ne change le droit au sens "
        + "du codebook (articles de coordination, de ratification, etc.)."),
      el("div", { class: "explo-filtres explo-filtres-articles" },
        el("div", { class: "explo-champ explo-case" }, seulsPertinents,
          el("label", { for: "explo-pertinents" }, "Seulement les articles qui changent le droit")),
        champLabel("explo-art-dim", "Touche la dimension", filtreDim)),
      compteArt, listeArt, plusArt);
    trier();
  }
})();
