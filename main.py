
import sys

from PySide6.QtWidgets import (
    QApplication,
    QSystemTrayIcon,
    QMenu
)
from PySide6.QtGui import QIcon, QAction
from PySide6.QtCore import QTimer

from ui.dashboard import SpiderDashboard


class SpiderApplication:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

        self.window = SpiderDashboard()

        self.tray = QSystemTrayIcon()

        # آیکون برنامه؛ اگر فایل موجود نبود از آیکون پیش‌فرض استفاده می‌شود
        icon = QIcon("assets/spider.png")

        if icon.isNull():
            icon = self.app.style().standardIcon(
                self.app.style().StandardPixmap.SP_ComputerIcon
            )

        self.tray.setIcon(icon)
        self.tray.setToolTip("SPIDER PROJECT")

        menu = QMenu()

        show_action = QAction("نمایش SPIDER PROJECT", self.app)
        show_action.triggered.connect(self.show_window)

        hide_action = QAction("مخفی کردن", self.app)
        hide_action.triggered.connect(self.window.hide)

        exit_action = QAction("خروج کامل", self.app)
        exit_action.triggered.connect(self.exit_app)

        menu.addAction(show_action)
        menu.addAction(hide_action)
        menu.addSeparator()
        menu.addAction(exit_action)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.tray_clicked)

        self.tray.show()
        self.window.show()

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
    spider = SpiderApplication()
    sys.exit(spider.run())
