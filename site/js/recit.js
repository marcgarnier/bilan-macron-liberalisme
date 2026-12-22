// Récit plein écran de l'accueil (sessions 26 et 28, DECISIONS D-054, D-065), sur le modèle
// ou-va-largent.fr.
// - scènes épinglées : un point par article, animés par js/points.js ;
// - frise graduée des chapitres en bas et repère « 03 · L'ÉCONOMIE » en haut à gauche ;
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
  const aiguille = document.createElement("span");
  aiguille.className = "aiguille";
  aiguille.setAttribute("aria-hidden", "true");
  frise.append(liste, aiguille);
  document.body.append(repere, frise);
  // position continue dans le récit : 2,4 = 40 % du chapitre d'indice 2
  let enAttente = false;
  function glisser() {
    enAttente = false;
    const milieu = window.innerHeight * 0.5;
    let pos = 0;
    chapitres.forEach((c, i) => {
      const b = c.getBoundingClientRect();
      if (b.top <= milieu) pos = i + Math.min(1, Math.max(0, (milieu - b.top) / Math.max(1, b.height)));
    });
    frise.style.setProperty("--position", pos.toFixed(4));
  }
  const demander = () => { if (!enAttente) { enAttente = true; requestAnimationFrame(glisser); } };
  window.addEventListener("scroll", demander, { passive: true });
  window.addEventListener("resize", demander);
  glisser();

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
    el.dataset.n = cible;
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
        const epingle = el.closest(".pas") && document.documentElement.classList.contains("recit-points");
        if (compteurs.has(el) && !epingle) defiler(compteurs.get(el)); // sinon : à l'arrivée de la scène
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
  const chargerImage = (src) => new Promise((ok, non) => {
    const im = new Image();
    im.onload = () => ok(im);
    im.onerror = non;
    im.src = src;
  });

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
    const css = getComputedStyle(document.documentElement);
    const teinte = (nom) => Points.rgb(css.getPropertyValue(nom).trim());
    const papier = { encre: teinte("--encre"), trame: teinte("--trame"), accent: teinte("--encre") };
    const nuit = { encre: teinte("--papier"), trame: teinte("--trame"), accent: teinte("--accent") };
    const mots = [...recit.querySelectorAll(".mot-geant")];
    const [ensemble, evolution, visage, fin] = await Promise.all([
      fetch("donnees/boussole.csv").then((r) => r.text()).then(lireCsv),
      fetch("donnees/evolution.csv").then((r) => r.text()).then(lireCsv),
      chargerImage("photos/question.png"),
      chargerImage("photos/reponse.png"),
      document.fonts.load("900 100px Archivo", mots.map((m) => m.textContent).join("")),
    ]);
    const fond = document.createElement("div");
    fond.className = "recit-fond";
    document.body.prepend(fond, toile);
    document.documentElement.classList.add("recit-points");

    const pc = (x) => `${Math.round(100 * x)} %`;
    const effectifs = (d) => {
      const nb = +d.n, plus = Math.round(nb * d.part_plus), moins = Math.round(nb * d.part_moins);
      return { plus, moins, zero: nb - plus - moins };
    };
    const donnee = (dim) => ensemble.find((d) => d.niveau === "ensemble" && d.dimension === dim);

    let w = 0, h = 0, bornes = [];
    function image(el) {
      const c = el.closest(".chapitre").matches(".economique, .libertes_publiques, .societale, .nuit") ? nuit : papier;
      const large = w >= 900;
      const bas = h - 78;
      // zone des points : à droite du texte sur grand écran, sous le texte sur téléphone
      const texte = el.querySelector(".pas-texte");
      const sous = Math.min(h * 0.68, Math.max(h * 0.5, texte ? texte.offsetTop + texte.offsetHeight + 12 : 0));
      const droite = large ? { x: w * 0.47, y: 84, l: w * 0.49, h: bas - 100 } : { x: w * 0.05, y: sous, l: w * 0.9, h: bas - sous };
      const dim = el.dataset.dimension;
      switch (el.dataset.scene) {
        case "portrait":
          return { t: Points.portrait(n, w, h, { ...droite, h: bas - droite.y + 20 }, el.dataset.photo === "reponse" ? fin : visage, c) };
        case "mot":
          return { t: Points.mot(n, w, h, { x: w * 0.06, y: large ? 90 : h * 0.14, l: w * 0.88, h: h * (large ? 0.5 : 0.34) }, el.querySelector(".mot-geant").textContent.trim(), "Archivo", c) };
        case "champ": {
          const b = el.querySelector(".pas-texte")?.getBoundingClientRect() || { width: 0, height: 0 };
          const rx = Math.max(b.width, 200) * 0.62, ry = Math.max(b.height, 200) * 0.66;
          return { t: Points.champ(n, w, h, c, 0.95, (x, y) => ((x - w / 2) / rx) ** 2 + ((y - h / 2) / ry) ** 2 < 1) };
        }
        case "tri": {
          const utiles = entier(el);
          return Points.disques(n, w, h, droite, [
            { n: utiles, couleur: c.encre, opacite: 1, valeur: "", texte: "changent le droit" },
            { n: n - utiles, couleur: c.encre, opacite: 0.28, valeur: "", texte: "techniques" }], c);
        }
        case "domaines": // un disque par domaine, à sa couleur ; un article peut compter dans plusieurs
          return Points.disques(n, w, h, droite, [
            ["economique", "--fond-economique", "l'économie"],
            ["libertes_publiques", "--fond-libertes", "les libertés"],
            ["societale", "--fond-societe", "la société"],
          ].map(([d, couleur, texte]) => ({ n: +donnee(d).n, couleur: teinte(couleur), opacite: 1, valeur: formater(+donnee(d).n), texte })), c);
        case "dimension": {
          const groupes = (d) => {
            const e = effectifs(d);
            return [
              { n: e.moins, couleur: c.encre, opacite: 1, valeur: pc(d.part_moins), texte: "non libéral" },
              { n: e.zero, couleur: c.encre, opacite: 0.45, valeur: pc(d.part_zero), texte: "sans direction" },
              { n: e.plus, couleur: c.accent, opacite: 1, valeur: pc(d.part_plus), texte: "libéral" }];
          };
          // même échelle que l'économie : un petit effectif doit se voir comme tel
          const pas = el.dataset.echelle ? Points.disques(n, w, h, droite, groupes(donnee(el.dataset.echelle)), c).pas : 0;
          return Points.disques(n, w, h, droite, groupes(donnee(dim)), c, pas);
        }
        case "annees":
          return Points.annees(n, w, h, droite, evolution.filter((d) => d.dimension === dim)
            .map((d) => ({ annee: d.annee, ...effectifs(d) })), c);
        default:
          return { t: Points.champ(n, w, h, c, 0.1) };
      }
    }
    function etiqueter(el, reperes) {
      el.querySelectorAll(".repere-points").forEach((e) => e.remove());
      for (const r of reperes || []) {
        const e = document.createElement("span");
        e.className = "repere-points";
        e.setAttribute("aria-hidden", "true"); // déjà dit dans le texte
        e.style.left = `${r.x}px`;
        e.style.top = `${r.y}px`;
        if (r.valeur) {
          const v = document.createElement("b");
          v.textContent = r.valeur;
          e.append(v);
        }
        e.append(r.texte);
        el.append(e);
      }
    }
    // Où commence et finit chaque image, en pixels de défilement.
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
    function preparer() {
      w = document.documentElement.clientWidth;
      h = window.innerHeight;
      toile.style.width = `${w}px`;
      toile.style.height = `${h}px`;
      moteur.dimensionner(w, h);
      const images = etapes.map(image);
      images.forEach((im, i) => etiqueter(etapes[i], im.reperes));
      moteur.charger(images.map((im) => im.t));
      mesurer();
    }

    const souris = { x: 0, y: 0, force: 0 };
    window.addEventListener("pointermove", (e) => {
      if (e.pointerType === "mouse") Object.assign(souris, { x: e.clientX, y: e.clientY, force: 1 });
    }, { passive: true });
    document.addEventListener("pointerleave", () => (souris.force = 0));

    let actif = -1;
    function etat() {
      const y = window.scrollY;
      let i = 0;
      while (i < bornes.length - 1 && y >= bornes[i + 1][0]) i++;
      const j = Math.min(i + 1, bornes.length - 1);
      const p = j === i ? 0 : Math.min(1, Math.max(0, (y - bornes[i][1]) / Math.max(1, bornes[j][0] - bornes[i][1])));
      const vu = p > 0.5 ? j : i;
      if (vu !== actif) {
        actif = vu;
        etapes.forEach((e, k) => e.classList.toggle("actif", k === vu));
        const ch = etapes[vu].closest(".chapitre");
        document.documentElement.dataset.fond =
          ["economique", "libertes_publiques", "societale", "nuit"].find((k) => ch.classList.contains(k)) || "papier";
        const c = etapes[vu].querySelector(".compteur");
        if (c && compteurs.has(c) && !c.dataset.fait) { c.dataset.fait = "1"; defiler(compteurs.get(c)); }
      }
      return [i, j, p];
    }
    preparer();
    let dernier = [w, h];
    let minuterie = 0;
    const refaire = () => {
      clearTimeout(minuterie);
      minuterie = setTimeout(() => {
        const l = document.documentElement.clientWidth;
        // la barre d'adresse des téléphones change la hauteur : ne pas tout redessiner pour elle
        if (l !== dernier[0] || Math.abs(window.innerHeight - dernier[1]) > 120) {
          preparer();
          dernier = [w, h];
        } else mesurer();
      }, 180);
    };
    window.addEventListener("resize", refaire);
    new ResizeObserver(refaire).observe(recit); // graphiques et polices qui arrivent tard
    let arret = false;
    toile.addEventListener("webglcontextlost", () => {
      arret = true;
      document.documentElement.classList.remove("recit-points");
      toile.remove();
      fond.remove();
      recit.querySelectorAll(".repere-points").forEach((e) => e.remove());
    });
    const boucle = (t) => {
      if (arret) return;
      const [i, j, p] = etat();
      moteur.dessiner(i, j, p, t / 1000, souris);
      requestAnimationFrame(boucle);
    };
    etat();
    requestAnimationFrame(boucle);
    // une ancre (#libertes) visait la page simple, plus courte : y revenir
    const cible = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (cible) cible.scrollIntoView({ behavior: "instant" });
  }
  scenes().catch((e) => {
    document.documentElement.classList.remove("recit-points");
    document.querySelectorAll(".recit-toile, .recit-fond").forEach((x) => x.remove());
    console.warn("Récit animé indisponible :", e);
  });
})();
