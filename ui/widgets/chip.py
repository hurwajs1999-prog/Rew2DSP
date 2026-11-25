"""Material 3 chips."""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QPushButton

from .. import icons, theme
from .focus import paint_focus_ring


class M3Chip(QPushButton):
    """Filter/assist chip. Checkable when used as a channel selector."""

    def __init__(self, text: str = "", icon_name: str | None = None,
                 checkable: bool = False, parent=None):
        super().__init__(text, parent)
        self.setObjectName("chip")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(checkable)
        self.setMinimumHeight(32)
        self.setIconSize(QSize(18, 18))
        self._icon_name: str | None = None
        if icon_name:
            self.set_icon(icon_name)

    def set_icon(self, icon_name: str, color: str | None = None):
        self._icon_name = icon_name
        self.setIcon(icons.icon(icon_name, color or theme.c("on_surface_variant"), 18))

    def paintEvent(self, event):
        super().paintEvent(event)
        visible = self.isVisible()
        if not visible:
            return
        color = theme.c("on_secondary_container") if self.isChecked() else theme.c("primary")
        paint_focus_ring(self, theme.SHAPE["sm"], color, inset=2)
