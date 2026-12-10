# Rew2DSP 2.0.0

Windows release of the Rust/Tauri rewrite. Same config format and path as the
Python application. Published in `hurwajs1999-prog/Rew2DSP`; the original
Python app stays available as `v1.0-legacy` (GPL-3.0-or-later).

## Artifacts

| Artifact | Path | SHA-256 |
|---|---|---|
| NSIS installer (per-user) | `target/x86_64-pc-windows-msvc/release/bundle/nsis/Rew2DSP_2.0.0_x64-setup.exe` | `86297f465e205f9235310a361378f5a0c747a41d4056db25f8fe08d4d7480a9d` |
| Portable ZIP | `target/x86_64-pc-windows-msvc/release/bundle/portable/Rew2DSP_2.0.0_portable.zip` | `efb3048e45ca0666a9a9918d74a0de75c3f24ecd73b779ee7655faf0b0ce37e2` |
| Plain executable | `target/x86_64-pc-windows-msvc/release/rew2dsp.exe` | `348dd68cf71df8b01dd0d7a4c8e83903631c3f291d489a7ec5f4b20b5f5f5349` |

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
- `cargo test --workspace`: 13 app + 48 core + 7 golden tests.
- `npm run build` and `npm run check:i18n`: 172 EN/CS keys, 124 used.
- `npm run test:ui`: 20 tests (Vitest + Testing Library).

## Config and DSP safety

- Config path: `~/.config/rew2dsp/config.json`; an existing config from the original Python folder is copied once on first start (legacy folder left untouched).
- `config.json.python-backup` is created before the first write.
- The real NDS4831A was restored after testing; the VM config was restored
  byte-identical to the Python backup (`3B507FC7…986E2B`, max_filters 31).

## Manual

- [Český manuál](../manual/cs.md)
- [English manual](../manual/en.md)

## License

- Rew2DSP 2.0 (code, assets, docs): MIT, see `LICENSE` and `NOTICE`.
- The original Python app, its history and `v1.0-legacy` remain
  GPL-3.0-or-later; the MIT license is not retroactive.

## Known limitations

- `mobile`/Linux automation is a mock; real input is Windows-only.
- Automatic channel switching is mouse-mode only; keyboard mode still asks
  you to switch the DSP channel manually. Recalibrate channel selectors after a
  DPI change or after moving/resizing the DSP window.
- Beep output was not acoustically verified in the VM.
- Windows CI is not configured; quality gates are run locally.
