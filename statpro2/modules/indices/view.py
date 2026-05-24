"""Vue indices statistiques."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QMessageBox, QFrame, QSplitter
)
from ui.components import DataTable, ResultsPanel

COLS = [
    {"name":"N° produit", "tip":"Identifiant"},
    {"name":"p₀", "tip":"Prix période 0"},
    {"name":"p₁", "tip":"Prix période 1"},
    {"name":"q₀", "tip":"Quantité période 0"},
    {"name":"q₁", "tip":"Quantité période 1"},
    {"name":"p₁·q₀", "tip":"Calculé"},
    {"name":"p₀·q₀", "tip":"Calculé"},
    {"name":"p₁·q₁", "tip":"Calculé"},
    {"name":"p₀·q₁", "tip":"Calculé"},
    {"name":"q₁·p₀", "tip":"Calculé"},
    {"name":"q₀·p₀", "tip":"Calculé"},
    {"name":"q₁·p₁", "tip":"Calculé"},
    {"name":"q₀·p₁", "tip":"Calculé"},
]
COMP = {"p₁·q₀","p₀·q₀","p₁·q₁","p₀·q₁","q₁·p₀","q₀·p₀","q₁·p₁","q₀·p₁"}


class IndicesView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)
        t = QLabel("📦 Indices statistiques — Laspeyres / Paasche / Fisher")
        t.setObjectName("title"); lay.addWidget(t)

        fbox = QFrame(); fbox.setObjectName("section"); fl = QHBoxLayout(fbox)
        for lbl, eq in [("Laspeyres Prix","Σ(p₁q₀)/Σ(p₀q₀)×100"),
                         ("Paasche Prix","Σ(p₁q₁)/Σ(p₀q₁)×100"),
                         ("Fisher","√(IL×IP)"),
                         ("Laspeyres Qté","Σ(q₁p₀)/Σ(q₀p₀)×100")]:
            lb = QLabel(f"<b>{lbl}</b><br><i>{eq}</i>"); lb.setObjectName("formula"); lb.setFixedWidth(210); fl.addWidget(lb)
        fl.addStretch(); lay.addWidget(fbox)

        splitter = QSplitter()
        left = QWidget(); ll = QVBoxLayout(left); ll.setContentsMargins(0,0,0,0)
        self.table = DataTable(COLS, default_rows=5, computed_cols=list(COMP))
        ll.addWidget(self.table)
        btn = QPushButton("⟹  Calculer les indices"); btn.clicked.connect(self._calculate); ll.addWidget(btn)
        splitter.addWidget(left)

        right = QWidget(); rl = QVBoxLayout(right); rl.setContentsMargins(0,0,0,0)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); rl.addWidget(scroll)
        splitter.addWidget(right); splitter.setSizes([750,450]); lay.addWidget(splitter, 1)

    def _calculate(self):
        from modules.indices.calculator import compute_indices
        rows = self.table.get_all()
        rows = [r for r in rows if r.get("p₀") is not None]
        if not rows:
            QMessageBox.warning(self,"Données","Entrez au moins un produit."); return
        try:
            p0 = [r["p₀"] for r in rows]; p1 = [r["p₁"] for r in rows]
            q0 = [r["q₀"] for r in rows]; q1 = [r["q₁"] for r in rows]
            table_rows, results, concl = compute_indices(p0,p1,q0,q1)
            self.table.fill_computed(table_rows[:-1])
            self.results.show_results(results, concl)
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))
