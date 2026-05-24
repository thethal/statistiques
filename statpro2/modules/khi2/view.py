"""Vue Khi-deux — tableau observé / théorique / contributions dans des onglets."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QMessageBox, QFrame, QSpinBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QSplitter, QTabWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from ui.components import ResultsPanel


def _make_table(rows: list[dict]) -> QTableWidget:
    """Construit un QTableWidget depuis une liste de dicts."""
    if not rows: return QTableWidget()
    cols = list(rows[0].keys())
    tw = QTableWidget(len(rows), len(cols))
    tw.setHorizontalHeaderLabels(cols)
    tw.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    tw.setAlternatingRowColors(True)
    tw.setEditTriggers(QTableWidget.NoEditTriggers)
    for i, row in enumerate(rows):
        for j, col in enumerate(cols):
            val = str(row.get(col, ""))
            it = QTableWidgetItem(val)
            it.setTextAlignment(Qt.AlignCenter)
            tw.setItem(i, j, it)
    return tw


class Khi2View(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.nrows = 4; self.ncols = 4
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16, 16, 16, 16); lay.setSpacing(10)
        t = QLabel("🔗 Test du Khi-deux d'indépendance (χ²)"); t.setObjectName("title"); lay.addWidget(t)

        # Formules
        fbox = QFrame(); fbox.setObjectName("section"); fl = QHBoxLayout(fbox)
        for lbl, eq in [("χ²","Σ[(nᵢⱼ−n̂ᵢⱼ)²/n̂ᵢⱼ]"),("n̂ᵢⱼ","nᵢ·×n·ⱼ/N"),("ddl","(r−1)(c−1)"),("Décision","d > D → Rejet H₀")]:
            lb = QLabel(f"<b>{lbl}</b><br><i>{eq}</i>"); lb.setObjectName("formula"); lb.setFixedWidth(230); fl.addWidget(lb)
        fl.addStretch(); lay.addWidget(fbox)

        # Dimensions + alpha
        hd = QHBoxLayout()
        hd.addWidget(QLabel("Lignes :"))
        self.rspin = QSpinBox(); self.rspin.setRange(2, 15); self.rspin.setValue(4); self.rspin.setFixedWidth(70)
        hd.addWidget(self.rspin)
        hd.addWidget(QLabel("  Colonnes :"))
        self.cspin = QSpinBox(); self.cspin.setRange(2, 15); self.cspin.setValue(4); self.cspin.setFixedWidth(70)
        hd.addWidget(self.cspin)
        btn_rb = QPushButton("Construire tableau"); btn_rb.setObjectName("sec"); btn_rb.clicked.connect(self._rebuild)
        hd.addWidget(btn_rb)
        hd.addSpacing(20)
        hd.addWidget(QLabel("α :"))
        self.alpha_le = QLineEdit("0.05"); self.alpha_le.setFixedWidth(70); hd.addWidget(self.alpha_le)
        hd.addStretch(); lay.addLayout(hd)

        splitter = QSplitter(Qt.Horizontal)

        # Gauche : tableau de saisie
        left = QWidget(); ll = QVBoxLayout(left); ll.setContentsMargins(0, 0, 0, 0)
        ll.addWidget(QLabel("<b>Tableau observé — saisissez les effectifs :</b>"))
        self.input_tbl = QTableWidget()
        self.input_tbl.setAlternatingRowColors(True)
        self.input_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        ll.addWidget(self.input_tbl)
        self._rebuild()

        btn = QPushButton("⟹  Effectuer le test χ²"); btn.setFixedWidth(220); btn.clicked.connect(self._calculate)
        ll.addWidget(btn)
        splitter.addWidget(left)

        # Droite : résultats + onglets tableaux calculés
        right = QWidget(); rl = QVBoxLayout(right); rl.setContentsMargins(0, 0, 0, 0)

        # Résultats synthèse
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); rl.addWidget(scroll)

        # Onglets tableaux calculés
        self.tabs = QTabWidget(); rl.addWidget(self.tabs, 1)
        splitter.addWidget(right)
        splitter.setSizes([600, 700])
        lay.addWidget(splitter, 1)

    def _rebuild(self):
        self.nrows = self.rspin.value(); self.ncols = self.cspin.value()
        self.input_tbl.setRowCount(self.nrows); self.input_tbl.setColumnCount(self.ncols)
        self.input_tbl.setHorizontalHeaderLabels([f"C{j+1}" for j in range(self.ncols)])
        self.input_tbl.setVerticalHeaderLabels([f"L{i+1}" for i in range(self.nrows)])

    def _get_obs(self) -> list[list]:
        obs = []
        for i in range(self.nrows):
            row = []
            for j in range(self.ncols):
                it = self.input_tbl.item(i, j)
                try: row.append(float(it.text()) if it and it.text().strip() else 0.0)
                except: row.append(0.0)
            obs.append(row)
        return obs

    def _calculate(self):
        from modules.khi2.calculator import compute_khi2
        obs = self._get_obs()
        # Vérification : au moins une valeur non nulle
        import numpy as np
        if np.array(obs).sum() == 0:
            QMessageBox.warning(self, "Données", "Remplissez le tableau observé."); return
        try:
            alpha = float(self.alpha_le.text().replace(",", "."))
            obs_rows, exp_rows, contrib_rows, results, concl = compute_khi2(obs, alpha)
            self.results.show_results(results, concl)

            # Mettre à jour les onglets de tableaux
            while self.tabs.count(): self.tabs.removeTab(0)
            self.tabs.addTab(_make_table(obs_rows),    "📋 Tableau observé")
            self.tabs.addTab(_make_table(exp_rows),    "📊 Tableau théorique (n̂ᵢⱼ)")
            self.tabs.addTab(_make_table(contrib_rows), "🔢 Contributions (χ²ᵢⱼ)")

        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))
