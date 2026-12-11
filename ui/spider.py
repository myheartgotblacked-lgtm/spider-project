"""Animated spider mascot for the overview page.  Author: Arian (ArianIsHere)"""

import math
import random
import time

from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import (
    QPainter, QColor, QPen, QBrush,
    QRadialGradient, QPainterPath
)


class Spider(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumSize(180, 180)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.start_time = time.perf_counter()

        self.particles = []

        for _ in range(45):
            self.particles.append({
                "x": random.random(),
                "y": random.random(),
                "speed": random.uniform(0.08, 0.3),
                "size": random.uniform(1, 3),
                "alpha": random.randint(50, 180)
            })

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(30)

    def animate(self):
        # Skip work while the overview page is not on screen.
        if not self.isVisible():
            return
        for particle in self.particles:
            particle["y"] -= particle["speed"] / 33

            if particle["y"] < 0:
                particle["y"] = 1
                particle["x"] = random.random()

        self.update()

    def draw_glow(self, painter, x, y, radius, color):
        gradient = QRadialGradient(QPointF(x, y), radius)
        gradient.setColorAt(
            0, QColor(color.red(), color.green(), color.blue(), 100)
        )
        gradient.setColorAt(
            1, QColor(color.red(), color.green(), color.blue(), 0)
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(gradient))
        painter.drawEllipse(
            QPointF(x, y), radius, radius
        )

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        t = time.perf_counter() - self.start_time

        red = QColor("#ff263b")

        # Floating particles
        for p in self.particles:
            x = p["x"] * w
            y = p["y"] * h

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(
                QColor(255, 35, 55, p["alpha"])
            )
            painter.drawEllipse(
                QPointF(x, y),
                p["size"],
                p["size"]
            )

        # Rotating scan arc
        painter.save()
        painter.setPen(QPen(QColor(255, 62, 88, 120), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        sweep = (t * 120) % 360
        radius = min(w, h) * 0.42
        rect_x, rect_y = w / 2 - radius, h * 0.49 - radius
        painter.drawArc(int(rect_x), int(rect_y), int(radius * 2), int(radius * 2), int(sweep * 16), 70 * 16)
        painter.drawArc(int(rect_x), int(rect_y), int(radius * 2), int(radius * 2), int((sweep + 180) * 16), 70 * 16)
        painter.restore()

        # Spider suspension thread
        center_x = w / 2
        spider_y = h * 0.49 + math.sin(t * 2.2) * 7

        # Faint orbital web behind the spider
        painter.save()
        painter.translate(center_x, spider_y)
        painter.setPen(QPen(QColor(150, 28, 48, 48), 1))
        for ring in (58, 76, 94):
            painter.drawEllipse(QPointF(0, 0), ring, ring * 0.72)
        for angle in range(0, 360, 30):
            radians = math.radians(angle)
            painter.drawLine(
                QPointF(math.cos(radians) * 42, math.sin(radians) * 30),
                QPointF(math.cos(radians) * 104, math.sin(radians) * 75)
            )
        painter.restore()

        painter.setPen(
            QPen(QColor(160, 160, 170, 140), 1.2)
        )
        painter.drawLine(
            QPointF(center_x, 0),
            QPointF(center_x, spider_y - 35)
        )

        # Spider glow
        self.draw_glow(
            painter, center_x, spider_y,
            65, red
        )

        # Spider shadow
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#08080b"))
        painter.drawEllipse(
            QPointF(center_x, spider_y + 3),
            24, 28
        )

        # Spider legs
        painter.setBrush(Qt.BrushStyle.NoBrush)

        for side in (-1, 1):
            for i in range(4):

                phase = t * 3 + i * 0.8
                movement = math.sin(phase) * 9

                start_x = center_x + side * 13
                start_y = spider_y - 8 + i * 5

                middle_x = center_x + side * (
                    32 + movement
                )
                middle_y = spider_y - 30 + i * 20

                end_x = center_x + side * (
                    49 + movement
                )
                end_y = spider_y - 42 + i * 29

                path = QPainterPath()
                path.moveTo(start_x, start_y)
                path.lineTo(middle_x, middle_y)
                path.lineTo(end_x, end_y)

                painter.setPen(
                    QPen(QColor("#a50d20"), 4,
                         Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                         Qt.PenJoinStyle.RoundJoin)
                )
                painter.drawPath(path)

                painter.setPen(
                    QPen(QColor("#ff3045"), 1.3)
                )
                painter.drawPath(path)

        # Abdomen with a subtle metallic highlight
        painter.setPen(QPen(QColor("#ff5265"), 2))
        abdomen_gradient = QRadialGradient(
            QPointF(center_x - 7, spider_y + 7), 38
        )
        abdomen_gradient.setColorAt(0, QColor("#a51b32"))
        abdomen_gradient.setColorAt(0.55, QColor("#420b17"))
        abdomen_gradient.setColorAt(1, QColor("#12070c"))
        painter.setBrush(QBrush(abdomen_gradient))
        painter.drawEllipse(QPointF(center_x, spider_y + 15), 22, 27)
        painter.setPen(QPen(QColor(255, 95, 112, 150), 1.2))
        painter.drawArc(int(center_x - 13), int(spider_y + 3), 26, 34, 25 * 16, 115 * 16)

        # Thorax
        painter.setPen(
            QPen(QColor("#ff3448"), 2)
        )
        painter.setBrush(
            QBrush(QColor("#19070b"))
        )
        painter.drawEllipse(
            QPointF(center_x, spider_y - 12),
            17, 18
        )

        # Glowing eyes
        for eye_x in (-7, 7):

            x = center_x + eye_x
            y = spider_y - 16

            self.draw_glow(
                painter, x, y, 13, red
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#ff263b"))
            painter.drawEllipse(
                QPointF(x, y), 3.8, 3.8
            )

            painter.setBrush(QColor("#ffffff"))
            painter.drawEllipse(
                QPointF(x - 1, y - 1), 1.2, 1.2
            )

        # Small spider details
        painter.setPen(
            QPen(QColor("#ff3045"), 1)
        )

        painter.drawArc(
            int(center_x - 12),
            int(spider_y + 5),
            24, 25,
            20 * 16,
            140 * 16
        )

        painter.end()
