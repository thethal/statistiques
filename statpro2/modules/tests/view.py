"""
Vue tests d'hypothèses — saisie soit via données brutes soit via tableau xi/ni,
avec calcul automatique de x̄ et s.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QMessageBox, QFrame, QLineEdit, QComboBox,
    QTabWidget, QStackedWidget, QFormLayout, QSplitter
)
from PySide6.QtCore import Qt
from ui.components import DataTable, ResultsPanel


SIDE_OPTS = ["Bilatéral (H₁ : ≠)", "Unilatéral droit (H₁ : >)", "Unilatéral gauche (H₁ : <)"]
SIDE_MAP  = {0: "bilateral", 1: "right", 2: "left"}


def _lefield(default="", width=110):
    le = QLineEdit(default); le.setFixedWidth(width); return le


def _label_bold(txt):
    l = QLabel(txt); l.setStyleSheet("font-weight:bold; color:#7090d0; font-size:12px;"); return l


# ─────────────────────────────────────────────────────────────────────────────
class DataInputPanel(QWidget):
    """
    Panneau unifié pour saisir des données :
    - Mode 'raw'   : tableau colonne unique (données brutes)
    - Mode 'table' : tableau xi / ni
    - Mode 'params': saisie directe des paramètres (x̄, s, n)
    Expose get_stats() → dict {n, mean, s, sigma}
    """
    def __init__(self, label="Données", show_params=True, parent=None):
        super().__init__(parent)
        self.show_params = show_params
        self._build(label)

    def _build(self, label):
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(6)
        lay.addWidget(_label_bold(label))

        # Sélecteur de mode
        mode_row = QHBoxLayout()
        mode_row.addWidget(QLabel("Mode de saisie :"))
        self.mode_combo = QComboBox()
        opts = ["Données brutes (non recensées)", "Tableau xi / ni (recensées)"]
        if self.show_params: opts.append("Paramètres directs (x̄, s, n)")
        self.mode_combo.addItems(opts)
        self.mode_combo.currentIndexChanged.connect(self._switch_mode)
        mode_row.addWidget(self.mode_combo); mode_row.addStretch()
        lay.addLayout(mode_row)

        self.stack = QStackedWidget()

        # ── Mode 0 : brutes ──
        w0 = QWidget(); l0 = QVBoxLayout(w0); l0.setContentsMargins(0,0,0,0)
        self.t_raw = DataTable([{"name":"xi","tip":"Valeur observée"}], default_rows=8)
        l0.addWidget(self.t_raw); self.stack.addWidget(w0)

        # ── Mode 1 : table xi/ni ──
        w1 = QWidget(); l1 = QVBoxLayout(w1); l1.setContentsMargins(0,0,0,0)
        cols_table = [
            {"name":"xi",   "tip":"Valeur"},
            {"name":"ni",   "tip":"Effectif"},
            {"name":"ni·xi","tip":"Calculé"},
            {"name":"ni(xi−x̄)²","tip":"Calculé"},
        ]
        self.t_table = DataTable(cols_table, default_rows=5,
                                  computed_cols=["ni·xi","ni(xi−x̄)²"])
        l1.addWidget(self.t_table); self.stack.addWidget(w1)

        # ── Mode 2 : params directs ──
        if self.show_params:
            w2 = QFrame(); w2.setObjectName("section")
            form = QFormLayout(w2)
            self.p_n    = _lefield("10"); form.addRow("n  :", self.p_n)
            self.p_mean = _lefield("");   form.addRow("x̄ :", self.p_mean)
            self.p_s    = _lefield("");   form.addRow("s  (ou σ) :", self.p_s)
            self.stack.addWidget(w2)

        # Info stats calculées
        self.info_lbl = QLabel("")
        self.info_lbl.setStyleSheet("color:#60c090; font-size:12px; font-style:italic;")
        self.info_lbl.setWordWrap(True)

        lay.addWidget(self.stack)
        lay.addWidget(self.info_lbl)

    def _switch_mode(self, idx):
        self.stack.setCurrentIndex(idx)
        self.info_lbl.setText("")

    def get_stats(self) -> dict | None:
        """Retourne {n, mean, s} ou None si données incomplètes."""
        from modules.tests.calculator import stats_from_raw, stats_from_table
        mode = self.mode_combo.currentIndex()
        try:
            if mode == 0:
                vals = [v for v in self.t_raw.get_column("xi") if v is not None]
                if not vals: return None
                st = stats_from_raw(vals)
            elif mode == 1:
                xi = [v for v in self.t_table.get_column("xi") if v is not None]
                ni = [v for v in self.t_table.get_column("ni") if v is not None]
                if not xi or len(xi) != len(ni): return None
                st = stats_from_table(xi, ni)
                # Remplir colonnes calculées
                mean = st["mean"]
                comp = []
                xi_arr, ni_arr = xi, ni
                import numpy as np
                for xv, nv in zip(xi_arr, ni_arr):
                    comp.append({"ni·xi": round(xv*nv,4), "ni(xi−x̄)²": round(nv*(xv-mean)**2,4)})
                self.t_table.fill_computed(comp)
            else:
                n    = int(float(self.p_n.text()))
                mean = float(self.p_mean.text().replace(",","."))
                s    = float(self.p_s.text().replace(",","."))
                st = {"n": n, "mean": mean, "s": s, "sigma": s}

            self.info_lbl.setText(
                f"→ n = {st['n']}   x̄ = {round(st['mean'],4)}   s = {round(st.get('s', st.get('sigma',0)),4)}"
            )
            return st
        except Exception as e:
            self.info_lbl.setText(f"⚠ {e}")
            return None


# ─────────────────────────────────────────────────────────────────────────────
class TestConformiteMoyenneView(QWidget):
    """Test Z (σ connu) ou t (σ inconnu) sur une moyenne."""
    def __init__(self, mode="z", parent=None):
        super().__init__(parent)
        self.mode = mode  # "z" ou "t"
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)
        kind = "Z (σ connue)" if self.mode == "z" else "t de Student (σ inconnue)"
        t = QLabel(f"🧪 Test de conformité — Moyenne ({kind})")
        t.setObjectName("title"); lay.addWidget(t)

        # Hypothèses
        hb = QFrame(); hb.setObjectName("section"); hl = QHBoxLayout(hb)
        hl.addWidget(QLabel("<b>H₀ : μ = μ₀</b>"))
        hl.addSpacing(30)
        self.side_combo = QComboBox(); self.side_combo.addItems(SIDE_OPTS)
        if self.mode == "z": self.side_combo.setCurrentIndex(0)
        hl.addWidget(QLabel("Type de test :")); hl.addWidget(self.side_combo); hl.addStretch()
        lay.addWidget(hb)

        splitter = QSplitter(Qt.Horizontal)

        # Gauche : données + params
        left = QWidget(); ll = QVBoxLayout(left); ll.setContentsMargins(0,0,0,0); ll.setSpacing(8)
        self.data_panel = DataInputPanel("Données de l'échantillon")
        ll.addWidget(self.data_panel)

        # Paramètres du test
        pf = QFrame(); pf.setObjectName("section"); pfl = QFormLayout(pf)
        self.mu0 = _lefield("25"); pfl.addRow("Moyenne théorique μ₀ :", self.mu0)
        if self.mode == "z":
            self.sigma = _lefield("10"); pfl.addRow("Écart-type σ (connu) :", self.sigma)
        self.alpha_le = _lefield("0.05"); pfl.addRow("Risque α :", self.alpha_le)
        ll.addWidget(pf)

        btn = QPushButton("⟹  Effectuer le test"); btn.clicked.connect(self._calculate)
        ll.addWidget(btn); ll.addStretch()
        splitter.addWidget(left)

        # Droite : résultats
        right = QWidget(); rl = QVBoxLayout(right); rl.setContentsMargins(0,0,0,0)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); rl.addWidget(scroll)
        splitter.addWidget(right); splitter.setSizes([550, 600])
        lay.addWidget(splitter, 1)

    def _calculate(self):
        from modules.tests.calculator import test_z_mean, test_t_mean
        st = self.data_panel.get_stats()
        if not st:
            QMessageBox.warning(self,"Données","Entrez des données d'échantillon."); return
        try:
            mu0  = float(self.mu0.text().replace(",","."))
            alpha = float(self.alpha_le.text().replace(",","."))
            side  = SIDE_MAP[self.side_combo.currentIndex()]
            n, xbar = st["n"], st["mean"]
            if self.mode == "z":
                sigma = float(self.sigma.text().replace(",","."))
                res, concl = test_z_mean(xbar, mu0, sigma, n, alpha, side)
            else:
                s = st.get("s") or st.get("sigma")
                res, concl = test_t_mean(xbar, mu0, s, n, alpha, side)
            self.results.show_results(res, concl)
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))


# ─────────────────────────────────────────────────────────────────────────────
class TestConformiteFreqView(QWidget):
    """Test Z sur une fréquence."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)
        t = QLabel("🧪 Test de conformité — Fréquence (Z)"); t.setObjectName("title"); lay.addWidget(t)

        hb = QFrame(); hb.setObjectName("section"); hl = QHBoxLayout(hb)
        hl.addWidget(QLabel("<b>H₀ : f = p₀</b>")); hl.addSpacing(30)
        self.side_combo = QComboBox(); self.side_combo.addItems(SIDE_OPTS)
        self.side_combo.setCurrentIndex(2)  # défaut unilatéral gauche
        hl.addWidget(QLabel("Type :")); hl.addWidget(self.side_combo); hl.addStretch()
        lay.addWidget(hb)

        splitter = QSplitter(Qt.Horizontal)
        left = QWidget(); ll = QVBoxLayout(left); ll.setContentsMargins(0,0,0,0)

        # Mode : données brutes (succès=1) ou paramètres k,n
        self.mode_c = QComboBox()
        self.mode_c.addItems(["Données brutes (0/1)", "Paramètres k et n"])
        self.mode_c.currentIndexChanged.connect(self._switch)
        ll.addWidget(self.mode_c)

        self.stack = QStackedWidget()
        w0 = QWidget(); l0 = QVBoxLayout(w0); l0.setContentsMargins(0,0,0,0)
        self.t_raw = DataTable([{"name":"xi","tip":"0 ou 1 (succès)"}], default_rows=10)
        l0.addWidget(self.t_raw); self.stack.addWidget(w0)

        w1 = QFrame(); w1.setObjectName("section"); f1 = QFormLayout(w1)
        self.p_k = _lefield("19"); f1.addRow("Succès k :", self.p_k)
        self.p_n = _lefield("24"); f1.addRow("Taille n :", self.p_n)
        self.stack.addWidget(w1)
        ll.addWidget(self.stack)

        pf = QFrame(); pf.setObjectName("section"); pfl = QFormLayout(pf)
        self.p0_le = _lefield("0.90"); pfl.addRow("Fréquence théorique p₀ :", self.p0_le)
        self.alpha_le = _lefield("0.05"); pfl.addRow("Risque α :", self.alpha_le)
        ll.addWidget(pf)

        btn = QPushButton("⟹  Effectuer le test"); btn.clicked.connect(self._calculate); ll.addWidget(btn)
        ll.addStretch()
        splitter.addWidget(left)

        right = QWidget(); rl = QVBoxLayout(right); rl.setContentsMargins(0,0,0,0)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); rl.addWidget(scroll)
        splitter.addWidget(right); splitter.setSizes([450, 650])
        lay.addWidget(splitter, 1)

    def _switch(self, idx): self.stack.setCurrentIndex(idx)

    def _calculate(self):
        from modules.tests.calculator import test_z_freq
        try:
            p0    = float(self.p0_le.text().replace(",","."))
            alpha = float(self.alpha_le.text().replace(",","."))
            side  = SIDE_MAP[self.side_combo.currentIndex()]
            if self.mode_c.currentIndex() == 0:
                vals = [v for v in self.t_raw.get_column("xi") if v is not None]
                k = int(sum(1 for v in vals if v == 1))
                n = len(vals)
            else:
                k = int(float(self.p_k.text()))
                n = int(float(self.p_n.text()))
            res, concl = test_z_freq(k, n, p0, alpha, side)
            self.results.show_results(res, concl)
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))


# ─────────────────────────────────────────────────────────────────────────────
class CompareDeuxMoyennesView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)
        t = QLabel("⚖️ Comparaison de deux moyennes (t-test + Z-test)")
        t.setObjectName("title"); lay.addWidget(t)

        hb = QFrame(); hb.setObjectName("section"); hl = QHBoxLayout(hb)
        hl.addWidget(QLabel("<b>H₀ : μ₁ = μ₂</b>")); hl.addSpacing(30)
        self.side_combo = QComboBox(); self.side_combo.addItems(SIDE_OPTS)
        hl.addWidget(QLabel("Type :")); hl.addWidget(self.side_combo); hl.addStretch()
        self.alpha_le = _lefield("0.05"); hl.addWidget(QLabel("α :")); hl.addWidget(self.alpha_le)
        lay.addWidget(hb)

        data_row = QHBoxLayout()
        self.dp1 = DataInputPanel("Échantillon 1")
        self.dp2 = DataInputPanel("Échantillon 2")
        data_row.addWidget(self.dp1); data_row.addWidget(self.dp2)
        lay.addLayout(data_row)

        btn = QPushButton("⟹  Comparer"); btn.setFixedWidth(200); btn.clicked.connect(self._calculate)
        lay.addWidget(btn)

        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); lay.addWidget(scroll, 1)

    def _calculate(self):
        from modules.tests.calculator import compare_two_means_raw, stats_from_raw
        from modules.tests.calculator import test_t_mean
        try:
            alpha = float(self.alpha_le.text().replace(",","."))
            side  = SIDE_MAP[self.side_combo.currentIndex()]
            st1 = self.dp1.get_stats()
            st2 = self.dp2.get_stats()
            if not st1 or not st2:
                QMessageBox.warning(self,"Données","Entrez des données dans les deux échantillons."); return

            # Si données brutes disponibles → t-test direct, sinon via paramètres
            # On reconstruit des données synthétiques si nécessaire
            mode1 = self.dp1.mode_combo.currentIndex()
            mode2 = self.dp2.mode_combo.currentIndex()

            if mode1 == 0 and mode2 == 0:
                # Données brutes directes
                x1 = [v for v in self.dp1.t_raw.get_column("xi") if v is not None]
                x2 = [v for v in self.dp2.t_raw.get_column("xi") if v is not None]
            else:
                # Utiliser paramètres calculés
                import numpy as np
                # Approximation : générer données normales
                np.random.seed(0)
                x1 = np.random.normal(st1["mean"], st1.get("s",1), st1["n"]).tolist()
                x2 = np.random.normal(st2["mean"], st2.get("s",1), st2["n"]).tolist()

            res, concl = compare_two_means_raw(x1, x2, alpha, side)
            self.results.show_results(res, concl)
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))


# ─────────────────────────────────────────────────────────────────────────────
class CompareDeuxFreqsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)
        t = QLabel("⚖️ Comparaison de deux fréquences (Z-test)")
        t.setObjectName("title"); lay.addWidget(t)

        hb = QFrame(); hb.setObjectName("section"); hl = QHBoxLayout(hb)
        hl.addWidget(QLabel("<b>H₀ : f₁ = f₂</b>")); hl.addSpacing(30)
        self.side_combo = QComboBox(); self.side_combo.addItems(SIDE_OPTS[:2])
        hl.addWidget(QLabel("Type :")); hl.addWidget(self.side_combo); hl.addStretch()
        lay.addWidget(hb)

        pf = QFrame(); pf.setObjectName("section"); form = QFormLayout(pf)
        self.k1 = _lefield("15"); form.addRow("Succès k₁ :", self.k1)
        self.n1 = _lefield("24"); form.addRow("Taille n₁ :", self.n1)
        self.k2 = _lefield("15"); form.addRow("Succès k₂ :", self.k2)
        self.n2 = _lefield("36"); form.addRow("Taille n₂ :", self.n2)
        self.alpha_le = _lefield("0.05"); form.addRow("α :", self.alpha_le)
        lay.addWidget(pf)

        btn = QPushButton("⟹  Comparer"); btn.setFixedWidth(180); btn.clicked.connect(self._calculate)
        lay.addWidget(btn)

        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("QScrollArea{border:none;}")
        self.results = ResultsPanel(); scroll.setWidget(self.results); lay.addWidget(scroll, 1)

    def _calculate(self):
        from modules.tests.calculator import compare_two_freqs
        try:
            fv = lambda k: float(getattr(self, k).text().replace(",","."))
            res, concl = compare_two_freqs(int(fv("k1")), int(fv("n1")),
                                            int(fv("k2")), int(fv("n2")),
                                            fv("alpha_le"),
                                            SIDE_MAP[self.side_combo.currentIndex()])
            self.results.show_results(res, concl)
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))
