"""Indices statistiques : Laspeyres, Paasche, Fisher."""
import numpy as np


def _fmt(x, d=4):
    try: return f"{round(float(x), 4):g}"
    except: return "—"


def compute_indices(p0, p1, q0, q1):
    p0, p1, q0, q1 = [np.array(x, dtype=float) for x in (p0, p1, q0, q1)]

    # Colonnes du tableau
    rows = []
    for i in range(len(p0)):
        rows.append({
            "N°":       str(i+1),
            "p₀":       _fmt(p0[i]),
            "p₁":       _fmt(p1[i]),
            "q₀":       _fmt(q0[i]),
            "q₁":       _fmt(q1[i]),
            "p₁·q₀":   _fmt(p1[i]*q0[i]),
            "p₀·q₀":   _fmt(p0[i]*q0[i]),
            "p₁·q₁":   _fmt(p1[i]*q1[i]),
            "p₀·q₁":   _fmt(p0[i]*q1[i]),
            "q₁·p₀":   _fmt(q1[i]*p0[i]),
            "q₀·p₀":   _fmt(q0[i]*p0[i]),
            "q₁·p₁":   _fmt(q1[i]*p1[i]),
            "q₀·p₁":   _fmt(q0[i]*p1[i]),
        })
    totals = {
        "N°": "TOTAL",
        "p₀": "", "p₁": "", "q₀": "", "q₁": "",
        "p₁·q₀": _fmt((p1*q0).sum()), "p₀·q₀": _fmt((p0*q0).sum()),
        "p₁·q₁": _fmt((p1*q1).sum()), "p₀·q₁": _fmt((p0*q1).sum()),
        "q₁·p₀": _fmt((q1*p0).sum()), "q₀·p₀": _fmt((q0*p0).sum()),
        "q₁·p₁": _fmt((q1*p1).sum()), "q₀·p₁": _fmt((q0*p1).sum()),
    }
    rows.append(totals)

    # Indices PRIX
    IL_p = (p1*q0).sum() / (p0*q0).sum() * 100  # Laspeyres prix
    IP_p = (p1*q1).sum() / (p0*q1).sum() * 100  # Paasche prix
    IF_p = np.sqrt(IL_p * IP_p)                  # Fisher prix

    # Indices QUANTITÉ
    IL_q = (q1*p0).sum() / (q0*p0).sum() * 100  # Laspeyres qté
    IP_q = (q1*p1).sum() / (q0*p1).sum() * 100  # Paasche qté
    IF_q = np.sqrt(IL_q * IP_q)                  # Fisher qté

    results = {
        "─── PRIX ───":                  ("", ""),
        "Indice Laspeyres prix IL":       (_fmt(IL_p), "Σ(p₁q₀)/Σ(p₀q₀) × 100"),
        "Indice Paasche prix IP":         (_fmt(IP_p), "Σ(p₁q₁)/Σ(p₀q₁) × 100"),
        "Indice Fisher prix IF":          (_fmt(IF_p), "√(IL × IP)"),
        "─── QUANTITÉS ───":             ("", ""),
        "Indice Laspeyres qté IL":        (_fmt(IL_q), "Σ(q₁p₀)/Σ(q₀p₀) × 100"),
        "Indice Paasche qté IP":          (_fmt(IP_q), "Σ(q₁p₁)/Σ(q₀p₁) × 100"),
        "Indice Fisher qté IF":           (_fmt(IF_q), "√(IL_q × IP_q)"),
        "─── VÉRIF. Fisher ───":         ("", ""),
        "IL_prix × IL_qté":              (_fmt(IL_p*IL_q/100), "= dépense totale (approx.)"),
        "IF_prix × IF_qté":              (_fmt(IF_p*IF_q/100), ""),
    }

    def interp(v, name):
        delta = v - 100
        sens = "hausse" if delta >= 0 else "baisse"
        return ("info", f"{name} = {_fmt(v)} → {abs(delta):.2f}% de {sens} par rapport à la période 0")

    concl = [
        interp(IL_p, "Laspeyres prix"),
        interp(IP_p, "Paasche prix"),
        interp(IF_p, "Fisher prix (optimal)"),
        interp(IL_q, "Laspeyres quantité"),
        interp(IP_q, "Paasche quantité"),
        interp(IF_q, "Fisher quantité (optimal)"),
    ]
    return rows, results, concl
