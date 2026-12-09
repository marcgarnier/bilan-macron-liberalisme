"""Texte des articles abrogés par une disposition du JORF (D-025).

Une disposition qui se borne à abroger un article (« L'article X est abrogé ») ne se code pas
sans le texte supprimé (codebook, règle 6). La base LEGI le fournit : un article du JORF
(`articles.ids_legi`) est l'article « modificateur » de liens `ABROGE` / `ABROGATION`
(`legi_modifications`), dont `id_version_avant` désigne la version abrogée
(`legi_versions`). Le texte rendu est borné à `max_car` caractères.
"""

from __future__ import annotations

import pandas as pd

LIENS_ABROGATION = ("ABROGE", "ABROGATION")


def textes_abroges(
    articles: pd.DataFrame, modifications: pd.DataFrame, versions: pd.DataFrame, max_car: int
) -> pd.Series:
    """Texte abrogé par article du JORF, indexé par l'identifiant JORFARTI.

    `articles` : id, ids_legi ; `modifications` : typelien, id_article_modificateur_legi,
    id_version_avant ; `versions` : id, num, titre_texte_legi, texte.
    """
    a = articles[["id", "ids_legi"]].explode("ids_legi").dropna(subset=["ids_legi"])
    m = modifications[modifications.typelien.isin(LIENS_ABROGATION)]
    m = m[["id_article_modificateur_legi", "id_version_avant"]].dropna().drop_duplicates()
    v = versions[["id", "num", "titre_texte_legi", "texte"]].drop_duplicates("id")
    j = (
        a.merge(m, left_on="ids_legi", right_on="id_article_modificateur_legi")
        .merge(v, left_on="id_version_avant", right_on="id")
        .rename(columns={"id_x": "id_jorf"})
        .drop_duplicates(["id_jorf", "id_version_avant"])
        .sort_values(["id_jorf", "titre_texte_legi", "num"], na_position="last")
    )
    if j.empty:
        return pd.Series(dtype="object")
    j["bloc"] = [
        f"Article {_s(n) or 'sans numéro'} ({_s(t) or 'texte non précisé'}) :\n"
        f"{_s(x).strip() or '(texte non disponible)'}"
        for n, t, x in zip(j.num, j.titre_texte_legi, j.texte, strict=True)
    ]
    return j.groupby("id_jorf").bloc.agg(lambda b: borner(list(b), max_car))


def _s(x) -> str:
    return x if isinstance(x, str) else ""


def borner(blocs: list[str], max_car: int) -> str:
    """Concatène les blocs jusqu'à `max_car` caractères et signale ce qui est omis."""
    texte, n = "", 0
    for b in blocs:
        suivant = b if not texte else texte + "\n\n" + b
        if len(suivant) > max_car:
            if not texte:
                texte, n = b[:max_car].rstrip() + " […]", 1
            break
        texte, n = suivant, n + 1
    if n < len(blocs):
        texte += f"\n\n[… {len(blocs) - n} autre(s) article(s) abrogé(s) non reproduit(s)]"
    return texte
