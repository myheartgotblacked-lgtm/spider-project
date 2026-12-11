"""
SPIDER PROJECT - main dashboard window.
Designed and developed by Arian (ArianIsHere).
"""

from datetime import datetime
import os
import threading

from PySide6.QtCore import (
    QEasingCurve, QEvent, QFileSystemWatcher, QPropertyAnimation, Qt, QThread,
    QTimer, QUrl, Signal,
)
from PySide6.QtGui import QColor, QDesktopServices, QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QFileDialog, QFrame, QGraphicsOpacityEffect,
    QGridLayout, QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMessageBox, QPlainTextEdit,
    QProgressBar, QPushButton, QScrollArea, QStackedWidget, QTableWidget, QTableWidgetItem,
    QTabWidget, QTextEdit, QVBoxLayout, QWidget,
)

from core import audit, quarantine, scanner, security
from core.logger import clear_logs, read_logs, write_log
from core.paths import BLOCKLIST_PATH, LOG_PATH, REPORTS_DIR, ensure_dirs
from core.report import export_report
from core.settings import settings
from core.system_monitor import get_network_rate, get_system_details, get_system_status
from core.version import (
    APP_CODENAME, APP_NAME, APP_VERSION, AUTHOR, AUTHOR_HANDLE, COPYRIGHT, GITHUB_PROFILE,
    RELEASE_DATE, RELEASE_NOTES, RELEASES_URL, REPOSITORY,
)
from ui.theme import MUTED, OK, RISK_COLORS, STYLE, WARN, DANGER
from ui.widgets import CyberBackground, ScoreGauge, Sparkline, StatusChip, Toast

try:
    from ui.spider import Spider
except Exception:  # the dashboard still works without the animated spider
    Spider = None

try:
    from ui.promo import PromoPage
except Exception:
    PromoPage = None

QUEUED = Qt.ConnectionType.QueuedConnection
PARTIAL_DOWNLOAD = (".crdownload", ".part", ".partial", ".tmp", ".download", ".opdownload")


class TaskThread(QThread):
    """Runs a blocking function off the UI thread."""

    succeeded = Signal(object)
    failed = Signal(str)
    progress = Signal(int, int, str)

    def __init__(self, function, *args, with_progress=False, parent=None):
        super().__init__(parent)
        self.function = function
        self.args = args
        self.with_progress = with_progress
        self.cancel_event = threading.Event()

    def run(self):
        try:
            kwargs = {}
            if self.with_progress:
                kwargs = {"progress": self.progress.emit, "cancel": self.cancel_event}
            self.succeeded.emit(self.function(*self.args, **kwargs))
        except Exception as exc:  # report every failure to the UI
            self.failed.emit(str(exc) or exc.__class__.__name__)


class SpiderDashboard(QMainWindow):
    notify = Signal(str, str, bool)
    exit_requested = Signal()

    PAGES = [
        ("\u2302   OVERVIEW", "overview"),
        ("\u25c9   PROTECTION", "protection"),
        ("\u26a0   THREAT CENTER", "threats"),
        ("\u2315   SMART SCAN", "smart"),
        ("\u2622   QUARANTINE", "quarantine"),
        ("\u2637   SYSTEM AUDIT", "audit"),
        ("\u25a3   MONITOR", "monitor"),
        ("\u25a4   ACTIVITY LOG", "log"),
        ("\u2699   SETTINGS", "settings"),
        ("\u21bb   UPDATES && ABOUT", "updates"),
    ]

    def __init__(self, tray_available=True):
        super().__init__()
        self.tray_available = tray_available
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION} | Advanced Security Center - by {AUTHOR}")
        self.setMinimumSize(1100, 720)
        self.resize(1360, 880)
        self.workers = []
        self.status = None
        self.firewall = None
        self.scan_results = []
        self.defender_job = None
        self.audit_data = None
        self._busy = set()
        self._shut_down = False
        self._tray_hint_shown = False
        self._guard_known = set()
        self._guard_seen = set()

        self.setStyleSheet(STYLE)
        self._build_ui()
        self.toast = Toast(self.centralWidget())

        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self._refresh_metrics)
        self.monitor_timer.start(2000)
        self._refresh_metrics()

        self.scan_timer = QTimer(self)
        self.scan_timer.timeout.connect(self._poll_defender_scan)

        self.downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        self.watcher = QFileSystemWatcher(self)
        self.watcher.directoryChanged.connect(self._downloads_changed)
        self._guard_debounce = QTimer(self)
        self._guard_debounce.setSingleShot(True)
        self._guard_debounce.timeout.connect(self._check_downloads)
        self.set_downloads_guard(settings.get("downloads_guard"))

        QTimer.singleShot(1200, self.refresh_protection)
        self.log(f"{APP_NAME} v{APP_VERSION} dashboard ready.")

    # ------------------------------------------------------------ layout --

    def _build_ui(self):
        self.background = CyberBackground()
        self.background.setObjectName("Root")
        self.background.set_animated(settings.get("animations"))
        self.setCentralWidget(self.background)
        outer = QHBoxLayout(self.background)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(245)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 24, 16, 16)
        side.setSpacing(6)
        brand = QLabel("SPIDER")
        brand.setObjectName("Brand")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub = QLabel("ADVANCED SECURITY CENTER")
        sub.setObjectName("BrandSub")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side.addWidget(brand)
        side.addWidget(sub)
        side.addSpacing(18)

        self.nav_buttons = []
        for index, (text, _key) in enumerate(self.PAGES):
            button = QPushButton(text)
            button.setObjectName("Nav")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda _=False, i=index: self.show_page(i))
            side.addWidget(button)
            self.nav_buttons.append(button)
        side.addStretch()
        about = QPushButton("\u2726   ABOUT THE DEVELOPER")
        about.clicked.connect(self.show_promo)
        side.addWidget(about)
        credit = QLabel(f"v{APP_VERSION}  \u2022  created by {AUTHOR}")
        credit.setObjectName("Credit")
        credit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side.addWidget(credit)
        outer.addWidget(sidebar)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(18, 14, 18, 10)
        content_layout.setSpacing(12)

        topbar = QFrame()
        topbar.setObjectName("TopBar")
        top = QHBoxLayout(topbar)
        top.setContentsMargins(16, 8, 16, 8)
        self.protection_pill = QLabel("\u25cf  CHECKING PROTECTION...")
        self.protection_pill.setObjectName("StatusPill")
        self.guard_pill = QLabel("")
        self.guard_pill.setObjectName("StatusPill")
        self.clock_label = QLabel("--:--:--")
        self.clock_label.setStyleSheet("color:#c6c2cc;font-weight:700;letter-spacing:1px;")
        hint = QLabel(f"SPIDER SECURITY NETWORK  /  {os.environ.get('USERNAME') or os.environ.get('USER') or 'LOCAL'}")
        hint.setObjectName("Muted")
        top.addWidget(self.protection_pill)
        top.addWidget(self.guard_pill)
        top.addStretch()
        top.addWidget(hint)
        top.addSpacing(18)
        top.addWidget(self.clock_label)
        content_layout.addWidget(topbar)

        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack, 1)
        outer.addWidget(content, 1)

        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self._tick_clock)
        self.clock_timer.start(1000)
        self._tick_clock()

        builders = [
            self._make_overview_page, self._make_protection_page, self._make_threats_page,
            self._make_smart_scan_page, self._make_quarantine_page, self._make_audit_page,
            self._make_monitor_page, self._make_log_page, self._make_settings_page,
            self._make_updates_page,
        ]
        for build in builders:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            page = build()
            page.setObjectName("Page")
            scroll.setWidget(page)
            scroll.viewport().setAutoFillBackground(False)
            scroll.viewport().setStyleSheet("background:transparent;")
            self.stack.addWidget(scroll)
        self.show_page(0, animate=False)

    def _tick_clock(self):
        self.clock_label.setText(datetime.now().strftime("%H:%M:%S"))

    def _page(self, title, subtitle):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(15)
        heading = QLabel(title)
        heading.setObjectName("PageTitle")
        desc = QLabel(subtitle)
        desc.setObjectName("Muted")
        desc.setWordWrap(True)
        layout.addWidget(heading)
        layout.addWidget(desc)
        return page, layout

    def _panel(self, title, description=None, name="Panel"):
        frame = QFrame()
        frame.setObjectName(name)
        box = QVBoxLayout(frame)
        box.setContentsMargins(18, 15, 18, 15)
        box.setSpacing(9)
        if title:
            heading = QLabel(title)
            heading.setObjectName("PanelTitle")
            box.addWidget(heading)
        if description:
            label = QLabel(description)
            label.setObjectName("Muted")
            label.setWordWrap(True)
            box.addWidget(label)
        return frame, box

    def _button(self, text, callback, kind=None, tip=None):
        button = QPushButton(text)
        if kind:
            button.setObjectName(kind)
        button.setMinimumHeight(40)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        if tip:
            button.setToolTip(tip)
        button.clicked.connect(lambda _=False: callback())
        return button

    def _table(self, headers, stretch_col=None):
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        table.setWordWrap(False)
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        if stretch_col is not None:
            header.setSectionResizeMode(stretch_col, QHeaderView.ResizeMode.Stretch)
        table.setMinimumHeight(240)
        return table

    @staticmethod
    def _fill_table(table, rows, colors=None, keys=None):
        """Fill a table. `keys` are stored on column 0 so selection survives sorting."""
        table.setSortingEnabled(False)
        table.clearContents()
        table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                item = QTableWidgetItem()
                if isinstance(value, int) and not isinstance(value, bool):
                    item.setData(Qt.ItemDataRole.DisplayRole, value)
                else:
                    item.setText(str(value))
                item.setToolTip(str(value))
                if c == 0:
                    if colors and colors[r]:
                        item.setForeground(QColor(colors[r]))
                    if keys is not None:
                        item.setData(Qt.ItemDataRole.UserRole, keys[r])
                table.setItem(r, c, item)
        # keep the order we inserted (clicking a header still sorts)
        table.horizontalHeader().setSortIndicator(-1, Qt.SortOrder.AscendingOrder)
        table.setSortingEnabled(True)

    @staticmethod
    def _selected_key(table):
        rows = table.selectionModel().selectedRows() if table.selectionModel() else []
        if not rows:
            return None
        item = table.item(rows[0].row(), 0)
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _metric_card(self, title, color="#ff405b"):
        panel, box = self._panel(title)
        value = QLabel("--")
        value.setObjectName("Metric")
        spark = Sparkline(color)
        bar = QProgressBar()
        bar.setRange(0, 100)
        box.addWidget(value)
        box.addWidget(spark)
        box.addWidget(bar)
        return panel, (value, spark, bar)

    # ---------------------------------------------------------- overview --

    def _make_overview_page(self):
        page, layout = self._page(
            "SPIDER COMMAND CENTER",
            "Protection status, live telemetry and one-click security actions in one place.",
        )
        hero, hero_box = self._panel(None, name="HeroPanel")
        row = QHBoxLayout()
        left = QVBoxLayout()
        title = QLabel("THE SPIDER IS WATCHING")
        title.setStyleSheet("color:#ff5365;font-size:22px;font-weight:900;letter-spacing:2px;")
        self.overview_summary = QLabel("Reading Microsoft Defender status...")
        self.overview_summary.setWordWrap(True)
        self.overview_summary.setStyleSheet("color:#d8d5de;font-size:13px;")
        left.addWidget(title)
        left.addWidget(self.overview_summary)
        chips = QGridLayout()
        chips.setSpacing(8)
        self.chips = {}
        for i, (key, label) in enumerate([
            ("RealTimeProtectionEnabled", "REAL-TIME"), ("AntivirusEnabled", "ANTIVIRUS"),
            ("firewall", "FIREWALL"), ("IsTamperProtected", "TAMPER"),
            ("definitions", "DEFINITIONS"), ("guard", "DOWNLOADS GUARD"),
        ]):
            chip = StatusChip(label)
            self.chips[key] = chip
            chips.addWidget(chip, i // 2, i % 2)
        left.addLayout(chips)
        left.addStretch()
        row.addLayout(left, 3)
        if Spider:
            try:
                self.spider_widget = Spider()
                self.spider_widget.setMinimumSize(200, 220)
                row.addWidget(self.spider_widget, 2)
            except Exception:
                pass
        self.gauge = ScoreGauge()
        row.addWidget(self.gauge, 2)
        hero_box.addLayout(row)
        layout.addWidget(hero)

        metrics = QGridLayout()
        metrics.setSpacing(12)
        self.metric_cards = {}
        for col, (key, title, color) in enumerate([
            ("cpu", "CPU", "#ff405b"), ("ram", "MEMORY", "#ff7a59"),
            ("disk", "SYSTEM DISK", "#c770ff"), ("net", "NETWORK \u2193", "#4fc3ff"),
        ]):
            panel, widgets = self._metric_card(title, color)
            self.metric_cards[key] = widgets
            metrics.addWidget(panel, 0, col)
        layout.addLayout(metrics)

        actions, box = self._panel("QUICK ACTIONS", "Anything that changes your system asks first.")
        grid = QGridLayout()
        grid.setSpacing(10)
        buttons = [
            ("\u26a1  Defender Quick Scan", lambda: self.request_scan("quick"), "Primary"),
            ("\u2315  Smart Scan Downloads", self.scan_downloads, None),
            ("\U0001f4c1  Smart Scan a Folder", self.smart_scan_folder, None),
            ("\u2b07  Update Virus Definitions", self.request_update, None),
            ("\U0001f4c4  Export Security Report", self.export_full_report, None),
            ("\u21bb  Refresh Protection Status", self.refresh_protection, None),
        ]
        for i, (text, callback, kind) in enumerate(buttons):
            grid.addWidget(self._button(text, callback, kind), i // 3, i % 3)
        box.addLayout(grid)
        layout.addWidget(actions)
        layout.addStretch()
        return page

    # -------------------------------------------------------- protection --

    def _make_protection_page(self):
        page, layout = self._page(
            "PROTECTION",
            "Microsoft Defender engine status, scans, definition updates and firewall profiles.",
        )
        panel, box = self._panel("DEFENDER ENGINE")
        grid = QGridLayout()
        grid.setSpacing(8)
        self.engine_chips = {}
        for i, (key, label) in enumerate([
            ("AMServiceEnabled", "SERVICE"), ("AntivirusEnabled", "ANTIVIRUS"),
            ("RealTimeProtectionEnabled", "REAL-TIME"), ("BehaviorMonitorEnabled", "BEHAVIOUR"),
            ("IoavProtectionEnabled", "DOWNLOAD SCAN"), ("OnAccessProtectionEnabled", "ON-ACCESS"),
            ("AntispywareEnabled", "ANTISPYWARE"), ("IsTamperProtected", "TAMPER PROTECTION"),
            ("NISEnabled", "NETWORK INSPECTION"),
        ]):
            chip = StatusChip(label)
            self.engine_chips[key] = chip
            grid.addWidget(chip, i // 3, i % 3)
        box.addLayout(grid)
        self.engine_details = QLabel("Press Refresh to read Defender status.")
        self.engine_details.setObjectName("Muted")
        self.engine_details.setWordWrap(True)
        self.engine_details.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(self.engine_details)
        row = QHBoxLayout()
        row.addWidget(self._button("\u21bb  Refresh Status", self.refresh_protection, "Primary"))
        row.addWidget(self._button("\u2b07  Update Definitions", self.request_update))
        row.addWidget(self._button("Open Windows Security", self.open_security))
        box.addLayout(row)
        layout.addWidget(panel)

        panel, box = self._panel(
            "DEFENDER SCANS",
            "Scans run in the background - you can keep using SPIDER or hide it to the tray.",
        )
        grid = QGridLayout()
        grid.setSpacing(10)
        self.scan_buttons = [
            self._button("\u26a1  Quick Scan", lambda: self.request_scan("quick"), "Primary"),
            self._button("\u25a3  Full Scan", lambda: self.request_scan("full")),
            self._button("\U0001f4c4  Custom Scan: File", lambda: self.request_custom_scan(False)),
            self._button("\U0001f4c1  Custom Scan: Folder", lambda: self.request_custom_scan(True)),
        ]
        for i, button in enumerate(self.scan_buttons):
            grid.addWidget(button, i // 2, i % 2)
        box.addLayout(grid)
        box.addWidget(self._button(
            "\u23fb  Offline Scan (restarts the PC)", self.request_offline_scan, "Danger",
            "Microsoft Defender Offline restarts Windows and scans before malware can load.",
        ))
        self.defender_scan_label = QLabel("No Defender scan running.")
        self.defender_scan_label.setObjectName("Muted")
        self.defender_scan_bar = QProgressBar()
        self.defender_scan_bar.setRange(0, 1)
        self.defender_scan_bar.setValue(0)
        box.addWidget(self.defender_scan_label)
        box.addWidget(self.defender_scan_bar)
        layout.addWidget(panel)

        panel, box = self._panel(
            "FIREWALL PROFILES",
            "Shown read-only. Change firewall settings in Windows Security.",
        )
        self.firewall_table = self._table(["Profile", "State", "Default inbound"], 0)
        self.firewall_table.setMinimumHeight(140)
        box.addWidget(self.firewall_table)
        layout.addWidget(panel)
        layout.addStretch()
        return page

    # ----------------------------------------------------------- threats --

    def _make_threats_page(self):
        page, layout = self._page(
            "THREAT CENTER",
            "Everything Microsoft Defender has detected on this PC, plus an audit of Defender exclusions.",
        )
        panel, box = self._panel("DETECTED THREATS")
        self.threat_summary = QLabel("Not loaded yet.")
        self.threat_summary.setObjectName("Muted")
        box.addWidget(self.threat_summary)
        self.threat_table = self._table(["Severity", "Threat", "Status", "Detected", "Affected files"], 4)
        box.addWidget(self.threat_table)
        row = QHBoxLayout()
        row.addWidget(self._button("\u21bb  Refresh Threats", self.refresh_threats, "Primary"))
        row.addWidget(self._button("\u2716  Remove Active Threats", self.request_remove_threats, "Danger"))
        row.addWidget(self._button("Protection History", lambda: self.open_security("threat")))
        box.addLayout(row)
        layout.addWidget(panel)

        panel, box = self._panel(
            "DEFENDER EXCLUSIONS AUDIT",
            "Malware often adds itself to Defender exclusions. Anything here is NOT scanned. "
            "Remove unknown entries in Windows Security \u2192 Virus & threat protection \u2192 Exclusions.",
        )
        self.exclusion_note = QLabel("")
        self.exclusion_note.setWordWrap(True)
        box.addWidget(self.exclusion_note)
        self.exclusion_table = self._table(["Type", "Excluded value"], 1)
        self.exclusion_table.setMinimumHeight(150)
        box.addWidget(self.exclusion_table)
        box.addWidget(self._button("\u21bb  Audit Exclusions", self.refresh_exclusions))
        layout.addWidget(panel)
        layout.addStretch()
        return page

    # -------------------------------------------------------- smart scan --

    def _make_smart_scan_page(self):
        page, layout = self._page(
            "SMART SCAN",
            "SPIDER's own heuristic engine. It catches tricks that fool people: fake double extensions, "
            "hidden right-to-left names, programs disguised as documents, packed executables, dangerous "
            "script commands and hashes from your blocklist.",
        )
        panel, box = self._panel("SCAN TARGET")
        row = QHBoxLayout()
        self.smart_buttons = [
            self._button("\U0001f4c4  Scan a File", self.smart_scan_file),
            self._button("\U0001f4c1  Scan a Folder", self.smart_scan_folder, "Primary"),
            self._button("\u2b07  Scan Downloads", self.scan_downloads),
        ]
        for button in self.smart_buttons:
            row.addWidget(button)
        self.smart_cancel = self._button("\u25a0  Stop", self.cancel_smart_scan, "Danger")
        self.smart_cancel.setEnabled(False)
        row.addWidget(self.smart_cancel)
        box.addLayout(row)
        self.smart_progress = QProgressBar()
        self.smart_progress.setRange(0, 100)
        self.smart_progress.setValue(0)
        self.smart_status = QLabel("Choose a file or folder to analyse.")
        self.smart_status.setObjectName("Muted")
        self.smart_status.setWordWrap(True)
        box.addWidget(self.smart_progress)
        box.addWidget(self.smart_status)
        layout.addWidget(panel)

        panel, box = self._panel("RESULTS")
        filter_row = QHBoxLayout()
        self.smart_filter = QComboBox()
        self.smart_filter.addItems(["Flagged files only", "All files"])
        self.smart_filter.currentIndexChanged.connect(lambda _: self._render_scan_results())
        self.smart_counts = QLabel("")
        self.smart_counts.setObjectName("Muted")
        filter_row.addWidget(self.smart_filter)
        filter_row.addWidget(self.smart_counts, 1)
        box.addLayout(filter_row)
        self.smart_table = self._table(["Risk", "Score", "File", "Why", "SHA-256"], 3)
        self.smart_table.setMinimumHeight(300)
        self.smart_table.itemSelectionChanged.connect(self._show_selected_reasons)
        box.addWidget(self.smart_table)
        self.smart_detail = QLabel("Select a row to see full details.")
        self.smart_detail.setWordWrap(True)
        self.smart_detail.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.smart_detail.setStyleSheet("color:#cfccd6;padding:6px;")
        box.addWidget(self.smart_detail)
        grid = QGridLayout()
        grid.setSpacing(8)
        actions = [
            ("\u2622  Quarantine Selected", self.quarantine_selected, "Danger"),
            ("\u25c9  Defender Scan Selected", self.defender_scan_selected, None),
            ("\u270e  Check Digital Signature", self.check_selected_signature, None),
            ("\u29c9  Copy SHA-256", self.copy_selected_hash, None),
            ("\u26d4  Add Hash to Blocklist", self.block_selected_hash, None),
            ("\U0001f4c2  Open File Location", self.open_selected_location, None),
        ]
        for i, (text, callback, kind) in enumerate(actions):
            grid.addWidget(self._button(text, callback, kind), i // 3, i % 3)
        box.addLayout(grid)
        layout.addWidget(panel)
        layout.addStretch()
        return page

    # -------------------------------------------------------- quarantine --

    def _make_quarantine_page(self):
        page, layout = self._page(
            "QUARANTINE",
            "Isolated files are encoded so they cannot run. Restore a file only if you are sure it is safe.",
        )
        panel, box = self._panel("ISOLATED FILES")
        self.quarantine_table = self._table(["File", "Original location", "Reason", "Date"], 1)
        box.addWidget(self.quarantine_table)
        row = QHBoxLayout()
        row.addWidget(self._button("\u21bb  Refresh", self.refresh_quarantine))
        row.addWidget(self._button("\u21a9  Restore Selected", self.restore_selected))
        row.addWidget(self._button("\u2716  Delete Permanently", self.delete_selected, "Danger"))
        box.addLayout(row)
        layout.addWidget(panel)
        layout.addStretch()
        self.refresh_quarantine()
        return page

    # ------------------------------------------------------------- audit --

    def _make_audit_page(self):
        page, layout = self._page(
            "SYSTEM AUDIT",
            "A read-only look at what starts with Windows, which processes look out of place and which "
            "network ports are open. SPIDER never changes anything here.",
        )
        panel, box = self._panel(None)
        top = QHBoxLayout()
        top.addWidget(self._button("\u2637  Run System Audit", self.run_audit, "Primary"))
        top.addWidget(self._button("Open Task Manager", self.open_task_manager))
        self.audit_summary = QLabel("Audit not run yet.")
        self.audit_summary.setObjectName("Muted")
        top.addWidget(self.audit_summary, 1)
        box.addLayout(top)
        self.audit_tabs = QTabWidget()
        self.startup_table = self._table(["Name", "Source", "Command", "Warnings"], 2)
        self.process_table = self._table(["PID", "Process", "Path", "User", "Warnings"], 2)
        self.ports_table = self._table(["Port", "Address", "Process", "PID", "Exposure"], 2)
        self.audit_tabs.addTab(self.startup_table, "Startup programs")
        self.audit_tabs.addTab(self.process_table, "Suspicious processes")
        self.audit_tabs.addTab(self.ports_table, "Listening ports")
        self.audit_tabs.setMinimumHeight(380)
        box.addWidget(self.audit_tabs)
        layout.addWidget(panel)
        layout.addStretch()
        return page

    # ----------------------------------------------------------- monitor --

    def _make_monitor_page(self):
        page, layout = self._page("SYSTEM MONITOR", "Live CPU, memory, disk and network sampled every two seconds.")
        grid = QGridLayout()
        grid.setSpacing(12)
        self.monitor_cards = {}
        for i, (key, title, color) in enumerate([
            ("cpu", "CPU", "#ff405b"), ("ram", "MEMORY", "#ff7a59"),
            ("disk", "SYSTEM DISK", "#c770ff"), ("net", "NETWORK \u2193 / \u2191", "#4fc3ff"),
        ]):
            panel, widgets = self._metric_card(title, color)
            widgets[1].setMinimumHeight(90)
            self.monitor_cards[key] = widgets
            grid.addWidget(panel, i // 2, i % 2)
        layout.addLayout(grid)
        panel, box = self._panel("SYSTEM DETAILS")
        self.details_table = self._table(["Property", "Value"], 1)
        self.details_table.setMinimumHeight(260)
        box.addWidget(self.details_table)
        box.addWidget(self._button("\u21bb  Refresh Details", self._refresh_details))
        layout.addWidget(panel)
        layout.addStretch()
        self._refresh_details()
        return page

    # --------------------------------------------------------------- log --

    def _make_log_page(self):
        page, layout = self._page("ACTIVITY LOG", f"Stored in {LOG_PATH}")
        panel, box = self._panel("RECENT EVENTS")
        self.log_filter = QComboBox()
        self.log_filter.addItems(["All levels", "INFO", "WARN", "ERROR"])
        self.log_filter.currentIndexChanged.connect(lambda _: self.refresh_log())
        box.addWidget(self.log_filter)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMinimumHeight(420)
        box.addWidget(self.log_view)
        row = QHBoxLayout()
        row.addWidget(self._button("\u21bb  Refresh", self.refresh_log))
        row.addWidget(self._button("Open Log File", self.open_log_file))
        row.addWidget(self._button("\u2716  Clear Log", self.clear_log, "Danger"))
        box.addLayout(row)
        layout.addWidget(panel, 1)
        return page

    # ---------------------------------------------------------- settings --

    def _make_settings_page(self):
        page, layout = self._page("SETTINGS", "Preferences are saved automatically.")
        panel, box = self._panel("PROTECTION")
        self.guard_check = QCheckBox("Downloads Guard - analyse new files in Downloads automatically")
        self.guard_check.setChecked(bool(settings.get("downloads_guard")))
        self.guard_check.toggled.connect(lambda v: (settings.set("downloads_guard", v), self.set_downloads_guard(v)))
        notify_check = QCheckBox("Desktop notifications for alerts")
        notify_check.setChecked(bool(settings.get("notifications")))
        notify_check.toggled.connect(lambda v: settings.set("notifications", v))
        hidden_check = QCheckBox("Smart Scan skips hidden folders, node_modules and __pycache__")
        hidden_check.setChecked(bool(settings.get("skip_hidden_folders")))
        hidden_check.toggled.connect(lambda v: settings.set("skip_hidden_folders", v))
        size_row = QHBoxLayout()
        size_label = QLabel("Deep-analyse files up to")
        self.size_combo = QComboBox()
        sizes = [25, 50, 100, 250, 500]
        self.size_combo.addItems([f"{s} MB" for s in sizes])
        current = settings.get("max_analyze_mb")
        self.size_combo.setCurrentIndex(sizes.index(current) if current in sizes else 2)
        self.size_combo.currentIndexChanged.connect(lambda i: settings.set("max_analyze_mb", sizes[i]))
        size_row.addWidget(size_label)
        size_row.addWidget(self.size_combo)
        size_row.addStretch()
        for widget in (self.guard_check, notify_check, hidden_check):
            box.addWidget(widget)
        box.addLayout(size_row)
        layout.addWidget(panel)

        panel, box = self._panel("APPLICATION")
        tray_check = QCheckBox("Close button hides SPIDER to the system tray")
        tray_check.setChecked(bool(settings.get("close_to_tray")))
        tray_check.setEnabled(self.tray_available)
        tray_check.toggled.connect(lambda v: settings.set("close_to_tray", v))
        anim_check = QCheckBox("Animated background (turn off to save battery)")
        anim_check.setChecked(bool(settings.get("animations")))
        anim_check.toggled.connect(lambda v: (settings.set("animations", v), self.background.set_animated(v)))
        box.addWidget(tray_check)
        box.addWidget(anim_check)
        layout.addWidget(panel)

        panel, box = self._panel(
            "HASH BLOCKLIST",
            "Paste SHA-256 hashes (one per line). Smart Scan marks any matching file as Critical.",
        )
        self.blocklist_edit = QTextEdit()
        self.blocklist_edit.setMinimumHeight(140)
        self.blocklist_edit.setPlaceholderText("e2b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.blocklist_edit.setPlainText("\n".join(sorted(scanner.load_blocklist())))
        box.addWidget(self.blocklist_edit)
        box.addWidget(self._button("\U0001f4be  Save Blocklist", self.save_blocklist, "Primary"))
        layout.addWidget(panel)

        note, _ = self._panel(
            "SECURITY DESIGN",
            "SPIDER PROJECT never disables antivirus protection, never adds Defender exclusions and never "
            "changes firewall rules. Every action that changes something asks for confirmation first.",
        )
        layout.addWidget(note)
        layout.addStretch()
        return page

    # ----------------------------------------------------------- updates --

    def _make_updates_page(self):
        page, layout = self._page("UPDATES & ABOUT", "Version information, command line usage and release history.")
        panel, box = self._panel(None, name="HeroPanel")
        version = QLabel(f"{APP_NAME}  v{APP_VERSION}")
        version.setStyleSheet("color:#ff5365;font-size:26px;font-weight:900;")
        codename = QLabel(f"\u201c{APP_CODENAME}\u201d  \u2022  released {RELEASE_DATE}")
        codename.setObjectName("Muted")
        author = QLabel(f"Designed & developed by <b style='color:#ff8290'>{AUTHOR}</b> ({AUTHOR_HANDLE})")
        author.setTextFormat(Qt.TextFormat.RichText)
        copyright_label = QLabel(COPYRIGHT)
        copyright_label.setObjectName("Credit")
        box.addWidget(version)
        box.addWidget(codename)
        box.addWidget(author)
        box.addWidget(copyright_label)
        row = QHBoxLayout()
        row.addWidget(self._button("GitHub Releases", lambda: QDesktopServices.openUrl(QUrl(RELEASES_URL)), "Primary"))
        row.addWidget(self._button("Repository", lambda: QDesktopServices.openUrl(QUrl(REPOSITORY))))
        row.addWidget(self._button("Developer Profile", lambda: QDesktopServices.openUrl(QUrl(GITHUB_PROFILE))))
        box.addLayout(row)
        layout.addWidget(panel)

        panel, box = self._panel("COMMAND LINE (CMD)", "Open CMD in the SPIDER folder and run:")
        cli = QLabel(
            "python main.py --version\n"
            "python main.py --about\n"
            "python main.py --status\n"
            "python main.py --scan \"%USERPROFILE%\\Downloads\"\n"
            "python main.py --defender-scan quick\n"
            "python main.py --minimized"
        )
        cli.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        cli.setStyleSheet("font-family:Consolas,monospace;color:#ffb3bf;background:#090c13;"
                          "border:1px solid #38303b;border-radius:10px;padding:12px;")
        box.addWidget(cli)
        layout.addWidget(panel)

        for release in RELEASE_NOTES:
            panel, box = self._panel(f"VERSION {release['version']}  \u2022  {release['title']}",
                                     f"Published: {release['date']}")
            for change in release["changes"]:
                tag = change.split(":", 1)[0] if ":" in change[:9] else ""
                color = {"NEW": OK, "FIX": WARN, "UI": "#c770ff", "CLEANUP": MUTED}.get(tag, "#d7d4dc")
                item = QLabel(f"<span style='color:{color}'>\u2713</span>&nbsp; {change}")
                item.setTextFormat(Qt.TextFormat.RichText)
                item.setWordWrap(True)
                item.setStyleSheet("color:#d7d4dc;padding:2px;")
                box.addWidget(item)
            layout.addWidget(panel)
        layout.addStretch()
        return page

    # ------------------------------------------------------- navigation --

    def show_page(self, index, animate=True):
        if index < 0 or index >= self.stack.count():
            return
        self.stack.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
        key = self.PAGES[index][1]
        if key == "log":
            self.refresh_log()
        elif key == "threats" and self.threat_table.rowCount() == 0:
            self.refresh_threats()
            self.refresh_exclusions()
        elif key == "quarantine":
            self.refresh_quarantine()
        elif key == "audit" and self.audit_data is None:
            self.run_audit()
        if animate and settings.get("animations"):
            widget = self.stack.currentWidget()
            effect = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(effect)
            fade = QPropertyAnimation(effect, b"opacity", widget)
            fade.setDuration(260)
            fade.setStartValue(0.0)
            fade.setEndValue(1.0)
            fade.setEasingCurve(QEasingCurve.Type.OutCubic)
            fade.finished.connect(lambda w=widget: w.setGraphicsEffect(None))
            fade.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)

    def page_index(self, key):
        return next(i for i, (_t, k) in enumerate(self.PAGES) if k == key)

    # ----------------------------------------------------------- helpers --

    def log(self, message, level="INFO"):
        record = write_log(message, level)
        if self.stack.currentIndex() == self.page_index("log"):
            self.refresh_log()
        return record

    def flash(self, text, level="info"):
        self.toast.show_message(text, level)

    def alert(self, title, text, critical=False):
        if settings.get("notifications"):
            self.notify.emit(title, text, critical)

    def _confirm(self, title, text):
        box = QMessageBox(QMessageBox.Icon.Question, title, text,
                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, self)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        return box.exec() == QMessageBox.StandardButton.Yes

    def _start_task(self, label, function, on_success, *args, quiet=False, with_progress=False,
                    on_progress=None, on_done=None, key=None):
        if key and key in self._busy:
            self.flash(f"{label} is already running.", "warn")
            return None
        if key:
            self._busy.add(key)
        if not quiet:
            self.log(f"{label} started.")
        self.statusBar().showMessage(f"{label} running...")
        worker = TaskThread(function, *args, with_progress=with_progress, parent=self)
        self.workers.append(worker)

        def success(result):
            if not quiet:
                self.log(f"{label} finished.")
            self.statusBar().showMessage(f"{label} finished.", 5000)
            on_success(result)

        def failure(message):
            self.log(f"{label} failed: {message}", "ERROR")
            self.statusBar().showMessage(f"{label} failed.", 6000)
            if not quiet:
                self.flash(f"{label} failed: {message}", "error")

        def done():
            if key:
                self._busy.discard(key)
            if on_done:
                on_done()
            if worker in self.workers:
                self.workers.remove(worker)
            worker.deleteLater()

        worker.succeeded.connect(success, QUEUED)
        worker.failed.connect(failure, QUEUED)
        if on_progress:
            worker.progress.connect(on_progress, QUEUED)
        worker.finished.connect(done, QUEUED)
        worker.start()
        return worker

    # -------------------------------------------------------- protection --

    def refresh_protection(self):
        def fetch():
            result = {}
            try:
                result["status"] = security.get_defender_status()
            except security.SecurityError as exc:
                result["status_error"] = str(exc)
            try:
                result["firewall"] = security.get_firewall_profiles()
            except security.SecurityError as exc:
                result["firewall_error"] = str(exc)
            return result

        self._start_task("Protection status check", fetch, self._show_protection, key="protection")

    def _show_protection(self, result):
        self.status = result.get("status")
        self.firewall = result.get("firewall")
        status = self.status or {}
        for key, chip in self.engine_chips.items():
            chip.set_state(status.get(key) if self.status else None)
        for key in ("RealTimeProtectionEnabled", "AntivirusEnabled", "IsTamperProtected"):
            self.chips[key].set_state(status.get(key) if self.status else None)
        age = status.get("AntivirusSignatureAge")
        if isinstance(age, int):
            self.chips["definitions"].set_state(age <= 3, f"\u25cf {age} DAY{'S' if age != 1 else ''} OLD")
        else:
            self.chips["definitions"].set_state(None)
        if self.firewall:
            all_on = all(p["enabled"] for p in self.firewall)
            self.chips["firewall"].set_state(all_on, None if all_on else "\u25cf PARTLY OFF")
            self._fill_table(
                self.firewall_table,
                [(p["name"], "ON" if p["enabled"] else "OFF", p["inbound"]) for p in self.firewall],
                [OK if p["enabled"] else DANGER for p in self.firewall],
            )
        else:
            self.chips["firewall"].set_state(None)

        if self.status:
            self.engine_details.setText(
                f"Definitions: {status.get('AntivirusSignatureVersion', '-')} (updated "
                f"{status.get('AntivirusSignatureLastUpdated', '-')})   \u2022   Engine: "
                f"{status.get('AMEngineVersion', '-')}   \u2022   Product: {status.get('AMProductVersion', '-')}\n"
                f"Last quick scan: {status.get('QuickScanAge', '?')} day(s) ago   \u2022   "
                f"Last full scan: {status.get('FullScanAge', '?')} day(s) ago"
            )
        else:
            self.engine_details.setText(result.get("status_error", "Defender status unavailable."))

        score, issues = security.security_score(self.status, self.firewall)
        self.gauge.set_score(score if self.status else None)
        if not self.status:
            summary = result.get("status_error", "Microsoft Defender status is unavailable.")
            pill, color = "\u25cf  PROTECTION UNKNOWN", MUTED
        elif not issues:
            summary = "Everything looks great. All protection layers are active and up to date."
            pill, color = "\u25cf  FULLY PROTECTED", OK
        else:
            summary = "Attention needed:\n\u2022 " + "\n\u2022 ".join(issues[:5])
            pill, color = ("\u25cf  AT RISK", DANGER) if score < 50 else ("\u25cf  NEEDS ATTENTION", WARN)
        self.overview_summary.setText(summary)
        self.protection_pill.setText(pill)
        self.protection_pill.setStyleSheet(
            f"color:{color};background:#16121a;border:1px solid {color};border-radius:10px;"
            "padding:6px 12px;font-weight:800;"
        )
        if self.status and not status.get("RealTimeProtectionEnabled"):
            self.alert("SPIDER: Real-time protection is OFF", "Turn it back on in Windows Security.", True)

    def request_update(self):
        if not self._confirm("Update definitions", "Download the latest Microsoft Defender virus definitions now?"):
            return
        self.flash("Updating virus definitions... this can take a few minutes.")
        self._start_task("Definition update", security.update_signatures,
                         lambda _: (self.flash("Virus definitions updated.", "ok"), self.refresh_protection()),
                         key="update")

    def request_scan(self, kind, path=None):
        if self.defender_job is not None:
            self.flash(f"A {self.defender_job.label.lower()} is already running.", "warn")
            self.show_page(self.page_index("protection"))
            return
        names = {"quick": "quick scan", "full": "full scan (can take a long time)", "custom": "custom scan"}
        target = f"\n\nTarget: {path}" if path else ""
        if not self._confirm("Start Defender scan", f"Start a Microsoft Defender {names[kind]}?{target}"):
            return
        try:
            self.defender_job = security.DefenderScan(kind, path)
        except (security.SecurityError, ValueError) as exc:
            self.flash(str(exc), "error")
            self.log(f"Defender scan could not start: {exc}", "ERROR")
            return
        self.log(f"Defender {kind} scan started{(' on ' + path) if path else ''}.")
        self.defender_scan_bar.setRange(0, 0)
        for button in self.scan_buttons:
            button.setEnabled(False)
        self.scan_timer.start(1000)
        self._poll_defender_scan()
        self.show_page(self.page_index("protection"))

    def request_custom_scan(self, folder):
        if folder:
            path = QFileDialog.getExistingDirectory(self, "Choose a folder for Defender", os.path.expanduser("~"))
        else:
            path, _ = QFileDialog.getOpenFileName(self, "Choose a file for Defender", os.path.expanduser("~"))
        if path:
            self.request_scan("custom", os.path.normpath(path))

    def _poll_defender_scan(self):
        job = self.defender_job
        if job is None:
            self.scan_timer.stop()
            return
        result = job.poll()
        minutes, seconds = divmod(job.elapsed(), 60)
        if result is None:
            self.defender_scan_label.setText(f"{job.label} running... {minutes:02d}:{seconds:02d}")
            return
        ok, error = result
        self.scan_timer.stop()
        self.defender_job = None
        self.defender_scan_bar.setRange(0, 1)
        self.defender_scan_bar.setValue(1 if ok else 0)
        for button in self.scan_buttons:
            button.setEnabled(True)
        if ok:
            text = f"{job.label} finished in {minutes:02d}:{seconds:02d}."
            self.defender_scan_label.setText(text + " Check the Threat Center for results.")
            self.log(text)
            self.flash(text, "ok")
            self.alert("SPIDER: scan complete", text, False)
            self.refresh_threats()
            self.refresh_protection()
        else:
            self.defender_scan_label.setText(f"{job.label} failed: {error}")
            self.log(f"{job.label} failed: {error}", "ERROR")
            self.flash(f"{job.label} failed: {error}", "error")

    def request_offline_scan(self):
        if not self._confirm(
            "Offline scan",
            "Microsoft Defender Offline will RESTART your computer in about a minute and scan before Windows "
            "loads (about 15 minutes).\n\nSave all your work first. Continue?",
        ):
            return
        self._start_task("Offline scan scheduling", security.start_offline_scan,
                         lambda _: self.flash("Offline scan scheduled - Windows will restart shortly.", "warn"))

    def open_security(self, page=""):
        if security.open_windows_security(page):
            self.log("Windows Security opened.")
        else:
            self.flash("Windows Security is not available on this system.", "error")

    # ----------------------------------------------------------- threats --

    def refresh_threats(self):
        self._start_task("Threat history query", security.get_threats, self._show_threats, key="threats")

    def _show_threats(self, threats):
        active = [t for t in threats if t["active"]]
        severity_color = {"Severe": "#ff2847", "High": "#ff5a3c", "Moderate": WARN, "Low": "#e3d35b"}
        rows, colors = [], []
        for t in threats:
            state = "ACTIVE" if t["active"] else ("Removed / quarantined" if t["action_ok"] else "Resolved")
            if t["executed"]:
                state += " (was executed)"
            rows.append((t["severity"], t["name"], state, t["detected"], "; ".join(t["resources"]) or "-"))
            colors.append(severity_color.get(t["severity"], MUTED))
        self._fill_table(self.threat_table, rows, colors)
        if not threats:
            self.threat_summary.setText("\u2714  No threats have been detected on this PC.")
            self.threat_summary.setStyleSheet(f"color:{OK};font-weight:700;")
        else:
            self.threat_summary.setText(f"{len(threats)} detection(s) in history  \u2022  {len(active)} still active")
            self.threat_summary.setStyleSheet(f"color:{DANGER if active else WARN};font-weight:700;")
        if active:
            self.alert("SPIDER: active threats found", f"{len(active)} threat(s) need attention.", True)

    def request_remove_threats(self):
        if not self._confirm("Remove threats", "Ask Microsoft Defender to remove all ACTIVE threats now?"):
            return
        self._start_task("Threat removal", security.remove_active_threats,
                         lambda _: (self.flash("Defender removed the active threats.", "ok"), self.refresh_threats()),
                         key="remove")

    def refresh_exclusions(self):
        self._start_task("Exclusion audit", security.get_exclusions, self._show_exclusions, quiet=True)

    def _show_exclusions(self, data):
        items = data.get("items", [])
        self._fill_table(self.exclusion_table, [(i["type"], i["value"]) for i in items],
                         [WARN] * len(items))
        if data.get("admin_required"):
            self.exclusion_note.setText("\u26a0  Windows only shows exclusions to administrators. "
                                        "Run SPIDER as administrator to see them.")
            self.exclusion_note.setStyleSheet(f"color:{WARN};")
        elif items:
            self.exclusion_note.setText(f"\u26a0  {len(items)} exclusion(s) found - make sure you added them yourself.")
            self.exclusion_note.setStyleSheet(f"color:{WARN};font-weight:700;")
        else:
            self.exclusion_note.setText("\u2714  No Defender exclusions. Everything is being scanned.")
            self.exclusion_note.setStyleSheet(f"color:{OK};font-weight:700;")

    # -------------------------------------------------------- smart scan --

    def smart_scan_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose a file to analyse", os.path.expanduser("~"))
        if path:
            self.start_smart_scan(os.path.normpath(path))

    def smart_scan_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Choose a folder to analyse", os.path.expanduser("~"))
        if path:
            self.start_smart_scan(os.path.normpath(path))

    def scan_downloads(self):
        if os.path.isdir(self.downloads_dir):
            self.start_smart_scan(self.downloads_dir)
        else:
            self.flash("Downloads folder not found.", "error")

    def start_smart_scan(self, target):
        self.show_page(self.page_index("smart"))
        if "smart" in self._busy:
            self.flash("A Smart Scan is already running.", "warn")
            return
        self.smart_target = target
        self.smart_progress.setRange(0, 0)
        self.smart_status.setText(f"Collecting files in {target} ...")
        for button in self.smart_buttons:
            button.setEnabled(False)
        self.smart_cancel.setEnabled(True)

        def run(progress=None, cancel=None):
            return scanner.scan_path(target, progress=progress, cancel=cancel,
                                     max_analyze_mb=settings.get("max_analyze_mb"),
                                     skip_hidden=settings.get("skip_hidden_folders"))

        self.smart_worker = self._start_task(
            "Smart Scan", run, self._smart_scan_done, with_progress=True,
            on_progress=self._smart_progress, on_done=self._smart_scan_finished, key="smart",
        )

    def _smart_progress(self, done, total, current):
        self.smart_progress.setRange(0, max(1, total))
        self.smart_progress.setValue(done)
        self.smart_status.setText(f"{done} / {total}   \u2022   {current}")

    def cancel_smart_scan(self):
        worker = getattr(self, "smart_worker", None)
        if worker:
            worker.cancel_event.set()
            self.smart_status.setText("Stopping...")

    def _smart_scan_finished(self):
        self.smart_progress.setRange(0, 100)
        self.smart_progress.setValue(100)
        for button in self.smart_buttons:
            button.setEnabled(True)
        self.smart_cancel.setEnabled(False)
        self.smart_worker = None

    def _smart_scan_done(self, results):
        self.scan_results = results
        flagged = [r for r in results if r["score"] >= 25]
        stopped = self.smart_worker and self.smart_worker.cancel_event.is_set()
        text = (f"{'Stopped' if stopped else 'Finished'}: {len(results)} file(s) analysed in "
                f"{self.smart_target}  \u2022  {len(flagged)} suspicious or worse.")
        self.smart_status.setText(text)
        self.log(text, "WARN" if flagged else "INFO")
        self.flash(text, "warn" if flagged else "ok")
        if flagged:
            self.alert("SPIDER Smart Scan", f"{len(flagged)} suspicious file(s) found.", True)
        self._render_scan_results()

    def _visible_results(self):
        if self.smart_filter.currentIndex() == 0:
            return [r for r in self.scan_results if r["score"] > 0]
        return list(self.scan_results)

    def _render_scan_results(self):
        rows, colors = [], []
        self._rendered_results = self._visible_results()[:3000]
        for r in self._rendered_results:
            rows.append((r["level"], r["score"], r["file"], "; ".join(r["reasons"]) or "-", r["sha256"] or "-"))
            colors.append(RISK_COLORS.get(r["level"], MUTED))
        self._fill_table(self.smart_table, rows, colors, keys=list(range(len(rows))))
        counts = {}
        for r in self.scan_results:
            counts[r["level"]] = counts.get(r["level"], 0) + 1
        self.smart_counts.setText("   ".join(f"{k}: {v}" for k, v in sorted(counts.items())))

    def _selected_result(self, quiet=False):
        index = self._selected_key(self.smart_table)
        results = getattr(self, "_rendered_results", [])
        if index is None or index >= len(results):
            if not quiet:
                self.flash("Select a file in the results first.", "warn")
            return None
        return results[index]

    def _show_selected_reasons(self):
        r = self._selected_result(quiet=True)
        if not r:
            return
        reasons = "\n".join(f"  \u2022 {x}" for x in r["reasons"]) or "  \u2022 Nothing suspicious found."
        self.smart_detail.setText(
            f"<b style='color:{RISK_COLORS.get(r['level'], MUTED)}'>{r['level'].upper()} ({r['score']}/100)</b>"
            f" &nbsp; {r['file']}<br><span style='color:#9298a8'>Size: {r['size']:,} bytes &nbsp; SHA-256: "
            f"{r['sha256']}</span><br>" + reasons.replace("\n", "<br>")
        )

    def quarantine_selected(self):
        r = self._selected_result()
        if not r:
            return
        if not self._confirm("Quarantine", f"Move this file into SPIDER quarantine?\n\n{r['file']}"):
            return
        try:
            quarantine.quarantine_file(r["file"], "; ".join(r["reasons"])[:300], r["sha256"])
        except (OSError, FileNotFoundError) as exc:
            self.flash(f"Could not quarantine: {exc}", "error")
            self.log(f"Quarantine failed for {r['file']}: {exc}", "ERROR")
            return
        self.log(f"File quarantined: {r['file']}", "WARN")
        self.flash("File moved to quarantine.", "ok")
        self.scan_results = [x for x in self.scan_results if x["file"] != r["file"]]
        self._render_scan_results()
        self.refresh_quarantine()

    def defender_scan_selected(self):
        r = self._selected_result()
        if r:
            self.request_scan("custom", r["file"])

    def check_selected_signature(self):
        r = self._selected_result()
        if not r:
            return
        self._start_task(
            "Signature check", security.check_signature,
            lambda s: QMessageBox.information(
                self, "Digital signature",
                f"{r['name']}\n\nStatus: {s['status']}\nSigner: {s['signer']}\n\n"
                + ("A valid signature means the publisher is verified." if s["status"] == "Valid"
                   else "Unsigned or invalid programs deserve extra caution."),
            ),
            r["file"],
        )

    def copy_selected_hash(self):
        r = self._selected_result()
        if r and r["sha256"]:
            QGuiApplication.clipboard().setText(r["sha256"])
            self.flash("SHA-256 copied to the clipboard.", "ok")

    def block_selected_hash(self):
        r = self._selected_result()
        if not r or not r["sha256"]:
            return
        current = scanner.load_blocklist()
        current.add(r["sha256"])
        scanner.save_blocklist("\n".join(current))
        self.blocklist_edit.setPlainText("\n".join(sorted(current)))
        self.log(f"Hash added to blocklist: {r['sha256']}")
        self.flash("Hash added to your blocklist.", "ok")

    def open_selected_location(self):
        r = self._selected_result()
        if r:
            self._reveal(r["file"])

    @staticmethod
    def _reveal(path):
        if os.name == "nt" and os.path.exists(path):
            import subprocess
            subprocess.Popen(["explorer.exe", "/select,", os.path.normpath(path)])
        else:
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(path)))

    # -------------------------------------------------------- quarantine --

    def refresh_quarantine(self):
        self._quarantine_entries = quarantine.list_entries()
        if hasattr(self, "quarantine_table"):
            self._fill_table(
                self.quarantine_table,
                [(e["name"], e["original"], e.get("reason") or "-", e["date"]) for e in self._quarantine_entries],
                [DANGER] * len(self._quarantine_entries),
                keys=[e["id"] for e in self._quarantine_entries],
            )

    def _selected_quarantine(self):
        entry_id = self._selected_key(self.quarantine_table)
        entry = next((e for e in self._quarantine_entries if e["id"] == entry_id), None)
        if entry is None:
            self.flash("Select a quarantined file first.", "warn")
        return entry

    def restore_selected(self):
        entry = self._selected_quarantine()
        if not entry or not self._confirm(
            "Restore file", f"Restore this file? Only do this if you are sure it is safe.\n\n{entry['original']}"
        ):
            return
        try:
            target = quarantine.restore_entry(entry["id"])
        except (OSError, KeyError) as exc:
            self.flash(f"Restore failed: {exc}", "error")
            return
        self.log(f"File restored from quarantine: {target}", "WARN")
        self.flash("File restored.", "ok")
        self.refresh_quarantine()

    def delete_selected(self):
        entry = self._selected_quarantine()
        if not entry or not self._confirm("Delete permanently", f"Permanently delete {entry['name']}?"):
            return
        quarantine.delete_entry(entry["id"])
        self.log(f"Quarantined file deleted: {entry['name']}")
        self.flash("File deleted permanently.", "ok")
        self.refresh_quarantine()

    # ------------------------------------------------------------- audit --

    def run_audit(self):
        self.audit_summary.setText("Auditing startup programs, processes and ports...")
        self._start_task("System audit", audit.full_audit, self._show_audit, key="audit")

    def _show_audit(self, data):
        self.audit_data = data
        startup = data["startup"]
        self._fill_table(
            self.startup_table,
            [(s["name"], s["source"], s["command"], ", ".join(s["flags"]) or "-") for s in startup],
            [WARN if s["flags"] else OK for s in startup],
        )
        procs = data["processes"]
        self._fill_table(
            self.process_table,
            [(p["pid"], p["name"], p["exe"], p["user"], ", ".join(p["flags"])) for p in procs],
            [DANGER] * len(procs),
        )
        ports = data["ports"]
        items = ports.get("items", [])
        self._fill_table(
            self.ports_table,
            [(p["port"], p["address"], p["process"], p["pid"], "All networks" if p["exposed"] else "Local only")
             for p in items],
            [WARN if p["exposed"] else OK for p in items],
        )
        flagged_startup = sum(1 for s in startup if s["flags"])
        note = " (run as administrator to see all ports)" if ports.get("admin_required") else ""
        self.audit_summary.setText(
            f"{len(startup)} startup item(s), {flagged_startup} with warnings  \u2022  "
            f"{len(procs)} suspicious process(es)  \u2022  {len(items)} listening port(s){note}"
        )

    def open_task_manager(self):
        if os.name == "nt":
            import subprocess
            subprocess.Popen(["taskmgr.exe"])

    # ----------------------------------------------------------- monitor --

    def _refresh_metrics(self):
        try:
            status = get_system_status()
            down, up = get_network_rate()
        except Exception as exc:
            self.statusBar().showMessage(f"System monitor error: {exc}", 4000)
            return
        for key in ("cpu", "ram", "disk"):
            value = status.get(key)
            if value is None:
                continue
            value = max(0.0, min(100.0, float(value)))
            for cards in (self.metric_cards, self.monitor_cards):
                label, spark, bar = cards[key]
                label.setText(f"{value:.1f}%")
                spark.push(value)
                bar.setValue(int(value))
        for cards, text in ((self.metric_cards, self._rate(down)),
                            (self.monitor_cards, f"{self._rate(down)} / {self._rate(up)}")):
            label, spark, bar = cards["net"]
            label.setText(text)
            spark.maximum = 512
            spark.push(down)
            bar.setValue(int(min(100, down / 50)))

    @staticmethod
    def _rate(kbps):
        return f"{kbps / 1024:.1f} MB/s" if kbps >= 1024 else f"{kbps:.0f} KB/s"

    def _refresh_details(self):
        try:
            details = get_system_details()
        except Exception as exc:
            details = {"Error": str(exc)}
        details["SPIDER version"] = f"{APP_VERSION} by {AUTHOR}"
        self._fill_table(self.details_table, list(details.items()))

    # --------------------------------------------------- downloads guard --

    def set_downloads_guard(self, enabled):
        watched = self.watcher.directories()
        if watched:
            self.watcher.removePaths(watched)
        active = bool(enabled) and os.path.isdir(self.downloads_dir)
        if active:
            self._guard_known = self._list_downloads()
            self.watcher.addPath(self.downloads_dir)
        self.guard_pill.setText("\U0001f6e1  DOWNLOADS GUARD ON" if active else "\U0001f6e1  GUARD OFF")
        color = OK if active else MUTED
        self.guard_pill.setStyleSheet(f"color:{color};background:#16121a;border:1px solid {color};"
                                      "border-radius:10px;padding:6px 12px;font-weight:800;")
        self.chips["guard"].set_state(active)
        self.log(f"Downloads Guard {'enabled' if active else 'disabled'}.")

    def _list_downloads(self):
        try:
            return {os.path.join(self.downloads_dir, n) for n in os.listdir(self.downloads_dir)}
        except OSError:
            return set()

    def _downloads_changed(self, _path):
        self._guard_debounce.start(2500)

    def _check_downloads(self):
        current = self._list_downloads()
        new = [p for p in current - self._guard_known
               if os.path.isfile(p) and not p.lower().endswith(PARTIAL_DOWNLOAD) and p not in self._guard_seen]
        self._guard_known = current
        for path in new:
            self._guard_seen.add(path)
            self._start_task(
                "Downloads Guard check", scanner.analyze_file,
                self._guard_result, path, scanner.load_blocklist(), settings.get("max_analyze_mb"), quiet=True,
            )

    def _guard_result(self, result):
        if result["score"] >= 25:
            text = f"{result['name']} looks {result['level'].lower()}: " + (result["reasons"][0] if result["reasons"] else "")
            self.log(f"Downloads Guard: {result['file']} - {result['level']} ({result['score']})", "WARN")
            self.alert("SPIDER Downloads Guard", text, True)
            self.flash("\U0001f6e1 " + text, "error")
            self.scan_results = [result] + [r for r in self.scan_results if r["file"] != result["file"]]
            self.smart_target = self.downloads_dir
            self._render_scan_results()
        else:
            self.log(f"Downloads Guard: {result['name']} looks clean.")

    # -------------------------------------------------------- log/report --

    def refresh_log(self):
        level = self.log_filter.currentText()
        records = read_logs(400, None if level == "All levels" else level)
        lines = [f"[{r.get('time', '')}] [{r.get('level', 'INFO'):<5}] {r.get('message', '')}" for r in records]
        self.log_view.setPlainText("\n".join(lines) or "No activity recorded.")
        self.log_view.verticalScrollBar().setValue(self.log_view.verticalScrollBar().maximum())

    def open_log_file(self):
        if LOG_PATH.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(LOG_PATH)))
        else:
            self.flash("No log file exists yet.", "warn")

    def clear_log(self):
        if self._confirm("Clear log", "Delete all activity log entries?"):
            clear_logs()
            self.log("Activity log cleared.")
            self.refresh_log()

    def save_blocklist(self):
        try:
            count = scanner.save_blocklist(self.blocklist_edit.toPlainText())
        except OSError as exc:
            self.flash(f"Could not save: {exc}", "error")
            return
        self.blocklist_edit.setPlainText("\n".join(sorted(scanner.load_blocklist())))
        self.log(f"Blocklist saved ({count} hashes) to {BLOCKLIST_PATH}.")
        self.flash(f"Blocklist saved - {count} hash(es).", "ok")

    def export_full_report(self):
        ensure_dirs()
        default = str(REPORTS_DIR / f"spider_report_{datetime.now():%Y%m%d_%H%M}.html")
        path, _ = QFileDialog.getSaveFileName(self, "Export security report", default,
                                              "HTML report (*.html);;JSON data (*.json)")
        if not path:
            return
        scan = self.scan_results
        audit_data = self.audit_data

        def build():
            report = security.get_security_report() if security.IS_WINDOWS else {"score": 0, "issues": ["Not Windows."]}
            report["scan"] = scan
            report["audit"] = audit_data or audit.full_audit()
            return export_report(path, report)

        self._start_task("Report export", build,
                         lambda p: (self.flash("Report saved.", "ok"),
                                    QDesktopServices.openUrl(QUrl.fromLocalFile(str(p)))),
                         key="report")

    # ------------------------------------------------------------ window --

    def show_promo(self):
        if PromoPage is None:
            self.flash("About page is unavailable.", "warn")
            return
        PromoPage(self).exec()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.toast.isVisible():
            parent = self.toast.parentWidget()
            self.toast.move(parent.width() - self.toast.width() - 24, parent.height() - self.toast.height() - 36)

    def closeEvent(self, event):
        if self.tray_available and settings.get("close_to_tray") and not self._shut_down:
            event.ignore()
            self.hide()
            if not self._tray_hint_shown:
                self._tray_hint_shown = True
                self.alert(APP_NAME, "SPIDER keeps running in the tray. Right-click the tray icon to exit.")
            return
        event.accept()
        self.exit_requested.emit()

    def changeEvent(self, event):
        super().changeEvent(event)
        if (event.type() == QEvent.Type.WindowStateChange and self.isMinimized()
                and self.tray_available and settings.get("close_to_tray")):
            QTimer.singleShot(0, self.hide)

    def shutdown(self):
        """Stop timers and background threads cleanly (safe to call twice)."""
        if self._shut_down:
            return
        self._shut_down = True
        for timer in (self.monitor_timer, self.scan_timer, self.clock_timer):
            timer.stop()
        for worker in list(self.workers):
            worker.cancel_event.set()
        for worker in list(self.workers):
            worker.wait(2500)
        write_log(f"{APP_NAME} v{APP_VERSION} closed.")
