"""Vue régression — simple, multiple (n variables), polynomiale + prédiction."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QMessageBox, QSplitter, QSpinBox, QFrame,
    QLineEdit, QTabWidget, QFormLayout, QComboBox
)
from PySide6.QtCore import Qt
from ui.components import DataTable, ResultsPanel

COMPUTED_LINEAR = {"X²","Y²","X·Y","Ŷ (prédit)","Résidu (Y−Ŷ)","(Y−Ŷ)²","(Y−Ȳ)²","(Ŷ−Ȳ)²"}
COMPUTED_POLY   = {"Ŷ", "Résidu", "Résidu²"}

FORMULAS = [
    ("a = Cov(X,Y)/Var(X)", "Pente"),
    ("b = Ȳ − a·X̄", "Ordonnée"),
    ("r = Cov/(σX·σY)", "Corrélation"),
    ("R² = Σ(Ŷ−Ȳ)²/Σ(Y−Ȳ)²", "Détermination"),
]


class RegressionView(QWidget):
    def __init__(self, mode="linear", parent=None):
        super().__init__(parent)
        self.mode = mode
        self.n_x = 2
        self._model = None  # Pour prédictions
        self._poly = None
        self._a = self._b = None
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)
        titles = {"linear": "Régression linéaire simple",
                  "multiple": "Régression multiple",
                  "poly": "Régression polynomiale"}
        t = QLabel(f"📈 {titles[self.mode]}"); t.setObjectName("title"); lay.addWidget(t)

        # Formules rapides
        fbox = QFrame(); fbox.setObjectName("section"); fl = QHBoxLayout(fbox); fl.setSpacing(12)
        for eq, lbl in FORMULAS:
            lb = QLabel(f"<b>{lbl}</b><br><i>{eq}</i>"); lb.setObjectName("formula"); lb.setFixedWidth(200); fl.addWidget(lb)
        fl.addStretch(); lay.addWidget(fbox)

        # Options spéciales
        if self.mode == "multiple":
            hx = QHBoxLayout(); hx.addWidget(QLabel("Nombre de variables X :"))
            self.nx_spin = QSpinBox(); self.nx_spin.setRange(2,10); self.nx_spin.setValue(2); self.nx_spin.setFixedWidth(70)
            btn_rb = QPushButton("Reconstruire"); btn_rb.setObjectName("sec"); btn_rb.clicked.connect(self._rebuild)
            hx.addWidget(self.nx_spin); hx.addWidget(btn_rb); hx.addStretch(); lay.addLayout(hx)

        if self.mode == "poly":
            hx = QHBoxLayout(); hx.addWidget(QLabel("Degré du polynôme :"))
            self.deg_spin = QSpinBox(); self.deg_spin.setRange(2,8); self.deg_spin.setValue(2); self.deg_spin.setFixedWidth(70)
            btn_rb = QPushButton("Reconstruire"); btn_rb.setObjectName("sec"); btn_rb.clicked.connect(self._rebuild)
            hx.addWidget(self.deg_spin); hx.addWidget(btn_rb); hx.addStretch(); lay.addLayout(hx)

        splitter = QSplitter(Qt.Horizontal)
        left = QWidget(); ll = QVBoxLayout(left); ll.setContentsMargins(0,0,0,0); ll.setSpacing(6)
        self.tc = QWidget(); self.tcl = QVBoxLayout(self.tc); self.tcl.setContentsMargins(0,0,0,0)
        self._rebuild()
        ll.addWidget(self.tc)

        btn_row = QHBoxLayout()
        btn_calc = QPushButton("⟹  Calculer"); btn_calc.clicked.connect(self._calculate); btn_row.addWidget(btn_calc)
        btn_row.addStretch(); ll.addLayout(btn_row)

        # Prédiction
        pred_box = QFrame(); pred_box.setObjectName("section"); pbl = QHBoxLayout(pred_box)
        pbl.addWidget(QLabel("Prédire pour "))
        self.pred_inputs = {}
        if self.mode == "linear":
            le = QLineEdit(); le.setFixedWidth(80); le.setPlaceholderText("X")
            self.pred_inputs["X"] = le; pbl.addWidget(QLabel("X =")); pbl.addWidget(le)
        elif self.mode == "poly":
            le = QLineEdit(); le.setFixedWidth(80); le.setPlaceholderText("X")
            self.pred_inputs["X"] = le; pbl.addWidget(QLabel("X =")); pbl.addWidget(le)
        self.pred_lbl = QLabel(""); self.pred_lbl.setStyleSheet("color:#50d080; font-weight:bold; font-size:14px;")
        btn_pred = QPushButton("→ Ŷ"); btn_pred.setFixedWidth(70); btn_pred.clicked.connect(self._predict)
        pbl.addWidget(btn_pred); pbl.addWidget(self.pred_lbl); pbl.addStretch()
        ll.addWidget(pred_box)

        right = QWidget(); rl = QVBoxLayout(right); rl.setContentsMargins(0,0,0,0)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); rl.addWidget(scroll)
        splitter.addWidget(left); splitter.addWidget(right); splitter.setSizes([700, 500])
        lay.addWidget(splitter, 1)

    def _rebuild(self):
        while self.tcl.count():
            it = self.tcl.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        if self.mode == "linear":
            cols = [{"name":"X","tip":"Variable explicative"},{"name":"Y","tip":"Variable à expliquer"},
                    {"name":"X²","tip":"Calculé"},{"name":"Y²","tip":"Calculé"},{"name":"X·Y","tip":"Calculé"},
                    {"name":"Ŷ (prédit)","tip":"Calculé"},{"name":"Résidu (Y−Ŷ)","tip":"Calculé"},
                    {"name":"(Y−Ŷ)²","tip":"Calculé"},{"name":"(Y−Ȳ)²","tip":"Calculé"},{"name":"(Ŷ−Ȳ)²","tip":"Calculé"}]
            self.table = DataTable(cols, default_rows=5, computed_cols=list(COMPUTED_LINEAR))
        elif self.mode == "multiple":
            self.n_x = self.nx_spin.value()
            cols = [{"name":f"X{i+1}","tip":f"Variable {i+1}"} for i in range(self.n_x)]
            cols += [{"name":"Y","tip":"Variable à expliquer"},
                     {"name":"Ŷ","tip":"Calculé"},{"name":"Résidu","tip":"Calculé"},{"name":"Résidu²","tip":"Calculé"}]
            self.table = DataTable(cols, default_rows=5, computed_cols={"Ŷ","Résidu","Résidu²"})
        else:  # poly
            deg = self.deg_spin.value()
            cols = [{"name":"X","tip":"Variable"},{"name":"Y","tip":"Variable à expliquer"}]
            for d in range(1, deg+1): cols.append({"name":f"X^{d}","tip":f"Calculé"})
            cols += [{"name":"Ŷ","tip":"Calculé"},{"name":"Résidu","tip":"Calculé"},{"name":"Résidu²","tip":"Calculé"}]
            comp = {f"X^{d}" for d in range(1,deg+1)} | {"Ŷ","Résidu","Résidu²"}
            self.table = DataTable(cols, default_rows=5, computed_cols=list(comp))
        self.tcl.addWidget(self.table)

    def _calculate(self):
        from modules.regression.calculator import compute_linear, compute_multiple, compute_polynomial
        try:
            if self.mode == "linear":
                x = [v for v in self.table.get_column("X") if v is not None]
                y = [v for v in self.table.get_column("Y") if v is not None]
                if len(x) < 2 or len(x) != len(y):
                    QMessageBox.warning(self,"Données","Minimum 2 paires (X,Y)."); return
                rows, results, concl, a, b = compute_linear(x, y)
                self._a, self._b = a, b
                self.table.fill_computed(rows[:-1])
            elif self.mode == "multiple":
                col_names = [f"X{i+1}" for i in range(self.n_x)]
                X_cols = [[v for v in self.table.get_column(cn) if v is not None] for cn in col_names]
                y = [v for v in self.table.get_column("Y") if v is not None]
                n = min(len(y), *[len(c) for c in X_cols])
                if n < self.n_x + 2:
                    QMessageBox.warning(self,"Données",f"Minimum {self.n_x+2} obs."); return
                rows, results, concl, coeffs = compute_multiple([c[:n] for c in X_cols], y[:n], col_names)
                self._coeffs = coeffs
                self.table.fill_computed(rows)
            else:  # poly
                x = [v for v in self.table.get_column("X") if v is not None]
                y = [v for v in self.table.get_column("Y") if v is not None]
                if len(x) < 2: QMessageBox.warning(self,"Données","Minimum 2 points."); return
                deg = self.deg_spin.value()
                rows, results, concl, model, poly = compute_polynomial(x, y, deg)
                self._model, self._poly = model, poly
                self.table.fill_computed(rows)
            self.results.show_results(results, concl)
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))

    def _predict(self):
        try:
            import numpy as np
            if self.mode == "linear" and self._a is not None:
                xv = float(self.pred_inputs["X"].text())
                yp = self._a * xv + self._b
                self.pred_lbl.setText(f"Ŷ = {round(yp, 4)}")
            elif self.mode == "poly" and self._model is not None:
                xv = float(self.pred_inputs["X"].text())
                xp = self._poly.transform([[xv]])
                yp = self._model.predict(xp)[0]
                self.pred_lbl.setText(f"Ŷ = {round(yp, 4)}")
            else:
                self.pred_lbl.setText("Calculez d'abord !")
        except Exception as e:
            self.pred_lbl.setText(f"Erreur : {e}")
