// Moteur de points de l'accueil (session 28, DECISIONS D-065) : un point = un article de loi
// adopté. Les mêmes points passent d'une image à l'autre (portrait, mot, champ, disques,
// années). WebGL sans bibliothèque ; aucune donnée par article : seulement les effectifs déjà
// publiés dans donnees/boussole.csv et donnees/evolution.csv.
window.Points = (() => {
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
  const CHAMPS = 7; // x, y, taille, r, v, b, opacité

  // Tableau d'une image : `poser` remplit les points un à un, le reste devient poussière.
  function tableau(n, graine) {
    const t = new Float32Array(n * CHAMPS);
    const ordre = graine === null ? null : melanger(n, graine);
    let k = 0;
    return {
      t,
      reste: () => n - k,
      poser(x, y, taille, c, a) {
        if (k >= n) return;
        t.set([x, y, taille, c[0], c[1], c[2], a], (ordre ? ordre[k] : k) * CHAMPS);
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
      b.poser(x, y, 1.2 + r() * 1.4, couleur, opacite * (0.5 + r() * 0.5));
    }
  }

  const SOMMETS = `
    attribute vec3 a0; attribute vec4 c0; attribute vec3 a1; attribute vec4 c1; attribute vec2 h;
    uniform vec2 ecran; uniform float p, temps, dpr; uniform vec3 souris; varying vec4 couleur;
    void main() {
      float t = clamp((p - h.x * 0.4) / 0.6, 0.0, 1.0);
      t = t * t * (3.0 - 2.0 * t);
      vec2 q = mix(a0.xy, a1.xy, t);
      float ang = h.y * 6.2832;
      q += sin(3.1416 * t) * (30.0 + 110.0 * h.x) * vec2(cos(ang), sin(ang));
      q += 0.7 * vec2(sin(temps * 0.9 + ang), cos(temps * 0.7 + ang * 1.7));
      vec2 e = q - souris.xy; float d = length(e);
      q += souris.z * (e / max(d, 1.0)) * 34.0 * exp(-d * d / 3600.0);
      gl_Position = vec4(q.x / ecran.x * 2.0 - 1.0, 1.0 - q.y / ecran.y * 2.0, 0.0, 1.0);
      gl_PointSize = max(1.0, mix(a0.z, a1.z, t) * dpr + 1.0);
      couleur = mix(c0, c1, t);
    }`;
  const FRAGMENTS = `
    precision mediump float; varying vec4 couleur;
    void main() {
      float d = length(gl_PointCoord - 0.5);
      float a = couleur.a * (1.0 - smoothstep(0.36, 0.5, d));
      gl_FragColor = vec4(couleur.rgb * a, a);
    }`;

  function moteur(canvas, n) {
    const gl = canvas.getContext("webgl", { alpha: true, antialias: false, premultipliedAlpha: true });
    if (!gl) return null;
    const prog = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, SOMMETS], [gl.FRAGMENT_SHADER, FRAGMENTS]]) {
      const s = gl.createShader(type);
      gl.shaderSource(s, source);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) return null;
      gl.attachShader(prog, s);
    }
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
    gl.useProgram(prog);
    const u = Object.fromEntries(["ecran", "p", "temps", "dpr", "souris"].map((k) => [k, gl.getUniformLocation(prog, k)]));
    const at = Object.fromEntries(["a0", "c0", "a1", "c1", "h"].map((k) => [k, gl.getAttribLocation(prog, k)]));
    Object.values(at).forEach((i) => gl.enableVertexAttribArray(i));
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const r = alea(7);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, Float32Array.from({ length: n * 2 }, r), gl.STATIC_DRAW);
    gl.vertexAttribPointer(at.h, 2, gl.FLOAT, false, 0, 0);
    let tampons = [];
    let taille = [1, 1, 1];
    const lier = (tampon, a, c) => {
      gl.bindBuffer(gl.ARRAY_BUFFER, tampon);
      gl.vertexAttribPointer(a, 3, gl.FLOAT, false, CHAMPS * 4, 0);
      gl.vertexAttribPointer(c, 4, gl.FLOAT, false, CHAMPS * 4, 12);
    };
    return {
      dimensionner(w, h) {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
        gl.viewport(0, 0, canvas.width, canvas.height);
        taille = [w, h, dpr];
      },
      charger(images) {
        tampons.forEach((t) => gl.deleteBuffer(t));
        tampons = images.map((im) => {
          const t = gl.createBuffer();
          gl.bindBuffer(gl.ARRAY_BUFFER, t);
          gl.bufferData(gl.ARRAY_BUFFER, im, gl.STATIC_DRAW);
          return t;
        });
      },
      dessiner(i, j, p, temps, souris) {
        if (!tampons.length) return;
        lier(tampons[i], at.a0, at.c0);
        lier(tampons[j], at.a1, at.c1);
        gl.uniform2f(u.ecran, taille[0], taille[1]);
        gl.uniform1f(u.dpr, taille[2]);
        gl.uniform1f(u.p, p);
        gl.uniform1f(u.temps, temps);
        gl.uniform3f(u.souris, souris.x, souris.y, souris.force);
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT);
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
    return (p, seuil) => {
      const o = [];
      for (let j = 0, y = p / 2; y < h; j++, y += p * 0.866) {
        for (let x = (j % 2 ? p : p / 2); x < l; x += p) {
          const v = moyenne(x, y, Math.max(1, p * 0.6));
          if (v > seuil) o.push([x, y, v]);
        }
      }
      return o;
    };
  }
  // Pas de grille le plus fin qui donne au plus `cible` cases.
  function ajuster(lire, cible, seuil) {
    let bas = 1.2, haut = 14;
    for (let k = 0; k < 14; k++) {
      const m = (bas + haut) / 2;
      if (lire(m, seuil).length > cible) bas = m;
      else haut = m;
    }
    return [lire(haut, seuil), haut];
  }

  // --- les images -------------------------------------------------------------------------
  // Portrait en points d'encre, sur un disque de points bleus.
  function portrait(n, w, h, zone, img, c) {
    const b = tableau(n, null);
    const ech = Math.min(zone.l / img.naturalWidth, zone.h / img.naturalHeight);
    const l = img.naturalWidth * ech, ht = img.naturalHeight * ech;
    const x0 = zone.x + (zone.l - l) / 2, y0 = zone.y + zone.h - ht;
    const lire = cases((ctx, a, d) => { ctx.imageSmoothingQuality = "high"; ctx.drawImage(img, 0, 0, a, d); }, l, ht);
    const [encre, pas] = ajuster(lire, Math.round(n * 0.82), 0.1);
    const libres = n - encre.length;
    const R = Math.min(l, ht) * 0.5, cx = x0 + l / 2, cy = y0 + ht * 0.5;
    const nb = Math.min(libres, 900), pb = Math.sqrt((Math.PI * R * R) / nb / 0.866);
    for (let j = 0, y = cy - R; y < cy + R; j++, y += pb * 0.866)
      for (let x = cx - R + (j % 2 ? pb / 2 : 0); x < cx + R; x += pb)
        if ((x - cx) ** 2 + (y - cy) ** 2 < R * R && b.reste() > encre.length) b.poser(x, y, pb * 0.34, c.trame, 0.9);
    const r = alea(11);
    while (b.reste() > encre.length) b.poser(r() * w, r() * h, 1.3, c.encre, 0.16);
    const m = melanger(encre.length, 3);
    for (const i of m) {
      const [x, y, v] = encre[i];
      b.poser(x0 + x, y0 + y, pas * 1.28 * Math.sqrt(Math.min(1, v * 1.15)), c.encre, 1);
    }
    return b.t;
  }
  // Un mot en très grand, fait de points.
  function mot(n, w, h, zone, texte, police, c) {
    const b = tableau(n, 21);
    const essai = document.createElement("canvas").getContext("2d");
    essai.font = `900 100px ${police}`;
    const corps = Math.min((zone.l / essai.measureText(texte).width) * 100, zone.h * 1.3);
    essai.font = `900 ${corps}px ${police}`;
    const me = essai.measureText(texte);
    const l = me.width, ht = me.actualBoundingBoxAscent + me.actualBoundingBoxDescent;
    const x0 = zone.x + (zone.l - l) / 2, y0 = zone.y + (zone.h - ht) / 2;
    const lire = cases((ctx) => { ctx.font = essai.font; ctx.fillStyle = "#000"; ctx.fillText(texte, 0, me.actualBoundingBoxAscent); }, l, ht);
    const [pts, pas] = ajuster(lire, Math.round(n * 0.7), 0.5);
    pts.forEach(([x, y]) => b.poser(x0 + x, y0 + y, pas * 0.86, c.encre, 1));
    poussiere(b, w, h, c.encre, 0.35, 22);
    return b.t;
  }
  // Tous les articles, dispersés, en laissant libre la zone du texte.
  function champ(n, w, h, c, opacite, evite) {
    const b = tableau(n, 31);
    poussiere(b, w, h, c.encre, opacite, 32, evite);
    return b.t;
  }
  const rayon = (nb, pas) => pas * 0.5642 * Math.sqrt(nb) + pas * 0.5;
  // Disques d'aire proportionnelle au nombre d'articles (un point = un article, même densité).
  function disques(n, w, h, zone, groupes, c, pasFixe) {
    const b = tableau(n, 41);
    const vides = pasFixe ? Math.max(0.14 * zone.l, 72) : 0.05 * zone.l; // place pour les étiquettes des petits disques
    const etendue = (p) => groupes.reduce((s, g) => s + 2 * rayon(g.n, p), 0) + vides * (groupes.length - 1);
    let bas = 0.5, haut = 16;
    for (let k = 0; k < 24; k++) {
      const m = (bas + haut) / 2;
      if (etendue(m) > zone.l || Math.max(...groupes.map((g) => 2 * rayon(g.n, m))) > zone.h * 0.82) haut = m;
      else bas = m;
    }
    const pas = pasFixe || bas;
    let x = zone.x + (zone.l - etendue(pas)) / 2;
    const cy = zone.y + zone.h * 0.46;
    const reperes = [];
    for (const g of groupes) {
      const R = rayon(g.n, pas);
      x += R;
      for (let i = 0; i < g.n; i++) {
        const r = pas * 0.5642 * Math.sqrt(i + 0.5), a = i * 2.39996323;
        b.poser(x + r * Math.cos(a), cy + r * Math.sin(a), pas * 0.74, g.couleur, g.opacite);
      }
      reperes.push({ x, y: cy + R + 14, texte: g.texte, valeur: g.valeur });
      x += R + vides;
    }
    poussiere(b, w, h, c.encre, 0.1, 42);
    return { t: b.t, reperes, pas };
  }
  // Une colonne par année : libéral au-dessus de l'axe, non libéral au-dessous.
  function annees(n, w, h, zone, lignes, c) {
    const b = tableau(n, 51);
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
      const x0 = zone.x + i * col + (col - parLigne * pas) / 2 + pas / 2;
      for (let k = 0; k < d.plus; k++)
        b.poser(x0 + (k % parLigne) * pas, axe - pas / 2 - Math.floor(k / parLigne) * pas, pas * 0.76, c.accent, 1);
      for (let k = 0; k < d.moins; k++)
        b.poser(x0 + (k % parLigne) * pas, axe + 28 + pas / 2 + Math.floor(k / parLigne) * pas, pas * 0.76, c.encre, 1);
      reperes.push({ x: zone.x + (i + 0.5) * col, y: axe + 5, texte: col < 44 ? `’${d.annee.slice(2)}` : d.annee });
    });
    reperes.push({ x: zone.x + zone.l / 2, y: axe - haute - 30, texte: "↑ sens libéral" });
    reperes.push({ x: zone.x + zone.l / 2, y: axe + 36 + basse, texte: "sens non libéral ↓" });
    poussiere(b, w, h, c.encre, 0.1, 52);
    return { t: b.t, reperes };
  }
  return { moteur, portrait, mot, champ, disques, annees, rgb };
})();
