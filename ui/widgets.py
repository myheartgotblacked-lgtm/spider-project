"""Custom animated widgets for SPIDER PROJECT.  Author: Arian"""

from collections import deque
import math
import random

from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QTimer, QVariantAnimation, QPropertyAnimation
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QGraphicsOpacityEffect, QLabel, QWidget

from ui.theme import DANGER, OK, WARN


class CyberBackground(QWidget):
    """Animated grid, particles and scanning beam painted behind the dashboard."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._phase = 0.0
        self._particles = [
            [random.random(), random.random(), random.uniform(0.25, 0.8), random.randint(1, 2)]
            for _ in range(54)
        ]
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self.set_animated(True)

    def set_animated(self, enabled):
        if enabled:
            self._timer.start(40)
        else:
            self._timer.stop()
            self.update()

    def _tick(self):
        if not self.isVisible():
            return
        self._phase += 0.018
        for p in self._particles:
            p[1] -= p[2] / 1800
            if p[1] < -0.02:
                p[0], p[1] = random.random(), 1.02
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        painter.fillRect(self.rect(), QColor("#07090e"))
        glow = QRadialGradient(w * 0.72, h * 0.16, max(w, h) * 0.78)
        glow.setColorAt(0.0, QColor(105, 8, 25, 62))
        glow.setColorAt(0.48, QColor(35, 7, 17, 25))
        glow.setColorAt(1.0, QColor(4, 5, 9, 0))
        painter.fillRect(self.rect(), glow)
        painter.setPen(QPen(QColor(130, 35, 50, 20), 1))
        step = 38
        offset = int((self._phase * 12) % step)
        for x in range(-step + offset, w, step):
            painter.drawLine(x, 0, x, h)
        for y in range(-step + offset, h, step):
            painter.drawLine(0, y, w, y)
        for x, y, _speed, size in self._particles:
            px, py = x * w, y * h
            alpha = int(45 + 35 * (0.5 + 0.5 * math.sin(self._phase * 3 + x * 12)))
            painter.setPen(QPen(QColor(255, 48, 69, alpha), 1))
            painter.drawLine(int(px), int(py + 9), int(px), int(py + 2))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 55, 75, alpha + 15))
            painter.drawEllipse(int(px), int(py), size, size)
        beam_y = int((self._phase * 34) % max(1, h))
        beam = QLinearGradient(0, beam_y - 20, 0, beam_y + 20)
        beam.setColorAt(0, QColor(255, 30, 55, 0))
        beam.setColorAt(0.5, QColor(255, 30, 55, 17))
        beam.setColorAt(1, QColor(255, 30, 55, 0))
        painter.fillRect(0, beam_y - 20, w, 40, beam)


def score_color(score):
    if score is None:
        return QColor("#6e7282")
    if score >= 80:
        return QColor(OK)
    if score >= 50:
        return QColor(WARN)
    return QColor(DANGER)


class ScoreGauge(QWidget):
    """Animated circular security score."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(190, 190)
        self._value = 0.0
        self._target = None
        self._spin = 0.0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(1200)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._set_value)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._rotate)
        self._timer.start(30)

    def _rotate(self):
        if self.isVisible():
            self._spin = (self._spin + 1.6) % 360
            self.update()

    def _set_value(self, value):
        self._value = float(value)
        self.update()

    def set_score(self, score):
        self._target = score
        self._anim.stop()
        self._anim.setStartValue(self._value)
        self._anim.setEndValue(float(score or 0))
        self._anim.start()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = min(self.width(), self.height()) - 16
        rect = QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)
        color = score_color(self._target)

        glow = QRadialGradient(rect.center(), side / 2)
        glow.setColorAt(0.55, QColor(color.red(), color.green(), color.blue(), 0))
        glow.setColorAt(0.8, QColor(color.red(), color.green(), color.blue(), 38))
        glow.setColorAt(1.0, QColor(color.red(), color.green(), color.blue(), 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(rect)

        inner = rect.adjusted(14, 14, -14, -14)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(40, 40, 52), 11, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawArc(inner, 225 * 16, -270 * 16)
        painter.setPen(QPen(color, 11, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawArc(inner, 225 * 16, int(-270 * 16 * self._value / 100))

        orbit = rect.adjusted(3, 3, -3, -3)
        painter.setPen(QPen(QColor(255, 62, 88, 110), 2, Qt.PenStyle.DashLine))
        painter.drawArc(orbit, int(self._spin * 16), 60 * 16)
        painter.drawArc(orbit, int((self._spin + 180) * 16), 60 * 16)

        painter.setPen(QColor("#ffffff"))
        painter.setFont(QFont("Segoe UI", max(14, int(side / 5.2)), QFont.Weight.Black))
        text = "--" if self._target is None else f"{int(round(self._value))}"
        painter.drawText(inner.adjusted(0, -10, 0, -10), Qt.AlignmentFlag.AlignCenter, text)
        painter.setPen(QColor("#9298a8"))
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.drawText(inner.adjusted(0, side / 4.2, 0, 0), Qt.AlignmentFlag.AlignCenter, "SECURITY SCORE")


class Sparkline(QWidget):
    """Small live line chart."""

    def __init__(self, color="#ff405b", points=60, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(46)
        self.values = deque([0.0] * points, maxlen=points)
        self.color = QColor(color)
        self.maximum = 100.0

    def push(self, value):
        self.values.append(max(0.0, float(value)))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        top = max(self.maximum, max(self.values) or 1)
        count = len(self.values)
        step = w / max(1, count - 1)
        path = QPainterPath()
        for i, value in enumerate(self.values):
            point = QPointF(i * step, h - 3 - (value / top) * (h - 6))
            path.moveTo(point) if i == 0 else path.lineTo(point)
        fill = QPainterPath(path)
        fill.lineTo(w, h)
        fill.lineTo(0, h)
        fill.closeSubpath()
        gradient = QLinearGradient(0, 0, 0, h)
        c = self.color
        gradient.setColorAt(0, QColor(c.red(), c.green(), c.blue(), 90))
        gradient.setColorAt(1, QColor(c.red(), c.green(), c.blue(), 0))
        painter.fillPath(fill, gradient)
        painter.setPen(QPen(self.color, 2))
        painter.drawPath(path)


class StatusChip(QLabel):
    """Pill showing ON / OFF / UNKNOWN for a protection feature."""

    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.title = title
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(34)
        self.set_state(None)

    def set_state(self, state, detail=None):
        if state is True:
            color, mark = OK, "\u25cf ON"
        elif state is False:
            color, mark = DANGER, "\u25cf OFF"
        else:
            color, mark = "#7c8092", "\u25cb ..."
        text = detail or mark
        self.setText(f"{self.title}   {text}")
        self.setStyleSheet(
            f"color:{color};background:rgba(20,22,32,230);border:1px solid {color};"
            "border-radius:10px;padding:6px 10px;font-weight:700;"
        )


class Toast(QLabel):
    """Small fading notification at the bottom-right of its parent."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setWordWrap(True)
        self.setMaximumWidth(380)
        self.hide()
        self._effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._effect)
        self._fade = QPropertyAnimation(self._effect, b"opacity", self)
        self._fade.finished.connect(self._fade_done)
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self._fade_out)

    def show_message(self, text, level="info"):
        color = {"ok": OK, "warn": WARN, "error": DANGER}.get(level, "#ff8290")
        self.setStyleSheet(
            f"background:rgba(18,12,18,245);color:#f4f2f6;border:1px solid {color};"
            f"border-left:5px solid {color};border-radius:10px;padding:12px 16px;font-weight:600;"
        )
        self.setText(text)
        self.adjustSize()
        parent = self.parentWidget()
        self.move(parent.width() - self.width() - 24, parent.height() - self.height() - 36)
        self.raise_()
        self.show()
        self._fade.stop()
        self._fade.setDuration(220)
        self._fade.setStartValue(0.0)
        self._fade.setEndValue(1.0)
        self._fade.start()
        self._hide_timer.start(3800)

    def _fade_out(self):
        self._fade.stop()
        self._fade.setDuration(500)
        self._fade.setStartValue(1.0)
        self._fade.setEndValue(0.0)
        self._fade.start()

    def _fade_done(self):
        if self._effect.opacity() <= 0.01:
            self.hide()
