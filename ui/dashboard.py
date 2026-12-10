import os
from datetime import datetime

import psutil
from PySide6.QtCore import Qt, QTimer, QThread, Signal, QUrl, QEvent
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QGridLayout, QFrame, QStackedWidget, QScrollArea,
    QFileDialog, QMessageBox, QProgressBar, QTextEdit, QComboBox
)

from core.security import (
    check_antivirus, check_firewall, get_threat_history,
    update_defender, quick_scan, full_scan, open_windows_security
)
from core.scanner import scan_folder
from core.system_monitor import get_system_status
from core.logger import write_log, read_logs

try:
    from ui.spider import Spider
except Exception:
    Spider = None

try:
    from ui.promo import PromoPage
except Exception:
    PromoPage = None


class TaskThread(QThread):
    succeeded = Signal(object)
    failed = Signal(str)

    def __init__(self, function, *args, parent=None):
        super().__init__(parent)
        self.function = function
        self.args = args

    def run(self):
        try:
            result = self.function(*self.args)
            self.succeeded.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))


class SpiderDashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SPIDER PROJECT | Advanced Security Center")
        self.setMinimumSize(1050, 700)
        self.resize(1320, 850)
        self.workers = []
        self.metric_labels = {}
        self._build_style()
        self._build_ui()
        self._refresh_metrics()

        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self._refresh_metrics)
        self.monitor_timer.start(2000)

        self.log("SPIDER PROJECT 2.0 initialized.")

    def _build_style(self):
        self.setStyleSheet("""
            QMainWindow, QWidget#Root { background:#08090e; color:#ececf2;
                font-family:'Segoe UI'; font-size:13px; }
            QFrame#Sidebar { background:#0d0f16; border-right:1px solid #29202a; }
            QFrame#Panel { background:#11141d; border:1px solid #292d39;
                border-radius:14px; }
            QLabel#Brand { color:#ff354b; font-size:25px; font-weight:900;
                letter-spacing:3px; }
            QLabel#PageTitle { color:#ff4054; font-size:25px; font-weight:800; }
            QLabel#Muted { color:#9295a3; }
            QLabel#Metric { color:#ff465a; font-size:27px; font-weight:800; }
            QPushButton { background:#191c27; color:#eeeef3;
                border:1px solid #34303c; border-radius:9px;
                padding:11px 13px; text-align:left; }
            QPushButton:hover { background:#291923; border-color:#ff4054; }
            QPushButton#Primary { background:#b71932; border:1px solid #ed3049;
                color:white; font-weight:700; }
            QPushButton#Primary:hover { background:#e32945; }
            QPushButton#Nav { background:transparent; border:0;
                padding:13px 12px; text-align:left; }
            QPushButton#Nav:checked { background:#24151d;
                border-left:3px solid #ff4054; color:#ff6676; }
            QProgressBar { background:#20232e; border:0; border-radius:5px;
                height:10px; color:transparent; }
            QProgressBar::chunk { background:#e32b45; border-radius:5px; }
            QTextEdit { background:#090b11; color:#c5c7d1;
                border:1px solid #292d39; border-radius:9px; padding:8px; }
            QComboBox { background:#171a24; border:1px solid #34303c;
                border-radius:7px; padding:8px; }
            QScrollArea { border:0; background:transparent; }
        """)

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(235)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 25, 16, 18)
        side.setSpacing(9)

        brand = QLabel("SPIDER")
        brand.setAlignment(Qt.AlignCenter)
        sub = QLabel("ADVANCED SECURITY CENTER")
        sub.setObjectName("Muted")
        sub.setAlignment(Qt.AlignCenter)
        side.addWidget(brand)
        side.addWidget(sub)
        side.addSpacing(25)

        self.nav_buttons = []
        nav_items = [
            ("⌂   OVERVIEW", 0),
            ("◉   DEFENDER CONTROL", 1),
            ("⌕   FILE INSPECTOR", 2),
            ("▣   SYSTEM MONITOR", 3),
            ("▤   ACTIVITY LOG", 4),
            ("⚙   SETTINGS", 5),
        ]
        for text, index in nav_items:
            button = QPushButton(text)
            button.setObjectName("Nav")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self.show_page(i))
            side.addWidget(button)
            self.nav_buttons.append(button)

        side.addStretch()
        about = QPushButton("✦   ABOUT / PROJECTS")
        about.clicked.connect(self.show_promo)
        side.addWidget(about)
        version = QLabel("SPIDER PROJECT  •  v2.0")
        version.setObjectName("Muted")
        version.setAlignment(Qt.AlignCenter)
        side.addWidget(version)
        outer.addWidget(sidebar)

        self.stack = QStackedWidget()
        outer.addWidget(self.stack, 1)

        self.pages = [
            self._make_overview_page(),
            self._make_defender_page(),
            self._make_scanner_page(),
            self._make_monitor_page(),
            self._make_log_page(),
            self._make_settings_page(),
        ]
        for page in self.pages:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setWidget(page)
            self.stack.addWidget(scroll)

        self.show_page(0)

    def _page(self, title, subtitle):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(27, 24, 27, 26)
        layout.setSpacing(17)
        heading = QLabel(title)
        heading.setObjectName("PageTitle")
        desc = QLabel(subtitle)
        desc.setObjectName("Muted")
        layout.addWidget(heading)
        layout.addWidget(desc)
        return page, layout

    def _panel(self, title, description=None):
        frame = QFrame()
        frame.setObjectName("Panel")
        box = QVBoxLayout(frame)
        box.setContentsMargins(18, 16, 18, 16)
        box.setSpacing(9)
        heading = QLabel(title)
        heading.setStyleSheet("font-size:15px;font-weight:750;color:#ff5365;")
        box.addWidget(heading)
        if description:
            label = QLabel(description)
            label.setObjectName("Muted")
            label.setWordWrap(True)
            box.addWidget(label)
        return frame, box

    def _button(self, text, callback, primary=False):
        button = QPushButton(text)
        if primary:
            button.setObjectName("Primary")
        button.setMinimumHeight(43)
        button.clicked.connect(callback)
        return button

    def _make_overview_page(self):
        page, layout = self._page(
            "SPIDER COMMAND CENTER",
            "A single place to review protection, inspect files and monitor system health."
        )

        hero, hero_box = self._panel(
            "THE SPIDER IS WATCHING",
            "Security status and system telemetry at a glance."
        )
        row = QHBoxLayout()
        copy = QVBoxLayout()
        line = QLabel("SECURITY • VISIBILITY • CONTROL")
        line.setStyleSheet("color:#ff5365;font-size:17px;font-weight:800;")
        copy.addWidget(line)
        copy.addWidget(QLabel("Windows Defender tools, file inventory and system monitoring."))
        copy.addStretch()
        row.addLayout(copy, 2)
        if Spider:
            try:
                self.spider_widget = Spider()
                self.spider_widget.setMinimumSize(220, 190)
                row.addWidget(self.spider_widget, 1)
            except Exception:
                row.addWidget(QLabel("🕷"), 1)
        else:
            row.addWidget(QLabel("🕷"), 1)
        hero_box.addLayout(row)
        layout.addWidget(hero)

        metrics = QGridLayout()
        metrics.setSpacing(12)
        for col, (key, title) in enumerate([
            ("cpu", "CPU USAGE"), ("ram", "MEMORY USAGE"), ("disk", "SYSTEM DISK")
        ]):
            panel, box = self._panel(title)
            value = QLabel("--")
            value.setObjectName("Metric")
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(0)
            box.addWidget(value)
            box.addWidget(bar)
            self.metric_labels[key] = (value, bar)
            metrics.addWidget(panel, 0, col)
        layout.addLayout(metrics)

        actions, action_box = self._panel(
            "QUICK ACTIONS",
            "Sensitive operations ask for confirmation before they start."
        )
        grid = QGridLayout()
        grid.addWidget(self._button("Open Defender Control", lambda: self.show_page(1), True), 0, 0)
        grid.addWidget(self._button("Inspect a Folder", self.choose_folder), 0, 1)
        grid.addWidget(self._button("Refresh System Stats", self._refresh_metrics), 1, 0)
        grid.addWidget(self._button("Open Windows Security", self.open_security), 1, 1)
        action_box.addLayout(grid)
        layout.addWidget(actions)
        layout.addStretch()
        return page

    def _make_defender_page(self):
        page, layout = self._page(
            "DEFENDER CONTROL",
            "Read protection status, update security intelligence and request scans."
        )
        status_panel, status_box = self._panel(
            "WINDOWS SECURITY STATUS",
            "Status is read from Windows security cmdlets. A blank result can mean unsupported Windows edition, permissions, or unavailable Defender cmdlets."
        )
        self.defender_status = QTextEdit()
        self.defender_status.setReadOnly(True)
        self.defender_status.setMinimumHeight(170)
        self.defender_status.setPlaceholderText("Press Refresh Status to query Windows Defender.")
        status_box.addWidget(self.defender_status)
        buttons = QGridLayout()
        buttons.addWidget(self._button("↻  Refresh Status", self.refresh_defender, True), 0, 0)
        buttons.addWidget(self._button("⬇  Update Intelligence", self.request_update), 0, 1)
        buttons.addWidget(self._button("⌕  Quick Scan", self.request_quick_scan), 1, 0)
        buttons.addWidget(self._button("▣  Full Scan", self.request_full_scan), 1, 1)
        buttons.addWidget(self._button("Threat History", self.refresh_threats), 2, 0)
        buttons.addWidget(self._button("Open Windows Security", self.open_security), 2, 1)
        status_box.addLayout(buttons)
        layout.addWidget(status_panel)

        firewall, firewall_box = self._panel(
            "FIREWALL PROFILES",
            "The application displays firewall state; changes should be made in Windows Security."
        )
        self.firewall_status = QTextEdit()
        self.firewall_status.setReadOnly(True)
        self.firewall_status.setMaximumHeight(120)
        firewall_box.addWidget(self.firewall_status)
        firewall_box.addWidget(self._button("Refresh Firewall Status", self.refresh_firewall))
        layout.addWidget(firewall)
        layout.addStretch()
        return page

    def _make_scanner_page(self):
        page, layout = self._page(
            "FILE INSPECTOR",
            "Create a SHA-256 inventory of files in a folder you choose."
        )
        info, box = self._panel(
            "WHAT THIS SCANNER DOES",
            "It calculates SHA-256 hashes and lists readable files. This is not a malware verdict engine and it does not delete or quarantine files."
        )
        self.scan_summary = QLabel("No folder inspected in this session.")
        self.scan_summary.setWordWrap(True)
        box.addWidget(self.scan_summary)
        box.addWidget(self._button("Choose Folder and Inspect", self.choose_folder, True))
        layout.addWidget(info)
        results, results_box = self._panel("INSPECTION RESULTS")
        self.scan_results = QTextEdit()
        self.scan_results.setReadOnly(True)
        self.scan_results.setPlaceholderText("Results will appear here.")
        results_box.addWidget(self.scan_results)
        layout.addWidget(results, 1)
        return page

    def _make_monitor_page(self):
        page, layout = self._page(
            "SYSTEM MONITOR",
            "Live CPU, memory and disk usage sampled every two seconds."
        )
        grid = QGridLayout()
        for i, (key, title) in enumerate([
            ("cpu", "CPU"), ("ram", "MEMORY"), ("disk", "SYSTEM DISK")
        ]):
            panel, box = self._panel(title)
            value = QLabel("--")
            value.setObjectName("Metric")
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(0)
            box.addWidget(value)
            box.addWidget(bar)
            setattr(self, f"monitor_{key}_value", value)
            setattr(self, f"monitor_{key}_bar", bar)
            grid.addWidget(panel, 0, i)
        layout.addLayout(grid)
        panel, box = self._panel("SYSTEM DETAILS")
        self.system_details = QTextEdit()
        self.system_details.setReadOnly(True)
        self.system_details.setMaximumHeight(160)
        box.addWidget(self.system_details)
        box.addWidget(self._button("Refresh Now", self._refresh_metrics))
        layout.addWidget(panel)
        layout.addStretch()
        return page

    def _make_log_page(self):
        page, layout = self._page(
            "ACTIVITY LOG",
            "Recent application actions are also stored in spider_activity.jsonl."
        )
        panel, box = self._panel("RECENT EVENTS")
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        box.addWidget(self.log_view)
        row = QHBoxLayout()
        row.addWidget(self._button("Refresh Log", self.refresh_log))
        row.addWidget(self._button("Open Log File", self.open_log_file))
        box.addLayout(row)
        layout.addWidget(panel, 1)
        return page

    def _make_settings_page(self):
        page, layout = self._page(
            "SETTINGS",
            "Application preferences and safe system-management shortcuts."
        )
        panel, box = self._panel("APPLICATION")
        self.theme_label = QLabel("Theme: Dark / Red")
        box.addWidget(self.theme_label)
        box.addWidget(self._button("Open Windows Security Settings", self.open_security, True))
        box.addWidget(self._button("Open Project GitHub", lambda: QDesktopServices.openUrl(QUrl("https://github.com/myheartgotblacked-lgtm"))))
        layout.addWidget(panel)
        note, note_box = self._panel(
            "SECURITY DESIGN",
            "SPIDER PROJECT does not disable antivirus protection, tamper with security services, or silently change firewall settings. Use Windows Security for protection settings."
        )
        layout.addWidget(note)
        layout.addStretch()
        return page

    def show_page(self, index):
        self.stack.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
        if index == 4:
            self.refresh_log()
        if index == 1:
            self.refresh_defender()
            self.refresh_firewall()

    def log(self, message, level="INFO"):
        record = write_log(message, level)
        if hasattr(self, "log_view") and self.stack.currentIndex() == 4:
            self.refresh_log()
        return record

    def refresh_log(self):
        if not hasattr(self, "log_view"):
            return
        records = read_logs(200)
        lines = [
            f"[{r.get('time','')}] [{r.get('level','INFO')}] {r.get('message','')}"
            for r in records
        ]
        self.log_view.setPlainText("\n".join(lines) or "No activity recorded.")

    def open_log_file(self):
        from core.logger import LOG_PATH
        if LOG_PATH.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(LOG_PATH)))
        else:
            QMessageBox.information(self, "Activity Log", "No log file exists yet.")

    def _start_task(self, label, function, on_success, *args):
        self.log(f"{label} started.")
        self.statusBar().showMessage(f"{label} running...")
        worker = TaskThread(function, *args, parent=self)
        self.workers.append(worker)

        def success(result):
            self.log(f"{label} finished.")
            self.statusBar().showMessage(f"{label} finished.", 6000)
            on_success(result)

        def failure(message):
            self.log(f"{label} failed: {message}", "ERROR")
            self.statusBar().showMessage(f"{label} failed.", 6000)
            QMessageBox.warning(self, label, message)

        worker.succeeded.connect(success)
        worker.failed.connect(failure)
        worker.finished.connect(lambda w=worker: self._discard_worker(w))
        worker.start()

    def _discard_worker(self, worker):
        if worker in self.workers:
            self.workers.remove(worker)
        worker.deleteLater()

    def _format_data(self, value):
        if value is None:
            return "No data returned. Check that this is Windows and Defender cmdlets are available."
        return __import__("json").dumps(value, ensure_ascii=False, indent=2, default=str)

    def refresh_defender(self):
        self._start_task(
            "Defender status query", check_antivirus,
            lambda data: self.defender_status.setPlainText(self._format_data(data))
        )

    def refresh_firewall(self):
        self._start_task(
            "Firewall status query", check_firewall,
            lambda data: self.firewall_status.setPlainText(self._format_data(data))
        )

    def refresh_threats(self):
        self._start_task(
            "Threat history query", get_threat_history,
            lambda data: self.defender_status.setPlainText(
                "THREAT HISTORY\n\n" + self._format_data(data)
            )
        )

    def _confirm(self, title, text):
        return QMessageBox.question(
            self, title, text,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        ) == QMessageBox.Yes

    def request_update(self):
        if not self._confirm("Confirm Update", "Request a Windows Defender security intelligence update?"):
            return
        self._start_task(
            "Defender update", update_defender,
            lambda ok: QMessageBox.information(
                self, "Defender Update",
                "Update command completed. Refresh status to verify the signature version."
                if ok else "Update could not be started. Check Windows permissions and Defender status."
            )
        )

    def request_quick_scan(self):
        if not self._confirm("Confirm Quick Scan", "Start a Windows Defender quick scan?"):
            return
        self._start_task(
            "Quick scan request", quick_scan,
            lambda ok: QMessageBox.information(
                self, "Quick Scan",
                "Scan request was sent. Windows Defender may continue scanning in the background."
                if ok else "Quick scan could not be started."
            )
        )

    def request_full_scan(self):
        if not self._confirm("Confirm Full Scan", "A full scan can take a long time. Start it now?"):
            return
        self._start_task(
            "Full scan request", full_scan,
            lambda ok: QMessageBox.information(
                self, "Full Scan",
                "Scan request was sent. Windows Defender may continue scanning in the background."
                if ok else "Full scan could not be started."
            )
        )

    def open_security(self):
        if open_windows_security():
            self.log("Windows Security opened.")
        else:
            QMessageBox.warning(self, "Windows Security", "Could not open Windows Security on this system.")

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Choose a folder to inspect", os.path.expanduser("~")
        )
        if not folder:
            return
        self.show_page(2)
        self.scan_summary.setText(f"Inspecting: {folder}")
        self._start_task(
            "Folder SHA-256 inspection", scan_folder,
            lambda results: self._show_scan_results(folder, results),
            folder
        )

    def _show_scan_results(self, folder, results):
        results = results or []
        self.scan_summary.setText(
            f"Folder: {folder}\nReadable files hashed: {len(results)}\n"
            "Note: hashes are an inventory, not a malware detection result."
        )
        lines = []
        for item in results[:500]:
            lines.append(
                f"FILE: {item.get('file','')}\nSHA-256: {item.get('sha256','')}\n"
            )
        if len(results) > 500:
            lines.append(f"... {len(results) - 500} more files omitted from this view.")
        self.scan_results.setPlainText("\n".join(lines) or "No readable files found.")
        self.log(f"Folder inspection completed: {len(results)} files hashed.")

    def _refresh_metrics(self):
        try:
            status = get_system_status() or {}
            values = {
                "cpu": float(status.get("cpu", psutil.cpu_percent(None))),
                "ram": float(status.get("ram", psutil.virtual_memory().percent)),
                "disk": float(status.get("disk", psutil.disk_usage(os.path.abspath(os.sep)).percent)),
            }
            for key, value in values.items():
                value = max(0, min(100, value))
                if key in self.metric_labels:
                    label, bar = self.metric_labels[key]
                    label.setText(f"{value:.1f}%")
                    bar.setValue(int(value))
                monitor_value = getattr(self, f"monitor_{key}_value", None)
                monitor_bar = getattr(self, f"monitor_{key}_bar", None)
                if monitor_value:
                    monitor_value.setText(f"{value:.1f}%")
                    monitor_bar.setValue(int(value))
            if hasattr(self, "system_details"):
                self.system_details.setPlainText(
                    f"CPU cores: {psutil.cpu_count(logical=True)}\n"
                    f"Physical memory: {psutil.virtual_memory().total // (1024**3)} GB\n"
                    f"Boot time: {datetime.fromtimestamp(psutil.boot_time()).strftime('%Y-%m-%d %H:%M:%S')}"
                )
        except Exception as exc:
            self.log(f"System monitor error: {exc}", "ERROR")

    def show_promo(self):
        if PromoPage is None:
            QMessageBox.information(self, "SPIDER PROJECT", "Promo page is unavailable.")
            return
        dialog = PromoPage(self)
        dialog.exec()

    def closeEvent(self, event):
        event.ignore()
        self.hide()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.WindowStateChange and self.isMinimized():
            self.hide()
