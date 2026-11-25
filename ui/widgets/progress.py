"""Material 3 linear progress indicator."""
from __future__ import annotations

from PyQt6.QtCore import QRectF, QTimer, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QProgressBar

from .. import theme


class M3ProgressBar(QProgressBar):
    """4 dp tall rounded bar; supports determinate and indeterminate modes."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTextVisible(False)
        self.setFixedHeight(8)
        self._indeterminate = False
        self._phase = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._advance)

    def set_indeterminate(self, value: bool):
        self._indeterminate = bool(value)
        if self._indeterminate and not self._timer.isActive():
            self._timer.start()
        elif not self._indeterminate:
            self._timer.stop()
        self.update()

    def _advance(self):
        self._phase = (self._phase + 0.012) % 1.0
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        radius = self.height() / 2

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(theme.c("surface_container_highest")))
        painter.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), radius, radius)

        painter.setBrush(QColor(theme.c("primary")))
        if self._indeterminate:
            width = self.width() * 0.3
            x = (self.width() + width) * self._phase - width
            painter.drawRoundedRect(QRectF(x, 0, width, self.height()), radius, radius)
            return

        maximum = max(1, self.maximum())
        ratio = max(0.0, min(1.0, self.value() / maximum))
        if ratio <= 0:
            return  # empty track only, no misleading dot
        width = max(self.height(), self.width() * ratio)
        painter.drawRoundedRect(QRectF(0, 0, width, self.height()), radius, radius)
