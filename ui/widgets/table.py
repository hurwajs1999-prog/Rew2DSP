"""Material 3 table used for the band list."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView, QHBoxLayout, QHeaderView, QLabel, QTableWidget,
    QVBoxLayout, QWidget,
)

from .. import icons, theme


class M3Table(QTableWidget):
    def __init__(self, rows: int = 0, columns: int = 0, parent=None):
        super().__init__(rows, columns, parent)
        self.setObjectName("dataTable")
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(44)
        self.setShowGrid(False)
        self.setAlternatingRowColors(False)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.horizontalHeader().setHighlightSections(False)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.horizontalHeader().setFixedHeight(44)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._empty_text = ""
        self._empty_icon = "table_rows"
        self._empty = QWidget(self.viewport())
        empty_layout = QVBoxLayout(self._empty)
        empty_layout.setContentsMargins(0, 0, 0, 0)
        empty_layout.setSpacing(8)
        empty_layout.addStretch(1)
        self._empty_icon_label = QLabel()
        self._empty_icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(self._empty_icon_label)
        self._empty_label = QLabel("")
        self._empty_label.setObjectName("typeBodySmall")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(self._empty_label)
        empty_layout.addStretch(1)
        self._empty.hide()

    def set_empty_text(self, text: str, icon_name: str = "table_rows"):
        self._empty_text = text
        self._empty_icon = icon_name
        self._empty_label.setText(text)
        self._empty_icon_label.setPixmap(icons.pixmap(icon_name, theme.c("outline"), 40))

    def set_empty(self, empty: bool):
        self._empty.setVisible(bool(empty) and bool(self._empty_text))
        if empty:
            self._empty.raise_()

    def wheelEvent(self, event):
        bar = self.verticalScrollBar()
        if bar.maximum() <= bar.minimum():
            event.ignore()          # nothing to scroll inside the table
            return
        delta = event.angleDelta().y()
        at_top = bar.value() <= bar.minimum()
        at_bottom = bar.value() >= bar.maximum()
        if (delta > 0 and at_top) or (delta < 0 and at_bottom):
            event.ignore()          # let the page continue scrolling
            return
        super().wheelEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._empty.setGeometry(self.viewport().rect())
