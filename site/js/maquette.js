// Moteur de l'accueil (session 28b, DECISIONS D-069) : une maquette en trois dimensions, au rendu
// imprimé (traits d'encre, ombres en trame de points). WebGL 2, sans bibliothèque.
// - les feuilles (une par article) : position calculée par la carte graphique, une fois par image ;
// - les objets (presse, tampon, train…) : formes simples posées à chaque image par js/decors.js ;
// - une caméra à ressort : on peut l'interrompre à tout moment sans saut.
// Sans WebGL 2, `moteur` rend null et la page simple reste en place.
globalThis.Maquette = (() => {
  const { CHAMPS } = globalThis.Feuilles;
  const PAS = 48; // écart entre deux scènes voisines (multiple de 4 : les repères au sol se suivent)
  const FOCALE = 1 / Math.tan((28 * Math.PI) / 360); // champ étroit : effet maquette
  const SOLEIL = [-0.42, 0.78, 0.46];
  const borner = (x, a, b) => Math.min(b, Math.max(a, x));
  const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  const meler = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);

  // --- matrices 4 × 4, rangées par colonnes ---
  const produit = (a, b) => {
    const r = new Float32Array(16);
    for (let c = 0; c < 4; c++)
      for (let l = 0; l < 4; l++)
        r[c * 4 + l] = a[l] * b[c * 4] + a[4 + l] * b[c * 4 + 1] + a[8 + l] * b[c * 4 + 2] + a[12 + l] * b[c * 4 + 3];
    return r;
  };
  const croix = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const unite = (a) => { const n = Math.hypot(...a) || 1; return a.map((v) => v / n); };
  const scalaire = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  function regarder(oeil, cible) {
    const z = unite(oeil.map((v, i) => v - cible[i])), x = unite(croix([0, 1, 0], z)), y = croix(z, x);
    return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0,
      -scalaire(x, oeil), -scalaire(y, oeil), -scalaire(z, oeil), 1]);
  }

  // --- formes de base, dans un cube de côté 1 centré sur l'origine ---
  // position (3), normale (3), normale lissée pour le contour (3)
  function formes() {
    const maille = () => { const v = [], i = []; return { v, i, s: (p, n, l) => (v.push(...p, ...n, ...unite(l || p)), v.length / 9 - 1) }; };
    const face = (m, pts, n, l) => {
      const k = pts.map((p) => m.s(p, n, l));
      for (let j = 1; j < k.length - 1; j++) m.i.push(k[0], k[j], k[j + 1]);
    };
    const normale = (p) => unite(croix(p[1].map((v, i) => v - p[0][i]), p[2].map((v, i) => v - p[0][i])));
    const plane = (m, pts) => face(m, pts, normale(pts));
    // tronc de cône à `k` côtés : cylindre, piquet, pyramide
    const tronc = (k, bas, haut) => {
      const m = maille(), pt = (a, r, y) => [Math.cos(a) * r, y, Math.sin(a) * r], ang = (j) => (-2 * Math.PI * j) / k;
      for (let j = 0; j < k; j++) {
        const a = ang(j), b = ang(j + 1), p = [pt(a, bas, -0.5), pt(b, bas, -0.5), pt(b, haut, 0.5), pt(a, haut, 0.5)];
        const q = [a, b, b, a].map((x, i) => m.s(p[i], unite([Math.cos(x), bas - haut, Math.sin(x)])));
        m.i.push(q[0], q[1], q[2], q[0], q[2], q[3]);
      }
      const tour = [...Array(k).keys()].map(ang);
      if (haut > 0) face(m, tour.map((a) => pt(a, haut, 0.5)), [0, 1, 0]);
      face(m, tour.map((a) => pt(a, bas, -0.5)).reverse(), [0, -1, 0]);
      return m;
    };
    const boite = maille();
    for (const [n, u, v] of [[[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[0, 1, 0], [0, 0, 1], [1, 0, 0]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]]])
      for (const s of [1, -1]) {
        const coins = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => n.map((x, i) => (x * s + u[i] * a + v[i] * b) / 2));
        face(boite, s > 0 ? coins : coins.reverse(), n.map((x) => x * s));
      }
    const boule = maille(), M = 20, P = 12;
    for (let j = 0; j <= P; j++)
      for (let k = 0; k <= M; k++) {
        const a = (Math.PI * j) / P, b = (2 * Math.PI * k) / M, n = [Math.sin(a) * Math.cos(b), Math.cos(a), Math.sin(a) * Math.sin(b)];
        boule.s(n.map((x) => x / 2), n);
        if (j < P && k < M) { const o = j * (M + 1) + k; boule.i.push(o, o + 1, o + M + 2, o, o + M + 2, o + M + 1); }
      }
    const toit = maille(); // faîte le long de z
    const A = [-0.5, -0.5, 0.5], B = [0.5, -0.5, 0.5], C = [0, 0.5, 0.5], D = [-0.5, -0.5, -0.5], E = [0.5, -0.5, -0.5], F = [0, 0.5, -0.5];
    [[A, B, C], [E, D, F], [B, E, F, C], [D, A, C, F], [D, E, B, A]].forEach((p) => plane(toit, p));
    const roue = maille(), DENTS = 10, prof = []; // roue dentée, axe z
    for (let j = 0; j < DENTS; j++)
      for (const [f, r] of [[0, 0.39], [0.22, 0.39], [0.32, 0.5], [0.68, 0.5], [0.78, 0.39]]) {
        const a = (2 * Math.PI * (j + f)) / DENTS;
        prof.push([Math.cos(a) * r, Math.sin(a) * r]);
      }
    for (let j = 0; j < prof.length; j++) {
      const [a, b] = [prof[j], prof[(j + 1) % prof.length]];
      plane(roue, [[...a, 0.5], [...a, -0.5], [...b, -0.5], [...b, 0.5]]);
      face(roue, [[0, 0, 0.5], [...a, 0.5], [...b, 0.5]], [0, 0, 1]);
      face(roue, [[0, 0, -0.5], [...b, -0.5], [...a, -0.5]], [0, 0, -1]);
    }
    const avion = maille(); // avion en papier, nez vers +z : deux ailes et une quille, épaisses d'un rien
    const nez = [0, 0, 0.5];
    for (const [g, d, bas] of [[[-0.5, 0.12, -0.5], [-0.06, 0.04, -0.5], 0], [[0.06, 0.04, -0.5], [0.5, 0.12, -0.5], 0], [[0, -0.28, -0.42], [0, 0.04, -0.5], 1]]) {
      plane(avion, bas ? [nez, g, d] : [nez, d, g]);
      plane(avion, bas ? [nez, d, g] : [nez, g, d]);
    }
    return { boite, cylindre: tronc(30, 0.5, 0.5), piquet: tronc(20, 0.5, 0.2), cone: tronc(20, 0.5, 0), boule, toit, roue, avion };
  }

  // --- programmes ---------------------------------------------------------------------------
  const TETE = "#version 300 es\nprecision highp float; precision highp int; precision highp sampler2DShadow;\n";
  const RIEN = `${TETE}void main() {}`;
  // État d'une feuille à l'instant uTemps ; écrit dans un tampon relu par tous les dessins.
  const CALCUL = `${TETE}
  layout(location=0) in vec4 aB0; layout(location=1) in vec4 aB1; layout(location=2) in vec4 aB2; layout(location=3) in vec4 aB3;
  layout(location=4) in vec4 aS0; layout(location=5) in vec4 aS1; layout(location=6) in vec4 aS2; layout(location=7) in vec4 aS3; layout(location=8) in vec4 aS4;
  layout(location=9) in float aRang;
  uniform float uTemps, uDebut; uniform vec3 uDecal; uniform vec3 uRythme; uniform int uMode; uniform vec4 uM;
  uniform vec4 uChoc; uniform vec3 uBal; uniform vec4 uPassage;
  uniform vec3 uDoigt[32], uVague[3]; uniform int uNbDoigts, uNbVagues; uniform float uFace; // x, y, instant
  out vec4 oPos, oQuat, oTaille, oCouleur, oVitesse;
  float h1(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
  vec4 qm(vec4 a, vec4 b) { return vec4(a.w * b.xyz + b.w * a.xyz + cross(a.xyz, b.xyz), a.w * b.w - dot(a.xyz, b.xyz)); }
  vec4 autour(vec3 a, float t) { return vec4(a * sin(t * .5), cos(t * .5)); }
  vec3 couleurDe(float n) { return vec3(floor(n / 65536.), mod(floor(n / 256.), 256.), mod(n, 256.)) / 255.; }
  void but(float t, float id, vec3 ax, out vec3 p, out vec4 q, out vec3 l, out vec4 c) {
    p = aB0.xyz; q = aB1; l = aB2.xyz; c = vec4(aB3.xyz, 0.);
    float f = aB0.w;
    if (uMode == 1) { // tourbillon autour de l'axe de la caméra
      float a = f * t, c = cos(a), s = sin(a);
      p.xy = uM.xy + mat2(c, s, -s, c) * (p.xy - uM.xy);
      q = qm(autour(ax, t * (.35 + f)), q);
    } else if (uMode == 2 && f > 0.) { // chute lente, sans fin
      float H = uM.y - uM.x, u = mod(p.y - uM.x - f * t, H);
      p.y = uM.x + u;
      p.x += sin(t * f * .9 + id) * .55;
      l *= smoothstep(0., 1.4, u) * smoothstep(0., 1.4, H - u);
      q = qm(autour(ax, t * f * .8), q);
    } else if (uMode == 4 && f > 0.) { // fresque : le vent la fait onduler, vagues et doigt retournent les feuilles
      float tours = uFace, g = 0.;
      for (int i = 0; i < uNbVagues; i++) {
        float a = clamp((t - uVague[i].z - distance(p.xy, uVague[i].xy) / 8.) / .8, 0., 1.);
        a = a * a * (3. - 2. * a);
        tours += a;
        p.z += sin(a * 3.14159) * .8;
      }
      for (int i = 0; i < uNbDoigts; i++) {
        float d = distance(p.xy, uDoigt[i].xy), a = t - uDoigt[i].z - d * .12;
        g = max(g, smoothstep(0., .4, a) * (1. - smoothstep(2.6, 3.4, a)) * smoothstep(1.15, .85, d));
      }
      tours += g;
      p.z += sin(g * 3.14159) * .45 + .15 * sin(aB0.x * .8 + t * 1.3) + .1 * sin(aB0.y * 1.1 - t * .9);
      float phi = tours * 3.14159265;
      if (cos(phi) < 0.) c.xyz = couleurDe(aB3.w);
      c.w = 1.;
      q = qm(autour(vec3(0., 1., 0.), phi + .16 * sin(aB0.x * .8 + aB0.y * .5 + t * 1.3)), q);
    } else if (uMode == 4) { // les feuilles en trop tournent autour, comme des oiseaux
      float a = t * f + id * 2.4;
      p += vec3(cos(a) * (6.5 + 2.5 * h1(id)), sin(a * 1.7) * .9, sin(a) * 4.);
      q = qm(autour(ax, t * 1.2 + id), q);
    } else if (uMode == 3 && f != 0.) p.y += sign(f) * uBal[int(abs(f) + .5) - 1]; // plateaux de balance
  }
  void etat(float t, out vec3 p, out vec4 q, out vec3 l, out vec4 c) {
    float id = float(gl_InstanceID), r = h1(id + .37), r2 = h1(id + 7.1), r3 = h1(id + 3.3);
    vec3 ax = normalize(vec3(r - .5, r2 - .5, r3 - .5) + 1e-4);
    vec3 p1, l1; vec4 q1, c1;
    but(t, id, ax, p1, q1, l1, c1);
    float tr = t - uDebut, att = aRang * uRythme.y + r2 * .22, D = uRythme.x * (.8 + .4 * r);
    // en attendant son tour, la feuille continue sur son élan
    float w = clamp(tr, 0., att);
    vec3 p0 = aS0.xyz + uDecal + aS4.xyz * (1. - exp(-2.5 * w)) / 2.5, v = aS4.xyz * exp(-2.5 * w) * D / 1.5;
    float s = clamp((tr - att) / D, 0., 1.), k = 1. - pow(1. - s, 1.5), e = k * k * (3. - 2. * k);
    float b = 16. * k * k * (1. - k) * (1. - k), loin = step(.4, distance(p0, p1));
    vec3 onde = vec3(sin(r3 * 6.28 + k * 5.), .7 + 1.1 * r, cos(r3 * 6.28 + k * 4.)) * vec3(.55, 1., .55);
    p = p0 * (1. - e) + v * (k * k * k - 2. * k * k + k) + p1 * e + onde * uRythme.z * b * loin;
    if (uPassage.w > .5 && loin > .5 && l1.x > 0.) { // par la trémie de la machine, puis par un tapis
      vec3 T = uPassage.xyz;
      float cote = sign(p1.x - T.x);
      if (s < .5) {
        float a = s * 2., f = a * a * (3. - 2. * a);
        p = mix(p0 + v * (a - f), T + vec3(r - .5, 0., r2 - .5) * .7, f) + onde * uRythme.z * 16. * a * a * (1. - a) * (1. - a) * .6;
      } else {
        float a = s * 2. - 1., f = a * a * (3. - 2. * a);
        vec3 E = T + vec3(cote * 1.3, -2.5, (r - .5) * .9);
        p = vec3(mix(E.x, p1.x, 1. - (1. - a) * (1. - a)), mix(E.y, p1.y, f) + sin(a * 3.14159) * (.5 + p1.y * .28), mix(E.z, p1.z, f));
      }
    }
    vec4 q0 = dot(aS1, q1) < 0. ? -aS1 : aS1;
    q = normalize(mix(q0, q1, e));
    q = qm(q, autour(ax, 6.283185 * floor(1. + 2. * r) * e * loin)); // tours entiers : départ et arrivée exacts
    l = mix(aS2.xyz, l1, smoothstep(.05, .7, k));
    c = mix(aS3, c1, smoothstep(.15, .8, k)); // c.w : couleur à plat, sans trame (fresque)
    // onde de choc au sol : les feuilles sautent l'une après l'autre
    float d = distance(p.xz, uChoc.xy), a = (uChoc.z - d / 13.) / .75;
    if (a > 0. && a < 1. && uMode != 4) {
      float g = sin(a * 3.14159) * uChoc.w * exp(-d * .13);
      p.y += g * (.35 + .8 * r) * (1. + .2 * p.y);
      q = qm(autour(normalize(vec3(r - .5, 0., r3 - .5) + 1e-4), g * .9 * r2), q);
    }
  }
  void main() {
    vec3 p, l, pa, la; vec4 q, qa, c, ca;
    etat(uTemps, p, q, l, c);
    etat(uTemps - .02, pa, qa, la, ca);
    vec3 v = (p - pa) / .02;
    oPos = vec4(p, 0.); oQuat = q; oTaille = vec4(l, 0.); oCouleur = c;
    oVitesse = vec4(v * min(1., 16. / max(length(v), .001)), 0.);
  }`;

  // Encre et ombre, communes à tout ce qui se dessine.
  const IMPRIMER = `
  uniform sampler2DShadow uCarte; uniform vec3 uSoleil, uEncre; uniform float uGrain, uTexel;
  float soleil(vec4 o) {
    vec3 c = o.xyz;
    if (any(lessThan(c, vec3(.002))) || any(greaterThan(c, vec3(.998)))) return 1.;
    float s = 0.;
    for (int i = 0; i < 4; i++) s += texture(uCarte, vec3(c.xy + (vec2(i & 1, i >> 1) - .5) * 1.5 * uTexel, c.z));
    return s * .25;
  }
  float trame(float force) { // points d'encre à 45°, plus gros dans l'ombre
    vec2 g = mat2(.7071, -.7071, .7071, .7071) * gl_FragCoord.xy / uGrain;
    float d = length(fract(g) - .5), r = sqrt(clamp(force, 0., 1.)) * .6, f = .75 / uGrain;
    return smoothstep(r + f, r - f, d) * step(.004, force);
  }
  uniform vec4 uTexte; uniform vec4 uVoile; // rectangle du texte, couleur du fond et force du voile
  float voile() { // la maquette s'efface derrière le texte, qui reste lisible
    vec2 d = max(uTexte.xy - gl_FragCoord.xy, gl_FragCoord.xy - uTexte.zw);
    return uVoile.a * (1. - smoothstep(0., 1., length(max(d, 0.)) / (uGrain * 12.)));
  }
  vec3 imprimer(vec3 base, vec3 n, vec4 o) {
    float nl = dot(normalize(n), uSoleil), s = nl > 0. ? soleil(o) : 0.;
    float jour = clamp(nl * 1.25, 0., 1.) * s;
    vec3 c = base * mix(.86, 1., smoothstep(.0, .7, jour));
    return mix(c, mix(base * .58, uEncre, .36), trame(.62 * (1. - jour) * (1. - .25 * smoothstep(-.6, 1., n.y))) * .62);
  }`;
  // Traits d'encre sur les arêtes, d'épaisseur constante à l'écran ; ils s'effacent de loin.
  const ARETES = `
  float trait(float loc, float taille) {
    float d = (.5 - abs(loc)) * taille, f = max(fwidth(loc) * taille, 1e-5);
    return (1. - smoothstep(.35, 1.35, d / f)) * smoothstep(3., 9., taille / f);
  }`;

  const FEUILLE_V = `${TETE}
  layout(location=0) in vec3 aPos; layout(location=1) in vec3 aNor;
  layout(location=3) in vec4 aF0; layout(location=4) in vec4 aF1; layout(location=5) in vec4 aF2; layout(location=6) in vec4 aF3;
  uniform mat4 uVue, uOmbre; uniform float uBiais;
  out vec3 vNor, vLoc, vCouleur; flat out vec3 vTaille, vFace; out vec4 vOmbre; flat out float vPlat;
  vec3 qv(vec4 q, vec3 v) { return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
  void main() {
    vec3 m = aF0.xyz + qv(aF1, aPos * aF2.xyz);
    gl_Position = uVue * vec4(m, 1.);
    vNor = qv(aF1, aNor); vLoc = aPos; vTaille = aF2.xyz; vFace = abs(aNor);
    vCouleur = aF3.xyz * (.93 + .1 * fract(sin(float(gl_InstanceID) * 78.233) * 43758.5453));
    vOmbre = uOmbre * vec4(m + vNor * uBiais, 1.); vPlat = aF3.w;
  }`;
  const FEUILLE_F = `${TETE}
  in vec3 vNor, vLoc, vCouleur; flat in vec3 vTaille, vFace; in vec4 vOmbre; flat in float vPlat; out vec4 sortie;
  ${IMPRIMER} ${ARETES}
  void main() {
    vec3 c = mix(imprimer(vCouleur, vNor, vOmbre), vCouleur * (.72 + .3 * abs(normalize(vNor).z)), vPlat);
    vec3 t = vec3(trait(vLoc.x, vTaille.x), trait(vLoc.y, vTaille.y), trait(vLoc.z, vTaille.z)) * (1. - vFace);
    sortie = vec4(mix(mix(c, uEncre, .6 * max(t.x, max(t.y, t.z))), uVoile.rgb, voile()), 1.);
  }`;
  const OBJET_V = `${TETE}
  layout(location=0) in vec3 aPos; layout(location=1) in vec3 aNor; layout(location=2) in vec3 aLis;
  layout(location=3) in vec4 aL0; layout(location=4) in vec4 aL1; layout(location=5) in vec4 aL2; layout(location=6) in vec4 aCoul;
  uniform mat4 uVue, uOmbre; uniform float uBiais, uContour; uniform vec2 uEcran;
  out vec3 vNor, vLoc; flat out vec3 vTaille, vFace; out vec3 vCouleur; out vec4 vOmbre; flat out float vPlat;
  void main() {
    vec4 l = vec4(aPos, 1.);
    vec3 m = vec3(dot(aL0, l), dot(aL1, l), dot(aL2, l));
    mat3 r = mat3(aL0.x, aL1.x, aL2.x, aL0.y, aL1.y, aL2.y, aL0.z, aL1.z, aL2.z);
    vec3 e = max(vec3(length(r[0]), length(r[1]), length(r[2])), 1e-5);
    vNor = normalize(r * (aNor / (e * e)));
    gl_Position = uVue * vec4(m, 1.);
    if (uContour > 0.) { // coque un peu plus grande, vue de dos : le contour à l'encre
      vec2 d = (uVue * vec4(r * (aLis / e), 0.)).xy * uEcran;
      gl_Position.xy += normalize(d + 1e-6) * uContour * 2. / uEcran * gl_Position.w * (aCoul.w > .5 ? 0. : 1.);
    }
    vLoc = aPos; vTaille = e; vFace = abs(aNor); vCouleur = aCoul.rgb; vPlat = aCoul.w;
    vOmbre = uOmbre * vec4(m + vNor * uBiais, 1.);
  }`;
  const OBJET_F = `${TETE}
  in vec3 vNor, vLoc; flat in vec3 vTaille, vFace; in vec3 vCouleur; in vec4 vOmbre; flat in float vPlat; out vec4 sortie;
  uniform float uContour; uniform int uGenre;
  ${IMPRIMER} ${ARETES}
  void main() {
    if (uContour > 0.) { sortie = vec4(mix(uEncre, uVoile.rgb, voile()), 1.); return; }
    vec3 base = vCouleur;
    if (vPlat > .1 && vPlat < .5 && vFace.y < .5) { // façade : des fenêtres, quelques-unes éclairées
      vec2 m = vec2(vFace.x > .5 ? vTaille.z : vTaille.x, vTaille.y), nb = max(floor(m / vec2(.27, .36)), 1.);
      vec2 u = (vec2(vFace.x > .5 ? vLoc.z : vLoc.x, vLoc.y) + .5) * nb, f = fwidth(u), v = abs(fract(u) - .5);
      vec2 b = smoothstep(vec2(.23, .3) + f, vec2(.23, .3) - f, v);
      float allumee = step(.8, fract(sin(dot(floor(u), vec2(12.99, 78.23)) + vTaille.x * 91.) * 43758.5));
      base = mix(base, mix(vec3(.3, .35, .42), vec3(1., .82, .4), allumee), b.x * b.y * (1. - smoothstep(.25, .6, max(f.x, f.y))));
    }
    vec3 c = vPlat > .5 ? vCouleur : imprimer(base, vNor, vOmbre);
    float t = 0.;
    if (uGenre == 0) { vec3 a = vec3(trait(vLoc.x, vTaille.x), trait(vLoc.y, vTaille.y), trait(vLoc.z, vTaille.z)) * (1. - vFace); t = max(a.x, max(a.y, a.z)); }
    else if (uGenre == 1) t = abs(vLoc.y) < .4999 ? trait(vLoc.y, vTaille.y) : trait(length(vLoc.xz), vTaille.x);
    sortie = vec4(mix(mix(c, uEncre, .85 * t * (1. - vPlat)), uVoile.rgb, voile()), 1.);
  }`;
  // Grande page imprimée, souple : la une du journal, la page tamponnée.
  const PAGE_V = `${TETE}
  layout(location=0) in vec2 aUv; uniform mat4 uVue, uOmbre, uPlace; uniform vec4 uPage; uniform float uBiais, uTemps;
  out vec2 vUv; out vec3 vNor; out vec4 vOmbre;
  void main() {
    float v = aUv.y, y = v * uPage.y, k = uPage.z;
    float vent = uPage.w * v * v * sin(uTemps * 1.7 + v * 2.5 + aUv.x * 1.4) * .5;
    vec3 p = vec3((aUv.x - .5) * uPage.x, y - .12 * k * v * v, -k * v * v + vent);
    vec4 m = uPlace * vec4(p, 1.);
    vNor = normalize(mat3(uPlace) * vec3(0., 2. * k * v / uPage.y, 1.));
    gl_Position = uVue * m; vUv = aUv; vOmbre = uOmbre * vec4(m.xyz + vNor * uBiais * 2., 1.);
  }`;
  const PAGE_F = `${TETE}
  in vec2 vUv; in vec3 vNor; in vec4 vOmbre; out vec4 sortie; uniform sampler2D uImage; uniform vec3 uPapier; uniform float uSort, uEncrage;
  ${IMPRIMER} ${ARETES}
  void main() {
    if (vUv.y < uSort) discard;
    vec3 c = imprimer(uPapier, gl_FrontFacing ? vNor : -vNor, vOmbre);
    vec4 e = texture(uImage, vec2(vUv.x, 1. - vUv.y));
    if (gl_FrontFacing) c = mix(c, e.rgb / max(e.a, .001), e.a * uEncrage);
    vec2 f = fwidth(vUv), b = min(vUv, 1. - vUv) / f;
    sortie = vec4(mix(c, uEncre, 1. - smoothstep(.8, 2., min(b.x, b.y))), 1.);
  }`;
  const SOL_V = `${TETE}
  layout(location=0) in vec2 aUv; uniform mat4 uVue, uOmbre; uniform vec3 uCentre; out vec3 vMonde; out vec4 vOmbre;
  void main() { vMonde = vec3(uCentre.x + (aUv.x - .5) * 260., 0., uCentre.z + (aUv.y - .5) * 260.); gl_Position = uVue * vec4(vMonde, 1.); vOmbre = uOmbre * vec4(vMonde, 1.); }`;
  const SOL_F = `${TETE}
  in vec3 vMonde; in vec4 vOmbre; out vec4 sortie; uniform vec3 uCentre; uniform float uPortee;
  ${IMPRIMER}
  void main() {
    float d = distance(vMonde.xz, uCentre.xz) / uPortee;
    float o = trame(.6 * (1. - soleil(vOmbre)) * (1. - smoothstep(.7, 1., d))) * .8;
    vec2 g = abs(mod(vMonde.xz + 2., 4.) - 2.), f = fwidth(vMonde.xz); // croix de repérage de l'imprimeur
    vec2 l = 1. - smoothstep(f * .5, f * 1.4, g);
    float croix = max(l.x * step(g.y, .16), l.y * step(g.x, .16)) * .26 * (1. - smoothstep(.8, 2.2, d));
    sortie = vec4(uEncre, max(o, croix) * (1. - voile()));
  }`;
  // Fond de couleur : un front en demi-teinte avance depuis un point de l'écran.
  const FOND_V = `${TETE} layout(location=0) in vec2 aUv; void main() { gl_Position = vec4(aUv * 4. - 1., 0., 1.); }`;
  const FOND_F = `${TETE}
  out vec4 sortie; uniform vec2 uEcran; uniform vec3 uBase; uniform vec4 uFront[3]; uniform vec3 uTeinte[3]; uniform float uMaille;
  void main() {
    vec2 p = vec2(gl_FragCoord.x, uEcran.y - gl_FragCoord.y);
    vec3 c = uBase;
    float diag = length(uEcran);
    for (int i = 0; i < 3; i++) {
      if (uFront[i].w < .5) continue;
      vec2 g = p / uMaille, o = (floor(g) + .5) * uMaille;
      float bande = diag * .24, av = (uFront[i].z * (diag * 1.05 + bande) - distance(o, uFront[i].xy)) / bande;
      float r = clamp(av, 0., 1.) * .78, f = 1. / uMaille;
      c = mix(c, uTeinte[i], smoothstep(r + f, r - f, length(fract(g) - .5)) * step(.001, av));
    }
    sortie = vec4(c, 1.);
  }`;

  function moteur(toile, n) {
    const gl = toile.getContext("webgl2", { alpha: false, antialias: true, powerPreference: "high-performance", failIfMajorPerformanceCaveat: true });
    if (!gl) return null;

    function programme(v, f, sorties) {
      const p = gl.createProgram();
      for (const [type, source] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) {
        const s = gl.createShader(type);
        gl.shaderSource(s, source);
        gl.compileShader(s);
        gl.attachShader(p, s);
      }
      if (sorties) gl.transformFeedbackVaryings(p, sorties, gl.INTERLEAVED_ATTRIBS);
      gl.linkProgram(p);
      return { p, u: null };
    }
    function verifier(q) { // après tous les envois : les compilations se font en parallèle
      if (!gl.getProgramParameter(q.p, gl.LINK_STATUS))
        throw new Error(gl.getProgramInfoLog(q.p) || gl.getAttachedShaders(q.p).map((s) => gl.getShaderInfoLog(s)).join());
      q.u = {};
      for (let i = 0; i < gl.getProgramParameter(q.p, gl.ACTIVE_UNIFORMS); i++) {
        const { name } = gl.getActiveUniform(q.p, i);
        q.u[name.replace("[0]", "")] = gl.getUniformLocation(q.p, name);
      }
    }
    const P = {
      calcul: programme(CALCUL, RIEN, ["oPos", "oQuat", "oTaille", "oCouleur", "oVitesse"]),
      feuille: programme(FEUILLE_V, FEUILLE_F), feuilleOmbre: programme(FEUILLE_V, RIEN),
      objet: programme(OBJET_V, OBJET_F), objetOmbre: programme(OBJET_V, RIEN),
      page: programme(PAGE_V, PAGE_F), pageOmbre: programme(PAGE_V, `${TETE} in vec2 vUv; uniform float uSort; void main() { if (vUv.y < uSort) discard; }`),
      sol: programme(SOL_V, SOL_F), fond: programme(FOND_V, FOND_F),
    };
    // compilation en parallèle par le pilote : on ne lit le résultat qu'une fois prêt, sans bloquer la page
    const parallele = gl.getExtension("KHR_parallel_shader_compile"), depuis = performance.now();
    const pret = (async () => {
      const fini = () => !parallele || Object.values(P).every((q) => gl.getProgramParameter(q.p, parallele.COMPLETION_STATUS_KHR));
      while (!fini() && performance.now() - depuis < 8000) await new Promise((r) => setTimeout(r, 20));
      Object.values(P).forEach(verifier);
    })();

    const tampon = (donnees, cible = gl.ARRAY_BUFFER, usage = gl.STATIC_DRAW) => {
      const b = gl.createBuffer();
      gl.bindBuffer(cible, b);
      gl.bufferData(cible, donnees, usage);
      return b;
    };
    const champ = (lieu, taille, pas, debut, instance = 0) => {
      gl.enableVertexAttribArray(lieu);
      gl.vertexAttribPointer(lieu, taille, gl.FLOAT, false, pas, debut);
      gl.vertexAttribDivisor(lieu, instance);
    };

    // --- objets : une réserve par forme ---
    const GENRES = ["boite", "cylindre", "piquet", "cone", "boule", "toit", "roue", "avion"];
    const mailles = formes();
    const lots = GENRES.map((nom) => {
      const m = mailles[nom], vao = gl.createVertexArray();
      const sommets = tampon(new Float32Array(m.v));
      const lot = { vao, nb: 0, tab: new Float32Array(16 * 64), indices: m.i.length, sommets };
      gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, sommets);
      champ(0, 3, 36, 0); champ(1, 3, 36, 12); champ(2, 3, 36, 24);
      lot.faces = tampon(new Uint16Array(m.i), gl.ELEMENT_ARRAY_BUFFER);
      lot.instances = tampon(lot.tab.byteLength, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW);
      for (let k = 0; k < 4; k++) champ(3 + k, 4, 64, 16 * k, 1);
      gl.bindVertexArray(null);
      return lot;
    });

    // --- feuilles : but, source, état de l'image en cours ---
    const PAS_ETAT = 80;
    const bBut = tampon(n * CHAMPS * 4, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW), bRang = tampon(n * 4, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW);
    const etats = [0, 1, 2].map(() => tampon(n * PAS_ETAT, gl.ARRAY_BUFFER, gl.DYNAMIC_COPY));
    let source = 0, courant = 1, libre = 2;
    const vaoCalcul = etats.map((b) => {
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, bBut);
      for (let k = 0; k < 4; k++) champ(k, 4, CHAMPS * 4, 16 * k, 1);
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      for (let k = 0; k < 5; k++) champ(4 + k, 4, PAS_ETAT, 16 * k, 1);
      gl.bindBuffer(gl.ARRAY_BUFFER, bRang);
      champ(9, 1, 4, 0, 1);
      return vao;
    });
    const vaoFeuilles = etats.map((b) => {
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, lots[0].sommets);
      champ(0, 3, 36, 0); champ(1, 3, 36, 12);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, lots[0].faces);
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      for (let k = 0; k < 4; k++) champ(3 + k, 4, PAS_ETAT, 16 * k, 1);
      return vao;
    });
    const retour = gl.createTransformFeedback();

    // --- bande de la page, carré du sol et du fond ---
    const BANDES = 28, grille = [];
    for (let j = 0; j <= BANDES; j++) for (const x of [0, 0.25, 0.5, 0.75, 1]) grille.push(x, j / BANDES);
    const faces = [];
    for (let j = 0; j < BANDES; j++) for (let k = 0; k < 4; k++) { const o = j * 5 + k; faces.push(o, o + 1, o + 6, o, o + 6, o + 5); }
    const plan = (points, indices) => {
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      tampon(new Float32Array(points));
      champ(0, 2, 8, 0);
      if (indices) tampon(new Uint16Array(indices), gl.ELEMENT_ARRAY_BUFFER);
      gl.bindVertexArray(null);
      return vao;
    };
    const vaoPage = plan(grille, faces), vaoCarre = plan([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]), vaoFond = plan([0, 0, 1, 0, 0, 1]);

    // --- carte des ombres ---
    let cote = 0;
    const carte = gl.createTexture(), cadreOmbre = gl.createFramebuffer();
    function ombres(taille) {
      if (taille === cote) return;
      cote = taille;
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, carte);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, cote, cote, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
        [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]])
        gl.texParameteri(gl.TEXTURE_2D, k, v);
      gl.bindFramebuffer(gl.FRAMEBUFFER, cadreOmbre);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, carte, 0);
      gl.drawBuffers([gl.NONE]);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    }
    const souple = gl.getExtension("EXT_texture_filter_anisotropic");
    function texture(dessin) { // toile 2D → image collée sur une page
      const t = gl.createTexture();
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, dessin);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      if (souple) gl.texParameterf(gl.TEXTURE_2D, souple.TEXTURE_MAX_ANISOTROPY_EXT, 8);
      return t;
    }

    // --- atelier : pile de repères, puis formes posées dans le repère courant ---
    // repère = 3 lignes de 4 (affine)
    let rep = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], pages = [];
    const composer = (a, b) => {
      const r = new Array(12);
      for (let l = 0; l < 3; l++)
        for (let c = 0; c < 4; c++)
          r[l * 4 + c] = a[l * 4] * b[c] + a[l * 4 + 1] * b[4 + c] + a[l * 4 + 2] * b[8 + c] + (c === 3 ? a[l * 4 + 3] : 0);
      return r;
    };
    function forme(genre, x, y, z, l, h, p, c, plat, axe) {
      if (l < 1e-4 || h < 1e-4 || p < 1e-4) return;
      const lot = lots[genre];
      if ((lot.nb + 1) * 16 > lot.tab.length) {
        const grand = new Float32Array(lot.tab.length * 2);
        grand.set(lot.tab);
        lot.tab = grand;
      }
      // axe « x » ou « z » : la forme couchée, sa hauteur le long de cet axe
      const b = axe === "x" ? [0, h, 0, x, -l, 0, 0, y, 0, 0, p, z] : axe === "z" ? [l, 0, 0, x, 0, 0, -p, y, 0, h, 0, z] : [l, 0, 0, x, 0, h, 0, y, 0, 0, p, z];
      const o = lot.nb++ * 16;
      lot.tab.set(composer(rep, b), o);
      lot.tab[o + 12] = c[0]; lot.tab[o + 13] = c[1]; lot.tab[o + 14] = c[2]; lot.tab[o + 15] = +plat || 0; // 1 : couleur à plat ; 0,25 : façade à fenêtres
    }
    const d = {
      // y = bas de la forme pour les objets debout, centre pour les objets couchés
      boite: (x, y, z, l, h, p, c, plat) => forme(0, x, y + h / 2, z, l, h, p, c, plat),
      cylindre: (x, y, z, r, h, c, axe, plat) => forme(1, x, axe ? y : y + h / 2, z, 2 * r, h, 2 * r, c, plat, axe),
      piquet: (x, y, z, r, h, c) => forme(2, x, y + h / 2, z, 2 * r, h, 2 * r, c),
      cone: (x, y, z, r, h, c, axe) => forme(3, x, axe ? y : y + h / 2, z, 2 * r, h, 2 * r, c, false, axe),
      boule: (x, y, z, r, c, plat) => forme(4, x, y, z, 2 * r, 2 * r, 2 * r, c, plat),
      toit: (x, y, z, l, h, p, c) => forme(5, x, y + h / 2, z, l, h, p, c),
      roue: (x, y, z, r, p, c, a) => d.ici(x, y, z, () => { d.tourner("z", a); forme(6, 0, 0, 0, 2 * r, 2 * r, p, c); }),
      avion: (l, c) => forme(7, 0, 0, 0, l, l, l * 1.25, c),
      page: (o) => pages.push({ ...o, place: rep }),
      ici(x, y, z, f) { const avant = rep; rep = composer(rep, [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z]); f(); rep = avant; },
      tourner(axe, a) {
        const c = Math.cos(a), s = Math.sin(a);
        rep = composer(rep, axe === "x" ? [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0] : axe === "y" ? [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0] : [c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0]);
      },
      echelle(x, y = x, z = x) { rep = composer(rep, [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0]); },
    };

    // --- caméra : chaque réglage suit sa cible comme un ressort amorti ---
    // x, y, z visés ; distance (log) ; tour ; hauteur ; décalage à l'écran (2) ; portée des ombres
    const cam = new Float64Array(9), elan = new Float64Array(9);
    let cible = null, secousse = 0;
    function viser(c, sauter) {
      cible = c;
      if (sauter) { cam.set(c); elan.fill(0); }
    }
    function avancerCamera(dt, raideur) {
      if (!cible) return;
      for (let reste = dt; reste > 1e-6; reste -= 1 / 120) {
        const h = Math.min(reste, 1 / 120);
        for (let i = 0; i < 9; i++) {
          elan[i] += ((cible[i] - cam[i]) * raideur * raideur - 2 * raideur * elan[i]) * h;
          cam[i] += elan[i] * h;
        }
      }
    }

    let w = 1, h = 1, dpr = 1, vue = new Float32Array(16), im = null, tr = null, fronts = [], base = [1, 1, 1], teinteSol = null, fige = false;
    let choc = { x: 0, z: 0, t: -99, force: 0 };
    let doigts = [], vagues = [], face = 0; // fresque : traces du doigt, vagues en cours, côté visible
    function dimensionner(l, ht, ratio) {
      w = l; h = ht; dpr = ratio;
      toile.width = Math.round(w * dpr);
      toile.height = Math.round(h * dpr);
      ombres(w < 700 ? 1024 : 2048);
    }

    function calculer(t, vers, bal) {
      const { p, u } = P.calcul;
      gl.useProgram(p);
      gl.uniform1f(u.uTemps, t);
      gl.uniform1f(u.uDebut, tr.debut);
      gl.uniform3f(u.uDecal, tr.decal, 0, 0);
      gl.uniform3fv(u.uRythme, tr.rythme);
      gl.uniform1i(u.uMode, tr.mode);
      gl.uniform4fv(u.uM, tr.m);
      gl.uniform4f(u.uChoc, choc.x, choc.z, t - choc.t, choc.force);
      gl.uniform3fv(u.uBal, bal || [0, 0, 0]);
      gl.uniform4fv(u.uPassage, tr.passage);
      while (vagues.length && t - vagues[0][2] > 3.2) { vagues.shift(); face = 1 - face; } // vague finie : le mur est retourné
      gl.uniform1i(u.uNbDoigts, doigts.length);
      gl.uniform1i(u.uNbVagues, vagues.length);
      gl.uniform1f(u.uFace, face);
      if (doigts.length) gl.uniform3fv(u.uDoigt, doigts.flat());
      if (vagues.length) gl.uniform3fv(u.uVague, vagues.flat());
      gl.bindVertexArray(vaoCalcul[source]);
      gl.bindBuffer(gl.ARRAY_BUFFER, null);
      gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK, retour);
      gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, etats[vers]);
      gl.enable(gl.RASTERIZER_DISCARD);
      gl.beginTransformFeedback(gl.POINTS);
      gl.drawArraysInstanced(gl.POINTS, 0, 1, n);
      gl.endTransformFeedback();
      gl.disable(gl.RASTERIZER_DISCARD);
      gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, null);
      gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK, null);
      gl.bindVertexArray(null);
    }
    function charger(image) {
      im = image;
      gl.bindBuffer(gl.ARRAY_BUFFER, bBut);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, im.t);
      gl.bindBuffer(gl.ARRAY_BUFFER, bRang);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, im.rangs);
    }
    // Pose les feuilles sans mouvement (ouverture de la page).
    function placer(image, t) {
      const s = new Float32Array(n * 20);
      for (let i = 0; i < n; i++) {
        for (let c = 0; c < 15; c++) s[i * 20 + c] = image.t[i * 16 + c];
        if (image.v) for (let c = 0; c < 3; c++) s[i * 20 + 16 + c] = image.v[i * 3 + c]; // élan de départ
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, etats[source]);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, s);
      charger(image);
      tr = { debut: t - 99, decal: 0, rythme: [1, 0, 0], mode: 0, m: [0, 0, 0, 0], passage: [0, 0, 0, 0] };
      fige = false;
    }
    // Départ vers une nouvelle scène, depuis l'endroit exact où sont les feuilles et la caméra.
    function montrer(image, t, { sens = 1, rythme, mode = 0, m = [0, 0, 0, 0], passage = [0, 0, 0, 0], bal, presse = 0, premiere }) {
      calculer(t, libre, bal);
      [source, libre] = [libre, source];
      charger(image);
      doigts = []; vagues = []; face = 0;
      const vite = 1 - 0.45 * presse;
      tr = { debut: t, decal: premiere ? 0 : -sens * PAS, rythme: [rythme[0] * vite, rythme[1] * vite, rythme[2]], mode, m, passage };
      if (!premiere) { cam[0] -= sens * PAS; choc.t = -99; }
      fige = false;
    }
    const enMouvement = (t) => !!tr && t - tr.debut < tr.rythme[0] * 1.2 + tr.rythme[1] + 0.3;

    function fond(c) { base = c; fronts = []; teinteSol = c; }
    function front(f, t) {
      if (fronts.length === 3) base = fronts.shift().couleur;
      fronts.push({ ...f, t });
    }

    function optique() {
      const dist = Math.exp(cam[3]), ce = Math.cos(cam[5]);
      const c = [cam[0], cam[1], cam[2]], oeil = [c[0] + dist * Math.sin(cam[4]) * ce, c[1] + dist * Math.sin(cam[5]), c[2] + dist * Math.cos(cam[4]) * ce];
      const pres = Math.max(0.2, dist * 0.04), loin = dist + 160, s = secousse;
      const proj = new Float32Array([(FOCALE * h) / w, 0, 0, 0, 0, FOCALE, 0, 0, -cam[6] + s * 0.6, -cam[7] - s, (loin + pres) / (pres - loin), -1, 0, 0, (2 * loin * pres) / (pres - loin), 0]);
      vue = produit(proj, regarder(oeil, c));
    }
    function lumiere() {
      const r = cam[8], c = [cam[0], cam[1] * 0.5, cam[2]], s = unite(SOLEIL);
      const v = regarder(c.map((x, i) => x + s[i] * 70), c), l = new Float32Array([0.5 / r, 0, 0, 0, 0, 0.5 / r, 0, 0, 0, 0, -1 / 140, 0, 0.5, 0.5, 0, 1]);
      return produit(l, v);
    }
    const enClip = (m) => produit(new Float32Array([2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, -1, -1, -1, 1]), m);
    function regard(px, py) { // pixel → œil et direction
      const x = ((px / w) * 2 - 1 - cam[6]) / ((FOCALE * h) / w), y = (1 - (py / h) * 2 - cam[7]) / FOCALE;
      const ce = Math.cos(cam[5]), se = Math.sin(cam[5]), ct = Math.cos(cam[4]), st = Math.sin(cam[4]), dist = Math.exp(cam[3]);
      return { oeil: [cam[0] + dist * st * ce, cam[1] + dist * se, cam[2] + dist * ct * ce], dir: [x * ct - y * st * se - st * ce, y * ce - se, -x * st - y * ct * se - ct * ce] };
    }
    function sol(px, py) { // point du sol, ou null si on vise le ciel
      const { oeil, dir } = regard(px, py), k = oeil[1] / -dir[1];
      return dir[1] > -0.02 || k > 90 ? null : [oeil[0] + dir[0] * k, oeil[2] + dir[2] * k];
    }
    function mur(px, py, z) { // point d'un mur debout, à la profondeur z
      const { oeil, dir } = regard(px, py), k = (z - oeil[2]) / dir[2];
      return k > 0 ? [oeil[0] + dir[0] * k, oeil[1] + dir[1] * k] : null;
    }
    function toucher(x, y, t) { // le doigt retourne les feuilles sur son passage ; elles reviennent seules
      const [a, b, avant] = doigts.at(-1) || [0, 0, -99], d = Math.hypot(x - a, y - b);
      if (t - avant < 0.3 && d < 0.35) return;
      const pas = t - avant < 0.3 ? Math.min(8, Math.ceil(d / 0.7)) : 1; // geste vif : on comble les trous
      for (let k = 1; k <= pas; k++) doigts.push([a + ((x - a) * k) / pas, b + ((y - b) * k) / pas, t]);
      doigts = doigts.slice(-32);
    }
    function vague(x, y, t) { // toute la fresque se retourne, à partir d'un point
      if (vagues.length === 3) { vagues.shift(); face = 1 - face; }
      vagues.push([x, y, t]);
    }
    function projeter(x, y, z) { // point de la scène → pixels de l'écran
      const c = [0, 1, 3].map((l) => vue[l] * x + vue[4 + l] * y + vue[8 + l] * z + vue[12 + l]);
      return [((c[0] / c[2]) * 0.5 + 0.5) * w, (0.5 - (c[1] / c[2]) * 0.5) * h];
    }

    function dessinerObjets(q, contour) {
      gl.uniform1f(q.u.uContour, contour);
      lots.forEach((lot, g) => {
        if (!lot.nb || (contour > 0 && g === 7)) return;
        if (q.u.uGenre) gl.uniform1i(q.u.uGenre, g);
        gl.bindVertexArray(lot.vao);
        gl.drawElementsInstanced(gl.TRIANGLES, lot.indices, gl.UNSIGNED_SHORT, 0, lot.nb);
      });
    }
    function dessinerPages(q, t) {
      gl.bindVertexArray(vaoPage);
      for (const o of pages) {
        const r = o.place;
        gl.uniformMatrix4fv(q.u.uPlace, false, [r[0], r[4], r[8], 0, r[1], r[5], r[9], 0, r[2], r[6], r[10], 0, r[3], r[7], r[11], 1]);
        gl.uniform4f(q.u.uPage, o.l, o.h, o.pli || 0, o.vent || 0);
        gl.uniform1f(q.u.uTemps, t);
        gl.uniform1f(q.u.uSort, o.sort || 0);
        if (q.u.uImage) {
          gl.activeTexture(gl.TEXTURE1);
          gl.bindTexture(gl.TEXTURE_2D, o.image);
          gl.uniform1i(q.u.uImage, 1);
          gl.uniform3fv(q.u.uPapier, o.couleur);
          gl.uniform1f(q.u.uEncrage, o.encrage ?? 1);
        }
        gl.drawElements(gl.TRIANGLES, BANDES * 24, gl.UNSIGNED_SHORT, 0);
      }
    }

    // `scenes` : [{ dx, objets(d) }] — la scène en cours et celle qu'on quitte.
    // `texte` : rectangle à garder lisible, en pixels, et force du voile (0 à 1).
    const cache = [0, 0, 0, 0, 0];
    function dessiner(t, dt, { scenes, bal, raideur = 4, texte }) {
      texte.forEach((v, i) => (cache[i] += (v - cache[i]) * (1 - Math.exp(-9 * dt))));
      secousse *= Math.exp(-7 * dt);
      if (secousse < 1e-4) secousse = 0;
      avancerCamera(dt, raideur);
      optique();
      const bouge = enMouvement(t) || tr.mode > 0 || t - choc.t < 4;
      if (bouge || !fige) { calculer(t, courant, bal); fige = !bouge; }

      lots.forEach((l) => (l.nb = 0));
      pages = [];
      for (const s of scenes) d.ici(s.dx, 0, 0, () => s.objets(d));
      for (const l of lots) {
        if (!l.nb) continue;
        gl.bindBuffer(gl.ARRAY_BUFFER, l.instances);
        gl.bufferData(gl.ARRAY_BUFFER, l.tab.subarray(0, l.nb * 16), gl.DYNAMIC_DRAW);
      }

      // 1. ombres
      const om = lumiere(), clip = enClip(om), biais = cam[8] * 0.0035;
      gl.bindFramebuffer(gl.FRAMEBUFFER, cadreOmbre);
      gl.viewport(0, 0, cote, cote);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(true);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      gl.enable(gl.POLYGON_OFFSET_FILL);
      gl.polygonOffset(1.6, 3);
      const matrices = (q, v) => {
        gl.useProgram(q.p);
        gl.uniformMatrix4fv(q.u.uVue, false, v);
        if (q.u.uOmbre) gl.uniformMatrix4fv(q.u.uOmbre, false, om);
        if (q.u.uBiais) gl.uniform1f(q.u.uBiais, biais);
      };
      matrices(P.feuilleOmbre, clip);
      gl.bindVertexArray(vaoFeuilles[courant]);
      gl.drawElementsInstanced(gl.TRIANGLES, 36, gl.UNSIGNED_SHORT, 0, n);
      matrices(P.objetOmbre, clip);
      dessinerObjets(P.objetOmbre, 0);
      if (pages.length) { matrices(P.pageOmbre, clip); dessinerPages(P.pageOmbre, t); }
      gl.disable(gl.POLYGON_OFFSET_FILL);

      // 2. fond, puis sol
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, toile.width, toile.height);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      while (fronts.length && t - fronts[0].t > 1.25) base = fronts.shift().couleur;
      const vise = fronts.length ? fronts.at(-1).couleur : base;
      teinteSol = meler(teinteSol || vise, vise, 1 - Math.exp(-5 * dt));
      const clair = teinteSol[0] + teinteSol[1] + teinteSol[2] > 1.9;
      const encre = clair ? [0.102, 0.114, 0.118] : meler(teinteSol, [0.01, 0.02, 0.05], 0.72);
      gl.disable(gl.DEPTH_TEST);
      gl.useProgram(P.fond.p);
      gl.uniform2f(P.fond.u.uEcran, toile.width, toile.height);
      gl.uniform3fv(P.fond.u.uBase, base);
      gl.uniform1f(P.fond.u.uMaille, 13 * dpr);
      const fr = new Float32Array(12), ft = new Float32Array(9);
      fronts.forEach((f, i) => { const a = borner((t - f.t) / 1.2, 0, 1); fr.set([f.x * dpr, f.y * dpr, a * a * (1.9 - 0.9 * a), 1], 4 * i); ft.set(f.couleur, 3 * i); });
      gl.uniform4fv(P.fond.u.uFront, fr);
      gl.uniform3fv(P.fond.u.uTeinte, ft);
      gl.bindVertexArray(vaoFond);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      const encrer = (q) => {
        matrices(q, vue);
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, carte);
        gl.uniform1i(q.u.uCarte, 0);
        gl.uniform3fv(q.u.uSoleil, unite(SOLEIL));
        gl.uniform3fv(q.u.uEncre, encre);
        gl.uniform1f(q.u.uGrain, 4.6 * dpr);
        gl.uniform1f(q.u.uTexel, 1 / cote);
        gl.uniform4f(q.u.uTexte, cache[0] * dpr, (h - cache[3]) * dpr, cache[2] * dpr, (h - cache[1]) * dpr);
        gl.uniform4f(q.u.uVoile, ...teinteSol, cache[4]);
      };
      gl.enable(gl.DEPTH_TEST);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      encrer(P.sol);
      gl.uniform3f(P.sol.u.uCentre, cam[0], 0, cam[2]);
      gl.uniform1f(P.sol.u.uPortee, cam[8]);
      gl.bindVertexArray(vaoCarre);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
      gl.depthMask(true);
      gl.disable(gl.BLEND);

      // 3. feuilles, objets et leurs contours, pages
      gl.enable(gl.CULL_FACE);
      gl.cullFace(gl.BACK);
      encrer(P.objet);
      gl.uniform2f(P.objet.u.uEcran, toile.width, toile.height);
      dessinerObjets(P.objet, 0);
      gl.cullFace(gl.FRONT);
      dessinerObjets(P.objet, 1.5 * dpr);
      gl.cullFace(gl.BACK);
      encrer(P.feuille);
      gl.bindVertexArray(vaoFeuilles[courant]);
      gl.drawElementsInstanced(gl.TRIANGLES, 36, gl.UNSIGNED_SHORT, 0, n);
      if (pages.length) {
        gl.disable(gl.CULL_FACE);
        encrer(P.page);
        dessinerPages(P.page, t);
      }
      gl.bindVertexArray(null);
    }

    return {
      pret, dimensionner, placer, montrer, enMouvement, fond, front, viser, projeter, sol, mur, toucher, vague, dessiner, texture,
      secouer: (f) => { secousse = Math.max(secousse, f); },
      frapper: (x, z, force, t) => { choc = { x, z, t, force }; },
      // réglage de caméra pour montrer `l` × `h` unités dans un rectangle de l'écran
      cadrer({ x = 0, y = 0, z = 0, l, h: ht, tour = 0, haut = 0.3, portee }, zone) {
        const e = Math.min(zone.l / l, zone.h / ht);
        return [x, y, z, Math.log((h * 0.5 * FOCALE) / e), tour, haut, ((zone.x + zone.l / 2) / w) * 2 - 1, 1 - ((zone.y + zone.h / 2) / h) * 2, portee || Math.max(l, ht) * 0.9];
      },
      ombres,
    };
  }
  return { PAS, moteur, rgb, meler };
})();
