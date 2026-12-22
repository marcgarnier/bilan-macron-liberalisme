// Moteur de points de l'accueil (sessions 28 et 28b, DECISIONS D-065, D-068) : un point = un
// article de loi adopté. WebGL sans bibliothèque ; aucune donnée par article : seulement les
// effectifs déjà publiés dans donnees/boussole.csv et donnees/evolution.csv.
// - chaque point garde son identité : d'une image à l'autre, il va vers une place proche et, si
//   possible, dans son propre groupe (les articles libéraux de l'économie restent les mêmes) ;
// - un passage est un vrai mouvement, lancé par le défilement mais qui va toujours au bout ; s'il
//   est interrompu, le suivant repart de la position et de la vitesse de chaque point ;
// - le fond change de couleur par un front en demi-teinte, que les points suivent.
globalThis.Points = (() => {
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
  const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  const CHAMPS = 8; // x, y, taille, opacité, r, v, b, liberté (1 = poussière qui flotte)

  // Tableau d'une image : `poser` remplit les points un à un, le reste devient poussière.
  // `cle` : groupe du point (dizaine = domaine, unité = sens), 0 = aucun.
  // `rang` : ordre d'arrivée du point, de 0 (premier) à 1 (dernier).
  function tableau(n) {
    const t = new Float32Array(n * CHAMPS), cles = new Uint8Array(n), rangs = new Float32Array(n);
    let k = 0;
    return {
      t, cles, rangs,
      reste: () => n - k,
      poser(x, y, taille, c, a, rang = 0.5, cle = 0, libre = 0) {
        if (k >= n) return;
        const i = k * CHAMPS;
        t[i] = x; t[i + 1] = y; t[i + 2] = taille; t[i + 3] = a;
        t[i + 4] = c[0]; t[i + 5] = c[1]; t[i + 6] = c[2]; t[i + 7] = libre;
        cles[k] = cle; rangs[k] = Math.min(1, Math.max(0, rang));
        k++;
      },
    };
  }
  function poussiere(b, w, h, couleur, opacite, graine, evite) {
    const r = alea(graine);
    while (b.reste() > 0) {
      let x, y, essais = 0;
      do {
        x = (r() * 1.1 - 0.05) * w;
        y = (r() * 1.1 - 0.05) * h;
      } while (evite && evite(x, y) && ++essais < 12);
      const loin = r(); // poussière proche : plus grosse et plus nette
      b.poser(x, y, 1.1 + 1.7 * loin * loin, couleur, opacite * (0.45 + 0.55 * loin), r(), 0, 1);
    }
  }

  // --- appariement ------------------------------------------------------------------------
  // Range les places de `suiv` pour que le point i de `prec` aille vers une place proche : même
  // groupe d'abord, puis même domaine, puis articles qui comptent, puis le reste. Découpage récursif (arbre k-d) des deux
  // nuages en parallèle, environ 20 ms pour 20 000 points.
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
  function etendue(ids, t, g, d) {
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (let k = g; k <= d; k++) {
      const x = t[ids[k] * CHAMPS], y = t[ids[k] * CHAMPS + 1];
      if (x < x0) x0 = x;
      if (x > x1) x1 = x;
      if (y < y0) y0 = y;
      if (y > y1) y1 = y;
    }
    return [x1 - x0, y1 - y0];
  }
  function apparier(prec, suiv) {
    const n = prec.cles.length;
    const vers = new Int32Array(n).fill(-1); // point de prec -> place de suiv
    const base = melanger(n, 5);
    let ra = base, rb = Uint32Array.from(base);
    const relier = (a, b, g, d) => {
      if (d - g < 1) { if (d === g) vers[a[g]] = b[g]; return; }
      const ea = etendue(a, prec.t, g, d), eb = etendue(b, suiv.t, g, d);
      const axe = ea[0] + eb[0] >= ea[1] + eb[1] ? 0 : 1;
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
      const j = vers[i];
      for (let c = 0; c < CHAMPS; c++) t[i * CHAMPS + c] = suiv.t[j * CHAMPS + c];
      cles[i] = suiv.cles[j];
      rangs[i] = suiv.rangs[j];
    }
    return { ...suiv, t, cles, rangs };
  }

  // --- dessin -----------------------------------------------------------------------------
  // Trajet d'un point, s de 0 à 1 : départ doux, longue arrivée, léger arc ; H prolonge la
  // vitesse qu'avait le point s'il était déjà en route. Mêmes formules dans `figer` (JS).
  const SOMMETS = `
    attribute vec4 d0; attribute vec4 d1; attribute vec4 d2; attribute vec4 c0; attribute vec4 c1; attribute vec2 h;
    uniform vec2 ecran; uniform float t, duree, temps, dpr, elan, relache, bande; uniform vec4 souris, front;
    varying vec4 couleur; varying vec3 forme; varying float cote;
    float aller(float s) { return s*s*s*(35. + s*(-105. + s*(126. + s*(-70. + s*15.)))); }
    vec2 lieu(float s) {
      float u = 1. - s; vec2 d = c0.xy - d0.xy;
      return d0.xy + d * aller(s) + d0.zw * duree * s*u*u*u + vec2(-d.y, d.x) * d1.w * 16. * s*s*u*u;
    }
    vec2 vitesse(float s) {
      float u = 1. - s; vec2 d = c0.xy - d0.xy;
      return d * 105. * s*s*u*u*u*u / duree + d0.zw * u*u*(1. - 4.*s) + vec2(-d.y, d.x) * d1.w * 32. * s*u*(1. - 2.*s) / duree;
    }
    void main() {
      float s = clamp((t - d1.z) / duree, 0., 1.), e = aller(s);
      vec2 q = lieu(s), v = vitesse(s);
      float libre = mix(d2.w, c1.w, e);
      // couleur : au passage du front s'il y en a un, sinon en début de trajet
      float k = front.w > .5 ? smoothstep(.3, .6, (front.z - distance(q, front.xy)) / bande) : smoothstep(0., .5, t);
      vec3 rvb = mix(d2.rgb, c1.rgb, k);
      // respiration : courant lent, à peine visible dans les formes, ample dans la poussière
      vec2 c = q * .0055;
      q += vec2(sin(c.y * 1.7 + temps * .37 + sin(c.x + temps * .23)), cos(c.x * 1.5 - temps * .31 + sin(c.y - temps * .19))) * (1.1 + libre * 11.);
      q += (h - .5) * relache * (5. + 14. * libre);
      q.y += elan * mix(.10, .9, libre) * (.35 + h.x);
      // souris : les points s'écartent dans son sillage, et seulement quand elle bouge
      vec2 m = q - souris.xy; float g = exp(-dot(m, m) / 5000.), allure = length(souris.zw);
      q += g * (souris.zw * .55 + normalize(m + .001) * allure * .45);
      gl_Position = vec4(q.x / ecran.x * 2. - 1., 1. - q.y / ecran.y * 2., 0., 1.);
      // reflet qui parcourt la trame ; traînée dans le sens du mouvement
      float d = mix(d1.x, c0.z, e) * (1. + .045 * (1. - libre) * sin(q.x * .012 + q.y * .008 - temps * 1.2));
      float l = min(length(v) * .0065, 13.);
      float r = d * .5 * dpr, fin = min(1., r / .55);
      r = max(r, .55);
      forme = vec3(l > .3 ? normalize(v) * l * dpr : vec2(0.), r);
      cote = 2. * (r + l * dpr) + 2.;
      gl_PointSize = cote;
      couleur = vec4(rvb, mix(d1.y, c0.w, e) * fin * fin * mix(1., .55, l / 13.));
    }`;
  const FRAGMENTS = `
    precision highp float; varying vec4 couleur; varying vec3 forme; varying float cote;
    void main() {
      vec2 p = (gl_PointCoord - .5) * cote;
      float l = dot(forme.xy, forme.xy);
      float a = couleur.a * clamp(forme.z + .5 - length(p - forme.xy * (l > .01 ? clamp(dot(p, forme.xy) / l, -1., 1.) : 0.)), 0., 1.);
      if (a < .004) discard;
      gl_FragColor = vec4(couleur.rgb * a, a);
    }`;
  // Fond : jusqu'à trois fronts superposés, au bord fait de points d'imprimerie qui grossissent.
  const FONDS = 3;
  const FOND_S = "attribute vec2 coin; void main() { gl_Position = vec4(coin, 0., 1.); }";
  const FOND_F = `
    precision highp float; uniform vec2 ecran; uniform float dpr, bande; uniform vec3 base;
    uniform vec3 ondes[${FONDS}]; uniform vec3 teintes[${FONDS}];
    void main() {
      vec2 q = vec2(gl_FragCoord.x / dpr, ecran.y - gl_FragCoord.y / dpr);
      vec2 g = mat2(.7071, .7071, -.7071, .7071) * q / 13.;
      float trame = length(fract(g) - .5);
      vec3 c = base;
      for (int i = 0; i < ${FONDS}; i++) {
        float k = clamp((ondes[i].z - distance(q, ondes[i].xy)) / bande, 0., 1.);
        c = mix(c, teintes[i], smoothstep(-.05, .05, k * .82 - trame) * step(.001, k));
      }
      gl_FragColor = vec4(c, 1.);
    }`;

  const RETARD = 0.6; // étalement des départs, en secondes
  function moteur(canvas, n) {
    const gl = canvas.getContext("webgl", { alpha: false, antialias: false, depth: false, stencil: false });
    if (!gl) return null;
    const programme = (vs, fs, uniformes, attributs) => {
      const prog = gl.createProgram();
      for (const [type, source] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
        const s = gl.createShader(type);
        gl.shaderSource(s, source);
        gl.compileShader(s);
        gl.attachShader(prog, s);
      }
      attributs.forEach((a, i) => gl.bindAttribLocation(prog, i, a));
      gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
      return { prog, u: Object.fromEntries(uniformes.map((k) => [k, gl.getUniformLocation(prog, k)])) };
    };
    const P = programme(SOMMETS, FRAGMENTS, ["ecran", "t", "duree", "temps", "dpr", "elan", "relache", "bande", "souris", "front"],
      ["d0", "d1", "d2", "c0", "c1", "h"]);
    const F = programme(FOND_S, FOND_F, ["ecran", "dpr", "bande", "base", "ondes", "teintes"], ["coin"]);
    if (!P || !F) return null;
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const r = alea(7);
    const hasard = Float32Array.from({ length: n * 2 }, r);
    const tampon = (donnees, usage) => {
      const b = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.bufferData(gl.ARRAY_BUFFER, donnees, usage);
      return b;
    };
    const DEPART = 12; // x, y, vx, vy, taille, opacité, retard, arc, r, v, b, liberté
    let dep = new Float32Array(n * DEPART), fige = new Float32Array(n * DEPART);
    const bDep = tampon(dep, gl.DYNAMIC_DRAW), bCible = tampon(n * CHAMPS * 4, gl.DYNAMIC_DRAW);
    const bHasard = tampon(hasard, gl.STATIC_DRAW);
    const bCoins = tampon(new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    let taille = [1, 1, 1], image = null, debut = 0, duree = 1, onde = null, bande = 200;
    let base = [1, 1, 1], ondes = [];

    const rayonOnde = (o, temps) => {
      const s = Math.min(1, Math.max(0, (temps - o.debut) / o.duree));
      return o.max * (s < 0.5 ? 2 * s * s : 1 - 2 * (1 - s) * (1 - s));
    };
    // État de chaque point à l'instant `temps` : le départ du prochain mouvement.
    function figer(temps) {
      const t = temps - debut, c = image.t, o = fige;
      const R = onde ? rayonOnde(onde, temps) : 0, commun = Math.min(1, t / 0.5);
      const doux = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
      for (let i = 0, a = 0, b = 0; i < n; i++, a += DEPART, b += CHAMPS) {
        const s = Math.min(1, Math.max(0, (t - dep[a + 6]) / duree)), u = 1 - s;
        const e = s * s * s * (35 + s * (-105 + s * (126 + s * (-70 + s * 15))));
        const dx = c[b] - dep[a], dy = c[b + 1] - dep[a + 1], vx = dep[a + 2], vy = dep[a + 3], arc = dep[a + 7];
        const H = duree * s * u * u * u, B = 16 * arc * s * s * u * u;
        const x = dep[a] + dx * e + vx * H - dy * B, y = dep[a + 1] + dy * e + vy * H + dx * B;
        o[a] = x;
        o[a + 1] = y;
        if (s > 0 && s < 1) {
          const e1 = (105 * s * s * u * u * u * u) / duree, H1 = u * u * (1 - 4 * s), B1 = (32 * arc * s * u * (1 - 2 * s)) / duree;
          o[a + 2] = dx * e1 + vx * H1 - dy * B1;
          o[a + 3] = dy * e1 + vy * H1 + dx * B1;
        } else {
          o[a + 2] = s ? 0 : vx;
          o[a + 3] = s ? 0 : vy;
        }
        o[a + 4] = dep[a + 4] + (c[b + 2] - dep[a + 4]) * e;
        o[a + 5] = dep[a + 5] + (c[b + 3] - dep[a + 5]) * e;
        const k = doux(onde ? ((R - Math.hypot(x - onde.x, y - onde.y)) / bande - 0.3) / 0.3 : commun);
        for (let j = 0; j < 3; j++) o[a + 8 + j] = dep[a + 8 + j] + (c[b + 4 + j] - dep[a + 8 + j]) * k;
        o[a + 11] = dep[a + 11] + (c[b + 7] - dep[a + 11]) * e;
      }
    }
    const envoyer = () => {
      gl.bindBuffer(gl.ARRAY_BUFFER, bDep);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, dep);
      gl.bindBuffer(gl.ARRAY_BUFFER, bCible);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, image.t);
    };
    return {
      dimensionner(w, h, dpr) {
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
        taille = [w, h, dpr];
        bande = Math.max(150, 0.22 * Math.min(w, h));
      },
      fond(couleur) { base = couleur; ondes = []; onde = null; },
      // Place une image sans mouvement (premier affichage, fenêtre redimensionnée).
      placer(im, temps, opacite = 1) {
        image = im;
        for (let i = 0, a = 0, b = 0; i < n; i++, a += DEPART, b += CHAMPS) {
          dep[a] = im.t[b]; dep[a + 1] = im.t[b + 1]; dep[a + 2] = dep[a + 3] = 0;
          dep[a + 4] = im.t[b + 2]; dep[a + 5] = im.t[b + 3] * opacite; dep[a + 6] = dep[a + 7] = 0;
          for (let j = 0; j < 4; j++) dep[a + 8 + j] = im.t[b + 4 + j];
        }
        if (opacite < 1) image = { ...im, t: im.t.map((v, k) => (k % CHAMPS === 3 ? v * opacite : v)) };
        debut = temps;
        duree = 0.01;
        onde = null;
        envoyer();
      },
      // Lance le passage vers `im`. `front` : { x, y, couleur } si le fond change de couleur.
      // `presse` (0 à 1) : lecteur qui défile vite, passage plus court.
      montrer(im, temps, { lent = 1, presse = 0, front = null } = {}) {
        figer(temps);
        [dep, fige] = [fige, dep];
        image = im;
        debut = temps;
        const vite = 1 - 0.4 * presse;
        duree = 1.15 * lent * vite;
        for (let i = 0, a = 0, b = 0; i < n; i++, a += DEPART, b += CHAMPS) {
          const x = dep[a], y = dep[a + 1], allure = Math.hypot(dep[a + 2], dep[a + 3]);
          const h = hasard[2 * i], libre = im.t[b + 7];
          // un point déjà en route repart sans attendre, sinon il se figerait
          dep[a + 6] = RETARD * lent * vite * Math.max(0, 1 - allure / 120) * (0.8 * (libre ? h * 0.6 : im.rangs[i]) + 0.2 * h);
          // arcs voisins semblables : les points voyagent en rubans
          dep[a + 7] = 0.2 * Math.sin(x * 0.0042 + 1.3) * Math.cos(y * 0.0051 + 0.4) + (h - 0.5) * 0.1;
        }
        onde = null;
        if (front) {
          const [w, h] = taille;
          const max = Math.hypot(Math.max(front.x, w - front.x), Math.max(front.y, h - front.y)) + bande;
          onde = { ...front, max, debut: temps, duree: 1.05 * vite };
          if (ondes.length === FONDS) base = ondes.shift().couleur;
          ondes.push(onde);
        }
        envoyer();
      },
      enMouvement: (temps) => temps - debut < duree + RETARD * 1.3 || ondes.length > 0,
      dessiner(temps, { souris, elan, relache }) {
        if (!image) return;
        const [w, h, dpr] = taille;
        const R = new Float32Array(FONDS * 3), T = new Float32Array(FONDS * 3);
        while (ondes.length && temps - ondes[0].debut > ondes[0].duree) base = ondes.shift().couleur;
        ondes.forEach((o, i) => { R.set([o.x, o.y, rayonOnde(o, temps)], 3 * i); T.set(o.couleur, 3 * i); });
        gl.viewport(0, 0, canvas.width, canvas.height);
        if (ondes.length) {
          gl.disable(gl.BLEND);
          gl.useProgram(F.prog);
          for (let i = 1; i < 6; i++) gl.disableVertexAttribArray(i);
          gl.enableVertexAttribArray(0);
          gl.bindBuffer(gl.ARRAY_BUFFER, bCoins);
          gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
          gl.uniform2f(F.u.ecran, w, h);
          gl.uniform1f(F.u.dpr, dpr);
          gl.uniform1f(F.u.bande, bande);
          gl.uniform3fv(F.u.base, base);
          gl.uniform3fv(F.u.ondes, R);
          gl.uniform3fv(F.u.teintes, T);
          gl.drawArrays(gl.TRIANGLES, 0, 3);
        } else {
          gl.clearColor(base[0], base[1], base[2], 1);
          gl.clear(gl.COLOR_BUFFER_BIT);
        }
        gl.enable(gl.BLEND);
        gl.useProgram(P.prog);
        for (const [b, nb, pas, premier] of [[bDep, 3, DEPART, 0], [bCible, 2, CHAMPS, 3]]) {
          gl.bindBuffer(gl.ARRAY_BUFFER, b);
          for (let i = 0; i < nb; i++) {
            gl.enableVertexAttribArray(premier + i);
            gl.vertexAttribPointer(premier + i, 4, gl.FLOAT, false, pas * 4, i * 16);
          }
        }
        gl.bindBuffer(gl.ARRAY_BUFFER, bHasard);
        gl.enableVertexAttribArray(5);
        gl.vertexAttribPointer(5, 2, gl.FLOAT, false, 0, 0);
        const u = P.u;
        gl.uniform2f(u.ecran, w, h);
        gl.uniform1f(u.t, temps - debut);
        gl.uniform1f(u.duree, duree);
        gl.uniform1f(u.temps, temps % 3600);
        gl.uniform1f(u.dpr, dpr);
        gl.uniform1f(u.elan, elan);
        gl.uniform1f(u.relache, relache);
        gl.uniform1f(u.bande, bande);
        gl.uniform4f(u.souris, souris.x, souris.y, souris.vx, souris.vy);
        gl.uniform4f(u.front, onde ? onde.x : 0, onde ? onde.y : 0, onde ? rayonOnde(onde, temps) : 0, onde ? 1 : 0);
        gl.drawArrays(gl.POINTS, 0, n);
      },
    };
  }

  // Cases sombres d'une source dessinée par `peindre(ctx, l, h)` sur une grille en quinconce de
  // pas `pas` : [x, y, ombre de 0 à 1], en pixels de l'écran.
  function cases(peindre, l, h, pas) {
    const cv = document.createElement("canvas");
    cv.width = Math.ceil(l);
    cv.height = Math.ceil(h);
    const ctx = cv.getContext("2d", { willReadFrequently: true });
    peindre(ctx, cv.width, cv.height);
    const px = ctx.getImageData(0, 0, cv.width, cv.height).data;
    // table des sommes : ombre moyenne d'une case en temps constant
    const L = cv.width + 1;
    const som = new Float64Array(L * (cv.height + 1));
    for (let y = 0; y < cv.height; y++) {
      let ligne = 0;
      for (let x = 0; x < cv.width; x++) {
        const i = 4 * (y * cv.width + x);
        ligne += (px[i + 3] / 255) * (1 - (px[i] + px[i + 1] + px[i + 2]) / 765);
        som[(y + 1) * L + x + 1] = som[y * L + x + 1] + ligne;
      }
    }
    const moyenne = (x, y, r) => {
      const x0 = Math.max(0, Math.round(x - r)), x1 = Math.min(cv.width, Math.round(x + r));
      const y0 = Math.max(0, Math.round(y - r)), y1 = Math.min(cv.height, Math.round(y + r));
      if (x1 <= x0 || y1 <= y0) return 0;
      return (som[y1 * L + x1] - som[y0 * L + x1] - som[y1 * L + x0] + som[y0 * L + x0]) / ((x1 - x0) * (y1 - y0));
    };
    const parcourir = (p, seuil, voir) => {
      let nb = 0;
      for (let j = 0, y = p / 2; y < h; j++, y += p * 0.866)
        for (let x = (j % 2 ? p : p / 2); x < l; x += p) {
          const v = moyenne(x, y, Math.max(1, p * 0.6));
          if (v > seuil) { nb++; if (voir) voir(x, y, v); }
        }
      return nb;
    };
    return {
      compter: (p, seuil) => parcourir(p, seuil),
      lister(p, seuil) { const o = []; parcourir(p, seuil, (x, y, v) => o.push([x, y, v])); return o; },
    };
  }
  // Pas de grille le plus fin qui donne au plus `cible` cases.
  function ajuster(lire, cible, seuil) {
    // premier essai estimé sur une grille large : le nombre de cases varie comme 1/pas²
    const estime = 6 * Math.sqrt(lire.compter(6, seuil) / cible);
    let bas = Math.max(1.2, estime * 0.85), haut = Math.min(14, estime * 1.15);
    if (lire.compter(haut, seuil) > cible) haut = 14;
    if (lire.compter(bas, seuil) <= cible) bas = 1.2;
    for (let k = 0; k < 9; k++) {
      const m = (bas + haut) / 2;
      if (lire.compter(m, seuil) > cible) bas = m;
      else haut = m;
    }
    return [lire.lister(haut, seuil), haut];
  }

  // --- les images -------------------------------------------------------------------------
  // Portrait en points d'encre, sur un disque de points bleus.
  function portrait(n, w, h, zone, img, c) {
    const b = tableau(n);
    const ech = Math.min(zone.l / img.naturalWidth, zone.h / img.naturalHeight);
    const l = img.naturalWidth * ech, ht = img.naturalHeight * ech;
    const x0 = zone.x + (zone.l - l) / 2, y0 = zone.y + zone.h - ht;
    const lire = cases((ctx, a, d) => { ctx.imageSmoothingQuality = "medium"; ctx.drawImage(img, 0, 0, a, d); }, l, ht);
    const [encre, pas] = ajuster(lire, Math.round(n * 0.82), 0.1);
    const libres = n - encre.length;
    const R = Math.min(l, ht) * 0.5, cx = x0 + l / 2, cy = y0 + ht * 0.5;
    const nb = Math.min(libres, 900), pb = Math.sqrt((Math.PI * R * R) / nb / 0.866);
    for (let j = 0, y = cy - R; y < cy + R; j++, y += pb * 0.866)
      for (let x = cx - R + (j % 2 ? pb / 2 : 0); x < cx + R; x += pb)
        if ((x - cx) ** 2 + (y - cy) ** 2 < R * R && b.reste() > encre.length) b.poser(x, y, pb * 0.34, c.trame, 0.9, 0.35 + 0.4 * Math.hypot(x - cx, y - cy) / R);
    const r = alea(11);
    while (b.reste() > encre.length) b.poser(r() * w, r() * h, 1.3, c.encre, 0.16, r(), 0, 1);
    const m = melanger(encre.length, 3);
    for (const i of m) {
      const [x, y, v] = encre[i];
      // le visage se forme à partir du regard
      b.poser(x0 + x, y0 + y, pas * 1.26 * Math.sqrt(Math.min(1, v * 1.15)), c.encre, 1, Math.hypot(x - l * 0.5, y - ht * 0.36) / (0.75 * ht));
    }
    return b;
  }
  // Un mot en très grand, fait de points.
  function mot(n, w, h, zone, texte, police, c) {
    const b = tableau(n);
    const essai = document.createElement("canvas").getContext("2d");
    essai.font = `900 100px ${police}`;
    const corps = Math.min((zone.l / essai.measureText(texte).width) * 100, zone.h * 1.3);
    essai.font = `900 ${corps}px ${police}`;
    const me = essai.measureText(texte);
    const l = me.width, ht = me.actualBoundingBoxAscent + me.actualBoundingBoxDescent;
    const x0 = zone.x + (zone.l - l) / 2, y0 = zone.y + (zone.h - ht) / 2;
    const lire = cases((ctx) => { ctx.font = essai.font; ctx.fillStyle = "#000"; ctx.fillText(texte, 0, me.actualBoundingBoxAscent); }, l, ht);
    const [pts, pas] = ajuster(lire, Math.round(n * 0.7), 0.5);
    pts.forEach(([x, y]) => b.poser(x0 + x, y0 + y, pas * 1.04, c.encre, 1, (0.85 * x) / l + (0.15 * y) / ht)); // écrit de gauche à droite
    poussiere(b, w, h, c.encre, 0.35, 22);
    return b;
  }
  // Tous les articles, dispersés, en laissant libre la zone du texte.
  function champ(n, w, h, c, opacite, evite) {
    const b = tableau(n);
    poussiere(b, w, h, c.encre, opacite, 32, evite);
    return b;
  }
  // Nuage d'où naît la première image : la même, dilatée et brouillée autour de son centre.
  function nuage(im, w, h) {
    const t = Float32Array.from(im.t), r = alea(61);
    let cx = 0, cy = 0, m = 0;
    for (let i = 0; i < t.length; i += CHAMPS) if (!t[i + 7]) { cx += t[i]; cy += t[i + 1]; m++; }
    cx = m ? cx / m : w / 2;
    cy = m ? cy / m : h / 2;
    for (let i = 0; i < t.length; i += CHAMPS) {
      const k = 1.15 + 0.5 * r(), a = r() * 6.2832, d = 70 * Math.sqrt(r());
      t[i] = cx + (t[i] - cx) * k + d * Math.cos(a);
      t[i + 1] = cy + (t[i + 1] - cy) * k + d * Math.sin(a);
    }
    return { ...im, t };
  }
  const rayon = (nb, pas) => pas * 0.5642 * Math.sqrt(nb) + pas * 0.5;
  // Disques d'aire proportionnelle au nombre d'articles (un point = un article, même densité).
  function disques(n, w, h, zone, groupes, c, pasFixe) {
    const b = tableau(n);
    const vides = pasFixe ? Math.max(0.14 * zone.l, 72) : 0.05 * zone.l; // place pour les étiquettes des petits disques
    const largeur = (p) => groupes.reduce((s, g) => s + 2 * rayon(g.n, p), 0) + vides * (groupes.length - 1);
    let bas = 0.5, haut = 16;
    for (let k = 0; k < 24; k++) {
      const m = (bas + haut) / 2;
      if (largeur(m) > zone.l || Math.max(...groupes.map((g) => 2 * rayon(g.n, m))) > zone.h * 0.82) haut = m;
      else bas = m;
    }
    const pas = pasFixe || bas;
    let x = zone.x + (zone.l - largeur(pas)) / 2;
    const cy = zone.y + zone.h * 0.46;
    const reperes = [];
    groupes.forEach((g, no) => {
      const R = rayon(g.n, pas);
      x += R;
      for (let i = 0; i < g.n; i++) {
        const r = pas * 0.5642 * Math.sqrt(i + 0.5), a = i * 2.39996323;
        b.poser(x + r * Math.cos(a), cy + r * Math.sin(a), pas * 0.96, g.couleur, g.opacite, 0.18 * no + 0.6 * Math.sqrt(i / g.n), g.cle);
      }
      reperes.push({ x, y: cy + R + 14, texte: g.texte, valeur: g.valeur, cx: x, cy, cle: g.cle });
      x += R + vides;
    });
    poussiere(b, w, h, c.encre, 0.1, 42);
    return { ...b, reperes, pas };
  }
  // Une colonne par année : libéral au-dessus de l'axe, non libéral au-dessous.
  function annees(n, w, h, zone, lignes, c, domaine) {
    const b = tableau(n);
    const col = zone.l / lignes.length, large = col * 0.74;
    const hauteur = (nb, p) => Math.ceil(nb / Math.max(1, Math.floor(large / p))) * p;
    let bas = 0.8, haut = 14;
    const place = zone.h - 56;
    for (let k = 0; k < 24; k++) {
      const m = (bas + haut) / 2;
      const tot = Math.max(...lignes.map((d) => hauteur(d.plus, m))) + Math.max(...lignes.map((d) => hauteur(d.moins, m)));
      if (tot > place || m > large) haut = m;
      else bas = m;
    }
    const pas = bas, parLigne = Math.max(1, Math.floor(large / pas));
    const haute = Math.max(...lignes.map((d) => hauteur(d.plus, pas)));
    const basse = Math.max(...lignes.map((d) => hauteur(d.moins, pas)));
    const axe = zone.y + (zone.h - (haute + basse + 28)) / 2 + haute;
    const reperes = [];
    lignes.forEach((d, i) => {
      const rang = (k) => (0.7 * i) / lignes.length + (0.3 * Math.floor(k / parLigne) * pas) / Math.max(haute, basse); // colonne après colonne
      const x0 = zone.x + i * col + (col - parLigne * pas) / 2 + pas / 2;
      for (let k = 0; k < d.plus; k++)
        b.poser(x0 + (k % parLigne) * pas, axe - pas / 2 - Math.floor(k / parLigne) * pas, pas * 0.94, c.accent, 1, rang(k), domaine + 3);
      for (let k = 0; k < d.moins; k++)
        b.poser(x0 + (k % parLigne) * pas, axe + 28 + pas / 2 + Math.floor(k / parLigne) * pas, pas * 0.94, c.encre, 1, rang(k), domaine + 1);
      reperes.push({ x: zone.x + (i + 0.5) * col, y: axe + 5, texte: col < 44 ? `’${d.annee.slice(2)}` : d.annee });
    });
    reperes.push({ x: zone.x + zone.l / 2, y: axe - haute - 30, texte: "↑ sens libéral" });
    reperes.push({ x: zone.x + zone.l / 2, y: axe + 36 + basse, texte: "sens non libéral ↓" });
    poussiere(b, w, h, c.encre, 0.1, 52);
    return { ...b, reperes };
  }
  return { moteur, apparier, nuage, portrait, mot, champ, disques, annees, rgb };
})();
// Chargé par recit.js comme fil de calcul séparé : il raccorde deux images sans gêner le défilement.
if (typeof document === "undefined")
  onmessage = ({ data }) => {
    const { t, cles, rangs } = Points.apparier(data.prec, data.suiv);
    postMessage({ no: data.no, generation: data.generation, t, cles, rangs }, [t.buffer, cles.buffer, rangs.buffer]);
  };
