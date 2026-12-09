"""Correction des estimations par *design-based supervised learning* (Egami et al., 2023).

Les codes du LLM (Ŷ) sont disponibles pour toutes les dispositions ; le code humain (Y) pour
un sous-échantillon tiré avec une probabilité connue π_i (R_i = 1 si codé à la main). Le
pseudo-résultat

    Ỹ_i = Ŷ_i + (R_i / π_i) (Y_i − Ŷ_i)

est sans biais pour Y_i quelle que soit la qualité de Ŷ, dès que π_i > 0 est connu : les
erreurs du LLM, même corrélées aux variables explicatives, sont corrigées. L'analyse en aval
(moyenne, régression linéaire) se fait sur Ỹ avec une variance sandwich (méthode des moments).

Ici Ŷ est fixe (codes du LLM, non ajustés sur les codes humains) : le *cross-fitting* de la
méthode générale n'est pas nécessaire.
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import NormalDist

import numpy as np


@dataclass
class Estimation:
    coef: np.ndarray
    se: np.ndarray
    niveau: float = 0.95

    @property
    def ic(self) -> np.ndarray:
        z = NormalDist().inv_cdf(0.5 + self.niveau / 2)
        return np.column_stack([self.coef - z * self.se, self.coef + z * self.se])


def pseudo_resultats(y_llm, y_humain, code, pi) -> np.ndarray:
    """Ỹ = Ŷ + R/π (Y − Ŷ) ; y_humain peut être NaN là où R = 0."""
    y_llm = np.asarray(y_llm, float)
    r = np.asarray(code, bool)
    pi = np.broadcast_to(np.asarray(pi, float), y_llm.shape)
    if np.any(r & ~(pi > 0)):
        raise ValueError("π doit être > 0 pour les dispositions codées à la main")
    y_h = np.where(r, np.asarray(y_humain, float), 0.0)
    if np.any(r & np.isnan(y_h)):
        raise ValueError("code humain manquant pour une disposition marquée R = 1")
    corr = np.zeros_like(y_llm)
    corr[r] = (y_h[r] - y_llm[r]) / pi[r]
    return y_llm + corr


def dsl_moyenne(y_llm, y_humain, code, pi, niveau: float = 0.95) -> Estimation:
    """Moyenne corrigée et son erreur type."""
    yt = pseudo_resultats(y_llm, y_humain, code, pi)
    n = len(yt)
    return Estimation(np.array([yt.mean()]), np.array([yt.std(ddof=1) / np.sqrt(n)]), niveau)


def dsl_regression(x, y_llm, y_humain, code, pi, niveau: float = 0.95) -> Estimation:
    """Régression linéaire de Ỹ sur X (constante ajoutée), erreurs types sandwich (HC0)."""
    yt = pseudo_resultats(y_llm, y_humain, code, pi)
    x = np.asarray(x, float)
    x = x.reshape(-1, 1) if x.ndim == 1 else x
    xx = np.column_stack([np.ones(len(x)), x])
    pain = np.linalg.inv(xx.T @ xx)
    beta = pain @ xx.T @ yt
    u = yt - xx @ beta
    viande = (xx * u[:, None] ** 2).T @ xx
    v = pain @ viande @ pain
    return Estimation(beta, np.sqrt(np.diag(v)), niveau)
