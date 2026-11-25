"""Material Symbols loader with runtime tinting.

Icons are bundled as SVG files in ``assets/icons``. Qt renders them once per
(name, color, size) combination and the result is cached, so re-theming costs a
single repaint per icon.
"""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer

from . import theme

_CACHE: dict[tuple[str, str, int], QIcon] = {}


def _render(name: str, color: str, size: int) -> QPixmap:
    path = theme.ASSETS_DIR / "icons" / f"{name}.svg"
    scale = 2  # render at 2x for crisp HiDPI output
    pixmap = QPixmap(size * scale, size * scale)
    pixmap.fill(Qt.GlobalColor.transparent)
    if not path.exists():
        return pixmap
    renderer = QSvgRenderer(str(path))
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), QColor(color))
    painter.end()
    pixmap.setDevicePixelRatio(scale)
    return pixmap


def pixmap(name: str, color: str | None = None, size: int = 24) -> QPixmap:
    return _render(name, color or theme.c("on_surface_variant"), size)


def icon(name: str, color: str | None = None, size: int = 24) -> QIcon:
    color = color or theme.c("on_surface_variant")
    key = (name, color, size)
    cached = _CACHE.get(key)
    if cached is not None:
        return cached
    result = QIcon(_render(name, color, size))
    _CACHE[key] = result
    return result


def clear_cache() -> None:
    _CACHE.clear()
