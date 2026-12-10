# ui/splash.py

import math
from PySide6.QtCore import Qt, QTimer, Signal, QElapsedTimer
from PySide6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont,
    QRadialGradient, QLinearGradient
)
from PySide6.QtWidgets import QWidget, QGraphicsOpacityEffect
from PySide6.QtCore import QPropertyAnimation


class SplashScreen(QWidget):
    finished = Signal()

    def __init__(self):
        super().__init__()

        self.setWindowTitle("SPIDER PROJECT")
        self.setFixedSize(900, 520)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)

        self.clock = QElapsedTimer()
        self.clock.start()

        self.progress = 0
        self.spider_y = -100
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(1.0)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(16)

        self.finished_once = False

    def animate(self):
        elapsed = self.clock.elapsed()

        self.progress = min(100, int(elapsed / 50))
        self.spider_y = min(205, -100 + elapsed * 0.075)

        self.update()

        if elapsed >= 5000 and not self.finished_once:
            self.finished_once = True
            self.timer.stop()

            self.fade = QPropertyAnimation(
                self.opacity_effect, b"opacity", self
            )
            self.fade.setDuration(350)
            self.fade.setStartValue(1.0)
            self.fade.setEndValue(0.0)
            self.fade.finished.connect(self.finish_opening)
            self.fade.start()

    def finish_opening(self):
        self.finished.emit()
        self.close()

    def draw_spider(self, painter, x, y):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        glow = QRadialGradient(x, y, 95)
        glow.setColorAt(0, QColor(255, 0, 25, 95))
        glow.setColorAt(1, QColor(255, 0, 25, 0))
        painter.setBrush(glow)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(x - 95), int(y - 95), 190, 190)

        painter.setPen(QPen(QColor(160, 0, 15), 7, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # پاهای عنکبوت
        for side in (-1, 1):
            for i in range(4):
                start_x = x + side * 15
                start_y = y + (i - 1.5) * 9

                middle_x = x + side * (48 + i * 5)
                middle_y = y + (i - 1.5) * 28

                end_x = x + side * (83 + i * 4)
                end_y = y + (i - 1.5) * 48

                painter.drawLine(
                    int(start_x), int(start_y),
                    int(middle_x), int(middle_y)
                )
                painter.drawLine(
                    int(middle_x), int(middle_y),
                    int(end_x), int(end_y)
                )

        # بدن عنکبوت
        painter.setPen(QPen(QColor(255, 30, 45), 3))
        painter.setBrush(QColor(35, 3, 8))
        painter.drawEllipse(int(x - 25), int(y - 25), 50, 58)
        painter.drawEllipse(int(x - 18), int(y - 48), 36, 34)

        # چشم‌های قرمز
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 0, 20))
        painter.drawEllipse(int(x - 12), int(y - 37), 8, 8)
        painter.drawEllipse(int(x + 4), int(y - 37), 8, 8)

        painter.restore()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # پس‌زمینه
        painter.fillRect(self.rect(), QColor(5, 5, 8))

        # نور قرمز مرکزی
        background_glow = QRadialGradient(450, 230, 400)
        background_glow.setColorAt(0, QColor(65, 0, 10, 95))
        background_glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.fillRect(self.rect(), background_glow)

        # تار آویزان
        painter.setPen(QPen(QColor(120, 10, 20, 180), 1))
        painter.drawLine(450, 0, 450, int(self.spider_y - 40))

        # تارهای اطراف
        for i in range(8):
            angle = i * math.pi / 4
            x2 = 450 + math.cos(angle) * 100
            y2 = self.spider_y + math.sin(angle) * 80
            painter.drawLine(
                int(450), int(self.spider_y),
                int(x2), int(y2)
            )

        self.draw_spider(painter, 450, self.spider_y)

        # عنوان
        if self.progress > 25:
            title_opacity = min(255, (self.progress - 25) * 8)
            painter.setPen(QColor(255, 35, 50, title_opacity))
            painter.setFont(QFont("Arial", 30, QFont.Weight.Black))
            painter.drawText(
                self.rect().adjusted(0, 305, 0, 0),
                Qt.AlignmentFlag.AlignHCenter,
                "SPIDER PROJECT"
            )

            painter.setPen(QColor(190, 190, 190, title_opacity))
            painter.setFont(QFont("Arial", 9))
            painter.drawText(
                self.rect().adjusted(0, 355, 0, 0),
                Qt.AlignmentFlag.AlignHCenter,
                "SECURITY • CONTROL • PROTECTION"
            )

        # نوار بارگذاری
        bar_x, bar_y, bar_width, bar_height = 300, 435, 300, 5

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(45, 15, 20))
        painter.drawRoundedRect(
            bar_x, bar_y, bar_width, bar_height, 3, 3
        )

        gradient = QLinearGradient(bar_x, 0, bar_x + bar_width, 0)
        gradient.setColorAt(0, QColor(120, 0, 10))
        gradient.setColorAt(1, QColor(255, 25, 45))

        painter.setBrush(gradient)
        painter.drawRoundedRect(
            bar_x, bar_y,
            int(bar_width * self.progress / 100),
            bar_height, 3, 3
        )

        painter.setPen(QColor(170, 170, 170))
        painter.setFont(QFont("Arial", 9))
        painter.drawText(
            300, 465, 300, 20,
            Qt.AlignmentFlag.AlignCenter,
            f"INITIALIZING SYSTEM... {self.progress}%"
        )