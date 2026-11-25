"""Material 3 text fields and selects."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, QSize, pyqtSignal, Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import (
    QComboBox, QFrame, QLabel, QLineEdit, QVBoxLayout, QWidget,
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

    def wheelEvent(self, event):
        # Do not steal the page scroll when the pointer merely hovers the select.
        if self.hasFocus():
            super().wheelEvent(event)
        else:
            event.ignore()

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


class M3NumberField(QWidget):
    """Compact numeric field with M3 chevrons.

    Qt's QSpinBox renders its inner line edit incorrectly on Windows (the value
    text disappears when the widget is styled), so this widget owns a plain
    QLineEdit plus two painted chevron hit areas instead.
    """

    valueChanged = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("numberField")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setMinimumHeight(44)
        self.setCursor(Qt.CursorShape.IBeamCursor)

        self._minimum = 0
        self._maximum = 999
        self._step = 1
        self._value = 0

        self.edit = QLineEdit(self)
        self.edit.setObjectName("numberEdit")
        self.edit.setValidator(QIntValidator(self))
        self.edit.setFrame(False)
        self.edit.editingFinished.connect(self._commit_text)
        self.setFocusProxy(self.edit)

    # -- geometry / painting ------------------------------------------------
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.edit.setGeometry(12, 2, max(0, self.width() - 48), self.height() - 4)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor(theme.c("on_surface_variant")), 1.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        x = self.width() - 22
        middle = self.height() / 2
        painter.drawLine(QPointF(x - 4, middle - 9), QPointF(x, middle - 13))
        painter.drawLine(QPointF(x, middle - 13), QPointF(x + 4, middle - 9))
        painter.drawLine(QPointF(x - 4, middle + 9), QPointF(x, middle + 13))
        painter.drawLine(QPointF(x, middle + 13), QPointF(x + 4, middle + 9))
        if self.edit.hasFocus():
            painter.setPen(QPen(QColor(theme.c("primary")), 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), theme.SHAPE["sm"], theme.SHAPE["sm"])
        painter.end()

    # -- interaction ----------------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and event.position().x() >= self.width() - 38:
            if event.position().y() < self.height() / 2:
                self.setValue(self._value + self._step)
            else:
                self.setValue(self._value - self._step)
            event.accept()
            return
        super().mousePressEvent(event)

    def wheelEvent(self, event):
        # Only change the value when the field is being edited; otherwise the
        # wheel belongs to the surrounding scroll area.
        if not self.edit.hasFocus():
            event.ignore()
            return
        self.setValue(self._value + (self._step if event.angleDelta().y() > 0 else -self._step))
        event.accept()

    def _commit_text(self):
        try:
            self.setValue(int(self.edit.text()))
        except ValueError:
            self.edit.setText(str(self._value))

    # -- value API (QSpinBox-compatible) --------------------------------------
    def setRange(self, minimum: int, maximum: int):
        self._minimum, self._maximum = int(minimum), int(maximum)
        self.setValue(self._value)

    def setSingleStep(self, step: int):
        self._step = max(1, int(step))

    def setValue(self, value: int):
        value = max(self._minimum, min(self._maximum, int(value)))
        changed = value != self._value
        self._value = value
        self.edit.setText(str(value))
        if changed:
            self.valueChanged.emit(value)

    def value(self) -> int:
        return self._value
