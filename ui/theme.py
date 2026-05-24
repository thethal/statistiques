from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt

def apply_theme(app):
    p = QPalette()
    p.setColor(QPalette.Window,          QColor(22, 22, 32))
    p.setColor(QPalette.WindowText,      QColor(210, 210, 225))
    p.setColor(QPalette.Base,            QColor(14, 14, 20))
    p.setColor(QPalette.AlternateBase,   QColor(28, 28, 42))
    p.setColor(QPalette.Text,            QColor(210, 210, 225))
    p.setColor(QPalette.Button,          QColor(38, 38, 58))
    p.setColor(QPalette.ButtonText,      QColor(210, 210, 225))
    p.setColor(QPalette.Highlight,       QColor(66, 110, 200))
    p.setColor(QPalette.HighlightedText, Qt.white)
    p.setColor(QPalette.ToolTipBase,     QColor(40, 40, 60))
    p.setColor(QPalette.ToolTipText,     QColor(210, 210, 225))
    app.setPalette(p)
    app.setStyleSheet("""
        QWidget { font-family:'Segoe UI',Arial,sans-serif; font-size:13px; }
        QMainWindow { background:#16161e; }
        QTreeWidget { background:#0e0e16; border:none; color:#d2d2e0; }
        QTreeWidget::item { padding:5px 4px; }
        QTreeWidget::item:hover { background:#22223a; }
        QTreeWidget::item:selected { background:#425ec8; color:white; }
        QTreeWidget::branch { background:#0e0e16; }
        QHeaderView::section { background:#1e1e30; color:#8888aa; padding:5px; border:none; font-weight:bold; font-size:11px; }
        QTableWidget { background:#10101a; alternate-background-color:#16162a; gridline-color:#22223a; border:1px solid #22223a; border-radius:4px; color:#d2d2e0; font-size:12px; }
        QTableWidget::item:selected { background:#2a3e6e; }
        QPushButton { background:#425ec8; color:white; border:none; padding:7px 16px; border-radius:5px; font-weight:bold; }
        QPushButton:hover { background:#5070d8; }
        QPushButton:pressed { background:#3050b8; }
        QPushButton#sec { background:#22223a; color:#9090b8; }
        QPushButton#sec:hover { background:#2e2e4a; color:#d2d2e0; }
        QPushButton#danger { background:#b03030; }
        QPushButton#danger:hover { background:#d04040; }
        QLineEdit,QSpinBox,QComboBox { background:#10101a; border:1px solid #2a2a44; border-radius:4px; padding:5px 8px; color:#d2d2e0; }
        QLineEdit:focus,QSpinBox:focus,QComboBox:focus { border:1px solid #425ec8; }
        QGroupBox { border:1px solid #22223a; border-radius:6px; margin-top:10px; padding:8px; color:#7880b0; font-weight:bold; }
        QGroupBox::title { subcontrol-origin:margin; subcontrol-position:top left; padding:0 6px; color:#6070c0; }
        QScrollBar:vertical { background:#0e0e16; width:7px; border-radius:3px; }
        QScrollBar::handle:vertical { background:#2a2a44; border-radius:3px; }
        QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical { height:0; }
        QTabWidget::pane { border:1px solid #22223a; border-radius:5px; background:#16161e; }
        QTabBar::tab { background:#0e0e16; color:#6868a0; padding:7px 14px; border:none; border-bottom:2px solid transparent; }
        QTabBar::tab:selected { color:#90aef0; border-bottom:2px solid #425ec8; }
        QTabBar::tab:hover { color:#d2d2e0; background:#14141e; }
        QComboBox QAbstractItemView { background:#16161e; border:1px solid #2a2a44; selection-background-color:#425ec8; }
        QLabel#title { font-size:17px; font-weight:bold; color:#90aef0; }
        QLabel#res_key { font-size:11px; color:#6868a0; font-weight:bold; }
        QLabel#res_val { font-size:17px; font-weight:bold; }
        QFrame#rescard { background:#12121e; border:1px solid #22223a; border-radius:6px; }
        QFrame#section { background:#10101a; border:1px solid #1e1e32; border-radius:5px; }
        QLabel#formula { color:#8fb0f0; font-size:13px; font-style:italic; padding:6px; background:#0a0a16; border-radius:4px; border:1px solid #1a1a30; }
        QLabel#concl_ok { color:#50d080; font-weight:bold; font-size:13px; }
        QLabel#concl_no { color:#e05050; font-weight:bold; font-size:13px; }
        QLabel#concl_info { color:#90aef0; font-size:12px; }
    """)
