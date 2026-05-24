"""Vue statistiques descriptives — toutes colonnes + résultats + formules intégrées."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QMessageBox, QSplitter, QFrame
)
from PySide6.QtCore import Qt
from ui.components import DataTable, ResultsPanel

COLS_DISCRETE = [
    {"name":"xi",          "tip":"Valeur observée",               },
    {"name":"ni",          "tip":"Effectif associé à xᵢ",         },
    {"name":"FACA (Ni)",   "tip":"Effectif cumulé (calculé)",      },
    {"name":"ni·xi",       "tip":"Calculé : nᵢ × xᵢ",            },
    {"name":"ni·xi²",      "tip":"Calculé : nᵢ × xᵢ²",           },
    {"name":"ni/xi",       "tip":"Calculé : nᵢ / xᵢ",            },
    {"name":"ni·ln(xi)",   "tip":"Calculé : nᵢ × ln(xᵢ)",        },
    {"name":"ni|xi−x̄|",   "tip":"Calculé après calcul de x̄",    },
    {"name":"ni(xi−x̄)²",  "tip":"Calculé après calcul de x̄",    },
]

COLS_CONTINUOUS = [
    {"name":"Borne inf",   "tip":"Borne inférieure de la classe"   },
    {"name":"Borne sup",   "tip":"Borne supérieure de la classe"   },
    {"name":"xi (milieu)", "tip":"Centre de classe (a+b)/2"        },
    {"name":"Amplitude",   "tip":"Calculé : b − a"                 },
    {"name":"ni",          "tip":"Effectif de la classe"           },
    {"name":"FACA (Ni)",   "tip":"Effectif cumulé (calculé)"       },
    {"name":"ni·xi",       "tip":"Calculé"                         },
    {"name":"ni·xi²",      "tip":"Calculé"                         },
    {"name":"ni/xi",       "tip":"Calculé"                         },
    {"name":"ni·ln(xi)",   "tip":"Calculé"                         },
    {"name":"ni|xi−x̄|",   "tip":"Calculé"                        },
    {"name":"ni(xi−x̄)²",  "tip":"Calculé"                        },
]

COMPUTED_D = {"FACA (Ni)","ni·xi","ni·xi²","ni/xi","ni·ln(xi)","ni|xi−x̄|","ni(xi−x̄)²"}
COMPUTED_C = COMPUTED_D | {"xi (milieu)", "Amplitude"}

FORMULAS = {
    "Moyenne arithmétique": "x̄ = Σ(nᵢ·xᵢ) / N",
    "Moyenne géométrique":  "G = exp(Σnᵢ·ln(xᵢ) / N)",
    "Moyenne harmonique":   "H = N / Σ(nᵢ/xᵢ)",
    "Moyenne quadratique":  "Q = √(Σnᵢ·xᵢ² / N)",
    "Variance":             "σ² = Σnᵢ(xᵢ−x̄)² / N",
    "Médiane (continu)":    "Me = aₘ + ((N/2 − Nₘ₋₁) / nₘ) × hₘ",
    "Coef. Pearson":        "(x̄ − Mo) / σ",
    "Coef. Yule":           "(Q3 + Q1 − 2·Me) / (Q3 − Q1)",
    "Kurtosis (excès)":     "μ₄/σ⁴ − 3",
}


class DescriptiveView(QWidget):
    def __init__(self, mode="discrete", parent=None):
        super().__init__(parent)
        self.mode = mode
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)

        # Titre + formules rapides
        hdr = QHBoxLayout()
        title = QLabel(f"📊 Statistiques descriptives — {'Série discrète' if self.mode=='discrete' else 'Série continue'}")
        title.setObjectName("title"); hdr.addWidget(title); hdr.addStretch()
        lay.addLayout(hdr)

        # Formules synthétiques
        fbox = QFrame(); fbox.setObjectName("section")
        flay = QHBoxLayout(fbox); flay.setSpacing(12)
        for label, formula in list(FORMULAS.items())[:4]:
            fl = QLabel(f"<b>{label}</b><br><i>{formula}</i>")
            fl.setObjectName("formula"); fl.setWordWrap(True); fl.setFixedWidth(210)
            flay.addWidget(fl)
        flay.addStretch(); lay.addWidget(fbox)

        # Splitter : tableau | résultats
        splitter = QSplitter(Qt.Horizontal)

        # ─ Côté gauche : tableau
        left = QWidget()
        ll = QVBoxLayout(left); ll.setContentsMargins(0,0,0,0); ll.setSpacing(6)
        cols = COLS_DISCRETE if self.mode == "discrete" else COLS_CONTINUOUS
        comp = COMPUTED_D if self.mode == "discrete" else COMPUTED_C
        self.table = DataTable(cols, default_rows=5, computed_cols=list(comp))
        ll.addWidget(self.table)

        btn_row = QHBoxLayout()
        btn_calc = QPushButton("⟹  Calculer tout"); btn_calc.clicked.connect(self._calculate)
        btn_exp  = QPushButton("📥 Export CSV"); btn_exp.setObjectName("sec"); btn_exp.clicked.connect(self._export)
        btn_row.addWidget(btn_calc); btn_row.addWidget(btn_exp); btn_row.addStretch()
        ll.addLayout(btn_row)

        # ─ Côté droit : résultats
        right = QWidget(); rl = QVBoxLayout(right); rl.setContentsMargins(0,0,0,0)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); rl.addWidget(scroll)

        splitter.addWidget(left); splitter.addWidget(right)
        splitter.setSizes([680, 520]); lay.addWidget(splitter, 1)

    def _get_xi_ni(self):
        if self.mode == "discrete":
            xi = [v for v in self.table.get_column("xi") if v is not None]
            ni = [v for v in self.table.get_column("ni") if v is not None]
            return xi, ni, None, None
        else:
            rows = self.table.get_all()
            rows = [r for r in rows if r.get("Borne inf") is not None and r.get("ni") is not None]
            if not rows: return [], [], None, None
            bi = [r["Borne inf"] for r in rows]
            bs = [r["Borne sup"] for r in rows]
            xi = [(a+b)/2 for a,b in zip(bi, bs)]
            ni = [r["ni"] for r in rows]
            return xi, ni, bi, bs

    def _calculate(self):
        from modules.descriptive.calculator import compute
        xi, ni, bi, bs = self._get_xi_ni()
        if len(xi) < 2 or len(xi) != len(ni):
            QMessageBox.warning(self, "Données", "Entrez au moins 2 lignes complètes (xi et ni)."); return
        if any(x <= 0 for x in xi):
            QMessageBox.warning(self, "Données", "Les valeurs xi doivent être strictement positives (ln, division)."); return
        try:
            rows, results, concl = compute(xi, ni, self.mode, bi, bs)
            # Remplir tableau (colonnes calculées)
            computed_data = []
            for r in rows[:-1]:  # exclure la ligne TOTAL
                d = {k: v for k,v in r.items() if k != "xi" and k != "ni"}
                computed_data.append(d)

            # Pour continu, remplir aussi milieu et amplitude
            if self.mode == "continuous":
                for i, row in enumerate(rows[:-1]):
                    a, b = bi[i], bs[i]
                    computed_data[i]["xi (milieu)"] = f"{(a+b)/2:.4g}"
                    computed_data[i]["Amplitude"]   = f"{b-a:.4g}"

            self.table.fill_computed(computed_data)
            self.results.show_results(results, concl)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))

    def _export(self):
        from PySide6.QtWidgets import QFileDialog
        import csv
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "stats_descriptives.csv", "CSV (*.csv)")
        if not path: return
        rows = self.table.get_all()
        if not rows: return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
