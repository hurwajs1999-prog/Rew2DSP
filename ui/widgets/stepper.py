"""Calibration stepper (4 measurement points)."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from .. import icons, theme


class StepItem(QFrame):
    def __init__(self, index: int, title: str, parent=None):
        super().__init__(parent)
        self.setObjectName("step")
        self.setProperty("state", "idle")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        self.badge = QLabel(str(index + 1))
        self.badge.setObjectName("stepBadge")
        self.badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge.setFixedSize(28, 28)
        layout.addWidget(self.badge)

        text_col = QVBoxLayout()
        text_col.setSpacing(0)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("typeLabelMedium")
        self.value_label = QLabel("—")
        self.value_label.setObjectName("typeBodySmall")
        text_col.addWidget(self.title_label)
        text_col.addWidget(self.value_label)
        layout.addLayout(text_col, 1)

        self.check_icon = QLabel()
        self.check_icon.setFixedSize(18, 18)
        self.check_icon.setVisible(False)
        layout.addWidget(self.check_icon)

    def set_state(self, state: str):
        if self.property("state") == state:
            return
        self.setProperty("state", state)
        self.style().unpolish(self)
        self.style().polish(self)
        self.check_icon.setVisible(state == "done")
        if state == "done":
            self.check_icon.setPixmap(icons.pixmap("check", theme.c("success"), 18))
        self.update()

    def set_value(self, value: str, color: str | None = None):
        self.value_label.setText(value)
        self.value_label.setStyleSheet(f"color: {color};" if color else "")


class CalibrationStepper(QFrame):
    def __init__(self, titles: list[str], parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self.items: list[StepItem] = []
        for index, title in enumerate(titles):
            item = StepItem(index, title)
            layout.addWidget(item)
            self.items.append(item)

    def reset(self, titles: list[str] | None = None):
        for index, item in enumerate(self.items):
            if titles and index < len(titles):
                item.title_label.setText(titles[index])
            item.set_state("idle")
            item.set_value("—")

    def set_active(self, index: int):
        for i, item in enumerate(self.items):
            if i < index:
                item.set_state("done")
            elif i == index:
                item.set_state("active")
            else:
                item.set_state("idle")
