// Récit plein écran de l'accueil (sessions 26, 28 et 28b, DECISIONS D-054, D-065, D-068).
// - scènes épinglées : un point par article, animés par js/points.js ; le défilement choisit la
//   scène, le mouvement va ensuite toujours au bout ;
// - titres révélés mot à mot, chiffres à rouleaux, graphique qui se trace ;
// - frise graduée des chapitres en bas et repère « 03 · L'ÉCONOMIE » en haut à gauche ;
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
  const aiguille = document.createElement("span");
  aiguille.className = "aiguille";
  aiguille.setAttribute("aria-hidden", "true");
  frise.append(liste, aiguille);
  document.body.append(repere, frise);
  // Position continue dans le récit : 2,4 = 40 % du chapitre d'indice 2. Les hauteurs sont
  // mesurées une fois, pas à chaque image.
  let sommets = [], position = -1, visee = 0, enRoute = false;
  function situer() {
    const y = window.scrollY + window.innerHeight * 0.5;
    visee = 0;
    sommets.forEach(([haut, taille], i) => { if (haut <= y) visee = i + Math.min(1, (y - haut) / taille); });
    if (position < 0 || calme) position = visee;
    if (!enRoute) { enRoute = true; requestAnimationFrame(glisser); }
  }
  function glisser() {
    position += (visee - position) * 0.16;
    if (Math.abs(visee - position) < 0.0004) position = visee;
    liste.style.transform = `translate3d(calc(${-position.toFixed(4)} * var(--ecart)), 0, 0)`;
    enRoute = position !== visee;
    if (enRoute) requestAnimationFrame(glisser);
  }
  function relever() {
    sommets = chapitres.map((c) => {
      const b = c.getBoundingClientRect();
      return [b.top + window.scrollY, Math.max(1, b.height)];
    });
    situer();
  }
  window.addEventListener("scroll", situer, { passive: true });
  window.addEventListener("resize", relever);
  new ResizeObserver(relever).observe(recit);

  // --- partager : feuille du téléphone, sinon lien copié ---
  const partager = document.createElement("button");
  partager.type = "button";
  partager.className = "recit-partager";
  partager.textContent = "Partager";
  partager.addEventListener("click", async () => {
    const lien = document.querySelector('meta[property="og:url"]')?.content || location.href.split("#")[0];
    try {
      if (navigator.share) return await navigator.share({ title: document.title, url: lien });
      await navigator.clipboard.writeText(lien);
      partager.textContent = "Lien copié";
    } catch (e) {
      if (e.name === "AbortError") return;
      partager.textContent = "Copie impossible";
    }
    setTimeout(() => (partager.textContent = "Partager"), 2200);
  });
  document.body.append(partager);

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

  // --- chiffres qui défilent : « 1 234 » ou « 62 % » ---
  const espace = " ";
  const formater = (x) => String(x).replace(/\B(?=(\d{3})+(?!\d))/g, espace);
  function preparerCompteur(el) {
    const m = el.textContent.trim().match(/^([\d\s  ]+)(.*)$/);
    if (!m) return null;
    const cible = Number(m[1].replace(/\D/g, ""));
    const suite = m[2].trim();
    // chaque chiffre est un rouleau 0-9 ; le nombre reste lisible par les lecteurs d'écran
    const lu = document.createElement("span");
    lu.className = "lu";
    lu.textContent = `${formater(cible)} ${suite}`.trim();
    const nombre = document.createElement("span");
    nombre.className = "rouleaux";
    nombre.setAttribute("aria-hidden", "true");
    const signes = [...formater(cible)];
    signes.forEach((s, i) => {
      const e = document.createElement("span");
      if (!/\d/.test(s)) {
        e.textContent = s;
        return nombre.append(e);
      }
      e.className = "rouleau";
      const place = document.createElement("span"); // donne sa largeur au chiffre
      place.textContent = s;
      const ruban = document.createElement("span");
      ruban.className = "ruban";
      ruban.style.setProperty("--cran", 10 + Number(s));
      ruban.style.setProperty("--no", signes.length - i);
      e.append(place, ruban);
      nombre.append(e);
    });
    if (suite) {
      const unite = document.createElement("span");
      unite.className = "unite";
      unite.textContent = suite;
      nombre.append(unite);
    }
    el.textContent = "";
    el.append(lu, nombre);
    el.dataset.n = cible;
    return el;
  }
  const defiler = (el) => el.classList.add("roule");
  const compteurs = new Map();
  recit.querySelectorAll(".compteur, .tableau-mesures h3 b").forEach((el) => {
    const c = preparerCompteur(el);
    if (c) compteurs.set(el, c);
    if (c && calme) defiler(c);
  });

  // --- titres révélés mot à mot : chaque mot monte de derrière sa ligne ---
  function decouper(titre) {
    const textes = [];
    const visite = document.createTreeWalker(titre, NodeFilter.SHOW_TEXT);
    while (visite.nextNode()) textes.push(visite.currentNode);
    let dernier = null, colle = false, no = 0;
    for (const noeud of textes) {
      const suite = document.createDocumentFragment();
      // espaces ordinaires seulement : l'espace insécable reste dans son mot
      for (const bout of noeud.data.split(/([ \n\t]+)/)) {
        if (!bout) continue;
        if (/^[ \n\t]+$/.test(bout)) { suite.append(" "); colle = false; continue; }
        if (colle && dernier) { // « questions » + « . » : ne pas les séparer en fin de ligne
          const e = document.createElement(noeud.parentElement.closest("em") ? "em" : "span");
          e.className = "colle";
          e.textContent = bout;
          dernier.append(e);
          continue;
        }
        const cache = document.createElement("span"), mot = document.createElement("span");
        cache.className = "mot-cache";
        mot.textContent = bout;
        mot.style.setProperty("--m", no++);
        cache.append(mot);
        suite.append(cache);
        dernier = mot;
        colle = true;
      }
      noeud.replaceWith(suite);
    }
  }
  if (!calme) {
    recit.querySelectorAll(".phrase, .phrase-moyenne, .verdict, .question-domaine").forEach(decouper);
    recit.querySelectorAll(".pas-texte").forEach((t) => [...t.children].forEach((e, i) => e.style.setProperty("--o", i)));
  }

  // --- blocs qui arrivent l'un après l'autre, et graphique qui se trace ---
  const DOUX = "cubic-bezier(.16, 1, .3, 1)";
  const cascade = (elements, ecart, monte, depuis = 0) => elements.forEach((e, i) =>
    e.animate([{ opacity: 0, transform: `translateY(${monte}px)` }, { opacity: 1, transform: "none" }],
      { duration: 900, delay: depuis + i * ecart, easing: DOUX, fill: "backwards" }));
  function tracer(cadre, essais = 0) {
    const svg = cadre.querySelector('svg [aria-label="line"]')?.closest("svg");
    if (!svg) { if (essais < 40) setTimeout(() => tracer(cadre, essais + 1), 100); return; }
    const l = svg.viewBox.baseVal?.width || svg.clientWidth;
    svg.querySelectorAll('[aria-label="line"] path').forEach((c, i) => {
      const long = c.getTotalLength();
      c.animate([{ strokeDasharray: `${long} ${long}`, strokeDashoffset: long }, { strokeDasharray: `${long} ${long}`, strokeDashoffset: 0 }],
        { duration: 1700, delay: 250 + 140 * i, easing: "cubic-bezier(.6, 0, .2, 1)", fill: "backwards" });
    });
    svg.querySelectorAll('[aria-label="dot"] circle, [aria-label="dot"] path, [aria-label="text"] text').forEach((c) => {
      const b = c.getBBox(), t = c.transform.baseVal.consolidate()?.matrix.e || 0;
      c.animate([{ opacity: 0 }, { opacity: 1 }],
        { duration: 450, delay: 300 + 1500 * Math.min(1, (b.x + b.width / 2 + t) / l), easing: "ease-out", fill: "backwards" });
    });
  }
  function animer(el) {
    if (calme) return;
    const trouver = (q) => [...(el.matches(q) ? [el] : []), ...el.querySelectorAll(q)];
    trouver(".graphique-recit").forEach((g) => tracer(g));
    trouver(".exemples-accueil").forEach((e) => cascade([...e.children], 110, 36));
    trouver(".suite").forEach((e) => cascade([...e.querySelectorAll("a")], 80, 28));
    trouver(".tableau-mesures").forEach((t) => {
      t.querySelectorAll(".colonne").forEach((c, i) => cascade([...c.querySelectorAll("li")].slice(0, 12), 55, 18, 200 + 90 * i));
      t.querySelectorAll("h3 b").forEach(defiler);
    });
  }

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
        if (!el.closest(".pas")) animer(el);
        const epingle = el.closest(".pas") && document.documentElement.classList.contains("recit-points");
        if (compteurs.has(el) && !epingle) defiler(el); // sinon : à l'arrivée de la scène
        el.querySelectorAll(".grille-points").forEach((g) => grilles.get(g)?.());
      }
    },
    { threshold: 0.25 }
  );
  recit.querySelectorAll(".apparait").forEach((el) => (calme ? el.classList.add("vu") : vus.observe(el)));

  // --- scènes : les points passent d'une image à l'autre au défilement -----------------------
  const lireCsv = (texte) => {
    const [tete, ...lignes] = texte.trim().split(/\r?\n/);
    const col = tete.split(",");
    return lignes.map((l) => Object.fromEntries(l.split(",").map((v, i) => [col[i], v])));
  };
  const entier = (el) => Number((el?.dataset.n || "").replace(/\D/g, ""));
  const chargerImage = async (src) => {
    const im = new Image();
    im.src = src;
    await im.decode(); // décodée hors du fil principal
    return im;
  };

  const DOMAINES = { economique: 10, libertes_publiques: 20, societale: 30 };
  const FONDS = ["economique", "libertes_publiques", "societale", "nuit"];
  const racine = document.documentElement;
  const borner = (x, a, b) => Math.min(b, Math.max(a, x));

  async function scenes() {
    if (calme || !window.Points) return;
    const n = entier(recit.querySelector("#corpus .compteur"));
    const etapes = [...recit.querySelectorAll("[data-scene]")];
    if (!n || !etapes.length) return;
    const toile = document.createElement("canvas");
    toile.className = "recit-toile";
    toile.setAttribute("aria-hidden", "true");
    const moteur = Points.moteur(toile, n);
    if (!moteur) return; // pas de WebGL : la page simple reste en place
    // La mise en page animée est posée tout de suite, sans attendre les images : rien ne saute.
    const fond = document.createElement("div");
    fond.className = "recit-fond";
    document.body.prepend(fond, toile);
    racine.classList.add("recit-points");

    const css = getComputedStyle(racine);
    const teinte = (nom) => Points.rgb(css.getPropertyValue(nom).trim());
    const papier = { encre: teinte("--encre"), trame: teinte("--trame"), accent: teinte("--encre") };
    const nuit = { encre: teinte("--papier"), trame: teinte("--trame"), accent: teinte("--accent") };
    const fonds = { papier: teinte("--papier"), economique: teinte("--fond-economique"),
      libertes_publiques: teinte("--fond-libertes"), societale: teinte("--fond-societe"), nuit: teinte("--fond-nuit") };
    const fondDe = etapes.map((e) => FONDS.find((k) => e.closest(".chapitre").classList.contains(k)) || "papier");
    const pc = (x) => `${Math.round(100 * x)} %`;
    let ensemble = [], evolution = [], photos = {};
    const effectifs = (d) => {
      const nb = +d.n, plus = Math.round(nb * d.part_plus), moins = Math.round(nb * d.part_moins);
      return { plus, moins, zero: nb - plus - moins };
    };
    const donnee = (dim) => ensemble.find((d) => d.niveau === "ensemble" && d.dimension === dim);

    let w = 0, h = 0, bornes = [], images = [], brutes = [], dpr = Math.min(window.devicePixelRatio || 1, 2);
    function dessinDe(el, no) {
      const c = fondDe[no] === "papier" ? papier : nuit;
      const large = w >= 900;
      const bas = h - 78;
      // zone des points : à droite du texte sur grand écran, sous le texte sur téléphone
      const texte = el.querySelector(".pas-texte");
      const sous = Math.min(h * 0.68, Math.max(h * 0.5, texte ? texte.offsetTop + texte.offsetHeight + 12 : 0));
      const droite = large ? { x: w * 0.47, y: 84, l: w * 0.49, h: bas - 100 } : { x: w * 0.05, y: sous, l: w * 0.9, h: bas - sous };
      const dim = el.dataset.dimension;
      switch (el.dataset.scene) {
        case "portrait": {
          const photo = photos[el.dataset.photo || "question"];
          if (!photo) return { ...Points.champ(n, w, h, c, 0.1), provisoire: true };
          return Points.portrait(n, w, h, { ...droite, h: bas - droite.y + 20 }, photo, c);
        }
        case "mot":
          return Points.mot(n, w, h, { x: w * 0.06, y: large ? 90 : h * 0.14, l: w * 0.88, h: h * (large ? 0.5 : 0.34) }, el.querySelector(".mot-geant").textContent.trim(), "Archivo", c);
        case "champ": {
          const rx = Math.max(texte?.offsetWidth || 0, 200) * 0.62, ry = Math.max(texte?.offsetHeight || 0, 200) * 0.66;
          return Points.champ(n, w, h, c, 0.95, (x, y) => ((x - w / 2) / rx) ** 2 + ((y - h / 2) / ry) ** 2 < 1);
        }
        case "tri": {
          const utiles = entier(el);
          return Points.disques(n, w, h, droite, [
            { n: utiles, cle: 1, couleur: c.encre, opacite: 1, valeur: "", texte: "changent le droit" },
            { n: n - utiles, cle: 0, couleur: c.encre, opacite: 0.28, valeur: "", texte: "techniques" }], c);
        }
        case "domaines": // un disque par domaine, à sa couleur ; un article peut compter dans plusieurs
          return Points.disques(n, w, h, droite, [
            ["economique", "l'économie"], ["libertes_publiques", "les libertés"], ["societale", "la société"],
          ].map(([d, texte]) => ({ n: +donnee(d).n, cle: DOMAINES[d], couleur: fonds[d], opacite: 1, valeur: formater(+donnee(d).n), texte })), c);
        case "dimension": {
          const groupes = (nom) => {
            const d = donnee(nom), e = effectifs(d), cle = DOMAINES[nom];
            return [
              { n: e.moins, cle: cle + 1, couleur: c.encre, opacite: 1, valeur: pc(d.part_moins), texte: "non libéral" },
              { n: e.zero, cle: cle + 2, couleur: c.encre, opacite: 0.45, valeur: pc(d.part_zero), texte: "sans direction" },
              { n: e.plus, cle: cle + 3, couleur: c.accent, opacite: 1, valeur: pc(d.part_plus), texte: "libéral" }];
          };
          // même échelle que l'économie : un petit effectif doit se voir comme tel
          const pas = el.dataset.echelle ? Points.disques(n, w, h, droite, groupes(el.dataset.echelle), c).pas : 0;
          return Points.disques(n, w, h, droite, groupes(dim), c, pas);
        }
        case "annees":
          return Points.annees(n, w, h, droite, evolution.filter((d) => d.dimension === dim)
            .map((d) => ({ annee: d.annee, ...effectifs(d) })), c, DOMAINES[dim]);
        default:
          return Points.champ(n, w, h, c, 0.11);
      }
    }
    // Image de la scène i, calculée à la demande et raccordée à sa voisine déjà prête.
    function image(i) {
      if (images[i]) return images[i];
      const im = brutes[i] || dessinDe(etapes[i], i), voisine = voisineDe(i);
      return ranger(i, voisine ? Points.apparier(voisine, im) : im);
    }
    function voisineDe(i) {
      for (let k = 1; k < etapes.length; k++) if (images[i - k] || images[i + k]) return images[i - k] || images[i + k];
      return null;
    }
    function ranger(i, im) {
      brutes[i] = null;
      etiqueter(etapes[i], im.reperes);
      return (images[i] = im);
    }
    function etiqueter(el, reperes) {
      el.querySelectorAll(".repere-points").forEach((e) => e.remove());
      (reperes || []).forEach((r, k) => {
        const e = document.createElement("span");
        e.className = "repere-points";
        e.setAttribute("aria-hidden", "true"); // déjà dit dans le texte
        e.style.left = `${r.x}px`;
        e.style.top = `${r.y}px`;
        e.style.setProperty("--r", k / Math.max(1, reperes.length - 1));
        if (r.valeur) {
          const v = document.createElement("b");
          v.textContent = r.valeur;
          e.append(v);
        }
        e.append(r.texte);
        el.append(e);
      });
    }
    // Où commence et finit chaque scène, en pixels de défilement.
    function mesurer() {
      const y0 = window.scrollY;
      bornes = etapes.map((el) => {
        if (!el.classList.contains("pas")) {
          const b = el.getBoundingClientRect();
          return [b.top + y0 - h * 0.35, Math.max(b.top + y0 - h * 0.3, b.bottom + y0 - h * 0.8)];
        }
        const ep = el.closest(".epingle"), pas = [...ep.querySelectorAll(".pas")];
        const b = ep.getBoundingClientRect(); // la scène seule, sans les exemples qui la suivent
        const cran = (b.height - h) / pas.length;
        const debut = b.top + y0 + pas.indexOf(el) * cran;
        return [debut, debut + cran * 0.6];
      });
    }
    function dimensionner() {
      w = racine.clientWidth;
      h = window.innerHeight;
      toile.style.width = `${w}px`;
      toile.style.height = `${h}px`;
      // la première scène commence tout en haut, sous le menu : sinon son texte serait décalé
      recit.style.marginTop = "";
      recit.style.marginTop = `${-(recit.getBoundingClientRect().top + window.scrollY)}px`;
      moteur.dimensionner(w, h, dpr);
      mesurer();
    }

    // --- scène en cours ---
    const temps = () => performance.now() / 1000;
    let actif = -1, pret = false, dernierPassage = -1, relache = 0;
    function etat(maintenant, vitesse) {
      const y = window.scrollY;
      let i = 0;
      while (i < bornes.length - 1 && y >= bornes[i + 1][0]) i++;
      const j = Math.min(i + 1, bornes.length - 1);
      const p = j === i ? 0 : borner((y - bornes[i][1]) / Math.max(1, bornes[j][0] - bornes[i][1]), 0, 1);
      const vu = p > 0.5 ? j : i;
      // à l'approche d'un passage, les points se desserrent : on sent que l'image va changer
      relache = etapes[vu].classList.contains("pas") ? 1 - Math.abs(2 * p - 1) : 0;
      if (vu === actif || maintenant - dernierPassage < 0.09) return;
      const avant = actif, sens = vu >= avant ? 1 : -1;
      actif = vu;
      dernierPassage = maintenant;
      racine.dataset.sens = sens > 0 ? "avant" : "arriere";
      racine.dataset.fond = fondDe[vu];
      etapes.forEach((e, k) => { e.classList.toggle("actif", k === vu); e.classList.toggle("passe", k < vu); });
      const c = etapes[vu].querySelector(".compteur");
      if (c && compteurs.has(c)) requestAnimationFrame(() => defiler(c));
      if (pret) passer(avant, vu, sens, maintenant, vitesse);
    }
    function passer(avant, vu, sens, maintenant, vitesse) {
      let front = null;
      if (avant < 0) moteur.fond(fonds[fondDe[vu]]);
      else if (fondDe[avant] !== fondDe[vu]) {
        // la couleur part du disque du domaine s'il est à l'écran, sinon du bord d'où l'on vient
        const disque = images[avant]?.reperes?.find((r) => r.cle && r.cle === DOMAINES[fondDe[vu]]);
        front = { x: disque ? disque.cx : w / 2, y: disque ? disque.cy : sens > 0 ? h * 1.06 : -h * 0.06, couleur: fonds[fondDe[vu]] };
      }
      moteur.montrer(image(vu), maintenant, { front, lent: avant < 0 ? 1.45 : 1, presse: borner((Math.abs(vitesse) - 1500) / 4000, 0, 1) });
    }

    dimensionner();
    etat(temps(), 0); // le texte de la scène s'affiche sans attendre les données
    // une ancre (#libertes) visait la page simple, plus courte : y revenir
    const ancre = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (ancre) ancre.scrollIntoView({ behavior: "instant" });

    const mots = [...recit.querySelectorAll(".mot-geant")];
    const charger = (nom) => chargerImage(`photos/${nom}.png`).then((im) => { photos[nom] = im; });
    const premiere = etapes[Math.max(0, actif)].dataset.photo || "question";
    [ensemble, evolution] = await Promise.all([
      fetch("donnees/boussole.csv").then((r) => r.text()).then(lireCsv),
      fetch("donnees/evolution.csv").then((r) => r.text()).then(lireCsv),
      charger(premiere),
      document.fonts.load("900 100px Archivo", mots.map((m) => m.textContent).join("")),
    ]);
    // les autres photos arrivent après ; leur scène se redessine alors
    for (const nom of ["question", "reponse"].filter((x) => x !== premiere))
      charger(nom).then(() => {
        const k = etapes.findIndex((e) => e.dataset.scene === "portrait" && (e.dataset.photo || "question") === nom);
        brutes[k] = null;
        if (!images[k]?.provisoire) return;
        images[k] = null;
        if (k === actif) moteur.montrer(image(k), temps());
      }).catch(() => {});

    // --- gestes du lecteur ---
    let dernierGeste = 0;
    const geste = () => (dernierGeste = temps());
    const pointeur = { x: -999, y: -999 }, souris = { x: -999, y: -999, vx: 0, vy: 0 };
    window.addEventListener("pointermove", (e) => {
      if (e.pointerType !== "mouse") return;
      if (pointeur.x < -900) Object.assign(souris, { x: e.clientX, y: e.clientY });
      Object.assign(pointeur, { x: e.clientX, y: e.clientY });
      geste();
    }, { passive: true });
    window.addEventListener("scroll", geste, { passive: true });

    // Les images suivantes se préparent pendant les temps morts, de proche en proche.
    const loisir = window.requestIdleCallback ? (f) => requestIdleCallback(f, { timeout: 1500 }) : (f) => setTimeout(f, 60);
    let generation = 0, ouvrier = null;
    try {
      ouvrier = new Worker("js/points.js");
      ouvrier.onmessage = ({ data: { no, generation: g, ...raccord } }) => {
        if (g !== generation) return;
        if (brutes[no] && !images[no]) ranger(no, { ...brutes[no], ...raccord });
        loisir(() => preparerSuite(g));
      };
      ouvrier.onerror = () => { ouvrier = null; loisir(() => preparerSuite(generation)); };
    } catch { ouvrier = null; } // sans fil séparé, tout se fait dans les temps morts
    function preparerSuite(g) {
      if (g !== generation || arret) return;
      if (moteur.enMouvement(temps()) || temps() - dernierGeste < 0.25) return void setTimeout(() => loisir(() => preparerSuite(g)), 120);
      const i = etapes.map((_, k) => k).filter((k) => !images[k]).sort((a, b) => Math.abs(a - actif) - Math.abs(b - actif) || b - a)[0];
      if (i === undefined) return;
      const voisine = voisineDe(i);
      if (!ouvrier || !voisine) {
        image(i);
        return void loisir(() => preparerSuite(g));
      }
      const { t, cles, rangs } = (brutes[i] = dessinDe(etapes[i], i));
      ouvrier.postMessage({ no: i, generation: g, prec: { t: voisine.t, cles: voisine.cles }, suiv: { t, cles, rangs } });
    }
    function refaireTout() {
      images = [];
      brutes = [];
      generation++;
      moteur.fond(fonds[fondDe[actif]]);
      moteur.placer(image(actif), temps());
      const g = generation;
      loisir(() => preparerSuite(g));
    }
    let dernier = [w, h], minuterie = 0;
    const refaire = () => {
      clearTimeout(minuterie);
      minuterie = setTimeout(() => {
        const l = racine.clientWidth;
        // la barre d'adresse des téléphones change la hauteur : ne pas tout redessiner pour elle
        if (l !== dernier[0] || Math.abs(window.innerHeight - dernier[1]) > 120) {
          dimensionner();
          refaireTout();
          dernier = [w, h];
        } else mesurer();
      }, 180);
    };
    window.addEventListener("resize", refaire);
    new ResizeObserver(refaire).observe(recit); // graphiques et polices qui arrivent tard

    let arret = false;
    toile.addEventListener("webglcontextlost", () => {
      arret = true;
      racine.classList.remove("recit-points");
      recit.style.marginTop = "";
      toile.remove();
      fond.remove();
      recit.querySelectorAll(".repere-points").forEach((e) => e.remove());
    });

    // --- boucle : pleine cadence quand ça bouge, 30 images par seconde au repos ---
    let tPrec = temps(), yPrec = window.scrollY, dessine = 0, elan = 0, relacheVue = 0, lentes = 0;
    const suivre = (v, cible, raideur, dt) => v + (cible - v) * (1 - Math.exp(-raideur * dt));
    function boucle() {
      if (arret) return;
      requestAnimationFrame(boucle);
      const t = temps(), brut = t - tPrec, dt = borner(brut, 0.001, 0.05), y = window.scrollY;
      tPrec = t;
      const vitesse = (y - yPrec) / dt;
      yPrec = y;
      elan = suivre(elan, borner(-vitesse * 0.016, -60, 60), 7, dt);
      const { x: sx, y: sy } = souris;
      souris.x = suivre(sx, pointeur.x, 16, dt);
      souris.y = suivre(sy, pointeur.y, 16, dt);
      souris.vx = suivre(souris.vx, borner(((souris.x - sx) / dt) * 0.045, -42, 42), 9, dt);
      souris.vy = suivre(souris.vy, borner(((souris.y - sy) / dt) * 0.045, -42, 42), 9, dt);
      etat(t, vitesse);
      relacheVue = suivre(relacheVue, relache, 8, dt);
      const vif = moteur.enMouvement(t) || t - dernierGeste < 1.2;
      if (!vif && t - dessine < 0.03) return;
      // appareil lent : moins de pixels plutôt que moins d'images
      if (vif && brut < 0.2) lentes = Math.max(0, lentes + (brut > 0.022 ? 1 : -0.5));
      if (lentes > 24 && dpr > 1) {
        dpr = Math.max(1, dpr - 0.5);
        lentes = 0;
        moteur.dimensionner(w, h, dpr);
      }
      dessine = t;
      moteur.dessiner(t, { souris, elan, relache: relacheVue });
    }
    // ouverture : la première image se condense à partir d'un nuage
    dimensionner();
    const depart = image(actif);
    moteur.fond(fonds[fondDe[actif]]);
    moteur.placer(Points.nuage(depart, w, h), temps(), 0);
    pret = true;
    passer(-1, actif, 1, temps(), 0);
    requestAnimationFrame(boucle);
    loisir(() => preparerSuite(generation));
  }
  scenes().catch((e) => {
    racine.classList.remove("recit-points");
    recit.style.marginTop = "";
    document.querySelectorAll(".recit-toile, .recit-fond").forEach((x) => x.remove());
    console.warn("Récit animé indisponible :", e);
  });
})();
