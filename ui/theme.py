"""SPIDER PROJECT colour palette and Qt stylesheet.  Author: Arian"""

ACCENT = "#ff3e58"
ACCENT_DARK = "#8e142d"
OK = "#2fd67b"
WARN = "#ffb547"
DANGER = "#ff3e58"
MUTED = "#9298a8"

RISK_COLORS = {
    "Critical": "#ff2847", "High": "#ff5a3c", "Suspicious": "#ffb547",
    "Low": "#e3d35b", "Clean": "#2fd67b", "Unreadable": "#7c8092",
}

STYLE = """
QMainWindow, QWidget#Root { background:transparent; color:#f2f2f6;
    font-family:'Segoe UI','Vazirmatn',sans-serif; font-size:13px; }
QFrame#Sidebar { background:rgba(9,11,17,246); border-right:1px solid #3b1722; }
QFrame#TopBar { background:rgba(13,15,23,238); border:1px solid #321923; border-radius:12px; }
QFrame#Panel { background:rgba(17,20,30,240); border:1px solid #38212b; border-radius:16px; }
QFrame#Panel:hover { border:1px solid #8e263b; }
QFrame#HeroPanel { background:qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(40,10,20,240),
    stop:1 rgba(14,16,25,240)); border:1px solid #5a1d2d; border-radius:18px; }
QLabel#Brand { color:#ff344e; font-size:30px; font-weight:900; letter-spacing:6px; }
QLabel#BrandSub { color:#9298a8; font-size:10px; letter-spacing:2px; }
QLabel#PageTitle { color:#ff5268; font-size:27px; font-weight:900; letter-spacing:1px; }
QLabel#PanelTitle { font-size:15px; font-weight:800; color:#ff5365; }
QLabel#Muted { color:#9298a8; }
QLabel#Metric { color:#ff5268; font-size:30px; font-weight:900; }
QLabel#StatusPill { color:#ff8290; background:#25121a; border:1px solid #672437;
    border-radius:10px; padding:6px 12px; font-weight:800; }
QLabel#Credit { color:#6e7282; font-size:10px; letter-spacing:1px; }
QPushButton { background:#171b26; color:#f0edf1; border:1px solid #39313e; border-radius:10px;
    padding:10px 14px; text-align:left; }
QPushButton:hover { background:#321823; border:1px solid #ff405b; color:white; }
QPushButton:pressed { background:#5a1728; }
QPushButton:disabled { color:#5d606c; border:1px solid #26252c; background:#12141b; }
QPushButton#Primary { background:qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #8e142d, stop:1 #d92748);
    border:1px solid #ff536a; color:white; font-weight:800; }
QPushButton#Primary:hover { background:#ed3152; border:1px solid #ff8a98; }
QPushButton#Danger { background:#3a0d16; border:1px solid #ff2847; color:#ffb3bf; font-weight:700; }
QPushButton#Danger:hover { background:#6b1022; color:white; }
QPushButton#Primary:disabled, QPushButton#Danger:disabled { background:#12141b; color:#5d606c;
    border:1px solid #26252c; }
QPushButton#Nav { background:transparent; border:1px solid transparent; border-radius:10px;
    padding:11px 12px; text-align:left; color:#b9bbc6; }
QPushButton#Nav:hover { background:#20131c; border:1px solid #4d1e2c; color:#fff; }
QPushButton#Nav:checked { background:#2b151f; border:1px solid #79253b; border-left:4px solid #ff405b;
    color:#ff8290; font-weight:800; }
QProgressBar { background:#242733; border:1px solid #34313c; border-radius:6px; height:11px;
    color:transparent; }
QProgressBar::chunk { background:qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #8e142d, stop:1 #ff405b);
    border-radius:5px; }
QTextEdit, QPlainTextEdit { background:#090c13; color:#d5d5df; border:1px solid #38303b;
    border-radius:11px; padding:8px; selection-background-color:#8f1c36; }
QLineEdit { background:#0d1018; border:1px solid #403440; border-radius:8px; padding:8px; color:#eee; }
QComboBox { color:#eee; background:#171a24; border:1px solid #403440; border-radius:8px; padding:7px 9px; }
QComboBox QAbstractItemView { background:#141720; color:#eee; selection-background-color:#76223a; }
QCheckBox { spacing:10px; color:#d8d6de; padding:4px 0; }
QCheckBox::indicator { width:38px; height:20px; border-radius:10px; background:#2a2d38; border:1px solid #444; }
QCheckBox::indicator:checked { background:#d92748; border:1px solid #ff6c80; }
QTableWidget { background:#090c13; alternate-background-color:#0e111a; color:#e0dee6;
    border:1px solid #38303b; border-radius:11px; gridline-color:#1f2029;
    selection-background-color:#5a1728; selection-color:white; }
QHeaderView::section { background:#1a1119; color:#ff8a9a; border:0; border-bottom:1px solid #3a1a24;
    padding:7px; font-weight:700; }
QTableCornerButton::section { background:#1a1119; border:0; }
QTabWidget::pane { border:0; }
QTabBar::tab { background:#141720; color:#b9bbc6; padding:9px 18px; border:1px solid #2e2732;
    border-bottom:0; border-top-left-radius:9px; border-top-right-radius:9px; margin-right:3px; }
QTabBar::tab:selected { background:#2b151f; color:#ff8290; border-color:#79253b; font-weight:700; }
QScrollArea, QStackedWidget, QWidget#Page { border:0; background:transparent; }
QScrollBar:vertical { background:#0b0d13; width:10px; margin:3px; border-radius:5px; }
QScrollBar::handle:vertical { background:#6d2638; min-height:28px; border-radius:5px; }
QScrollBar::handle:vertical:hover { background:#c02e4c; }
QScrollBar:horizontal { background:#0b0d13; height:10px; margin:3px; border-radius:5px; }
QScrollBar::handle:horizontal { background:#6d2638; min-width:28px; border-radius:5px; }
QScrollBar::add-line, QScrollBar::sub-line { width:0; height:0; }
QStatusBar { background:#090b11; color:#9da1af; border-top:1px solid #321923; }
QToolTip { background:#1a1119; color:#f0f0f0; border:1px solid #79253b; padding:6px; }
QMessageBox { background:#10121a; }
QMessageBox QLabel { color:#eee; }
QMessageBox QPushButton { min-width:80px; text-align:center; }
"""
