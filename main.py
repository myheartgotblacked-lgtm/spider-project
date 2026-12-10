import os
import sys

from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QAction

from ui.dashboard import SpiderDashboard
from ui.splash import SplashScreen


class SpiderApplication:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("SPIDER PROJECT")
        self.app.setQuitOnLastWindowClosed(False)

        base_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(base_dir, "assets", "spider.png")
        icon = QIcon(icon_path)
        if icon.isNull():
            icon = self.app.style().standardIcon(
                self.app.style().StandardPixmap.SP_ComputerIcon
            )
        self.app.setWindowIcon(icon)

        self.window = SpiderDashboard()
        self.tray = QSystemTrayIcon(icon, self.app)
        self.tray.setToolTip("SPIDER PROJECT 2.0")

        menu = QMenu()
        show_action = QAction("Show SPIDER PROJECT", self.app)
        show_action.triggered.connect(self.show_window)
        hide_action = QAction("Hide", self.app)
        hide_action.triggered.connect(self.window.hide)
        exit_action = QAction("Exit", self.app)
        exit_action.triggered.connect(self.exit_app)
        menu.addAction(show_action)
        menu.addAction(hide_action)
        menu.addSeparator()
        menu.addAction(exit_action)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.tray_clicked)
        self.tray.show()

        self.splash = SplashScreen()
        self.splash.finished.connect(self.show_window)
        self.splash.show()

    def show_window(self):
        self.window.show()
        self.window.showNormal()
        self.window.raise_()
        self.window.activateWindow()

    def tray_clicked(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_window()

    def exit_app(self):
        self.tray.hide()
        self.app.quit()

    def run(self):
        return self.app.exec()


if __name__ == "__main__":
    application = SpiderApplication()
    sys.exit(application.run())
