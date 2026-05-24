"""
Test du Khi-deux d'indépendance.
Utilise scipy.stats.chi2_contingency (identique au notebook cours).
"""
import numpy as np
import scipy.stats as st
from scipy.stats.distributions import chi2


def _fmt(x, d=4):
    try: return f"{round(float(x), d):g}"
    except: return "—"


def compute_khi2(observed: list[list], alpha: float = 0.05):
    """
    Retourne (expected_rows, contrib_rows, results, conclusions)
    où expected_rows et contrib_rows sont des listes de dict pour affichage.
    """
    obs = np.array(observed, dtype=float)
    r, c = obs.shape
    n = obs.sum()

    # scipy.stats.chi2_contingency — identique au notebook
    d, p_val, ddl, expected = st.chi2_contingency(obs)

    # Distance critique
    D = chi2.ppf(1 - alpha, df=ddl)
    reject = d > D

    # Contributions cellulaires (obs-exp)²/exp
    contrib = (obs - expected)**2 / expected

    # Formats pour affichage
    col_labels = [f"C{j+1}" for j in range(c)]
    row_labels  = [f"L{i+1}" for i in range(r)]

    expected_rows = []
    for i in range(r):
        row = {"": row_labels[i]}
        for j, cn in enumerate(col_labels):
            row[cn] = _fmt(expected[i, j], 3)
        row["Σ ligne"] = _fmt(obs[i].sum(), 0)
        expected_rows.append(row)

    contrib_rows = []
    for i in range(r):
        row = {"": row_labels[i]}
        for j, cn in enumerate(col_labels):
            row[cn] = _fmt(contrib[i, j], 4)
        contrib_rows.append(row)

    # Marginals
    obs_rows = []
    for i in range(r):
        row = {"": row_labels[i]}
        for j, cn in enumerate(col_labels):
            row[cn] = _fmt(obs[i, j], 0)
        row["Σ ligne"] = _fmt(obs[i].sum(), 0)
        obs_rows.append(row)
    # Ligne totaux colonnes
    total_row = {"": "Σ col."}
    for j, cn in enumerate(col_labels):
        total_row[cn] = _fmt(obs[:, j].sum(), 0)
    total_row["Σ ligne"] = _fmt(n, 0)
    obs_rows.append(total_row)

    results = {
        "Lignes × Colonnes":    (f"{r} × {c}", ""),
        "Effectif total N":     (_fmt(n, 0), "Σ tous les nᵢⱼ"),
        "χ² calculé (d)":       (_fmt(d, 4), "Σ[(nᵢⱼ−n̂ᵢⱼ)²/n̂ᵢⱼ]  via scipy"),
        "Degrés de liberté":    (_fmt(ddl, 0), "(r−1)×(c−1)"),
        "Risque α":             (_fmt(alpha), ""),
        "χ² critique (D)":      (_fmt(D, 4), f"chi2.ppf(1−α, ddl={ddl})"),
        "p-value":              (_fmt(p_val, 6), "P(χ² ≥ d)"),
    }

    concl = [
        ("no" if reject else "ok",
         "REJETER H₀ : variables DÉPENDANTES (liées)" if reject
         else "ACCEPTER H₀ : variables INDÉPENDANTES"),
        ("info", f"d = {_fmt(d)} {'>' if reject else '≤'} D = {_fmt(D)}"),
        ("info", f"p-value = {_fmt(p_val, 6)}  |  α = {_fmt(alpha)}"),
        ("info", "Règle : d > D → Rejet de H₀ (dépendance)"),
    ]

    return obs_rows, expected_rows, contrib_rows, results, concl
