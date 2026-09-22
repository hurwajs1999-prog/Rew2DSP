---
name: PyQt6 UI Design
description: Guidelines for designing and implementing clean, consistent, accessible PyQt6 user interfaces — layout, spacing, typography, dark-theme colors, widget states, QSS styling, and code organization. Use when building or reviewing PyQt6 dialogs, windows, or widgets.
---

# PyQt6 UI Design Guidelines

Use these guidelines when creating, extending, or reviewing PyQt6 user interfaces in this project. The project follows a dark, professional "studio" theme (see example colors below). Consistency beats cleverness: reuse existing patterns instead of inventing new ones.

## 1. Core principles

1. **Consistency** — same widget, same look everywhere. One button style, one input style, one set of spacing rules.
2. **Clarity** — every control has a visible, unambiguous purpose. No mystery icons without tooltips or labels.
3. **Feedback** — every action gives immediate feedback: button press, state change (`loading`, `disabled`), progress bar updates, status message, or beep where appropriate.
4. **Forgiveness** — destructive or long-running actions confirm first; the app never blocks the UI thread (use `QThread` for blocking work).
5. **Accessibility** — keyboard-navigable, sufficient contrast, readable font sizes, correct focus order.

## 2. Layout & spacing

- Use an **8 px spacing grid**: margins, paddings, and gaps in multiples of 8 (4 px allowed for tight inline spacing).
- Standard window margins: **16 px**; dialog margins: **20 px**.
- Group related controls with `QGroupBox` or a labeled `QFrame`; keep vertical gaps between groups at **16 px**.
- Prefer `QVBoxLayout` / `QHBoxLayout` / `QGridLayout` with `setSpacing()` — do not hand-position widgets with `move()`/`setGeometry()`.
- Keep forms single-column; place related fields side by side only when they share a unit or purpose (e.g., min/max values).
- Align labels to the right of inputs (`Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter`) for form columns.
- Never let widgets stretch beyond useful size: use `QSizePolicy`, `setFixedWidth()` for buttons, and `setStretch()` to give the main content area (tables, plots, scroll areas) the remaining space.
- Minimum target size for clickable controls: **32 px height**, comfortable **36–40 px**.

## 3. Typography

- Use the project font stack: `'Segoe UI', -apple-system, sans-serif` (applied on the root `QWidget` stylesheet).
- Base font size: **11–12 px** for controls and labels; **10 px** for dense tabular/header text; **14–16 px** for titles; **20+ px** only for the primary window title or hero numbers.
- Numbers and coordinates in tables/plots use a **monospace** font (`'Consolas'`, `'JetBrains Mono'`, `monospace`) for alignment.
- Set `font-weight: bold` only for emphasis: section headers, primary action, highlighted values. Avoid bold-everything.

## 4. Color

The project uses a dark studio theme. Use these roles consistently:

| Role | Example | Usage |
| ---- | ------- | ----- |
| Background – deepest | `#0b1120` / `#0d1322` | Canvas, plot/custom-paint background |
| Background – surface | `#151c2c` | Main window, dialogs |
| Background – elevated | `#1b253b` | Cards, headers, toolbars |
| Border | `#2a3754` | Inputs, frames, table grid |
| Text – primary | `#ffffff` / `#f8fafc` | Default labels, values |
| Text – secondary | `#94a3b8` / `#64748b` | Hints, captions, disabled text |
| Accent – primary | `#38bdf8` (sky) | Focus, active, primary action, selection ring |
| Accent – secondary | `#2563eb` (blue) | Selection backgrounds, links |
| Status – success | `#10b981` | OK, completed, "recorded" |
| Status – warning | `#fbbf24` | Waiting, in-progress, attention |
| Status – danger | `#f87171` | Errors, destructive actions, "writing" |

Rules:
- Define colors once as named constants (see §8) — **never** scatter hex literals through widget code.
- Never hardcode a different color scheme just for one dialog; reuse the project theme.
- Status colors must be reserved for their status meaning (success/warning/danger), not used decoratively.
- For painted widgets (plots, gauges), keep the visual language in sync with the QSS theme (same background, grid, and accent colors).

## 5. Widget states

Every interactive widget must define at least these states in QSS:

- **normal** — surface background, 1 px border, readable text.
- **hover** — lightly elevated background and/or accent border (`#38bdf8`).
- **pressed/active** — accent background with dark text (`#0b0f19`) for high contrast.
- **disabled** — secondary text color (`#64748b`), muted background, reduced/no border. Disable controls the moment their action becomes unavailable, and re-enable when it returns.
- **focus** — visible accent indication (border or outline) for keyboard users; keep `outline: none` only when an equivalent accent border shows focus.

Enable/disable in sync with application state (e.g., "Import" disabled while a write/record operation is running; inputs disabled while the worker thread is busy).

## 6. Component guidelines

- **Push buttons** — `border-radius: 6px`, `padding: 7px 18px`, `min-width: 80px`, font-size 11–12 px bold. Exactly **one primary action** per dialog: give it the accent style; all others stay subtle.
- **Inputs (`QLineEdit`, `QSpinBox`, `QComboBox`)** — surface background `#0d1322`, 1 px border `#2a3754`, rounded 6 px; focused input gets an accent border.
- **Tables (`QTableWidget`)** — header sections: elevated background `#1b253b`, accent-colored header text, `padding: 5px`; rows: 4 px padding, zebra or subtle grid, hover highlight, accent selection (`#2563eb` with white text). `setAlternatingRowColors(True)` where it improves readability. Column headers should be short and precise; sortable columns get sorting enabled.
- **Sliders / knobs** — used for gains/levels: fine step `setSingleStep(0.5)` where fractional, show the current value beside the slider, update continuously but persist on release if the operation is expensive.
- **Scrollbars** — slim (8–10 px), rounded handles, borderless trough; handle brightens on hover. Do not show unnecessary scrollbars — let the layout elide or wrap first.
- **Group boxes / frames** — title text in secondary color, content spacing 8–12 px, 1 px border for visual separation.
- **Dialogs** — consistent margins (20 px), buttons aligned bottom-right, order: primary action rightmost, then Cancel, then destructive; `QMessageBox` for confirmations and errors, `QInputDialog` only for single short prompts.
- **Status & progress** — use the status area for one-line state messages with a leading emoji/icon and a status color; `QProgressBar` for long operations, including indeterminate mode when duration is unknown. Never block painting while working — emit updates from a worker thread via `pyqtSignal`.
- **Tooltips** — add `setToolTip()` to every icon-only or self-explanatory-ambiguous control (`Keyboard shortcut: ⌘/Ctrl+…` included where applicable).

## 7. Accessibility

- Every interactive widget must be reachable **and operable with Tab/arrow/Enter keys**; set a sensible `setTabOrder()` when layout order isn't logical.
- Minimum contrast ~4.5:1 for body text (white on `#151c2c` is fine; do **not** use low-contrast text like `#94a3b8` on `#151c2c` for essential values).
- Do not rely on color alone: pair status colors with symbols (`✓`, `⏳`, `🔴`) or text labels.
- Font sizes stay above ~10 px; avoid text cut off by fixed widget sizes (test with longer labels, e.g., Czech strings like "Zapisuji…").
- Honor `QApplication` high-DPI; avoid pixel-perfect positioning that breaks under scaling.
- RTL-sensitive layout comes free with Qt layouts — never use absolute positioning that would break it.

## 8. Code organization

- Keep the theme in **one place**: a `THEME` module or a `build_stylesheet()` / `QSS` constant with named hex colors, applied once per window. Do not copy-paste QSS strings into each class.
- Prefer setting the app-wide stylesheet on the `QApplication`/main window and let child dialogs inherit it (see existing dialog selectors like `QDialog QPushButton`).
- Custom-painted widgets (`paintEvent`) should read colors from the shared palette constants instead of re-typing hex codes.
- Keep UI logic (signal handlers) thin: prepare data before showing dialogs, keep worker threads in separate `QThread` subclasses, and emit typed signals (`str`, `int`, `QColor`) rather than ad-hoc payloads.
- Name UI widgets descriptively (`btn_import`, `spin_gain`, `table_channels`) so stylesheets and code read as one.

## 9. Review checklist

When reviewing or finishing a UI, verify:

- [ ] Consistent spacing (8 px grid), margins, and one theme everywhere.
- [ ] All four widget states styled (normal/hover/pressed/disabled) + visible focus.
- [ ] Exactly one primary action per window/dialog.
- [ ] Long-running work runs off the UI thread; progress is visible.
- [ ] Keyboard navigation and sensible tab order.
- [ ] Contrast is sufficient; status colors are paired with symbols/text.
- [ ] Labels are correct and unambiguous (check language of the surrounding UI — keep Czech/English consistent per project convention).
- [ ] No hardcoded hex colors or duplicated stylesheet strings.