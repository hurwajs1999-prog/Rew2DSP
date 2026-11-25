"""Material 3 dialogs (replacement for QMessageBox)."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QVBoxLayout

from .. import icons, theme
from .button import M3Button

_KIND_ICON = {
    "info": "info",
    "ok": "check_circle",
    "success": "check_circle",
    "warn": "warning",
    "warning": "warning",
    "err": "error",
    "error": "error",
}


class M3Dialog(QDialog):
    """Material 3 dialog: icon, headline, body and right-aligned actions."""

    def __init__(self, parent=None, icon_name: str = "info", headline: str = "",
                 body: str = "", kind: str = "info", width: int = 480):
        super().__init__(parent)
        self.setWindowTitle(headline or "Rew2DSP")
        self.setModal(True)
        self.setMinimumWidth(width)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 20)
        layout.setSpacing(20)

        header = QHBoxLayout()
        header.setSpacing(16)

        icon_box = QFrame()
        icon_box.setObjectName("dialogIcon")
        icon_box.setProperty("kind", kind)
        icon_box.setFixedSize(44, 44)
        icon_layout = QVBoxLayout(icon_box)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_label = QLabel()
        color = theme.status_roles(kind)[0]
        icon_label.setPixmap(icons.pixmap(icon_name or _KIND_ICON.get(kind, "info"), color, 22))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout.addWidget(icon_label)
        header.addWidget(icon_box, 0, Qt.AlignmentFlag.AlignTop)

        text_column = QVBoxLayout()
        text_column.setSpacing(8)
        self.headline = QLabel(headline)
        self.headline.setObjectName("typeHeadline")
        self.headline.setWordWrap(True)
        text_column.addWidget(self.headline)

        self.body = QLabel(body)
        self.body.setObjectName("typeBodyMedium")
        self.body.setWordWrap(True)
        text_column.addWidget(self.body)
        header.addLayout(text_column, 1)
        layout.addLayout(header)

        self.actions = QHBoxLayout()
        self.actions.setSpacing(8)
        self.actions.addStretch(1)
        layout.addLayout(self.actions)

    def add_button(self, text: str, variant: str = "text", accept: bool = True,
                   default: bool = False) -> M3Button:
        button = M3Button(text, variant)
        button.setDefault(default)
        if accept:
            button.clicked.connect(self.accept)
        else:
            button.clicked.connect(self.reject)
        self.actions.addWidget(button)
        return button

    @classmethod
    def ask(cls, parent, headline: str, body: str, confirm_text: str,
            cancel_text: str, icon_name: str = "info", kind: str = "info",
            danger: bool = False) -> bool:
        dialog = cls(parent, icon_name=icon_name, headline=headline, body=body, kind=kind)
        dialog.add_button(cancel_text, "text", accept=False)
        dialog.add_button(confirm_text, "filledDanger" if danger else "filled",
                          accept=True, default=True)
        return dialog.exec() == QDialog.DialogCode.Accepted

    @classmethod
    def info(cls, parent, headline: str, body: str, icon_name: str = "info",
             kind: str = "info") -> None:
        dialog = cls(parent, icon_name=icon_name, headline=headline, body=body, kind=kind)
        dialog.add_button("OK", "filled", accept=True, default=True)
        dialog.exec()
