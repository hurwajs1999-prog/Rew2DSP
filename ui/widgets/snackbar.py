"""Material 3 snackbar (transient bottom message)."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QTimer, Qt
from PyQt6.QtWidgets import QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QPushButton

from .. import theme


class M3Snackbar(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("snackbar")
        self.setVisible(False)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 8, 10)
        layout.setSpacing(12)

        self.label = QLabel("")
        self.label.setObjectName("snackbarText")
        self.label.setWordWrap(True)
        layout.addWidget(self.label, 1)

        self.action = QPushButton("")
        self.action.setObjectName("snackbarAction")
        self.action.setCursor(Qt.CursorShape.PointingHandCursor)
        self.action.setVisible(False)
        self.action.clicked.connect(self._run_action)
        layout.addWidget(self.action, 0)

        self._effect = QGraphicsOpacityEffect(self)
        self._effect.setOpacity(0.0)
        self.setGraphicsEffect(self._effect)
        self._anim = QPropertyAnimation(self._effect, b"opacity", self)
        self._anim.setDuration(theme.MOTION["short"])
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide_message)
        self._callback = None
        self._message = ""
        self._action_text = ""

    def show_message(self, text: str, action_text: str = "", callback=None, timeout: int = 4500):
        self._message = text
        self._action_text = action_text
        self._callback = callback
        self.label.setText(text)
        self.action.setText(action_text)
        self.action.setVisible(bool(action_text))
        self.adjustSize()
        self._place()
        self.setVisible(True)
        self.raise_()
        self._anim.stop()
        self._anim.setStartValue(self._effect.opacity())
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.start()
        self._timer.start(timeout)

    def hide_message(self):
        self._anim.stop()
        self._anim.setStartValue(self._effect.opacity())
        self._anim.setEndValue(0.0)
        self._anim.finished.connect(self._after_hide)
        self._anim.start()

    def _after_hide(self):
        try:
            self._anim.finished.disconnect(self._after_hide)
        except TypeError:
            pass
        self.setVisible(False)

    def _run_action(self):
        callback = self._callback
        self.hide_message()
        if callback:
            callback()

    def _place(self):
        parent = self.parentWidget()
        if not parent:
            return
        self.adjustSize()
        width = min(max(self.sizeHint().width(), 320), parent.width() - 48)
        self.setFixedWidth(width)
        self.move((parent.width() - width) // 2, parent.height() - self.height() - 24)
