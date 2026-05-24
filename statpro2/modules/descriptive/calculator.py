"""
Statistiques descriptives complètes.
Calcule TOUS les paramètres de 1er ordre, 2e ordre, coefficients d'asymétrie.
"""
import numpy as np
from math import log, sqrt, exp


def _fmt(x, d=4):
    if x is None: return "—"
    try: return f"{round(float(x), d):g}"
    except: return str(x)


def compute(xi: list, ni: list, mode="discrete", bi_inf=None, bi_sup=None):
    """
    Retourne (table_rows, results, conclusions)
    mode: 'discrete' ou 'continuous'
    bi_inf/bi_sup: bornes pour série continue (optionnel pour médiane interpolée)
    """
    xi = np.array(xi, dtype=float)
    ni = np.array(ni, dtype=float)
    n = ni.sum()

    # ── Tableau ───────────────────────────────────────────────────────────────
    ni_xi  = ni * xi
    ni_xi2 = ni * xi**2
    ni_inv = ni / xi
    ni_ln  = ni * np.log(xi)

    Ni = np.cumsum(ni)   # effectifs cumulés
    fi = ni / n          # fréquences relatives
    Fi = np.cumsum(fi)   # fréquences cumulées

    rows = []
    for i in range(len(xi)):
        r = {
            "xi":     _fmt(xi[i]),
            "ni":     _fmt(ni[i], 0),
            "FACA (Ni)": _fmt(Ni[i], 0),
            "ni·xi":  _fmt(ni_xi[i]),
            "ni·xi²": _fmt(ni_xi2[i]),
            "ni/xi":  _fmt(ni_inv[i]),
            "ni·ln(xi)": _fmt(ni_ln[i]),
        }
        # ni|xi-m| et ni(xi-m)² calculés après avoir la moyenne
        rows.append(r)

    # ── Paramètres 1er ordre ─────────────────────────────────────────────────
    mean_arith = ni_xi.sum() / n
    mean_geo   = exp(ni_ln.sum() / n)
    mean_harm  = n / ni_inv.sum()
    mean_quad  = sqrt((ni_xi2.sum()) / n)

    # Médiane interpolée pour continu, exacte pour discret
    if mode == "continuous" and bi_inf is not None:
        bi_inf = np.array(bi_inf, dtype=float)
        bi_sup = np.array(bi_sup, dtype=float)
        ampli  = bi_sup - bi_inf
        target = n / 2
        med_idx = np.searchsorted(Ni, target, side='left')
        med_idx = min(med_idx, len(xi)-1)
        prev_Ni = Ni[med_idx-1] if med_idx > 0 else 0
        median  = bi_inf[med_idx] + ((target - prev_Ni) / ni[med_idx]) * ampli[med_idx]
    else:
        target = n / 2
        med_idx = np.searchsorted(Ni, target, side='left')
        med_idx = min(med_idx, len(xi)-1)
        median = float(xi[med_idx])

    mode_val = float(xi[np.argmax(ni)])
    mode_eff = float(ni[np.argmax(ni)])

    # Quartiles
    def quantile(q):
        t = q * n
        if mode == "continuous" and bi_inf is not None:
            idx = np.searchsorted(Ni, t, side='left'); idx = min(idx, len(xi)-1)
            prev = Ni[idx-1] if idx > 0 else 0
            return bi_inf[idx] + ((t - prev) / ni[idx]) * ampli[idx]
        else:
            idx = np.searchsorted(Ni, t, side='left'); idx = min(idx, len(xi)-1)
            return float(xi[idx])

    q1 = quantile(0.25); q2 = quantile(0.50); q3 = quantile(0.75)

    # ── Paramètres 2e ordre ──────────────────────────────────────────────────
    ni_dev     = ni * np.abs(xi - mean_arith)
    ni_dev2    = ni * (xi - mean_arith)**2

    # Remplir colonnes manquantes dans rows
    for i in range(len(xi)):
        rows[i]["ni|xi−x̄|"]    = _fmt(ni_dev[i])
        rows[i]["ni(xi−x̄)²"]   = _fmt(ni_dev2[i])

    variance   = ni_dev2.sum() / n
    std_dev    = sqrt(variance)
    eam        = ni_dev.sum() / n     # Écart absolu moyen
    cv         = std_dev / mean_arith if mean_arith else None
    iq         = q3 - q1
    iqr        = (q3 - q1) / 2       # demi-intervalle interquartile
    etendue    = float(xi.max() - xi.min())

    # ── Coefficients d'asymétrie ─────────────────────────────────────────────
    pearson    = (mean_arith - mode_val) / std_dev if std_dev else None
    yule       = (q3 + q1 - 2*median) / (q3 - q1) if (q3-q1) else None

    # Moments centré d'ordre 3 et 4 (asymétrie de Fisher, kurtosis)
    mu3 = (ni * (xi - mean_arith)**3).sum() / n
    mu4 = (ni * (xi - mean_arith)**4).sum() / n
    fisher_asym = mu3 / (std_dev**3) if std_dev else None
    kurtosis    = mu4 / (std_dev**4) - 3 if std_dev else None  # excès

    # ── Totaux du tableau ────────────────────────────────────────────────────
    totals = {
        "xi": "TOTAL", "ni": _fmt(n, 0),
        "FACA (Ni)": "", "ni·xi": _fmt(ni_xi.sum()),
        "ni·xi²": _fmt(ni_xi2.sum()), "ni/xi": _fmt(ni_inv.sum()),
        "ni·ln(xi)": _fmt(ni_ln.sum()),
        "ni|xi−x̄|": _fmt(ni_dev.sum()), "ni(xi−x̄)²": _fmt(ni_dev2.sum()),
    }
    rows.append(totals)

    # ── Résultats formatés ───────────────────────────────────────────────────
    results = {
        "Effectif total N":       (_fmt(n, 0),        "Σ nᵢ"),
        "Mode Mo":                (_fmt(mode_val),     "xᵢ avec nᵢ max"),
        "Effectif modal":         (_fmt(mode_eff, 0),  "max(nᵢ)"),
        "Médiane Me":             (_fmt(median),       "Valeur centrale (50e perc.)"),
        "─── 1er ordre ───":      ("", ""),
        "Moyenne arithmétique x̄": (_fmt(mean_arith),  "Σ(nᵢ·xᵢ) / N"),
        "Moyenne géométrique":    (_fmt(mean_geo),     "exp(Σnᵢ·ln(xᵢ)/N)"),
        "Moyenne harmonique":     (_fmt(mean_harm),    "N / Σ(nᵢ/xᵢ)"),
        "Moyenne quadratique":    (_fmt(mean_quad),    "√(Σnᵢ·xᵢ²/N)"),
        "Quartile Q1":            (_fmt(q1),           "25e percentile"),
        "Quartile Q2 (Me)":       (_fmt(q2),           "50e percentile"),
        "Quartile Q3":            (_fmt(q3),           "75e percentile"),
        "─── 2e ordre ───":       ("", ""),
        "Variance σ²":            (_fmt(variance),     "Σnᵢ(xᵢ−x̄)² / N"),
        "Écart-type σ":           (_fmt(std_dev),      "√σ²"),
        "Écart absolu moyen":     (_fmt(eam),          "Σ|xᵢ−x̄|·nᵢ / N"),
        "IQ (Q3−Q1)":             (_fmt(iq),           "Intervalle interquartile"),
        "IQR (demi-IQ)":          (_fmt(iqr),          "(Q3−Q1)/2"),
        "Étendue":                (_fmt(etendue),      "Max − Min"),
        "Coef. de variation":     (_fmt(cv),           "σ / x̄"),
        "─── Asymétrie ───":      ("", ""),
        "Coef. Pearson":          (_fmt(pearson),      "(x̄ − Mo) / σ"),
        "Coef. Yule":             (_fmt(yule),         "(Q3+Q1−2Me) / (Q3−Q1)"),
        "Moment μ₃ (asymétrie)":  (_fmt(fisher_asym),  "μ₃/σ³  (Fisher)"),
        "Moment μ₄ (kurtosis)":   (_fmt(kurtosis),     "μ₄/σ⁴ − 3  (excès)"),
    }

    # ── Conclusions ──────────────────────────────────────────────────────────
    def asym_txt(v, name):
        if v is None: return ("info", f"{name} : non calculable")
        if abs(v) < 0.1: t = "distribution symétrique"
        elif v > 0: t = "asymétrie à droite (queue droite)"
        else: t = "asymétrie à gauche (queue gauche)"
        return ("info", f"{name} = {_fmt(v)} → {t}")

    concl = [
        ("info", f"Moyenne arithmétique = {_fmt(mean_arith)}"),
        ("info", f"Médiane = {_fmt(median)}  |  Mode = {_fmt(mode_val)}"),
        ("info", f"σ = {_fmt(std_dev)}  |  CV = {_fmt(cv)} → " + (
            "série homogène (CV < 0.15)" if cv and cv < 0.15 else
            "dispersion modérée" if cv and cv < 0.30 else
            "série hétérogène (CV ≥ 0.30)"
        ) if cv else "CV non calculable"),
        asym_txt(pearson, "Pearson"),
        asym_txt(yule, "Yule"),
        asym_txt(fisher_asym, "Fisher"),
        ("info", f"Kurtosis = {_fmt(kurtosis)} → " + (
            "distribution leptokurtique (queue épaisse)" if kurtosis and kurtosis > 0.5 else
            "distribution platykurtique (queue fine)" if kurtosis and kurtosis < -0.5 else
            "distribution mésokurtique (≈ normale)"
        ) if kurtosis is not None else "Kurtosis non calculable"),
    ]

    return rows, results, concl
