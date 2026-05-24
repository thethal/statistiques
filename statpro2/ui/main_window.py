from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QTreeWidget, QTreeWidgetItem, QLabel, QStackedWidget, QFrame)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

MENU = [
    ("📊 Statistiques descriptives", [
        ("Série discrète",   "discrete"),
        ("Série continue",   "continuous"),
    ]),
    ("📈 Régression", [
        ("Linéaire simple",       "linear"),
        ("Multiple (n variables)", "multiple"),
        ("Polynomiale",           "poly"),
    ]),
    ("🧪 Tests d'hypothèses", [
        ("Conformité — Moyenne (σ connue, Z)",    "test_z_mean"),
        ("Conformité — Moyenne (σ inconnue, t)",  "test_t_mean"),
        ("Conformité — Fréquence (Z)",            "test_z_freq"),
        ("Comparaison — Deux moyennes",           "comp_means"),
        ("Comparaison — Deux fréquences",         "comp_freqs"),
    ]),
    ("📐 ANOVA", [
        ("ANOVA à un facteur",  "anova1"),
    ]),
    ("🔗 Khi-deux", [
        ("Test d'indépendance χ²",  "khi2_indep"),
    ]),
    ("📦 Indices statistiques", [
        ("Laspeyres / Paasche / Fisher",  "indices"),
    ]),
    ("🔵 Classification", [
        ("K-Means",                           "kmeans"),
        ("CAH — Dendrogramme",                "cah"),
    ]),
]

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("StatPro — Calculs Statistiques Complets")
        self.setMinimumSize(1280, 780)
        self.resize(1560, 940)
        self._views = {}
        self._build()

    def _build(self):
        c = QWidget(); self.setCentralWidget(c)
        h = QHBoxLayout(c); h.setContentsMargins(0,0,0,0); h.setSpacing(0)
        h.addWidget(self._sidebar())
        sep = QFrame(); sep.setFrameShape(QFrame.VLine)
        sep.setStyleSheet("color:#22223a;"); h.addWidget(sep)
        self.stack = QStackedWidget()
        self._welcome = self._make_welcome(); self.stack.addWidget(self._welcome)
        h.addWidget(self.stack, 1)

    def _sidebar(self):
        w = QWidget(); w.setStyleSheet("background:#0e0e16;"); w.setFixedWidth(260)
        v = QVBoxLayout(w); v.setContentsMargins(0,0,0,0); v.setSpacing(0)
        hdr = QLabel("  📐 StatPro")
        hdr.setStyleSheet("font-size:17px;font-weight:bold;color:#90aef0;padding:16px 12px 12px 12px;background:#0a0a12;border-bottom:1px solid #22223a;")
        v.addWidget(hdr)
        self.tree = QTreeWidget(); self.tree.setHeaderHidden(True)
        self.tree.setAnimated(True); self.tree.setIndentation(16)
        for cat, items in MENU:
            p = QTreeWidgetItem([cat])
            p.setFont(0, QFont("Segoe UI", 10, QFont.Bold))
            for label, key in items:
                c2 = QTreeWidgetItem([f"   {label}"]); c2.setData(0, Qt.UserRole, key)
                p.addChild(c2)
            self.tree.addTopLevelItem(p)
            p.setExpanded(True)
        self.tree.itemClicked.connect(self._clicked)
        v.addWidget(self.tree)
        return w

    def _clicked(self, item, _):
        key = item.data(0, Qt.UserRole)
        if not key: item.setExpanded(not item.isExpanded()); return
        if key not in self._views:
            w = self._make_view(key)
            self._views[key] = w; self.stack.addWidget(w)
        self.stack.setCurrentWidget(self._views[key])

    def _make_view(self, key):
        if key == "discrete":
            from modules.descriptive.view import DescriptiveView; return DescriptiveView("discrete")
        if key == "continuous":
            from modules.descriptive.view import DescriptiveView; return DescriptiveView("continuous")
        if key == "linear":
            from modules.regression.view import RegressionView; return RegressionView("linear")
        if key == "multiple":
            from modules.regression.view import RegressionView; return RegressionView("multiple")
        if key == "poly":
            from modules.regression.view import RegressionView; return RegressionView("poly")
        if key == "test_z_mean":
            from modules.tests.view import TestConformiteMoyenneView; return TestConformiteMoyenneView("z")
        if key == "test_t_mean":
            from modules.tests.view import TestConformiteMoyenneView; return TestConformiteMoyenneView("t")
        if key == "test_z_freq":
            from modules.tests.view import TestConformiteFreqView; return TestConformiteFreqView()
        if key == "comp_means":
            from modules.tests.view import CompareDeuxMoyennesView; return CompareDeuxMoyennesView()
        if key == "comp_freqs":
            from modules.tests.view import CompareDeuxFreqsView; return CompareDeuxFreqsView()
        if key == "anova1":
            from modules.anova.view import AnovaView; return AnovaView()
        if key == "khi2_indep":
            from modules.khi2.view import Khi2View; return Khi2View()
        if key == "indices":
            from modules.indices.view import IndicesView; return IndicesView()
        if key == "kmeans":
            from modules.partitionnement.view import KMeansView; return KMeansView()
        if key == "cah":
            from modules.partitionnement.view import CAHView; return CAHView()
        return self._placeholder(key)

    def _placeholder(self, key):
        w = QWidget(); v = QVBoxLayout(w); v.setAlignment(Qt.AlignCenter)
        l = QLabel(f"🚧 Module «{key}» en cours"); l.setStyleSheet("font-size:15px;color:#4a4a6a;")
        l.setAlignment(Qt.AlignCenter); v.addWidget(l); return w

    def _make_welcome(self):
        w = QWidget(); v = QVBoxLayout(w); v.setAlignment(Qt.AlignCenter); v.setSpacing(14)
        icon = QLabel("📐"); icon.setStyleSheet("font-size:56px;"); icon.setAlignment(Qt.AlignCenter)
        t = QLabel("StatPro"); t.setStyleSheet("font-size:26px;font-weight:bold;color:#90aef0;"); t.setAlignment(Qt.AlignCenter)
        s = QLabel("Sélectionnez une étude dans le menu de gauche."); s.setStyleSheet("font-size:13px;color:#505070;"); s.setAlignment(Qt.AlignCenter)
        v.addWidget(icon); v.addWidget(t); v.addWidget(s); return w
