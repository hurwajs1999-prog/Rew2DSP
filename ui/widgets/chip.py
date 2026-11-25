"""Material 3 chips."""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtWidgets import QPushButton

from .. import icons, theme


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
        if icon_name:
            self.set_icon(icon_name)

    def set_icon(self, icon_name: str, color: str | None = None):
        self._icon_name = icon_name
        self.setIcon(icons.icon(icon_name, color or theme.c("on_surface_variant"), 18))

    def refresh_icon(self):
        name = getattr(self, "_icon_name", None)
        if name:
            self.set_icon(name)
