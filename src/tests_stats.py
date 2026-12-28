"""Tests d'association entre une variable et l'annulation."""
import numpy as np
import pandas as pd
from scipy import stats


def khi2(d: pd.DataFrame, variable: str) -> dict:
    """Khi-deux et V de Cramér (0 : aucune association, 1 : association totale)."""
    t = pd.crosstab(d[variable], d["annulee"])
    chi2, p, ddl, _ = stats.chi2_contingency(t)
    v = np.sqrt(chi2 / (t.values.sum() * (min(t.shape) - 1)))
    return {"test": "Khi-deux", "statistique": chi2, "p": p, "effet": v, "mesure": "V de Cramér"}


def mann_whitney(d: pd.DataFrame, variable: str) -> dict:
    """Mann-Whitney et corrélation bisériale de rang (0 : aucun écart, 1 : séparation totale)."""
    x = d.dropna(subset=[variable])
    a, b = x.loc[x["annulee"], variable], x.loc[~x["annulee"], variable]
    u, p = stats.mannwhitneyu(a, b)
    return {"test": "Mann-Whitney", "statistique": u, "p": p, "effet": 2 * u / (len(a) * len(b)) - 1,
            "mesure": "Corrélation de rang"}


def force(effet: float) -> str:
    e = abs(effet)
    return "négligeable" if e < 0.05 else "faible" if e < 0.15 else "modérée" if e < 0.35 else "forte"
