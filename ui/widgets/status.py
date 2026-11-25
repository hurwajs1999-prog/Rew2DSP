"""Inline status banner used in the fixed status footer."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel

from .. import icons, theme


class StatusBanner(QFrame):
    def __init__(self, text: str = "", parent=None, compact: bool = False):
        super().__init__(parent)
        self.setObjectName("banner")
        self.setProperty("kind", "info")
        layout = QHBoxLayout(self)
        if compact:
            layout.setContentsMargins(12, 8, 12, 8)
        else:
            layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)
        self.setMinimumHeight(40)

        self.icon_label = QLabel()
        icon_size = 18 if compact else 20
        self.icon_label.setFixedSize(icon_size, icon_size)
        layout.addWidget(self.icon_label, 0, Qt.AlignmentFlag.AlignVCenter)

        self.label = QLabel(text)
        self.label.setObjectName("bannerText")
        self.label.setWordWrap(True)
        layout.addWidget(self.label, 1)

        self.set_status(text, "info")

    def set_status(self, text: str, kind: str = "info"):
        kind = kind or "info"
        self.label.setText(text)
        self.label.setToolTip(text)
        if self.property("kind") != kind:
            self.setProperty("kind", kind)
            self.style().unpolish(self)
            self.style().polish(self)
        icon_name = {
            "neutral": "info",
            "ok": "check_circle", "success": "check_circle",
            "warn": "warning", "warning": "warning",
            "err": "error", "error": "error",
        }.get(kind, "info")
        size = self.icon_label.width()
        color = theme.c("on_surface_variant") if kind == "neutral" else theme.status_roles(kind)[0]
        self.icon_label.setPixmap(icons.pixmap(icon_name, color, size))
