<p align="center">
  <img src="assets/Rew2DSP_logo.png" alt="Rew2DSP logo" width="160">
</p>

<h1 align="center">Rew2DSP</h1>

<p align="center">
  <strong>Turn Room EQ Wizard exports into DSP settings — automatically.</strong><br>
  Load REW filter files per channel, inspect the EQ curves, then let the app
  type the values into your DSP software for you.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="GUI" src="https://img.shields.io/badge/GUI-PyQt6-41cd52?logo=qt&logoColor=white">
  <img alt="Automation" src="https://img.shields.io/badge/automation-pyautogui-FF5722">
  <img alt="License" src="https://img.shields.io/badge/license-GPLv3-blue">
  <img alt="i18n" src="https://img.shields.io/badge/i18n-EN%20%7C%20CS-blue">
</p>

<p align="center">
  🇬🇧 English · <a href="README.cs.md">🇨🇿 Český README</a>
</p>

---

## Table of contents

- [What it does](#what-it-does)
- [Screenshots](#screenshots)
- [Key features](#key-features)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Building the Windows .exe](#building-the-windows-exe)
- [Keyboard shortcuts](#keyboard-shortcuts)
- [Configuration file](#configuration-file)
- [Safety](#safety)
- [Project structure](#project-structure)
- [Documentation](#documentation)
- [License](#license)

---

## What it does

**Rew2DSP** is a desktop tool for car-audio DSP tuning. It bridges two worlds:

1. **Analysis** — you export parametric EQ filters from
   [Room EQ Wizard](https://www.roomeqwizard.com/) (one `.txt` file per
   speaker/channel) and Rew2DSP loads them, shows an interactive EQ curve and a
   band table with statistics.
2. **Export** — the app then *literally drives your mouse and keyboard* to type
   those filters into the DSP configuration software (designed around the
   Nakamichi DSP editor) — band by band, channel by channel — instead of you
   entering dozens of numbers by hand.

Everything runs locally; no files leave your computer.


## Screenshots

| Import & analysis | Write to DSP |
|---|---|
| ![Import & analysis — dark](docs/images/ui-dark-import.png) | ![Write to DSP — dark](docs/images/ui-dark-write.png) |
| ![Import & analysis — light](docs/images/ui-light-import.png) | ![Write to DSP — light](docs/images/ui-light-write.png) |

The interface uses **Material 3** (violet accent), switches between **dark and
light** from the app bar, and every control is reachable with the keyboard.

## Key features

| Area | Features |
|---|---|
| **Channels** | Unlimited channel profiles (6 sensible defaults: FL, FR, RL, RR, Center, SW), add / edit / delete, per-channel **tags/aliases** |
| **Import** | Single-file load, **drag & drop** or **bulk import** — files are matched to channels by tags, then by fixed patterns (FL/FR/RL/RR/C/SW, CZ+EN keywords), then by first free channel |
| **Analysis** | Vector EQ curve on a logarithmic 20 Hz – 20 kHz axis (−18…+12 dB), band table with frequency range and gain statistics |
| **DSP parameters** | Max. filters **1–31**, entry order `Freq → Q → Gain` or `Freq → Gain → Q`, per-value delay 10–500 ms |
| **Write mode B (mouse)** | Physical clicking into the DSP grid — 4-point **mouse calibration** (F1, Q1, G1, last band) with span computed over the whole table, optional axis lock |
| **Write mode A (keyboard)** | Pure `TAB` traversal — either *by filter* (F1→Q1→G1) or *by row* (Freq1→Freq2→…) |
| **Formatting** | Decimal **comma** for CZ Windows locales, optional `ENTER` after each value, three ways to clear a field |
| **Wizard** | Write all channels one after another, with countdown + "switch channel in Nakamichi DSP" prompt between them |
| **UX** | **Material 3** design, **light/dark theme**, keyboard navigation, snackbar and status banner, sound beeps, **emergency stop**, EN/CZ interface |
| **Platform** | Auto-requests Administrator rights on Windows (single, loop-guarded UAC relaunch), one-file PyInstaller build |

## How it works

```text
 REW export (.txt)          Rew2DSP                    DSP software
┌──────────────────┐   ┌──────────────────────┐   ┌──────────────────────┐
│ Filter 1: ON     │   │ 1. Import & analysis │   │  Band grid / TAB     │
│  Fc 63.2 Hz      │──▶│    • EQ curve         │──▶│  fields              │
│  Gain -4.5 dB    │   │    • band table       │   │                      │
│  Q 1.40          │   │ 2. Export to DSP      │   │  mouse clicks or     │
│ Filter 2: …      │   │    • calibrate mouse  │   │  keyboard + TAB      │
└──────────────────┘   │    • write profile /  │   └──────────────────────┘
                       │      wizard (all)     │
                       └──────────────────────┘
```

1. **Import & analysis** (`Ctrl+1`) — load REW `.txt` files for the active
   channel (or bulk-load for all channels), review the curve and the table.
2. **Export to DSP** (`Ctrl+2`) — set DSP parameters, calibrate the mouse
   (mode B only), open your DSP software, press **Write active profile** or
   **Wizard: all**, and confirm the channel switch when prompted.

The calibration measures the pixel spacing of the DSP grid from the **first and
last band**, so a small clicking error no longer accumulates across the whole
row.

## Installation

Requirements: **Python 3.10+**, a desktop session (Windows recommended — the
mouse/keyboard automation targets a Windows DSP editor).

```bash
git clone https://github.com/hurwajs1999-prog/Rew2DSP.git
cd Rew2DSP

python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
python Rew2DSP.py
```

> **Note:** on non-Windows platforms `pyautogui` needs a display server
> (X11/Wayland) and the app has no sound beeps (`winsound` is Windows-only) —
> it still works, but it is not the primary target platform.

## Quick start

1. **Pick a channel** in the *CHANNEL* bar (defaults: FL, FR, RL, RR, Center,
   SW) — or press **＋ Add** to create your own (e.g. *Left front tweeter* with
   tag `FLT`).
2. **Load filters** — *Browse…* for one file, or *Bulk import…* to assign many
   files at once. The summary dialog tells you which file went where.
3. **Check the curve** and the band table (frequency range, min/max gain).
4. Switch to **Export to DSP**, set *Max. filters*, entry order and delay.
5. **Calibrate the mouse** (mode B): hover over `Freq`, `Q`, `Gain` of band 1
   and over `Freq` of the **last** band — the app beeps and records each point
   after a 3-second countdown. Keep the mouse still!
6. Focus the DSP software, then press **▶ WRITE ACTIVE PROFILE** (or
   **🎛️ WIZARD: ALL** for every channel). Confirm the countdowns and switch
   channels as prompted.
7. **Emergency stop:** flick the mouse into any screen corner.

Full walkthrough with all options: **[docs/user-guide.md](docs/user-guide.md)**.

## Building the Windows .exe

```bash
pip install pyinstaller
pyinstaller Rew2DSP.spec
```

Output: `dist/Rew2DSP.exe` — one-file, windowed (no console), with the app
icon and bundled `assets/`. The `.spec` file is the single source of truth for
the build (`datas=[('assets', 'assets')]`, `console=False`,
`icon=['assets/Rew2DSP_logo.ico']`).

## Keyboard shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+1` | Switch to **Import & analysis** view |
| `Ctrl+2` | Switch to **Export to DSP** view |
| Mouse in screen corner | **Emergency stop** of any running macro (pyautogui failsafe) |

## Configuration file

Settings, channels, filters and mouse calibration are persisted automatically:

| What | Where |
|---|---|
| App config (JSON) | `~/.config/nakamichi_dsp/config.json`<br>(Windows: `C:\Users\<you>\.config\nakamichi_dsp\config.json`) |
| Window geometry + last view | `QSettings("Studio", "NakamichiDSP")`<br>(Windows registry: `HKCU\Software\Studio\NakamichiDSP`) |

`config.json` schema (abridged):

```jsonc
{
  "active_profile_idx": 0,
  "profiles": [
    { "name": "🚗 Left Front (FL)", "file_path": "…/FL.txt",
      "filters": [ { "band": 1, "freq": "63.2", "gain": "-4.5", "q": "1.4", "enabled": true } ],
      "tags": ["FL"] }
  ],
  "calibration_points": [ {"x": 0, "y": 0}, "… 4 points …" ],
  "calibration_scheme": "first_last_max",
  "settings": {
    "lang": "en", "max_filters": 31, "use_comma": false,
    "order": "freq_q_gain", "delay_ms": 100, "countdown_sec": 5,
    "nav_mode": "mouse", "tab_mode": "filters", "clear_mode": "ctrla",
    "enter_after": true, "lock_axis": true
  }
}
```

Deleting this file resets the app to factory defaults. Calibration saved under
an older scheme (`calibration_scheme` ≠ `first_last_max`) is intentionally
ignored — recalibrate once after upgrading.

## Safety

- **pyautogui failsafe** is always on: move the mouse to **any corner of the
  screen** to abort the running macro immediately.
- Writing is preceded by a **countdown** (3–10 s, configurable) so you can
  focus the right window/channel first.
- Profiles with more filters than *Max. filters* trigger a confirmation and
  only the first *N* filters are written.
- The UAC elevation relaunch is guarded by an `--admin-elevated` flag, so it
  can never loop.
- No network access, no telemetry — everything is local.

## Project structure

```text
Rew2DSP/
├── Rew2DSP.py          # Entry point: business logic, workers, automation
├── ui/                 # Material 3 kit (theme tokens, widgets, stylesheet)
├── Rew2DSP.spec        # PyInstaller build recipe
├── requirements.txt    # Runtime dependencies
├── assets/
│   ├── fonts/          # Roboto (Regular / Medium / Bold)
│   ├── icons/          # Material Symbols (SVG)
│   └── Rew2DSP_logo.*  # App logo (SVG / PNG / ICO)
├── docs/               # User guide, architecture, development docs (EN + CS)
│   └── images/         # UI screenshots
├── README.md           # This file (English)
├── README.cs.md        # Český README
├── CONTRIBUTING.md
└── LICENSE             # GPL-3.0
```

## Documentation

| Document | EN | CZ |
|---|---|---|
| README | [README.md](README.md) | [README.cs.md](README.cs.md) |
| User guide | [docs/user-guide.md](docs/user-guide.md) | [docs/user-guide.cs.md](docs/user-guide.cs.md) |
| Architecture | [docs/architecture.md](docs/architecture.md) | [docs/architecture.cs.md](docs/architecture.cs.md) |
| Development & build | [docs/development.md](docs/development.md) | [docs/development.cs.md](docs/development.cs.md) |
| Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) | — |

## License

Released under the [GNU General Public License v3.0](LICENSE).

GPLv3 is required because the GUI is built on **PyQt6**, which itself is
distributed under GPLv3 (or a commercial Riverbank license). If you need a
permissive license for your own fork, switch the GUI layer to **PySide6**
(LGPLv3) — the author may then relicense this project.

> **Disclaimer:** Rew2DSP automates input into a third-party DSP application
> by simulating mouse/keyboard events. Use it at your own risk and always keep
> the emergency stop (mouse in a screen corner) in mind. "Nakamichi" is a
> trademark of its respective owner; this project is not affiliated with it.
