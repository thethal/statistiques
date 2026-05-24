"""Vue ANOVA à un facteur — jusqu'à 10 groupes, tableaux complets."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QMessageBox, QFrame, QSpinBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QSplitter, QTabWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from ui.components import DataTable, ResultsPanel


def _make_table(rows: list[dict], highlight_last=False) -> QTableWidget:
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
            it = QTableWidgetItem(val); it.setTextAlignment(Qt.AlignCenter)
            if highlight_last and i == 0:
                it.setForeground(QColor("#4c9be8"))
            tw.setItem(i, j, it)
    return tw


class AnovaView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.n_groups = 3
        self.group_tables = []
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16, 16, 16, 16); lay.setSpacing(10)
        t = QLabel("📐 ANOVA à un facteur — Analyse de variance"); t.setObjectName("title"); lay.addWidget(t)

        # Formules
        fbox = QFrame(); fbox.setObjectName("section"); fl = QHBoxLayout(fbox); fl.setSpacing(12)
        for lbl, eq in [("F₀", "MS_A/MS_W"), ("SS_A", "Σnᵢ(x̄ᵢ−x̄)²"),
                         ("SS_W", "ΣΣ(xᵢⱼ−x̄ᵢ)²"), ("Décision", "F₀ > Fc → Rejet H₀")]:
            lb = QLabel(f"<b>{lbl}</b><br><i>{eq}</i>"); lb.setObjectName("formula"); lb.setFixedWidth(210); fl.addWidget(lb)
        fl.addStretch(); lay.addWidget(fbox)

        # Contrôles
        hg = QHBoxLayout()
        hg.addWidget(QLabel("Nombre de groupes :"))
        self.gspin = QSpinBox(); self.gspin.setRange(2, 10); self.gspin.setValue(3); self.gspin.setFixedWidth(70)
        hg.addWidget(self.gspin)
        btn_rb = QPushButton("Reconstruire"); btn_rb.setObjectName("sec"); btn_rb.clicked.connect(self._rebuild)
        hg.addWidget(btn_rb)
        hg.addSpacing(20)
        hg.addWidget(QLabel("α :"))
        self.alpha_le = QLineEdit("0.05"); self.alpha_le.setFixedWidth(70)
        hg.addWidget(self.alpha_le); hg.addStretch()
        lay.addLayout(hg)

        splitter = QSplitter(Qt.Horizontal)

        # Gauche : tableaux de saisie par groupe
        left = QWidget(); self.ll = QVBoxLayout(left); self.ll.setContentsMargins(0, 0, 0, 0)
        self._rebuild()
        btn = QPushButton("⟹  Calculer ANOVA"); btn.setFixedWidth(200); btn.clicked.connect(self._calculate)
        self.ll.addWidget(btn)
        splitter.addWidget(left)

        # Droite : résultats
        right = QWidget(); rl = QVBoxLayout(right); rl.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); rl.addWidget(scroll)
        self.tabs = QTabWidget(); rl.addWidget(self.tabs, 1)
        splitter.addWidget(right)
        splitter.setSizes([600, 700])
        lay.addWidget(splitter, 1)

    def _rebuild(self):
        # Vider sauf le bouton (dernier widget)
        while self.ll.count() > 0:
            it = self.ll.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        self.group_tables = []
        self.n_groups = self.gspin.value()
        groups_row = QHBoxLayout()
        for i in range(self.n_groups):
            w = QWidget(); wl = QVBoxLayout(w); wl.setContentsMargins(0, 0, 0, 0)
            wl.addWidget(QLabel(f"<b>Groupe {i+1}</b>"))
            dt = DataTable([{"name": "xi", "tip": "Valeur observée"}], default_rows=5)
            self.group_tables.append(dt); wl.addWidget(dt); groups_row.addWidget(w)
        container = QWidget(); container.setLayout(groups_row)
        self.ll.addWidget(container)

    def _calculate(self):
        from modules.anova.calculator import compute_anova1
        groups = []
        for dt in self.group_tables:
            vals = [v for v in dt.get_column("xi") if v is not None]
            if vals: groups.append(vals)
        if len(groups) < 2:
            QMessageBox.warning(self, "Données", "Entrez des données dans au moins 2 groupes."); return
        try:
            alpha = float(self.alpha_le.text().replace(",", "."))
            gnames = [f"Groupe {i+1}" for i in range(len(groups))]
            gstats, anova_rows, results, concl = compute_anova1(groups, gnames, alpha)
            self.results.show_results(results, concl)

            while self.tabs.count(): self.tabs.removeTab(0)
            self.tabs.addTab(_make_table(gstats),            "📊 Stats par groupe")
            self.tabs.addTab(_make_table(anova_rows, True),  "📋 Tableau ANOVA")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))
