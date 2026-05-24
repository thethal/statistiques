"""
ANOVA à un facteur — utilise statsmodels (identique au notebook cours).
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm
from scipy.stats.distributions import f as f_dist


def _fmt(x, d=4):
    if x is None: return "—"
    try: return f"{round(float(x), d):g}"
    except: return str(x)


def compute_anova1(groups: list[list], group_names: list[str] = None, alpha: float = 0.05):
    """
    groups       : liste de listes de valeurs (jusqu'à 10 groupes)
    group_names  : noms des groupes (optionnel)
    Retourne (group_stats, anova_table_rows, results, conclusions)
    """
    groups = [np.array(g, dtype=float) for g in groups if len(g) > 0]
    r = len(groups)
    if group_names is None or len(group_names) != r:
        group_names = [f"Groupe {i+1}" for i in range(r)]

    # ── Statistiques par groupe ──────────────────────────────────────────────
    group_stats = []
    for i, g in enumerate(groups):
        group_stats.append({
            "Groupe":      group_names[i],
            "n":           _fmt(len(g), 0),
            "Somme":       _fmt(g.sum()),
            "Moyenne":     _fmt(g.mean()),
            "Variance s²": _fmt(g.var(ddof=1)),
            "Écart-type s":_fmt(g.std(ddof=1)),
            "Min":         _fmt(g.min()),
            "Max":         _fmt(g.max()),
        })

    # ── ANOVA via statsmodels ────────────────────────────────────────────────
    all_vals = np.concatenate(groups)
    labels   = np.concatenate([np.full(len(g), gn) for g, gn in zip(groups, group_names)])
    df_data  = pd.DataFrame({"value": all_vals, "variable": labels})

    fit = smf.ols("value ~ variable", data=df_data).fit()
    avr = sm.stats.anova_lm(fit)

    fo    = float(avr["F"].iloc[0])
    ddl_a = int(avr["df"].iloc[0])
    ddl_w = int(avr["df"].iloc[1])
    p_val = float(avr["PR(>F)"].iloc[0])
    ss_a  = float(avr["sum_sq"].iloc[0])
    ss_w  = float(avr["sum_sq"].iloc[1])
    ss_t  = ss_a + ss_w
    ms_a  = ss_a / ddl_a
    ms_w  = ss_w / ddl_w

    # Valeur critique
    Fc = f_dist.ppf(1 - alpha, ddl_a, ddl_w)
    reject = fo > Fc

    N = len(all_vals)
    grand_mean = all_vals.mean()

    anova_rows = [
        {"Source": "Entre groupes (A)", "SS": _fmt(ss_a), "ddl": _fmt(ddl_a,0),
         "MS": _fmt(ms_a), "F₀": _fmt(fo), "Fc": _fmt(Fc), "p-value": _fmt(p_val,6)},
        {"Source": "Intra groupes (W)", "SS": _fmt(ss_w), "ddl": _fmt(ddl_w,0),
         "MS": _fmt(ms_w), "F₀": "", "Fc": "", "p-value": ""},
        {"Source": "Total (T)",         "SS": _fmt(ss_t), "ddl": _fmt(N-1,0),
         "MS": "", "F₀": "", "Fc": "", "p-value": ""},
    ]

    results = {
        "Groupes r":          (_fmt(r, 0), ""),
        "Effectif total N":   (_fmt(N, 0), ""),
        "Moyenne générale":   (_fmt(grand_mean), ""),
        "SS inter-groupes":   (_fmt(ss_a), "Σ nᵢ(x̄ᵢ−x̄)²"),
        "SS intra-groupes":   (_fmt(ss_w), "Σ Σ(xᵢⱼ−x̄ᵢ)²"),
        "SS totale":          (_fmt(ss_t), "SS_A + SS_W"),
        "MS inter":           (_fmt(ms_a), "SS_A/(r−1)"),
        "MS intra":           (_fmt(ms_w), "SS_W/(N−r)"),
        "F₀ calculé":         (_fmt(fo),   "MS_A / MS_W"),
        "Fc critique":        (_fmt(Fc),   f"F(α={alpha}, {ddl_a}, {ddl_w})"),
        "p-value":            (_fmt(p_val,6), ""),
        "ddl (A, W)":         (f"{ddl_a}, {ddl_w}", ""),
    }

    concl = [
        ("no" if reject else "ok",
         "REJETER H₀ : au moins une moyenne est différente" if reject
         else "ACCEPTER H₀ : toutes les moyennes sont égales"),
        ("info", f"F₀ = {_fmt(fo)} {'>' if reject else '≤'} Fc = {_fmt(Fc)}"),
        ("info", f"p-value = {_fmt(p_val, 6)}  |  α = {_fmt(alpha)}"),
        ("info", f"Règle : F₀ {'>' if reject else '≤'} Fc → {'Rejet' if reject else 'Acceptation'} de H₀"),
    ]

    return group_stats, anova_rows, results, concl
