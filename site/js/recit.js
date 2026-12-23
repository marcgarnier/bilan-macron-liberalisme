// Récit plein écran de l'accueil (sessions 26, 28 et 28b, DECISIONS D-054, D-065, D-069).
// - scènes épinglées : une maquette en 3D (js/maquette.js, js/decors.js) où une feuille = un
//   article (js/feuilles.js) ; le défilement choisit la scène, le mouvement va toujours au bout ;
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
        const epingle = el.closest(".pas") && document.documentElement.classList.contains("recit-anime");
        if (compteurs.has(el) && !epingle) defiler(el); // sinon : à l'arrivée de la scène
        el.querySelectorAll(".grille-points").forEach((g) => grilles.get(g)?.());
      }
    },
    { threshold: 0.25 }
  );
  recit.querySelectorAll(".apparait").forEach((el) => (calme ? el.classList.add("vu") : vus.observe(el)));

  // --- scènes : une maquette en trois dimensions, que l'on traverse en défilant ----------------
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
  const lisse = (x) => { x = borner(x, 0, 1); return x * x * (3 - 2 * x); };
  let retirer = () => {}; // remet la page simple en place

  async function scenes() {
    if (calme || !window.Maquette || !window.Decors) return;
    const n = entier(recit.querySelector("#corpus .compteur"));
    const etapes = [...recit.querySelectorAll("[data-scene]")];
    if (!n || !etapes.length) return;
    const toile = document.createElement("canvas");
    toile.className = "recit-toile";
    toile.setAttribute("aria-hidden", "true");
    if (!window.WebGL2RenderingContext) return; // la page simple reste en place
    let moteur = null;
    // La mise en page animée est posée tout de suite, sans attendre les données : rien ne saute.
    const fond = document.createElement("div"), calque = document.createElement("div");
    fond.className = "recit-fond";
    calque.className = "recit-etiquettes";
    calque.setAttribute("aria-hidden", "true"); // déjà dit dans le texte
    document.body.prepend(fond, toile, calque);
    racine.classList.add("recit-anime");
    let arret = false;
    retirer = () => {
      arret = true;
      racine.classList.remove("recit-anime");
      recit.style.marginTop = "";
      [toile, fond, calque].forEach((e) => e.remove());
    };
    toile.addEventListener("webglcontextlost", () => retirer());

    const css = getComputedStyle(racine);
    const teinte = (nom) => Maquette.rgb(css.getPropertyValue(nom).trim());
    const fonds = { papier: teinte("--papier"), economique: teinte("--fond-economique"),
      libertes_publiques: teinte("--fond-libertes"), societale: teinte("--fond-societe"), nuit: teinte("--fond-nuit") };
    const fondDe = etapes.map((e) => FONDS.find((k) => e.closest(".chapitre").classList.contains(k)) || "papier");
    const temps = () => performance.now() / 1000;
    let w = 0, h = 0, bornes = [], zones = [], voiles = [], decors = [], images = [], dpr = Math.min(window.devicePixelRatio || 1, 2);

    // Rectangle de l'écran laissé à la maquette, selon la place du texte.
    function zoneDe(el) {
      const large = w >= 900, bas = h - 74, texte = el.querySelector(".pas-texte");
      if (!el.classList.contains("pas")) return { x: 0, y: 0, l: w, h };
      if (el.classList.contains("centre")) { // l'œil du tourbillon entoure le texte
        const r = Math.min(0.62 * Math.hypot(texte.offsetWidth, texte.offsetHeight), Math.max(w, h) * 0.42);
        return { x: w / 2 - r, y: h / 2 - r, l: 2 * r, h: 2 * r };
      }
      if (el.classList.contains("bas")) return { x: w * 0.03, y: 62, l: w * 0.94, h: Math.max(h * 0.25, texte.offsetTop - 72) };
      if (large) return { x: w * 0.45, y: 66, l: w * 0.54, h: bas - 80 };
      const sous = Math.min(h * 0.68, Math.max(h * 0.46, texte.offsetTop + texte.offsetHeight + 8));
      return { x: w * 0.02, y: sous, l: w * 0.96, h: bas - sous };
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
      moteur?.dimensionner(w, h, dpr);
      mesurer();
      zones = etapes.map(zoneDe);
      voiles = etapes.map((el) => { // rectangle du texte : la maquette s'y efface
        const x = el.querySelector(".pas-texte");
        if (!x) return [w / 2 - 560, 0, w / 2 + 560, h, 0.9]; // colonne centrale des textes longs
        const lignes = document.createRange();
        lignes.selectNodeContents(x);
        const droite = Math.max(...[...lignes.getClientRects()].map((r) => r.right)) - x.getBoundingClientRect().left;
        return [x.offsetLeft, x.offsetTop, x.offsetLeft + Math.min(droite, x.offsetWidth) - 10, x.offsetTop + x.offsetHeight - (w < 900 ? 20 : 0), 0.9];
      });
    }

    // --- scène en cours -----------------------------------------------------------------------
    // Une visite = une scène montée à l'écran ; en la quittant, son décor se replie (`sortie`).
    let actif = -1, pret = false, dernierPassage = -1, avancee = 0, visite = null, ancienne = null, bal = null;
    const souris = { x: 0, y: 0 }, pointeur = { x: 0, y: 0 };
    function visiter(i, t, premiere) {
      const m = {
        t, age: 0, naissance: t + (premiere ? 0.1 : 0.42), sortie: 0, reste: 1, sx: 0, sy: 0,
        pop: (k) => Decors.rebond((m.age - k) / 0.7) * m.reste,
        texture: moteur.texture,
        toucher: (x, y) => moteur.toucher(x, y, m.t),
        vague: (x, y) => moteur.vague(x, y, m.t),
        choc: (x, z, force, tremble) => { moteur.frapper(x, z, force, m.t); if (tremble) moteur.secouer(tremble); },
      };
      decors[i].entrer?.();
      return { i, m };
    }
    function etat(maintenant, vitesse) {
      const y = window.scrollY;
      let i = 0;
      while (i < bornes.length - 1 && y >= bornes[i + 1][0]) i++;
      const j = Math.min(i + 1, bornes.length - 1);
      const p = j === i ? 0 : borner((y - bornes[i][1]) / Math.max(1, bornes[j][0] - bornes[i][1]), 0, 1);
      const vu = p > 0.5 ? j : i;
      // avancée dans la scène, de 0 à 1 : la caméra tourne un peu autour de la maquette
      const [d, f] = [bornes[vu][0], vu + 1 < bornes.length ? bornes[vu + 1][0] : bornes[vu][1] + h];
      avancee = borner((y - d) / Math.max(1, f - d), 0, 1);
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
      const d = decors[vu], premiere = avant < 0;
      if (!premiere) plongeon = 0; // le lecteur avance déjà : la caméra suit tout de suite
      if (premiere) moteur.fond(fonds[fondDe[vu]]);
      else if (fondDe[avant] !== fondDe[vu]) {
        // la couleur part de la pile du domaine si elle est à l'écran, sinon du bord d'où l'on vient
        const r = decors[avant].reperes?.find((x) => x.cle && x.cle === DOMAINES[fondDe[vu]]);
        const [x, y] = r ? moteur.projeter(...r.place(visite.m)) : [w / 2, sens > 0 ? h * 1.06 : -h * 0.06];
        moteur.front({ x, y, couleur: fonds[fondDe[vu]] }, maintenant);
      }
      moteur.montrer(image(vu), maintenant, { sens, premiere, bal, rythme: d.rythme, mode: d.mode, m: d.m, passage: d.passage && sens > 0 ? d.passage : undefined,
        presse: borner((Math.abs(vitesse) - 1500) / 4000, 0, 1) });
      const retour = ancienne?.i === vu && ancienne.m.sortie < 0.5 ? ancienne : visiter(vu, maintenant, premiere);
      ancienne = visite && { ...visite, dx: -sens * Maquette.PAS };
      visite = { ...retour, dx: 0 };
      calque.querySelectorAll(".groupe").forEach((g, k) => g.classList.toggle("actif", k === vu));
    }

    dimensionner();
    etat(temps(), 0); // le texte de la scène s'affiche sans attendre les données
    // une ancre (#libertes) visait la page simple, plus courte : y revenir
    const ancre = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (ancre) ancre.scrollIntoView({ behavior: "instant" });

    // le texte s'affiche d'abord ; la 3D se prépare juste après
    await new Promise((r) => requestAnimationFrame(() => setTimeout(r)));
    moteur = Maquette.moteur(toile, n);
    if (!moteur) return retirer(); // carte graphique absente ou trop lente : page simple
    moteur.dimensionner(w, h, dpr);

    let photo = null;
    const texteDe = (q) => (recit.querySelector(q)?.textContent || "").replace(/\s+/g, " ").trim();
    const [ensemble, evolution] = await Promise.all([
      fetch("donnees/boussole.csv").then((r) => r.text()).then(lireCsv),
      fetch("donnees/evolution.csv").then((r) => r.text()).then(lireCsv),
      chargerImage("photos/question.png").then((im) => { photo = im; }),
      document.fonts.load("900 100px Archivo", texteDe(".mot-geant") + texteDe(".phrase") + texteDe(".coupures") + texteDe(".verdict") + "JOURNAUX"),
      moteur.pret,
    ]);

    // --- décors : effectifs lus dans les données publiées ---
    const ens = (nom) => ensemble.find((d) => d.niveau === "ensemble" && d.dimension === nom);
    const noms = Object.keys(DOMAINES);
    decors = etapes.map((el, i) => {
      const c = Decors.teintes(fondDe[i] !== "papier", fonds[fondDe[i]]), nom = el.dataset.dimension;
      const titres = [...el.querySelectorAll(".coupures li")];
      titres.forEach((li, k) => { // un titre survolé ou atteint au clavier vient au premier plan
        for (const [quoi, no] of [["pointerenter", k], ["focusin", k], ["pointerleave", -1], ["focusout", -1]]) li.addEventListener(quoi, () => decors[i].choisir?.(no));
      });
      const lignes = evolution.filter((d) => d.dimension === nom)
        .map((d) => ({ annee: d.annee, plus: Math.round(d.n * d.part_plus), moins: Math.round(d.n * d.part_moins) }));
      return (Decors.SCENES[el.dataset.scene] || Decors.SCENES.fond)({
        c, nom, noms, ens, lignes, fonds, CLES: DOMAINES, echelle: el.dataset.echelle, total: n, utiles: entier(el),
        coupures: titres.map((li) => ({ titre: li.querySelector(".titre").textContent, journal: li.querySelector(".journal").textContent })),
        annoncer: (k) => titres.forEach((li, j) => li.classList.toggle("courant", j === k)),
        photo: () => photo, verdict: texteDe(".verdict"), final: !!el.closest("#reponse"), texte: texteDe(`#${el.closest(".chapitre").id} .mot-geant`),
      });
    });
    const etiquettes = etapes.map((el, i) => {
      const g = document.createElement("div");
      g.className = `groupe ${fondDe[i] === "papier" ? "" : "clair"}`;
      calque.append(g);
      return (decors[i].reperes || []).map((r, k, tous) => {
        const e = document.createElement("span");
        e.className = `repere-scene ${r.classe || ""}`;
        e.style.setProperty("--r", r.ordre ?? k / Math.max(1, tous.length - 1));
        const boite = document.createElement("span");
        if (r.valeur) {
          const v = document.createElement("b");
          v.textContent = r.valeur;
          boite.append(v);
        }
        boite.append(r.texte);
        e.append(boite);
        g.append(e);
        return { e, place: r.place, haut: /haut/.test(r.classe) ? -100 : r.classe === "an" ? -50 : 0 };
      });
    });
    function suivreReperes() {
      for (const { e, place, haut } of etiquettes[visite.i]) {
        const [x, y, z, force = 1] = place(visite.m), [px, py] = moteur.projeter(x, y, z);
        e.style.transform = `translate3d(${px.toFixed(1)}px, ${py.toFixed(1)}px, 0) translate(-50%, ${haut}%)`;
        e.style.opacity = force.toFixed(2);
      }
    }

    // --- feuilles : chaque scène est raccordée à sa voisine, pour qu'une feuille reste la même ---
    const voisineDe = (i) => {
      for (let k = 1; k < etapes.length; k++) if (images[i - k] || images[i + k]) return images[i - k] || images[i + k];
      return null;
    };
    function image(i) { // préparée d'avance d'ordinaire ; sinon calculée tout de suite
      if (images[i]) return images[i];
      const im = Feuilles.disposer(n, decors[i].feuilles), voisine = voisineDe(i);
      return (images[i] = voisine ? Feuilles.apparier(voisine, im) : im);
    }
    const loisir = window.requestIdleCallback ? (f) => requestIdleCallback(f, { timeout: 1500 }) : (f) => setTimeout(f, 60);
    let ouvrier = null;
    try {
      ouvrier = new Worker("js/feuilles.js");
      ouvrier.onmessage = ({ data: { no, ...im } }) => { images[no] ||= im; loisir(preparerSuite); };
      ouvrier.onerror = () => { ouvrier = null; loisir(preparerSuite); };
    } catch { ouvrier = null; } // sans fil séparé, tout se fait dans les temps morts
    function preparerSuite() {
      if (arret) return;
      const reste = etapes.map((_, k) => k).filter((k) => !images[k]).sort((a, b) => Math.abs(a - actif) - Math.abs(b - actif) || b - a);
      if (!reste.length) return;
      if (moteur.enMouvement(temps())) return void setTimeout(() => loisir(preparerSuite), 150);
      const i = reste[0], voisine = voisineDe(i);
      if (ouvrier) ouvrier.postMessage({ no: i, n, spec: decors[i].feuilles, prec: voisine && { t: voisine.t, cles: voisine.cles } });
      else { image(i); loisir(preparerSuite); }
    }

    // --- gestes du lecteur ---
    let dernierGeste = 0;
    const geste = () => (dernierGeste = temps());
    // passer sur la fresque retourne les feuilles (au doigt aussi, même en faisant défiler)
    function effleurer(px, py) {
      const { mur, effleurer: suite } = decors[visite.i], p = !arret && mur && moteur.mur(px, py, mur.z);
      if (!p || Math.abs(p[0]) > mur.x || p[1] < mur.bas || p[1] > mur.haut) return;
      moteur.toucher(p[0], p[1], temps());
      suite?.(temps());
    }
    window.addEventListener("touchmove", (e) => { effleurer(e.touches[0].clientX, e.touches[0].clientY); geste(); }, { passive: true });
    window.addEventListener("pointermove", (e) => {
      if (e.pointerType !== "mouse") return;
      if (!e.target.closest?.(".pas-texte")) effleurer(e.clientX, e.clientY);
      pointeur.x = (e.clientX / w) * 2 - 1;
      pointeur.y = (e.clientY / h) * 2 - 1;
      geste();
    }, { passive: true });
    window.addEventListener("scroll", geste, { passive: true });
    // un clic dans le décor : le tampon refrappe, ailleurs les feuilles sautent
    window.addEventListener("click", (e) => {
      if (arret || !visite || e.target.closest("a, button, input, .deroule, nav, header, footer")) return;
      geste();
      const { clic, mur } = decors[visite.i];
      if (clic) return clic(visite.m.t, mur && moteur.mur(e.clientX, e.clientY, mur.z), visite.m);
      const p = moteur.sol(e.clientX, e.clientY);
      if (p) visite.m.choc(p[0], p[1], 1.3, 0.008);
    });

    let dernier = [w, h], minuterie = 0;
    const refaire = () => {
      clearTimeout(minuterie);
      minuterie = setTimeout(() => {
        const l = racine.clientWidth;
        // la barre d'adresse des téléphones change la hauteur : ne pas tout recadrer pour elle
        if (l !== dernier[0] || Math.abs(window.innerHeight - dernier[1]) > 120) {
          dimensionner();
          dernier = [w, h];
        } else mesurer();
      }, 180);
    };
    window.addEventListener("resize", refaire);
    new ResizeObserver(refaire).observe(recit); // graphiques et polices qui arrivent tard

    // --- boucle : pleine cadence quand ça bouge, moins derrière les textes longs ---
    let tPrec = temps(), yPrec = window.scrollY, dessine = 0, lentes = 0, tourne = 0, plongeon = 0;
    const suivre = (v, cible, raideur, dt) => v + (cible - v) * (1 - Math.exp(-raideur * dt));
    function viser(t, dt, sauter) {
      const { etroit, ...large } = decors[visite.i].camera, c = w < 900 ? { ...large, ...etroit } : large, calmeIci = decors[visite.i].calme;
      tourne = suivre(tourne, avancee - 0.35, 5, dt);
      const v = moteur.cadrer(c, zones[visite.i]), { approche = 0, envol } = decors[visite.i];
      v[3] -= approche * lisse(avancee) ** 2;
      const jeu = calmeIci ? 0.35 : 1;
      v[4] += jeu * (0.42 * tourne + 0.045 * Math.sin(t * 0.31) - 0.13 * souris.x);
      v[5] = Math.max(0.02, v[5] + jeu * (0.02 * Math.sin(t * 0.43) + 0.06 * souris.y));
      if (!c.haut) { v[4] *= 0.5; v[5] = jeu * 0.05 * souris.y; } // dans les airs : regard droit
      if (sauter && envol) { // ouverture : la caméra part du ciel et descend sur la ville
        plongeon = 1;
        return moteur.viser([v[0], v[1] + envol.y, v[2], v[3] + envol.recul, v[4] + envol.tour, envol.haut, v[6] * 0.3, v[7], v[8]], true);
      }
      moteur.viser(v, sauter);
    }
    function vieillir(v, t, dt, part) {
      const { m } = v;
      m.t = t;
      m.age = Math.max(0, t - m.naissance);
      m.sortie = borner(m.sortie + (part ? dt : -dt), 0, 0.5);
      m.reste = 1 - lisse(m.sortie / 0.5);
      m.sx = souris.x;
      m.sy = souris.y;
    }
    function boucle() {
      if (arret) return;
      requestAnimationFrame(boucle);
      const t = temps(), brut = t - tPrec, y = window.scrollY;
      const vitesse = (y - yPrec) / Math.max(0.001, brut);
      etat(t, vitesse);
      const vif = moteur.enMouvement(t) || t - dernierGeste < 0.8;
      if (!vif && t - dessine < (decors[actif].calme ? 0.031 : 0.0155)) return;
      const dt = borner(t - dessine, 0.001, 0.05);
      tPrec = t;
      yPrec = y;
      dessine = t;
      souris.x = suivre(souris.x, pointeur.x, 5, dt);
      souris.y = suivre(souris.y, pointeur.y, 5, dt);
      vieillir(visite, t, dt, false);
      if (ancienne) {
        vieillir(ancienne, t, dt, true);
        if (ancienne.m.sortie >= 0.5) ancienne = null;
      }
      // appareil lent : moins de pixels, puis ombres plus simples, plutôt que moins d'images
      if (brut < 0.2) lentes = Math.max(0, lentes + (brut > 0.022 ? 1 : -0.5));
      if (lentes > 24) {
        lentes = 0;
        if (dpr > 1) moteur.dimensionner(w, h, (dpr = Math.max(1, dpr - 0.5)));
        else moteur.ombres(1024);
      }
      viser(t, dt);
      bal = decors[visite.i].bal?.(visite.m) || null;
      plongeon = Math.max(0, plongeon - dt / 4.5); // descente lente, puis caméra vive
      moteur.dessiner(t, dt, { bal, raideur: 3.6 - 2.4 * lisse(plongeon * 1.6), texte: voiles[visite.i],
        scenes: [visite, ancienne].filter(Boolean).map((v) => ({ dx: v.dx, objets: (d) => decors[v.i].objets(d, v.m) })) });
      suivreReperes();
    }
    // ouverture : les premières feuilles tombent du ciel, ou arrivent d'où la scène le demande
    dimensionner();
    const depart = image(actif);
    let haut = decors[actif].depart?.(depart);
    if (!haut) {
      haut = { ...depart, t: depart.t.slice() };
      for (let i = 0; i < n; i++) haut.t[i * Feuilles.CHAMPS + 1] += 7 + 5 * depart.rangs[i];
    }
    moteur.placer(haut, temps());
    pret = true;
    passer(-1, actif, 1, temps(), 0);
    viser(temps(), 0.001, true);
    dessine = temps() - 0.016;
    boucle();
    toile.classList.add("prete"); // cachée jusqu'à la première image : sinon écran noir pendant le chargement
    loisir(preparerSuite);
    const imprimer = (d) => loisir(() => { if (!arret && d.preparer?.(moteur.texture)) imprimer(d); });
    setTimeout(() => decors.forEach(imprimer), 2500);
  }
  scenes().catch((e) => {
    retirer();
    console.warn("Récit animé indisponible :", e);
  });
})();
