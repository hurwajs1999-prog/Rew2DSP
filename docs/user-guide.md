# Rew2DSP — User Guide

🇬🇧 English · [🇨🇿 Český návod](user-guide.cs.md)

This guide walks through the whole Rew2DSP workflow, from importing REW files
to writing the filters into the DSP software.

- [1. Interface overview](#1-interface-overview)
- [2. Channels](#2-channels)
- [3. View: Import & analysis](#3-view-import--analysis)
- [4. View: Export to DSP](#4-view-export-to-dsp)
- [5. Mouse calibration (Mode B)](#5-mouse-calibration-mode-b)
- [6. Running the automation](#6-running-the-automation)
- [7. Status badges & sounds](#7-status-badges--sounds)
- [8. Language](#8-language)
- [9. Troubleshooting & FAQ](#9-troubleshooting--faq)
- [10. Reset to factory defaults](#10-reset-to-factory-defaults)

---

## 1. Interface overview

The window is organised in four horizontal strips:

| Strip | Contents |
|---|---|
| **App bar** | Logo and title, **status chip**, light/dark toggle, language selector (English / Čeština) |
| **Tabs** | **Import & analysis** (`Ctrl+1`) and **Write to DSP** (`Ctrl+2`) |
| **Channel bar** | Channel chips (name + number of loaded filters), **＋**, **✏️**, **🗑** icon buttons |
| **Content** | Scrollable cards belonging to the selected view |
| **Status footer** | Live progress bar, percentage and the current status message — always visible |

The window keeps one size (it no longer jumps when you switch views) and
remembers its geometry and the last opened view between starts. Below
1080 px the two export columns stack vertically so nothing is cut off.

**Status chip** (top right) always shows the current state, e.g.
`● READY`, `● IMPORT OK`, `● CALIBRATING`, `● CALIBRATED`, `● WRITING`,
`● SWITCH CHANNEL`, `● RUNNING`, `● DONE`, `● INTERRUPTED`.

The **sun / moon** button switches between the dark and light Material 3
theme; the choice is stored in `config.json`.

## 2. Channels

A **channel (profile)** is one speaker plus its loaded REW filters. Six
sensible defaults exist:

- 🚗 Left Front (FL), 🚗 Right Front (FR)
- 🔊 Left Rear (RL), 🔊 Right Rear (RR)
- 📢 Center, 🔊 Subwoofer (SW)

You can add an unlimited number of your own (for example *Left front tweeter*,
*Right front tweeter*, *Rear deck*…).

### Tags / aliases

**✏️ Edit** opens a dialog with two fields:

- **Channel name** — how the channel appears everywhere in the UI.
- **Tags / aliases for bulk import** — comma-separated shortcuts, e.g.
  `FLT, TW`. A file whose name contains a tag as a **whole word** is assigned
  to that channel during bulk import.

Word matching ignores case and diacritics and treats `_`, `-` and spaces as
separators: the tag `FLT` matches `FLT_levy.txt` and `my-FLT-final.txt`, but
**not** `FLT2.txt`. The **longest** matching tag wins (so `FLT` beats `FL`).

### Deleting channels

The last remaining channel cannot be deleted. Deleting any other channel asks
for confirmation.

## 3. View: Import & analysis

### Card — REW file for channel

- Shows the active channel and the path of its loaded file.
- **Procházet… / Browse…** — load one REW export (`.txt`) for the *active*
  channel.
- **📂 Bulk import…** — select any number of files at once; each file is
  assigned to a channel automatically.

#### Bulk-import matching order

1. **Channel tags** — whole-word match of the file name against all tags of all
   channels (longest tag wins).
2. **Fixed patterns** — `FL`, `FR`, `RL`, `RR`, `C/center`, `SW/sub` in the
   file name, combined with Czech/English keywords in the channel name
   (*levý přední / left front*, *pravý zadní / right rear*, *střed / center*,
   *subwoofer*…).
3. **Fallback** — the first channel that has no filters loaded yet.

Files that end up without a channel (or contain no filters) are listed under
*Not assigned* in the summary dialog.

### Card — Equalizer frequency response

A vector-rendered EQ curve on a logarithmic axis (20 Hz – 20 kHz, −18…+12 dB):

- the line is the summed response of all enabled peaking filters,
- dots mark individual bands with their `#number` labels (labels are hidden
  when bands are too close together),
- the 0 dB line is highlighted, the fill under the curve fades out downwards.

The curve recalculates whenever a file is loaded or the channel changes.

### Card — EQ bands & statistics

Table with `# Band | Frequency (Hz) | Gain (dB) | Width (Q) | Status`, plus a
stats chip: number of bands, frequency range and minimum/maximum gain.
Positive gains are green, negative gains red.

> **Parsing note:** only lines beginning with `Filter N:` are read; entries
> marked `OFF`/`None` in the REW export are **skipped entirely**, so the table
> always shows enabled bands.

## 4. View: Export to DSP

### Card — DSP hardware parameters

| Setting | Range / values | Meaning |
|---|---|---|
| **Max. number of filters** | 1–31 | How many bands the DSP table has. Also the span used by mouse calibration. |
| **Entry order** | `Freq → Q → Gain` / `Freq → Gain → Q` | Order in which values are typed |
| **Delay / pause** | 10–500 ms (step 10) | Pause after **each** typed value — increase it if the DSP app drops characters |

If a profile contains **more filters** than *Max. filters*, you get a warning
before writing; only the first *N* filters are written.

### Card — Write method & calibration

**🖱️ Mode B: Mouse (physical clicking) — recommended**

- For each loaded band the app moves the mouse to the *Freq*, *Q* and *Gain*
  cells of the DSP grid, clicks, clears the field and types the value.
- Requires a one-time **4-point calibration** (see below).
- **🔒 Lock axis** (default on) freezes the axis that matters less, so a
  slightly tilted calibration line cannot make the cursor drift away from the
  row.

**⌨️ Mode A: Keyboard (TAB sequence only)**

- No calibration needed. The app types the value and presses `TAB`, for the
  whole matrix.
- **TAB behavior:**
  - *By filters (F1→Q1→G1)* — completes one band completely, then moves on.
  - *By rows (Freq1→Freq2→…)* — fills one column across all bands, then the
    next column.
- Missing bands are **padded with defaults** (`Freq 20`, `Q 1`, `Gain 0`) so
  that every DSP field receives a value and nothing shifts to the wrong slot.

**Common options (both modes)**

| Option | Effect |
|---|---|
| **Clear value** | `CTRL+A + Backspace` (safest), `Double-click`, or `Nothing` (just click) — how the old content of a field is removed |
| **Replace decimal dot with comma** | Types `63,2` instead of `63.2` — needed on CZ Windows locales |
| **Press ENTER after each value** | Confirms every field immediately |
| **Lock axis** | (Mode B) keeps the mouse from drifting off the row |

In Mode B the calibration box is visible; in Mode A it is hidden and the *TAB
behavior* row becomes active (the two are mutually exclusive by design).

### Card — Run automation

| Control | Meaning |
|---|---|
| **▶ WRITE ACTIVE PROFILE** | Writes only the currently selected channel |
| **🎛️ WIZARD: ALL** | Writes every channel that has filters, one after another |
| **Delay before writing channel (s)** | 3–10 s countdown *before each channel* — use it to switch to the right channel in the DSP app |
| **Progress bar** | Overall progress across all channels being written |
| **Status console** | Live log of the current band, values and prompts |

## 5. Mouse calibration (Mode B)

Press **🎯 Run mouse calibration (4 points)**. The app walks you through four
steps; each step shows a **3-second countdown**, then records the current
cursor position with a beep:

1. **Frequency of band 1** — hover the *Freq* field of the 1st EQ band.
2. **Q (width) of band 1** — hover the *Q* field of the 1st band.
3. **Gain of band 1** — hover the *Gain* field of the 1st band.
4. **Frequency of the LAST band** — hover the *Freq* field of band
   *Max. filters*. This is the key point: the column spacing is computed as

   ```text
   Δ = (position of last band − position of band 1) / (max_filters − 1)
   ```

   because the span covers the whole row, a tiny clicking error stays bounded
   instead of accumulating 30× across the table.

The four coordinates are stored (with `calibration_scheme: "first_last_max"`)
and shown in the four step boxes as `[x, y]`. The status chip changes to
`✓ Calibrated (ΔX:…, ΔY:…)` and the run buttons unlock.

**Recalibrate whenever** you change screen resolution, DPI scaling, window
position/size of the DSP app, or the *Max. filters* value (the 4th step follows
*Max. filters*, so its label changes accordingly).

**Tips**

- Do not move the mouse during the countdown — the position is sampled once.
- Keep the DSP window at the same place/zoom you will use for writing.
- Old calibrations saved by previous app versions are ignored on purpose;
  you will see *Not calibrated* and simply calibrate again.

## 6. Running the automation

1. Save your work in other applications — the macro takes over input.
2. Focus the **DSP software** and select the channel you want to write.
3. Press **▶ WRITE ACTIVE PROFILE** (single) or **🎛️ WIZARD: ALL** (all).
4. For the wizard, confirm the list of channels to be written.
5. Watch the countdown: *"Switch to this channel in Nakamichi DSP! Writing in:
   5 s"* — use it to select the right channel, then don't touch mouse/keyboard.
6. The app writes each band, beeps when a channel finishes and prompts you to
   switch to the next one. Between channels there is a short extra pause.
7. When everything is done: `✓ DONE! All N channels were written successfully.`

**Emergency stop:** at any moment, **move the mouse into any corner of the
screen** — pyautogui's failsafe aborts the macro and the app reports
*"The writing was interrupted (Failsafe: mouse in the corner of the screen)."*

**Mouse mode writes only the bands you actually loaded** (up to *Max.
filters*); remaining DSP bands keep their previous values. Keyboard mode fills
the entire matrix with defaults for the missing bands.

## 7. Status badges & sounds

| Badge | Meaning |
|---|---|
| `● READY` | Idle, waiting for input |
| `● IMPORT OK` | Bulk import finished |
| `● CALIBRATING` / `● CALIBRATED` | Mouse calibration in progress / saved |
| `● CALIBRATION ERROR` | Calibration failed — run it again |
| `● WRITING` | Values are being typed right now |
| `● SWITCH CHANNEL` | Countdown — switch channel in the DSP app |
| `● RUNNING` | Automation running (other steps) |
| `● DONE` / `● INTERRUPTED` | Finished / stopped by failsafe |

Status beeps (`winsound`) mark calibration recordings, channel completion and
the end of the whole run; on non-Windows systems a terminal BEL is used
instead.

## 8. Language

The top bar offers **English** (default) and **Čeština**. Switching language
restarts the window with the new locale; the choice is stored in
`config.json` under `settings.lang`.

## 9. Troubleshooting & FAQ

**The run buttons are greyed out.**
Either no filters are loaded, or you are in Mode B without calibration. The
status console tells you which.

**`pyautogui` is not installed.**
The status console shows a warning. Install it with `pip install pyautogui`
(the analysis view still works without it).

**The DSP app doesn't accept some values / skips digits.**
Increase *Delay / pause* (e.g. 150–250 ms). Make sure the DSP window is in the
foreground and no overlay steals focus.

**Values land in the wrong cells.**
Recalibrate (Mode B) — usually the DSP window moved, was resized, or *Max.
filters* changed. In Mode A check the *TAB behavior* setting.

**Decimal separator is wrong.**
Enable *Replace decimal dot with comma* for CZ Windows locales.

**The cursor drifts away from the row.**
Keep *Lock axis* enabled and redo calibration with steady hands.

**Nothing happens after pressing Write (Mode A).**
Click into the first field of the DSP app so that it has keyboard focus, then
start.

**Can I use a different DSP software?**
Yes — anything that has a grid of `Freq / Q / Gain` fields works with mouse
mode; keyboard mode requires the same TAB order you configure in the app.

**Does it work on Linux/macOS?**
The analysis part does. Automation needs a display server and has no failsafe
corners testing guarantees — Windows is the primary target.

## 10. Reset to factory defaults

Close the app and delete:

- `~/.config/nakamichi_dsp/config.json` (Windows:
  `C:\Users\<you>\.config\nakamichi_dsp\config.json`) — profiles, filters,
  settings and calibration;
- optionally the `QSettings` entry `HKCU\Software\Studio\NakamichiDSP`
  (Windows registry) or `~/.config/Studio/NakamichiDSP.conf` — window geometry
  and last view.

See also: [README](../README.md) · [Architecture](architecture.md) ·
[Development](development.md)
