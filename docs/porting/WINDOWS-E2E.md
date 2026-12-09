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
