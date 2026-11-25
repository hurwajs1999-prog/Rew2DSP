"""Material 3 segmented button.

Keeps plain QRadioButtons inside so existing code (isChecked / setChecked /
toggled) works unchanged, but the indicators are hidden by the stylesheet.
"""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QRadioButton

from .. import icons, theme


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
        self.buttons: list[QRadioButton] = []

    def add_segment(self, text: str, icon_name: str | None = None) -> QRadioButton:
        button = QRadioButton(text)
        button.setObjectName("segment")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(36)
        button.setIconSize(QSize(18, 18))
        if icon_name:
            button.setIcon(icons.icon(icon_name, theme.c("on_surface_variant"), 18))
        self._group.addButton(button, len(self.buttons))
        self._layout.addWidget(button)
        self.buttons.append(button)
        if len(self.buttons) == 1:
            button.setChecked(True)
        return button
