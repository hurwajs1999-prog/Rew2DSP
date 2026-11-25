"""Material 3 switch (keeps the QCheckBox API)."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, QSize, QVariantAnimation, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QCheckBox

from .. import theme
from .focus import paint_focus_ring

TRACK_W = 52
TRACK_H = 32
THUMB = 24
GAP = 12


class M3Switch(QCheckBox):
    """Animated M3 switch with a label on the right."""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pos = 1.0 if self.isChecked() else 0.0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(theme.MOTION["short"])
        self._anim.valueChanged.connect(self._tick)
        self.toggled.connect(self._animate)
        self.setMinimumHeight(40)

    def _tick(self, value):
        self._pos = float(value)
        self.update()

    def _animate(self, checked: bool):
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(1.0 if checked else 0.0)
        self._anim.start()

    def sizeHint(self) -> QSize:
        metrics = self.fontMetrics()
        width = TRACK_W + GAP + metrics.horizontalAdvance(self.text()) + 4
        return QSize(width, 40)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def hitButton(self, pos) -> bool:
        return self.rect().contains(pos)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        enabled = self.isEnabled()
        track_off = theme.c("surface_container_highest")
        track_on = theme.c("primary")
        track = track_on if self.isChecked() else track_off
        if not enabled:
            track = theme.mix(track, theme.c("surface"), 0.55)

        track_rect = QRectF(0, (self.height() - TRACK_H) / 2, TRACK_W, TRACK_H)
        painter.setPen(QPen(QColor(theme.c("outline")) if not self.isChecked() else QColor(track), 2))
        painter.setBrush(QColor(track))
        painter.drawRoundedRect(track_rect.adjusted(1, 1, -1, -1), TRACK_H / 2, TRACK_H / 2)

        travel = TRACK_W - THUMB - 8
        cx = 4 + THUMB / 2 + travel * self._pos
        thumb_color = theme.c("on_primary") if self.isChecked() else theme.c("outline")
        if not enabled:
            thumb_color = theme.mix(thumb_color, theme.c("surface"), 0.5)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(thumb_color))
        painter.drawEllipse(QPointF(cx, self.height() / 2), THUMB / 2, THUMB / 2)

        if self.text():
            painter.setPen(QColor(theme.c("on_surface") if enabled else theme.c("on_surface_disabled")))
            font = QFont(theme.FONT_FAMILY, 10)
            font.setPixelSize(theme.TYPE["body_medium"][0])
            painter.setFont(font)
            text_rect = QRectF(TRACK_W + GAP, 0, self.width() - TRACK_W - GAP, self.height())
            painter.drawText(text_rect, int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft), self.text())
        painter.end()

        paint_focus_ring(self, theme.SHAPE["sm"], inset=1)
