# Rew2DSP — Development & Build

🇬🇧 English · [🇨🇿 Česká verze](development.cs.md)

How to run, change, test and ship Rew2DSP.

- [1. Environment](#1-environment)
- [2. Running from source](#2-running-from-source)
- [3. Code conventions](#3-code-conventions)
- [4. Common change recipes](#4-common-change-recipes)
- [5. Testing](#5-testing)
- [6. Building the Windows executable](#6-building-the-windows-executable)
- [7. Release checklist](#7-release-checklist)
- [8. Git workflow](#8-git-workflow)

---

## 1. Environment

- **Python 3.10+** (3.11/3.12 recommended)
- OS: Windows 10/11 is the primary target (automation + UAC elevation +
  `winsound`). Linux/macOS work for analysis and development.
- A virtual environment keeps PyQt6/pyautogui out of the system interpreter.

```bash
git clone https://github.com/hurwajs1999-prog/Rew2DSP.git
cd Rew2DSP

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
# only needed for packaging:
pip install pyinstaller
```

## 2. Running from source

```bash
python Rew2DSP.py
```

Useful debugging switches:

```bash
QT_DEBUG_PLUGINS=1 python Rew2DSP.py   # Qt plugin problems
python -X dev Rew2DSP.py               # development mode (warnings on)
```

Notes:

- On Windows the app immediately asks for **administrator rights** (it
  relaunches itself with `--admin-elevated`). To skip elevation while
  debugging, temporarily make `_relaunch_as_admin()` return `False`.
- If `pyautogui` is missing, the app still starts and shows a warning in the
  status console; only automation is disabled.
- Config is written to `~/.config/nakamichi_dsp/config.json` — delete it to
  get a clean state between test runs.

## 3. Code conventions

`Rew2DSP.py` holds the logic and the main window; the `ui/` package holds the
Material 3 theme and the widget library. Follow what is already there:

| Rule | Detail |
|---|---|
| **Colours** | Never hard-code a colour — use `ui_theme.c('role')` (or the legacy `COLORS['…']` proxy). New roles go into `ui/theme.py`. |
| **Widgets** | Compose screens from `ui/widgets` (`M3Button`, `SectionCard`, `M3Chip`, `M3TextField`, …) instead of raw Qt widgets. |
| **Styling** | No inline `setStyleSheet`. Style via object names / dynamic properties in `ui/stylesheet.py`. |
| **Translations** | Every user-visible Czech string is wrapped in `_t("…")` or `_tf("…", …)` and has an entry in `STRINGS`. |
| **Combo boxes** | Store canonical codes in `addItem(label, data)` and read `currentData()`; never compare `currentText()`. |
| **Logic vs UI** | Anything that does not touch widgets belongs in the pure-logic section (section 8 of the layer map). |
| **Threads** | Never touch widgets from a `QThread` — emit a signal, handle it in a slot. |
| **Strings as values** | Filter values stay strings until they are actually parsed (curve/stats) or typed (automation). |
| **Docs** | User-visible features must land in `docs/user-guide.md` + `.cs.md`; behaviour/architecture changes in `docs/architecture.md` + `.cs.md`. |

## 4. Common change recipes

### 4.1 Add a new translatable string

```python
# 1) use it with the Czech source text as key
self.lbl.setText(_t("Nový popisek"))

# 2) add the English translation to STRINGS
"Nový popisek": "New label",
```

For parameters use `_tf("Kanál {name} je hotov", name=…)`. After adding a key,
verify both languages (switch the language combo — the window rebuilds).

### 4.2 Add a widget to a card

Cards are built in `_build_analyze_view()` / `_build_write_view()` using the
`ui/widgets` kit:

```python
card = SectionCard(_t("Moje karta"), icon_name="tune")
self.spin_example = M3SpinBox()
self.spin_example.setRange(0, 100)
card.body.addLayout(self._labeled(_t("Popisek"), self.spin_example))
left_column.addWidget(card)
```

Persist the value in `save_config()` (`settings` dict) and restore it in
`_apply_pending_settings()`.

### 4.3 Add a new pure function

Put it into the *pure business logic* section, keep it Qt-free, give it type
hints, and document the edge case in the docstring. Example skeleton:

```python
def my_calc(values: List[str], scale: float = 1.0) -> List[float]:
    """…"""
    return [float(v) * scale for v in values]
```

### 4.4 Support a different DSP layout

- **Mouse mode:** calibration already derives the grid from 4 points, so most
  layouts work out of the box; adjust `calculate_mouse_grid()` only if the
  columns are not `Freq | Q | Gain`.
- **Keyboard mode:** adjust `generate_keyboard_sequence()` (value order comes
  from `order`, traversal from `tab_mode`).

### 4.5 Change the theme or accent

Edit the palettes in `ui/theme.py` (`_DARK` / `_LIGHT`). State layers,
disabled tints, chart fills and the whole QSS are derived from them, so two
base colours are enough for a new accent. Then check both modes (app bar
toggle) on both views.

### 4.6 Add an icon

Drop the Material Symbols SVG into `assets/icons/<name>.svg` and call
`icons.icon("<name>", color, size)`. No build step — the files are bundled by
`datas=[('assets', 'assets')]`.

## 5. Testing

### 5.1 Unit-testing the pure logic

The pure functions need no display server, so plain `pytest` works:

```bash
pip install pytest
```

```python
# test_rew.py
from Rew2DSP import parse_rew_text, calculate_eq_response_curve, \
    generate_keyboard_sequence, match_batch_target, ChannelProfile

SAMPLE = """
Filter 1: ON  Fc 63.2 Hz  Gain -4.5 dB  Q 1.40
Filter 2: ON  Fc 1000 Hz  Gain +2 dB  Q 0.90
Filter 3: OFF Fc 8000 Hz  Gain None  Q None
"""

def test_parse_counts_enabled_only():
    f = parse_rew_text(SAMPLE)
    assert len(f) == 2                     # OFF filters are dropped
    assert f[0]["freq"] == "63.2"
    assert f[1]["gain"] == "2"             # leading '+' stripped

def test_curve_flat_without_filters():
    curve = calculate_eq_response_curve([])
    assert all(abs(db) < 1e-9 for _, db in curve)

def test_keyboard_sequence_pads_to_max():
    seq = generate_keyboard_sequence(parse_rew_text(SAMPLE), 4)
    assert len(seq) == 4 * 3               # 4 bands × 3 values
    assert seq[-3:] == ["20", "1", "0"]    # padded defaults

def test_bulk_import_prefers_tags():
    profs = [ChannelProfile("Levý přední", tags=["FLT"]),
             ChannelProfile("Pravý přední", tags=["FRT"])]
    assert match_batch_target("x_FLT_v2.txt", profs) == 0
```

> ⚠️ Importing `Rew2DSP` executes module-level code (stylesheet build) but
> **not** `main()` — no `QApplication` is created, so tests stay headless.

### 5.2 Manual test checklist (before every release)

- [ ] Fresh config (deleted `config.json`) starts with 6 default channels
- [ ] Single-file load, bulk import (tags → patterns → fallback) and the
      summary dialog
- [ ] EQ curve + stats update per channel
- [ ] Language switch EN ↔ CS rebuilds the window with all labels translated
- [ ] Mouse calibration: 4 steps, beeps, step boxes show coordinates,
      buttons unlock
- [ ] Mouse write into the real DSP app: values land in the right cells with
      your delay setting
- [ ] Keyboard write: both TAB modes cover the full matrix (check the last
      band!)
- [ ] Wizard: countdown → channel switch prompt → next channel → final beep
- [ ] Failsafe: mouse into a screen corner stops the run and shows
      *Interrupted*
- [ ] Filter-count warning appears when a profile exceeds *Max. filters*
- [ ] `pyinstaller Rew2DSP.spec` produces a working `dist/Rew2DSP.exe` with
      icon and assets

## 6. Building the Windows executable

```bash
pip install pyinstaller
pyinstaller Rew2DSP.spec          # or: pyinstaller --clean Rew2DSP.spec
```

| Setting | Value | Meaning |
|---|---|---|
| `datas` | `[('assets', 'assets')]` | bundles the logo next to the entry point |
| `console` | `False` | windowed app, no terminal |
| `icon` | `assets/Rew2DSP_logo.ico` | exe icon |
| `upx` | `True` | compression (disable if AV complains) |
| `name` | `Rew2DSP` | `dist/Rew2DSP.exe` |

The build reads the icon at runtime via `sys._MEIPASS`, so the same
`_apply_app_icon()` works in both dev and frozen mode. If you rename
`assets/`, update both the `.spec` and the path in `_apply_app_icon()`.

## 7. Release checklist

1. All manual tests above pass.
2. `requirements.txt` reflects reality.
3. Documentation updated (both languages) and links in `README.md` /
   `README.cs.md` still resolve.
4. Version/bump notes written (tag the commit, e.g. `v1.2.0`).
5. Build `.exe`, smoke-test it on a clean machine (no Python installed) —
   especially the UAC prompt and the bundled assets.

## 8. Git workflow

- Branch: `master` is the working branch; use short-lived feature branches for
  larger changes (`feature/…`, `fix/…`).
- Commit messages: imperative, summary line ≤ 72 chars, optional body
  explaining *why* (see the existing history for the house style, e.g.
  `Add per-channel tag/alias matching for bulk import`).
- Keep documentation commits in the same PR as the code they describe.

See also: [User guide](user-guide.md) · [Architecture](architecture.md) ·
[Contributing](../CONTRIBUTING.md)
