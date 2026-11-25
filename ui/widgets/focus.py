"""Shared focus-ring painting for custom-painted widgets."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from .. import theme


def paint_focus_ring(widget: QWidget, radius: int, color: str | None = None, inset: int = 2) -> None:
    """Draws a 2 px M3 focus ring when the widget owns keyboard focus."""
    if not widget.hasFocus():
        return
    painter = QPainter(widget)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color or theme.c("primary")), 2)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    rect = widget.rect().adjusted(inset, inset, -inset, -inset)
    painter.drawRoundedRect(rect, radius, radius)
    painter.end()
