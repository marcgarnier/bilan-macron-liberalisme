// Récit plein écran de l'accueil (session 26, DECISIONS D-054), sur le modèle ou-va-largent.fr.
// - frise des chapitres en bas et repère « 03 · L'ÉCONOMIE » en haut à gauche ;
// - apparition des éléments `.apparait` au défilement ;
// - chiffres `.compteur` qui défilent jusqu'à leur valeur (texte déjà écrit par Quarto) ;
// - grilles de 100 points par dimension, lues dans donnees/boussole.csv.
// Sans JavaScript, ou si le lecteur a demandé moins d'animations, tout s'affiche directement.
(() => {
  const recit = document.querySelector(".recit");
  if (!recit) return;
  const calme = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.documentElement.classList.add("recit-js");
  const chapitres = [...recit.querySelectorAll(".chapitre")];
  const deux = (i) => String(i + 1).padStart(2, "0");
  const titre = (c) => c.dataset.titre || c.id;

  // --- frise des chapitres et repère ---
  const repere = document.createElement("div");
  repere.className = "recit-repere";
  repere.setAttribute("aria-hidden", "true");
  const frise = document.createElement("nav");
  frise.className = "recit-frise";
  frise.setAttribute("aria-label", "Chapitres du récit");
  const liste = document.createElement("ol");
  const liens = chapitres.map((c, i) => {
    const li = document.createElement("li");
    const a = document.createElement("a");
    a.href = `#${c.id}`;
    const nom = document.createElement("span");
    nom.className = "nom";
    nom.textContent = titre(c);
    a.append(deux(i), nom);
    a.setAttribute("aria-label", `${deux(i)} ${titre(c)}`);
    a.title = titre(c);
    li.append(a);
    liste.append(li);
    return a;
  });
  frise.append(liste);
  document.body.append(repere, frise);

  const activer = (i) => {
    liens.forEach((a, j) => (j === i ? a.setAttribute("aria-current", "step") : a.removeAttribute("aria-current")));
    repere.textContent = `${deux(i)} · ${titre(chapitres[i])}`;
  };
  activer(0);
  const suivi = new IntersectionObserver(
    (entrees) => {
      for (const e of entrees) if (e.isIntersecting) activer(chapitres.indexOf(e.target));
    },
    { rootMargin: "-45% 0px -45% 0px" }
  );
  chapitres.forEach((c) => suivi.observe(c));

  // --- chiffres qui défilent : « 20 859 » ou « 62 % » ---
  const espace = " ";
  const formater = (x) => String(x).replace(/\B(?=(\d{3})+(?!\d))/g, espace);
  function preparerCompteur(el) {
    const m = el.textContent.trim().match(/^([\d\s  ]+)(.*)$/);
    if (!m) return null;
    const cible = Number(m[1].replace(/\D/g, ""));
    const suite = m[2].trim();
    el.textContent = "";
    const nombre = document.createElement("span");
    nombre.textContent = formater(cible);
    el.append(nombre);
    if (suite) {
      const unite = document.createElement("span");
      unite.className = "unite";
      unite.textContent = suite;
      el.append(unite);
    }
    el.setAttribute("aria-label", `${formater(cible)} ${suite}`.trim());
    return { nombre, cible };
  }
  function defiler({ nombre, cible }) {
    if (calme) return;
    const duree = 1400;
    const t0 = performance.now();
    const pas = (t) => {
      const p = Math.min(1, (t - t0) / duree);
      nombre.textContent = formater(Math.round(cible * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(pas);
    };
    requestAnimationFrame(pas);
  }
  const compteurs = new Map();
  recit.querySelectorAll(".compteur").forEach((el) => {
    const c = preparerCompteur(el);
    if (c) compteurs.set(el, c);
  });

  // --- grilles de 100 points : non libéral plein, sans direction pointillé, libéral creux ---
  const grilles = new Map();
  fetch("donnees/boussole.csv")
    .then((r) => r.text())
    .then((csv) => {
      const [tete, ...lignes] = csv.trim().split(/\r?\n/);
      const col = tete.split(",");
      const lire = (l) => Object.fromEntries(l.split(",").map((v, i) => [col[i], v]));
      const ens = lignes.map(lire).filter((d) => d.niveau === "ensemble");
      recit.querySelectorAll(".grille-points").forEach((g) => {
        const d = ens.find((x) => x.dimension === g.dataset.dimension);
        if (!d) return;
        // 100 points répartis par la méthode du plus fort reste
        const parts = [["moins", +d.part_moins], ["zero", +d.part_zero], ["plus", +d.part_plus]];
        const n = parts.map(([, p]) => Math.floor(100 * p));
        const restes = parts.map(([, p], i) => [100 * p - n[i], i]).sort((a, b) => b[0] - a[0]);
        // manque calculé une fois : le recalculer dans la boucle l'arrêtait trop tôt (99 points)
        const manque = 100 - n.reduce((a, b) => a + b, 0);
        for (let k = 0; k < manque; k++) n[restes[k][1]]++;
        const classes = parts.flatMap(([c], i) => Array(n[i]).fill(c));
        g.setAttribute("role", "img");
        g.setAttribute("aria-label",
          `Sur 100 articles : ${n[0]} non libéraux, ${n[1]} sans direction nette, ${n[2]} libéraux.`);
        const points = classes.map(() => g.appendChild(document.createElement("span")));
        const legende = document.createElement("div");
        legende.className = "legende-points";
        legende.setAttribute("aria-hidden", "true");
        for (const [c, mot] of [["moins", "non libéral"], ["zero", "sans direction nette"], ["plus", "libéral"]]) {
          const s = document.createElement("span");
          s.className = c;
          s.append(document.createElement("i"), mot);
          legende.append(s);
        }
        g.after(legende);
        const remplir = () => points.forEach((p, i) => (p.className = classes[i]));
        if (calme) remplir();
        else grilles.set(g, remplir);
        if (g.closest(".apparait")?.classList.contains("vu")) remplir();
      });
    })
    .catch(() => {});

  // --- apparitions au défilement ---
  const vus = new IntersectionObserver(
    (entrees) => {
      for (const e of entrees) {
        if (!e.isIntersecting) continue;
        const el = e.target;
        el.classList.add("vu");
        vus.unobserve(el);
        if (compteurs.has(el)) defiler(compteurs.get(el));
        el.querySelectorAll(".grille-points").forEach((g) => grilles.get(g)?.());
      }
    },
    { threshold: 0.25 }
  );
  recit.querySelectorAll(".apparait").forEach((el) => (calme ? el.classList.add("vu") : vus.observe(el)));
})();
