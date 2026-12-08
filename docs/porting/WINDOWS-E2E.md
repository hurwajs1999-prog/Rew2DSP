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
