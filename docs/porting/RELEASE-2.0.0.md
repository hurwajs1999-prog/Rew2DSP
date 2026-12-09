# Rew2DSP 2.0.0

Windows release of the Rust/Tauri rewrite. Same config format and path as the
Python application; no GitHub remote, local project only.

## Artifacts

| Artifact | Path | SHA-256 |
|---|---|---|
| NSIS installer (per-user) | `target/x86_64-pc-windows-msvc/release/bundle/nsis/Rew2DSP_2.0.0_x64-setup.exe` | `eee4e190c26b12fa9bd9775962a608e49c27078b51f29ac9ee607de5fb273296` |
| Portable ZIP | `target/x86_64-pc-windows-msvc/release/bundle/portable/Rew2DSP_2.0.0_portable.zip` | `b08bb3e7d783933e8a75b651149aa26f47642409886c069cf1be23f7e20b028f` |
| Plain executable | `target/x86_64-pc-windows-msvc/release/rew2dsp.exe` | `d6e2bed3a6f023aab8d0645d4798f84a605f5e78315b6ad881a73877c18daad4` |

The NSIS installer installs to `%LOCALAPPDATA%\Rew2DSP` and does not require
administrator rights for installation. The app still requests elevation at
startup for input into elevated DSP editors.

## Verified

- Keyboard write: 10 bands + padding to 31.
- Real NDS4831A mouse write: 10 bands, Freq/Gain exact, NDS quantises Q.
- 3-channel wizard (FL/FR/Sub): DONE 100 %.
- Channel order/limit and automatic channel switching (FL → FR, 2 channels).
- DPI 100 / 125 / 150 %: active write and wizard PASS.
- NSIS install, portable ZIP, clean-config start (6 default profiles).
- Config migration from the original Python folder to `~/.config/rew2dsp` (legacy folder untouched).
- Python-vs-Rust visual comparison at 1180×860 and 150 % DPI.
- New 2.0.0 logo (VectorCraft 0.25.3): DSP chip outline with a response curve inside; editable source in `docs/brand/`.
- `cargo test --workspace`: 11 app + 48 core + 7 golden tests.
- `npm run build` and `npm run check:i18n`: 172 EN/CS keys, 124 used.
- `npm run test:ui`: 18 App + 2 Chart tests (Vitest + Testing Library).

## Config and DSP safety

- Config path: `~/.config/rew2dsp/config.json`; an existing config from the original Python folder is copied once on first start (legacy folder left untouched).
- `config.json.python-backup` is created before the first write.
- The real NDS4831A was restored after testing; the VM config was restored
  byte-identical to the Python backup (`3B507FC7…986E2B`, max_filters 31).

## Manual

- [Český manuál](../manual/cs.md)
- [English manual](../manual/en.md)

## Known limitations

- `mobile`/Linux automation is a mock; real input is Windows-only.
- Automatic channel switching is mouse-mode only; keyboard mode still asks
  you to switch the DSP channel manually. Recalibrate channel selectors after a
  DPI change or after moving/resizing the DSP window.
- Beep output was not acoustically verified in the VM.
- Windows CI is not configured; quality gates are run locally.
