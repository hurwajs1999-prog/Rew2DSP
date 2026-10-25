# Rew2DSP — Architecture

🇬🇧 English · [🇨🇿 Česká verze](architecture.cs.md)

Technical overview of the codebase for contributors and reviewers.

- [1. Shape of the project](#1-shape-of-the-project)
- [2. Layer map of `Rew2DSP.py`](#2-layer-map-of-rew2dsppy)
- [3. Domain model](#3-domain-model)
- [4. Pure business logic](#4-pure-business-logic)
- [5. Internationalization (i18n)](#5-internationalization-i18n)
- [6. Theming](#6-theming)
- [7. UI structure](#7-ui-structure)
- [8. Concurrency](#8-concurrency)
- [9. Persistence](#9-persistence)
- [10. Platform-specific behaviour](#10-platform-specific-behaviour)
- [11. End-to-end data flow](#11-end-to-end-data-flow)
- [12. Design decisions](#12-design-decisions)

---

## 1. Shape of the project

Rew2DSP is deliberately a **single-module application**: the whole program —
theme, translations, business logic, widgets, threads and `main()` — lives in
[`Rew2DSP.py`](../Rew2DSP.py) (~2 400 lines). Supporting files:

```text
Rew2DSP.py        application (see layer map below)
Rew2DSP.spec      PyInstaller recipe (bundles assets/, windowed, icon)
assets/           logo SVG/PNG/ICO (loaded at runtime from assets/Rew2DSP_logo.png)
requirements.txt  PyQt6, pyautogui
```

Runtime dependencies are intentionally minimal: **PyQt6** for the GUI and
**pyautogui** for mouse/keyboard automation. `winsound` is an optional
Windows-only import; `pyautogui` is imported defensively so that the analysis
half of the app works even without it.

## 2. Layer map of `Rew2DSP.py`

| # | Section | Contents |
|---|---|---|
| 1 | Imports & optional deps | `pyautogui` / `winsound` guarded imports, PyQt6 imports |
| 2 | **Theme palette** | `COLORS` dict — the single source of truth for every colour |
| 3 | Sound | `play_sound_beep(freq, ms)` — `winsound.Beep` with BEL fallback |
| 4 | **i18n** | `LANG`, `STRINGS`, `set_language()`, `_t()`, `_tf()` |
| 5 | Combo normalization | `_NORM_ORDER`, `_NORM_TAB_MODE`, `_NORM_CLEAR` + `_normalize_*()` |
| 6 | Domain model | `Point`, `ChannelProfile` (+ `to_dict`/`from_dict`) |
| 7 | Text helpers | `_norm_text()`, `parse_tags()`, `match_batch_target()` |
| 8 | **Pure business logic** | `parse_rew_text`, `format_val`, `calculate_eq_response_curve`, `calculate_mouse_grid`, `generate_keyboard_sequence` |
| 9 | `EQCurveWidget` | custom `QPainter` widget drawing the EQ curve |
| 10 | **Workers** | `CalibrationWorker(QThread)`, `AutomationWorker(QThread)` |
| 11 | Stylesheet | `build_stylesheet()` → `QSS_STYLE` |
| 12 | Dialogs | `ComboPopup` (dark popup fix), `ChannelEditDialog` |
| 13 | **Main window** | `NakamichiMainWindow` — UI construction, handlers, config |
| 14 | Platform | `_is_admin()`, `_relaunch_as_admin()`, `_ADMIN_FLAG` |
| 15 | Entry point | `main()`, `_apply_app_icon()`, `if __name__ == "__main__"` |

Sections 4–8 contain **no Qt calls** (except type hints), which keeps them
unit-testable without a display server.

## 3. Domain model

### `Point(x, y)`

A single calibration coordinate; serializable via `to_dict()`/`from_dict()`.

### `ChannelProfile`

```python
ChannelProfile(
    name: str,                       # display name, e.g. "🚗 Left Front (FL)"
    file_path: str = "",             # last loaded REW file
    filters: List[FilterDict] = [],  # parsed bands
    tags: List[str] = [],            # aliases for bulk import, e.g. ["FLT", "TW"]
)
```

### `FilterDict`

Plain dict (kept JSON-friendly on purpose — it is written to `config.json`
as-is):

```jsonc
{
  "band":   1,          // filter number as it appears in the REW export
  "freq":   "63.2",     // values stay STRINGS — they are typed verbatim
  "gain":   "-4.5",     //   into the DSP app (dot/comma decided at write time)
  "q":      "1.4",
  "enabled": true
}
```

> **Invariant:** `parse_rew_text()` only returns **enabled** filters — lines
> containing `OFF`/`None` are skipped before the dict is appended. Everything
> downstream can therefore assume `enabled == true` (the flag is kept for
> forward compatibility and is displayed in the band table).

## 4. Pure business logic

### `parse_rew_text(content) -> List[FilterDict]`

Scans a REW export line by line; a line qualifies only if it matches
`Filter\s+(\d+):`. From that line it extracts:

- `Fc\s+([\d\.]+)\s*Hz` → `freq`
- `Gain\s+([-\+\d\.]+)\s*dB` → `gain` (leading `+` stripped)
- `Q\s+([\d\.]+)` → `q`

Defaults for missing fields: `freq=1000.0`, `gain=0.0`, `q=1.0`.

### `format_val(value, use_comma)`

At write time, optionally rewrites `.` → `,` for locales that expect a decimal
comma (CZ Windows).

### `calculate_eq_response_curve(filters, num_points=250)`

Sums the magnitude response of all enabled **peaking filters** on a logarithmic
grid from 20 Hz to 20 kHz:

```text
G(f) = Σ  gain_i / (1 + (Q_i · (f² − fc_i²) / (f · fc_i))²)
```

Returns `[(freq, dB), …]`, clamps `Q ≥ 0.1` and skips non-numeric or disabled
entries.

### `calculate_mouse_grid(points, filter_count, lock_axis, max_filters)`

Turns the **4 calibration points** (F1, Q1, G1, F_last) into pixel coordinates
for every band:

```text
Δband = (P_last − P_first) / (max_filters − 1)     # column step
ΔQ    = P_Q1 − P_F1                                 # Q column offset
ΔG    = P_G1 − P_F1                                 # Gain column offset

P(band_i)  = P_F1 + i · Δband
P_q(i)     = P(band_i) + ΔQ
P_gain(i)  = P(band_i) + ΔG
```

- **Span over the whole row** (F1 → F_last) instead of neighbouring bands
  F1 → F2: the older approach accumulated a per-click error ε 30× by band 31;
  with the full-span formula the worst-case deviation stays ≈ ε.
- **`lock_axis`** zeroes the smaller of `Δband.x / Δband.y`, so a slightly
  tilted calibration cannot drift the cursor out of the row.
- Requires exactly 4 points (`ValueError` otherwise); values are rounded to
  whole pixels.

### `generate_keyboard_sequence(filters, max_filters, order, tab_mode, use_comma)`

Produces the flat list of strings to be typed for the **whole DSP matrix**:

- `order` = `freq_q_gain` | `freq_gain_q` → the value order inside a band.
- `tab_mode` = `filters` (F1→Q1→G1, next band) | `rows` (all freqs, then all
  Qs, then all gains).
- **Missing bands are padded** with `freq=20`, `q=1`, `gain=0`, because the
  DSP always has exactly `max_filters` fields — without padding every
  subsequent value would land one slot too far right.

### `match_batch_target(file_name, profiles)`

Bulk-import assignment with three-tier priority:

1. **Tags** — whole-word match (`(?<![A-Za-z0-9])tag(?![A-Za-z0-9])`) against
   the diacritic-stripped, lower-cased file name; **longest tag wins**.
2. **Fixed patterns** — regexes `FL|FR|RL|RR|C|SW` (+ CZ/EN keywords) matched
   against the file name, resolved against the channel whose normalized name
   contains the corresponding keyword.
3. **Fallback** — first profile with an empty `filters` list, else `None`.

### Combo normalization

UI combos store a **canonical data code** (`freq_q_gain`, `filters`,
`ctrla`, …) in `currentData()`; `_normalize_order/tab_mode/clear()` accept both
codes and (historical) display strings. **Logic never compares translated
text** — this is what makes the i18n switch safe.

## 5. Internationalization (i18n)

- The **source language is Czech**: `_t("…")` looks the Czech string up in the
  `STRINGS` dictionary and returns the English translation when
  `LANG == "en"` (the default). `LANG == "cs"` returns the key unchanged.
- `_tf(template, **kwargs)` = translate + `.format(...)`; formatting errors
  degrade gracefully to the untranslated template.
- Static texts are translated **at widget-construction time**, so switching
  language rebuilds the main window (`_on_lang_changed` swaps
  `_MAIN_WINDOW`, shows the new instance and closes the old one) while config
  is saved first.
- The chosen language is persisted as `settings.lang` in `config.json`.
- User-facing runtime messages (worker signals) are translated in the worker
  before emission, so signals carry final text.

## 6. Theming

- `COLORS` is the **only** place colours are defined (dark "Studio" palette:
  `deep`, `surface`, `elevated`, `accent`, `ok`, `warn`, `err`, …).
- `build_stylesheet()` generates the complete QSS from that palette at import
  time → `QSS_STYLE`, applied both to `QApplication` and the main window.
- Widget roles are expressed with object names (`card`, `card_alt`,
  `tabs_bar`, `status_console`, `step_box`, `title`, `card_title`, `chip`,
  `btn_accent`, `btn_start`, `btn_purple`, `btn_danger`, `view_btn`, …) so
  style rules stay declarative.
- `ComboPopup.showPopup()` re-styles the popup frame after opening — without
  it Qt's Fusion style draws a light "menu" border inside a dark theme. The
  CSS frame must **not** contain `border` (it would show as a light strip).

## 7. UI structure

```text
NakamichiMainWindow (QMainWindow)
└── central widget (QHBoxLayout, margins 0)
    └── content_wrap #content (QVBoxLayout, margins 16)
        ├── top bar          : title · language combo · status badge
        ├── channel bar      : channel combo · Add / Edit / Delete
        ├── view switch      : [📥 Import & analysis] [📤 Export to DSP]  (Ctrl+1 / Ctrl+2)
        └── view_stack (QStackedWidget)
            ├── analyze_scroll ── page_analyze
            │     ├── card_file   (browse + bulk import)
            │     ├── card_graph  (EQCurveWidget)
            │     └── card_table  (bands table + stats chip)
            └── write_scroll ──── page_write
                  ├── card_dsp    (max filters, order, delay)
                  ├── card_mode   (radio mouse/keyboard, TAB mode, clear,
                  │                comma, enter, lock axis, calibration box)
                  └── card_start  (write buttons, countdown, progress, console)
```

- Each view has its own `QScrollArea`; the window animates between two widths
  (`_view_widths = {0: 920, 1: 660}`) with a `QPropertyAnimation` (240 ms,
  OutCubic) and is clamped to the available screen height.
- `_set_view(idx)` is used by the buttons **and** by the `Ctrl+1`/`Ctrl+2`
  shortcuts.
- `EQCurveWidget.paintEvent()` renders: rounded clipped background → dB grid
  (0 dB highlighted) → frequency grid (20…20k, decade labels) → gradient fill
  → 2.5 px curve → band dots with de-overlapped `#n` labels (≥ 26 px apart) →
  1 px border.
- Enabling/disabling is centralised in `check_ready()` (needs filters; in
  mouse mode also a valid calibration) and `_on_mode_toggled()` (calibration
  box ↔ TAB-mode row).

## 8. Concurrency

Both long-running operations run in **`QThread` workers** so the UI stays
responsive; communication is signal → slot only (never direct widget access
from the worker):

### `CalibrationWorker`

```text
step_updated(int, str, str)      → step box index, coordinates, colour
countdown_updated(str, str)      → status console text, colour
calibration_finished(list[Point])→ 4 recorded points
calibration_failed(str)          → error message
```

Flow: 4 × (3-second countdown → `pyautogui.position()` sample → beep → 1 s
settle).

### `AutomationWorker`

```text
status_updated(str, str)   → status console + badge
progress_updated(float)    → progress bar (0–100)
macro_finished(str)        → success message + double beep
macro_failed(str)          → failure / failsafe message
```

Constructor takes an immutable snapshot of everything it needs (profiles,
mode, order, delay, max_filters, use_comma, calibration points, clear method,
enter flag, lock axis, wizard flag, tab mode, countdown) — the UI can be
locked safely while it runs.

Mouse-mode loop per band: `moveTo(0.15 s)` → click → clear (`ctrl+a`+
`backspace` / double-click / nothing) → `write(value)` → *delay* → optional
`ENTER`. Keyboard-mode loop per value: `write(value)` → *delay* → `TAB` →
*delay*. `pyautogui.FailSafeException` is caught and reported as an
interrupted run.

While a worker runs, the start buttons, calibration button and language combo
are disabled; they are re-enabled in the finish/fail handlers.

## 9. Persistence

| Store | Contents |
|---|---|
| `~/.config/nakamichi_dsp/config.json` | profiles, filters, tags, calibration + scheme, all settings incl. language |
| `QSettings("Studio", "NakamichiDSP")` | window geometry, last active view |

`config.json` is written by `save_config()` on every meaningful change and on
window close; read once in `_load_config()` during startup (before UI build —
values land in `self._pending_settings` and are applied by
`_apply_pending_settings()` after widgets exist).

**Schema versioning:** calibration is only accepted when
`calibration_scheme == "first_last_max"` and exactly 4 points are present.
Older calibrations (neighbouring-band span, F1→F2) have different semantics
and would write bands to wrong positions — they are dropped deliberately and
the UI shows *Not calibrated*.

## 10. Platform-specific behaviour

- **Windows elevation:** `main()` first calls `_relaunch_as_admin()`. If the
  process is not elevated, it re-launches itself via `ShellExecuteW(…,
  "runas", …)` appending `--admin-elevated` and exits. The flag (plus
  `sys.frozen` awareness for the frozen exe) guarantees the relaunch can never
  loop; a refused/cancelled UAC prompt just continues unelevated. On other
  platforms both functions are no-ops.
- **Icon:** `_apply_app_icon()` resolves `assets/Rew2DSP_logo.png` relative to
  `sys._MEIPASS` when frozen, otherwise next to the script — so the same code
  works from source and from the one-file exe.
- **Sound:** `winsound` where available, otherwise a BEL written to stdout.

## 11. End-to-end data flow

```text
REW .txt ──parse_rew_text──▶ FilterDict[] ──▶ ChannelProfile.filters
                                   │
       ┌───────────────────────────┼──────────────────────────────┐
       ▼                           ▼                              ▼
EQCurveWidget            stats chip / table          config.json (saved)
(calculate_eq_response)                             │
                                                    ▼
                                   ┌── Mode B: calculate_mouse_grid(calib, …)
                                   │        └─▶ per-band pixel coords
                                   │
                                   └── Mode A: generate_keyboard_sequence(…)
                                            └─▶ flat string list
                                                    │
                                                    ▼
                                          AutomationWorker (QThread)
                                            pyautogui click / write / TAB
                                                    │
                                                    ▼
                                            DSP software window
```

## 12. Design decisions

| Decision | Why |
|---|---|
| Single-file source | The app is one cohesive unit; a split would add import boilerplate without reuse |
| Filter values kept as **strings** | They are typed verbatim into another program; parsing to float only happens for the curve/stats |
| Canonical combo **data codes** | Prevents translated labels from leaking into logic; enables safe language switching |
| Full-span mouse grid | Bounds click error instead of accumulating it over 31 bands |
| Padded keyboard sequence | The DSP matrix always has `max_filters` slots; padding prevents value drift |
| Calibration scheme versioning | Silently migrating an old calibration would write wrong values — better to force one recalibration |
| `QThread` + signals | Only thread-safe way to touch widgets; keeps the UI responsive during multi-channel writes |
| Failsafe left on (`pyautogui.FAILSAFE = True`) | A macro typing into a live DSP is the one case where a panic-stop must always work |

See also: [User guide](user-guide.md) · [Development](development.md) ·
[README](../README.md)
