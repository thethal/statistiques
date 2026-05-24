"""
Tests d'hypothèses — calculs depuis données brutes ou paramètres saisis.
Conformité moyenne (Z/t), conformité fréquence, homogénéité.
"""
import numpy as np
from scipy import stats
from scipy.stats.distributions import t as t_dist, norm


def _fmt(x, d=4):
    if x is None: return "—"
    try: return f"{round(float(x), d):g}"
    except: return str(x)


def stats_from_raw(values: list) -> dict:
    a = np.array(values, dtype=float)
    return {"n": len(a), "mean": float(a.mean()),
            "s": float(a.std(ddof=1)), "sigma": float(a.std(ddof=0)),
            "var_s": float(a.var(ddof=1)), "var": float(a.var(ddof=0)),
            "min": float(a.min()), "max": float(a.max()), "median": float(np.median(a))}


def stats_from_table(xi: list, ni: list) -> dict:
    xi, ni = np.array(xi, dtype=float), np.array(ni, dtype=float)
    N = ni.sum()
    mean = (ni * xi).sum() / N
    var = (ni * (xi - mean)**2).sum() / N
    std = np.sqrt(var)
    return {"n": int(N), "mean": float(mean), "s": float(std),
            "sigma": float(std), "var_s": float(var), "var": float(var)}


def test_z_mean(xbar, mu0, sigma, n, alpha, side="bilateral"):
    z_calc = (xbar - mu0) / (sigma / np.sqrt(n))
    if side == "bilateral":
        z_crit = norm.ppf(1 - alpha/2)
        p_val = 2 * norm.sf(abs(z_calc))
        reject = abs(z_calc) > z_crit
        zone = f"|Z| = {_fmt(abs(z_calc))} {'>' if reject else '≤'} Zα/2 = {_fmt(z_crit)}"
    elif side == "right":
        z_crit = norm.ppf(1 - alpha)
        p_val = norm.sf(z_calc)
        reject = z_calc > z_crit
        zone = f"Z = {_fmt(z_calc)} {'>' if reject else '≤'} Zα = {_fmt(z_crit)}"
    else:
        z_crit = -norm.ppf(1 - alpha)
        p_val = norm.cdf(z_calc)
        reject = z_calc < z_crit
        zone = f"Z = {_fmt(z_calc)} {'<' if reject else '≥'} -Zα = {_fmt(abs(z_crit))}"
    results = {
        "Moyenne éch. x̄":      (_fmt(xbar),   ""),
        "Moyenne théorique μ₀": (_fmt(mu0),    "H₀ : μ = μ₀"),
        "σ (connu)":            (_fmt(sigma),  "Écart-type de la population"),
        "n":                    (_fmt(n,0),    "Taille de l'échantillon"),
        "α":                    (_fmt(alpha),  "Risque de première espèce"),
        "Z calculé":            (_fmt(z_calc), "(x̄ − μ₀) / (σ/√n)"),
        "Z critique":           (_fmt(z_crit), f"Table normale ({side})"),
        "p-value":              (_fmt(p_val),  ""),
    }
    return results, _dec(reject, zone)


def test_t_mean(xbar, mu0, s, n, alpha, side="bilateral"):
    ddl = n - 1
    t_calc = (xbar - mu0) / (s / np.sqrt(n))
    if side == "bilateral":
        t_crit = t_dist.ppf(1 - alpha/2, ddl)
        p_val = 2 * t_dist.sf(abs(t_calc), ddl)
        reject = abs(t_calc) > t_crit
        zone = f"|t| = {_fmt(abs(t_calc))} {'>' if reject else '≤'} tα/2 = {_fmt(t_crit)}"
    elif side == "right":
        t_crit = t_dist.ppf(1 - alpha, ddl)
        p_val = t_dist.sf(t_calc, ddl)
        reject = t_calc > t_crit
        zone = f"t = {_fmt(t_calc)} {'>' if reject else '≤'} tα = {_fmt(t_crit)}"
    else:
        t_crit = t_dist.ppf(alpha, ddl)
        p_val = t_dist.cdf(t_calc, ddl)
        reject = t_calc < t_crit
        zone = f"t = {_fmt(t_calc)} {'<' if reject else '≥'} -tα = {_fmt(abs(t_crit))}"
    results = {
        "Moyenne éch. x̄":      (_fmt(xbar),   ""),
        "Moyenne théorique μ₀": (_fmt(mu0),    "H₀ : μ = μ₀"),
        "s (estimé)":           (_fmt(s),      "Écart-type de l'échantillon"),
        "n":                    (_fmt(n,0),    ""),
        "ddl = n−1":            (_fmt(ddl,0),  "Degrés de liberté"),
        "α":                    (_fmt(alpha),  ""),
        "t calculé":            (_fmt(t_calc), "(x̄ − μ₀) / (s/√n)"),
        "t critique":           (_fmt(t_crit), f"Table Student ddl={ddl} ({side})"),
        "p-value":              (_fmt(p_val),  ""),
    }
    return results, _dec(reject, zone)


def test_z_freq(k, n, p0, alpha, side="left"):
    f_obs = k / n
    q0 = 1 - p0
    z_calc = (f_obs - p0) / np.sqrt(p0 * q0 / n)
    if side == "bilateral":
        z_crit = norm.ppf(1 - alpha/2)
        p_val = 2 * norm.sf(abs(z_calc))
        reject = abs(z_calc) > z_crit
        zone = f"|Z| = {_fmt(abs(z_calc))} {'>' if reject else '≤'} Zα/2 = {_fmt(z_crit)}"
    elif side == "right":
        z_crit = norm.ppf(1 - alpha)
        p_val = norm.sf(z_calc)
        reject = z_calc > z_crit
        zone = f"Z = {_fmt(z_calc)} {'>' if reject else '≤'} Zα = {_fmt(z_crit)}"
    else:
        z_crit = -norm.ppf(1 - alpha)
        p_val = norm.cdf(z_calc)
        reject = z_calc < z_crit
        zone = f"Z = {_fmt(z_calc)} {'<' if reject else '≥'} -Zα = {_fmt(abs(z_crit))}"
    results = {
        "Succès k":              (_fmt(k,0),   ""),
        "Taille n":              (_fmt(n,0),   ""),
        "Fréq. obs. f = k/n":   (_fmt(f_obs), ""),
        "Fréq. théor. p₀":      (_fmt(p0),    "H₀ : f = p₀"),
        "q₀ = 1 − p₀":         (_fmt(q0),    ""),
        "α":                    (_fmt(alpha), ""),
        "Z calculé":            (_fmt(z_calc),"(f − p₀)/√(p₀q₀/n)"),
        "Z critique":           (_fmt(z_crit),f"Table normale ({side})"),
        "p-value":              (_fmt(p_val), ""),
    }
    return results, _dec(reject, zone)


def compare_two_means_raw(x1, x2, alpha, side="bilateral"):
    x1, x2 = np.array(x1, dtype=float), np.array(x2, dtype=float)
    n1, n2 = len(x1), len(x2)
    m1, m2 = x1.mean(), x2.mean()
    s1, s2 = x1.std(ddof=1), x2.std(ddof=1)
    v1, v2 = s1**2, s2**2
    ddl = n1 + n2 - 2
    s2p = ((n1-1)*v1 + (n2-1)*v2) / ddl
    t_calc = (m1 - m2) / np.sqrt(s2p * (1/n1 + 1/n2))
    if side == "bilateral":
        t_crit = t_dist.ppf(1 - alpha/2, ddl)
        p_t = 2 * t_dist.sf(abs(t_calc), ddl)
        reject = abs(t_calc) > t_crit
        zone = f"|t| = {_fmt(abs(t_calc))} {'>' if reject else '≤'} tα/2 = {_fmt(t_crit)}"
    elif side == "right":
        t_crit = t_dist.ppf(1 - alpha, ddl)
        p_t = t_dist.sf(t_calc, ddl)
        reject = t_calc > t_crit
        zone = f"t = {_fmt(t_calc)} {'>' if reject else '≤'} tα = {_fmt(t_crit)}"
    else:
        t_crit = t_dist.ppf(alpha, ddl)
        p_t = t_dist.cdf(t_calc, ddl)
        reject = t_calc < t_crit
        zone = f"t = {_fmt(t_calc)} {'<' if reject else '≥'} -tα = {_fmt(abs(t_crit))}"
    z_calc = (m1 - m2) / np.sqrt(v1/n1 + v2/n2)
    z_crit = norm.ppf(1 - alpha/2)
    p_z = 2 * norm.sf(abs(z_calc))
    results = {
        "Éch. 1 : n, x̄, s":   (f"n={n1}  x̄={_fmt(m1)}  s={_fmt(s1)}", ""),
        "Éch. 2 : n, x̄, s":   (f"n={n2}  x̄={_fmt(m2)}  s={_fmt(s2)}", ""),
        "s₁² / s₂²":           (f"{_fmt(v1)} / {_fmt(v2)}", ""),
        "Variance commune s²":  (_fmt(s2p), "((n₁-1)s₁²+(n₂-1)s₂²)/(n₁+n₂-2)"),
        "ddl":                  (_fmt(ddl,0), "n₁+n₂-2"),
        "α":                    (_fmt(alpha), ""),
        "t calculé":            (_fmt(t_calc), "(x̄₁-x̄₂)/√(s²(1/n₁+1/n₂))"),
        "t critique":           (_fmt(t_crit), f"Student ddl={ddl}"),
        "p-value (t)":          (_fmt(p_t), ""),
        "Z calculé":            (_fmt(z_calc), "(x̄₁-x̄₂)/√(s₁²/n₁+s₂²/n₂)"),
        "Z critique":           (_fmt(z_crit), "Normale bilatéral"),
        "p-value (Z)":          (_fmt(p_z), ""),
        "Différence x̄₁−x̄₂":  (_fmt(m1-m2), ""),
    }
    return results, _dec(reject, zone,
        "REJETER H₀ : les moyennes sont significativement différentes",
        "ACCEPTER H₀ : pas de différence significative")


def compare_two_freqs(k1, n1, k2, n2, alpha, side="bilateral"):
    f1, f2 = k1/n1, k2/n2
    p_hat = (k1+k2)/(n1+n2)
    q_hat = 1 - p_hat
    z_calc = (f1 - f2) / np.sqrt(p_hat*q_hat*(1/n1+1/n2))
    if side == "bilateral":
        z_crit = norm.ppf(1 - alpha/2)
        p_val = 2 * norm.sf(abs(z_calc))
        reject = abs(z_calc) > z_crit
        zone = f"|Z| = {_fmt(abs(z_calc))} {'>' if reject else '≤'} Zα/2 = {_fmt(z_crit)}"
    else:
        z_crit = norm.ppf(1 - alpha)
        p_val = norm.sf(z_calc)
        reject = z_calc > z_crit
        zone = f"Z = {_fmt(z_calc)} {'>' if reject else '≤'} Zα = {_fmt(z_crit)}"
    results = {
        "Groupe 1":             (f"k={k1}, n={n1}, f={_fmt(f1)}", ""),
        "Groupe 2":             (f"k={k2}, n={n2}, f={_fmt(f2)}", ""),
        "Fréquence commune p̂": (_fmt(p_hat), "(k₁+k₂)/(n₁+n₂)"),
        "q̂ = 1−p̂":            (_fmt(q_hat), ""),
        "α":                   (_fmt(alpha), ""),
        "Z calculé":           (_fmt(z_calc), "(f₁-f₂)/√(p̂q̂(1/n₁+1/n₂))"),
        "Z critique":          (_fmt(z_crit), "Loi normale"),
        "p-value":             (_fmt(p_val), ""),
        "Différence f₁−f₂":   (_fmt(f1-f2), ""),
    }
    return results, _dec(reject, zone,
        "REJETER H₀ : fréquences significativement différentes",
        "ACCEPTER H₀ : pas de différence significative")


def _dec(reject, zone, txt_no=None, txt_ok=None):
    if txt_no is None: txt_no = "REJETER H₀ : différence significative"
    if txt_ok is None: txt_ok = "ACCEPTER H₀ : pas de différence significative"
    return [
        ("no" if reject else "ok", txt_no if reject else txt_ok),
        ("info", f"Règle : {zone}"),
    ]
