"""Material 3 stylesheet generated from the active theme tokens."""
from __future__ import annotations

from . import theme


def build_stylesheet() -> str:
    t = theme.tokens()
    font = theme.FONT_STACK

    return f"""
/* ---------------------------------------------------------------- base */
* {{ outline: none; }}
QWidget {{
    font-family: {font};
    font-size: {theme.TYPE['body_medium'][0]}px;
    color: {t['on_surface']};
    background: transparent;
}}
QMainWindow, QDialog {{ background-color: {t['surface']}; }}
QToolTip {{
    background-color: {t['inverse_surface']};
    color: {t['inverse_on_surface']};
    border: none; border-radius: {theme.SHAPE['sm']}px;
    padding: 6px 10px; font-size: {theme.TYPE['body_small'][0]}px;
}}

/* ---------------------------------------------------------- typography */
QLabel#typeDisplaySmall {{ font-size: {theme.TYPE['display_small'][0]}px; font-weight: 400; }}
QLabel#typeHeadline {{ font-size: {theme.TYPE['headline_small'][0]}px; font-weight: 400; }}
QLabel#typeTitleLarge {{ font-size: {theme.TYPE['title_large'][0]}px; font-weight: 500; }}
QLabel#typeTitleMedium {{ font-size: {theme.TYPE['title_medium'][0]}px; font-weight: 500; }}
QLabel#typeTitleSmall {{ font-size: {theme.TYPE['title_small'][0]}px; font-weight: 500; }}
QLabel#typeBodyLarge {{ font-size: {theme.TYPE['body_large'][0]}px; }}
QLabel#typeBodyMedium {{ font-size: {theme.TYPE['body_medium'][0]}px; }}
QLabel#typeBodySmall {{ font-size: {theme.TYPE['body_small'][0]}px; color: {t['on_surface_variant']}; }}
QLabel#typeLabelLarge {{ font-size: {theme.TYPE['label_large'][0]}px; font-weight: 500; }}
QLabel#typeLabelMedium {{ font-size: {theme.TYPE['label_medium'][0]}px; font-weight: 500; }}
QLabel#typeLabelSmall {{ font-size: {theme.TYPE['label_small'][0]}px; font-weight: 500; color: {t['on_surface_variant']}; }}
QLabel#muted {{ color: {t['on_surface_variant']}; }}

/* ------------------------------------------------------------- app bar */
QFrame#appBar {{
    background-color: {t['surface_container']};
    border-bottom: 1px solid {t['outline_variant']};
}}
QLabel#appTitle {{ font-size: {theme.TYPE['title_large'][0]}px; font-weight: 500; color: {t['on_surface']}; }}
QLabel#appSubtitle {{ font-size: {theme.TYPE['label_small'][0]}px; color: {t['on_surface_variant']}; }}

/* --------------------------------------------------- app bar / chips */
QFrame#channelBar {{
    background-color: {t['surface']};
    border-bottom: 1px solid {t['outline_variant']};
}}
QLabel#statusChip {{
    background-color: {t['primary_container']};
    color: {t['on_primary_container']};
    border-radius: {theme.SHAPE['sm']}px;
    padding: 6px 12px; font-size: {theme.TYPE['label_medium'][0]}px; font-weight: 500;
}}
QLabel#statusChip[kind="ok"] {{ background-color: {t['success_container']}; color: {t['on_success_container']}; }}
QLabel#statusChip[kind="warn"] {{ background-color: {t['warning_container']}; color: {t['on_warning_container']}; }}
QLabel#statusChip[kind="err"] {{ background-color: {t['error_container']}; color: {t['on_error_container']}; }}
QLabel#chipStatic {{
    background-color: {t['surface_container_high']};
    color: {t['on_surface_variant']};
    border-radius: {theme.SHAPE['sm']}px;
    padding: 4px 10px; font-size: {theme.TYPE['label_medium'][0]}px; font-weight: 500;
}}
QLabel#chipStatic[kind="ok"] {{ background-color: {t['success_container']}; color: {t['on_success_container']}; }}
QLabel#chipStatic[kind="warn"] {{ background-color: {t['warning_container']}; color: {t['on_warning_container']}; }}
QLabel#chipStatic[kind="err"] {{ background-color: {t['error_container']}; color: {t['on_error_container']}; }}

/* --------------------------------------------------------------- cards */
QFrame#card {{
    background-color: {t['surface_container']};
    border: 1px solid transparent;
    border-radius: {theme.SHAPE['md']}px;
}}
QFrame#card[variant="outlined"] {{
    background-color: {t['surface']};
    border: 1px solid {t['outline_variant']};
}}
QFrame#card[variant="low"] {{ background-color: {t['surface_container_low']}; }}
QFrame#card[variant="high"] {{ background-color: {t['surface_container_high']}; }}

/* ------------------------------------------------------------- buttons */
QPushButton {{
    border: none; border-radius: 20px;
    padding: 0 24px; min-height: 40px;
    font-size: {theme.TYPE['label_large'][0]}px; font-weight: 500;
    color: {t['primary']}; background-color: transparent;
}}
QPushButton:disabled {{ color: {t['on_surface_disabled']}; }}
QPushButton[variant="filled"] {{ background-color: {t['primary']}; color: {t['on_primary']}; }}
QPushButton[variant="filled"]:hover {{ background-color: {t['primary_hover']}; }}
QPushButton[variant="filled"]:pressed {{ background-color: {t['primary_pressed']}; }}
QPushButton[variant="filled"]:disabled {{ background-color: {t['surface_container_highest']}; color: {t['on_surface_disabled']}; }}
QPushButton[variant="tonal"] {{ background-color: {t['secondary_container']}; color: {t['on_secondary_container']}; }}
QPushButton[variant="tonal"]:hover {{ background-color: {t['secondary_container_hover']}; }}
QPushButton[variant="tonal"]:disabled {{ background-color: {t['surface_container_highest']}; color: {t['on_surface_disabled']}; }}
QPushButton[variant="elevated"] {{ background-color: {t['surface_container_low']}; color: {t['primary']}; }}
QPushButton[variant="elevated"]:hover {{ background-color: {t['surface_container']}; }}
QPushButton[variant="outlined"] {{
    border: 1px solid {t['outline']}; color: {t['primary']}; background-color: transparent;
}}
QPushButton[variant="outlined"]:hover {{ background-color: {t['primary_overlay']}; border-color: {t['primary']}; }}
QPushButton[variant="outlined"]:disabled {{ border-color: {t['outline_disabled']}; color: {t['on_surface_disabled']}; }}
QPushButton[variant="text"] {{ color: {t['primary']}; padding: 0 16px; background-color: transparent; }}
QPushButton[variant="text"]:hover {{ background-color: {t['primary_overlay']}; }}
QPushButton[variant="text"]:pressed {{ background-color: {t['primary_overlay_pressed']}; }}
QPushButton[variant="filledDanger"] {{ background-color: {t['error']}; color: {t['on_error']}; }}
QPushButton[variant="filledDanger"]:hover {{ background-color: {t['error_hover']}; }}
QPushButton[variant="danger"] {{ background-color: {t['error_overlay']}; color: {t['error']}; }}
QPushButton[variant="danger"]:hover {{ background-color: {t['error_hover']}; color: {t['on_error']}; }}
QPushButton#iconButton {{ padding: 0; border-radius: 20px; min-width: 40px; max-width: 40px; min-height: 40px; max-height: 40px; }}
QPushButton#iconButton:hover {{ background-color: {t['primary_overlay']}; }}

/* --------------------------------------------------------------- chips */
QPushButton#chip {{
    border-radius: {theme.SHAPE['sm']}px;
    border: 1px solid {t['outline_variant']};
    padding: 0 12px; min-height: 32px;
    font-size: {theme.TYPE['label_large'][0]}px; font-weight: 500;
    color: {t['on_surface_variant']}; background-color: transparent;
}}
QPushButton#chip:hover {{ background-color: {t['surface_hover']}; }}
QPushButton#chip:checked {{
    background-color: {t['secondary_container']};
    color: {t['on_secondary_container']};
    border-color: transparent;
}}
QPushButton#chip:checked:hover {{ background-color: {t['secondary_container_hover']}; }}

/* ---------------------------------------------------------------- tabs */
QFrame#tabs {{ border-bottom: 1px solid {t['outline_variant']}; background: transparent; }}
QPushButton#tab {{
    border-radius: 0; border-bottom: 3px solid transparent;
    padding: 0 24px; min-height: 48px;
    background: transparent; color: {t['on_surface_variant']};
    font-size: {theme.TYPE['label_large'][0]}px; font-weight: 500;
}}
QPushButton#tab:hover {{ background-color: {t['surface_hover']}; }}
QPushButton#tab:checked {{ color: {t['primary']}; border-bottom: 3px solid {t['primary']}; }}
QPushButton#tab:focus {{ background-color: {t['primary_overlay']}; }}

/* ----------------------------------------------------------- segmented */
QFrame#segmented {{
    background-color: {t['surface_container_high']};
    border: 1px solid {t['outline_variant']};
    border-radius: 20px;
}}
QRadioButton#segment {{
    background: transparent; border-radius: 16px;
    padding: 0 16px; min-height: 36px;
    color: {t['on_surface_variant']};
    font-size: {theme.TYPE['label_large'][0]}px; font-weight: 500;
}}
QRadioButton#segment::indicator {{ width: 0; height: 0; }}
QRadioButton#segment:hover {{ background-color: {t['surface_hover']}; }}
QRadioButton#segment:checked {{ background-color: {t['primary']}; color: {t['on_primary']}; }}
QRadioButton#segment:checked:hover {{ background-color: {t['primary_hover']}; }}
QRadioButton#segment:disabled {{ color: {t['on_surface_disabled']}; }}

/* --------------------------------------------------------------- steps */
QFrame#step {{
    background-color: {t['surface_container_low']};
    border: 1px solid {t['outline_variant']};
    border-radius: {theme.SHAPE['md']}px;
}}
QFrame#step[state="active"] {{ border-color: {t['primary']}; background-color: {t['primary_overlay']}; }}
QFrame#step[state="done"] {{ border-color: {t['success']}; }}
QLabel#stepBadge {{
    border-radius: 14px; background-color: {t['surface_container_highest']};
    color: {t['on_surface_variant']}; font-weight: 500;
    font-size: {theme.TYPE['label_medium'][0]}px;
}}
QFrame#step[state="active"] QLabel#stepBadge {{ background-color: {t['primary']}; color: {t['on_primary']}; }}
QFrame#step[state="done"] QLabel#stepBadge {{ background-color: {t['success']}; color: {t['on_success']}; }}

/* -------------------------------------------------------------- banner */
QFrame#banner {{ background-color: {t['primary_container']}; border-radius: {theme.SHAPE['md']}px; }}
QFrame#banner[kind="neutral"] {{ background-color: {t['surface_container_high']}; }}
QFrame#banner[kind="ok"] {{ background-color: {t['success_container']}; }}
QFrame#banner[kind="warn"] {{ background-color: {t['warning_container']}; }}
QFrame#banner[kind="err"] {{ background-color: {t['error_container']}; }}
QLabel#bannerText {{ color: {t['on_primary_container']}; font-size: {theme.TYPE['body_medium'][0]}px; }}
QFrame#banner[kind="neutral"] QLabel#bannerText {{ color: {t['on_surface_variant']}; }}
QFrame#banner[kind="ok"] QLabel#bannerText {{ color: {t['on_success_container']}; }}
QFrame#banner[kind="warn"] QLabel#bannerText {{ color: {t['on_warning_container']}; }}
QFrame#banner[kind="err"] QLabel#bannerText {{ color: {t['on_error_container']}; }}

/* ------------------------------------------------------------ textfields */
QLineEdit#textField {{
    background-color: {t['surface_container_high']};
    border: 1px solid {t['outline_variant']};
    border-radius: {theme.SHAPE['sm']}px;
    padding: 0 14px; font-size: {theme.TYPE['body_medium'][0]}px;
    color: {t['on_surface']};
}}
QLineEdit#textField:hover {{ border-color: {t['outline']}; }}
QLineEdit#textField:focus {{ border: 2px solid {t['primary']}; padding: 0 13px; }}
QLineEdit#textField:read-only {{ color: {t['on_surface_variant']}; }}
QLineEdit#textField[error="true"] {{ border-color: {t['error']}; }}
QLineEdit#textField:disabled {{ color: {t['on_surface_disabled']}; }}

QComboBox#select {{
    background-color: {t['surface_container_high']};
    border: 1px solid {t['outline_variant']};
    border-radius: {theme.SHAPE['sm']}px;
    padding: 0 40px 0 14px; min-height: 44px;
    font-size: {theme.TYPE['body_medium'][0]}px; color: {t['on_surface']};
}}
QComboBox#select:hover {{ border-color: {t['outline']}; }}
QComboBox#select:focus {{ border: 2px solid {t['primary']}; }}
QComboBox#select:disabled {{ color: {t['on_surface_disabled']}; }}
QComboBox#select::drop-down {{ border: none; width: 36px; }}
QComboBox#select::down-arrow {{ image: none; width: 0; height: 0; }}
QComboBox QAbstractItemView {{
    background-color: {t['surface_container']};
    color: {t['on_surface']};
    border: none; outline: none; padding: 6px;
    selection-background-color: {t['primary_container']};
    selection-color: {t['on_primary_container']};
}}
QComboBox QAbstractItemView::item {{ min-height: 36px; padding: 0 10px; border-radius: 6px; }}
QComboBox QAbstractItemView::item:hover {{ background-color: {t['surface_hover']}; }}

QWidget#numberField {{
    background-color: {t['surface_container_high']};
    border: 1px solid {t['outline_variant']};
    border-radius: {theme.SHAPE['sm']}px;
}}
QWidget#numberField:hover {{ border-color: {t['outline']}; }}
QLineEdit#numberEdit {{
    background: transparent; border: none; padding: 0;
    color: {t['on_surface']}; font-size: {theme.TYPE['body_medium'][0]}px;
    selection-background-color: {t['primary_container']};
    selection-color: {t['on_primary_container']};
}}
QLineEdit#numberEdit:focus {{ border: none; }}

QSpinBox {{
    background-color: {t['surface_container_high']};
    border: 1px solid {t['outline_variant']};
    border-radius: {theme.SHAPE['sm']}px;
    padding: 0 10px; min-height: 44px;
    font-size: {theme.TYPE['body_medium'][0]}px; color: {t['on_surface']};
}}
QSpinBox:hover {{ border-color: {t['outline']}; }}
QSpinBox:focus {{ border: 2px solid {t['primary']}; }}
QSpinBox:disabled {{ color: {t['on_surface_disabled']}; }}
QSpinBox::up-button, QSpinBox::down-button {{ width: 22px; border: none; background: transparent; }}


/* --------------------------------------------------------------- table */
QTableWidget#dataTable {{
    background-color: transparent; border: none;
    font-size: {theme.TYPE['body_medium'][0]}px;
    selection-background-color: {t['primary_container']};
    selection-color: {t['on_primary_container']};
}}
QTableWidget#dataTable::item {{ padding: 0 12px; border-bottom: 1px solid {t['outline_variant']}; }}
QTableWidget#dataTable::item:hover {{ background-color: {t['surface_hover']}; }}
QHeaderView::section {{
    background-color: {t['surface_container_low']};
    color: {t['on_surface_variant']};
    border: none; border-bottom: 1px solid {t['outline_variant']};
    padding: 0 12px; height: 44px;
    font-size: {theme.TYPE['label_medium'][0]}px; font-weight: 500;
}}
QTableCornerButton::section {{ background-color: {t['surface_container_low']}; border: none; }}

/* ---------------------------------------------------------- scrollbars */
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background-color: {t['outline_variant']}; min-height: 32px; border-radius: 4px; }}
QScrollBar::handle:vertical:hover {{ background-color: {t['outline']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background-color: {t['outline_variant']}; min-width: 32px; border-radius: 4px; }}
QScrollBar::handle:horizontal:hover {{ background-color: {t['outline']}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ------------------------------------------------------------- dialogs */
QDialog QLabel {{ color: {t['on_surface']}; }}
QDialog QPushButton {{ min-width: 88px; }}
QFrame#dialogIcon {{
    background-color: {t['primary_container']};
    border-radius: 22px;
}}
QFrame#dialogIcon[kind="error"], QFrame#dialogIcon[kind="err"] {{ background-color: {t['error_container']}; }}
QFrame#dialogIcon[kind="warning"], QFrame#dialogIcon[kind="warn"] {{ background-color: {t['warning_container']}; }}
QFrame#dialogIcon[kind="success"], QFrame#dialogIcon[kind="ok"] {{ background-color: {t['success_container']}; }}

/* ------------------------------------------------------- status footer */
QFrame#statusFooter {{
    background-color: {t['surface_container']};
    border-top: 1px solid {t['outline_variant']};
}}
QLabel#progressLabel {{
    color: {t['on_surface_variant']};
    font-size: {theme.TYPE['label_medium'][0]}px; font-weight: 500;
    min-width: 48px;
}}

/* ------------------------------------------------------------ snackbar */
QFrame#snackbar {{ background-color: {t['inverse_surface']}; border-radius: {theme.SHAPE['sm']}px; }}
QLabel#snackbarText {{ color: {t['inverse_on_surface']}; font-size: {theme.TYPE['body_medium'][0]}px; }}
QPushButton#snackbarAction {{
    color: {t['primary']}; background: transparent; border: none;
    padding: 0 12px; min-height: 32px; border-radius: 16px; font-weight: 500;
}}
QFrame#snackbar QPushButton#snackbarAction {{ color: {t['inverse_on_surface']}; }}

/* --------------------------------------------------------- file dialogs */
QFileDialog QTreeView, QFileDialog QListView {{
    background-color: {t['surface_container_low']};
    color: {t['on_surface']}; border: 1px solid {t['outline_variant']};
    border-radius: {theme.SHAPE['sm']}px;
    selection-background-color: {t['primary_container']};
    selection-color: {t['on_primary_container']};
}}
QFileDialog QToolButton {{
    background-color: transparent; color: {t['on_surface']};
    border: 1px solid {t['outline_variant']}; border-radius: 16px; padding: 4px 10px;
}}
QFileDialog QToolButton:hover {{ background-color: {t['primary_overlay']}; border-color: {t['primary']}; }}
"""
