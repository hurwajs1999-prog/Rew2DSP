"""Material 3 design tokens for Rew2DSP.

Single source of truth for color roles, typography, shape, spacing, motion and
elevation. Every widget and the generated stylesheet read from here, so the
whole UI switches between light and dark with one call.
"""
from __future__ import annotations

import sys
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = APP_ROOT / "assets"

# ---------------------------------------------------------------------------
# Color palettes (Material 3 baseline, violet accent)
# ---------------------------------------------------------------------------
_DARK = {
    "primary": "#D0BCFF",
    "on_primary": "#381E72",
    "primary_container": "#4F378B",
    "on_primary_container": "#EADDFF",
    "secondary": "#CCC2DC",
    "on_secondary": "#332D41",
    "secondary_container": "#4A4458",
    "on_secondary_container": "#E8DEF8",
    "tertiary": "#EFB8C8",
    "on_tertiary": "#492532",
    "tertiary_container": "#633B48",
    "on_tertiary_container": "#FFD8E4",
    "error": "#F2B8B5",
    "on_error": "#601410",
    "error_container": "#8C1D18",
    "on_error_container": "#F9DEDC",
    "surface": "#141218",
    "surface_container_lowest": "#0F0D13",
    "surface_container_low": "#1D1B20",
    "surface_container": "#211F26",
    "surface_container_high": "#2B2930",
    "surface_container_highest": "#36343B",
    "on_surface": "#E6E0E9",
    "on_surface_variant": "#CAC4D0",
    "outline": "#938F99",
    "outline_variant": "#49454F",
    "inverse_surface": "#E6E0E9",
    "inverse_on_surface": "#322F35",
    "success": "#7BD88F",
    "on_success": "#00391A",
    "success_container": "#00522A",
    "on_success_container": "#96F7AB",
    "warning": "#FFD479",
    "on_warning": "#3F2E00",
    "warning_container": "#5C4500",
    "on_warning_container": "#FFE08F",
    "scrim": "#000000",
}

_LIGHT = {
    "primary": "#6750A4",
    "on_primary": "#FFFFFF",
    "primary_container": "#EADDFF",
    "on_primary_container": "#21005D",
    "secondary": "#625B71",
    "on_secondary": "#FFFFFF",
    "secondary_container": "#E8DEF8",
    "on_secondary_container": "#1D192B",
    "tertiary": "#7D5260",
    "on_tertiary": "#FFFFFF",
    "tertiary_container": "#FFD8E4",
    "on_tertiary_container": "#31111D",
    "error": "#B3261E",
    "on_error": "#FFFFFF",
    "error_container": "#F9DEDC",
    "on_error_container": "#410E0B",
    "surface": "#FEF7FF",
    "surface_container_lowest": "#FFFFFF",
    "surface_container_low": "#F7F2FA",
    "surface_container": "#F3EDF7",
    "surface_container_high": "#ECE6F0",
    "surface_container_highest": "#E6E0E9",
    "on_surface": "#1D1B20",
    "on_surface_variant": "#49454F",
    "outline": "#79747E",
    "outline_variant": "#CAC4D0",
    "inverse_surface": "#322F35",
    "inverse_on_surface": "#F5EFF7",
    "success": "#146C2E",
    "on_success": "#FFFFFF",
    "success_container": "#C4EED0",
    "on_success_container": "#00210B",
    "warning": "#7A5900",
    "on_warning": "#FFFFFF",
    "warning_container": "#FFDF9C",
    "on_warning_container": "#261900",
    "scrim": "#000000",
}


# ---------------------------------------------------------------------------
# Color helpers
# ---------------------------------------------------------------------------
def _rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def mix(a: str, b: str, t: float) -> str:
    """Blends color ``a`` towards ``b`` (0..1). Used for Material state layers."""
    ra, ga, ba = _rgb(a)
    rb, gb, bb = _rgb(b)
    return "#%02X%02X%02X" % (
        round(ra + (rb - ra) * t),
        round(ga + (gb - ga) * t),
        round(ba + (bb - ba) * t),
    )


def _luminance(hex_color: str) -> float:
    r, g, b = (v / 255 for v in _rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _expand(base: dict[str, str]) -> dict[str, str]:
    """Adds derived roles (state layers, disabled tints) to a palette."""
    t = dict(base)
    t["primary_hover"] = mix(t["primary"], t["on_primary"], 0.08)
    t["primary_pressed"] = mix(t["primary"], t["on_primary"], 0.14)
    t["primary_container_hover"] = mix(t["primary_container"], t["on_primary_container"], 0.08)
    t["secondary_container_hover"] = mix(t["secondary_container"], t["on_secondary_container"], 0.08)
    t["error_hover"] = mix(t["error"], t["on_error"], 0.08)
    t["outline_hover"] = mix(t["outline"], t["on_surface"], 0.12)
    t["primary_overlay"] = mix(t["surface"], t["primary"], 0.08)
    t["primary_overlay_pressed"] = mix(t["surface"], t["primary"], 0.13)
    t["error_overlay"] = mix(t["surface"], t["error"], 0.10)
    t["surface_hover"] = mix(t["surface_container"], t["on_surface"], 0.06)
    t["surface_pressed"] = mix(t["surface_container"], t["on_surface"], 0.10)
    t["on_surface_disabled"] = mix(t["on_surface"], t["surface"], 0.62)
    t["outline_disabled"] = mix(t["outline"], t["surface"], 0.55)
    t["shadow"] = "#000000"
    t["chart_fill_top"] = mix(t["surface_container_low"], t["primary"], 0.22)
    t["chart_fill_bottom"] = mix(t["surface_container_low"], t["primary"], 0.02)
    t["chart_grid"] = mix(t["surface_container_low"], t["outline_variant"], 0.55)
    t["chart_axis"] = t["on_surface_variant"]
    return t


DARK = _expand(_DARK)
LIGHT = _expand(_LIGHT)

_mode = "dark"
_tokens = DARK


def set_mode(mode: str) -> None:
    """Switches the active palette ('dark' or 'light')."""
    global _mode, _tokens
    _mode = "light" if str(mode).lower() == "light" else "dark"
    _tokens = LIGHT if _mode == "light" else DARK


def mode() -> str:
    return _mode


def is_dark() -> bool:
    return _mode == "dark"


def tokens() -> dict[str, str]:
    return _tokens


def c(role: str) -> str:
    """Returns a color for a token role (falls back to the role name)."""
    return _tokens.get(role, role)


# ---------------------------------------------------------------------------
# Typography (px, portable across platforms)
# ---------------------------------------------------------------------------
FONT_FAMILY = "Roboto"
FONT_STACK = "'Roboto', 'Segoe UI', 'Noto Sans', sans-serif"

TYPE = {
    "display_small": (36, 44, 400),
    "headline_small": (24, 32, 400),
    "title_large": (22, 28, 500),
    "title_medium": (16, 24, 500),
    "title_small": (14, 20, 500),
    "body_large": (16, 24, 400),
    "body_medium": (14, 20, 400),
    "body_small": (12, 16, 400),
    "label_large": (14, 20, 500),
    "label_medium": (12, 16, 500),
    "label_small": (11, 16, 500),
}

# ---------------------------------------------------------------------------
# Shape, spacing, motion
# ---------------------------------------------------------------------------
SHAPE = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 28, "full": 999}
SPACE = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "xxl": 32}

MOTION = {
    "short": 150,
    "medium": 250,
    "long": 300,
    "easing": "OutCubic",
}

ELEVATION = {
    0: (0, 0, 0.0),
    1: (1, 6, 0.16),
    2: (2, 12, 0.20),
    3: (4, 20, 0.26),
}

# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------
_fonts_loaded = False


def load_fonts() -> None:
    """Registers the bundled Roboto weights (no-op when already loaded)."""
    global _fonts_loaded
    if _fonts_loaded:
        return
    from PyQt6.QtGui import QFontDatabase

    folder = ASSETS_DIR / "fonts"
    for name in ("Roboto-Regular.ttf", "Roboto-Medium.ttf", "Roboto-Bold.ttf"):
        path = folder / name
        if path.exists():
            QFontDatabase.addApplicationFont(str(path))
    _fonts_loaded = True


def status_roles(kind: str) -> tuple[str, str]:
    """Returns (foreground, container) colors for a semantic status kind."""
    kind = (kind or "info").lower()
    if kind in ("ok", "success"):
        return c("on_success_container"), c("success_container")
    if kind in ("warn", "warning"):
        return c("on_warning_container"), c("warning_container")
    if kind in ("err", "error"):
        return c("on_error_container"), c("error_container")
    return c("on_primary_container"), c("primary_container")
