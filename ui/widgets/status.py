"""Inline status banner (replaces the old status console)."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel

from .. import icons, theme


class StatusBanner(QFrame):
    def __init__(self, text: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("banner")
        self.setProperty("kind", "info")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        self.icon_label = QLabel()
        self.icon_label.setFixedSize(20, 20)
        layout.addWidget(self.icon_label, 0, Qt.AlignmentFlag.AlignTop)

        self.label = QLabel(text)
        self.label.setObjectName("bannerText")
        self.label.setWordWrap(True)
        layout.addWidget(self.label, 1)

        self.set_status(text, "info")

    def set_status(self, text: str, kind: str = "info"):
        kind = kind or "info"
        self.label.setText(text)
        if self.property("kind") != kind:
            self.setProperty("kind", kind)
            self.style().unpolish(self)
            self.style().polish(self)
        icon_name = {
            "ok": "check_circle", "success": "check_circle",
            "warn": "warning", "warning": "warning",
            "err": "error", "error": "error",
        }.get(kind, "info")
        self.icon_label.setPixmap(icons.pixmap(icon_name, theme.status_roles(kind)[0], 20))
