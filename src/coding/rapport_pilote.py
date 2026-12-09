# ruff: noqa: E501 (lignes de rapport Markdown)
"""Rapport du pilote (session 06) : validité, répartition des codes, durée, coût, exemples.

Lit `resultats.jsonl`, `tentatives.jsonl` et `manifeste.json` du run, sans appel à l'API, et
écrit `docs/rapport_pilote.md`. Les trois réponses « commentées » sont choisies par règle
(première réponse pertinente à extrait retrouvé, première non pertinente, réponse à la plus
faible confiance) ; le commentaire de lecture est ajouté à la main sous chaque exemple.

Usage :
    uv run python -m src.coding.rapport_pilote [--run pilote] [--donnees DOSSIER]
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.analysis.statistiques import strate
from src.coding import code_batch as cbt
from src.coding.codebook import DIMENSIONS
from src.normalize.commun import RACINE, charger_config

QUESTIONS = """\
## Questions en attente de réponse du chercheur

Détail : `docs/ambiguites_codebook.md`. Aucune n'est tranchée dans `codebook/codebook.yaml`.

1. Amendement de suppression (règle 5) : joindre le texte de l'article visé, ou coder 0 / confiance 1 ?
2. Confiance : définir les niveaux 2 et 3 (proposition dans le document).
3. Instrument de Hood : valider ou remplacer les gloses proposées.
4. Sanitaire : quelle dimension quand libertés publiques et sociétal sont touchées ?
5. Disposition non pertinente : convention NC / 0, saillance et confiance 1 à 3, `instrument` vide.
6. Domaine contesté : priorité entre deux domaines ; définition de « autre ».
7. Extrait cité : toujours tiré du dispositif, jamais de l'exposé sommaire (règle 1) ?
8. Règle 9 : retrait de l'en-tête « Nature n° AAAA-NNN du JJ mois AAAA » des titres ; dates dans le corps.
9. Obligations pesant sur les entreprises : toute règle générale est −1 en économique.
10. Mineurs : rien sur la dimension libertés publiques.
11. Exemples d'ancrage : désigner les textes réels à écarter (`codage.pilote.exclure_ids`).
12. Pilote : codes montrés ici (section 12 du codebook compte le pilote dans la mise au point).

Choix d'ingénierie provisoires (D-019) : titres sans numéro ni date ; tirage à parts égales entre
lois, projets initiaux, ordonnances et décrets ; réflexion désactivée ; un seul réessai.
"""


def _tab(s: pd.Series, nom: str) -> list[str]:
    t = s.value_counts(dropna=False).sort_index()
    return ["| " + nom + " | n |", "| --- | ---: |", *[f"| {k} | {v} |" for k, v in t.items()], ""]


def _md(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    nom = df.index.name or ""
    lignes = [f"| {nom} | " + " | ".join(cols) + " |", "| --- |" + " ---: |" * len(cols)]
    lignes += [
        f"| {i} | " + " | ".join(str(v) for v in row) + " |"
        for i, row in zip(df.index, df.to_numpy(), strict=True)
    ]
    return "\n".join(lignes)


def _bloc(texte: str, n: int = 700) -> str:
    t = " ".join(str(texte).split())
    return ("> " + t[:n] + (" […]" if len(t) > n else "")).replace("\n", " ")


def rapport(cfg: dict, donnees: Path, run_nom: str, modele: str) -> list[str]:
    run = cbt.Run(cfg, donnees, run_nom, modele)
    m = run.manifeste()
    finals = cbt.lire_jsonl(run.resultats)
    essais = pd.DataFrame(cbt.lire_jsonl(run.tentatives))
    disp = run.dispositions()
    disp["strate"] = strate(disp)
    n = len(disp)
    r = pd.DataFrame(finals)
    valides = r[r.valide]
    rep = pd.DataFrame([{"id": x["id"], **x["reponse"]} for x in valides.to_dict("records")])
    e, tarif = cfg["estimation"], cfg["api"]["tarifs"][modele]

    premier = essais[essais.tentative == 1]
    cout = sum(
        cbt.cout_reel(u, tarif, e, e["cache_lecture"][modele]) for u in essais.usage.tolist()
    )
    debut = datetime.fromisoformat(m["lots"][0]["soumis_le"])
    fin = datetime.fromisoformat(m["lots"][-1]["ended_at"])
    sortie = [f"## Résultats — {modele}", ""]
    sortie += [
        f"- Dispositions : {n} ; réponses définitives valides : {len(valides)} "
        f"({len(valides) / n:.0%}).",
        f"- Valides au premier essai : {int(premier.valide.sum())} ({premier.valide.mean():.0%}) ; "
        f"réessais : {int((~premier.valide).sum())}.",
        f"- Extrait retrouvé tel quel dans le texte : {int(valides.extrait_trouve.sum())} sur "
        f"{len(valides)} ({valides.extrait_trouve.mean():.0%}).",
        f"- Durée (envoi → fin du dernier lot) : {(fin - debut).total_seconds() / 60:.1f} min ; "
        f"lots : {len(m['lots'])}.",
        f"- Coût réel (Batch API) : {cout:.4f} $ ; estimation plafond "
        f"{m['estimation']['cout_haut_usd']:.4f} $, centrale {m['estimation']['cout_central_usd']:.4f} $.",
        f"- Jetons : entrée {int(essais.usage.map(lambda u: u['input_tokens']).sum())}, "
        f"lecture de cache {int(essais.usage.map(lambda u: u['cache_read_input_tokens']).sum())}, "
        f"écriture de cache {int(essais.usage.map(lambda u: u['cache_creation_input_tokens']).sum())}, "
        f"sortie {int(essais.usage.map(lambda u: u['output_tokens']).sum())}.",
        f"- Modèle(s) renvoyé(s) : {', '.join(sorted(r.modele.dropna().unique()))} ; "
        f"codebook {r.codebook_version.iloc[0]}.",
        "",
    ]
    invalides = essais[~essais.valide]
    if len(invalides):
        sortie += ["Erreurs de validation observées :", ""]
        sortie += [
            f"- {k} ({v})"
            for k, v in invalides.erreurs.map(lambda x: x[0][:90]).value_counts().head(6).items()
        ]
        sortie.append("")

    sortie += ["### Répartition des codes", ""]
    sortie += _tab(rep.pertinent, "pertinent")
    sortie += _tab(rep.motif_non_pertinent.fillna("(pertinent)"), "motif")
    pert = rep[rep.pertinent]
    for d in DIMENSIONS:
        dire = pert.dimensions.map(lambda x, d=d: str(x[d]["direction"]))
        inten = pert.dimensions.map(lambda x, d=d: x[d]["intensite"])
        tab = pd.crosstab(dire, inten).reindex(["1", "0", "-1", "NC"]).fillna(0).astype(int)
        sortie += [
            f"**{d}** (direction en lignes, intensité en colonnes, dispositions pertinentes)",
            "",
        ]
        sortie += [_md(tab), ""]
    sortie += _tab(pert.saillance, "saillance") + _tab(pert.confiance, "confiance")
    sortie += _tab(pert.instrument.map(lambda x: "+".join(x) or "(vide)"), "instrument")
    sortie += _tab(pert.contrainte_externe, "contrainte externe")
    sortie += _tab(pert.domaine_conteste, "domaine contesté")
    sortie += _tab(pert.temporalite, "temporalité")
    sortie += ["### Par type de texte", ""]
    par = rep.merge(disp[["id", "strate"]], on="id")
    par["pertinent"] = par.pertinent.map({True: "pertinent", False: "non pertinent"})
    sortie += [_md(pd.crosstab(par.strate, par.pertinent)), ""]

    # trois exemples
    src = disp.set_index("id")
    ex = []
    p = valides[valides.reponse.map(lambda x: x["pertinent"]) & valides.extrait_trouve]
    if len(p):
        ex.append(("Réponse pertinente, extrait retrouvé", p.iloc[0]))
    q = valides[valides.reponse.map(lambda x: not x["pertinent"])]
    if len(q):
        ex.append(("Réponse non pertinente", q.iloc[0]))
    f = valides.assign(c=valides.reponse.map(lambda x: x["confiance"])).sort_values(
        "c", kind="stable"
    )
    f = f[~f.id.isin([x["id"] for _, x in ex])]
    if len(f):
        ex.append(("Réponse à la plus faible confiance (autre disposition)", f.iloc[0]))
    sortie += ["### Trois réponses", ""]
    for titre, x in ex:
        rp = x["reponse"]
        s = src.loc[x["id"]]
        sortie += [
            f"**{titre}** — `{x['id']}` ({s.strate})",
            "",
            f"Titre : {cbt.anonymiser_titre(s.texte_titre)} — article {s.numero_article}",
            "",
            _bloc(s.texte),
            "",
            f"Extrait cité : « {rp['extrait_cite']} » — retrouvé dans le texte : "
            f"{'oui' if x['extrait_trouve'] else 'non'}",
            "",
            f"Justification : {rp['justification']}",
            "",
            "Codes : "
            + ", ".join(
                f"{d} {rp['dimensions'][d]['direction']}/{rp['dimensions'][d]['intensite']}"
                for d in DIMENSIONS
            )
            + f" ; saillance {rp['saillance']} ; confiance {rp['confiance']} ; "
            f"domaine {rp['domaine_conteste']} ; contrainte {rp['contrainte_externe']} ; "
            f"temporalité {rp['temporalite']}",
            "",
            "Commentaire : _à rédiger après lecture_",
            "",
        ]
    return sortie


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--run", default="pilote")
    p.add_argument("--modele", default="claude-haiku-5-5")
    p.add_argument("--donnees", type=Path, default=RACINE)
    args = p.parse_args(argv)
    cfg = charger_config()
    texte = [f"# Rapport du pilote (session 06, run « {args.run} »)", "", QUESTIONS]
    texte += rapport(cfg, args.donnees, args.run, args.modele)
    sortie = RACINE / "docs" / "rapport_pilote.md"
    sortie.write_text("\n".join(texte), encoding="utf-8")
    print(f"écrit : {sortie.relative_to(RACINE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
