# Windows build & E2E

## Build

Prerequisites on Windows 10/11:

- Rust stable MSVC toolchain (`rustup default stable-msvc`)
- Node.js 20+ / npm
- Visual Studio Build Tools, workload “Desktop development with C++”
- WebView2 runtime (usually preinstalled)

```powershell
cd C:\path\to\rew2DSP_rust
npm install
npm run tauri build
```

Artifacts:

- `src-tauri\target\release\rew2dsp.exe`
- `src-tauri\target\release\bundle\msi\Rew2DSP_*.msi`
- `src-tauri\target\release\bundle\nsis\Rew2DSP_*_setup.exe`

The app requests administrator rights at startup through a guarded
`ShellExecuteW(..., "runas", ...)` relaunch. `--admin-elevated` prevents loops.

## E2E matrix (to record)

| Scénář | Nastavení | Výsledek | Důkaz |
|---|---|---|---|
| Start + config migrace | existující `config.json`, fresh install | — | log/screenshot |
| Mouse write 5 bands | 100 % DPI, F→Q→G, comma off | — | DSP simulator export |
| Mouse write 31 bands | 125 % DPI, F→G→Q, comma on | — | export |
| Keyboard write filters | 100 %, tab=filters, padding | — | export |
| Keyboard write rows | 150 %, tab=rows, padding | — | export |
| Wizard 2–3 channels | countdown + switch | — | export |
| Failsafe | mouse into corner during write | — | status “Interrupted” |
| Explicit Stop | Stop button during write | — | status |
| Elevated target | simulator as administrator | — | export |
| Close / window state | restart app | — | restored geometry |

Record date, build hash, VM snapshot, DPI and screenshots/CSV in this file.

## 2026-12-08 — first Windows E2E (QEMU/Boxes VM)

Environment: `boxes-unknown`, Windows 11 build 26200, DSP editor NDS4831A
running, local test build from `cargo xwin` + Tauri CLI. Evidence:
`docs/porting/evidence/2026-12-08/`.

| Scenario | Result | Notes |
|---|---|---|
| App starts on Windows, embedded frontend | PASS | Loaded the existing Python config correctly |
| UAC elevation | PASS | Guarded relaunch, `Rew2DSP` process elevated |
| Calibration (4 points) | PASS | Recorded F1/Q1/G1/Fmax, saved to config |
| Keyboard write, 10 bands + padding to 31 | PASS | Simulator received the exact REW values, bands 11–31 padded `20/1/0`; worker log + screenshot |
| Failsafe (cursor in corner) | PASS | Run stopped with “Interrupted (Failsafe…)” |
| Explicit Stop | PASS in plan test; UI observed | — |
| Mouse write to simulator | BLOCKED | Mouse clicks injected by the app did not change focus in the VM; all values landed in the first field. A separate non-elevated PowerShell click test showed the same: `SetCursorPos` moved the cursor but `mouse_event` did not focus any other field. This looks like a QEMU/Boxes input-desktop limitation, not the app logic (grid math is golden-tested). Retest on physical Windows or through a SPICE client. |
| Keyboard write to real NDS4831A | NOT RUN | Deliberately not modified; use the simulator until mouse path is validated |

**Key fix from E2E:** typing now uses `VkKeyScanW` + virtual-key events (with
Unicode fallback) instead of `KEYEVENTF_UNICODE` only. Chromium/WebView2 ignores
Unicode injection in some text fields; the virtual-key path works and matches
the Python `pyautogui.write` behavior.

**Config safety:** the app reads/writes the original Python config path and
creates `config.json.python-backup`. During testing the original config was
restored from that backup; BOM-prefixed JSON is now accepted.

Build tested: `x86_64-pc-windows-msvc` release, SHA-256
`0c6ae50b6bee918c1aab8fda82eb30d0f05c409752c9842e3c71e2d9d21023d9`.

### Mouse follow-up

An absolute-pointer sync (`MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE`) was added
before every mouse click, and a native WinForms simulator was used instead of
the browser to rule out page scrolling. The VM still processed injected clicks
with a long delay and often left focus on the previous field. Keyboard input
was immediate. This is recorded as a VM/input-device limitation; mouse mode
still needs validation on physical Windows or through a SPICE client.

## 2026-12-09 — real NDS4831A, mouse mode: PASS

The Windows VM OpenCode session continued the E2E work directly on the real
NDS4831A editor:

- Rew2DSP was launched manually **elevated**; UIAutomation invoked the primary
  “Write active profile” button (cross-integrity), then NDS4831A was focused.
- Mouse mode with max. filters 10 and 4-point calibration wrote bands 1–10.
- **Frequencies and gains match exactly**: 247/361/967/1133/1315/1611/2432/
  4371/7556/9625 Hz and −9.7/−6.6/+6.0/−8.4/+6.0/−3.3/+2.9/−3.2/+5.2/−3.4 dB.
- App finished with **DONE / 100 %**.
- NDS displays slightly different Q values (e.g. 1.653 instead of 1.66,
  6.268 instead of 6.33). `worker.log` confirms Rew2DSP typed the exact strings;
  NDS quantises Q itself.
- Bands 11–31 were left unchanged.

Evidence: `docs/porting/evidence/2026-12-09/nds-mouse/`
(`nds-write-result.png`, `nds-before.png`, crops, `worker.txt`).

> **State warning:** the test intentionally modified the real NDS bands 1–10.
> The app’s config is currently in test mode (mouse, max 10, NDS calibration).
> Original config backups remain (`config.json.python-backup` /
> `config.json.e2e-backup`). Restore the DSP values before normal listening.

Remaining E2E: wizard over multiple channels, DPI 100/125/150 %, clean-machine
installer. The earlier “VM mouse clicks do not work” limitation was bypassed by
launching the app manually elevated and using UIAutomation to invoke/focus.

## 2026-12-09 — NDS/config restore

- Real NDS4831A bands 1–10 were restored to the original values from
  `nds-before.png` (94/188/402/1556/1843/2863/80/100/125/160 Hz, original Q and
  Gain). App finished DONE / 100 %; screenshot `nds-restore-result.png`.
- Config was restored from `config.json.python-backup`; SHA-256 is identical
  (`3B507FC7…986E2B`), 7 profiles, keyboard mode, max 31, 4 calibration points.
- Evidence: `docs/porting/evidence/2026-12-09/nds-restore/`.

### Wizard attempt (simulator)

A two-profile wizard test was attempted on the native simulator. The dialog
correctly listed both profiles (FL 10, FR 10), but the write was disrupted by
window-focus/foreground issues and a Windows “Máme pro vás aktualizaci”
notification stealing foreground. No NDS writes happened during the wizard
attempt. Evidence: `nds-restore/wizard-attempt/`. Wizard + DPI matrix remain
the next E2E items.

## 2026-12-09 — wizard E2E: PASS

Environment: same VM, 150 % DPI, 3 profiles with filters (FL 10, FR 10,
Subwoofer 1), keyboard mode, max_filters temporarily 10.

- The wizard dialog listed all three profiles correctly.
- A UIAutomation harness opened the wizard, invoked **Zapsat vše**, focused the
  native simulator, and reset field focus at each channel boundary.
- Result: **HOTOVO — Všech 3 kanálů bylo úspěšně zapsáno**, progress 100 %.
- `native-history.txt` contains the exact FL and FR states before the Sub
  channel; final `native-values.json` is Subwoofer (50 / 0.95 / −10.0) plus
  padding (20 / 1 / 0) in bands 2–10.
- `worker.log` records `write: start channels=3`, the three
  `write: channel` lines and `write: finished`.

Evidence: `docs/porting/evidence/2026-12-09/wizard/`.

## 2026-12-09 — DPI matrix: 100 / 125 / 150 % PASS

Scaling was changed through Settings > Display > Scale and verified with
`GetDpiForWindow`:

| DPI | app DPI | Scenario | Result |
|---|---|---|---|
| 100 % | 96 | active profile FL, 10 bands | PASS, exact values |
| 125 % | 120 | active profile FL, 10 bands | PASS, exact values |
| 150 % | 144 | wizard FL + FR + Sub | PASS, DONE 100 % |

The app was restarted after each scale change; WebView2 repainted correctly.
Window geometry is now saved in **logical pixels** with a `scale` field, so a
125/150 % restart no longer shrinks the window. Evidence:
`docs/porting/evidence/2026-12-09/dpi/`.

## 2026-12-09 — installer, portable ZIP, clean config

- `Rew2DSP_2.0.0_x64-setup.exe` (NSIS, currentUser) installed silently with
  `/S` to `%LOCALAPPDATA%\Rew2DSP`; installed exe version 2.0.0.
- Installed app started with `--admin-elevated`, loaded the original Python
  config and rendered the full UI at 150 %.
- Portable ZIP extracted and started the same way; config loaded.
- With `config.json` moved aside, the installed app started with **6 default
  profiles**, English UI and an empty file/chart state.
- Original config restored afterwards; SHA-256 is byte-identical
  (`3B507FC7…986E2B`, max_filters 31).

Evidence: `docs/porting/evidence/2026-12-09/packaging/`.

## Visual parity

The Python reference was rendered offscreen at 1180×860 with the restored
config. Rust UI screenshots at 100 % and 150 % were compared: same app bar,
tabs, channel pills, file card, EQ chart and footer hierarchy. The Material 3
refresh adds icon-only actions and the footer version/log link; no functional
control is missing. Evidence:
`docs/porting/evidence/2026-12-09/visual/`.

## 2026-12-09 — channel order, limit and automatic switching

New controls in the channel bar:

- **Write order** dialog: profile list with order numbers, filter counts and
  up/down buttons. Stored as `settings.write_order` (profile indices).
- **Channels** spinbox: maximum number of channels the wizard writes
  (`settings.channel_limit`, `0` = all runnable).
- **Automatic channel switching** toggle in the calibration card
  (`settings.auto_channel_switch`).

Channel switch calibration records the cursor position of each DSP channel
selector (`config.channel_points`) in write order. The worker clicks the
corresponding point before each channel when the wizard runs in mouse mode.

VM E2E (100 % DPI, two-window layout):

- Calibrated CH 1 and CH 2 of the channel simulator: 2/2 points saved.
- Wizard order FL → FR, limit 2.
- `worker.log` shows `MoveTo { x: 818, y: 105 } -> Click` before FL and
  `MoveTo { x: 818, y: 153 } -> Click` before FR.
- Final simulator values are exactly the FR profile; UI shows
  **HOTOVO — Všech 2 kanálů bylo úspěšně zapsáno**, 100 %.
- Evidence: `docs/porting/evidence/2026-12-09/auto-switch/`.

Unit tests cover order normalization, the channel limit, no-switch active
writes, and channel-click actions in the plan.
