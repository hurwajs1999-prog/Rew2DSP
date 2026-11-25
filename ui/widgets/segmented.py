"""Material 3 segmented button.

Keeps plain QRadioButtons inside so existing code (isChecked / setChecked /
toggled) works unchanged, but the indicators are hidden by the stylesheet.
"""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QRadioButton

from .. import icons, theme
from .focus import paint_focus_ring


class M3Segment(QRadioButton):
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setObjectName("segment")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(36)
        self.setIconSize(QSize(18, 18))

    def paintEvent(self, event):
        super().paintEvent(event)
        paint_focus_ring(self, 16, theme.c("on_primary") if self.isChecked() else theme.c("primary"), inset=1)


class SegmentedControl(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("segmented")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(0)
        self._layout = layout
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self.buttons: list[M3Segment] = []

    def add_segment(self, text: str, icon_name: str | None = None) -> M3Segment:
        button = M3Segment(text)
        if icon_name:
            button.setIcon(icons.icon(icon_name, theme.c("on_surface_variant"), 18))
        self._group.addButton(button, len(self.buttons))
        self._layout.addWidget(button)
        self.buttons.append(button)
        if len(self.buttons) == 1:
            button.setChecked(True)
        return button
