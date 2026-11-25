"""Material 3 surfaces: cards and section cards."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .. import icons, theme


class M3Card(QFrame):
    """Filled or outlined card with M3 shape and padding."""

    def __init__(self, parent=None, variant: str = "filled", padding: int = 20):
        super().__init__(parent)
        self.setObjectName("card")
        self.setProperty("variant", variant)
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(padding, padding, padding, padding)
        self.body.setSpacing(theme.SPACE["md"])


class SectionCard(M3Card):
    """Card with an icon + title header and an optional trailing widget."""

    def __init__(self, title: str, icon_name: str | None = None,
                 subtitle: str = "", parent=None, variant: str = "filled"):
        super().__init__(parent, variant=variant)
        header = QHBoxLayout()
        header.setSpacing(theme.SPACE["sm"])

        if icon_name:
            icon_label = QLabel()
            icon_label.setPixmap(icons.pixmap(icon_name, theme.c("primary"), 20))
            icon_label.setFixedSize(20, 20)
            header.addWidget(icon_label, 0, Qt.AlignmentFlag.AlignVCenter)

        titles = QVBoxLayout()
        titles.setSpacing(0)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("typeTitleMedium")
        titles.addWidget(self.title_label)
        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("typeBodySmall")
        self.subtitle_label.setVisible(bool(subtitle))
        titles.addWidget(self.subtitle_label)
        header.addLayout(titles)
        header.addStretch(1)

        self.header = header
        self.body.addLayout(header)

    def add_trailing(self, widget: QWidget) -> None:
        self.header.addWidget(widget, 0, Qt.AlignmentFlag.AlignVCenter)
