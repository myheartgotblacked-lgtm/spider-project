"""
About / developer showcase dialog.
Author: Arian (ArianIsHere)
"""

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from core.version import (
    APP_CODENAME, APP_NAME, APP_VERSION, AUTHOR, AUTHOR_HANDLE, COPYRIGHT, GITHUB_PROFILE, REPOSITORY,
)


class PromoPage(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"{APP_NAME} | About the developer")
        self.resize(900, 650)
        self.setMinimumSize(720, 560)
        self.setStyleSheet("""
            QDialog { background:#08090d; color:white; font-family:'Segoe UI'; }
            QFrame#Hero { background:qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #2a0d16, stop:1 #12131a);
                border:1px solid #61202d; border-radius:20px; }
            QFrame#Project { background:#13141c; border:1px solid #34303a; border-radius:15px; }
            QFrame#Project:hover { border:1px solid #ff3548; background:#20121a; }
            QLabel#Title { color:#ff3548; font-size:34px; font-weight:900; letter-spacing:5px; }
            QLabel#Sub { color:#9999a8; font-size:12px; letter-spacing:2px; }
            QLabel#ProjectName { color:#ff4658; font-size:19px; font-weight:bold; }
            QPushButton { background:#a90e25; color:white; border:1px solid #ff3548; border-radius:9px;
                padding:11px 18px; font-weight:bold; }
            QPushButton:hover { background:#e51d39; }
            QPushButton#Secondary { background:#171820; border:1px solid #44404b; }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(18)

        header = QHBoxLayout()
        brand = QLabel("SPIDER / ABOUT")
        brand.setStyleSheet("color:#ff3548;font-weight:bold;font-size:13px;letter-spacing:2px;")
        close_btn = QPushButton("CLOSE")
        close_btn.setObjectName("Secondary")
        close_btn.clicked.connect(self.close)
        header.addWidget(brand)
        header.addStretch()
        header.addWidget(close_btn)
        root.addLayout(header)

        hero = QFrame()
        hero.setObjectName("Hero")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(25, 30, 25, 30)
        hero_layout.setSpacing(10)
        title = QLabel(AUTHOR.upper())
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel(f"{AUTHOR_HANDLE.upper()}  \u2022  INDEPENDENT DEVELOPER")
        subtitle.setObjectName("Sub")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description = QLabel(
            f"{APP_NAME} v{APP_VERSION} \u201c{APP_CODENAME}\u201d was designed and written by {AUTHOR}.\n"
            "Python \u2022 PySide6 \u2022 Windows security tooling"
        )
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description.setStyleSheet("color:#c4c4ce;font-size:13px;")
        github_btn = QPushButton("VISIT MY GITHUB PROFILE")
        github_btn.clicked.connect(lambda: self.open_link(GITHUB_PROFILE))
        for widget in (title, subtitle, description):
            hero_layout.addWidget(widget)
        hero_layout.addSpacing(8)
        hero_layout.addWidget(github_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        root.addWidget(hero)

        projects_title = QLabel("FEATURED PROJECTS")
        projects_title.setStyleSheet("font-size:17px;font-weight:bold;color:white;letter-spacing:1px;")
        root.addWidget(projects_title)

        grid = QGridLayout()
        grid.setSpacing(14)
        self.add_project(grid, 0, "SPIDER PROJECT",
                         "Desktop security center with Defender control, Smart Scan, quarantine and system audit.",
                         REPOSITORY)
        self.add_project(grid, 1, "NOCTURNE", "A creative web development project.", GITHUB_PROFILE + "/nocturne")
        root.addLayout(grid)

        footer = QLabel(f"DESIGNED & DEVELOPED BY {AUTHOR.upper()}  |  {COPYRIGHT}")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color:#686a77;font-size:10px;letter-spacing:2px;")
        root.addStretch()
        root.addWidget(footer)

        self.setWindowOpacity(0.0)
        self.animation = QPropertyAnimation(self, b"windowOpacity", self)
        self.animation.setDuration(450)
        self.animation.setStartValue(0.0)
        self.animation.setEndValue(1.0)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        QTimer.singleShot(30, self.animation.start)

    def add_project(self, grid, column, name, description, url):
        card = QFrame()
        card.setObjectName("Project")
        card.setMinimumHeight(190)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)
        icon = QLabel("\u25c8")
        icon.setStyleSheet("color:#ff3548;font-size:27px;")
        title = QLabel(name)
        title.setObjectName("ProjectName")
        desc = QLabel(description)
        desc.setWordWrap(True)
        desc.setStyleSheet("color:#a5a5b2;font-size:12px;")
        button = QPushButton("VIEW REPOSITORY")
        button.clicked.connect(lambda checked=False, link=url: self.open_link(link))
        for widget in (icon, title, desc):
            layout.addWidget(widget)
        layout.addStretch()
        layout.addWidget(button)
        grid.addWidget(card, 0, column)

    @staticmethod
    def open_link(url):
        QDesktopServices.openUrl(QUrl(url))
