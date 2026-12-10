
from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout,
    QGridLayout, QMessageBox,
    QFileDialog, QFrame, QProgressBar,
    QTextEdit, QGraphicsOpacityEffect
)

from PySide6.QtCore import (
    Qt, QTimer, QPropertyAnimation,
    QEasingCurve
)

from core.security import (
    check_antivirus,
    update_defender,
    open_windows_security
)

from core.scanner import scan_folder
from core.system_monitor import get_system_status
from ui.spider import Spider
from ui.promo import PromoPage


class SpiderDashboard(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("SPIDER PROJECT | SECURITY CENTER")
        self.resize(1200, 800)
        self.setMinimumSize(950, 650)

        self.setStyleSheet("""
            QWidget {
                background-color: #08090d;
                color: #eeeeee;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QFrame#Sidebar {
                background-color: #101117;
                border: 1px solid #252630;
                border-radius: 14px;
            }

            QFrame#Panel {
                background-color: #111219;
                border: 1px solid #48202a;
                border-radius: 16px;
            }

            QFrame#MetricCard {
                background-color: #15161e;
                border: 1px solid #34202a;
                border-radius: 14px;
            }

            QLabel#MainTitle {
                color: #ff303d;
                font-size: 27px;
                font-weight: bold;
                letter-spacing: 2px;
            }

            QLabel#Subtitle {
                color: #777987;
                font-size: 10px;
                letter-spacing: 3px;
            }

            QLabel#SectionTitle {
                color: #ffffff;
                font-size: 16px;
                font-weight: bold;
            }

            QLabel#MetricValue {
                color: #ff3948;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#Muted {
                color: #858796;
                font-size: 11px;
            }

            QPushButton {
                background-color: #191a23;
                color: #dedee5;
                border: 1px solid #30313d;
                border-radius: 9px;
                padding: 12px;
                text-align: left;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #35151c;
                border: 1px solid #ff3545;
                color: white;
            }

            QPushButton#PrimaryButton {
                background-color: #b51224;
                border: 1px solid #ff3545;
                color: white;
            }

            QPushButton#PrimaryButton:hover {
                background-color: #ed1c32;
            }

            QProgressBar {
                background-color: #252630;
                border: none;
                border-radius: 5px;
                height: 9px;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #ed293b;
                border-radius: 5px;
            }

            QTextEdit {
                background-color: #0c0d12;
                color: #c9cbd5;
                border: 1px solid #292b36;
                border-radius: 9px;
                padding: 9px;
                font-family: Consolas;
                font-size: 11px;
            }
        """)

        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(15, 15, 15, 15)
        self.main_layout.setSpacing(14)

        self.create_sidebar()
        self.create_dashboard()

        self.log("SPIDER PROJECT initialized.")
        self.log("Security dashboard ready.")

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.monitor)
        self.timer.start(4000)

    # =====================================
    # SIDEBAR
    # =====================================

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 20, 14, 20)
        layout.setSpacing(12)

        logo = QLabel("SPIDER")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("""
            color: #ff3545;
            font-size: 25px;
            font-weight: bold;
            letter-spacing: 4px;
        """)

        logo_sub = QLabel("SECURITY SYSTEM")
        logo_sub.setAlignment(Qt.AlignCenter)
        logo_sub.setStyleSheet("color:#777987;font-size:9px;")

        layout.addWidget(logo)
        layout.addWidget(logo_sub)
        layout.addSpacing(25)

        self.add_sidebar_button(
            layout, "⌂   DASHBOARD"
        )

        self.add_sidebar_button(
            layout, "✦   MY PROJECTS", self.show_promo
        )

        self.add_sidebar_button(
            layout, "◈   SYSTEM MONITOR", self.monitor
        )

        self.add_sidebar_button(
            layout, "⌕   ANTIVIRUS", self.check_security
        )

        self.add_sidebar_button(
            layout, "⟳   UPDATE DEFENDER", self.update_security
        )

        self.add_sidebar_button(
            layout, "▣   FOLDER SCANNER", self.scan
        )

        self.add_sidebar_button(
            layout, "⚙   WINDOWS SECURITY", self.open_security
        )

        layout.addStretch()

        version = QLabel("SPIDER PROJECT\nVERSION 2.0")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("color:#555866;font-size:10px;")

        layout.addWidget(version)

        self.main_layout.addWidget(sidebar)

    def add_sidebar_button(self, layout, text, function=None):

        button = QPushButton(text)
        button.setMinimumHeight(43)

        if function:
            button.clicked.connect(function)

        layout.addWidget(button)

    # =====================================
    # MAIN DASHBOARD
    # =====================================

    def create_dashboard(self):

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(14)

        header = QHBoxLayout()
        title_box = QVBoxLayout()

        title = QLabel("SPIDER PROJECT")
        title.setObjectName("MainTitle")

        subtitle = QLabel("YOUR DIGITAL SYSTEM GUARDIAN")
        subtitle.setObjectName("Subtitle")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.connection_label = QLabel("● SYSTEM ONLINE")
        self.connection_label.setStyleSheet(
            "color:#35d68a;font-weight:bold;"
        )

        header.addLayout(title_box)
        header.addStretch()
        header.addWidget(self.connection_label)

        layout.addLayout(header)

        # Spider panel

        spider_panel = QFrame()
        spider_panel.setObjectName("Panel")

        spider_layout = QHBoxLayout(spider_panel)
        spider_layout.setContentsMargins(20, 12, 20, 12)

        self.spider = Spider()
        self.spider.setMinimumSize(150, 150)
        self.spider.setMaximumWidth(210)

        spider_text = QVBoxLayout()

        welcome = QLabel("SPIDER SECURITY CORE")
        welcome.setObjectName("SectionTitle")

        description = QLabel(
            "Monitoring your system.\n"
            "Checking security status and system activity."
        )
        description.setObjectName("Muted")
        description.setWordWrap(True)

        self.status = QLabel("SYSTEM STATUS: WAITING")
        self.status.setWordWrap(True)
        self.status.setStyleSheet(
            "color:#ff4655;font-weight:bold;font-size:13px;"
        )

        spider_text.addWidget(welcome)
        spider_text.addSpacing(8)
        spider_text.addWidget(description)
        spider_text.addSpacing(15)
        spider_text.addWidget(self.status)
        spider_text.addStretch()

        spider_layout.addWidget(self.spider)
        spider_layout.addLayout(spider_text, 1)

        layout.addWidget(spider_panel)

        # Metrics

        metrics_title = QLabel("SYSTEM PERFORMANCE")
        metrics_title.setObjectName("SectionTitle")

        layout.addWidget(metrics_title)

        metrics = QGridLayout()
        metrics.setSpacing(12)

        self.cpu_value, self.cpu_bar = self.create_metric("CPU USAGE")
        self.ram_value, self.ram_bar = self.create_metric("RAM USAGE")
        self.disk_value, self.disk_bar = self.create_metric("DISK USAGE")

        metrics.addWidget(self.metric_cpu, 0, 0)
        metrics.addWidget(self.metric_ram, 0, 1)
        metrics.addWidget(self.metric_disk, 0, 2)

        layout.addLayout(metrics)

        # Actions

        actions_title = QLabel("SECURITY OPERATIONS")
        actions_title.setObjectName("SectionTitle")

        layout.addWidget(actions_title)

        actions = QGridLayout()
        actions.setSpacing(10)

        self.add_action(
            actions, "CHECK ANTIVIRUS",
            self.check_security, 0, 0, True
        )

        self.add_action(
            actions, "UPDATE DEFENDER",
            self.update_security, 0, 1
        )

        self.add_action(
            actions, "SCAN FOLDER",
            self.scan, 1, 0
        )

        self.add_action(
            actions, "OPEN WINDOWS SECURITY",
            self.open_security, 1, 1
        )

        layout.addLayout(actions)

        # Activity log

        log_title = QLabel("SPIDER ACTIVITY LOG")
        log_title.setObjectName("SectionTitle")

        layout.addWidget(log_title)

        self.activity_log = QTextEdit()
        self.activity_log.setReadOnly(True)
        self.activity_log.setMinimumHeight(110)
        self.activity_log.setMaximumHeight(150)

        layout.addWidget(self.activity_log)
        layout.addStretch()

        self.main_layout.addWidget(content, 1)

        # Entrance animation

        self.opacity_effect = QGraphicsOpacityEffect(content)
        content.setGraphicsEffect(self.opacity_effect)

        self.fade_animation = QPropertyAnimation(
            self.opacity_effect, b"opacity", self
        )

        self.fade_animation.setDuration(700)
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.setEasingCurve(
            QEasingCurve.OutCubic
        )

        self.fade_animation.start()

    # =====================================
    # METRIC CARDS
    # =====================================

    def create_metric(self, name):

        card = QFrame()
        card.setObjectName("MetricCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 13, 14, 13)

        title = QLabel(name)
        title.setObjectName("Muted")

        value = QLabel("--%")
        value.setObjectName("MetricValue")

        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        bar.setTextVisible(False)

        layout.addWidget(title)
        layout.addWidget(value)
        layout.addWidget(bar)

        if name == "CPU USAGE":
            self.metric_cpu = card
        elif name == "RAM USAGE":
            self.metric_ram = card
        else:
            self.metric_disk = card

        return value, bar

    # =====================================
    # ACTION BUTTONS
    # =====================================

    def add_action(
        self, layout, text, function,
        row, column, primary=False
    ):

        button = QPushButton(text)
        button.setMinimumHeight(48)

        if primary:
            button.setObjectName("PrimaryButton")

        button.clicked.connect(function)

        layout.addWidget(button, row, column)

    # =====================================
    # PROMO PAGE
    # =====================================

    def show_promo(self):

        self.log("Opening developer showcase.")

        page = PromoPage(self)
        page.exec()

        self.log("Developer showcase closed.")

    # =====================================
    # ACTIVITY LOG
    # =====================================

    def log(self, message):

        if not hasattr(self, "activity_log"):
            return

        self.activity_log.append(
            f"[SPIDER] {message}"
        )

    # =====================================
    # ANTIVIRUS
    # =====================================

    def check_security(self):

        self.status.setText("CHECKING WINDOWS DEFENDER...")
        self.log("Checking Microsoft Defender status.")

        try:
            data = check_antivirus()

            if not data:
                self.status.setText("SECURITY STATUS: UNKNOWN")
                self.log("Could not read Defender status.")
                return

            enabled = data.get("AntivirusEnabled")
            realtime = data.get("RealTimeProtectionEnabled")
            updated = data.get("AntivirusSignatureLastUpdated")

            protected = bool(enabled and realtime)

            state = (
                "PROTECTED"
                if protected
                else "WARNING - CHECK WINDOWS SECURITY"
            )

            self.status.setText(
                f"{state}\n"
                f"Antivirus: {enabled}\n"
                f"Real-time protection: {realtime}\n"
                f"Last update: {updated}"
            )

            self.log(f"Antivirus enabled: {enabled}")
            self.log(f"Real-time protection: {realtime}")

        except Exception as error:

            self.status.setText("ANTIVIRUS CHECK FAILED")
            self.log(f"Error: {error}")

    # =====================================
    # UPDATE DEFENDER
    # =====================================

    def update_security(self):

        answer = QMessageBox.question(
            self,
            "SPIDER SECURITY",
            "Allow SPIDER to request Microsoft Defender updates?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer != QMessageBox.Yes:
            self.log("Defender update cancelled by user.")
            return

        self.status.setText("REQUESTING DEFENDER UPDATE...")
        self.log("Defender update requested.")

        try:
            result = update_defender()

            if result:
                self.status.setText(
                    "UPDATE COMMAND COMPLETED\n"
                    "Refresh status to verify."
                )

                self.log("Update command completed.")

            else:
                self.status.setText(
                    "UPDATE FAILED - CHECK WINDOWS SECURITY"
                )

                self.log("Update command failed.")

        except Exception as error:

            self.status.setText("UPDATE ERROR")
            self.log(f"Update error: {error}")

    # =====================================
    # WINDOWS SECURITY
    # =====================================

    def open_security(self):

        try:

            if open_windows_security():

                self.status.setText("WINDOWS SECURITY OPENED")
                self.log("Windows Security opened.")

            else:

                self.status.setText(
                    "COULD NOT OPEN WINDOWS SECURITY"
                )

                self.log("Could not open Windows Security.")

        except Exception as error:

            self.log(f"Windows Security error: {error}")

    # =====================================
    # SYSTEM MONITOR
    # =====================================

    def monitor(self):

        try:

            data = get_system_status()

            cpu = max(0, min(100, int(data["cpu"])))
            ram = max(0, min(100, int(data["ram"])))
            disk = max(0, min(100, int(data["disk"])))

            self.cpu_value.setText(f"{cpu}%")
            self.ram_value.setText(f"{ram}%")
            self.disk_value.setText(f"{disk}%")

            self.cpu_bar.setValue(cpu)
            self.ram_bar.setValue(ram)
            self.disk_bar.setValue(disk)

            self.connection_label.setText("● SYSTEM ONLINE")
            self.connection_label.setStyleSheet(
                "color:#35d68a;font-weight:bold;"
            )

        except Exception as error:

            self.connection_label.setText("● MONITOR ERROR")
            self.connection_label.setStyleSheet(
                "color:#ff3545;font-weight:bold;"
            )

            self.log(f"Monitor error: {error}")

    # =====================================
    # FOLDER SCANNER
    # =====================================

    def scan(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Folder To Scan"
        )

        if not folder:
            return

        self.status.setText("SCANNING SELECTED FOLDER...")
        self.log(f"Folder scan started: {folder}")

        try:

            results = scan_folder(folder)

            QMessageBox.information(
                self,
                "SPIDER SCAN",
                f"Scanned files: {len(results)}\n"
                "SHA-256 hashes calculated.\n"
                "No files were deleted."
            )

            self.status.setText(
                f"SCAN COMPLETED\nFiles scanned: {len(results)}"
            )

            self.log(
                f"Scan completed. Files: {len(results)}"
            )

        except Exception as error:

            self.status.setText("SCAN FAILED")
            self.log(f"Scan error: {error}")

            QMessageBox.warning(
                self,
                "SPIDER SCAN ERROR",
                str(error)
            )
