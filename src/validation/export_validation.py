"""Échantillons de validation humaine et fichiers Excel à coder à l'aveugle (session 07).

Sous-commandes :
    mise_au_point  150 dispositions (hors pilote et textes d'ancrage)
    test           400 dispositions (hors pilote, ancrage et mise au point)
    retest         60 items du test, réordonnés, à recoder au moins deux semaines plus tard
    audit          audit de production : `validation.audit_taux` des dispositions codées, plus
                   celles où deux passages du modèle divergent

Tirage stratifié : parts fixées par type de texte (`validation.parts_types`), puis allocation
proportionnelle entre les strates croisées période × initiative × dimension prédite par le LLM
(`--resultats`, facultatif : sans lui, la dimension prédite vaut « inconnue »). Graine
enregistrée, ordre aléatoire, identifiants opaques (V-001…).

Le classeur ne contient aucune réponse du LLM (ni la strate qui en dérive), ni date, auteur,
législature ou gouvernement. Écrit :
- `validation/<nom>.xlsx` (feuilles Codage, Règles, Mode d'emploi, Textes longs au besoin) ;
- `validation/<nom>_ids.json` (versionné) : graine, date, item → disposition, empreintes ;
- `<donnees>/<validation.dossier_cles>/<nom>_cle.parquet` (non versionné) : métadonnées
  masquées, strates et probabilités d'inclusion, pour le calcul des scores.

Usage :
    uv run python -m src.validation.export_validation mise_au_point [--resultats R.jsonl]
    uv run python -m src.validation.export_validation retest
    uv run python -m src.validation.export_validation audit --resultats R1.jsonl [--resultats2 R2]
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Protection
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from src.analysis.statistiques import strate
from src.coding import codebook as cb
from src.coding.code_batch import NATURES, anonymiser_titre
from src.coding.pilote import ids_ancrage
from src.normalize.commun import RACINE, charger_config
from src.validation.commun import (
    COLONNES_CODEUR,
    COLONNES_TEXTE,
    DIRECTIONS,
    codes_llm,
    dimension_predite,
    empreinte,
    lire_jsonl,
)

COLONNES_META = [
    "id", "source", "type_disposition", "type_texte", "version", "couche", "date",
    "gouvernement", "legislature", "initiative", "exclusion", "texte_id", "alea",
]  # fmt: skip
CHAMPS_TEXTE = [
    "id", "type_disposition", "type_texte", "version", "source", "texte_titre",
    "numero_article", "article_vise", "texte", "expose", "texte_abroge",
]  # fmt: skip
SUITE = "\n[… suite dans la feuille « Textes longs »]"
ECHANTILLONS = ("mise_au_point", "test")


# --- population et tirage -------------------------------------------------------------------


def population(meta: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Dispositions tirables : couche 1 non exclue et échantillon descriptif des amendements."""
    taux = cfg["normalisation"]["description"]["taux"]
    m = meta[meta.exclusion.isna()]
    m = m[(m.couche == 1) | ((m.couche == 2) & (m.alea < taux))].copy()
    m["type"] = strate(m).replace({"amendement_an": "amendement", "amendement_senat": "amendement"})
    leg = m.legislature.astype("Int64").astype("string")
    m["periode"] = ("L" + leg).fillna("hors_legislature")
    m["initiative"] = m.initiative.fillna("inconnue")
    return m


def allouer(effectifs: dict[str, float], n: int) -> dict[str, int]:
    """Répartition de n proportionnelle aux effectifs (plus forts restes)."""
    total = sum(effectifs.values())
    if n <= 0 or total <= 0:
        return {k: 0 for k in effectifs}
    brut = {k: n * v / total for k, v in effectifs.items()}
    parts = {k: int(np.floor(v)) for k, v in brut.items()}
    reste = n - sum(parts.values())
    for k in sorted(brut, key=lambda k: (-(brut[k] - parts[k]), k))[:reste]:
        parts[k] += 1
    return parts


def allouer_plafonne(cibles: dict[str, float], dispo: dict[str, int], n: int) -> dict[str, int]:
    """Comme `allouer`, sans dépasser l'effectif disponible ; l'excédent est redistribué."""
    parts = {k: 0 for k in cibles}
    actifs = {k: v for k, v in cibles.items() if v > 0 and dispo.get(k, 0) > 0}
    restant = min(n, sum(dispo.get(k, 0) for k in actifs))
    while restant > 0 and actifs:
        a = allouer(actifs, restant)
        for k, v in a.items():
            prise = min(v, dispo[k] - parts[k])
            parts[k] += prise
            restant -= prise
        actifs = {k: v for k, v in actifs.items() if parts[k] < dispo[k]}
    return parts


def tirer(pop: pd.DataFrame, n: int, parts_types: dict, strates: list[str], graine: int):
    """Tirage stratifié : parts par type, puis proportionnel entre les strates croisées."""
    rng = np.random.default_rng(graine)
    dispo = pop.type.value_counts().to_dict()
    par_type = allouer_plafonne(parts_types, dispo, n)
    tirages = []
    for t, nt in sorted(par_type.items()):
        if nt == 0:
            continue
        p = pop[pop.type.eq(t)]
        cellules = p.groupby(strates, dropna=False).size()
        cles = {"|".join(map(str, k if isinstance(k, tuple) else (k,))): k for k in cellules.index}
        alloc = allouer_plafonne(
            {c: cellules[k] for c, k in cles.items()},
            {c: int(cellules[k]) for c, k in cles.items()},
            nt,
        )
        groupes = dict(list(p.groupby(strates, dropna=False)))
        for c, k in sorted(cles.items()):
            if alloc[c]:
                g = groupes[k].sort_values("id")
                tirages.append(g.iloc[rng.choice(len(g), alloc[c], replace=False)])
    if not tirages:
        return pop.iloc[0:0]
    return pd.concat(tirages)


def etiqueter(df: pd.DataFrame, prefixe: str, graine: int) -> pd.DataFrame:
    """Ordre aléatoire et identifiants opaques (V-001…)."""
    rng = np.random.default_rng(graine + 1)
    out = df.iloc[rng.permutation(len(df))].reset_index(drop=True)
    largeur = max(3, len(str(len(out))))
    out.insert(0, "item", [f"{prefixe}-{i + 1:0{largeur}d}" for i in range(len(out))])
    return out


# --- contenu montré au codeur ---------------------------------------------------------------


def _s(x) -> str:
    return x if isinstance(x, str) else ""


def contenu(textes: pd.DataFrame) -> pd.DataFrame:
    """Colonnes fixes de la feuille Codage, à partir des champs du message du LLM."""
    t = textes.copy()
    s = strate(t)
    amd = t.type_disposition.eq("amendement")
    out = pd.DataFrame({"id": t.id})
    out["nature"] = s.map(NATURES).str.capitalize()
    out["titre"] = t.texte_titre.map(lambda x: anonymiser_titre(_s(x)))
    ref_art = "Article " + t.numero_article.map(_s).replace("", "sans numéro")
    out["reference"] = np.where(amd, "Amendement", ref_art)
    ctx_amd = (
        "Article visé : "
        + t.article_vise.map(_s).replace("", "non précisé")
        + np.where(t.expose.map(_s) != "", "\n\nExposé sommaire :\n" + t.expose.map(_s), "")
    )
    abroge = t["texte_abroge"].map(_s) if "texte_abroge" in t.columns else pd.Series("", t.index)
    ctx_abroge = np.where(
        abroge != "", "Texte abrogé (version en vigueur la veille) :\n" + abroge, ""
    )
    out["contexte"] = np.where(amd, ctx_amd, ctx_abroge)
    out["texte"] = t.texte.map(_s)
    out["empreinte"] = [empreinte(a, b) for a, b in zip(out.texte, out.contexte, strict=True)]
    return out


# --- classeur Excel -------------------------------------------------------------------------

LARGEURS = {
    "item": 9, "nature": 16, "titre": 32, "reference": 14, "texte": 80, "contexte": 40,
    "empreinte": 18, "commentaire": 40,
}  # fmt: skip
ENTETE = PatternFill("solid", fgColor="DDE4EE")
SAISIE = PatternFill("solid", fgColor="FFF8DC")


def _hauteur(*textes: str) -> float:
    lignes = max(sum(len(p) // 85 + 1 for p in str(t).split("\n")) for t in textes)
    return float(min(409, max(30, 15 * lignes)))


def lignes_regles() -> list[str]:
    """Résumé du codebook opérationnel (sans la consigne au modèle ni le format JSON)."""
    lignes = cb.rendre_systeme().splitlines()
    debut = lignes.index("## Conventions")
    fin = next(i for i, ligne in enumerate(lignes) if ligne.startswith("## Variables de contexte"))
    return [f"Codebook opérationnel, version {cb.charger()['version']}", ""] + lignes[debut:fin]


def lignes_fiche() -> list[str]:
    """Fiche réflexe : la procédure de codage en quatre étapes, tirée de codebook.yaml."""
    c = cb.charger()
    e = c["echelles"]
    out = [
        f"# Fiche réflexe (codebook {c['version']}) : dans cet ordre, pour chaque ligne",
        "",
        "# Étape 1 — Pertinence",
        " ".join(c["pertinence"]["regle"].split()),
        "",
        "# Étape 2 — Dimensions (économique, libertés publiques, sociétale)",
        "NC si la dimension n'est pas touchée ; sinon +1 (plus libéral), −1 (moins libéral) "
        "ou 0 (touchée sans direction nette). Une disposition pertinente touche au moins une "
        "dimension. Code l'effet juridique du texte, pas son intention affichée.",
        "",
        "# Étape 3 — Domaine contesté : codage par défaut",
    ]
    out += [f"• {d['domaine']} : {d['defaut']}" for d in c["domaines_contestes"]["tableau"]]
    out += ["", "# Étape 4 — Intensité, saillance, confiance"]
    for nom in ("intensite", "saillance", "confiance"):
        out += [f"• {nom} {x['valeur']} : {x['critere']}" for x in e[nom]]
    return out + [""]


def lignes_mode_emploi(nom: str, n: int, pas_avant: date | None) -> list[str]:
    out = [
        f"Échantillon : {nom} ({n} dispositions)",
        "",
        "1. Code chaque ligne de la feuille « Codage » dans les colonnes jaunes, avec les "
        "listes déroulantes ; ne modifie ni les textes ni l'ordre des lignes.",
        "2. Pertinent = non : laisse les dimensions vides (elles valent NC, intensité 0) ; "
        "seule la confiance est demandée.",
        "3. Pertinent = oui : direction et intensité pour chacune des trois dimensions, "
        "saillance et confiance. Intensité 0 si la direction est 0 ou NC, 1 à 3 sinon.",
        "4. Les textes de plus de 32 000 caractères continuent dans la feuille « Textes longs ».",
        "5. Ne cherche ni la date, ni l'auteur, ni le texte d'origine : le codage est à l'aveugle.",
        "6. Rends le fichier sous le même nom ; les empreintes vérifient que les textes n'ont "
        "pas changé. Tes codes ne seront jamais modifiés : l'arbitrage se fait à part.",
        "",
        "Validation à codeur unique : aucun second codeur humain (codebook, section 12).",
        "",
        *lignes_fiche(),
    ]
    if pas_avant:
        out.insert(1, f"À coder au plus tôt le {pas_avant.isoformat()} (retest).")
    return out


def ecrire_classeur(items: pd.DataFrame, chemin: Path, nom: str, cfg: dict, pas_avant=None):
    """Classeur à coder : `items` porte les colonnes de COLONNES_TEXTE (sans réponse du LLM)."""
    limite = cfg["validation"]["texte_max_cellule"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Codage"
    entetes = [h for _, h in COLONNES_TEXTE] + [h for _, h, _ in COLONNES_CODEUR]
    ws.append(entetes)
    longs = []
    for _, r in items.iterrows():
        texte = r.texte
        if len(texte) > limite:
            morceaux = [texte[i : i + limite] for i in range(0, len(texte), limite)]
            longs += [(r["item"], k + 1, m) for k, m in enumerate(morceaux[1:])]
            texte = morceaux[0] + SUITE
        ws.append([r["item"], r.nature, r.titre, r.reference, texte, r.contexte, r.empreinte])
        ws.row_dimensions[ws.max_row].height = _hauteur(texte[:3000], r.contexte[:3000])

    n_fixes = len(COLONNES_TEXTE)
    derniere = len(items) + 1
    for j, (cle, _) in enumerate(COLONNES_TEXTE, 1):
        ws.column_dimensions[get_column_letter(j)].width = LARGEURS[cle]
    for j, (cle, _, valeurs) in enumerate(COLONNES_CODEUR, n_fixes + 1):
        lettre = get_column_letter(j)
        ws.column_dimensions[lettre].width = LARGEURS.get(cle, 13)
        for i in range(2, derniere + 1):
            c = ws.cell(i, j)
            c.protection = Protection(locked=False)
            c.fill = SAISIE
            if valeurs is DIRECTIONS:
                c.number_format = "@"
        if valeurs is not None:
            liste = ",".join(str(v) for v in valeurs)
            dv = DataValidation(type="list", formula1=f'"{liste}"', allow_blank=True)
            dv.error, dv.errorTitle, dv.showErrorMessage = f"Valeurs : {liste}", cle, True
            dv.add(f"{lettre}2:{lettre}{max(derniere, 2)}")
            ws.add_data_validation(dv)
    for row in ws.iter_rows(min_row=1, max_row=derniere):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for c in ws[1]:
        c.font, c.fill = Font(bold=True), ENTETE
    ws.freeze_panes = ws.cell(2, 2)
    ws.protection.sheet = True
    ws.protection.formatColumns = False
    ws.protection.formatRows = False

    for titre, lignes in (
        ("Règles", lignes_regles()),
        ("Mode d'emploi", lignes_mode_emploi(nom, len(items), pas_avant)),
    ):
        f = wb.create_sheet(titre)
        f.column_dimensions["A"].width = 120
        for ligne in lignes:
            f.append([ligne])
            f.cell(f.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")
            if ligne.startswith("#"):
                f.cell(f.max_row, 1).font = Font(bold=True)
        f.protection.sheet = True
    if longs:
        f = wb.create_sheet("Textes longs")
        f.append(["Item", "Partie", "Suite du texte"])
        for ligne in longs:
            f.append(list(ligne))
        f.column_dimensions["C"].width = 120
        f.protection.sheet = True
    wb.properties.creator = "bilan-macron-liberalisme"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    wb.save(chemin)


# --- écriture d'un échantillon --------------------------------------------------------------


def chemins(cfg: dict, donnees: Path, nom: str) -> dict[str, Path]:
    v = cfg["validation"]
    return {
        "xlsx": RACINE / v["dossier"] / f"{nom}.xlsx",
        "ids": RACINE / v["dossier"] / f"{nom}_ids.json",
        "cle": donnees / v["dossier_cles"] / f"{nom}_cle.parquet",
    }


def ids_exclus(cfg: dict, meta: pd.DataFrame, sauf: str) -> list[str]:
    """Pilote, textes d'ancrage et autres échantillons de validation déjà tirés."""
    exclus = set(ids_ancrage(meta, cfg))
    dossier = RACINE / cfg["validation"]["dossier"]
    pilote = dossier / "pilote_ids.json"
    if pilote.exists():
        exclus |= set(json.loads(pilote.read_text(encoding="utf-8"))["ids"])
    # tous les échantillons déjà tirés (mise au point en plusieurs tours, test…), sauf `sauf`
    for f in sorted(dossier.glob("*_ids.json")):
        nom = f.name.removesuffix("_ids.json")
        if nom in (sauf, "pilote"):
            continue
        exclus |= {x["id"] for x in json.loads(f.read_text(encoding="utf-8"))["items"]}
    return sorted(exclus)


def ecrire_echantillon(
    tirage: pd.DataFrame, textes: pd.DataFrame, nom: str, prefixe: str, graine: int,
    cfg: dict, donnees: Path, criteres: dict, pas_avant: date | None = None,
) -> dict[str, Path]:  # fmt: skip
    """Classeur, identifiants versionnés et clé (non versionnée) d'un échantillon tiré."""
    c = chemins(cfg, donnees, nom)
    items = etiqueter(tirage.merge(contenu(textes), on="id"), prefixe, graine)
    ecrire_classeur(items, c["xlsx"], nom, cfg, pas_avant)
    garde = [
        "item", "id", "empreinte", "type", "periode", "initiative", "gouvernement",
        "legislature", "date", "dimension_predite", "origine", "pi", "item_origine",
    ]  # fmt: skip
    cle = items[[x for x in garde if x in items.columns]].copy()
    c["cle"].parent.mkdir(parents=True, exist_ok=True)
    cle.to_parquet(c["cle"], index=False)
    ids = {
        "echantillon": nom,
        "graine": graine,
        "date_tirage": datetime.now(UTC).isoformat(timespec="seconds"),
        "pas_avant": pas_avant.isoformat() if pas_avant else None,
        "criteres": criteres,
        "codebook_version": cb.charger()["version"],
        "n": len(items),
        "items": items[["item", "id", "empreinte"]].to_dict("records"),
    }
    c["ids"].write_text(json.dumps(ids, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return c


def charger_textes(chemin: Path, ids: list[str]) -> pd.DataFrame:
    presentes = set(pq.read_schema(chemin).names)  # tables d'avant D-025 : sans texte_abroge
    champs = [c for c in CHAMPS_TEXTE if c in presentes]
    t = pq.read_table(chemin, columns=champs, filters=[("id", "in", ids)])
    return t.to_pandas()


def predire(pop: pd.DataFrame, resultats: Path | None) -> pd.DataFrame:
    """Ajoute la strate « dimension_predite » (« inconnue » sans réponses du LLM)."""
    pop = pop.copy()
    pop["dimension_predite"] = "inconnue"
    if resultats:
        codes = codes_llm(lire_jsonl(resultats))
        if len(codes):
            dp = pd.Series(dimension_predite(codes).values, index=codes.id)
            pop["dimension_predite"] = pop.id.map(dp).fillna("non_codee")
    return pop


def divergences(r1: pd.DataFrame, r2: pd.DataFrame) -> list[str]:
    """Dispositions codées deux fois dont la pertinence ou une direction diffère."""
    cols = ["pertinent"] + [c for c in r1.columns if c.startswith("dir_")]
    m = r1[["id", *cols]].merge(r2[["id", *cols]], on="id", suffixes=("_1", "_2"))
    diff = np.zeros(len(m), dtype=bool)
    for c in cols:
        diff |= (m[f"{c}_1"] != m[f"{c}_2"]).to_numpy()
    return sorted(m.id[diff])


def exporter(
    cfg: dict, donnees: Path, echantillon: str, nom: str | None = None,
    resultats: Path | None = None, resultats2: Path | None = None, ecraser: bool = False,
) -> dict[str, Path]:  # fmt: skip
    """Tire l'échantillon demandé et écrit classeur, identifiants et clé."""
    v = cfg["validation"]
    nom = nom or echantillon
    # graine propre à un tour nommé (ex. mise_au_point_2), sinon celle de l'échantillon
    graine = (
        v["graines"].get(nom) or v["graines"]["audit" if echantillon == "audit" else echantillon]
    )
    c = chemins(cfg, donnees, nom)
    if c["xlsx"].exists() and not ecraser:
        raise FileExistsError(f"{c['xlsx'].name} existe déjà (--ecraser pour le remplacer)")
    source = donnees / cfg["normalisation"]["sortie"]
    meta = pd.read_parquet(source, columns=COLONNES_META)
    pop = population(meta, cfg)
    pas_avant = None

    if echantillon in ECHANTILLONS:
        pop = predire(pop[~pop.id.isin(ids_exclus(cfg, meta, nom))], resultats)
        tirage = tirer(pop, v["tailles"][echantillon], v["parts_types"], v["strates"], graine)
        tirage = tirage.assign(origine="aleatoire", pi=np.nan)
        criteres = {"parts_types": v["parts_types"], "strates": v["strates"]}
    elif echantillon == "retest":
        cle_test = pd.read_parquet(chemins(cfg, donnees, "test")["cle"])
        rng = np.random.default_rng(graine)
        n = min(v["tailles"]["retest"], len(cle_test))
        tirage = cle_test.iloc[np.sort(rng.choice(len(cle_test), n, replace=False))]
        tirage = tirage.rename(columns={"item": "item_origine"}).drop(columns="empreinte")
        pas_avant = date.today() + timedelta(days=v["retest_delai_jours"])
        criteres = {"source": "test", "delai_jours": v["retest_delai_jours"]}
    elif echantillon == "audit":
        if not resultats:
            raise ValueError("audit : --resultats requis")
        r1 = codes_llm(lire_jsonl(resultats))
        r2 = codes_llm(lire_jsonl(resultats2)) if resultats2 else None
        codes = pop[pop.id.isin(r1.id)]
        rng = np.random.default_rng(graine)
        n = round(v["audit_taux"] * len(codes))
        alea = set(codes.id.sort_values().iloc[rng.choice(len(codes), n, replace=False)])
        div = set(divergences(r1, r2)) if r2 is not None else set()
        tirage = codes[codes.id.isin(alea | div)].copy()
        tirage["origine"] = np.where(tirage.id.isin(div), "divergence", "aleatoire")
        tirage["pi"] = np.where(tirage.id.isin(div), 1.0, n / max(len(codes), 1))
        criteres = {"taux": v["audit_taux"], "n_codees": len(codes), "n_divergences": len(div)}
    else:
        raise ValueError(echantillon)

    textes = charger_textes(source, tirage.id.tolist())
    prefixe = {"retest": "R", "audit": "A"}.get(echantillon, "V")
    return ecrire_echantillon(
        tirage, textes, nom, prefixe, graine, cfg, donnees, criteres, pas_avant
    )


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows (cp1252)
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("echantillon", choices=[*ECHANTILLONS, "retest", "audit"])
    p.add_argument("--resultats", type=Path, help="resultats.jsonl du LLM (strate ou audit)")
    p.add_argument("--resultats2", type=Path, help="second passage du modèle (audit)")
    p.add_argument("--nom", help="nom de l'échantillon (par défaut : la sous-commande)")
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    p.add_argument("--ecraser", action="store_true", help="remplacer un classeur existant")
    a = p.parse_args(argv)
    try:
        c = exporter(charger_config(), a.donnees, a.echantillon, a.nom, a.resultats,
                     a.resultats2, a.ecraser)  # fmt: skip
    except (FileExistsError, ValueError) as e:
        print(e, file=sys.stderr)
        return 1
    n = pd.read_parquet(c["cle"]).shape[0]
    print(f"{n} items → {c['xlsx']} ; clé hors Git : {c['cle']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
