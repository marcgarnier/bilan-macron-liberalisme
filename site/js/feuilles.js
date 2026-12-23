// Feuilles de l'accueil (session 28b, DECISIONS D-069) : une feuille de papier = un article de loi
// adopté. Ce fichier calcule où va chaque feuille dans chaque scène (piles, tours, tourbillon…)
// et raccorde deux scènes pour qu'une feuille garde son identité. Aucun dessin ici : fonctions
// pures, utilisées par la page et par un fil de calcul séparé. Aucune donnée par article :
// seulement les effectifs publiés dans donnees/boussole.csv et donnees/evolution.csv.
globalThis.Feuilles = (() => {
  // hasard reproductible : le même dessin à chaque visite
  const alea = (graine) => () => {
    graine = (graine + 0x6d2b79f5) | 0;
    let t = Math.imul(graine ^ (graine >>> 15), 1 | graine);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const melanger = (n, graine) => {
    const r = alea(graine);
    const p = Uint32Array.from({ length: n }, (_, i) => i);
    for (let i = n - 1; i > 0; i--) {
      const j = Math.floor(r() * (i + 1));
      [p[i], p[j]] = [p[j], p[i]];
    }
    return p;
  };

  const CHAMPS = 16; // x y z liberté | quaternion | largeur épaisseur profondeur – | r v b verso
  // `verso` : couleur de l'autre face d'une feuille de fresque, rangée dans un seul nombre (0xRRVVBB).
  // `cle` : groupe de la feuille (dizaine = domaine, unité = sens), 0 = aucun.
  // `rang` : ordre d'arrivée, de 0 (première) à 1 (dernière).
  function liasse(n) {
    const t = new Float32Array(n * CHAMPS), cles = new Uint8Array(n), rangs = new Float32Array(n);
    let k = 0;
    return {
      t, cles, rangs,
      reste: () => n - k,
      poser(x, y, z, q, l, e, p, c, rang = 0.5, cle = 0, libre = 0, verso = 0) {
        if (k >= n) return;
        const i = k * CHAMPS;
        t[i] = x; t[i + 1] = y; t[i + 2] = z; t[i + 3] = libre;
        t[i + 4] = q[0]; t[i + 5] = q[1]; t[i + 6] = q[2]; t[i + 7] = q[3];
        t[i + 8] = l; t[i + 9] = e; t[i + 10] = p;
        t[i + 12] = c[0]; t[i + 13] = c[1]; t[i + 14] = c[2]; t[i + 15] = verso;
        cles[k] = cle; rangs[k] = Math.min(1, Math.max(0, rang));
        k++;
      },
    };
  }
  const lacet = (a) => [0, Math.sin(a / 2), 0, Math.cos(a / 2)];
  function quelconque(r) { // orientation au hasard, uniforme
    const u = r(), a = 6.2832 * r(), b = 6.2832 * r(), s = Math.sqrt(1 - u), v = Math.sqrt(u);
    return [s * Math.sin(a), s * Math.cos(a), v * Math.sin(b), v * Math.cos(b)];
  }

  // Tour de feuilles : `cols` × `rangees` piles côte à côte ; `sens` −1 pour une tour suspendue.
  function empiler(b, r, nb, x, y, z, o) {
    const { cols, rangees, l, p, e, couleur, cle = 0, sens = 1, de = 0, a = 1, libre = 0 } = o;
    const cases = cols * rangees, etages = Math.max(1, Math.ceil(nb / cases));
    for (let k = 0; k < nb; k++) {
      const c = k % cases, etage = Math.floor(k / cases);
      const cx = (c % cols) - (cols - 1) / 2, cz = Math.floor(c / cols) - (rangees - 1) / 2;
      const flou = Math.min(0.05, l * 0.05);
      b.poser(x + cx * l + (r() - 0.5) * flou, y + sens * (etage + 0.5) * e, z + cz * p + (r() - 0.5) * flou,
        lacet((r() - 0.5) * 0.09), l * 0.95, e * 0.94, p * 0.95, couleur, de + ((a - de) * etage) / etages, cle, libre);
    }
  }
  // Feuilles gardées hors de vue (taille nulle) près d'un point de la scène.
  function ranger(b, r, x, y, z) {
    while (b.reste() > 0) b.poser(x + (r() - 0.5) * 2, y, z + (r() - 0.5) * 2, lacet(0), 0, 0, 0, [1, 1, 1], r());
  }

  const TYPES = {
    // une seule pile, ou un socle, et le reste en réserve
    pile(b, r, s) {
      const nb = Math.min(b.reste(), s.nb);
      empiler(b, r, nb, s.x, s.y, s.z, s);
      ranger(b, r, s.x, s.y + 0.2, s.z);
    },
    // feuilles éparpillées au sol autour d'une grande page, dégagées devant (le texte est là)
    sol(b, r, s) {
      for (let k = 0; k < s.nb; k++) {
        let x, z;
        do {
          const a = r() * 6.2832, d = 3 + 7.5 * Math.sqrt(r());
          x = d * Math.cos(a) * 1.25;
          z = d * Math.sin(a) - 1;
        } while ((Math.abs(x) < s.vide[0] && Math.abs(z) < s.vide[1]) || z > s.vide[1] + 0.2);
        b.poser(s.x + x, 0.012 + r() * 0.03, s.z + z, lacet(r() * 6.28), 0.42, 0.012, 0.58, s.couleur, Math.hypot(x, z) / 11);
      }
      ranger(b, r, s.x, 0.02, s.z);
    },
    // toutes les feuilles tournent autour de l'œil du tourbillon, où se trouve le texte
    tourbillon(b, r, s) {
      while (b.reste() > 0) {
        const vu = s.oeil * (1 + 2.6 * Math.pow(r(), 0.8)), z = -30 + r() * (30 + s.recul * 0.5);
        const d = (vu * (s.recul - z)) / s.recul, a = r() * 6.2832, k = 0.75 + 0.5 * r();
        b.poser(s.x + d * Math.cos(a), s.y + d * Math.sin(a), s.z + z, quelconque(r), 0.36 * k, 0.012, 0.5 * k,
          r() < 0.12 ? s.accent : s.couleur, r(), 0, 0.5 * Math.pow(s.oeil / vu, 0.7) * (0.8 + 0.4 * r()));
      }
    },
    // plusieurs tours : tri, domaines, sens de chaque domaine
    tours(b, r, s) {
      s.tours.forEach((t) => empiler(b, r, Math.min(t.n, b.reste()), s.x + t.x, s.y + (t.y || 0), s.z + (t.z || 0), { ...s, ...t }));
      ranger(b, r, s.x, s.y, s.z);
    },
    // une année par colonne : libéral posé sur le rail, non libéral suspendu dessous
    annees(b, r, s) {
      s.lignes.forEach((d, i) => {
        const x = s.x + (i - (s.lignes.length - 1) / 2) * s.ecart, de = (0.92 * i) / s.lignes.length, a = de + 0.08;
        empiler(b, r, d.plus, x, s.axe + s.rail, s.z, { ...s, couleur: s.accent, cle: s.cle + 3, de, a });
        empiler(b, r, d.moins, x, s.axe, s.z, { ...s, sens: -1, cle: s.cle + 1, de, a });
      });
      ranger(b, r, s.x, s.axe, s.z);
    },
    // fresque : un mur debout, une feuille par case, imprimé des deux côtés ; il se monte de bas en
    // haut. Les feuilles en trop volent autour (liberté négative).
    fresque(b, r, s) {
      const { cols, rangees, pas, recto, verso } = s, debout = [Math.SQRT1_2, 0, 0, Math.SQRT1_2];
      for (let k = 0; k < cols * rangees; k++) {
        const i = k % cols, j = Math.floor(k / cols), c = recto[k];
        b.poser(s.x + (i - (cols - 1) / 2) * pas, s.y + (rangees - j - 0.5) * pas, s.z, debout, pas * 1.03, 0.012, pas * 1.03,
          [(c >> 16) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255], 0.8 * (1 - j / rangees) + 0.06 * Math.sin(i * 0.13) + 0.14 * r(), 0, 1, verso[k]);
      }
      while (b.reste() > 0) b.poser(s.x, s.y + rangees * pas * (0.35 + 0.75 * r()), s.z, quelconque(r), 0.3, 0.012, 0.42, s.couleur, r(), 0, -0.6 - 0.8 * r());
    },
    // quelques feuilles qui tombent doucement, sans fin
    neige(b, r, s) {
      for (let k = 0; k < s.nb; k++) {
        const t = 0.7 + 0.6 * r();
        b.poser(s.x + (r() - 0.5) * s.largeur, s.y + (r() - 0.5) * s.hauteur, s.z - r() * 14, quelconque(r), 0.4 * t, 0.012, 0.56 * t,
          s.couleur, r(), 0, 0.5 + 0.7 * r());
      }
      ranger(b, r, s.x, s.y + s.hauteur * 0.6, s.z - 4);
    },
  };
  function disposer(n, spec) {
    const b = liasse(n);
    TYPES[spec.type](b, alea(17), { x: 0, y: 0, z: 0, ...spec });
    return { t: b.t, cles: b.cles, rangs: b.rangs };
  }

  // --- raccord ------------------------------------------------------------------------------
  // Range les places de `suiv` pour que la feuille i de `prec` aille vers une place voisine : même
  // groupe d'abord, puis même domaine, puis articles qui comptent, puis le reste. Découpage
  // récursif (arbre k-d) des deux nuages en parallèle.
  function partager(ids, t, axe, g, d, m) { // sélection rapide : les plus petits avant `m`
    while (g < d) {
      const pivot = t[ids[(g + d) >> 1] * CHAMPS + axe];
      let i = g, j = d;
      while (i <= j) {
        while (t[ids[i] * CHAMPS + axe] < pivot) i++;
        while (t[ids[j] * CHAMPS + axe] > pivot) j--;
        if (i <= j) { const x = ids[i]; ids[i++] = ids[j]; ids[j--] = x; }
      }
      if (m <= j) d = j;
      else if (m >= i) g = i;
      else return;
    }
  }
  function etendue(ids, t, g, d, axe) {
    let bas = Infinity, haut = -Infinity;
    for (let k = g; k <= d; k++) {
      const v = t[ids[k] * CHAMPS + axe];
      if (v < bas) bas = v;
      if (v > haut) haut = v;
    }
    return haut - bas;
  }
  function apparier(prec, suiv) {
    const n = prec.cles.length;
    const vers = new Int32Array(n).fill(-1);
    let ra = melanger(n, 5), rb = Uint32Array.from(ra);
    const relier = (a, b, g, d) => {
      if (d - g < 1) { if (d === g) vers[a[g]] = b[g]; return; }
      let axe = 0, large = -1;
      for (let k = 0; k < 3; k++) {
        const e = etendue(a, prec.t, g, d, k) + etendue(b, suiv.t, g, d, k);
        if (e > large) { large = e; axe = k; }
      }
      const m = (g + d) >> 1;
      partager(a, prec.t, axe, g, d, m);
      partager(b, suiv.t, axe, g, d, m);
      relier(a, b, g, m);
      relier(a, b, m + 1, d);
    };
    for (const cle of [(c) => c, (c) => (c / 10) | 0, (c) => (c ? 1 : 0), () => 1]) {
      const ga = new Map(), gb = new Map();
      for (const [ids, im, g] of [[ra, prec, ga], [rb, suiv, gb]])
        for (const i of ids) {
          const c = cle(im.cles[i]);
          if (c) (g.get(c) || g.set(c, []).get(c)).push(i);
        }
      const pris = new Uint8Array(n), prise = new Uint8Array(n);
      for (const [c, a] of ga) {
        const b = gb.get(c);
        if (!b) continue;
        const m = Math.min(a.length, b.length); // listes déjà mélangées : choix au hasard
        const x = Uint32Array.from(a.slice(0, m)), y = Uint32Array.from(b.slice(0, m));
        for (let k = 0; k < m; k++) { pris[x[k]] = 1; prise[y[k]] = 1; }
        relier(x, y, 0, m - 1);
      }
      ra = ra.filter((i) => !pris[i]);
      rb = rb.filter((i) => !prise[i]);
      if (!ra.length) break;
    }
    const t = new Float32Array(n * CHAMPS), cles = new Uint8Array(n), rangs = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const j = vers[i] * CHAMPS;
      for (let c = 0; c < CHAMPS; c++) t[i * CHAMPS + c] = suiv.t[j + c];
      cles[i] = suiv.cles[vers[i]];
      rangs[i] = suiv.rangs[vers[i]];
    }
    return { t, cles, rangs };
  }
  return { CHAMPS, alea, disposer, apparier };
})();

// Chargé par recit.js comme fil de calcul séparé : la page continue de défiler pendant ce temps.
if (typeof document === "undefined")
  globalThis.onmessage = ({ data }) => {
    const place = Feuilles.disposer(data.n, data.spec);
    const { t, cles, rangs } = data.prec ? Feuilles.apparier(data.prec, place) : place;
    postMessage({ no: data.no, generation: data.generation, t, cles, rangs }, [t.buffer, cles.buffer, rangs.buffer]);
  };
