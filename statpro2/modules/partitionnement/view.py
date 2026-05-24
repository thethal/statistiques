"""Vue K-Means (avec courbe du coude + prédiction) et CAH (dendrogramme)."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QMessageBox, QFrame, QSpinBox, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit, QSplitter
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from ui.components import DataTable, ResultsPanel
import numpy as np


def _make_canvas(fig):
    """Convertit une figure matplotlib en widget Qt."""
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
    import matplotlib
    matplotlib.use("Agg")
    return FigureCanvasQTAgg(fig)


def _dark_fig(w=8, h=5):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(w, h), facecolor="#1c1c24")
    ax.set_facecolor("#18181f")
    ax.tick_params(colors="#a0a0c0")
    for sp in ax.spines.values(): sp.set_edgecolor("#2a2a3a")
    return fig, ax


class KMeansView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._pts = None; self._names = None
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)
        t = QLabel("🔵 Partitionnement K-Means"); t.setObjectName("title"); lay.addWidget(t)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("k (groupes) :"))
        self.kspin = QSpinBox(); self.kspin.setRange(2,10); self.kspin.setValue(3); self.kspin.setFixedWidth(70)
        ctrl.addWidget(self.kspin)
        ctrl.addWidget(QLabel("  Dimensions :"))
        self.dspin = QSpinBox(); self.dspin.setRange(1,8); self.dspin.setValue(2); self.dspin.setFixedWidth(70)
        ctrl.addWidget(self.dspin)
        ctrl.addWidget(QLabel("  Courbe coude k max :"))
        self.kmax_spin = QSpinBox(); self.kmax_spin.setRange(3,15); self.kmax_spin.setValue(8); self.kmax_spin.setFixedWidth(70)
        ctrl.addWidget(self.kmax_spin)
        btn_rb = QPushButton("Reconstruire tableau"); btn_rb.setObjectName("sec"); btn_rb.clicked.connect(self._rebuild)
        ctrl.addWidget(btn_rb); ctrl.addStretch(); lay.addLayout(ctrl)

        self.tc = QWidget(); self.tcl = QVBoxLayout(self.tc); self.tcl.setContentsMargins(0,0,0,0)
        self._rebuild(); lay.addWidget(self.tc)

        btn_row = QHBoxLayout()
        btn_km = QPushButton("⟹  Exécuter K-Means"); btn_km.clicked.connect(self._calculate)
        btn_elbow = QPushButton("📉 Courbe du coude"); btn_elbow.setObjectName("sec"); btn_elbow.clicked.connect(self._elbow)
        btn_row.addWidget(btn_km); btn_row.addWidget(btn_elbow)

        # Prédiction
        btn_row.addSpacing(20); btn_row.addWidget(QLabel("Prédire (x1,x2,...) :"))
        self.pred_le = QLineEdit(); self.pred_le.setFixedWidth(200); self.pred_le.setPlaceholderText("ex: 3.5, 7.2")
        self.pred_lbl = QLabel(""); self.pred_lbl.setStyleSheet("color:#50d080; font-weight:bold;")
        btn_pred = QPushButton("→ Groupe"); btn_pred.setFixedWidth(90); btn_pred.clicked.connect(self._predict)
        btn_row.addWidget(self.pred_le); btn_row.addWidget(btn_pred); btn_row.addWidget(self.pred_lbl)
        btn_row.addStretch(); lay.addLayout(btn_row)

        self.tabs = QTabWidget(); lay.addWidget(self.tabs, 1)

    def _rebuild(self):
        while self.tcl.count():
            it = self.tcl.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        dim = self.dspin.value()
        cols = [{"name":"Nom","tip":"Identifiant du point"}]
        cols += [{"name":f"X{i+1}","tip":f"Coord dim {i+1}"} for i in range(dim)]
        self.table = DataTable(cols, default_rows=8)
        self.tcl.addWidget(self.table)

    def _get_points(self):
        dim = self.dspin.value()
        rows = self.table.get_all()
        names, pts = [], []
        for r in rows:
            nom = r.get("Nom","")
            coords = [r.get(f"X{i+1}") for i in range(dim)]
            if nom and all(v is not None for v in coords):
                names.append(str(nom)); pts.append(coords)
        return names, np.array(pts, dtype=float) if pts else None

    def _calculate(self):
        from modules.partitionnement.calculator import compute_kmeans
        names, pts = self._get_points()
        if pts is None or len(pts) < self.kspin.value():
            QMessageBox.warning(self,"Données",f"Minimum {self.kspin.value()} points."); return
        self._pts = pts; self._names = names
        try:
            import matplotlib.pyplot as plt
            k = self.kspin.value()
            labels, centers, results, concl = compute_kmeans(pts, k, names)
            self._labels = labels; self._centers = centers; self._km_model = None

            while self.tabs.count(): self.tabs.removeTab(0)

            # Tab résultats
            rp = ResultsPanel(); rp.show_results(results, concl)
            self.tabs.addTab(rp, "✅ Résultats")

            # Tab graphique (si 2D)
            if pts.shape[1] == 2:
                fig, ax = _dark_fig(7, 5)
                colors = ["#4c78d2","#4ce8a0","#e8c04c","#e05050","#b04ce8","#4ce8e8","#e88c4c","#8ce84c"]
                for i, (name, pt) in enumerate(zip(names, pts)):
                    c = colors[labels[i] % len(colors)]
                    ax.scatter(pt[0], pt[1], color=c, s=80, zorder=3)
                    ax.annotate(name, pt, fontsize=8, color="#a0a0c0", xytext=(4,4), textcoords='offset points')
                for i, center in enumerate(centers):
                    ax.scatter(center[0], center[1], color="white", s=200, marker="*", zorder=5,
                               edgecolors=colors[i % len(colors)], linewidths=2)
                ax.set_title(f"K-Means k={k}", color="#a0c0ff")
                self.tabs.addTab(_make_canvas(fig), "📊 Graphique")
                plt.close(fig)
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))

    def _elbow(self):
        from modules.partitionnement.calculator import elbow_curve
        names, pts = self._get_points()
        if pts is None: QMessageBox.warning(self,"Données","Entrez des points d'abord."); return
        try:
            import matplotlib.pyplot as plt
            k_max = min(self.kmax_spin.value(), len(pts)-1)
            ks, inerties = elbow_curve(pts, k_max)
            fig, ax = _dark_fig(7, 4)
            ax.plot(ks, inerties, "o-", color="#4c78d2", linewidth=2, markersize=7)
            ax.set_xlabel("k", color="#8080a0"); ax.set_ylabel("Inertie", color="#8080a0")
            ax.set_title("Courbe du coude — Choix de k optimal", color="#a0c0ff")
            ax.set_xticks(ks)
            # Annotate
            for k, v in zip(ks, inerties):
                ax.annotate(f"{round(v,1)}", (k, v), textcoords="offset points",
                            xytext=(0,8), ha="center", fontsize=8, color="#a0a0c0")
            fig.tight_layout()
            while self.tabs.count(): self.tabs.removeTab(0)
            self.tabs.addTab(_make_canvas(fig), "📉 Courbe du coude")
            plt.close(fig)
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))

    def _predict(self):
        if self._pts is None:
            self.pred_lbl.setText("Calculez K-Means d'abord"); return
        try:
            from sklearn.cluster import KMeans as _KM
            vals = [float(v.strip()) for v in self.pred_le.text().split(",")]
            pt = np.array([vals])
            km = _KM(n_clusters=self.kspin.value(), n_init='auto', random_state=123)
            km.fit(self._pts)
            g = km.predict(pt)[0]
            self.pred_lbl.setText(f"→ Groupe {g+1}")
        except Exception as e:
            self.pred_lbl.setText(f"Erreur : {e}")


class CAHView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)
        t = QLabel("🌲 Classification Ascendante Hiérarchique (CAH)"); t.setObjectName("title"); lay.addWidget(t)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Dimensions :"))
        self.dspin = QSpinBox(); self.dspin.setRange(1,8); self.dspin.setValue(2); self.dspin.setFixedWidth(70)
        ctrl.addWidget(self.dspin)
        ctrl.addWidget(QLabel("  Méthode :"))
        from PySide6.QtWidgets import QComboBox
        self.method_combo = QComboBox()
        self.method_combo.addItems(["ward","complete","average","single"])
        ctrl.addWidget(self.method_combo)
        ctrl.addWidget(QLabel("  Couper en k groupes :"))
        self.kspin = QSpinBox(); self.kspin.setRange(0,20); self.kspin.setValue(0)
        self.kspin.setSpecialValueText("auto"); self.kspin.setFixedWidth(80)
        ctrl.addWidget(self.kspin)
        btn_rb = QPushButton("Reconstruire"); btn_rb.setObjectName("sec"); btn_rb.clicked.connect(self._rebuild)
        ctrl.addWidget(btn_rb); ctrl.addStretch(); lay.addLayout(ctrl)

        self.tc = QWidget(); self.tcl = QVBoxLayout(self.tc); self.tcl.setContentsMargins(0,0,0,0)
        self._rebuild(); lay.addWidget(self.tc)

        btn = QPushButton("⟹  Calculer CAH + Dendrogramme"); btn.clicked.connect(self._calculate); lay.addWidget(btn)
        self.tabs = QTabWidget(); lay.addWidget(self.tabs, 1)

    def _rebuild(self):
        while self.tcl.count():
            it = self.tcl.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        dim = self.dspin.value()
        cols = [{"name":"Nom","tip":"Identifiant"}]
        cols += [{"name":f"X{i+1}","tip":f"Coord {i+1}"} for i in range(dim)]
        self.table = DataTable(cols, default_rows=8)
        self.tcl.addWidget(self.table)

    def _get_points(self):
        dim = self.dspin.value()
        rows = self.table.get_all()
        names, pts = [], []
        for r in rows:
            nom = r.get("Nom","")
            coords = [r.get(f"X{i+1}") for i in range(dim)]
            if nom and all(v is not None for v in coords):
                names.append(str(nom)); pts.append(coords)
        return names, np.array(pts, dtype=float) if pts else None

    def _calculate(self):
        from modules.partitionnement.calculator import compute_cah
        import matplotlib.pyplot as plt
        names, pts = self._get_points()
        if pts is None or len(pts) < 2:
            QMessageBox.warning(self,"Données","Minimum 2 points."); return
        try:
            method = self.method_combo.currentText()
            k_cut = self.kspin.value() if self.kspin.value() > 0 else None
            Z, names_out, labels = compute_cah(pts, names, method=method, n_clusters=k_cut)

            while self.tabs.count(): self.tabs.removeTab(0)

            # Dendrogramme
            fig_h = max(5, len(names) * 0.4)
            fig = plt.figure(figsize=(10, fig_h), facecolor="#1c1c24")
            ax = fig.add_subplot(111); ax.set_facecolor("#18181f")
            ax.tick_params(colors="#a0a0c0")
            for sp in ax.spines.values(): sp.set_edgecolor("#2a2a3a")
            dendrogram(Z, labels=names_out, ax=ax, color_threshold=None,
                       above_threshold_color="#4c78d2", leaf_rotation=45)
            ax.set_title(f"Dendrogramme CAH — méthode {method}", color="#a0c0ff")
            ax.set_xlabel("Points", color="#8080a0"); ax.set_ylabel("Distance", color="#8080a0")
            fig.tight_layout()
            self.tabs.addTab(_make_canvas(fig), "🌲 Dendrogramme")
            plt.close(fig)

            # Si groupes définis
            if labels is not None and pts.shape[1] == 2:
                fig2, ax2 = plt.subplots(figsize=(7,5), facecolor="#1c1c24")
                ax2.set_facecolor("#18181f")
                ax2.scatter(pts[:,0], pts[:,1], c=labels, cmap="tab10", s=80, zorder=3)
                for i, (name, pt) in enumerate(zip(names, pts)):
                    ax2.annotate(name, pt, fontsize=8, color="#a0a0c0",
                                  xytext=(4,4), textcoords='offset points')
                ax2.set_title(f"CAH — {k_cut} groupes", color="#a0c0ff")
                ax2.tick_params(colors="#a0a0c0")
                for sp in ax2.spines.values(): sp.set_edgecolor("#2a2a3a")
                fig2.tight_layout()
                self.tabs.addTab(_make_canvas(fig2), f"📊 {k_cut} groupes")
                plt.close(fig2)

            # Tab résultats texte
            rp = ResultsPanel()
            if labels is not None:
                groups = {}
                for i, lbl in enumerate(labels):
                    groups.setdefault(lbl, []).append(names[i])
                res = {f"Groupe {g+1}": (", ".join(members), "") for g, members in sorted(groups.items())}
                res["Méthode"] = (method, "")
                res["Nb points"] = (str(len(names)), "")
                concl = [("info", f"CAH avec méthode {method}")]
                for g, members in sorted(groups.items()):
                    concl.append(("info", f"Groupe {g+1} : {', '.join(members)}"))
                rp.show_results(res, concl)
            else:
                rp.show_results({"Méthode": (method,""), "Points": (str(len(names)),"")},
                                  [("info","Lisez le dendrogramme pour choisir le nombre de groupes k")])
            self.tabs.addTab(rp, "✅ Résultats")
        except Exception as e:
            QMessageBox.critical(self,"Erreur",str(e))
