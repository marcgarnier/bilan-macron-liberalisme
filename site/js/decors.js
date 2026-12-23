// Décors de l'accueil (session 28b, DECISIONS D-069). Chaque scène donne :
// - `feuilles` : où vont les feuilles (js/feuilles.js), avec des effectifs lus dans les données ;
// - `camera`, `rythme` : cadrage et tempo ;
// - `objets(d, m)` : ce qui bouge (ville, tampon, train…), redessiné à chaque image ;
// - `reperes` : étiquettes accrochées à un point de la maquette.
// Le mouvement illustre, il ne porte aucun résultat de plus que le texte et les données.
globalThis.Decors = (() => {
  const { rgb, meler } = globalThis.Maquette;
  const { sin, cos, PI, abs, min, max, floor } = Math;
  const borner = (x, a = 0, b = 1) => min(b, max(a, x));
  const lisse = (x) => { x = borner(x); return x * x * (3 - 2 * x); };
  const etape = (t, a, b) => lisse((t - a) / (b - a));
  const rebond = (x) => { x = borner(x) - 1; return 1 + 2.5 * x * x * x + 1.5 * x * x; }; // dépasse un peu puis revient
  const tombe = (x) => { // chute puis deux petits rebonds : 1 en l'air, 0 posé
    x = borner(x);
    if (x < 0.45) return 1 - (x / 0.45) ** 2;
    if (x < 0.78) return 0.14 * (1 - ((x - 0.615) / 0.165) ** 2);
    return 0.03 * max(0, 1 - ((x - 0.89) / 0.11) ** 2);
  };
  // position entre des instants clés [t, a, b, c…]
  const clefs = (t, l) => {
    let i = 0;
    while (i < l.length - 2 && t >= l[i + 1][0]) i++;
    const k = lisse((t - l[i][0]) / (l[i + 1][0] - l[i][0]));
    return l[i].slice(1).map((v, j) => v + (l[i + 1][j + 1] - v) * k);
  };

  const ENCRE = rgb("#1a1d1e"), PAPIER = rgb("#fffdf6"), CREME = rgb("#efe8d8"), GRIS = rgb("#b5ad9d"), ACIER = rgb("#8d9599");
  const JAUNE = rgb("#ffd166"), ROUGE = rgb("#c8322b"), BOIS = rgb("#c98d4f"), BLEU = rgb("#3f57d6"), ORANGE = rgb("#d8621a"), VERT = rgb("#1d9a76");
  const PEAUX = ["#f0c9a4", "#c98d63", "#8a5a3c", "#e5b48c"].map(rgb), HABITS = ["#3f57d6", "#d8621a", "#1d9a76", "#ffd166", "#c8322b", "#7a5bb5"].map(rgb);
  const SOMBRE = rgb("#2b3134");

  // --- petits modèles ---------------------------------------------------------------------
  function personne(d, x, y, z, k, no, pas = 0) { // pion : corps, tête, et un petit rebond en marchant
    const saut = abs(sin(pas)) * 0.12 * k;
    d.ici(x, y + saut, z, () => {
      d.tourner("z", sin(pas) * 0.09);
      d.piquet(0, 0, 0, 0.27 * k, 0.8 * k, HABITS[no % 6]);
      d.boule(0, 0.95 * k, 0, 0.2 * k, PEAUX[no % 4]);
    });
  }
  function temple(d, k = 1, c = CREME) { // l'État : marches, colonnes, fronton, drapeau
    d.boite(0, 0, 0, 3.4, 0.18, 2.3, c);
    d.boite(0, 0.18, 0, 3.1, 0.18, 2, c);
    for (let i = 0; i < 5; i++) for (const z of [0.72, -0.72]) d.cylindre(-1.24 + i * 0.62, 0.36, z, 0.14, 1.45, c);
    d.boite(0, 0.36, 0, 2.3, 1.45, 0.9, meler(c, GRIS, 0.6));
    d.boite(0, 1.81, 0, 3.1, 0.24, 2, c);
    d.toit(0, 2.05, 0, 3.3, 0.75, 2.1, c);
    d.cylindre(0, 2.7, 0, 0.035, 1.3, SOMBRE);
    const v = (i) => sin(k * 5 - i * 0.9) * 0.05 * (i + 0.5);
    [BLEU, PAPIER, ROUGE].forEach((t, i) => d.boite(0.17 + i * 0.27, 3.5 + v(i), 0, 0.27, 0.48, 0.03, t));
  }
  function fumee(d, t, x, y, z, c, k = 1) {
    for (let i = 0; i < 5; i++) {
      const u = (t * 0.32 + i / 5) % 1;
      d.boule(x + u * u * 1.3 * k + sin(i * 2 + t) * 0.08, y + u * 1.9 * k, z, 0.34 * k * sin(PI * min(1, u * 1.15)) ** 0.6 * (0.4 + u), c);
    }
  }
  function usine(d, t, c, toit) {
    d.boite(0, 0, 0, 2.3, 1, 1.5, c);
    for (let i = 0; i < 3; i++) d.toit(-0.76 + i * 0.76, 1, 0, 0.76, 0.5, 1.5, toit);
    for (let i = 0; i < 3; i++) d.boite(-0.72 + i * 0.72, 0.4, 0.76, 0.4, 0.34, 0.04, JAUNE);
    for (const [x, h] of [[-0.78, 2.5], [-0.22, 2.1]]) {
      d.cylindre(x, 0.8, -0.5, 0.17, h - 0.8, c);
      d.cylindre(x, h - 0.3, -0.5, 0.19, 0.16, ROUGE);
      fumee(d, t + x * 3, x, h + 0.1, -0.5, PAPIER, 0.75);
    }
  }
  function surveillance(d, t, vers, c) { // caméra sur son mât : elle suit le lecteur
    d.cylindre(0, 0, 0, 0.42, 0.14, c);
    d.cylindre(0, 0.14, 0, 0.1, 2.3, c);
    d.ici(0, 2.5, 0, () => {
      d.tourner("y", vers + sin(t * 0.7) * 0.35);
      d.tourner("x", 0.22);
      d.boite(0, -0.05, 0, 0.62, 0.56, 1.25, PAPIER);
      d.boite(0, 0.51, 0.1, 0.74, 0.07, 1.5, c);
      d.cylindre(0, 0.23, 0.7, 0.21, 0.2, SOMBRE, "z");
      d.cylindre(0, 0.23, 0.81, 0.13, 0.05, BLEU, "z");
      d.boule(0.2, 0.4, 0.64, 0.06, (t * 1.3) % 1 < 0.5 ? ROUGE : SOMBRE, true);
    });
  }
  function maison(d, c, toit) {
    d.boite(0, 0, 0, 1.3, 0.95, 1.1, c);
    d.toit(0, 0.95, 0, 1.55, 0.7, 1.25, toit);
    d.boite(-0.28, 0, 0.56, 0.3, 0.58, 0.04, toit);
    d.boite(0.28, 0.36, 0.56, 0.34, 0.32, 0.04, JAUNE);
    d.boite(0.4, 1.2, -0.2, 0.2, 0.5, 0.2, c);
  }
  const arbre = (d, x, z, k) => { d.cylindre(x, 0, z, 0.09 * k, 0.6 * k, BOIS); d.cone(x, 0.45 * k, z, 0.5 * k, 0.9 * k, VERT); d.cone(x, 0.95 * k, z, 0.38 * k, 0.8 * k, VERT); };
  function montgolfiere(d, t, c) {
    d.ici(sin(t * 0.4) * 0.5, sin(t * 0.9) * 0.22, 0, () => {
      d.boule(0, 1.5, 0, 0.95, c);
      d.cylindre(0, 1.42, 0, 0.965, 0.16, PAPIER);
      for (const [x, z] of [[-0.2, -0.2], [0.2, -0.2], [0.2, 0.2], [-0.2, 0.2]]) d.cylindre(x, 0.05, z, 0.015, 0.75, SOMBRE);
      d.boite(0, -0.3, 0, 0.5, 0.36, 0.5, BOIS);
    });
  }
  // avion en papier sur une boucle, incliné dans les virages
  function avion(d, t, x, y, z, rx, rz, taille, c, sens = 1) {
    const a = t * sens;
    d.ici(x + rx * cos(a), y + sin(a * 2 + x) * 0.6, z + rz * sin(a), () => {
      d.tourner("y", Math.atan2(-rx * sin(a) * sens, rz * cos(a) * sens));
      d.tourner("x", -cos(a * 2 + x) * 0.22 * sens);
      d.tourner("z", -0.42 * sens);
      d.avion(taille, c);
    });
  }
  function grue(d, m, h, c) { // grue de chantier : elle monte la pile feuille par feuille
    d.boite(0, 0, 0, 1.3, 0.22, 1.3, SOMBRE);
    for (let i = 0; i < 9; i++) {
      const y = 0.22 + (i * h) / 9, e = h / 9;
      for (const [x, z] of [[-0.2, -0.2], [0.2, -0.2], [0.2, 0.2], [-0.2, 0.2]]) d.boite(x, y, z, 0.07, e, 0.07, c);
      d.boite(0, y, 0, 0.46, 0.06, 0.46, c);
    }
    d.ici(0, h + 0.22, 0, () => {
      const a = sin(m.t * 0.42) * 0.42;
      d.tourner("y", -0.35 + a);
      d.boite(0, 0, 0, 0.6, 0.5, 0.6, PAPIER);
      d.boite(-2.2, 0.5, 0, 6.2, 0.16, 0.26, c);
      d.boite(1.35, 0.1, 0, 0.7, 0.42, 0.5, SOMBRE);
      d.boite(0, 0.5, 0, 0.16, 1.1, 0.16, c);
      const x = -3.3 + 1.1 * sin(m.t * 0.6), l = 1.3 + 0.7 * sin(m.t * 0.85 + 1);
      d.boite(x, 0.38, 0, 0.42, 0.14, 0.36, SOMBRE);
      d.boite(x, 0.38 - l, 0, 0.03, l, 0.03, SOMBRE);
      d.ici(x, 0.2 - l, 0, () => { d.tourner("y", m.t * 0.7); for (let i = 0; i < 4; i++) d.boite(0, 0.03 + i * 0.05, 0, 0.7, 0.04, 0.5, i % 2 ? PAPIER : JAUNE); });
    });
  }
  function barriere(d, a, c) { // a : 0 fermée, 1 ouverte
    d.boite(0, 0, 0, 0.44, 1.05, 0.44, c);
    d.boule(0, 1.18, 0, 0.13, a > 0.5 ? VERT : ROUGE, true);
    d.ici(0, 0.85, 0.28, () => { d.tourner("z", a * 1.25); for (let i = 0; i < 7; i++) d.boite(0.3 + i * 0.4, -0.08, 0, 0.4, 0.16, 0.08, i % 2 ? PAPIER : ROUGE); });
  }

  // --- véhicules du convoi des années (nez vers +x, posés à y = 0) ---
  function rouesDe(d, xs, r, a, z = 0.42) {
    for (const x of xs) for (const s of [1, -1]) d.ici(x, r, s * z, () => { d.tourner("z", -a); d.cylindre(0, 0, 0, r, 0.1, SOMBRE, "z"); d.boite(0, -r * 0.8, s * 0.06, 0.06, r * 1.6, 0.03, PAPIER); });
  }
  // `voiture(recul, f)` place une voiture derrière la tête du convoi
  const VEHICULES = {
    economique(d, t, a, voiture) { // locomotive et deux wagons de feuilles
      voiture(0, () => {
      d.boite(0, 0.28, 0, 1.9, 0.18, 0.8, SOMBRE);
      d.cylindre(0.3, 0.82, 0, 0.36, 1.25, BLEU, "x");
      d.cylindre(0.95, 0.82, 0, 0.37, 0.1, JAUNE, "x");
      d.boite(-0.62, 0.46, 0, 0.62, 0.95, 0.82, PAPIER);
      d.boite(-0.62, 1.41, 0, 0.8, 0.1, 0.96, ROUGE);
      d.boite(-0.62, 0.95, 0.42, 0.34, 0.3, 0.03, BLEU);
      d.piquet(0.6, 1.1, 0, 0.12, 0.42, SOMBRE);
      d.boule(0.1, 1.2, 0, 0.13, JAUNE);
      fumee(d, t * 1.6, 0.6, 1.6, 0, PAPIER, 0.62);
      rouesDe(d, [-0.6, 0, 0.6], 0.25, a);
      });
      for (const k of [1, 2]) voiture(1.72 * k, () => {
        d.boite(0, 0.3, 0, 1.45, 0.14, 0.8, BOIS);
        for (let i = 0; i < 5; i++) d.boite(0, 0.44 + i * 0.11, 0, 1.2 - (i % 2) * 0.05, 0.1, 0.62, i % 2 ? PAPIER : CREME);
        d.boite(0.85, 0.34, 0, 0.3, 0.06, 0.1, SOMBRE);
        rouesDe(d, [-0.45, 0.45], 0.2, a);
      });
    },
    libertes_publiques(d, t, a, voiture) { // fourgons à gyrophare
      for (const n of [0, 1]) voiture(2.9 * n, () => {
      d.boite(-0.35, 0.3, 0, 2, 1.15, 1, PAPIER);
      d.boite(0.95, 0.3, 0, 0.7, 0.62, 1, PAPIER);
      d.boite(0.68, 0.92, 0, 0.08, 0.45, 0.9, BLEU);
      d.boite(-0.35, 0.72, 0, 2.04, 0.2, 1.04, BLEU);
      d.boite(1.3, 0.42, 0, 0.05, 0.14, 0.8, JAUNE);
      const k = (t * 2.4) % 1 < 0.5;
      d.boite(-0.15, 1.45, 0.2, 0.3, 0.2, 0.3, k ? BLEU : SOMBRE, true);
      d.boite(-0.15, 1.45, -0.2, 0.3, 0.2, 0.3, k ? SOMBRE : ROUGE, true);
      rouesDe(d, [-0.9, 0.8], 0.29, a, 0.5);
      });
    },
    societale(d, t, a, voiture) { // autobus et ses passagers
      voiture(0, () => {
      d.boite(0, 0.3, 0, 2.9, 0.7, 1, JAUNE);
      d.boite(0, 1.5, 0, 2.95, 0.12, 1.04, JAUNE);
      for (const x of [-1.4, -0.7, 0, 0.7, 1.4]) d.boite(x, 1, 0, 0.08, 0.5, 0.96, JAUNE);
      for (let i = 0; i < 4; i++) d.boule(-1.05 + i * 0.7, 1.15 + abs(sin(t * 5 + i)) * 0.04, 0.15, 0.17, PEAUX[i % 4]);
      d.boite(1.48, 0.42, 0, 0.06, 0.14, 0.8, PAPIER);
      rouesDe(d, [-0.9, 0.9], 0.29, a, 0.5);
      });
    },
  };

  // --- impressions (toiles 2D collées sur les pages) ---
  function toile2d(l, h, f) {
    const t = document.createElement("canvas");
    t.width = l;
    t.height = h;
    f(t.getContext("2d"), l, h);
    return t;
  }
  const mot = (texte, couleur) => toile2d(1024, 512, (g, l, h) => { // mot tamponné, encre irrégulière
    g.fillStyle = couleur;
    g.textAlign = "center";
    g.textBaseline = "middle";
    let taille = 430;
    do g.font = `900 ${(taille -= 10)}px Archivo, 'Arial Black', sans-serif`;
    while (g.measureText(texte).width > l * 0.8);
    g.fillText(texte, l / 2, h * 0.53);
    g.lineWidth = 16;
    g.strokeStyle = couleur;
    g.strokeRect(34, 34, l - 68, h - 68);
    g.globalCompositeOperation = "destination-out";
    const r = globalThis.Feuilles.alea(7);
    for (let i = 0; i < 900; i++) {
      g.globalAlpha = 0.25 + 0.7 * r();
      g.beginPath();
      g.arc(r() * l, r() * h, 0.6 + 3.2 * r() ** 4, 0, 7);
      g.fill();
    }
  });

  // Une coupure de presse : le vrai titre dans la mise en page du site (pas celle du journal),
  // le mot qui compte surligné, et des lignes grises à la place du texte.
  const coupure = ({ titre, journal }) => toile2d(896, 758, (g, l, h) => {
    const M = 52, [nom, an] = journal.split(/,\s*(?=\d+$)/);
    g.fillStyle = "#1a1d1e";
    g.textBaseline = "alphabetic";
    g.font = "800 38px Archivo, 'Arial Black', sans-serif";
    g.fillText(nom.toUpperCase(), M, 78);
    g.textAlign = "right";
    g.fillText(an || "", l - M, 78);
    g.textAlign = "left";
    g.fillRect(M, 100, l - 2 * M, 7);
    let taille = 128, lignes;
    do {
      g.font = `900 ${(taille -= 4)}px Archivo, 'Arial Black', sans-serif`;
      lignes = [[]];
      for (const mot of titre.split(/[ \n]+/)) {
        if (lignes.at(-1).length && g.measureText([...lignes.at(-1), mot].join(" ")).width > l - 2 * M) lignes.push([]);
        lignes.at(-1).push(mot);
      }
    } while (taille > 40 && (lignes.length * taille > 440 || lignes.some((x) => g.measureText(x.join(" ")).width > l - 2 * M)));
    lignes.forEach((x, i) => {
      const y = 122 + taille * (i + 0.86);
      let debut = M;
      for (const mot of x) {
        const long = g.measureText(mot).width;
        if (/lib[ée]ral|Thatcher/i.test(mot)) {
          g.fillStyle = "#ffd166";
          g.beginPath();
          g.moveTo(debut - 10, y - taille * 0.74); g.lineTo(debut + long + 12, y - taille * 0.8);
          g.lineTo(debut + long + 6, y + taille * 0.17); g.lineTo(debut - 14, y + taille * 0.21);
          g.fill();
        }
        g.fillStyle = "#1a1d1e";
        g.fillText(mot, debut, y);
        debut += long + g.measureText(" ").width;
      }
    });
    g.fillStyle = "#c9c3b6";
    const haut = 122 + taille * lignes.length + 44, col = (l - 2 * M - 40) / 2;
    for (let y = haut, i = 0; y < h - 40; y += 27, i++) for (const c of [0, 1]) g.fillRect(M + c * (col + 40), y, col * ((i * 7 + c * 3) % 5 === 4 ? 0.62 : 1), 10);
  });
  const enseigne = (texte) => toile2d(640, 112, (g, l, h) => {
    g.fillStyle = "#1a1d1e";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 78px Archivo, 'Arial Black', sans-serif";
    g.fillText(texte, l / 2, h * 0.55);
  });

  // --- Paris en papier ------------------------------------------------------------------------
  const FENETRES = 0.25; // façade à fenêtres, dessinées par la carte graphique
  const FER = rgb("#a8593a"), ZINC = rgb("#8e9fb8"), PIERRE = ["#f3ead6", "#eadfc8", "#f7f0e0", "#e4d6ba"].map(rgb), FLEUVE = rgb("#9aa8ee");
  function poutre(d, a, b, e, c) { // barre droite entre deux points
    const [x, y, z] = [0, 1, 2].map((i) => b[i] - a[i]), l = Math.hypot(x, y, z);
    d.ici(...a, () => { d.tourner("y", Math.atan2(x, z)); d.tourner("x", Math.atan2(Math.hypot(x, z), y)); d.boite(0, 0, 0, e, l, e, c); });
  }
  function tourEiffel(d, t) { // haute de 8 : quatre pieds courbes, trois étages, un phare
    const profil = [[1.55, 0], [1.02, 1.5], [0.68, 2.9], [0.36, 4.6], [0.16, 6.3], [0.07, 7.4]], ep = [0.3, 0.24, 0.19, 0.14, 0.1];
    for (let k = 0; k < 5; k++) for (const [sx, sz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      const [r0, y0] = profil[k], [r1, y1] = profil[k + 1];
      poutre(d, [sx * r0, y0, sz * r0], [sx * r1, y1, sz * r1], ep[k], FER);
      if (k < 3) { // croisillons
        const [a, b] = sx === sz ? [[sx * r0, y0, sz * r0], [-sx * r1, y1, sz * r1]] : [[sx * r0, y0, sz * r0], [sx * r1, y1, -sz * r1]];
        if (k) poutre(d, a, b, 0.07, FER);
      }
    }
    for (const [y, l, h] of [[1.45, 2.5, 0.2], [2.85, 1.75, 0.18], [6.25, 0.55, 0.16]]) d.boite(0, y, 0, l, h, l, FER);
    for (const [x, z, a] of [[0, 1.3, 0], [0, -1.3, 0], [1.3, 0, 1], [-1.3, 0, 1]]) for (let i = 0; i < 6; i++) { // arches
      const u = (i / 6) * PI, v = ((i + 1) / 6) * PI, q = (w) => (a ? [x, 0.35 + sin(w) * 0.85, cos(w) * 0.95] : [cos(w) * 0.95, 0.35 + sin(w) * 0.85, z]);
      poutre(d, q(u), q(v), 0.09, FER);
    }
    d.cylindre(0, 7.3, 0, 0.035, 0.9, FER);
    d.boule(0, 7.45, 0, (t * 0.7) % 1 < 0.5 ? 0.16 : 0.11, JAUNE, true);
  }
  function arcDeTriomphe(d) {
    for (const s of [-1, 1]) d.boite(s * 0.72, 0, 0, 0.7, 1.5, 0.95, PIERRE[1]);
    d.boite(0, 1.5, 0, 2.14, 0.42, 0.95, PIERRE[1]);
    d.boite(0, 1.92, 0, 2.34, 0.12, 1.12, PIERRE[2]);
    d.boite(0, 2.04, 0, 2.1, 0.34, 0.92, PIERRE[1]);
    d.boite(0, 2.38, 0, 2.3, 0.08, 1.05, PIERRE[2]);
  }
  // Immeubles : tirés au sort une fois pour toutes, hors des places réservées aux monuments.
  const PATES = (() => {
    const r = globalThis.Feuilles.alea(23), l = [];
    for (let gz = 0; gz < 9; gz++) for (let gx = -13; gx <= 13; gx++) {
      const x = gx * 1.72 + (r() - 0.5) * 0.3, z = -1.2 - gz * 1.75 + (r() - 0.5) * 0.25;
      const h = 0.95 + 1.15 * r() ** 1.4 + gz * 0.05, a = [r(), r(), r()];
      if ((abs(x) < 6.3 && z > -5.6) || Math.hypot(x - 8.6, z + 6.6) < 3 || (abs(x + 8.2) < 2.1 && z > -3.4) || (abs(x - 8.4) < 3.3 && z > -2.6)) continue;
      l.push({ x, z, l: 1.18 + 0.3 * a[0], p: 1.2 + 0.25 * a[1], h, c: PIERRE[floor(a[2] * 4)], quand: 0.15 + 0.055 * Math.hypot(x, z + 3), cheminee: a[0] - 0.5 });
    }
    return l;
  })();
  const nuage = (d, k, c) => { for (const [x, y, r] of [[-0.9, 0, 0.5], [-0.2, 0.22, 0.72], [0.62, 0.05, 0.55], [1.15, -0.05, 0.34]]) d.boule(x * k, y * k, 0, r * k, c); };
  function paris(d, m, c) { // la ville se déplie en cercles, à partir de la fresque
    for (const b of PATES) {
      const k = m.pop(b.quand);
      if (k < 0.01) continue;
      d.boite(b.x, 0, b.z, b.l, b.h * k, b.p, b.c, FENETRES);
      d.boite(b.x, b.h * k, b.z, b.l * 1.04, 0.07 * k, b.p * 1.04, PIERRE[2]);
      d.boite(b.x, (b.h + 0.07) * k, b.z, b.l * 0.9, 0.3 * k, b.p * 0.88, ZINC);
      d.boite(b.x + b.cheminee * 0.7, (b.h + 0.3) * k, b.z, 0.16, 0.3 * k, 0.3, FER);
    }
    d.ici(8.6, 0, -6.6, () => { d.echelle(1.12, 1.12 * m.pop(0.55), 1.12); tourEiffel(d, m.t); });
    d.ici(-8.2, 0, -1.3, () => { d.echelle(1.15, 1.15 * m.pop(0.45), 1.15); d.tourner("y", 0.35); arcDeTriomphe(d); });
    d.ici(8.4, 0, -0.9, () => { d.echelle(1.25, 0.85 * m.pop(0.7), 0.9); temple(d, m.t, PIERRE[2]); });
    // la Seine, ses quais, deux ponts et un bateau
    const eau = m.pop(0.2);
    d.boite(0, 0.01, 4.3, 52 * eau, 0.03, 2.5, FLEUVE, 1);
    for (const z of [2.95, 5.65]) d.boite(0, 0, z, 52 * eau, 0.16, 0.22, PIERRE[1]);
    for (let i = 0; i < 16; i++) { const u = (i * 0.618 + m.t * 0.006 * (1 + (i % 3))) % 1; d.boite(-24 + 48 * u, 0.045, 3.4 + (i % 5) * 0.45, 0.9 + (i % 3) * 0.4, 0.012, 0.05, PAPIER, 1); }
    for (const x of [-6.4, 6.4]) d.ici(x, 0, 4.3, () => {
      const k = m.pop(0.9);
      d.echelle(1, k, 1);
      d.boite(0, 0.42, 0, 1.05, 0.14, 3.2, PIERRE[2]);
      for (const s of [-0.5, 0.5]) d.boite(s, 0.56, 0, 0.07, 0.16, 3.2, PIERRE[1]);
      for (const z of [-0.6, 0.6]) d.boite(0, 0, z, 0.9, 0.42, 0.3, PIERRE[1]);
    });
    for (const [vite, dec, sens, col] of [[0.022, 0.36, 1, ROUGE], [0.017, 0.8, -1, JAUNE]]) { // bateaux-mouches
      const u = (m.t * vite + dec) % 1, x = sens * (-19 + 38 * u);
      d.ici(x, 0.06 + 0.02 * sin(m.t * 2 + dec * 9), sens > 0 ? 4.75 : 3.8, () => {
        d.echelle(0.62 * m.pop(1));
        d.boite(0, 0, 0, 3.1, 0.3, 0.86, col);
        d.ici(sens * 1.55, 0.15, 0, () => { d.tourner("y", PI / 4); d.boite(0, -0.15, 0, 0.6, 0.3, 0.6, col); });
        d.boite(-0.1, 0.3, 0, 2.5, 0.34, 0.7, PAPIER, FENETRES);
        d.boite(-0.1, 0.64, 0, 2.6, 0.07, 0.78, col);
        for (let i = 0; i < 4; i++) d.boule(-1 + i * 0.6, 0.84, 0, 0.13, PEAUX[i]);
      });
    }
    for (let i = 0; i < 15; i++) { const x = -15.4 + i * 2.2; if (abs(abs(x) - 6.4) > 0.8) d.ici(x, 0, 2.45, () => { d.echelle(0.72 * m.pop(0.8 + 0.03 * i)); arbre(d, 0, 0, 1); }); }
    for (let i = 0; i < 6; i++) { // voitures sur le quai
      const sens = i % 2 ? 1 : -1, u = (m.t * (0.03 + 0.008 * (i % 3)) + i * 0.29) % 1;
      d.ici(sens * (-18 + 36 * u), 0.05, 1.45 + 0.4 * (i % 2), () => { d.echelle(0.5 * m.pop(1.1)); d.boite(0, 0, 0, 1, 0.3, 0.5, HABITS[i]); d.boite(-0.05, 0.3, 0, 0.55, 0.24, 0.44, PAPIER); });
    }
    [[-12.5, 9.5, -9, 1.5], [-4, 14.6, -12, 1.2], [12.6, 11.4, -10, 1.4], [16, 7.6, -12, 1]].forEach(([x, y, z, k], i) => d.ici(x + sin(m.t * 0.1 + i * 2) * 1.2, y, z, () => { d.echelle(m.pop(0.5 + i * 0.15)); nuage(d, k, c.feuille); }));
    d.ici(-7.6, 6.4, -5, () => { d.echelle(0.95 * m.pop(1.3)); montgolfiere(d, m.t, ORANGE); });
    d.ici(12.4, 7.4, -7, () => { d.echelle(0.75 * m.pop(1.5)); montgolfiere(d, m.t + 3, VERT); });
  }

  // --- fresque : une image par face, une feuille par case ---------------------------------------
  const serrer = (c) => c.reduce((n, v) => n * 256 + Math.round(255 * borner(v)), 0); // trois couleurs en un nombre
  function cases(l, h, dessiner) { // l'image réduite à l × h cases : moyenne de 4 × 4 pixels
    const F = 4, p = toile2d(l * F, h * F, dessiner).getContext("2d").getImageData(0, 0, l * F, h * F).data, r = new Float32Array(l * h * 4);
    for (let y = 0; y < h * F; y++) for (let x = 0; x < l * F; x++) {
      const o = 4 * (y * l * F + x), k = 4 * (floor(y / F) * l + floor(x / F)), a = p[o + 3] / 255 / (F * F);
      for (let c = 0; c < 3; c++) r[k + c] += (p[o + c] / 255) * a;
      r[k + 3] += a;
    }
    return r;
  }
  let visage = null; // le même portrait sert à l'ouverture et à la fin
  function portrait(photo, l, h) { // sept tons d'encre pour le visage ; le fond, trouvé depuis les bords, passe en bleu
    const p = cases(l, h, (g, L, H) => { g.imageSmoothingQuality = "high"; g.drawImage(photo, 10, 0, 780, 900, 0, 0, L, H); });
    const dehors = new Uint8Array(l * h), file = [];
    const voir = (i, j) => {
      const k = j * l + i;
      if (i < 0 || j < 0 || i >= l || j >= h || dehors[k] || p[4 * k + 3] > 0.075) return;
      if (j > h * 0.655 && i > l * 0.352 && i < l * 0.79) return; // le col blanc touche le fond : il reste blanc
      dehors[k] = 1;
      file.push([i, j]);
    };
    for (let i = 0; i < l; i++) voir(i, 0);
    for (let j = 0; j < h; j++) { voir(0, j); voir(l - 1, j); }
    while (file.length) { const [i, j] = file.pop(); voir(i + 1, j); voir(i - 1, j); voir(i, j + 1); voir(i, j - 1); }
    const bleus = ["#6f82e4", "#93a2ee"].map((x) => serrer(rgb(x)));
    return Uint32Array.from({ length: l * h }, (_, k) => {
      const i = k % l, j = floor(k / l);
      if (min(i, j, l - 1 - i, h - 1 - j) < 2) return serrer(ENCRE);
      if (dehors[k]) return bleus[(floor(i / 2) + floor(j / 2)) % 2];
      return serrer(meler(PAPIER, ENCRE, Math.round(6 * lisse((p[4 * k + 3] - 0.03) / 0.84)) / 6));
    });
  }
  function affiche(l, h, fond, lignes) { // le verso : quelques mots, aussi grands que possible
    const p = cases(l, h, (g, L, H) => {
      g.fillStyle = fond;
      g.fillRect(0, 0, L, H);
      g.textAlign = "center";
      g.textBaseline = "alphabetic";
      const tailles = lignes.map(([x]) => { g.font = "900 100px Archivo, 'Arial Black', sans-serif"; return min((100 * L * 0.88) / g.measureText(x).width, (H * 0.86) / 0.72); });
      const total = tailles.reduce((a, t) => a + t * 0.72, 0), jeu = min(0.055 * H, max(0, (H * 0.9 - total) / max(1, lignes.length - 1)));
      const k = min(1, (H * 0.9 - jeu * (lignes.length - 1)) / total);
      let y = (H - total * k - jeu * (lignes.length - 1)) / 2;
      lignes.forEach(([x, c], i) => { const t = tailles[i] * k; g.font = `900 ${t}px Archivo, 'Arial Black', sans-serif`; g.fillStyle = c; g.fillText(x, L / 2, y + t * 0.72); y += t * 0.72 + jeu; });
    });
    return Uint32Array.from({ length: l * h }, (_, k) => serrer([p[4 * k], p[4 * k + 1], p[4 * k + 2]]));
  }

  // --- scènes ---------------------------------------------------------------------------------
  const pc = (x) => `${Math.round(100 * x)} %`;
  // format des feuilles : une pile de `n` monte à `haut`, sur une base de `l` × `p`
  function format(n, haut, l, p, etages) {
    const cases = max(1, n / etages), cols = max(1, Math.round(Math.sqrt((cases * l) / p))), rangees = max(1, Math.round(cases / cols));
    return { cols, rangees, l: l / cols, p: p / rangees, e: haut / Math.ceil(n / (cols * rangees)) };
  }
  const hauteur = (n, f) => Math.ceil(n / (f.cols * f.rangees)) * f.e;
  const teintes = (sombre, fond) => sombre
    ? { feuille: rgb("#f4f1ea"), neutre: meler(fond, PAPIER, 0.45), accent: JAUNE, corps: rgb("#f4f1ea"), pale: meler(fond, PAPIER, 0.3) }
    : { feuille: PAPIER, neutre: GRIS, accent: JAUNE, corps: CREME, pale: rgb("#e9e3d6") };

  const SCENES = {
    // Ouverture et final : au-dessus d'un Paris en papier, les feuilles s'assemblent en un portrait
    // géant, une feuille par article. Au verso, la question ; à la fin, la réponse.
    fresque({ photo, total, verdict, final, c }) {
      const l = Math.round(Math.sqrt((total * 780) / 900)), h = floor(total / l), PAS = 0.0745, L = l * PAS, H = h * PAS, Y = 1.15, Z = -3;
      const mots = final ? verdict.toUpperCase().split(/\s+/) : ["?"];
      const verso = () => final ? affiche(l, h, "#1a1d1e", mots.map((x) => [x, x === "NON" ? "#ff6a4d" : "#fffdf6"])) : affiche(l, h, "#ffd166", mots.map((x) => [x, "#1a1d1e"]));
      const MONTAGE = final ? 3.7 : 5.2;
      let montree = false, geste = -9, plan = null;
      return {
        get feuilles() { // calculées à la première demande : la fin n'alourdit pas l'ouverture
          return (plan ||= { type: "fresque", x: 0, y: Y, z: Z, cols: l, rangees: h, pas: PAS, recto: (visage ||= portrait(photo(), l, h)), verso: verso(), couleur: c.feuille });
        },
        camera: { x: 0.4, y: 6.55, z: -2, l: 15.8, h: 14.4, tour: -0.2, haut: 0.17, portee: 15, etroit: { x: 0, l: 11.6, h: 13.4 } },
        rythme: final ? [1.7, 1.5, 2.4] : [2, 2.7, 2.4],
        mode: 4,
        approche: final ? 0 : 0.42, // en défilant, on s'avance vers le portrait
        envol: { y: 7, recul: 0.75, tour: 1.15, haut: 0.95 }, // point de départ de la caméra, haut dans le ciel
        mur: { z: Z, x: L / 2 + 0.5, bas: Y - 0.5, haut: Y + H + 0.5 },
        // à l'ouverture, la nuée arrive derrière le lecteur et passe par-dessus son épaule
        depart(im) {
          const n = im.rangs.length, C = globalThis.Feuilles.CHAMPS, t = im.t.slice(), v = new Float32Array(3 * n), r = globalThis.Feuilles.alea(41);
          for (let i = 0; i < n; i++) {
            const q = im.rangs[i], a = 11 * q + 1.5 * r(), e = 4 + 6 * Math.sqrt(r()), k = 0.7 + 0.6 * r();
            t.set([cos(a) * e * 1.5 - 3, 11 + sin(a) * e * 0.8, 9 + 30 * q + 4 * r()], C * i);
            t.set([0.34 * k, 0.012, 0.46 * k], C * i + 8);
            t.set(r() < 0.14 ? JAUNE : c.feuille, C * i + 12);
            v.set([-sin(a) * 9, cos(a) * 5, -7], 3 * i);
          }
          return { ...im, t, v };
        },
        entrer() { montree = false; geste = -9; },
        clic(t, p, m) { m.vague(p ? p[0] : 0, p ? p[1] : Y); geste = t; },
        effleurer(t) { geste = t; },
        objets(d, m) {
          paris(d, m, c);
          d.ici(0, 0, Z, () => { // l'échafaudage qui porte la fresque
            d.echelle(1, m.pop(0.1), 1);
            for (const s of [-1, 1]) {
              d.boite(s * (L / 2 + 0.16), 0, -0.1, 0.2, Y + H + 0.45, 0.2, BOIS);
              poutre(d, [s * L * 0.36, 0, -3], [s * L * 0.36, H * 0.72, -0.3], 0.16, BOIS);
            }
            d.boite(0, Y - 0.34, -0.1, L + 0.9, 0.2, 0.34, BOIS);
            d.boite(0, Y + H + 0.14, -0.1, L + 0.9, 0.2, 0.3, BOIS);
            for (let i = 0; i < 6; i++) d.boite(-L / 2 + 0.6 + (i * (L - 1.2)) / 5, 0, -0.1, 0.16, Y - 0.3, 0.16, BOIS);
          });
          const nb = final ? 46 : 13; // les passants lèvent la tête
          for (let i = 0; i < nb; i++) {
            const u = (i * 0.618) % 1, v = (i * 0.383 + 0.2) % 1;
            personne(d, -5.6 + 11.2 * u, 0, -1.6 + 2.6 * v, 0.66 * m.pop(1 + 0.03 * i), i, m.t * (final && montree ? 7 : 2.4) + i * 1.3);
          }
          for (const [vite, dec, x, y, z, rx, rz, k, col, s] of [[0.42, 0, 0, 8, -2, 8.5, 5, 0.95, JAUNE, 1], [0.34, 2.5, 1, 11, -3, 9.5, 6, 0.8, PAPIER, -1], [0.5, 4, -1, 4.4, 1, 7.5, 2.4, 0.7, ROUGE, 1]])
            avion(d, m.t * vite + dec, x, y, z, rx, rz, k * m.pop(1.6), col, s);
          if (m.reste < 1 || m.age < MONTAGE) return;
          if (final && !montree) { m.vague(-L / 2, Y); geste = m.t + 2; } // la réponse se retourne, feuille après feuille
          if (!final) { // sans geste du lecteur, un souffle montre de temps en temps qu'il y a un verso
            const u = ((m.age - MONTAGE) % 9) / 1.7;
            if (u < 1 && m.t - geste > 4) m.toucher(-L / 2 + L * u, Y + H * (0.5 + 0.3 * sin(u * 6.3)));
          }
          montree = true;
        },
      };
    },

    // « On entend souvent dire… » : les titres sortent du kiosque l'un après l'autre, se déplient
    // devant le lecteur, puis vont pendre au fil.
    kiosque({ coupures, annoncer, c }) {
      const L = 5.2, H = 4.4, KX = 3.75, MAT = [-6.3, 1.45], Z = -1.1, nb = coupures.length;
      const images = [], u = Array(nb).fill(0), vues = Array(nb).fill(false);
      const fil = (x) => 6.75 - 0.45 * (1 - ((x + 2.425) / 3.875) ** 2); // la corde pend un peu
      const repos = (k) => { const x = -5.35 + (k * 5.85) / max(1, nb - 1); return [x, fil(x) - H * 0.25, Z + 0.06, 0.25]; };
      const DEVANT = [-2.35, 0.55, 2.3, 1], SORTIE = [KX, 1.7, 1.1, 0.1], CLIENTS = [[1.7, 2.5], [2.95, 2.9], [4.05, 2.35]];
      let courant = -1, depuis = 0, tenu = false, avant = 0, tour = 0, panneau = null;
      const image = (k, texture) => (images[k] ||= texture(coupure(coupures[k])));
      const aller = (k, t) => { if (k === 0 && courant === nb - 1) tour++; courant = k; depuis = t; annoncer(k); };
      return {
        feuilles: { type: "tours", x: 0, y: 0, z: 0, cols: 1, rangees: 1, l: 0.95, p: 1.2, e: 0.035, couleur: c.feuille, tours: [{ n: 34, x: 6.15, z: 0.5 }, { n: 22, x: 6.3, z: 1.95 }, { n: 12, x: -5.6, z: 0.9 }] },
        camera: { x: -0.05, y: 3.35, l: 14.3, h: 8.2, tour: -0.2, haut: 0.15, portee: 11, etroit: { x: 0.55, l: 11.6, h: 8.4 } },
        rythme: [1.5, 0.8, 3],
        preparer(texture) { // une image par appel ; rend vrai tant qu'il en reste
          panneau ||= texture(enseigne("JOURNAUX"));
          const k = coupures.findIndex((_, i) => !images[i]);
          if (k >= 0) image(k, texture);
          return k >= 0 && k < nb - 1;
        },
        entrer() { u.fill(0); vues.fill(false); courant = -1; tour = 0; tenu = false; },
        clic(t) { aller((courant + 1) % nb, t); },
        choisir(k) { tenu = k >= 0; if (k >= 0 && k !== courant) aller(k, avant); }, // un titre de la liste survolé
        objets(d, m) {
          const dt = borner(m.t - avant, 0, 0.05);
          avant = m.t;
          panneau ||= m.texture(enseigne("JOURNAUX"));
          if (courant < 0 ? m.age > 1 : !tenu && m.t - depuis > (tour ? 4.4 : 2.7)) aller((courant + 1) % nb, m.t);

          d.ici(KX, 0, 0, () => { // le kiosque
            const k = m.pop(0.05);
            d.echelle(k, m.pop(0.12), k);
            d.boite(0, 0, 0, 3.7, 0.22, 3, SOMBRE);
            d.boite(0, 0.22, -0.55, 3.1, 3.1, 1.5, VERT);
            d.boite(0, 1.35, 0.21, 2.6, 1.75, 0.04, SOMBRE);
            d.boite(0, 0.22, 0.75, 3.1, 1.02, 0.95, VERT);
            d.boite(0, 1.24, 0.8, 3.35, 0.12, 1.15, BOIS);
            for (const s of [-1, 1]) d.boite(s * 1.47, 1.3, 0.72, 0.16, 2, 0.16, VERT);
            for (let i = 0; i < 4; i++) d.boite(-1.05 + i * 0.7, 0.42, 1.24, 0.52, 0.66, 0.04, [JAUNE, PAPIER, ROUGE, BLEU][i]);
            personne(d, 0.1, 0.85, 0.5, 1.05, 3, m.t * 2.2);
            for (const s of [-0.95, 0.95]) for (let i = 0; i < 4; i++) d.boite(s, 1.36 + i * 0.07, 0.95, 0.62, 0.06, 0.5, i % 2 ? CREME : PAPIER);
            d.ici(0, 3.3, 0.35, () => { d.tourner("x", 0.42); for (let i = 0; i < 9; i++) d.boite(-1.6 + i * 0.4, -0.05, 0.72, 0.4, 0.08, 1.5, i % 2 ? PAPIER : ROUGE); }); // store
            d.boite(0, 3.3, -0.4, 3.5, 0.24, 2, VERT);
            d.ici(0, 3.54, 0.52, () => { d.boite(0, 0, -0.05, 2.9, 0.56, 0.08, PAPIER); d.page({ image: panneau, l: 2.9, h: 0.52, couleur: PAPIER }); });
            d.cylindre(0, 3.54, -0.6, 1, 0.5, VERT);
            d.ici(0, 4.04, -0.6, () => { d.echelle(1, 0.72, 1); d.boule(0, 0, 0, 1, VERT); });
            d.cone(0, 4.7, -0.6, 0.12, 0.5, JAUNE);
            d.boule(0, 5.22, -0.6, 0.12, JAUNE);
          });

          for (const x of MAT) d.ici(x, 0, Z, () => { d.echelle(1, m.pop(0.25), 1); d.cylindre(0, 0, 0, 0.09, 6.95, BOIS); d.boule(0, 7, 0, 0.16, ROUGE); d.cylindre(0, 0, 0, 0.42, 0.16, SOMBRE); });
          const tendu = m.pop(0.55), pas = (MAT[1] - MAT[0]) / 14;
          for (let i = 0; i < 14 * tendu; i++) { // la corde, en petits segments
            const x0 = MAT[0] + i * pas, y0 = fil(x0), y1 = fil(x0 + pas);
            d.ici(x0 + pas / 2, (y0 + y1) / 2, Z, () => { d.tourner("z", Math.atan2(y1 - y0, pas)); d.boite(0, 0, 0, Math.hypot(pas, y1 - y0) + 0.02, 0.035, 0.035, SOMBRE); });
          }

          coupures.forEach((_, k) => {
            u[k] = borner(u[k] + borner((k === courant ? 1 : 0) - u[k], -dt / 0.85, dt / 0.95));
            const v = lisse(u[k]), pend = vues[k];
            if (u[k] > 0.98) vues[k] = true;
            if (!pend && !u[k]) return; // encore dans le kiosque
            const a = pend ? repos(k) : SORTIE, [x, y, z, s] = a.map((e, i) => e + (DEVANT[i] - e) * v);
            if (pend && v < 0.6) for (const e of [-0.42, 0.42]) d.boite(a[0] + e, fil(a[0] + e) - 0.12, Z + 0.1, 0.09, 0.24, 0.12, JAUNE); // pinces
            d.ici(x, y + (pend ? 0 : 1.5 * sin(PI * v)), z + 0.9 * sin(PI * v), () => {
              d.tourner("y", 0.1 * v + (pend ? 0 : 5.2 * (1 - v)));
              d.tourner("z", (pend ? 0.045 * sin(m.t * 1.3 + k * 1.7) * (1 - v) : -0.5 * (1 - v)) - 0.02 * v);
              d.echelle(s * m.reste);
              d.page({ image: image(k, m.texture), l: L, h: H, couleur: PAPIER, pli: 0.6 * v, vent: 0.12 });
            });
          });

          CLIENTS.forEach(([x, z], i) => personne(d, x, 0, z, m.pop(0.7 + i * 0.12), i, m.t * 3.2 + i * 1.4));
          avion(d, m.t * 0.4, 0.4, 6.2, -2.6, 7.4, 2.2, 0.85 * m.pop(1.8), c.accent);
        },
        // les clients en parlent, chacun son tour
        reperes: ["libéral !", "ultralibéral !", "néolibéral !"].map((texte, i) => ({
          texte, classe: "bulle haut",
          place: (m) => { const p = (m.t * 0.24 + 1 - i / 3) % 1; return [CLIENTS[i][0], 1.5, CLIENTS[i][1], lisse(p * 14) * lisse((0.36 - p) * 14)]; },
        })),
      };
    },

    // « Non. » : un tampon géant frappe la page, le choc fait sauter les feuilles.
    tampon({ texte, c }) {
      let image = null, avant = -1, coup = null;
      const L = 10.4, P = 5.2, FRAPPE = 1.12;
      return {
        feuilles: { type: "sol", x: 0, z: 0, nb: 1100, vide: [L / 2 + 0.3, P / 2 + 0.3], couleur: c.feuille },
        camera: { x: 0.6, y: 0.6, z: -0.2, l: 15, h: 7.4, tour: 0.1, haut: 0.86, portee: 11, etroit: { x: 0, l: 11.4, haut: 0.95 } },
        rythme: [1.5, 0.35, 4],
        preparer(texture) { image ||= texture(mot(texte.toUpperCase(), "#c8322b")); },
        clic(t) { coup = t; },
        entrer() { coup = null; avant = -1; },
        objets(d, m) {
          this.preparer(m.texture);
          const a = coup === null ? m.age : m.t - coup + 0.3;
          if (avant < FRAPPE && a >= FRAPPE && m.reste === 1) m.choc(0, 0, 1.7, 0.03);
          avant = a;
          const k = m.pop(0);
          d.ici(0, 0.03, P / 2, () => { d.tourner("x", -PI / 2); d.page({ image, l: L * k, h: P * k, couleur: PAPIER, encrage: a >= FRAPPE || coup !== null ? 1 : 0 }); });
          const repos = [8.2, 0, -3.5, 0.55];
          const [x, y, z, tour] = clefs(a, [[0.05, ...repos], [0.62, 0, 5.4, -0.2, 0], [0.86, 0, 6, 0, 0], [0.99, 0, 5.6, 0, 0], [FRAPPE, 0, 0, 0, 0], [FRAPPE + 0.2, 0, 0, 0, 0], [FRAPPE + 0.75, 0, 4.8, -0.4, 0], [FRAPPE + 1.6, ...repos]]);
          const ecrase = a > FRAPPE - 0.02 && a < FRAPPE + 0.3 ? 1 - 0.24 * sin(borner((a - FRAPPE + 0.02) / 0.3) * PI) : 1;
          d.ici(x, y + 0.06, z, () => {
            d.tourner("y", tour);
            const petit = 0.5 + 0.5 * borner(1 - x / 8.2);
            d.echelle(k * petit * (2 - ecrase), k * petit * ecrase, k * petit);
            d.boite(0, 0, 0, 9.3, 0.42, 4.3, ROUGE);
            d.boite(0, 0.42, 0, 9.6, 0.62, 4.5, BOIS);
            d.boite(0, 1.04, 0, 4.4, 0.3, 2.3, BOIS);
            d.piquet(0, 1.34, 0, 1.05, 1.5, BOIS);
            d.boule(0, 3.2, 0, 1.02, ROUGE);
          });
          const p = (a - FRAPPE) / 0.9; // poussière soulevée par le coup
          if (p > 0 && p < 1) for (let i = 0; i < 22; i++) {
            const g = (i / 22) * 2 * PI, r = 1 + (1 - (1 - p) ** 3) * (0.5 + 0.16 * sin(i * 5));
            d.boule(cos(g) * 5.1 * r, 0.25 + 1.1 * p * abs(sin(i * 3)), sin(g) * 2.9 * r, 0.42 * (1 - p) * (0.6 + 0.4 * abs(cos(i * 7))), PAPIER);
          }
        },
      };
    },

    // « Libéral ? » : entre chacun et l'État, un mur qui avance ou recule.
    mur({ c }) {
      const X = 6.6, mur = (t) => 2.7 * Math.tanh(2.6 * sin(t * 0.62 + 0.2));
      return {
        feuilles: { type: "sol", x: 1.5, z: -2.5, nb: 240, vide: [X + 2.4, 5.6], couleur: c.feuille },
        camera: { y: 1.1, l: 15.4, h: 8, tour: -0.2, haut: 0.42, portee: 11 },
        rythme: [1.5, 0.5, 3.5],
        objets(d, m) {
          const x = mur(m.t), k = m.pop(0.1);
          d.ici(0, 0, 0, () => {
            d.echelle(k, m.pop(0.05), k);
            d.boite(0, 0, 0, 2 * X + 0.5, 0.3, 5, SOMBRE);
            d.boite((x - X) / 2, 0.3, 0, max(0.1, x + X), 0.1, 4.6, JAUNE);
            d.boite((x + X) / 2, 0.3, 0, max(0.1, X - x), 0.1, 4.6, GRIS);
          });
          d.ici(x, 0.4, 0, () => { // le mur, en briques
            d.echelle(1, m.pop(0.4), 1);
            for (let j = 0; j < 5; j++) for (let i = 0; i < 5; i++) {
              const z = -2.3 + i * 0.92 + (j % 2) * 0.46, l = j % 2 && i === 4 ? 0.46 : 0.92;
              d.boite(0, j * 0.3, z + l / 2, 0.36, 0.28, l * 0.96, ROUGE);
            }
          });
          // les gens se dispersent quand la place grandit, se serrent quand elle diminue
          const place = x + X;
          for (let i = 0; i < 11; i++) {
            const u = (i * 0.618) % 1, v = (i * 0.381 + 0.13) % 1, t = m.t * (0.35 + 0.1 * (i % 3)) + i * 1.9;
            const px = -X + 0.45 + (place - 0.95) * borner(u + 0.16 * sin(t)), pz = -1.9 + 3.8 * borner(v + 0.14 * cos(t * 1.3));
            personne(d, px, 0.4, pz, 0.95 * m.pop(0.45 + i * 0.05), i, m.t * 5 + i);
          }
          const e = 0.62 + (0.52 * (2.7 - x)) / 5.4;
          d.ici((x + X) / 2 + 0.1, 0.4, -0.1, () => { d.echelle(e * m.pop(0.3)); temple(d, m.t, c.corps); });
        },
        reperes: [
          { texte: "la liberté de chacun", place: (m) => [(mur(m.t) - X) / 2, 0.2, 3.5] },
          { texte: "le pouvoir de l'État", place: (m) => [(mur(m.t) + X) / 2, 0.2, 3.5] },
          { texte: "sens libéral →", place: (m) => [mur(m.t), 2.35, 0, borner(mur(m.t) / 1.6)], classe: "sens haut" },
          { texte: "← sens non libéral", place: (m) => [mur(m.t), 2.35, 0, borner(-mur(m.t) / 1.6)], classe: "sens haut" },
        ],
      };
    },

    // Toutes les feuilles tournent autour du nombre d'articles.
    tourbillon({ c }) {
      return {
        feuilles: { type: "tourbillon", x: 0, y: 26, oeil: 5, recul: 26, couleur: c.feuille, accent: c.accent },
        camera: { y: 26, l: 10, h: 10, tour: 0, haut: 0, portee: 24 },
        mode: 1, m: [0, 26, 0, 0],
        rythme: [2.1, 0.8, 5],
        objets(d, m) {
          avion(d, m.t * 0.5, 0, 26, 2, 7.4, 3, 1.1 * m.pop(0.9), JAUNE);
          avion(d, m.t * 0.36 + 3, 0, 27, 0, 9.5, 4, 0.95 * m.pop(1.2), rgb("#7083e6"), -1);
        },
      };
    },

    // Le tri : chaque feuille passe dans la machine, puis sur l'un des deux tapis.
    tri({ total, utiles, c }) {
      const f = { cols: 9, rangees: 8, l: 0.36, p: 0.32, e: 0.026 };
      const h = [utiles, total - utiles].map((n) => hauteur(n, f)), T = [0, 5.1, 0];
      return {
        feuilles: { type: "tours", x: 0, y: 0, z: 0, ...f, tours: [{ n: utiles, x: -4.7, y: 0.2, couleur: JAUNE, cle: 1 }, { n: total - utiles, x: 4.7, y: 0.2, couleur: GRIS }] },
        camera: { y: 2.75, l: 13.6, h: 8.2, tour: -0.2, haut: 0.27, portee: 11 },
        passage: [...T, 1],
        rythme: [2.3, 1.9, 2.2],
        objets(d, m) {
          const vif = m.age < 4.4 ? 1 : 0.35, tour = m.age < 4.4 ? m.age * 3 : 13.2 + (m.age - 4.4) * 1.05;
          for (const s of [-1, 1]) d.ici(s * 4.7, 0, 0, () => { d.echelle(m.pop(0.15)); d.boite(0, 0, 0, 3.7, 0.2, 3, SOMBRE); });
          d.ici(0, 0, 0, () => {
            const k = m.pop(0.05), gros = 1 + 0.02 * vif * sin(m.t * 17);
            d.echelle(k * gros, k / gros, k);
            for (const x of [-0.85, 0.85]) for (const z of [-0.7, 0.7]) d.boite(x, 0, z, 0.24, 1.1, 0.24, SOMBRE);
            d.boite(0, 1.1, 0, 2.5, 2.3, 2.1, BLEU);
            d.boite(0, 1.35, 1.06, 1.9, 1.15, 0.06, c.corps);
            d.boite(0, 3.4, 0, 2.7, 0.22, 2.3, c.corps);
            for (const s of [-1, 1]) { // trémie évasée
              d.ici(s * 0.95, 4.2, 0, () => { d.tourner("z", -s * 0.5); d.boite(0, -0.75, 0, 0.12, 1.5, 2.3, JAUNE); });
              d.ici(0, 4.2, s * 0.95, () => { d.tourner("x", s * 0.5); d.boite(0, -0.75, 0, 2.3, 1.5, 0.12, JAUNE); });
            }
            d.boule(0.95, 3.8, 0.9, 0.16, (m.t * 2 * vif + 0.2) % 1 < 0.5 ? ROUGE : SOMBRE, true);
            d.ici(0, 3.62, 1.2, () => { d.tourner("z", 0.9 * sin(m.t * 2.2 * vif)); d.boite(0, 0, 0, 0.07, 0.5, 0.05, SOMBRE); });
          });
          d.ici(0, 0, 0, () => {
            d.echelle(m.pop(0.35));
            d.roue(-0.42, 1.95, 1.2, 0.46, 0.18, JAUNE, tour);
            d.roue(0.36, 1.86, 1.2, 0.36, 0.18, ROUGE, -tour * 1.28 + 0.2);
          });
          for (const s of [-1, 1]) d.ici(s * 2.05, 2.35, 0, () => { // tapis roulants
            d.echelle(m.pop(0.45));
            d.tourner("z", -s * 0.16);
            d.boite(0, -0.09, 0, 1.75, 0.16, 1.3, SOMBRE);
            for (const x of [-0.85, 0.85]) d.cylindre(x, 0, 0, 0.17, 1.42, ACIER, "z");
            for (let i = 0; i < 5; i++) { const u = (tour * 0.12 + i / 5) % 1; d.boite(s * (-0.85 + 1.7 * u), 0.08, 0, 0.06, 0.03, 1.3, ACIER); }
            for (let i = 0; i < 2; i++) { const u = (tour * 0.12 + i / 2 + 0.1) % 1; d.boite(s * (-0.85 + 1.7 * u), 0.11, 0.1 * (i - 0.5), 0.34, 0.03, 0.5, s < 0 ? JAUNE : GRIS); }
          });
          if (m.age > 4.4) for (let i = 0; i < 3; i++) { // il en tombe encore quelques-unes
            const u = (m.t * 0.42 + i / 3) % 1;
            d.ici(0.25 * sin(i * 4), 7.6 - 3 * u * u, 0, () => { d.tourner("x", u * 5 + i); d.tourner("y", i); d.boite(0, 0, 0, 0.42, 0.03, 0.56, i % 2 ? JAUNE : PAPIER); });
          }
        },
        reperes: [{ texte: "changent le droit", classe: "haut", place: () => [-4.7, h[0] + 0.5, -0.4] }, { texte: "techniques", classe: "haut", place: () => [4.7, h[1] + 0.5, -0.4] }],
      };
    },

    // Trois piles, trois mondes : l'économie, les libertés, la société.
    domaines({ noms, ens, fonds, CLES }) {
      const f = { cols: 8, rangees: 7, l: 0.42, p: 0.38, e: 0.03 }, xs = [-4.7, 0, 4.7];
      const couleurs = [BLEU, ORANGE, VERT], hs = noms.map((k) => hauteur(+ens(k).n, f) + 0.25);
      return {
        feuilles: { type: "tours", x: 0, y: 0, z: 0, ...f, tours: noms.map((k, i) => ({ n: +ens(k).n, x: xs[i], y: 0.25, couleur: couleurs[i], cle: CLES[k] })) },
        camera: { y: 3.5, l: 14.6, h: 9.6, tour: -0.22, haut: 0.3, portee: 11 },
        rythme: [1.7, 1.2, 3.4],
        objets(d, m) {
          xs.forEach((x, i) => d.ici(x, 0, 0, () => { d.echelle(m.pop(0.1 + 0.12 * i)); d.boite(0, 0, 0, 3.8, 0.25, 3.1, SOMBRE); }));
          const poser = (i, t, f) => d.ici(xs[i], hs[i] + 7 * tombe((m.age - t) / 1.1), 0, () => { const k = m.pop(t); d.echelle(1.12 * k); f(); });
          poser(0, 2.5, () => usine(d, m.t, CREME, BLEU));
          poser(1, 2.1, () => { d.ici(-0.75, 0, 0, () => surveillance(d, m.t, m.sx * 0.9, SOMBRE)); d.ici(0.15, 0, 0.7, () => { d.echelle(0.62); barriere(d, etape((m.t * 0.16) % 1, 0.1, 0.22) - etape((m.t * 0.16) % 1, 0.6, 0.72), SOMBRE); }); });
          poser(2, 1.7, () => {
            d.ici(-0.5, 0, -0.35, () => maison(d, CREME, VERT));
            [[0.65, 0.5], [1.05, 0.75], [0.2, 0.95]].forEach(([x, z], i) => personne(d, x, 0, z, i === 1 ? 0.62 : 0.9, i + 1, m.t * 3 + i));
          });
        },
        reperes: noms.map((k, i) => ({ valeur: (+ens(k).n).toLocaleString("fr-FR"), texte: ["l'économie", "les libertés", "la société"][i], cle: CLES[k], place: () => [xs[i], -0.2, 2.5] })),
      };
    },

    // Un domaine : trois piles selon le sens, dans un décor qui rappelle le sujet.
    dimension({ nom, ens, c, CLES, echelle }) {
      const parts = (k) => { const x = ens(k), n = +x.n, plus = Math.round(n * x.part_plus), moins = Math.round(n * x.part_moins); return [moins, n - plus - moins, plus]; };
      const p = parts(nom), cle = CLES[nom], xs = [-4.4, -0.7, 3];
      if (echelle) { // même échelle que le grand domaine : un petit effectif doit se voir
        const a = +ens(echelle).n, b = +ens(nom).n, f = format(a, 6.6, 3.4, 2.7, 130);
        return {
          feuilles: { type: "tours", x: 0, y: 0, z: 0, ...f, tours: [{ n: b, x: 3, y: 0.25, couleur: c.accent, cle }, { n: a, x: -2.4, y: 0.25, couleur: c.neutre }] },
          camera: { y: 3.5, l: 11.6, h: 11.2, tour: -0.2, haut: 0.24, portee: 11 },
          rythme: [1.7, 1.1, 3.4],
          objets(d, m) {
            for (const x of [3, -2.4]) d.ici(x, 0, 0, () => { d.echelle(m.pop(0.1)); d.boite(0, 0, 0, 3.9, 0.25, 3.2, c.pale); });
            const y = 0.25 + hauteur(b, f);
            [[2.2, 0.6], [2.8, 0.75], [3.5, 0.5], [4, 0.8]].forEach(([x, z], i) => personne(d, x, y + 5 * tombe((m.age - 1.9 - i * 0.12) / 1), z, m.pop(1.9 + i * 0.12) * 0.95, i, m.t * 3 + i));
            d.ici(-2.4, 0.25 + hauteur(a, f) + 5 * tombe((m.age - 2.5) / 1.1), 0, () => { d.echelle(m.pop(2.5)); usine(d, m.t, c.feuille, c.neutre); });
          },
          reperes: [{ valeur: a.toLocaleString("fr-FR"), texte: "l'économie", place: () => [-2.4, -0.2, 2.6] }, { valeur: b.toLocaleString("fr-FR"), texte: "la société", classe: "haut", place: () => [3, 0.25 + hauteur(b, f) + 1.9, 0] }],
        };
      }
      const f = format(max(...p), 5, 2.7, 2.1, 84), hs = p.map((n) => 0.25 + hauteur(n, f)), couleurs = [c.feuille, c.neutre, c.accent];
      const decor = {
        economique(d, m) {
          d.ici(-2.2, 0, -2.9, () => { d.echelle(1, m.pop(0.35), 1); grue(d, m, 7.6, JAUNE); });
          d.ici(6.6, 0, -1.6, () => { d.echelle(1.15 * m.pop(0.55)); usine(d, m.t, c.feuille, c.neutre); });
          for (let i = 0; i < 6; i++) d.ici(5.5 + (i % 3) * 0.62, 0, 1.2 + (i % 2) * 0.6, () => { d.echelle(m.pop(0.9 + i * 0.07)); for (let j = 0; j <= (i * 5) % 6; j++) d.cylindre(0, j * 0.13, 0, 0.26, 0.11, JAUNE); });
        },
        libertes_publiques(d, m) {
          d.ici(-1.8, 0, -2.9, () => { d.echelle(1.9 * m.pop(0.4)); surveillance(d, m.t, m.sx * 0.9, c.neutre); });
          d.ici(6.1, 0, -1.2, () => { d.echelle(1.6 * m.pop(0.6)); surveillance(d, m.t + 2, m.sx * 0.9, c.neutre); });
          let ouverte = 0; // la barrière se lève quand un passant approche
          for (let i = 0; i < 5; i++) { // des passants passent la barrière
            const u = (m.t * 0.07 + i / 5) % 1;
            ouverte = max(ouverte, lisse(1.9 - abs(-5.5 + 12.5 * u - 1.15)));
            personne(d, -5.5 + 12.5 * u, 0, 3.7 + (i % 2) * 0.5, 0.95 * m.pop(0.9 + i * 0.08) * lisse(min(u, 1 - u) * 12), i, m.t * 5 + i);
          }
          d.ici(1.15, 0, 2.6, () => { d.echelle(1.05 * m.pop(0.8)); d.tourner("y", -PI / 2); barriere(d, ouverte, c.corps); });
        },
        societale(d, m) {
          [[-2.5, -2.7, CREME, ORANGE, 1.35], [1.2, -2.9, CREME, ROUGE, 1.2], [6.2, -1.5, CREME, BLEU, 1.35]].forEach(([x, z, a, b, k], i) =>
            d.ici(x, 0, z, () => { d.echelle(k * m.pop(0.35 + i * 0.12)); d.tourner("y", 0.2 - 0.2 * i); maison(d, a, b); }));
          [[-4.3, -2.9, 1.3], [-0.6, -3.3, 1.5], [4.6, -2.6, 1.3], [5.6, 1.4, 1], [7, 0.8, 1.2]].forEach(([x, z, k], i) => d.ici(0, 0, 0, () => arbre(d, x, z, k * m.pop(0.55 + i * 0.09))));
          d.ici(-1.6, 5, -1.2, () => { d.echelle(1.1 * m.pop(1)); montgolfiere(d, m.t, ORANGE); });
          for (let i = 0; i < 7; i++) {
            const a = m.t * 0.16 * (i % 2 ? 1 : -1) + i * 0.9;
            personne(d, 6.1 * cos(a), 0, 2.9 + 0.8 * sin(a), 0.95 * m.pop(0.8 + i * 0.07), i, m.t * 5 + i);
          }
        },
      }[nom];
      return {
        feuilles: { type: "tours", x: 0, y: 0, z: 0, ...f, tours: p.map((n, i) => ({ n, x: xs[i], y: 0.25, couleur: couleurs[i], cle: cle + 1 + i })) },
        camera: { x: 0.7, y: 3.3, l: 14.4, h: 9.2, tour: -0.24, haut: 0.28, portee: 11 },
        rythme: [1.6, 1.4, 3.2],
        objets(d, m) {
          xs.forEach((x, i) => d.ici(x, 0, 0, () => { d.echelle(m.pop(0.1 + i * 0.1)); d.boite(0, 0, 0, 3.1, 0.25, 2.5, c.pale); }));
          decor(d, m);
        },
        reperes: ["non libéral", "sans direction", "libéral"].map((texte, i) => ({ valeur: pc([ens(nom).part_moins, ens(nom).part_zero, ens(nom).part_plus][i]), texte, classe: "haut", place: () => [xs[i], hs[i] + 0.5, -0.4] })),
      };
    },

    // Année après année : un convoi passe sur le viaduc et laisse les feuilles derrière lui.
    annees({ nom, lignes, c, CLES }) {
      const N = lignes.length, ecart = 1.32, grand = max(...lignes.map((l) => l.moins)), haut = max(...lignes.map((l) => l.plus));
      const cols = max(1, Math.round(Math.sqrt(grand / 60))), rangees = cols, e = 4.4 / Math.ceil(grand / (cols * rangees));
      const f = { cols, rangees, l: 1.02 / cols, p: 1.02 / rangees, e }, axe = 5.2, H = Math.ceil(haut / (cols * rangees)) * e;
      const x = (i) => (i - (N - 1) / 2) * ecart, bord = (N * ecart) / 2 + 0.55, ETALE = 2.3;
      return {
        feuilles: { type: "annees", x: 0, z: 0, ...f, lignes, ecart, axe, rail: 0.34, cle: CLES[nom], couleur: c.feuille, accent: c.accent },
        camera: { y: (axe + H + 0.7) / 2 + 0.35, l: 2 * bord + 2.6, h: axe + H + 1.7, tour: -0.16, haut: 0.12, portee: 11 },
        rythme: [1.25, ETALE, 2.2],
        objets(d, m) {
          d.ici(0, axe, 0, () => { // tablier du viaduc, rails, traverses
            const k = m.pop(0.05);
            d.echelle(k, 1, 1);
            const L = 2 * bord + 1;
            d.boite(0, 0, 0, L, 0.2, 1.3, c.pale);
            for (const z of [1.05, 1.55]) d.boite(0, 0.24, z, L, 0.1, 0.09, c.neutre);
            d.boite(0, 0, 1.3, L, 0.16, 1.2, c.pale);
            d.boite(0, -0.1, 1.95, L, 0.58, 0.08, SOMBRE); // plaque des années
            for (let i = 0; i < 26; i++) d.boite((L - 0.4) * (i / 25 - 0.5), 0.16, 1.3, 0.16, 0.08, 0.9, c.neutre);
          });
          for (const s of [-1, 1]) d.ici(s * bord, 0, 0.5, () => { d.echelle(1, m.pop(0.1), 1); d.piquet(0, 0, 0, 0.85, axe, c.pale); d.boite(0, 0, 0, 1.9, 0.3, 2, c.pale); });
          // le convoi avance au rythme où les années se remplissent, puis fait la navette
          for (const s of [-1, 1]) d.ici(s * (bord + 0.32), axe + 0.16, 1.3, () => { // portails de tunnel
            d.echelle(m.pop(0.25));
            d.boite(0, 0, 0, 0.55, 2.35, 1.75, c.corps);
            d.boite(0, 2.35, 0, 0.75, 0.18, 1.95, ROUGE);
            d.boite(-s * 0.29, 0.05, 0, 0.02, 1.95, 1.3, SOMBRE);
          });
          const gauche = -bord - 0.1, droite = bord + 0.1, debut = gauche - 0.5, fin = droite + 4.4, a = m.age - 0.35, passe = ETALE + 1.1;
          let px;
          if (a < passe) px = debut + (fin - debut) * lisse(0.08 + 0.92 * borner(a / passe));
          else { const u = ((a - passe) % 21) / 21; px = u > 0.66 ? debut + (fin - debut) * ((u - 0.66) / 0.34) : fin; }
          VEHICULES[nom](d, m.t, px * 3.4, (recul, f) => {
            const k = lisse((px - recul - gauche) / 1.1) * lisse((droite - px + recul) / 1.1) * m.reste;
            if (k > 0.01) d.ici(px - recul, axe + 0.34, 1.3, () => { d.echelle(k); f(); });
          });
          for (let i = 0; i < 3; i++) d.ici(-6.5 + i * 5.6 + sin(m.t * 0.12 + i * 2) * 1.4, axe + H * 0.75 + 1 + (i % 2) * 0.9, -4.5, () => { // nuages
            d.echelle(m.pop(0.5 + i * 0.15));
            for (const [x, y, r] of [[-0.7, 0, 0.45], [0, 0.18, 0.62], [0.72, 0, 0.42]]) d.boule(x, y, 0, r, c.pale);
          });
        },
        reperes: lignes.map((l, i) => ({ texte: l.annee, classe: "an", ordre: i / N, place: () => [x(i), axe + 0.19, 2] })),
      };
    },

    // Derrière les textes longs : quelques feuilles qui tombent, un avion en papier.
    fond({ c }) {
      return {
        feuilles: { type: "neige", nb: 230, x: 0, y: 24, z: 2, largeur: 34, hauteur: 26, couleur: c.pale },
        camera: { y: 24, l: 12, h: 10, tour: 0, haut: 0, portee: 20 },
        mode: 2, m: [11, 37, 0, 0],
        rythme: [1.9, 0.6, 2],
        calme: true,
        objets(d, m) {
          avion(d, m.t * 0.16, 0, 27, -7, 13, 3, 1.2 * m.pop(0.8), c.neutre);
          avion(d, m.t * 0.12 + 2.4, 0, 21.5, -9, 15, 3.5, 1.3 * m.pop(1.1), c.accent, -1);
        },
      };
    },

    // Le bilan : une balance par domaine, cent feuilles réparties comme les articles du domaine.
    balances({ noms, ens, c, CLES }) {
      const xs = [-5.4, 0, 5.4], couleurs = [BLEU, ORANGE, VERT], BRAS = 1.6, PIVOT = 5.1;
      const f = { cols: 2, rangees: 1, l: 0.5, p: 0.72, e: 0.085 };
      const cartes = noms.map((k) => { const x = ens(k); return [Math.round(100 * x.part_moins), Math.round(100 * x.part_plus)]; });
      const penche = cartes.map(([a, b]) => borner((a - b) / 40, -1, 1) * 0.42); // > 0 : penche à gauche, non libéral
      const PLATEAU = 2.6; // sous le bout du bras
      const y = (k, s, angle = penche[k]) => PIVOT - s * sin(angle) * -BRAS - PLATEAU; // s = −1 à gauche
      const angle = (k, m) => penche[k] * rebond(borner((m.age - 1.1) / 1.9)) + 0.022 * sin(m.t * 1.3 + k * 2) * borner(m.age - 3);
      return {
        feuilles: { type: "tours", x: 0, y: 0, z: 0, ...f, tours: cartes.flatMap(([a, b], k) => [
          { n: a, x: xs[k] - BRAS * cos(penche[k]), y: y(k, -1) + 0.1, couleur: SOMBRE, cle: CLES[noms[k]] + 1, libre: -(k + 1) },
          { n: b, x: xs[k] + BRAS * cos(penche[k]), y: y(k, 1) + 0.1, couleur: JAUNE, cle: CLES[noms[k]] + 3, libre: k + 1 }]) },
        camera: { y: 3.1, l: 16, h: 8.4, tour: -0.1, haut: 0.17, portee: 11 },
        mode: 3,
        rythme: [1.5, 1.3, 3],
        bal: (m) => noms.map((_, k) => y(k, 1, angle(k, m)) - y(k, 1)),
        objets(d, m) {
          noms.forEach((_, k) => d.ici(xs[k], 0, 0, () => {
            d.echelle(1, m.pop(0.1 + 0.12 * k), 1);
            d.cylindre(0, 0, 0, 1.15, 0.24, SOMBRE);
            d.cylindre(0, 0.24, 0, 0.85, 0.2, couleurs[k]);
            d.piquet(0, 0.44, -0.25, 0.24, PIVOT - 0.5, couleurs[k]);
            d.boule(0, PIVOT + 0.12, -0.05, 0.26, JAUNE);
            const a = angle(k, m);
            d.ici(0, PIVOT, 0, () => { d.tourner("z", a); d.boite(0, -0.08, 0, 2 * BRAS + 0.2, 0.17, 0.2, couleurs[k]); });
            for (const s of [-1, 1]) d.ici(s * BRAS * cos(a), y(k, s, a), 0, () => {
              for (const x of [-0.6, 0.6]) d.ici(x, 0.05, 0, () => { d.tourner("z", (x > 0 ? 1 : -1) * 0.226); d.boite(0, 0, 0, 0.03, PLATEAU * 1.02, 0.03, SOMBRE); });
              d.cylindre(0, 0, 0, 0.78, 0.09, c.corps);
            });
          }));
          avion(d, m.t * 0.4, 0, 6.6, -1.5, 8.2, 3, 0.95 * m.pop(2.4), JAUNE);
        },
        reperes: noms.flatMap((k, i) => [
          { texte: ["L'économie", "Les libertés", "La société"][i], classe: "nom", place: () => [xs[i], -0.15, 1.3] },
          { texte: "non libéral", classe: "petit", place: (m) => [xs[i] - BRAS * cos(angle(i, m)), y(i, -1, angle(i, m)) - 0.12, 0.6] },
          { texte: "libéral", classe: "petit", place: (m) => [xs[i] + BRAS * cos(angle(i, m)), y(i, 1, angle(i, m)) - 0.12, 0.6] }]),
      };
    },
  };
  return { SCENES, teintes, rebond };
})();
