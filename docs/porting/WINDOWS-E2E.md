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
