"""
SPIDER PROJECT startup screen.
Author: Arian (ArianIsHere)
"""

import math

from PySide6.QtCore import QElapsedTimer, QPropertyAnimation, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QGuiApplication, QLinearGradient, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

from core.version import APP_CODENAME, APP_VERSION, AUTHOR

DURATION_MS = 3200
STEPS = [
    (0, "Waking up the spider"),
    (18, "Loading security engine"),
    (38, "Connecting to Microsoft Defender"),
    (58, "Arming Downloads Guard"),
    (78, "Weaving the web"),
    (95, "Ready"),
]


class SplashScreen(QWidget):
    finished = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("SPIDER PROJECT")
        self.setFixedSize(900, 520)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
                            | Qt.WindowType.SplashScreen)
        screen = QGuiApplication.primaryScreen()
        if screen:
            area = screen.availableGeometry()
            self.move(area.center() - self.rect().center())

        self.clock = QElapsedTimer()
        self.clock.start()
        self.progress = 0
        self.spider_y = -100.0
        self.finished_once = False

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(16)

    def mousePressEvent(self, event):
        # A click skips the intro.
        self._finish()

    def animate(self):
        elapsed = self.clock.elapsed()
        self.progress = min(100, int(elapsed * 100 / DURATION_MS))
        t = min(1.0, elapsed / (DURATION_MS * 0.55))
        eased = 1 - (1 - t) ** 3
        self.spider_y = -100 + eased * 300 + math.sin(elapsed / 260) * 4 * t
        self.update()
        if elapsed >= DURATION_MS:
            self._finish()

    def _finish(self):
        if self.finished_once:
            return
        self.finished_once = True
        self.timer.stop()
        self.fade = QPropertyAnimation(self, b"windowOpacity", self)
        self.fade.setDuration(350)
        self.fade.setStartValue(1.0)
        self.fade.setEndValue(0.0)
        self.fade.finished.connect(self._closed)
        self.fade.start()

    def _closed(self):
        self.finished.emit()
        self.close()

    def _step_text(self):
        text = STEPS[0][1]
        for threshold, label in STEPS:
            if self.progress >= threshold:
                text = label
        return text

    def draw_spider(self, painter, x, y):
        painter.save()
        glow = QRadialGradient(x, y, 95)
        glow.setColorAt(0, QColor(255, 0, 25, 95))
        glow.setColorAt(1, QColor(255, 0, 25, 0))
        painter.setBrush(glow)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(x - 95), int(y - 95), 190, 190)

        wiggle = math.sin(self.clock.elapsed() / 180)
        painter.setPen(QPen(QColor(160, 0, 15), 7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for side in (-1, 1):
            for i in range(4):
                move = wiggle * (3 if i % 2 else -3)
                sx, sy = x + side * 15, y + (i - 1.5) * 9
                mx, my = x + side * (48 + i * 5 + move), y + (i - 1.5) * 28
                ex, ey = x + side * (83 + i * 4 + move), y + (i - 1.5) * 48
                painter.drawLine(int(sx), int(sy), int(mx), int(my))
                painter.drawLine(int(mx), int(my), int(ex), int(ey))

        painter.setPen(QPen(QColor(255, 30, 45), 3))
        painter.setBrush(QColor(35, 3, 8))
        painter.drawEllipse(int(x - 25), int(y - 25), 50, 58)
        painter.drawEllipse(int(x - 18), int(y - 48), 36, 34)
        painter.setPen(Qt.PenStyle.NoPen)
        blink = 1 if (self.clock.elapsed() // 1400) % 4 else 0.3
        painter.setBrush(QColor(255, 0, 20))
        painter.drawEllipse(int(x - 12), int(y - 37), 8, max(2, int(8 * blink)))
        painter.drawEllipse(int(x + 4), int(y - 37), 8, max(2, int(8 * blink)))
        painter.restore()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        painter.fillRect(self.rect(), QColor(5, 5, 8))

        painter.setPen(QPen(QColor(130, 25, 43, 28), 1))
        for gx in range(20, w, 36):
            painter.drawLine(gx, 0, gx, h)
        for gy in range(16, h, 36):
            painter.drawLine(0, gy, w, gy)

        background_glow = QRadialGradient(450, 230, 400)
        background_glow.setColorAt(0, QColor(65, 0, 10, 95))
        background_glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.fillRect(self.rect(), background_glow)

        cx, sy = 450, self.spider_y
        for k in range(2):
            pulse = ((self.clock.elapsed() + k * 1100) % 2200) / 2200
            radius = 100 + pulse * 120
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(255, 35, 55, int(80 * (1 - pulse))), 2))
            painter.drawEllipse(int(cx - radius), int(sy - radius), int(radius * 2), int(radius * 2))

        painter.setPen(QPen(QColor(120, 10, 20, 170), 1))
        painter.drawLine(cx, 0, cx, int(sy - 40))
        for ring in (55, 85):
            painter.drawEllipse(int(cx - ring * 1.25), int(sy - ring), int(ring * 2.5), int(ring * 2))
        for i in range(8):
            angle = i * math.pi / 4
            painter.drawLine(int(cx), int(sy), int(cx + math.cos(angle) * 125), int(sy + math.sin(angle) * 100))

        self.draw_spider(painter, cx, sy)

        if self.progress > 20:
            alpha = min(255, (self.progress - 20) * 8)
            painter.setPen(QColor(255, 35, 50, alpha))
            painter.setFont(QFont("Segoe UI", 32, QFont.Weight.Black))
            painter.drawText(self.rect().adjusted(0, 315, 0, 0), Qt.AlignmentFlag.AlignHCenter, "SPIDER PROJECT")
            painter.setPen(QColor(190, 190, 190, alpha))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(self.rect().adjusted(0, 368, 0, 0), Qt.AlignmentFlag.AlignHCenter,
                             f"v{APP_VERSION}  \u2022  {APP_CODENAME.upper()}  \u2022  SECURITY \u2022 CONTROL \u2022 PROTECTION")

        bar_x, bar_y, bar_w, bar_h = 300, 425, 300, 5
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(45, 15, 20))
        painter.drawRoundedRect(bar_x, bar_y, bar_w, bar_h, 3, 3)
        gradient = QLinearGradient(bar_x, 0, bar_x + bar_w, 0)
        gradient.setColorAt(0, QColor(120, 0, 10))
        gradient.setColorAt(1, QColor(255, 25, 45))
        painter.setBrush(gradient)
        painter.drawRoundedRect(bar_x, bar_y, int(bar_w * self.progress / 100), bar_h, 3, 3)

        painter.setPen(QColor(170, 170, 170))
        painter.setFont(QFont("Segoe UI", 9))
        painter.drawText(200, 440, 500, 22, Qt.AlignmentFlag.AlignCenter,
                         f"{self._step_text().upper()}...  {self.progress}%")

        painter.setPen(QColor(110, 110, 125))
        painter.setFont(QFont("Segoe UI", 8))
        painter.drawText(0, h - 30, w - 20, 20, Qt.AlignmentFlag.AlignRight, f"created by {AUTHOR}")
        painter.setPen(QPen(QColor(255, 40, 60, 90), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))
