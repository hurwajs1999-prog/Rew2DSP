"""EQ response chart with Material 3 styling."""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen,
)
from PyQt6.QtWidgets import QSizePolicy, QWidget

from .. import icons, theme

DB_MIN, DB_MAX = -18.0, 12.0
F_MIN, F_MAX = 20.0, 20000.0
GRID_DB = (12, 6, 0, -6, -12, -18)
GRID_HZ = (20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000)


def calculate_eq_response_curve(filters: List[Dict[str, any]], num_points: int = 250) -> List[Tuple[float, float]]:
    """Approximates the summed EQ magnitude response (log-spaced points)."""
    min_log = math.log10(F_MIN)
    max_log = math.log10(F_MAX)
    freqs = [10.0 ** (min_log + (max_log - min_log) * (i / (num_points - 1))) for i in range(num_points)]

    if not filters:
        return [(f, 0.0) for f in freqs]

    parsed = []
    for f in filters:
        if not f.get("enabled", True):
            continue
        try:
            fc = float(f.get("freq", 1000.0))
            gain = float(f.get("gain", 0.0))
            q = max(0.1, float(f.get("q", 1.0)))
            if fc > 0:
                parsed.append((fc, gain, q))
        except (TypeError, ValueError):
            continue

    curve = []
    for f in freqs:
        total = 0.0
        for fc, gain, q in parsed:
            ratio = (f ** 2 - fc ** 2) / (f * fc)
            total += gain / (1.0 + (q * ratio) ** 2)
        curve.append((f, total))
    return curve


class EQCurveWidget(QWidget):
    """Frequency response plot with hover tooltips for individual bands."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.filters: List[Dict[str, any]] = []
        self._empty_text = "Load a REW file to see the EQ curve"
        self._hover_index: int | None = None
        self.setMinimumHeight(320)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMouseTracking(True)

    def set_filters(self, filters: List[Dict[str, any]]):
        self.filters = filters or []
        self.update()

    def set_empty_text(self, text: str):
        self._empty_text = text
        self.update()

    # -- coordinate helpers -------------------------------------------------
    def _plot_rect(self) -> QRectF:
        return QRectF(56, 20, max(1, self.width() - 80), max(1, self.height() - 52))

    def _f_to_x(self, freq: float) -> float:
        rect = self._plot_rect()
        lf = math.log10(max(F_MIN, min(F_MAX, freq)))
        return rect.left() + (lf - math.log10(F_MIN)) / (math.log10(F_MAX) - math.log10(F_MIN)) * rect.width()

    def _db_to_y(self, db: float) -> float:
        rect = self._plot_rect()
        clamped = max(DB_MIN, min(DB_MAX, db))
        return rect.top() + (DB_MAX - clamped) / (DB_MAX - DB_MIN) * rect.height()

    # -- interaction --------------------------------------------------------
    def mouseMoveEvent(self, event):
        hover = None
        pos = event.position()
        for index, filt in enumerate(self.filters):
            if not filt.get("enabled", True):
                continue
            try:
                point = QPointF(self._f_to_x(float(filt["freq"])), self._db_to_y(float(filt["gain"])))
            except (KeyError, TypeError, ValueError):
                continue
            if (point - pos).manhattanLength() < 26:
                hover = index
                break
        if hover != self._hover_index:
            self._hover_index = hover
            self.setCursor(Qt.CursorShape.PointingHandCursor if hover is not None else Qt.CursorShape.ArrowCursor)
            self.update()

    def leaveEvent(self, event):
        if self._hover_index is not None:
            self._hover_index = None
            self.update()

    # -- painting -----------------------------------------------------------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        w, h = self.width(), self.height()
        radius = theme.SHAPE["md"]
        background = QPainterPath()
        background.addRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), radius, radius)
        painter.fillPath(background, QColor(theme.c("surface_container_low")))
        painter.save()
        painter.setClipPath(background)

        rect = self._plot_rect()
        axis_font = QFont(theme.FONT_FAMILY)
        axis_font.setPixelSize(theme.TYPE["label_small"][0])
        painter.setFont(axis_font)

        # Horizontal grid + dB labels
        for db in GRID_DB:
            y = self._db_to_y(db)
            if db == 0:
                painter.setPen(QPen(QColor(theme.c("outline")), 1.2))
            else:
                painter.setPen(QPen(QColor(theme.c("chart_grid")), 1))
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            painter.setPen(QColor(theme.c("chart_axis")))
            painter.drawText(QRectF(0, y - 9, rect.left() - 10, 18),
                             int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
                             "0 dB" if db == 0 else f"{db:+d} dB")

        # Vertical grid + frequency labels
        for hz in GRID_HZ:
            x = self._f_to_x(hz)
            painter.setPen(QPen(QColor(theme.c("chart_grid")), 1))
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            painter.setPen(QColor(theme.c("chart_axis")))
            label = f"{int(hz / 1000)}k" if hz >= 1000 else str(hz)
            painter.drawText(QRectF(x - 22, rect.bottom() + 6, 44, 18),
                             int(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop), label)

        if not self.filters:
            self._paint_empty(painter, rect)
            painter.restore()
            self._paint_border(painter, w, h, radius)
            return

        curve_data = calculate_eq_response_curve(self.filters, num_points=260)
        zero_y = self._db_to_y(0.0)

        line = QPainterPath()
        fill = QPainterPath()
        first = True
        for freq, db in curve_data:
            x, y = self._f_to_x(freq), self._db_to_y(db)
            if first:
                line.moveTo(x, y)
                fill.moveTo(x, zero_y)
                fill.lineTo(x, y)
                first = False
            else:
                line.lineTo(x, y)
                fill.lineTo(x, y)
        fill.lineTo(self._f_to_x(F_MAX), zero_y)
        fill.closeSubpath()

        primary = QColor(theme.c("primary"))
        gradient = QLinearGradient(0, rect.top(), 0, rect.bottom())
        top = QColor(primary)
        top.setAlpha(64)
        bottom = QColor(primary)
        bottom.setAlpha(6)
        gradient.setColorAt(0.0, top)
        gradient.setColorAt(1.0, bottom)
        painter.fillPath(fill, gradient)

        painter.strokePath(line, QPen(primary, 2.4, Qt.PenStyle.SolidLine,
                                      Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))

        # Band nodes
        node_font = QFont(theme.FONT_FAMILY)
        node_font.setPixelSize(theme.TYPE["label_small"][0])
        node_font.setWeight(QFont.Weight.Medium)
        painter.setFont(node_font)
        last_x = None
        for index, filt in enumerate(self.filters):
            if not filt.get("enabled", True):
                continue
            try:
                fx = self._f_to_x(float(filt["freq"]))
                fy = self._db_to_y(float(filt["gain"]))
            except (KeyError, TypeError, ValueError):
                continue
            hovered = index == self._hover_index
            painter.setPen(QPen(QColor(theme.c("surface")), 2))
            painter.setBrush(QColor(theme.c("tertiary")) if hovered else primary)
            radius_node = 6 if hovered else 4.5
            painter.drawEllipse(QPointF(fx, fy), radius_node, radius_node)

            if last_x is None or abs(fx - last_x) >= 30:
                gain = float(filt["gain"])
                offset = -16 if gain >= 0 else 8
                painter.setPen(QColor(theme.c("on_surface_variant")))
                painter.drawText(QRectF(fx - 16, fy + offset, 32, 14),
                                 int(Qt.AlignmentFlag.AlignCenter), f"#{filt['band']}")
                last_x = fx

        if self._hover_index is not None:
            self._paint_tooltip(painter, self.filters[self._hover_index])

        painter.restore()
        self._paint_border(painter, w, h, radius)

    def _paint_empty(self, painter: QPainter, rect: QRectF):
        pixmap = icons.pixmap("graphic_eq", theme.c("outline"), 48)
        painter.drawPixmap(int(rect.center().x() - 24), int(rect.center().y() - 48), pixmap)
        painter.setPen(QColor(theme.c("on_surface_variant")))
        font = QFont(theme.FONT_FAMILY)
        font.setPixelSize(theme.TYPE["body_medium"][0])
        painter.setFont(font)
        painter.drawText(QRectF(rect.left(), rect.center().y() + 8, rect.width(), 24),
                         int(Qt.AlignmentFlag.AlignCenter), self._empty_text)

    def _paint_tooltip(self, painter: QPainter, filt: dict):
        text = f"#{filt.get('band')}   {filt.get('freq')} Hz   {filt.get('gain')} dB   Q {filt.get('q')}"
        font = QFont(theme.FONT_FAMILY)
        font.setPixelSize(theme.TYPE["label_medium"][0])
        painter.setFont(font)
        metrics = painter.fontMetrics()
        width = metrics.horizontalAdvance(text) + 24
        height = 32
        x = self._f_to_x(float(filt["freq"])) + 12
        y = self._db_to_y(float(filt["gain"])) - height - 10
        x = max(8, min(x, self.width() - width - 8))
        y = max(8, y)
        bubble = QRectF(x, y, width, height)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(theme.c("inverse_surface")))
        painter.drawRoundedRect(bubble, theme.SHAPE["sm"], theme.SHAPE["sm"])
        painter.setPen(QColor(theme.c("inverse_on_surface")))
        painter.drawText(bubble, int(Qt.AlignmentFlag.AlignCenter), text)

    def _paint_border(self, painter: QPainter, w: int, h: int, radius: int):
        painter.setPen(QPen(QColor(theme.c("outline_variant")), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), radius, radius)
