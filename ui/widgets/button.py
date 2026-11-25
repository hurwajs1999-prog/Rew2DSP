"""Material 3 buttons with a lightweight ripple."""
from __future__ import annotations

from PyQt6.QtCore import QPoint, QSize, QVariantAnimation, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QPushButton, QWidget

from .. import icons, theme
from .focus import paint_focus_ring

_ICON_COLOR = {
    "filled": "on_primary",
    "tonal": "on_secondary_container",
    "elevated": "primary",
    "outlined": "primary",
    "text": "primary",
    "danger": "error",
}


class _Ripple(QWidget):
    """Expanding translucent circle painted on top of a button."""

    def __init__(self, parent: QWidget, center: QPoint, color: str):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._center = center
        self._color = QColor(color)
        self._radius = 0.0
        self._alpha = 0
        self.setGeometry(parent.rect())
        radius_limit = max(
            ((center.x()) ** 2 + (center.y()) ** 2) ** 0.5,
            ((parent.width() - center.x()) ** 2 + (center.y()) ** 2) ** 0.5,
            ((center.x()) ** 2 + (parent.height() - center.y()) ** 2) ** 0.5,
            ((parent.width() - center.x()) ** 2 + (parent.height() - center.y()) ** 2) ** 0.5,
        )
        self._anim = QVariantAnimation(self)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setDuration(420)
        self._anim.valueChanged.connect(self._tick)
        self._anim.finished.connect(self.deleteLater)
        self._limit = radius_limit
        self.show()
        self._anim.start()

    def _tick(self, value):
        value = float(value)
        self._radius = self._limit * value
        self._alpha = int(56 * (1.0 - value))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor(self._color)
        color.setAlpha(self._alpha)
        painter.setBrush(color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(self._center, int(self._radius), int(self._radius))


class M3Button(QPushButton):
    """Filled / tonal / outlined / text / elevated / danger button."""

    def __init__(self, text: str = "", variant: str = "filled",
                 icon_name: str | None = None, parent=None):
        super().__init__(text, parent)
        self._variant = variant
        self.setProperty("variant", variant)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(40)
        if icon_name:
            self.setIcon(icons.icon(icon_name, theme.c(_ICON_COLOR.get(variant, "primary")), 18))
            self.setIconSize(QSize(18, 18))

    def paintEvent(self, event):
        super().paintEvent(event)
        ring = theme.c("on_primary") if self._variant == "filled" else (
            theme.c("on_error") if self._variant == "filledDanger" else theme.c("primary"))
        paint_focus_ring(self, 20, ring, inset=2)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.isEnabled():
            color = theme.c("on_primary") if self._variant == "filled" else theme.c("primary")
            ripple = _Ripple(self, event.position().toPoint(), color)
            ripple.lower()
        super().mousePressEvent(event)


class IconButton(QPushButton):
    """Compact 40x40 icon button (M3 standard icon button)."""

    def __init__(self, icon_name: str, tooltip: str = "", parent=None,
                 color: str | None = None, size: int = 20):
        super().__init__(parent)
        self.setObjectName("iconButton")
        self.setProperty("variant", "text")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(40, 40)
        self.setIcon(icons.icon(icon_name, color or theme.c("on_surface_variant"), size))
        self.setIconSize(QSize(size, size))
        if tooltip:
            self.setToolTip(tooltip)

    def set_icon(self, icon_name: str, color: str | None = None, size: int = 20):
        self.setIcon(icons.icon(icon_name, color or theme.c("on_surface_variant"), size))

    def paintEvent(self, event):
        super().paintEvent(event)
        paint_focus_ring(self, 20, inset=2)
