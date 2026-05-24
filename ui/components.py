"""Composants UI partagés : tableau interactif, panneau de résultats."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QSpinBox,
    QFrame, QGridLayout, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor


# ─── Tableau interactif ───────────────────────────────────────────────────────

class DataTable(QWidget):
    """Tableau interactif avec colonnes configurables et lignes ajoutables."""
    changed = Signal()

    def __init__(self, columns: list, default_rows: int = 5,
                 computed_cols: list = None, parent=None):
        """
        columns      : [{"name":str, "tip":str, "input":bool}]
        computed_cols: noms des colonnes non-saisissables (calculées)
        """
        super().__init__(parent)
        self.columns = columns
        self.computed = set(computed_cols or [])
        self._build(default_rows)

    def _build(self, n):
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(6)
        # Contrôles
        ctrl = QHBoxLayout()
        lbl = QLabel("Lignes :"); lbl.setStyleSheet("color:#6868a0;font-size:12px;")
        self.spin = QSpinBox(); self.spin.setRange(1, 500); self.spin.setValue(n); self.spin.setFixedWidth(72)
        b_gen = QPushButton("Générer"); b_gen.setFixedWidth(110); b_gen.clicked.connect(self._gen)
        b_add = QPushButton("+ Ligne"); b_add.setObjectName("sec"); b_add.setFixedWidth(90); b_add.clicked.connect(self._add)
        b_del = QPushButton("− Ligne"); b_del.setObjectName("danger"); b_del.setFixedWidth(90); b_del.clicked.connect(self._del)
        b_clr = QPushButton("Effacer"); b_clr.setObjectName("sec"); b_clr.setFixedWidth(90); b_clr.clicked.connect(self._clear)
        for w in (lbl, self.spin, b_gen, b_add, b_del, b_clr): ctrl.addWidget(w)
        ctrl.addStretch(); lay.addLayout(ctrl)
        # Table
        self.tbl = QTableWidget()
        self.tbl.setAlternatingRowColors(True)
        self.tbl.setColumnCount(len(self.columns))
        self.tbl.setHorizontalHeaderLabels([c["name"] for c in self.columns])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl.itemChanged.connect(lambda _: self.changed.emit())
        lay.addWidget(self.tbl)
        # Tooltips header
        for i, c in enumerate(self.columns):
            h = self.tbl.horizontalHeaderItem(i)
            if h and c.get("tip"): h.setToolTip(c["tip"])
            if c["name"] in self.computed:
                h.setForeground(QColor("#505070"))
        self._gen()

    def _gen(self):
        n = self.spin.value(); self.tbl.setRowCount(n)
        self.tbl.setVerticalHeaderLabels([str(i+1) for i in range(n)])

    def _add(self):
        r = self.tbl.rowCount(); self.tbl.insertRow(r)
        self.tbl.setVerticalHeaderItem(r, QTableWidgetItem(str(r+1))); self.spin.setValue(r+1)

    def _del(self):
        r = self.tbl.rowCount()
        if r > 1: self.tbl.removeRow(r-1); self.spin.setValue(r-1)

    def _clear(self): self.tbl.clearContents()

    def get_column(self, name) -> list:
        idx = next((i for i,c in enumerate(self.columns) if c["name"]==name), None)
        if idx is None: return []
        out = []
        for r in range(self.tbl.rowCount()):
            it = self.tbl.item(r, idx)
            if it and it.text().strip():
                try: out.append(float(it.text().strip().replace(",",".")))
                except: out.append(None)
            else: out.append(None)
        return out

    def get_all(self) -> list[dict]:
        rows = []
        for r in range(self.tbl.rowCount()):
            row = {}; any_val = False
            for ci, c in enumerate(self.columns):
                it = self.tbl.item(r, ci)
                v = it.text().strip() if it else ""
                if v: any_val = True
                try: row[c["name"]] = float(v.replace(",",".")) if v else None
                except: row[c["name"]] = v if v else None
            if any_val: rows.append(row)
        return rows

    def set_cell(self, row, col_name, value, color="#505878"):
        idx = next((i for i,c in enumerate(self.columns) if c["name"]==col_name), None)
        if idx is None: return
        self.tbl.blockSignals(True)
        item = QTableWidgetItem(str(value))
        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
        item.setForeground(QColor(color)); self.tbl.setItem(row, idx, item)
        self.tbl.blockSignals(False)

    def fill_computed(self, rows_data: list[dict]):
        self.tbl.blockSignals(True)
        for r, d in enumerate(rows_data):
            for col, val in d.items():
                self.set_cell(r, col, val)
        self.tbl.blockSignals(False)


# ─── Panneau résultats ────────────────────────────────────────────────────────

COLORS = ["#4c9be8","#4ce8a0","#e8c04c","#e05050","#b04ce8",
          "#4ce8e8","#e88c4c","#8ce84c","#e84c9c","#50d0a0"]

class ResCard(QFrame):
    def __init__(self, key, val, formula="", color="#4c9be8", parent=None):
        super().__init__(parent); self.setObjectName("rescard")
        self.setStyleSheet(f"QFrame#rescard{{background:#12121e;border:1px solid #22223a;border-left:3px solid {color};border-radius:6px;}}")
        v = QVBoxLayout(self); v.setSpacing(1); v.setContentsMargins(8,6,8,6)
        lk = QLabel(key); lk.setObjectName("res_key"); v.addWidget(lk)
        lv = QLabel(str(val)); lv.setObjectName("res_val"); lv.setStyleSheet(f"font-size:17px;font-weight:bold;color:{color};")
        v.addWidget(lv)
        if formula:
            lf = QLabel(formula); lf.setObjectName("formula"); lf.setWordWrap(True); v.addWidget(lf)


class ResultsPanel(QWidget):
    """Panneau de résultats : grille de cartes + section conclusions."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(8)
        t = QLabel("📊 Résultats"); t.setStyleSheet("font-size:14px;font-weight:bold;color:#90aef0;"); lay.addWidget(t)
        # Grille cartes
        self.grid_w = QWidget(); self.grid = QGridLayout(self.grid_w); self.grid.setSpacing(8); lay.addWidget(self.grid_w)
        # Conclusions
        self.concl_w = QFrame(); self.concl_w.setObjectName("section")
        cv = QVBoxLayout(self.concl_w); cv.setContentsMargins(12,8,12,8); cv.setSpacing(4)
        self.concl_title = QLabel("📋 Interprétation"); self.concl_title.setStyleSheet("font-weight:bold;color:#7080b0;font-size:12px;")
        cv.addWidget(self.concl_title)
        self.concl_body = QLabel(""); self.concl_body.setWordWrap(True)
        self.concl_body.setStyleSheet("color:#a0a0c0;font-size:12px;line-height:160%;")
        cv.addWidget(self.concl_body)
        self.concl_w.setVisible(False); lay.addWidget(self.concl_w)
        self.empty = QLabel("⟵  Entrez vos données et cliquez sur « Calculer »")
        self.empty.setStyleSheet("color:#3a3a5a;font-size:13px;"); self.empty.setAlignment(Qt.AlignCenter); lay.addWidget(self.empty)
        lay.addStretch()

    def show_results(self, results: dict, conclusions: list = None):
        """results: {label: (valeur, formule_optionnelle)}, conclusions: [(type, texte)]"""
        while self.grid.count():
            it = self.grid.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        self.empty.setVisible(not results)
        for i, (k, v) in enumerate(results.items()):
            val, formula = (v if isinstance(v, tuple) else (v, ""))
            card = ResCard(k, val, formula, COLORS[i % len(COLORS)])
            row, col = divmod(i, 3); self.grid.addWidget(card, row, col)
        if conclusions:
            lines = []
            for typ, txt in conclusions:
                if typ == "ok":   lines.append(f'<span style="color:#50d080;font-weight:bold;">✔ {txt}</span>')
                elif typ == "no": lines.append(f'<span style="color:#e05050;font-weight:bold;">✖ {txt}</span>')
                else:             lines.append(f'<span style="color:#a0b8e0;">{txt}</span>')
            self.concl_body.setText("<br>".join(lines))
            self.concl_w.setVisible(True)
        else:
            self.concl_w.setVisible(False)

    def clear(self):
        self.show_results({})
