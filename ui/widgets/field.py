"""Material 3 text fields and selects."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QAbstractSpinBox, QComboBox, QFrame, QLabel, QLineEdit, QSpinBox, QVBoxLayout, QWidget,
)

from .. import theme


class M3TextField(QWidget):
    """Outlined text field with an external label and optional supporting text."""

    def __init__(self, label: str = "", text: str = "", placeholder: str = "",
                 parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(theme.SPACE["xs"])

        self.label = QLabel(label)
        self.label.setObjectName("typeLabelSmall")
        self.label.setVisible(bool(label))
        layout.addWidget(self.label)

        self.line = QLineEdit(text)
        self.line.setObjectName("textField")
        self.line.setMinimumHeight(44)
        if placeholder:
            self.line.setPlaceholderText(placeholder)
        layout.addWidget(self.line)

        self.supporting = QLabel("")
        self.supporting.setObjectName("typeBodySmall")
        self.supporting.setVisible(False)
        layout.addWidget(self.supporting)

    # QLineEdit-compatible API ------------------------------------------------
    def text(self) -> str:
        return self.line.text()

    def setText(self, value: str) -> None:
        self.line.setText(value)

    def setReadOnly(self, value: bool) -> None:
        self.line.setReadOnly(value)

    def setPlaceholderText(self, value: str) -> None:
        self.line.setPlaceholderText(value)

    def set_error(self, message: str = "") -> None:
        self.line.setProperty("error", bool(message))
        self.line.style().unpolish(self.line)
        self.line.style().polish(self.line)
        self.supporting.setText(message)
        self.supporting.setVisible(bool(message))


class M3Select(QComboBox):
    """Combo box rendered as an M3 outlined select with a dark/light popup."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("select")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(44)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor(theme.c("on_surface_variant")), 1.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        x = self.width() - 22
        y = self.height() / 2 - 3
        painter.drawLine(QPointF(x - 4, y), QPointF(x, y + 4))
        painter.drawLine(QPointF(x, y + 4), QPointF(x + 4, y))
        painter.end()

    def showPopup(self):
        super().showPopup()
        popup = self.view().window()
        popup.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        # Qt draws its own light frame around the list; repaint it with the
        # theme surface so no white stripe appears in the dark theme.
        popup.setStyleSheet(
            f"QFrame {{ background-color: {theme.c('surface_container')};"
            f" border: 1px solid {theme.c('outline_variant')}; border-radius: 8px; }}"
            f" QAbstractItemView {{ background: transparent; border: none; outline: none; }}"
        )
        popup.setMinimumWidth(max(self.width(), 220))


class M3SpinBox(QSpinBox):
    """Spin box with M3 chevrons drawn by the widget itself.

    Qt's Fusion arrows are nearly invisible on the dark surface, so the native
    buttons are disabled and two chevrons are painted on the right edge.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.setMinimumHeight(44)

    def _chevron_rects(self):
        x = self.width() - 26
        middle = self.height() / 2
        return (
            QRectF(x, middle - 13, 14, 10),
            QRectF(x, middle + 3, 14, 10),
        )

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor(theme.c("on_surface_variant")), 1.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        for rect, up in zip(self._chevron_rects(), (True, False)):
            cx, cy = rect.center().x(), rect.center().y()
            if up:
                painter.drawLine(QPointF(cx - 4, cy + 2), QPointF(cx, cy - 2))
                painter.drawLine(QPointF(cx, cy - 2), QPointF(cx + 4, cy + 2))
            else:
                painter.drawLine(QPointF(cx - 4, cy - 2), QPointF(cx, cy + 2))
                painter.drawLine(QPointF(cx, cy + 2), QPointF(cx + 4, cy - 2))
        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and event.position().x() >= self.width() - 34:
            if event.position().y() < self.height() / 2:
                self.stepUp()
            else:
                self.stepDown()
            event.accept()
            return
        super().mousePressEvent(event)
