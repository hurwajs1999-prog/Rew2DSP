"""QScrollArea that maps the vertical wheel to horizontal scrolling."""
from __future__ import annotations

from PyQt6.QtWidgets import QScrollArea


class WheelScrollArea(QScrollArea):
    """Used for the channel strip: wheel over the chips scrolls them sideways."""

    def wheelEvent(self, event):
        bar = self.horizontalScrollBar()
        if bar.maximum() <= bar.minimum():
            event.ignore()
            return
        delta = event.angleDelta().y() or event.angleDelta().x()
        bar.setValue(bar.value() - delta)
        event.accept()
