# Rew2DSP 2.0.0 — User Manual (EN)

Rew2DSP turns Room EQ Wizard (REW) parametric EQ exports into settings in the
Nakamichi DSP editor. It can write one active profile or all channels in
sequence, including automatic channel switching in mouse mode.

> This manual covers the Windows 2.0.0 build. The configuration stays
> compatible with the original Python/PyQt6 application.

## 1. What the app does

1. Reads a REW export (`*.txt`) and extracts filters (Freq, Gain, Q).
2. Shows the EQ curve, band table and statistics.
3. Writes the values into the DSP editor according to the settings and
   calibration:
   - **mouse** mode clicks and overwrites fields,
   - **keyboard** mode sends values plus TAB/ENTER.
4. For bulk writes it can switch DSP channels automatically.

The app **does not modify** the original Python project. It uses its own config
at `~/.config/rew2dsp/config.json`; an existing config from the original Python
application is copied once on first start. A backup is created before the first
write.

## 2. Requirements and installation

### Windows

- Windows 10 or 11 (64-bit)
- WebView2 Runtime — usually preinstalled on current Windows
- No administrator rights are needed for installation

### Install

Use one of the artifacts:

- **NSIS installer**: `Rew2DSP_2.0.0_x64-setup.exe`
  - per-user install into `%LOCALAPPDATA%\Rew2DSP`
  - creates a Start menu entry and an uninstaller
- **Portable ZIP**: extract `Rew2DSP_2.0.0_portable.zip` and run
  `Rew2DSP.exe`

The installer and portable build are not code-signed. Windows SmartScreen may
show a warning — this is a local build, not a tampered file.

### First launch

The app requests **elevation (UAC)** at startup. This is required to send
input to a DSP editor that may be running elevated (Windows UIPI). If you deny
elevation, writing into an elevated DSP editor will not work.

## 3. Quick start

1. Start Rew2DSP and allow the UAC prompt.
2. Open the target channel in the DSP editor.
3. Load a REW export for the active channel in Rew2DSP.
4. Check **DSP parameters** (max filters, order, delay).
5. In mouse mode, run **grid calibration** (4 points).
6. Click **Write active profile**.
7. For multiple channels, set the order/limit and run **Wizard: all channels**.

## 4. Interface overview

### Top bar

- app name and version,
- status chip (READY, WRITING, DONE, …),
- light/dark theme toggle,
- language selector **English / Čeština**.

### Tabs

- **Import & analysis** — file, EQ curve, table and statistics.
- **Write to DSP** — write parameters, calibration and run controls.

### Channel bar

- profiles (channels) with their filter count,
- a small number badge = write order,
- **Channels:** maximum number of channels for the wizard,
- **Write order** — dialog with ordering arrows,
- add / edit / delete channel.

### Footer

- status message,
- progress indicator,
- app version,
- **Open log** link.

## 5. Channels and profiles

Each channel has:

- a **name** (for example “Left Front (FL)”),
- **tags / aliases** for bulk import (for example `FL, FLT`),
- the loaded REW file and filters.

### Add and edit

- **+** adds a channel,
- **pencil** edits name and tags,
- **bin** deletes the channel (the last channel cannot be deleted).

Tags are used by bulk import: a file whose name contains one of the tags is
assigned to that channel.

### Write order

The **Write order** dialog shows all profiles in the order the wizard will use.

- ↑/↓ arrows change the order.
- Channels without filters are skipped.
- The number of written channels is limited by **Channels:**.
  - `0` / empty = all channels with filters,
  - for example `2` = the first two channels in the order.

The order and limit are stored in the configuration.

## 6. Import and analysis

### Single file

1. Select the active channel.
2. Click **Browse…**.
3. Pick a REW export `*.txt`.

### Bulk import

1. Click **Bulk import…**.
2. Select multiple files.
3. The app assigns them by file name and channel tags.
4. A summary shows loaded, assigned and unassigned files.

### Drag & drop

You can drop `*.txt` files directly into the window. One file loads into the
active channel; multiple files start a bulk import.

### EQ curve and table

- The chart shows the frequency response from 20 Hz to 20 kHz.
- Hovering a marker shows a tooltip with Freq, Gain and Q.
- The table lists bands, frequency, gain, Q and status.
- Statistics show band count, range and min/max gain.

## 7. DSP parameters

| Item | Meaning |
|---|---|
| **Max. filters (1–31)** | Number of DSP bands; missing bands are padded with `20 Hz / Q 1 / 0 dB`. |
| **Entry order** | `Frequency → Q → Gain` or `Frequency → Gain → Q`. |
| **Delay / pause (ms)** | Pause between values (10–500 ms). |
| **Delay before channel write (s)** | Countdown before each channel (3–10 s). |
| **Write method** | Mouse (physical clicks) or keyboard (TAB). |
| **Clear value** | CTRL+A + Backspace, double-click, or nothing. |
| **Decimal comma** | Replace `.` with `,` for Czech Windows. |
| **ENTER after each value** | Presses Enter after writing a value. |
| **Lock axis** | Prevents mouse drift during vertical/horizontal movement. |

Keyboard mode only uses TAB sequences; mouse calibration is not used.

## 8. Calibration

Calibration is done on the **Write to DSP** tab.

### 8.1 Grid calibration (4 points)

Required for **mouse** mode. You need 4 points:

1. Frequency of the 1st band
2. Q of the 1st band
3. Gain of the 1st band
4. Frequency of the last band (`max_filters`)

Procedure:

1. Click **Run mouse calibration (4 points)**.
2. For each point, hover over the matching field in the DSP.
3. Do not move the mouse until it beeps and the position is saved.
4. The calibration is saved after the 4th point.

The calibration is used to calculate all band positions. Repeat it after a DPI
or resolution change, or after a major change to the DSP window.

### 8.2 Channel-switch calibration

Only required for **automatic channel switching** in mouse mode.

1. On the **Write to DSP** tab enable
   **Switch DSP channels automatically**.
2. Click **Calibrate channel switching (N)**.
3. Hover over the channel selector of channel 1, channel 2, … in the DSP.
4. Each position is recorded after 3 s.

`N` matches the number of channels to write (order + limit). The calibration is
stored as selector positions; repeat it after a DPI change or after moving the
DSP window.

## 9. Writing to the DSP

### 9.1 Active profile

- **Write active profile** button or `Ctrl+Enter`.
- Writes only the currently selected channel.
- In mouse mode, grid calibration must be complete.

### 9.2 Wizard: all channels

- **Wizard: all channels** button or `Ctrl+Shift+Enter`.
- Uses the order and limit from the channel bar.
- A countdown runs before each channel.
- In mouse mode with automatic switching, the app clicks the calibrated channel
  selector and then writes the filters.
- In keyboard mode you must switch the DSP channel manually during the
  countdown.
- When finished, the app shows **DONE** at 100 %.

### 9.3 Stop and failsafe

- **Esc** or **Stop automation** interrupts the write.
- **Failsafe**: during writing, flick the mouse into any screen corner. The app
  stops and shows “Interrupted”.

### 9.4 Progress

The footer shows status and percentage. During writing, the current channel,
band and values are shown in the status area/table.

## 10. Logs and diagnostics

The app writes a local log:

```text
~/.config/rew2dsp/logs/rew2dsp.log
```

On Windows:

```text
C:\Users\<user>\.config\rew2dsp\logs\rew2dsp.log
```

- At 5 MB the current log is renamed to `rew2dsp.log.1`.
- It records startup, config load/save, calibration, writing, errors and panics.
- The **Open log** footer link opens the log folder.
- The worker log is `worker.log` in the same directory as the config.

The log stays on your PC only.

## 11. Config, backup and compatibility

Rew2DSP uses its own config:

```text
~/.config/rew2dsp/config.json
```

On Windows:

```text
C:\Users\<user>\.config\rew2dsp\config.json
```

On first start an existing config from the original Python application is
copied into the new folder. The legacy folder is left untouched, so the Python
and Rust applications keep separate configs after migration. The JSON schema
stays compatible.

- `config.json.python-backup` is created before the first write.
- The config contains profiles, filters, tags, settings, calibration points and
  window geometry.
- New fields (write order, limit, automatic switching, channel-selector
  calibration) are ignored by the Python app; saving in Python may drop them.
- If the config cannot be loaded, the app offers defaults and shows a warning.

## 12. Keyboard shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+1` | Import & analysis |
| `Ctrl+2` | Write to DSP |
| `Ctrl+Enter` | Write active profile |
| `Ctrl+Shift+Enter` | Wizard: all channels |
| `Ctrl+Shift+C` | Start mouse calibration |
| `Esc` | Stop automation |

## 13. Troubleshooting

| Problem | Solution |
|---|---|
| App does not elevate | Run it manually as administrator; make sure UAC is not blocked. |
| Writing into the DSP does nothing | Verify the DSP is in the foreground and runs at the same/elevated integrity. |
| Values land in the wrong fields | Repeat grid calibration; check DPI and the DSP window position. |
| Automatic switching does nothing | Enable it, calibrate channel selectors and check the `N` count. |
| Layout breaks after a DPI change | Restart the app; repeat calibration. |
| WebView2 is missing | Install the WebView2 Runtime (or use the offline installer). |
| SmartScreen warns about the installer | The installer is unsigned; allow it only if it comes from your build. |
| Config failed to load | Check the JSON and use `config.json.python-backup`. |
| Need to find the cause | Open `rew2dsp.log` and `worker.log`. |

## 14. Limitations

- Automatic channel switching works in **mouse** mode only.
- Keyboard mode requires manual channel switching in the DSP.
- Repeat calibration after a DPI/resolution change or after moving/resizing the
  DSP window.
- Beep output was not acoustically verified in the VM.
- The Linux/mobile backend is a mock; real input is Windows-only.

## 15. Uninstall and update

- **NSIS**: Settings → Apps → Rew2DSP → Uninstall, or run
  `%LOCALAPPDATA%\Rew2DSP\uninstall.exe`.
- **Portable**: delete the extracted folder.
- Config and logs stay in `~/.config/rew2dsp` and are not removed by the
  uninstaller; the legacy config used by the original Python application stays
  in its old folder. You can restore the backup from `config.json.python-backup`.

## 16. Further information

- [Release 2.0.0](../porting/RELEASE-2.0.0.md)
- [Parity and status](../porting/PARITY.md)
- [Windows E2E and evidence](../porting/WINDOWS-E2E.md)
- [Progress](../../PROGRESS.md)
