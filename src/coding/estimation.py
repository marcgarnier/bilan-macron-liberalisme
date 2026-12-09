"""Estimation du coût du codage, tranche par tranche (session 05).

Lit les longueurs (`statistiques.py`), les ratios caractères → jetons mesurés
(`jetons.py`, `analysis/jetons.json`) et les tarifs de `config.yaml`, puis écrit
`docs/estimation_couts.md`. Aucun appel à l'API. Tout est recalculé : aucun chiffre saisi.

Modèle de coût d'une disposition, en Batch API avec codebook mis en cache :
    entrée utilisateur : jetons du message × tarif d'entrée × remise du lot ;
    codebook (système) : lecture de cache × tarif d'entrée × remise du lot (une écriture par
        lot dans le scénario central) ; scénario haut : aucun cache, tarif d'entrée plein ;
    sortie : jetons de la sortie JSON type (+ raisonnement éventuel) × tarif de sortie × lot.

Usage :
    uv run python -m src.coding.estimation [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from src.analysis.statistiques import COLONNES_META, STRATES, md, strate
from src.coding.jetons import construire_message
from src.normalize.commun import RACINE, charger_config

# longueurs fixes du gabarit de `construire_message`, déduites du gabarit lui-même
_VIDE = {"texte_titre": "", "texte": "", "numero_article": "", "article_vise": ""}
BASE_ARTICLE = len(construire_message(_VIDE)) - len("sans numéro")
BASE_AMENDEMENT = len(construire_message({**_VIDE, "type_disposition": "amendement"})) - len(
    "non précisé"
)
BASE_EXPOSE = (
    len(construire_message({**_VIDE, "type_disposition": "amendement", "expose": "e"}))
    - len(construire_message({**_VIDE, "type_disposition": "amendement"}))
    - 1
)
N_SANS_NUMERO = len("sans numéro")
N_NON_PRECISE = len("non précisé")


def longueur_message(df: pd.DataFrame) -> pd.Series:
    """Longueur en caractères de `construire_message` d'après les longueurs des champs."""
    amd = df.type_disposition.eq("amendement")
    num = df.n_numero_article.where(df.n_numero_article > 0, N_SANS_NUMERO)
    vise = df.n_article_vise.where(df.n_article_vise > 0, N_NON_PRECISE)
    article = BASE_ARTICLE + num
    amendement = BASE_AMENDEMENT + vise + (BASE_EXPOSE + df.n_expose).where(df.n_expose > 0, 0)
    return df.n_texte_titre + df.n_texte + article.where(~amd, amendement)


def cout(
    tarif: list[float],
    n: float,
    jetons_message: float,
    jetons_systeme: float,
    jetons_sortie: float,
    e: dict,
    cache_lecture: float,
) -> dict[str, float]:
    """Coût en dollars de `n` requêtes : scénario central (cache) et scénario haut (sans cache)."""
    entree, sortie = tarif
    lot = e["remise_lot"]
    m = 1e6
    base = lot * (jetons_message * entree + n * jetons_sortie * sortie) / m
    systeme_cache = lot * entree * jetons_systeme * (e["cache_ecriture"] + (n - 1) * cache_lecture)
    systeme_plein = lot * entree * jetons_systeme * n
    return {
        "central": base + (systeme_cache / m if n > 0 else 0.0),
        "haut": base + systeme_plein / m,
        "entree_utilisateur": jetons_message,
        "sortie": n * jetons_sortie,
    }


class Estimateur:
    def __init__(self, cfg: dict, mesure: dict, pop: pd.DataFrame):
        self.cfg = cfg
        self.e = cfg["estimation"]
        self.mesure = mesure
        self.pop = pop  # dispositions à coder, avec strate, annee, n_car
        self.modeles = self.e["modeles"]

    def jetons_message(self, modele: str, sous: pd.DataFrame) -> float:
        r = {s: c["ratio_global"] for s, c in self.mesure["modeles"][modele]["strates"].items()}
        return float((sous.n_car * sous.strate.map(r)).sum())

    def systeme(self, modele: str) -> float:
        return (
            self.mesure["modeles"][modele]["jetons_codebook_v0"] + self.e["jetons_consigne_systeme"]
        )

    def sortie(self, modele: str, raisonnement: float | None = None) -> float:
        r = self.e["jetons_raisonnement"] if raisonnement is None else raisonnement
        return self.mesure["modeles"][modele]["jetons_sortie_type"]["pertinent"] + r

    def cout_ensemble(
        self, modele: str, sous: pd.DataFrame, part: float = 1.0, raisonnement: float | None = None
    ) -> dict[str, float]:
        """Coût du codage de `part` des dispositions de `sous` (tirage aléatoire simple)."""
        n = len(sous) * part
        return cout(
            self.cfg["api"]["tarifs"][modele],
            n,
            self.jetons_message(modele, sous) * part,
            self.systeme(modele),
            self.sortie(modele, raisonnement),
            self.e,
            self.e["cache_lecture"][modele],
        )

    def cout_tirage(self, modele: str, sous: pd.DataFrame, n: int) -> dict[str, float]:
        """Coût de `n` dispositions tirées au hasard dans `sous` (espérance)."""
        return self.cout_ensemble(modele, sous, n / len(sous))


def preparer(donnees: Path, cfg: dict) -> pd.DataFrame:
    chemin = donnees / cfg["normalisation"]["sortie"]
    meta = pd.read_parquet(chemin, columns=COLONNES_META)
    lon = pd.read_parquet(donnees / "data/processed/longueurs.parquet")
    pop = meta.merge(lon, on="id")
    pop = pop[pop.exclusion.isna()].copy()
    pop["strate"] = strate(pop)
    pop["annee"] = pop.date.str[:4]
    pop["n_car"] = longueur_message(pop)
    return pop


def nombre(x: float, decimales: int = 0) -> str:
    """Nombre à la française : espace comme séparateur de milliers, virgule décimale."""
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


def dollars(x: float) -> str:
    return nombre(x, 2) + " $"


def rapport(est: Estimateur) -> list[str]:
    e, pop, mesure = est.e, est.pop, est.mesure
    tarifs = est.cfg["api"]["tarifs"]
    c1 = pop[pop.couche.eq(1)]
    amd = pop[pop.couche.eq(2)]
    out = ["# Estimation du coût du codage par l'API", ""]
    out += [
        "Document généré par `src/coding/estimation.py` (session 05) ; ne pas le modifier à la "
        "main. Aucune requête facturée : les jetons viennent de l'endpoint gratuit "
        "`messages.count_tokens` (`src/coding/jetons.py`, résultats dans `analysis/jetons.json`).",
        "",
        "## Hypothèses",
        "",
        "- **Modèles comparés** : " + " et ".join(f"`{m}`" for m in est.modeles) + ". Tarifs "
        "(dollars par million de jetons, entrée / sortie, `config.yaml`) : "
        + " ; ".join(f"`{m}` {tarifs[m][0]} / {tarifs[m][1]}" for m in est.modeles)
        + ".",
        f"- **Batch API** : remise de {e['remise_lot']:.0%} sur l'entrée et la sortie. "
        f"**Codebook mis en cache** : écriture {e['cache_ecriture']} × l'entrée, lecture "
        + " / ".join(f"{e['cache_lecture'][m]} × ({m})" for m in est.modeles)
        + " (Haiku 5.5 : taux de lecture non confirmé, 0,1 par prudence). Dans un lot, "
        "les accès au cache sont best-effort : le scénario **haut** suppose qu'aucun n'aboutit.",
        f"- **Message système** : codebook v0 intégral "
        f"({nombre(mesure['modeles'][est.modeles[0]]['jetons_codebook_v0'])} jetons mesurés pour "
        f"{nombre(mesure['modeles'][est.modeles[0]]['caracteres_codebook_v0'])} caractères) + "
        f"{nombre(e['jetons_consigne_systeme'])} jetons de consigne supposés. Le codebook "
        "opérationnel de la session 06 (exemples d'ancrage) sera plus long : le coût du "
        "codebook croît proportionnellement.",
        "- **Message utilisateur** (provisoire, `construire_message`) : titre du texte, numéro "
        "d'article (ou article visé), texte de la disposition, exposé sommaire pour les "
        "amendements. Ni date, ni auteur, ni gouvernement.",
        f"- **Sortie** : un objet JSON du codebook (section 13), {est.sortie(est.modeles[0]):.0f} "
        f"jetons mesurés pour une disposition pertinente, plus {e['jetons_raisonnement']} jetons "
        "de raisonnement (hypothèse à confirmer au pilote). Sensibilité en fin de document.",
        "- **Dispositions comptées** : non exclues (colonne `exclusion` nulle), amendements "
        "identiques fusionnés. Les trois tranches aléatoires (pilote, mise au point, test) sont "
        "des tirages au hasard dans la couche 1 ; leur coût est une espérance.",
        "",
        f"## Étalonnage caractères → jetons (200 dispositions, graine {mesure['graine']})",
        "",
    ]
    cal = []
    m0 = est.modeles[0]
    for s, c in mesure["modeles"][m0]["strates"].items():
        sous = pop[pop.strate.eq(s)]
        cal.append(
            {
                "strate": STRATES[s],
                "mesurées": c["n"],
                "jetons / caractère": round(c["ratio_global"], 3),
                "R²": round(c["r2"], 3),
                "caractères / disposition (population)": float(sous.n_car.mean()),
                "jetons / disposition": est.jetons_message(m0, sous) / len(sous),
            }
        )
    out += [md(pd.DataFrame(cal), index=False), ""]
    egaux = all(
        mesure["modeles"][m]["strates"] == mesure["modeles"][m0]["strates"] for m in est.modeles
    )
    out += [
        "Les deux modèles comptent exactement les mêmes jetons sur l'échantillon."
        if egaux
        else "Les deux modèles ne comptent pas les mêmes jetons : voir `analysis/jetons.json`.",
        "",
    ]

    def ligne(nom: str, sous: pd.DataFrame, part: float = 1.0, **kw) -> dict:
        r: dict = {"tranche": nom, "dispositions": round(len(sous) * part)}
        for m in est.modeles:
            c = est.cout_ensemble(m, sous, part, **kw)
            r[f"{m} (central)"] = dollars(c["central"])
            r[f"{m} (haut)"] = dollars(c["haut"])
        return r

    out += ["## Coût par strate (pour 1 000 dispositions)", ""]
    u = []
    for s in STRATES:
        sous = pop[pop.strate.eq(s)]
        r = ligne(STRATES[s], sous, 1000 / len(sous))
        u.append(r)
    out += [md(pd.DataFrame(u), index=False), ""]

    out += ["## Tranches de validation (tirages aléatoires dans la couche 1)", ""]
    t = [
        ligne(f"{nom.replace('_', ' ')} ({n})", c1, n / len(c1))
        for nom, n in e["tranches_aleatoires"].items()
    ]
    out += [md(pd.DataFrame(t), index=False), ""]
    out += [
        f"Population de tirage : {nombre(len(c1))} dispositions de la couche 1 à coder.",
        "Si le chercheur stratifie le tirage, recomposer le coût avec le tableau par strate.",
        "",
    ]

    out += ["## Lois et ordonnances, année par année (couche 1)", ""]
    lo = c1[c1.strate.isin(["loi", "projet_initial", "ordonnance"])]
    la = [ligne(a, g) for a, g in lo.groupby("annee")] + [ligne("Total", lo)]
    out += [md(pd.DataFrame(la), index=False), ""]

    out += ["## Décrets réglementaires (couche 1)", ""]
    dec = c1[c1.strate.eq("decret")]
    da = [ligne(a, g) for a, g in dec.groupby("annee")] + [ligne("Total", dec)]
    out += [md(pd.DataFrame(da), index=False), ""]

    out += [
        "## Amendements (couche 2, échantillon aléatoire)",
        "",
        "Le taux de tirage n'est pas fixé (`normalisation.description.taux`) : plusieurs taux "
        f"sont chiffrés, sans en choisir un. Population : {nombre(len(amd))} amendements à coder.",
        "",
    ]
    aa = [ligne(f"{nombre(t * 100, 1)} %", amd, t) for t in e["taux_amendements"]]
    aa.append(ligne("100 % (pour mémoire)", amd))
    out += [md(pd.DataFrame(aa), index=False), ""]

    out += ["## Récapitulatif", ""]
    rec = [
        ligne(
            "Pilote + mise au point + test", c1, sum(e["tranches_aleatoires"].values()) / len(c1)
        ),
        ligne("Lois et ordonnances (toutes années)", lo),
        ligne("Décrets", dec),
    ]
    for t in e["taux_amendements"]:
        rec.append(ligne(f"Amendements à {nombre(t * 100, 1)} %", amd, t))
    out += [md(pd.DataFrame(rec), index=False), ""]
    sans_amd = [
        sum(est.cout_ensemble(m, g)["central"] for g in (lo, dec))
        + sum(
            est.cout_ensemble(m, c1, n / len(c1))["central"]
            for n in e["tranches_aleatoires"].values()
        )
        for m in est.modeles
    ]
    seuil = est.cfg["budget"]["seuil_lot_usd"]
    out += [
        "Hors amendements, tranches de validation comprises, le scénario central coûte "
        + " et ".join(
            f"{dollars(x)} avec `{m}`" for x, m in zip(sans_amd, est.modeles, strict=True)
        )
        + f" ; le seuil de confirmation (`budget.seuil_lot_usd`) est de {seuil} $ par lot.",
        "",
    ]

    out += ["## Sensibilité : jetons de raisonnement par disposition", ""]
    sens = est.e["jetons_raisonnement_sensibilite"]
    se = []
    for nom, sous, part in [
        ("Lois et ordonnances", lo, 1.0),
        ("Décrets", dec, 1.0),
        ("Amendements à 1 %", amd, 0.01),
    ]:
        r: dict = {"ensemble": nom}
        for m in est.modeles:
            r[f"{m}, sans raisonnement"] = dollars(
                est.cout_ensemble(m, sous, part, raisonnement=0)["central"]
            )
            r[f"{m}, +{sens} jetons"] = dollars(
                est.cout_ensemble(m, sous, part, raisonnement=sens)["central"]
            )
        se.append(r)
    out += [md(pd.DataFrame(se), index=False), ""]
    ratio_max = max(c["ratio_global"] for c in mesure["modeles"][m0]["strates"].values())
    longues = int((pop.n_car * ratio_max > 100_000).sum())
    out += [
        "## Limites",
        "",
        "- Le gabarit de message et la sortie sont ceux de la session 05 ; le prompt de la "
        "session 06 les remplacera. Le pilote donnera les jetons réels (`usage`) à comparer à "
        "cette estimation.",
        f"- {longues} dispositions dépassent 100 000 jetons estimés (maximum : "
        f"{nombre(pop.n_car.max())} caractères) ; elles sont comptées telles quelles, la règle "
        "de découpage ou de troncature reste à fixer.",
        "- Les tarifs viennent de `config.yaml` (relevés le 2026-11-03) ; à revérifier avant "
        "tout envoi. Haiku 5.5 : au-delà de 100 000 jetons par prompt, le tarif est plus élevé "
        "(non modélisé ; effet négligeable vu le petit nombre de dispositions concernées).",
        "- Pas de second passage (retest) ni de reprise des réponses invalides.",
        "",
    ]
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--donnees", type=Path, default=RACINE, help="dossier contenant data/")
    args = p.parse_args(argv)
    cfg = charger_config()
    mesure = json.loads((RACINE / "analysis" / "jetons.json").read_text(encoding="utf-8"))
    est = Estimateur(cfg, mesure, preparer(args.donnees, cfg))
    out = rapport(est)
    sortie = RACINE / "docs" / "estimation_couts.md"
    sortie.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"écrit : {sortie.relative_to(RACINE)} ({len(out)} lignes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
