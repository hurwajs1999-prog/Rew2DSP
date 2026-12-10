# Rew2DSP (Rust + Tauri)

Rew2DSP turns [Room EQ Wizard](https://www.roomeqwizard.com/) parametric EQ
exports into settings in a DSP editor. This repository is the Rust/Tauri 2
rewrite of the original Python/PyQt6 application.

> **Project status:** **2.0.0** release. Windows is the primary target; the
> original Python project is kept untouched as a reference and fallback.

## Important

- This is a **separate project**. It does not modify the original
  `/home/jakubcwiertka/opencode/Rew2DSP` project.
- **No GitHub remote is configured.** The project stays local on this PC.
- The original Python application is not a runtime dependency. It is only used
  to generate golden parity fixtures (`tools/gen_golden.py`).
- The application uses **`~/.config/rew2dsp/config.json`**. On first start it
  copies an existing config from the original Python folder (the old folder is
  left untouched). The JSON schema remains compatible, and a
  `config.json.python-backup` is created before the first write.

## Stack

| Layer | Technology |
|---|---|
| Desktop shell | Tauri 2 |
| Frontend | React 19 + TypeScript + Vite |
| Backend / domain | Rust (2024 edition) |
| Windows input | `windows` crate (`SendInput`, `SetCursorPos`, `GetCursorPos`) |
| Config | `serde` / JSON, compatible with the Python application |

## Implemented so far

- Domain model, REW parser, EQ response curve, mouse grid, keyboard TAB
  sequence, tag/bulk-import matching, statistics and config migration.
- Tauri commands for loading/importing files, channels, settings, calibration
  and writing.
- React UI shell: Material 3-style app bar, tabs, channel bar, import/analysis
  view, write view, calibration stepper, dialogs and status footer.
- Automation planner and worker with a mock backend on non-Windows systems and
  a Windows `SendInput` backend.
- Wizard channel order, channel-count limit, optional automatic DSP channel
  switching and a one-time channel-selector calibration.
- Golden parity tests against the Python implementation (parser, curve, grid,
  keyboard sequence, matching, tags, normalization).

Windows E2E has been verified in a Windows 11 VM: keyboard mode wrote 10 bands +
padding to the simulator, mouse mode wrote 10 bands to the real NDS4831A
(Freq/Gain exact; NDS quantises Q), the 3-channel wizard completed at DONE
100 %, and the same flows pass at 100 / 125 / 150 % DPI. The NSIS installer and
portable ZIP were both tested, including a clean-config start with six default
profiles. Logging, the full EN/CS translation audit and a Python-vs-Rust visual
comparison are complete. Remaining items are optional (Windows CI, automated UI
test harness and documentation polish). See
[`PROGRESS.md`](PROGRESS.md), [`docs/porting/PARITY.md`](docs/porting/PARITY.md)
and [`docs/porting/WINDOWS-E2E.md`](docs/porting/WINDOWS-E2E.md).

## User manual

- [Český manuál](docs/manual/cs.md)
- [English manual](docs/manual/en.md)

The manual covers installation, channels and write order, import/analysis,
DSP parameters, grid and channel-switch calibration, wizard/automatic
switching, logs, config compatibility, shortcuts and troubleshooting.

## Requirements

### Windows (primary)

- Windows 10/11
- [Rust](https://rustup.rs/) stable (MSVC toolchain)
- Node.js 20+ and npm
- Visual Studio Build Tools with the “Desktop development with C++” workload
- WebView2 runtime (preinstalled on current Windows 10/11)

### Linux (development / analysis only)

Tauri needs WebKitGTK development files. On Fedora:

```bash
sudo dnf install webkit2gtk4.1-devel javascriptcoregtk4.1-devel \
  libsoup3-devel librsvg2-devel gtk3-devel
```

The automation backend on Linux is a mock: it does not move the real mouse or
type into another window. Real automation is Windows-only, matching the
original application's primary target.

## Keyboard shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+1` / `Ctrl+2` | Import & analysis / Write to DSP |
| `Ctrl+Enter` | Write the active profile |
| `Ctrl+Shift+Enter` | Wizard for all channels |
| `Ctrl+Shift+C` | Start mouse calibration (mouse mode) |
| `Esc` | Stop the running automation |

## Run

```bash
npm install
npm run tauri dev
```

## Build for Windows

```bash
npm install
npm run tauri build
```

The Windows bundles are produced under
`src-tauri/target/release/bundle/` (NSIS installer; MSI can be enabled by
changing `src-tauri/tauri.windows.conf.json`). The plain executable is
`src-tauri/target/release/rew2dsp.exe` and can be shipped as a portable ZIP
together with the WebView2 runtime if the target machine does not have it.

> The app requests administrator rights at startup on Windows (via a guarded
> `ShellExecuteW` relaunch), because Windows UIPI otherwise blocks input into
> an elevated DSP editor.

## Tests

```bash
# Fast, platform-independent core tests
cargo test -p rew2dsp-core

# Frontend type-check and production build
npm run build

# EN/CS dictionary parity and key usage
npm run check:i18n

# React UI harness (Vitest + Testing Library, jsdom)
npm run test:ui

# Rust app compile check (needs the platform Tauri prerequisites)
cargo check -p rew2dsp
```

Regenerate the golden fixtures from the original Python project:

```bash
python3 tools/gen_golden.py /home/jakubcwiertka/opencode/Rew2DSP
```

## Configuration

The Rust application stores its config here:

```text
~/.config/rew2dsp/config.json
```

On Windows this is `C:\Users\<user>\.config\rew2dsp\config.json`.

If a config from the original Python application exists, Rew2DSP copies it once
into the new folder on first start. The legacy folder is not modified, so the
Python and Rust applications keep separate configs after migration. Profiles,
filters, tags, settings, calibration points and the optional `window` object
are stored in the file; the Python app ignores fields it does not know.

## Diagnostics log

The Rust version writes a rotating local log:

```text
~/.config/rew2dsp/logs/rew2dsp.log
```

It records startup, config load/save, calibration and write requests, worker
events, errors and panics. At 5 MB the current file is renamed to
`rew2dsp.log.1` and a new one is started. The footer link **Open log** reveals
the file in the system file manager. The log is local only; nothing is sent
anywhere.

## Project layout

```text
crates/rew2dsp-core/   Pure domain logic (no GUI/OS dependencies) + golden tests
src/                   React UI
src-tauri/             Tauri app, commands, state, Windows automation
tools/gen_golden.py    Generates parity fixtures from the Python baseline
tools/fixtures/        Sample inputs used by the parity suite
docs/manual/           Czech and English user manuals
docs/brand/            Editable logo source and VectorCraft build recipe
docs/porting/          Plan, decisions, parity matrix, journal
PROGRESS.md            Living task dashboard
AGENTS.md              Session protocol for local AI-assisted development
```

## License

GPL-3.0-or-later. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
