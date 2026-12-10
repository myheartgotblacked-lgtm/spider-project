import sys
from PySide6.QtWidgets import QApplication
from ui.dashboard import SpiderDashboard

app = QApplication(sys.argv)
app.setApplicationName("SPIDER PROJECT")

window = SpiderDashboard()
window.show()

sys.exit(app.exec())