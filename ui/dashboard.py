
import os
import sys
import traceback

from PySide6.QtWidgets import (
    QWidget, QMainWindow, QApplication,
    QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFrame, QScrollArea, QFileDialog,
    QMessageBox, QSizePolicy, QGraphicsOpacityEffect
)
from PySide6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QEvent
)
from PySide6.QtGui import QFont, QColor

import psutil

from core.security import (
    check_antivirus,
    update_defender,
    open_windows_security
)
from core.scanner import scan_folder
from core.system_monitor import get_system_status

try:
    from ui.spider import Spider
except ImportError:
    Spider = None

try:
    from ui.promo import PromoPage
except ImportError:
    PromoPage = None


class SpiderDashboard(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("SPIDER PROJECT")
        self.setMinimumSize(1000, 680)
        self.resize(1250, 800)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #08090d;
            }

            QWidget {
                color: #eeeeee;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QFrame#Sidebar {
                background-color: #0e1017;
                border-right: 1px solid #25202a;
            }

            QFrame#Panel {
                background-color: #11131b;
                border: 1px solid #29232e;
                border-radius: 14px;
            }

            QLabel#Title {
                color: #ff303d;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#Subtitle {
                color: #888b98;
                font-size: 12px;
            }

            QLabel#MetricValue {
                color: #ff3948;
                font-size: 27px;
                font-weight: bold;
            }

            QLabel#MetricTitle {
                color: #a7a9b5;
                font-size: 12px;
            }

            QPushButton {
                background-color: #191b25;
                color: #eeeeee;
                border: 1px solid #302c38;
                border-radius: 9px;
                padding: 11px;
                text-align: left;
            }

            QPushButton:hover {
                background-color: #29202a;
                border: 1px solid #ff303d;
            }

            QPushButton#Primary {
                background-color: #c91e31;
                border: none;
                color: white;
                font-weight: bold;
            }

            QPushButton#Primary:hover {
                background-color: #f02d42;
            }

            QPushButton#SidebarButton {
                background-color: transparent;
                border: none;
                padding: 13px;
                text-align: left;
            }

            QPushButton#SidebarButton:hover {
                background-color: #21151c;
                border-left: 3px solid #ff303d;
            }

            QScrollArea {
                border: none;
                background: transparent;
            }

            QScrollBar:vertical {
                background: #101119;
                width: 7px;
                border-radius: 3px;
            }

            QScrollBar::handle:vertical {
                background: #8d2634;
                border-radius: 3px;
            }

            QScrollBar::handle:vertical:hover {
                background: #ff303d;
            }
        """)

        self.create_interface()
        self.start_monitoring()
        self.log("SPIDER PROJECT started successfully.")

    # ---------------------------------
    # Main interface
    # ---------------------------------

    def create_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.create_sidebar(main_layout)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(25, 20, 25, 20)
        content_layout.setSpacing(18)

        self.create_header(content_layout)
        self.create_spider_panel(content_layout)
        self.create_metrics(content_layout)
        self.create_actions(content_layout)
        self.create_activity_panel(content_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)

        main_layout.addWidget(scroll, 1)

    # ---------------------------------
    # Sidebar
    # ---------------------------------

    def create_sidebar(self, parent_layout):

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 25, 15, 20)
        layout.setSpacing(12)

        logo = QLabel("SPIDER")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet("""
            color: #ff303d;
            font-size: 26px;
            font-weight: bold;
            letter-spacing: 3px;
        """)

        subtitle = QLabel("PROJECT CONTROL")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #777; font-size: 10px;")

        layout.addWidget(logo)
        layout.addWidget(subtitle)
        layout.addSpacing(30)

        self.add_sidebar_button(
            layout, "⌂   DASHBOARD",
            lambda: self.log("Dashboard selected.")
        )

        self.add_sidebar_button(
            layout, "◉   SECURITY",
            self.check_security
        )

        self.add_sidebar_button(
            layout, "⌕   FILE SCANNER",
            self.scan
        )

        self.add_sidebar_button(
            layout, "▣   SYSTEM STATUS",
            self.monitor
        )

        self.add_sidebar_button(
            layout, "✦   MY PROJECTS",
            self.show_promo
        )

        layout.addStretch()

        version = QLabel("SPIDER PROJECT\nVersion 1.0")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet("color: #666; font-size: 10px;")

        layout.addWidget(version)

        parent_layout.addWidget(sidebar)

    def add_sidebar_button(self, layout, title, callback):

        button = QPushButton(title)
        button.setObjectName("SidebarButton")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(callback)

        layout.addWidget(button)

    # ---------------------------------
    # Header
    # ---------------------------------

    def create_header(self, layout):

        header = QHBoxLayout()

        title_box = QVBoxLayout()

        title = QLabel("SPIDER DASHBOARD")
        title.setObjectName("Title")

        subtitle = QLabel(
            "Security monitoring and system management"
        )
        subtitle.setObjectName("Subtitle")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        header.addLayout(title_box)
        header.addStretch()

        self.status_label = QLabel("● SYSTEM ONLINE")
        self.status_label.setStyleSheet("""
            color: #43df8b;
            background: #11251c;
            padding: 10px 15px;
            border-radius: 8px;
            font-weight: bold;
        """)

        header.addWidget(self.status_label)

        layout.addLayout(header)

    # ---------------------------------
    # Spider panel
    # ---------------------------------

    def create_spider_panel(self, layout):

        panel = QFrame()
        panel.setObjectName("Panel")
        panel.setMinimumHeight(230)

        panel_layout = QHBoxLayout(panel)
        panel_layout.setContentsMargins(25, 20, 25, 20)

        text_layout = QVBoxLayout()

        title = QLabel("THE SPIDER IS WATCHING")
        title.setStyleSheet("""
            color: #ff3948;
            font-size: 20px;
            font-weight: bold;
        """)

        description = QLabel(
            "SPIDER PROJECT security control center.\n"
            "Monitor your computer and inspect selected files."
        )
        description.setStyleSheet(
            "color: #a1a1ad; line-height: 1.5;"
        )
        description.setWordWrap(True)

        self.spider_status = QLabel("● READY")
        self.spider_status.setStyleSheet(
            "color: #43df8b; font-weight: bold;"
        )

        text_layout.addWidget(title)
        text_layout.addWidget(description)
        text_layout.addSpacing(12)
        text_layout.addWidget(self.spider_status)
        text_layout.addStretch()

        panel_layout.addLayout(text_layout, 2)

        if Spider is not None:
            try:
                self.spider_widget = Spider()
                self.spider_widget.setMinimumSize(220, 180)
                panel_layout.addWidget(
                    self.spider_widget, 1,
                    Qt.AlignmentFlag.AlignCenter
                )
            except Exception:
                panel_layout.addWidget(
                    self.create_spider_fallback(), 1
                )
        else:
            panel_layout.addWidget(
                self.create_spider_fallback(), 1
            )

        layout.addWidget(panel)

    def create_spider_fallback(self):

        label = QLabel("🕷")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("""
            color: #ff303d;
            font-size: 90px;
        """)
        return label

    # ---------------------------------
    # System metrics
    # ---------------------------------

    def create_metrics(self, layout):

        grid = QGridLayout()
        grid.setSpacing(15)

        self.metric_cpu = self.create_metric(
            "CPU USAGE", "--"
        )

        self.metric_ram = self.create_metric(
            "RAM USAGE", "--"
        )

        self.metric_disk = self.create_metric(
            "DISK USAGE", "--"
        )

        grid.addWidget(self.metric_cpu, 0, 0)
        grid.addWidget(self.metric_ram, 0, 1)
        grid.addWidget(self.metric_disk, 0, 2)

        layout.addLayout(grid)

    def create_metric(self, title, value):

        panel = QFrame()
        panel.setObjectName("Panel")
        panel.setMinimumHeight(110)

        box = QVBoxLayout(panel)
        box.setContentsMargins(18, 15, 18, 15)

        title_label = QLabel(title)
        title_label.setObjectName("MetricTitle")

        value_label = QLabel(value)
        value_label.setObjectName("MetricValue")

        box.addWidget(title_label)
        box.addWidget(value_label)
        box.addStretch()

        return panel

    # ---------------------------------
    # Action buttons
    # ---------------------------------

    def create_actions(self, layout):

        title = QLabel("SECURITY OPERATIONS")
        title.setStyleSheet("""
            color: #eeeeee;
            font-size: 16px;
            font-weight: bold;
        """)

        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(12)

        self.add_action(
            grid, 0, 0,
            "◉  CHECK DEFENDER",
            self.check_security
        )

        self.add_action(
            grid, 0, 1,
            "↻  UPDATE DEFENDER",
            self.update_security,
            primary=True
        )

        self.add_action(
            grid, 1, 0,
            "▣  WINDOWS SECURITY",
            self.open_security
        )

        self.add_action(
            grid, 1, 1,
            "⌕  SCAN A FOLDER",
            self.scan
        )

        self.add_action(
            grid, 2, 0,
            "▤  SYSTEM MONITOR",
            self.monitor
        )

        self.add_action(
            grid, 2, 1,
            "✦  ABOUT SPIDER",
            self.show_promo
        )

        layout.addLayout(grid)

    def add_action(
        self, grid, row, column,
        title, callback, primary=False
    ):

        button = QPushButton(title)
        button.setMinimumHeight(48)
        button.setCursor(Qt.CursorShape.PointingHandCursor)

        if primary:
            button.setObjectName("Primary")

        button.clicked.connect(callback)
        grid.addWidget(button, row, column)

    # ---------------------------------
    # Activity log
    # ---------------------------------

    def create_activity_panel(self, layout):

        panel = QFrame()
        panel.setObjectName("Panel")

        box = QVBoxLayout(panel)
        box.setContentsMargins(18, 15, 18, 15)

        title = QLabel("ACTIVITY LOG")
        title.setStyleSheet("""
            color: #ff3948;
            font-size: 15px;
            font-weight: bold;
        """)

        self.activity_log = QLabel(
            "Waiting for activity..."
        )
        self.activity_log.setAlignment(
            Qt.AlignmentFlag.AlignTop |
            Qt.AlignmentFlag.AlignLeft
        )
        self.activity_log.setWordWrap(True)
        self.activity_log.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.activity_log.setStyleSheet("""
            color: #aeb0bb;
            background: #090a10;
            border-radius: 8px;
            padding: 12px;
        """)

        box.addWidget(title)
        box.addWidget(self.activity_log)

        layout.addWidget(panel)

    def log(self, message):

        from datetime import datetime

        timestamp = datetime.now().strftime("%H:%M:%S")

        old_text = self.activity_log.text()

        if old_text == "Waiting for activity...":
            old_text = ""

        lines = [
            line for line in old_text.split("\n")
            if line.strip()
        ]

        lines.append(f"[{timestamp}]  {message}")

        self.activity_log.setText(
            "\n".join(lines[-12:])
        )

    # ---------------------------------
    # System monitoring
    # ---------------------------------

    def start_monitoring(self):

        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(
            self.update_metrics
        )
        self.monitor_timer.start(3000)

        self.update_metrics()

    def update_metrics(self):

        try:
            status = get_system_status()

            if not isinstance(status, dict):
                status = {}

            cpu = status.get(
                "cpu", psutil.cpu_percent()
            )

            ram = status.get(
                "ram", psutil.virtual_memory().percent
            )

            disk = status.get(
                "disk", psutil.disk_usage(
                    os.path.abspath(os.sep)
                ).percent
            )

            self.metric_cpu.findChild(
                QLabel, None
            )

            self.set_metric_value(
                self.metric_cpu, cpu
            )

            self.set_metric_value(
                self.metric_ram, ram
            )

            self.set_metric_value(
                self.metric_disk, disk
            )

        except Exception as error:
            self.log(f"Monitor error: {error}")

    def set_metric_value(self, panel, value):

        labels = panel.findChildren(QLabel)

        if len(labels) >= 2:
            try:
                number = float(value)
                labels[1].setText(f"{number:.1f}%")
            except (ValueError, TypeError):
                labels[1].setText(str(value))

    def monitor(self):

        self.update_metrics()
        self.log("System monitoring refreshed.")

    # ---------------------------------
    # Windows Defender
    # ---------------------------------

    def check_security(self):

        self.log("Checking Windows Defender status...")

        try:
            result = check_antivirus()

            self.show_result(
                "Windows Defender Status",
                result
            )

            self.log("Defender status check completed.")

        except Exception as error:
            self.show_error(
                "Defender status check failed",
                error
            )

    def update_security(self):

        answer = QMessageBox.question(
            self,
            "Confirm Defender Update",
            "Do you want to request a Windows Defender "
            "security intelligence update?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.log("Defender update requested...")

        try:
            result = update_defender()

            self.show_result(
                "Defender Update",
                result
            )

            self.log("Defender update command finished.")

        except Exception as error:
            self.show_error(
                "Defender update failed",
                error
            )

    def open_security(self):

        try:
            open_windows_security()
            self.log("Windows Security opened.")

        except Exception as error:
            self.show_error(
                "Cannot open Windows Security",
                error
            )

    # ---------------------------------
    # Folder scanner
    # ---------------------------------

    def scan(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select folder to scan",
            os.path.expanduser("~")
        )

        if not folder:
            return

        self.log(f"Folder scan requested: {folder}")

        try:
            result = scan_folder(folder)

            self.show_result(
                "Folder Scan Result",
                result
            )

            self.log("Folder scan finished.")

        except Exception as error:
            self.show_error(
                "Folder scan failed",
                error
            )

    # ---------------------------------
    # Promo page
    # ---------------------------------

    def show_promo(self):

        if PromoPage is None:
            QMessageBox.information(
                self,
                "SPIDER PROJECT",
                "Promo page is not installed yet."
            )
            return

        try:
            page = PromoPage(self)
            page.exec()

        except Exception as error:
            self.show_error(
                "Cannot open promo page",
                error
            )

    # ---------------------------------
    # Result dialogs
    # ---------------------------------

    def show_result(self, title, result):

        if isinstance(result, dict):
            message = "\n".join(
                f"{key}: {value}"
                for key, value in result.items()
            )
        elif isinstance(result, (list, tuple)):
            message = "\n".join(
                str(item) for item in result
            )
        else:
            message = str(result)

        QMessageBox.information(
            self,
            title,
            message or "No information returned."
        )

    def show_error(self, title, error):

        self.log(f"ERROR: {error}")

        QMessageBox.critical(
            self,
            title,
            str(error)
        )

    # ---------------------------------
    # Minimize to system tray
    # ---------------------------------

    def changeEvent(self, event):

        super().changeEvent(event)

        if event.type() == QEvent.Type.WindowStateChange:

            if self.isMinimized():
                self.hide()

    def closeEvent(self, event):

        # Close hides the window.
        # Full exit is handled from the tray menu.
        event.ignore()
        self.hide()
