"""Récit plein écran de l'accueil (session 26, D-054) et style imprimé (session 27, D-058)."""

from __future__ import annotations

import re

import yaml

from src.normalize.commun import RACINE

SITE = RACINE / "site"


def test_accueil_en_chapitres():
    texte = (SITE / "index.qmd").read_text(encoding="utf-8")
    entete = yaml.safe_load(texte.split("---")[1])
    assert entete["page-layout"] == "custom" and "recit-page" in entete["body-classes"]
    chapitres = re.findall(r"^:::: \{#([\w-]+) \.chapitre[^}]*titre=\"([^\"]+)\"", texte, re.M)
    assert len(chapitres) >= 6
    assert len({c for c, _ in chapitres}) == len(chapitres)  # ancres uniques pour la frise
    # le moteur de la maquette se charge avant le récit qui s'en sert
    assert 0 < texte.index('src="js/maquette.js"') < texte.index('src="js/recit.js"')
    # une scène par dimension, effectifs lus dans boussole.csv par recit.js
    for d in ("economique", "libertes_publiques", "societale"):
        assert f'dimension="{d}"' in texte, d
    js = (SITE / "js/recit.js").read_text(encoding="utf-8")
    assert "prefers-reduced-motion" in js and 'fetch("donnees/boussole.csv")' in js
    assert "innerHTML" not in js  # textes insérés comme texte, jamais comme HTML


def test_polices_servies_par_le_site():
    scss = (SITE / "theme.scss").read_text(encoding="utf-8")
    # chemins relatifs à polices.css, que Quarto copie tel quel (il ne réécrit pas ceux du thème)
    css = (SITE / "polices/polices.css").read_text(encoding="utf-8")
    fichiers = re.findall(r'url\("([\w.-]+\.woff2)"\)', css)
    assert len(fichiers) == 7
    for f in fichiers:
        chemin = SITE / "polices" / f
        assert chemin.exists() and chemin.read_bytes()[:4] == b"wOF2", f
    assert "fonts.googleapis" not in scss + css and "@import url(" not in scss  # aucun tiers
    cfg = yaml.safe_load((SITE / "_quarto.yml").read_text(encoding="utf-8"))
    assert "polices/*.woff2" in cfg["project"]["resources"]
    assert cfg["format"]["html"]["css"] == "polices/polices.css"
    assert "OFL" in (SITE / "polices/LISEZMOI.txt").read_text(encoding="utf-8")


def test_animations_coupees_sur_demande():
    scss = (SITE / "theme.scss").read_text(encoding="utf-8")
    assert "@media (prefers-reduced-motion: reduce)" in scss
    # sans JavaScript, rien n'est masqué : les éléments ne sont cachés que sous .recit-js
    assert re.search(r"^\.recit-js \.apparait \{ opacity: 0", scss, re.M)
    assert not re.search(r"^\.apparait \{[^}]*opacity: 0", scss, re.M)


def test_graphiques_sans_blanc_code_en_dur():
    """Sur fond sombre, les fonds des points creux et des cases viennent de la palette."""
    for p in [*SITE.glob("*.qmd"), *SITE.glob("dimensions/*.qmd")]:
        texte = p.read_text(encoding="utf-8")
        assert '"white"' not in texte and "#ffffff" not in texte.lower(), p.name


def test_grille_de_cent_points():
    """Méthode du plus fort reste, comme recit.js : 100 points pour chaque dimension."""
    import csv

    js = (SITE / "js/recit.js").read_text(encoding="utf-8")
    assert "for (let k = 0; k < manque; k++)" in js  # pas de somme recalculée dans la boucle
    for part in ([0.6329, 0.1373, 0.2298], [0.6151, 0.1821, 0.2028], [0.2745, 0.2353, 0.4902]):
        n = [int(100 * p) for p in part]
        restes = sorted(((100 * p - n[i], i) for i, p in enumerate(part)), reverse=True)
        for k in range(100 - sum(n)):
            n[restes[k][1]] += 1
        assert sum(n) == 100
    boussole = SITE / "donnees/boussole.csv"
    if boussole.exists():
        with boussole.open(encoding="utf-8") as f:
            for d in csv.DictReader(f):
                tot = float(d["part_moins"]) + float(d["part_zero"]) + float(d["part_plus"])
                assert abs(tot - 1) < 1e-3, d["valeur"]


def test_accroche_suit_le_verdict():
    """« Non. » / « Oui. » / « Ça dépend. » viennent du verdict calculé, jamais tapés."""
    import pandas as pd

    from src.site import donnees

    def ens(**ic):
        return pd.DataFrame([{"dimension": d, "n": n, "ic_bas": b, "ic_haut": h}
                             for d, (n, b, h) in ic.items()])  # fmt: skip

    a = donnees.accroche(ens(economique=(800, -0.6, -0.5), libertes_publiques=(300, -0.8, -0.6),
                             societale=(50, 0.1, 0.4)), 1000, 0.1)  # fmt: skip
    assert a["mot"] == "Non."
    assert a["detail"].startswith("Pour l'économie et les libertés publiques, les lois donnent")
    assert (
        "Seule exception : les questions de société, qui penchent dans le sens libéral, "
        "sur un petit nombre d'articles." in a["detail"]
    )
    a = donnees.accroche(ens(economique=(800, 0.2, 0.5), libertes_publiques=(300, 0.1, 0.6),
                             societale=(200, 0.1, 0.4)), 1000, 0.1)  # fmt: skip
    assert a["mot"] == "Oui." and "Exception" not in a["detail"]
    a = donnees.accroche(ens(economique=(800, 0.2, 0.5), libertes_publiques=(300, -0.6, -0.1),
                             societale=(200, 0.1, 0.4)), 1000, 0.1)  # fmt: skip
    assert a["mot"] == "Ça dépend."
    texte = (SITE / "index.qmd").read_text(encoding="utf-8")
    assert texte.index("accroche.detail") > texte.index(
        "{#gouvernements"
    )  # nuances au bilan (D-066)
    for k in ("mot", "suite", "detail"):
        assert f"{{{{< var accroche.{k} >}}}}" in texte


def test_image_de_partage(tmp_path):
    """Image Open Graph 1200 × 630 (question et portrait, D-059), déclarée à Quarto."""
    from PIL import Image

    from src.site.partage import image_partage

    palette = yaml.safe_load((RACINE / "config.yaml").read_text(encoding="utf-8"))["site"]
    chemin = image_partage(palette["palette"], SITE / "polices", tmp_path / "p.jpg")
    assert chemin.stat().st_size < 250_000  # WhatsApp ignore les images trop lourdes
    with Image.open(chemin) as img:
        assert img.size == (1200, 630)
        # portrait de Macron en fond, à droite (D-059) : encre foncée dans le coin bas droit
        assert img.convert("L").crop((900, 450, 1200, 630)).getextrema()[0] < 60
        # bas à gauche vide : X y pose le nom du site par-dessus l'aperçu (D-064)
        assert img.convert("L").crop((0, 540, 640, 630)).getextrema()[0] > 180
    assert (SITE / "photos/question.png").is_file()  # portrait par défaut
    cfg = yaml.safe_load((SITE / "_quarto.yml").read_text(encoding="utf-8"))
    site = cfg["website"]
    assert site["site-url"] == palette["url"]  # même adresse que config.yaml
    assert site["image"] == "donnees/partage.jpg" and "donnees/*.jpg" in cfg["project"]["resources"]
    assert site["twitter-card"]["card-style"] == "summary_large_image"


def test_portraits_imprimes():
    """Style imprimé (session 27, D-058) : chaque portrait cité existe, a un texte alternatif,
    et la page des données donne les crédits ; les photos d'origine ne sont pas versionnées."""
    cites = []
    for page in ("index.qmd", "gouvernements.qmd", "donnees.qmd"):
        texte = (SITE / page).read_text(encoding="utf-8")
        for alt, chemin in re.findall(r"!\[([^\]]*)\]\((photos/[\w-]+\.png)\)", texte):
            assert len(alt) > 20 and "demi-teinte" in alt, (page, chemin)
            assert (SITE / chemin).is_file(), chemin
            cites.append(chemin)
    assert len(cites) >= 5
    assert "photos/*.png" in (SITE / "_quarto.yml").read_text(encoding="utf-8")
    assert "{#credits-photo}" in (SITE / "donnees.qmd").read_text(encoding="utf-8")
    assert "photo macron/" in (RACINE / ".gitignore").read_text(encoding="utf-8")
    scss = (SITE / "theme.scss").read_text(encoding="utf-8")
    assert '"Times New Roman"' in scss and "@mixin benday" in scss


def test_definition_et_exemples_de_l_accueil():
    """Définition du codebook et exemples marquants (session 27, D-060) ; le chapitre de
    fiabilité n'est plus dans le récit, seulement sur « Données et code »."""
    import pandas as pd

    from src.site.mesures import rediger_accueil

    texte = (SITE / "index.qmd").read_text(encoding="utf-8")
    for d in ("economique", "libertes_publiques", "societale"):  # dans le chapitre de la dimension
        assert f"{{{{< include exemples/_exemples_accueil_{d}.md >}}}}" in texte, d
    assert "#fiabilite" not in texte and "pas un jugement" not in texte
    methode = (SITE / "methode.qmd").read_text(encoding="utf-8")
    assert "{#definitions}" in methode and "(methode.qmd#definitions)" in texte
    for d in ("economique", "libertes_publiques", "societale"):
        assert f"{{.definition .{d}}}" in methode and ".definition" not in texte, d  # D-067
        inclus = (SITE / f"exemples/_exemples_accueil_{d}.md").read_text(encoding="utf-8")
        assert inclus.count("::: {.exemple .liberal}") == 1, d
        assert inclus.count("::: {.exemple .non-liberal}") == 1, d
    ligne = {"id": "jorf:X", "texte_titre": "LOI n° 2020-1 du 1er janvier 2020 (1)",
             "numero_article": "2", "extrait_cite": "mot " * 80, "gouvernement": "Castex",
             "date": pd.Timestamp("2020-01-01"), "lien": "https://exemple.org"}  # fmt: skip
    un = pd.DataFrame([ligne])
    md = rediger_accueil({1: un, -1: un.iloc[0:0]}, 60)
    assert md.count("::: {.exemple .liberal}") == 1 and md.count("Aucun article retenu.") == 1
    assert "LOI n° 2020-1 du 1er janvier 2020, art. 2" in md and "(…)" in md


def test_exemples_de_l_accueil_admis_par_la_regle():
    """Les exemples choisis par le chercheur (D-061) doivent être admis par la règle des
    mesures marquantes : un article exclu ou de mauvais sens est refusé."""
    import pandas as pd
    import pytest

    from src.site.mesures import choisis

    dims = ("economique", "libertes_publiques", "societale")
    lignes = []
    for k, d in enumerate(dims):
        for s in (-1, 1):
            ligne = {"id": f"a{k}{s}", "adopte": True, "pertinent": True, "confiance": 3,
                     "extrait_trouve": True, "exclu": False}  # fmt: skip
            ligne |= {f"dir_{x}": (s if x == d else 0) for x in dims}
            lignes.append(ligne)
    codes = pd.DataFrame(lignes)
    ex = {
        d: {"non_liberal": {"id": f"a{k}-1"}, "liberal": {"id": f"a{k}1", "explication": "Ex."}}
        for k, d in enumerate(dims)
    }
    choix = choisis(codes, ex)
    assert all(len(choix[d][s]) == 1 for d in dims for s in (-1, 1))
    assert choix["societale"][1].explication.iloc[0] == "Ex."
    ex["societale"]["liberal"]["id"] = "a2-1"  # code non libéral : refusé
    with pytest.raises(ValueError):
        choisis(codes, ex)
    ex["societale"]["liberal"]["id"] = "a21"
    codes.loc[codes.id == "a21", "exclu"] = True  # échantillon de validation : refusé
    with pytest.raises(ValueError):
        choisis(codes, ex)
    cfg = yaml.safe_load((RACINE / "config.yaml").read_text(encoding="utf-8"))
    accueil = cfg["site"]["mesures"]["exemples_accueil"]
    assert set(accueil) == set(dims)
    for d in dims:  # une explication simple pour chaque exemple (D-062)
        for sens in ("non_liberal", "liberal"):
            assert len(accueil[d][sens]["explication"]) > 80, (d, sens)
        inclus = (SITE / f"exemples/_exemples_accueil_{d}.md").read_text(encoding="utf-8")
        assert inclus.count("[En clair]{.en-clair}") == 2, d


ANIMATION = ("feuilles", "maquette", "decors", "recit")


def test_recit_en_maquette():
    """Une feuille par article (D-069) : chaque scène demandée existe, le nombre de feuilles vient
    des données, et la page simple reste lisible sans WebGL 2 ni animation."""
    texte = (SITE / "index.qmd").read_text(encoding="utf-8")
    js = {f: (SITE / f"js/{f}.js").read_text(encoding="utf-8") for f in ANIMATION}
    scenes = re.findall(r'\bscene="(\w+)"', texte)
    assert len(scenes) >= 15 and scenes[0] == "fresque" and "balances" in scenes
    connues = set(re.findall(r"^    (\w+)\(\{[^)]*\}\) \{$", js["decors"], re.M))
    assert set(scenes) <= connues, set(scenes) - connues
    for f in ANIMATION:  # chargés dans l'ordre où ils dépendent l'un de l'autre
        assert f'<script src="js/{f}.js"></script>' in texte, f
    assert [texte.index(f'js/{f}.js"') for f in ANIMATION] == sorted(
        texte.index(f'js/{f}.js"') for f in ANIMATION
    )
    # la durée d'une scène se mesure sur la scène seule, pas sur les exemples qui la suivent
    assert "const b = ep.getBoundingClientRect();" in js["recit"]
    tout = texte + "".join(js.values())
    assert not re.search(r"\b(20\s?859|8\s?304|2\s?520)\b", tout)  # effectifs jamais écrits
    dessin = js["feuilles"] + js["maquette"] + js["decors"]
    assert "Math.random" not in dessin  # même dessin à chaque visite
    assert "innerHTML" not in dessin and "http" not in dessin  # rien d'extérieur
    for repli in ("webglcontextlost", 'classList.remove("recit-anime")', "return retirer()"):
        assert repli in js["recit"], repli
    assert ".sans-anime" in texte and ".si-anime" in texte


def test_fresque_dit_la_reponse_des_donnees():
    """Portrait géant (D-071) : une feuille par article, et le mot du verso vient du verdict
    calculé, jamais du dessin. La question ouvre le récit, la réponse le ferme."""
    texte = (SITE / "index.qmd").read_text(encoding="utf-8")
    js = {f: (SITE / f"js/{f}.js").read_text(encoding="utf-8") for f in ANIMATION}
    assert texte.count('scene="fresque"') == 2
    fin = texte[texte.index("{#reponse ") :]
    assert fin.index('scene="fresque"') < fin.index('scene="balances"')
    assert "{{< var verdict >}}" in fin and "{{< var corpus.adoptes >}} feuilles" in texte
    assert 'verdict: texteDe(".verdict")' in js["recit"]
    dessin = js["decors"].split("fresque({")[1][:1200]
    assert not re.search(r"plut[oô]t|non lib[ée]ral", dessin, re.I)
    # au doigt, retourner les feuilles ne doit pas bloquer le défilement
    assert re.search(r'"touchmove".*passive: true', js["recit"])


def test_on_entend_souvent_dire():
    """Titres de presse (D-070) : chacun mène à son article, un avis contraire est cité, et la page
    dit que ce sont des exemples. La maquette lit les titres dans la page, elle n'en écrit aucun."""
    texte = (SITE / "index.qmd").read_text(encoding="utf-8")
    bloc = texte[texte.index("{#on-dit") : texte.index("{#non ")]
    assert "On entend souvent dire que Macron est *libéral*, voire *ultralibéral*." in bloc
    ligne = r"^- \[\[(.+)\]\{\.titre\} \[(.+), (\d{4})\]\{\.journal\}\]\((https://[^)\s]+)\)$"
    articles = re.findall(ligne, bloc, re.M)
    assert len(articles) == bloc.count("{.titre}") == 5
    assert len({a[3] for a in articles}) == len({a[1] for a in articles}) == 5
    assert all(2017 <= int(a[2]) <= 2026 for a in articles)  # articles de ses présidences
    assert all(re.search(r"lib[ée]ral|Thatcher", a[0]) for a in articles)
    assert "D'autres contestent ce mot" in bloc and "https://contrepoints.org/" in bloc
    assert "ce n'est pas un comptage de la presse" in bloc
    js = {f: (SITE / f"js/{f}.js").read_text(encoding="utf-8") for f in ("decors", "recit")}
    assert 'querySelectorAll(".coupures li")' in js["recit"] and '"focusin"' in js["recit"]
    assert not any(a[1] in js["decors"] for a in articles)


def test_feuilles_gardent_leur_identite(tmp_path):
    """Calcul fait par le vrai js/feuilles.js : autant de feuilles que d'articles, aucune place
    perdue, et une feuille reste dans son domaine en allant près d'elle."""
    import json
    import shutil
    import subprocess

    import pytest

    node = shutil.which("node")
    if not node:
        pytest.skip("node absent")
    essai = tmp_path / "essai.js"
    essai.write_text(
        """
        globalThis.document = {};
        require(process.argv[2]);
        const n = 3000, C = Feuilles.CHAMPS, blanc = [1, 1, 1];
        const tours = (l) => Feuilles.disposer(n, { type: "tours", cols: 4, rangees: 3, l: 0.4,
          p: 0.4, e: 0.03, couleur: blanc, tours: l.map(([nb, cle, x]) => ({ n: nb, cle, x })) });
        const a = tours([[1500, 10, -5], [500, 20, 5]]);
        const b = tours([[900, 11, -5], [300, 12, 0], [300, 13, 5]]);
        const r = Feuilles.apparier(a, b);
        // mêmes piles, un peu plus loin : chaque feuille doit prendre une place voisine
        const c = tours([[1500, 11, -4], [500, 21, 6]]), s = Feuilles.apparier(a, c);
        const place = (t, i) => [0, 1, 2].map((k) => t[C * i + k].toFixed(3)).join("/");
        const lieux = (im) => Array.from({ length: n }, (_, i) => place(im.t, i)).sort().join();
        const vues = (im, cle) =>
          im.cles.reduce((s, c, i) => s + (c === cle && im.t[C * i + 8] > 0 ? 1 : 0), 0);
        const ecart = (t, u, i, j) =>
          Math.hypot(...[0, 1, 2].map((k) => t[C * i + k] - u[C * j + k]));
        let domaine = 0, trajet = 0, hasard = 0;
        for (let i = 0; i < n; i++) {
          if (a.cles[i] === 10 && r.cles[i] >= 10 && r.cles[i] < 20) domaine++;
          trajet += ecart(s.t, a.t, i, i);
          hasard += ecart(c.t, a.t, (i * 7919) % n, i);
        }
        const lignes = [{ plus: 30, moins: 70 }, { plus: 5, moins: 95 }];
        const ans = Feuilles.disposer(n, { type: "annees", lignes, ecart: 1, axe: 5, rail: 0.3,
          cle: 10, cols: 2, rangees: 2, l: 0.5, p: 0.5, e: 0.05, couleur: blanc, accent: blanc });
        const specs = [a, b, r, ans,
          ...[{ type: "tourbillon", oeil: 5, recul: 26, accent: blanc },
            { type: "neige", nb: 200, largeur: 30, hauteur: 20 },
            { type: "sol", nb: 200, vide: [3, 2] },
          ].map((x) => Feuilles.disposer(n, { ...x, couleur: blanc }))];
        // fresque : une feuille par case, dans l'ordre de l'image, et l'autre face gardée intacte
        const cases = Uint32Array.from({ length: 2900 }, (_, k) => k * 5000);
        const mur = Feuilles.disposer(n, { type: "fresque", x: 0, y: 1, z: -3, pas: 0.1,
          cols: 58, rangees: 50, recto: cases, verso: cases.map((v) => 0xffffff - v),
          couleur: blanc });
        specs.push(mur);
        const posees = [...cases.keys()].filter((k) => mur.t[C * k + 3] > 0 &&
          mur.t[C * k + 15] === 0xffffff - cases[k] &&
          Math.round(mur.t[C * k + 14] * 255) === (cases[k] & 255));
        const autour = [...Array(n).keys()].filter((k) => mur.t[C * k + 3] < 0).length;
        const valides = specs.every((im) =>
          im.t.every(Number.isFinite) && im.rangs.every((x) => x >= 0 && x <= 1));
        console.log(JSON.stringify({
          memes: lieux(r) === lieux(b), domaine, valides, rapport: trajet / hasard,
          fresque: [posees.length, autour],
          groupes: [11, 12, 13].map((c) => vues(r, c)), ans: [vues(ans, 13), vues(ans, 11)] }));
        """,
        encoding="utf-8",
    )
    sortie = subprocess.run(
        [node, str(essai), str(SITE / "js/feuilles.js")],
        capture_output=True, text=True, encoding="utf-8", check=True, timeout=60,
    )  # fmt: skip
    r = json.loads(sortie.stdout)
    assert r["valides"]  # une coordonnée absente ferait disparaître la feuille pour de bon
    assert r["fresque"] == [2900, 100]  # aucune feuille perdue : le reste vole autour du mur
    assert r["memes"]  # aucune place perdue ni prise deux fois
    assert r["groupes"] == [900, 300, 300] and r["ans"] == [35, 165]  # une feuille = un article
    assert r["domaine"] == 1500  # les articles de l'économie restent ceux de l'économie
    assert r["rapport"] < 0.4  # trajets nettement plus courts qu'au hasard


def test_animations_sobres():
    """Pas de dépendance, pas de travail lourd sur le fil principal, repli si mouvement réduit."""
    js = {f: (SITE / f"js/{f}.js").read_text(encoding="utf-8") for f in ANIMATION}
    scss = (SITE / "theme.scss").read_text(encoding="utf-8")
    assert 'new Worker("js/feuilles.js")' in js["recit"] and "onmessage" in js["feuilles"]
    assert "if (calme || !window.Maquette" in js["recit"] and "if (!calme) {" in js["recit"]
    assert "failIfMajorPerformanceCaveat: true" in js["maquette"]  # rendu logiciel : page simple
    assert "KHR_parallel_shader_compile" in js["maquette"]
    assert 'classList.add("prete")' in js["recit"] and "&.prete { opacity: 1; }" in scss
    assert "voile" in js["maquette"]  # la maquette s'efface derrière le texte
    assert "prefers-reduced-motion: reduce" in scss


def test_parcours_guide():
    """Chaque notion est expliquée avant de servir (D-066) : les trois domaines avant le tri des
    articles et les résultats, l'indice seulement au chapitre qui le définit."""
    texte = (SITE / "index.qmd").read_text(encoding="utf-8").split("::::::: {.recit}")[1]
    ordre = re.findall(r"^:::: \{#([\w-]+) \.chapitre", texte, re.M)
    assert ordre == ["question", "on-dit", "non", "mot", "corpus", "economique", "libertes",
                     "societe", "gouvernements", "mesures", "reponse"]  # fmt: skip
    debut = texte[: texte.index("nous regardons séparément **l'économie**")]
    assert "libertés publiques" in texte[len(debut) : texte.index("{#corpus")]
    for mot in ("dimension", "économi", "libertés publiques", "indice"):
        assert mot not in debut, mot
    assert "indice" not in texte[: texte.index("{#gouvernements")]
    for k in (1, 2, 3):
        assert f"Domaine {k} sur 3" in texte
    methode = (SITE / "methode.qmd").read_text(encoding="utf-8")
    questions = re.findall(r"^\[([^\]]+)\]\{\.question-domaine \.apparait\}$", texte, re.M)
    assert len(questions) == 3 and all(q in methode for q in questions)  # mêmes mots partout


def test_tableau_des_mesures():
    """« 100 mesures » (D-066) : à l'échelle de l'ensemble, chaque mesure avec un nom simple."""
    import pandas as pd
    import pytest

    from src.site import donnees
    from src.site.mesures import rediger_tableau, tableau

    ens = pd.DataFrame({"dimension": ["economique", "societale"], "n": [100, 50],
                        "part_moins": [0.6, 0.2], "part_plus": [0.2, 0.4]})  # fmt: skip
    q = donnees.quotas(ens, 10)
    assert sum(q.values()) == 10 and q[("economique", -1)] in (5, 6)
    ligne = {"adopte": True, "pertinent": True, "confiance": 3, "extrait_trouve": True,
             "exclu": False, "saillance": 0.0, "date": pd.Timestamp("2020-01-01"), "annee": 2020,
             "int_economique": 2, "lien": "https://exemple.org"}  # fmt: skip
    codes = pd.DataFrame(
        [
            ligne | {"id": f"a{k}", "texte_id": f"t{k}", "dir_economique": 1 if k < 2 else -1}
            for k in range(6)
        ]
    )
    codes.loc[5, "exclu"] = True  # échantillon de validation : jamais montré
    t = tableau(codes, {("economique", 1): 1, ("economique", -1): 3})
    assert set(t.id) == {"a0", "a2", "a3", "a4"} and t.id.is_unique
    with pytest.raises(ValueError):
        tableau(codes, {("economique", -1): 4})
    with pytest.raises(ValueError):
        rediger_tableau(t, {})
    md = rediger_tableau(t, {i: {"mesure": "A & B", "raison": "R"} for i in t.id})
    assert "A &amp; B" in md and md.index("Mesures libérales") < md.index("Mesures non libérales")

    v = yaml.safe_load((SITE / "_variables.yml").read_text(encoding="utf-8"))["tableau"]
    noms = yaml.safe_load((SITE / "exemples/tableau_mesures.yml").read_text(encoding="utf-8"))
    publie = (SITE / "exemples/_tableau_mesures.md").read_text(encoding="utf-8")
    colonnes = publie.split("<section")[1:]
    assert [str(c.count("<li ")) for c in colonnes] == [v["liberal"], v["non_liberal"]]
    assert len(noms) == int(v["total"]) == 100
    cfg = yaml.safe_load((RACINE / "config.yaml").read_text(encoding="utf-8"))
    for i in cfg["site"]["mesures"]["tableau"]["ecartes"]:
        assert i not in noms and i.split(":")[1] not in publie


def test_annees_en_une_phrase():
    import pandas as pd

    from src.site.donnees import resume_simple

    def t(*lignes):
        return pd.DataFrame(lignes, columns=["valeur", "n", "ic_bas", "ic_haut"])

    neg, pos, nul = (40, -0.7, -0.3), (40, 0.3, 0.7), (40, -0.2, 0.2)
    assert resume_simple(t((2018, *neg), (2019, *neg)), 20) == (
        "Chaque année penche vers le non libéral."
    )
    r = resume_simple(t((2017, 5, -1, 1), (2018, *pos), (2019, *nul), (2020, *nul)), 20)
    assert r.startswith("1 année penche vers le libéral ; 2 n'ont pas de direction nette.")
    assert "trop peu d'articles" in r
