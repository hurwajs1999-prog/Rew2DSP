"""Material 3 primary tabs with keyboard arrow navigation."""
from __future__ import annotations

from PyQt6.QtCore import QEvent, QSize, pyqtSignal, Qt
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QPushButton

from .. import icons, theme


class M3Tab(QPushButton):
    def __init__(self, text: str, icon_name: str | None = None, parent=None):
        super().__init__(text, parent)
        self.setObjectName("tab")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(48)
        self.setIconSize(QSize(20, 20))
        if icon_name:
            self.setIcon(icons.icon(icon_name, theme.c("on_surface_variant"), 20))


class M3Tabs(QFrame):
    currentChanged = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("tabs")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self._layout = layout
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self.buttons: list[M3Tab] = []

    def add_tab(self, text: str, icon_name: str | None = None) -> M3Tab:
        button = M3Tab(text, icon_name)
        index = len(self.buttons)
        self._group.addButton(button, index)
        self._layout.addWidget(button)
        self.buttons.append(button)
        button.clicked.connect(lambda _=False, i=index: self.currentChanged.emit(i))
        button.installEventFilter(self)
        if index == 0:
            button.setChecked(True)
        return button

    def add_stretch(self):
        self._layout.addStretch(1)

    def set_current(self, index: int):
        if 0 <= index < len(self.buttons):
            self.buttons[index].setChecked(True)
            self.currentChanged.emit(index)

    def eventFilter(self, obj, event):
        # Left/Right arrows move between tabs, as expected from M3 tabs.
        if isinstance(obj, M3Tab) and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right):
                index = self.buttons.index(obj)
                step = -1 if event.key() == Qt.Key.Key_Left else 1
                target = (index + step) % len(self.buttons)
                self.buttons[target].setChecked(True)
                self.buttons[target].setFocus(Qt.FocusReason.TabFocusReason)
                self.currentChanged.emit(target)
                return True
        return super().eventFilter(obj, event)
