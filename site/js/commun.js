// Outils partagés par l'explorateur et le jeu (session 24, DECISIONS D-052).
// Les textes de l'IA et des lois sont insérés comme texte (nœuds texte), jamais comme HTML.
window.BilanSite = (() => {
  const DIMENSIONS = [
    ["economique", "Économique"],
    ["libertes_publiques", "Libertés publiques"],
    ["societale", "Sociétale"],
  ];

  // el("p", {class: "x"}, "texte", autreNoeud) : les chaînes deviennent des nœuds texte.
  function el(tag, attrs, ...enfants) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "class") n.className = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v === true ? "" : v);
    }
    for (const e of enfants.flat()) {
      if (e === null || e === undefined || e === false) continue;
      n.append(e instanceof Node ? e : document.createTextNode(String(e)));
    }
    return n;
  }

  const MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
    "septembre", "octobre", "novembre", "décembre"];

  function dateFr(iso) {
    const [a, m, j] = String(iso).split("-").map(Number);
    if (!a || !m || !j) return "";
    return `${j === 1 ? "1er" : j} ${MOIS[m - 1]} ${a}`;
  }

  // 1234 → « 1 234 » (espace fine insécable), comme src.site.donnees.nb.
  function nb(x) {
    return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  }

  function pluriel(n, mot, motPluriel) {
    return `${nb(n)} ${n > 1 ? (motPluriel || mot + "s") : mot}`;
  }

  // Sens d'un code, toujours en mots (jamais par la seule couleur) ; flèches comme l'axe des
  // graphiques : non libéral à gauche, libéral à droite.
  function sens(direction) {
    if (direction === 1) return "+1 · libéral →";
    if (direction === -1) return "← −1 · non libéral";
    if (direction === 0) return "0 · sans direction nette";
    return "non touchée";
  }

  // Recherche insensible à la casse et aux accents.
  function normaliser(s) {
    return String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  }

  return { DIMENSIONS, el, dateFr, nb, pluriel, sens, normaliser };
})();
