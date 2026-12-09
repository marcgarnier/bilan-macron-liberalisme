"""Mesures d'accord : alpha de Krippendorff, kappa pondéré, confusion, précision et rappel,
intervalles de confiance par bootstrap. Aucune dépendance hors numpy et pandas."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
import pandas as pd


def _vide(x) -> bool:
    return x is None or (isinstance(x, float) and np.isnan(x))


def alpha_krippendorff(
    donnees: Sequence[Sequence], niveau: str = "nominal", valeurs: Sequence | None = None
) -> float:
    """Alpha de Krippendorff pour une matrice codeurs × unités (valeurs manquantes : None/NaN).

    niveau : « nominal », « ordinal » (rangs de `valeurs`, ou ordre croissant) ou « intervalle ».
    Renvoie NaN si l'alpha n'est pas défini (moins de deux valeurs appariables, aucune variance).
    """
    unites = list(zip(*donnees, strict=True))
    presentes = sorted(
        {v for u in unites for v in u if not _vide(v)}, key=lambda x: (str(type(x)), x)
    )
    cats = list(valeurs) if valeurs is not None else presentes
    pos = {c: i for i, c in enumerate(cats)}
    k = len(cats)
    o = np.zeros((k, k))
    for u in unites:
        vals = [pos[v] for v in u if not _vide(v)]
        m = len(vals)
        if m < 2:
            continue
        for a in range(m):
            for b in range(m):
                if a != b:
                    o[vals[a], vals[b]] += 1 / (m - 1)
    nc = o.sum(axis=1)
    n = nc.sum()
    if n < 2:
        return float("nan")
    idx = np.arange(k)
    if niveau == "nominal":
        d2 = (idx[:, None] != idx[None, :]).astype(float)
    elif niveau == "intervalle":
        x = np.array(cats, dtype=float)
        d2 = (x[:, None] - x[None, :]) ** 2
    elif niveau == "ordinal":
        cum = np.concatenate([[0], np.cumsum(nc)])
        d2 = np.zeros((k, k))
        for c in range(k):
            for e in range(k):
                lo, hi = min(c, e), max(c, e)
                d2[c, e] = (cum[hi + 1] - cum[lo] - (nc[c] + nc[e]) / 2) ** 2
    else:
        raise ValueError(niveau)
    attendu = (np.outer(nc, nc) * d2).sum()
    if attendu == 0:
        return float("nan")
    return float(1 - (n - 1) * (o * d2).sum() / attendu)


def kappa_pondere(
    a: Sequence, b: Sequence, valeurs: Sequence, ponderation: str | None = "quadratique"
) -> float:
    """Kappa de Cohen (None : non pondéré ; « lineaire » ; « quadratique ») ; paires complètes."""
    paires = [(x, y) for x, y in zip(a, b, strict=True) if not (_vide(x) or _vide(y))]
    if not paires:
        return float("nan")
    pos = {c: i for i, c in enumerate(valeurs)}
    k = len(valeurs)
    obs = np.zeros((k, k))
    for x, y in paires:
        obs[pos[x], pos[y]] += 1
    obs /= obs.sum()
    att = np.outer(obs.sum(axis=1), obs.sum(axis=0))
    i = np.arange(k)
    if ponderation is None or k == 1:
        w = (i[:, None] == i[None, :]).astype(float)
    else:
        p = {"lineaire": 1, "quadratique": 2}[ponderation]
        w = 1 - (np.abs(i[:, None] - i[None, :]) / (k - 1)) ** p
    pe = (w * att).sum()
    if pe == 1:
        return float("nan")
    return float(((w * obs).sum() - pe) / (1 - pe))


def confusion(humain: Sequence, llm: Sequence, valeurs: Sequence) -> pd.DataFrame:
    """Matrice de confusion : lignes = codeur humain (référence), colonnes = LLM."""
    h = pd.Categorical(list(humain), categories=list(valeurs))
    m = pd.Categorical(list(llm), categories=list(valeurs))
    t = pd.crosstab(h, m, dropna=False)
    t.index.name, t.columns.name = "humain", "LLM"
    return t.reindex(index=list(valeurs), columns=list(valeurs), fill_value=0)


def precision_rappel(conf: pd.DataFrame) -> pd.DataFrame:
    """Précision (sur les codes du LLM), rappel (sur les codes humains) et effectif par code."""
    tp = np.diag(conf.to_numpy()).astype(float)
    pred, ref = conf.sum(axis=0).to_numpy(), conf.sum(axis=1).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        return pd.DataFrame(
            {"precision": tp / pred, "rappel": tp / ref, "n_humain": ref}, index=conf.index
        )


def bootstrap_ic(
    stat: Callable[[np.ndarray], float],
    n: int,
    repetitions: int,
    graine: int,
    niveau: float = 0.95,
) -> tuple[float, float]:
    """Intervalle percentile : `stat` reçoit un vecteur d'indices tirés avec remise parmi n."""
    if n == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(graine)
    tirages = np.array([stat(rng.integers(0, n, n)) for _ in range(repetitions)])
    tirages = tirages[~np.isnan(tirages)]
    if len(tirages) == 0:
        return (float("nan"), float("nan"))
    q = (1 - niveau) / 2
    return (float(np.quantile(tirages, q)), float(np.quantile(tirages, 1 - q)))
