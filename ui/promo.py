
from PySide6.QtWidgets import (
    QDialog, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QFrame, QGraphicsOpacityEffect
)
from PySide6.QtCore import (
    Qt, QUrl, QTimer, QPropertyAnimation,
    QEasingCurve
)
from PySide6.QtGui import QDesktopServices


GITHUB = "https://github.com/myheartgotblacked-lgtm"


class PromoPage(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("SPIDER | DEVELOPER SHOWCASE")
        self.resize(900, 650)
        self.setMinimumSize(720, 550)

        self.setStyleSheet("""
            QDialog {
                background: #08090d;
                color: white;
                font-family: Segoe UI;
            }

            QFrame#Hero {
                background: #151018;
                border: 1px solid #61202d;
                border-radius: 20px;
            }

            QFrame#Project {
                background: #13141c;
                border: 1px solid #34303a;
                border-radius: 15px;
            }

            QFrame#Project:hover {
                border: 1px solid #ff3548;
                background: #20121a;
            }

            QLabel#Title {
                color: #ff3548;
                font-size: 30px;
                font-weight: bold;
                letter-spacing: 3px;
            }

            QLabel#Sub {
                color: #9999a8;
                font-size: 12px;
            }

            QLabel#ProjectName {
                color: #ff4658;
                font-size: 19px;
                font-weight: bold;
            }

            QPushButton {
                background: #a90e25;
                color: white;
                border: 1px solid #ff3548;
                border-radius: 9px;
                padding: 12px 18px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #e51d39;
            }

            QPushButton#Secondary {
                background: #171820;
                border: 1px solid #44404b;
            }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(18)

        # Header
        header = QHBoxLayout()

        brand = QLabel("SPIDER / SHOWCASE")
        brand.setStyleSheet(
            "color:#ff3548;font-weight:bold;font-size:13px;"
        )

        close_btn = QPushButton("CLOSE")
        close_btn.setObjectName("Secondary")
        close_btn.clicked.connect(self.close)

        header.addWidget(brand)
        header.addStretch()
        header.addWidget(close_btn)

        root.addLayout(header)

        # Hero section
        hero = QFrame()
        hero.setObjectName("Hero")

        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(25, 30, 25, 30)
        hero_layout.setSpacing(12)

        title = QLabel("ARIAN IS HERE")
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel(
            "INDEPENDENT DEVELOPER • CREATIVE PROJECTS"
        )
        subtitle.setObjectName("Sub")
        subtitle.setAlignment(Qt.AlignCenter)

        description = QLabel(
            "Welcome to my development showcase.\n"
            "Explore my public projects and follow my work."
        )
        description.setAlignment(Qt.AlignCenter)
        description.setStyleSheet(
            "color:#c4c4ce;font-size:13px;"
        )

        github_btn = QPushButton("VISIT MY GITHUB PROFILE")
        github_btn.clicked.connect(
            lambda: self.open_link(GITHUB)
        )

        hero_layout.addWidget(title)
        hero_layout.addWidget(subtitle)
        hero_layout.addSpacing(8)
        hero_layout.addWidget(description)
        hero_layout.addSpacing(10)
        hero_layout.addWidget(github_btn, alignment=Qt.AlignCenter)

        root.addWidget(hero)

        # Projects title
        projects_title = QLabel("FEATURED PROJECTS")
        projects_title.setStyleSheet(
            "font-size:17px;font-weight:bold;color:white;"
        )

        root.addWidget(projects_title)

        # Project cards
        grid = QGridLayout()
        grid.setSpacing(14)

        self.add_project(
            grid,
            0,
            "SPIDER PROJECT",
            "Desktop security dashboard built with PySide6.",
            "VIEW REPOSITORY",
            GITHUB + "/spider-project"
        )

        self.add_project(
            grid,
            1,
            "NOCTURNE",
            "A creative web development project.",
            "VIEW REPOSITORY",
            GITHUB + "/nocturne"
        )

        root.addLayout(grid)

        # Footer
        footer = QLabel(
            "DESIGNED & DEVELOPED BY ARIAN  |  GITHUB"
        )
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet(
            "color:#686a77;font-size:10px;letter-spacing:2px;"
        )

        root.addStretch()
        root.addWidget(footer)

        # Entrance animation
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)

        self.animation = QPropertyAnimation(
            self.effect, b"opacity", self
        )
        self.animation.setDuration(650)
        self.animation.setStartValue(0.0)
        self.animation.setEndValue(1.0)
        self.animation.setEasingCurve(
            QEasingCurve.OutCubic
        )

        QTimer.singleShot(30, self.animation.start)

    def add_project(
        self, grid, column, name,
        description, button_text, url
    ):

        card = QFrame()
        card.setObjectName("Project")
        card.setMinimumHeight(190)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        icon = QLabel("◈")
        icon.setStyleSheet(
            "color:#ff3548;font-size:27px;"
        )

        title = QLabel(name)
        title.setObjectName("ProjectName")

        desc = QLabel(description)
        desc.setWordWrap(True)
        desc.setStyleSheet(
            "color:#a5a5b2;font-size:12px;"
        )

        button = QPushButton(button_text)
        button.clicked.connect(
            lambda checked=False, link=url: self.open_link(link)
        )

        layout.addWidget(icon)
        layout.addWidget(title)
        layout.addWidget(desc)
        layout.addStretch()
        layout.addWidget(button)

        grid.addWidget(card, 0, column)

    def open_link(self, url):
        QDesktopServices.openUrl(QUrl(url))
