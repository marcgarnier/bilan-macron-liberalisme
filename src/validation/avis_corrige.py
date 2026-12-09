"""Corrigé humain des avis du gouvernement (D-015) : tirage et export Excel à l'aveugle.

L'échantillon réunit des interventions du test D-014, pour comparer les règles et les
deux consignes LLM sur les mêmes cas, et des interventions que les règles n'ont pas su
classer (indéterminées ou mixtes), qui sont la cible du lot complet.

Le fichier Excel ne contient ni réponse des règles ni réponse du LLM, ni date,
législature, gouvernement ou orateur. La strate de chaque intervention, qui révèle
l'avis des règles, est gardée dans un manifeste séparé, non versionné.

Usage :
    uv run python -m src.validation.avis_corrige
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from src.normalize import avis_llm as al
from src.normalize.commun import RACINE, charger_config

CHOIX = ["favorable", "defavorable", "sagesse", "retrait", "aucun_avis", "differencie"]

CONSIGNES = [
    "Codage à l'aveugle de l'avis du gouvernement sur des amendements (Assemblée nationale).",
    "",
    "Chaque ligne de l'onglet « A coder » est une intervention d'un membre du gouvernement en",
    "séance, pendant la discussion des amendements listés. Indiquez l'avis qu'il leur donne.",
    "",
    "Colonne AVIS (liste déroulante) :",
    "  favorable : le gouvernement soutient l'amendement ;",
    "  defavorable : il s'y oppose ;",
    "  sagesse : il s'en remet à la sagesse de l'Assemblée ;",
    "  retrait : il demande le retrait (y compris « retrait, sinon défavorable / sagesse ») ;",
    "  aucun_avis : l'intervention ne donne pas d'avis sur les amendements listés ;",
    "  differencie : avis différents selon les amendements listés → remplir DETAIL.",
    "",
    "Colonne DETAIL (seulement si differencie) : un avis par numéro, séparés par « ; »,",
    "  par exemple : 12=favorable; 15=defavorable; 18=aucun_avis",
    "",
    "« Même avis » ou ralliement au rapporteur : reprenez l'avis de la commission indiqué",
    "(repéré automatiquement ; s'il manque ou vous semble faux, signalez-le en REMARQUE).",
    "",
    "Ne codez que ce que dit le texte. Colonne REMARQUE libre (doute, cas limite).",
    "Ne modifiez pas les colonnes CODE, AMENDEMENTS ni INTERVENTION.",
]


def tirer(av: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Échantillon du corrigé : une ligne par intervention, avec sa strate et un code opaque."""
    c = cfg["validation_avis"]
    test = al.selection(av, "test", cfg)
    morceaux = [
        grp.sample(min(len(grp), c["depuis_test"]), random_state=c["graine"]).assign(
            strate=f"test_{code}"
        )
        for code, grp in test.groupby("avis_regles")
    ]
    it = al.interventions(av)
    it = it[~it.id.isin(test.id)]
    for code, n in (("I", c["indetermines"]), ("M", c["mixtes"])):
        pool = it[it.avis_regles.eq(code)]
        morceaux.append(
            pool.sample(min(len(pool), n), random_state=c["graine"]).assign(strate=code)
        )
    ech = pd.concat(morceaux).sample(frac=1, random_state=c["graine"]).reset_index(drop=True)
    ech["code"] = [f"A{i:03d}" for i in range(1, len(ech) + 1)]
    return ech


def exporter(ech: pd.DataFrame, chemin: Path) -> None:
    """Écrit le fichier à coder : consignes, puis une ligne par intervention, sans réponse."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Consignes"
    for i, ligne in enumerate(CONSIGNES, 1):
        ws.cell(i, 1, ligne)
    ws.column_dimensions["A"].width = 100

    ws = wb.create_sheet("A coder")
    entetes = [
        "CODE",
        "AMENDEMENTS",
        "AVIS COMMISSION (repéré)",
        "INTERVENTION",
        "AVIS",
        "DETAIL",
        "REMARQUE",
    ]
    largeurs = [8, 16, 14, 110, 14, 28, 30]
    fond = PatternFill("solid", fgColor="DDEBF7")
    for j, (nom, larg) in enumerate(zip(entetes, largeurs, strict=True), 1):
        cell = ws.cell(1, j, nom)
        cell.font = Font(bold=True)
        cell.fill = fond
        ws.column_dimensions[cell.column_letter].width = larg
    haut = Alignment(wrap_text=True, vertical="top")
    for i, r in enumerate(ech.itertuples(index=False), 2):
        valeurs = [
            r.code,
            ", ".join(f"no {n}" for n in dict.fromkeys(r.numeros)),
            al.CODES.get(r.avis_commission or "", "non repéré"),
            r.intervention,
        ]
        for j, v in enumerate(valeurs, 1):
            ws.cell(i, j, v).alignment = haut
        for j in (5, 6, 7):
            ws.cell(i, j).alignment = haut
    dv = DataValidation(type="list", formula1='"' + ",".join(CHOIX) + '"', allow_blank=True)
    dv.add(f"E2:E{len(ech) + 1}")
    ws.add_data_validation(dv)
    ws.freeze_panes = "B2"
    wb.active = 1
    chemin.parent.mkdir(parents=True, exist_ok=True)
    wb.save(chemin)


def main() -> int:
    cfg = charger_config()
    c = cfg["validation_avis"]
    fichier, manifeste = RACINE / c["fichier"], RACINE / c["manifeste"]
    if fichier.exists():
        print(f"{c['fichier']} existe déjà : je ne l'écrase pas (le supprimer pour retirer).")
        return 1
    av = pd.read_parquet(RACINE / cfg["normalisation"]["avis_cr"])
    ech = tirer(av, cfg)
    exporter(ech, fichier)
    manifeste.parent.mkdir(parents=True, exist_ok=True)
    ech[["code", "id", "compte_rendu", "strate", "numeros"]].to_parquet(manifeste)
    n_amdts = int(ech.numeros.map(lambda x: len(set(x))).sum())
    print(f"{len(ech)} interventions ({n_amdts} amendements) → {c['fichier']}")
    print(f"manifeste (strates, ne pas ouvrir avant le codage) → {c['manifeste']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
