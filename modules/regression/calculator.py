"""Régression linéaire simple, multiple, polynomiale."""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import PolynomialFeatures


def _fmt(x, d=4):
    if x is None: return "—"
    try: return f"{round(float(x), d):g}"
    except: return str(x)


def compute_linear(x_vals, y_vals):
    x = np.array(x_vals, dtype=float)
    y = np.array(y_vals, dtype=float)
    n = len(x)
    xm, ym = x.mean(), y.mean()
    x2 = x**2; y2 = y**2; xy = x * y
    var_x = x2.mean() - xm**2
    var_y = y2.mean() - ym**2
    cov = xy.mean() - xm*ym
    a = cov / var_x
    b = ym - a * xm
    y_hat = a*x + b
    resid = y - y_hat
    resid2 = resid**2
    dev_y2 = (y - ym)**2
    dev_yhat2 = (y_hat - ym)**2
    r = cov / np.sqrt(var_x * var_y) if var_x * var_y > 0 else 0
    r2 = dev_yhat2.sum() / dev_y2.sum() if dev_y2.sum() > 0 else 0
    rmse = np.sqrt(resid2.mean())
    sig_x = np.sqrt(var_x); sig_y = np.sqrt(var_y)

    rows = []
    for i in range(n):
        rows.append({
            "X": _fmt(x[i]), "Y": _fmt(y[i]),
            "X²": _fmt(x2[i]), "Y²": _fmt(y2[i]), "X·Y": _fmt(xy[i]),
            "Ŷ (prédit)": _fmt(y_hat[i]),
            "Résidu (Y−Ŷ)": _fmt(resid[i]),
            "(Y−Ŷ)²": _fmt(resid2[i]),
            "(Y−Ȳ)²": _fmt(dev_y2[i]),
            "(Ŷ−Ȳ)²": _fmt(dev_yhat2[i]),
        })
    rows.append({"X": _fmt(x.sum()), "Y": _fmt(y.sum()),
                  "X²": _fmt(x2.sum()), "Y²": _fmt(y2.sum()), "X·Y": _fmt(xy.sum()),
                  "Ŷ (prédit)": "", "Résidu (Y−Ŷ)": _fmt(resid.sum()),
                  "(Y−Ŷ)²": _fmt(resid2.sum()), "(Y−Ȳ)²": _fmt(dev_y2.sum()),
                  "(Ŷ−Ȳ)²": _fmt(dev_yhat2.sum())})

    sign = "+" if b >= 0 else "−"
    eq = f"Ŷ = {_fmt(a)}·X {sign} {_fmt(abs(b))}"
    ar = abs(r)
    corr = ("très forte" if ar>=0.9 else "forte" if ar>=0.7 else
            "modérée" if ar>=0.5 else "faible" if ar>=0.3 else "très faible")
    sens = "positive" if r >= 0 else "négative"

    results = {
        "Équation":             (eq, "Ŷ = a·X + b"),
        "n":                    (_fmt(n,0), ""),
        "X̄ / Ȳ":               (f"{_fmt(xm)} / {_fmt(ym)}", "Moyennes"),
        "Var(X) / Var(Y)":      (f"{_fmt(var_x)} / {_fmt(var_y)}", ""),
        "Cov(X,Y)":             (_fmt(cov), "Σxy/n − X̄·Ȳ"),
        "σ(X) / σ(Y)":          (f"{_fmt(sig_x)} / {_fmt(sig_y)}", ""),
        "Pente a":              (_fmt(a), "Cov(X,Y)/Var(X)"),
        "Ordonnée b":           (_fmt(b), "Ȳ − a·X̄"),
        "r (corrélation)":      (_fmt(r), "Cov/(σX·σY)"),
        "R²":                   (_fmt(r2), "Σ(Ŷ−Ȳ)²/Σ(Y−Ȳ)²"),
        "RMSE":                 (_fmt(rmse), "√(Σresid²/n)"),
        "SS Résiduelle":        (_fmt(resid2.sum()), "Σ(Y−Ŷ)²"),
        "SS Totale":            (_fmt(dev_y2.sum()), "Σ(Y−Ȳ)²"),
        "SS Régression":        (_fmt(dev_yhat2.sum()), "Σ(Ŷ−Ȳ)²"),
    }
    concl = [
        ("info", f"Équation : {eq}"),
        ("info", f"r = {_fmt(r)} → liaison {sens} {corr}"),
        ("info", f"R² = {_fmt(r2)} → {_fmt(r2*100)}% de la variance de Y expliquée"),
        ("ok" if r2>=0.7 else "no", f"Qualité : {'bon ajustement (R²≥0.70)' if r2>=0.7 else 'ajustement faible (R²<0.70)'}"),
        ("info", f"RMSE = {_fmt(rmse)}"),
    ]
    return rows, results, concl, a, b


def compute_multiple(X_cols, y_vals, col_names=None):
    y = np.array(y_vals, dtype=float)
    n = len(y); p = len(X_cols)
    if col_names is None: col_names = [f"X{i+1}" for i in range(p)]
    X_mat = np.column_stack([np.ones(n)] + [np.array(c, dtype=float) for c in X_cols])
    coeffs = np.linalg.lstsq(X_mat, y, rcond=None)[0]
    y_hat = X_mat @ coeffs
    resid = y - y_hat
    ym = y.mean()
    ss_res = (resid**2).sum(); ss_tot = ((y-ym)**2).sum(); ss_reg = ((y_hat-ym)**2).sum()
    r2 = 1 - ss_res/ss_tot if ss_tot else 0
    r2_adj = 1 - (1-r2)*(n-1)/(n-p-1) if n > p+1 else r2
    rmse = np.sqrt(ss_res/n)

    rows = []
    for i in range(n):
        row = {cn: _fmt(X_cols[ci][i]) for ci, cn in enumerate(col_names)}
        row["Y"] = _fmt(y[i]); row["Ŷ"] = _fmt(y_hat[i])
        row["Résidu"] = _fmt(resid[i]); row["Résidu²"] = _fmt(resid[i]**2)
        rows.append(row)

    terms = [_fmt(coeffs[0])]
    for i, cn in enumerate(col_names):
        s = "+" if coeffs[i+1] >= 0 else "−"
        terms.append(f" {s} {_fmt(abs(coeffs[i+1]))}·{cn}")
    eq = "Ŷ = " + "".join(terms)

    results = {"Équation": (eq, "")}
    results["b₀ (constante)"] = (_fmt(coeffs[0]), "ordonnée à l'origine")
    for i, cn in enumerate(col_names):
        results[f"b{i+1} ({cn})"] = (_fmt(coeffs[i+1]), f"coefficient de {cn}")
    results.update({
        "n / p": (f"{_fmt(n,0)} / {_fmt(p,0)}", "observations / prédicteurs"),
        "R²":          (_fmt(r2), "part de variance expliquée"),
        "R² ajusté":   (_fmt(r2_adj), "1−(1−R²)(n−1)/(n−p−1)"),
        "RMSE":        (_fmt(rmse), "√(SS_rés/n)"),
        "SS Résiduelle":(_fmt(ss_res), "Σ(Y−Ŷ)²"),
        "SS Totale":   (_fmt(ss_tot), "Σ(Y−Ȳ)²"),
        "SS Régression":(_fmt(ss_reg), "Σ(Ŷ−Ȳ)²"),
    })
    concl = [
        ("info", f"Équation : {eq}"),
        ("info", f"R² = {_fmt(r2)} → {_fmt(r2*100)}% variance expliquée"),
        ("info", f"R² ajusté = {_fmt(r2_adj)}"),
        ("ok" if r2>=0.7 else "no", f"{'Bon ajustement' if r2>=0.7 else 'Ajustement faible'} (seuil R²=0.70)"),
    ]
    return rows, results, concl, coeffs


def compute_polynomial(x_vals, y_vals, degree=2):
    x = np.array(x_vals, dtype=float).reshape(-1,1)
    y = np.array(y_vals, dtype=float)
    n = len(y)

    poly = PolynomialFeatures(degree=degree)
    X_poly = poly.fit_transform(x)
    model = LinearRegression()
    model.fit(X_poly, y)
    y_hat = model.predict(X_poly)
    resid = y - y_hat
    r2 = r2_score(y, y_hat)
    rmse = np.sqrt(mean_squared_error(y, y_hat))
    coeffs = model.coef_
    intercept = model.intercept_

    rows = []
    for i in range(n):
        row = {"X": _fmt(x[i,0]), "Y": _fmt(y[i])}
        for d in range(1, degree+1):
            row[f"X^{d}"] = _fmt(x[i,0]**d)
        row["Ŷ"] = _fmt(y_hat[i])
        row["Résidu"] = _fmt(resid[i])
        row["Résidu²"] = _fmt(resid[i]**2)
        rows.append(row)

    # Équation
    terms = [_fmt(intercept)]
    for d in range(1, degree+1):
        c = coeffs[d] if d < len(coeffs) else 0
        s = "+" if c >= 0 else "−"
        terms.append(f" {s} {_fmt(abs(c))}·X^{d}" if d > 1 else f" {s} {_fmt(abs(c))}·X")
    eq = "Ŷ = " + "".join(terms)

    results = {
        "Équation":     (eq, f"Polynôme degré {degree}"),
        "n":            (_fmt(n,0), ""),
        "Degré":        (_fmt(degree,0), ""),
        "b₀ (cst)":     (_fmt(intercept), ""),
    }
    for d in range(1, degree+1):
        c = coeffs[d] if d < len(coeffs) else 0
        results[f"b{d} (X^{d})"] = (_fmt(c), "")
    results.update({
        "R²":    (_fmt(r2), ""),
        "RMSE":  (_fmt(rmse), ""),
    })
    concl = [
        ("info", f"Équation : {eq}"),
        ("info", f"R² = {_fmt(r2)} → {_fmt(r2*100)}% variance expliquée"),
        ("ok" if r2>=0.8 else "no", f"{'Bon ajustement' if r2>=0.8 else 'Ajustement insuffisant'} (R²≥0.80)"),
    ]
    return rows, results, concl, model, poly
