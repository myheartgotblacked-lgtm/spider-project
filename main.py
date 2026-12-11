"""
SPIDER PROJECT - Advanced Desktop Security Center
Created by Arian (ArianIsHere)

Run without arguments for the GUI, or use the command line:
    python main.py --version
    python main.py --status
    python main.py --scan "C:\\Users\\me\\Downloads"
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
os.chdir(BASE_DIR)

from core.cli import wants_cli  # noqa: E402  (light import, no Qt)
from core.version import APP_NAME, APP_VERSION, AUTHOR  # noqa: E402

SERVER_NAME = "spider-project-single-instance-arian"


def run_gui(start_minimized=False):
    from PySide6.QtGui import QAction, QIcon
    from PySide6.QtNetwork import QLocalServer, QLocalSocket
    from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

    from core.logger import write_log
    from core.paths import ASSETS_DIR, ensure_dirs

    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"Arian.SpiderProject.{APP_VERSION}")
        except Exception:
            pass

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(AUTHOR)

    # Single instance: if SPIDER is already running, ask it to show itself.
    socket = QLocalSocket()
    socket.connectToServer(SERVER_NAME)
    if socket.waitForConnected(300):
        socket.write(b"show")
        socket.waitForBytesWritten(300)
        socket.disconnectFromServer()
        return 0

    ensure_dirs()
    from ui.dashboard import SpiderDashboard
    from ui.splash import SplashScreen

    icon = QIcon(str(ASSETS_DIR / "spider.png"))
    if icon.isNull():
        icon = app.style().standardIcon(app.style().StandardPixmap.SP_ComputerIcon)
    app.setWindowIcon(icon)

    tray_available = QSystemTrayIcon.isSystemTrayAvailable()
    app.setQuitOnLastWindowClosed(not tray_available)

    window = SpiderDashboard(tray_available=tray_available)

    def show_window():
        window.showNormal()
        window.raise_()
        window.activateWindow()

    def exit_app():
        window.shutdown()
        if tray:
            tray.hide()
        app.quit()

    server = QLocalServer()
    QLocalServer.removeServer(SERVER_NAME)
    server.listen(SERVER_NAME)

    def incoming():
        connection = server.nextPendingConnection()
        if connection:
            connection.waitForReadyRead(200)
            connection.disconnectFromServer()
        show_window()

    server.newConnection.connect(incoming)

    tray = None
    if tray_available:
        tray = QSystemTrayIcon(icon, app)
        tray.setToolTip(f"{APP_NAME} v{APP_VERSION}\nby {AUTHOR}")
        menu = QMenu()
        actions = [
            ("Show SPIDER PROJECT", show_window),
            ("Smart Scan Downloads", lambda: (show_window(), window.scan_downloads())),
            ("Defender Quick Scan", lambda: (show_window(), window.request_scan("quick"))),
            (None, None),
            ("Exit", exit_app),
        ]
        for text, callback in actions:
            if text is None:
                menu.addSeparator()
                continue
            action = QAction(text, menu)
            action.triggered.connect(callback)
            menu.addAction(action)
        tray.setContextMenu(menu)
        tray.activated.connect(
            lambda reason: show_window()
            if reason in (QSystemTrayIcon.ActivationReason.DoubleClick, QSystemTrayIcon.ActivationReason.Trigger)
            else None
        )
        tray.show()
        window.notify.connect(
            lambda title, text, critical: tray.showMessage(
                title, text,
                QSystemTrayIcon.MessageIcon.Critical if critical else QSystemTrayIcon.MessageIcon.Information,
                6000,
            )
        )
    window.exit_requested.connect(exit_app)

    write_log(f"{APP_NAME} v{APP_VERSION} started.")

    if start_minimized and tray_available:
        window.notify.emit(APP_NAME, "SPIDER is protecting you from the system tray.", False)
    else:
        splash = SplashScreen()
        splash.finished.connect(show_window)
        splash.show()
        app._splash = splash  # keep a reference until it closes

    app.aboutToQuit.connect(window.shutdown)
    return app.exec()


def main():
    if wants_cli(sys.argv):
        from core.cli import main as cli_main
        return cli_main(sys.argv[1:])
    return run_gui(start_minimized="--minimized" in sys.argv)


if __name__ == "__main__":
    sys.exit(main())
