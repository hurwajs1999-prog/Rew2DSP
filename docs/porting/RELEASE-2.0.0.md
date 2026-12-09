# Rew2DSP 2.0.0

Windows release of the Rust/Tauri rewrite. Same config format and path as the
Python application; no GitHub remote, local project only.

## Artifacts

| Artifact | Path | SHA-256 |
|---|---|---|
| NSIS installer (per-user) | `target/x86_64-pc-windows-msvc/release/bundle/nsis/Rew2DSP_2.0.0_x64-setup.exe` | `fabd2d6eb410633150c32678810b88addf2a98396571d89e9fc43111a12491ae` |
| Portable ZIP | `target/x86_64-pc-windows-msvc/release/bundle/portable/Rew2DSP_2.0.0_portable.zip` | `8b920d3d6e3813658c46506ea8705f3c4e8c2a097e96bd746acf48245630b25e` |
| Plain executable | `target/x86_64-pc-windows-msvc/release/rew2dsp.exe` | `92cc621d3519482907e0caa63616819f25fa8ecb097168b1b486a915c4749eda` |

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
- Python-vs-Rust visual comparison at 1180×860 and 150 % DPI.
- `cargo test --workspace`: 9 app + 44 core + 7 golden tests.
- `npm run build` and `npm run check:i18n`: 172 EN/CS keys, 124 used.
- `npm run test:ui`: 18 App + 2 Chart tests (Vitest + Testing Library).

## Config and DSP safety

- Config path: `~/.config/nakamichi_dsp/config.json` (same as Python).
- `config.json.python-backup` is created before the first write.
- The real NDS4831A was restored after testing; the VM config was restored
  byte-identical to the Python backup (`3B507FC7…986E2B`, max_filters 31).

## Known limitations

- `mobile`/Linux automation is a mock; real input is Windows-only.
- Automatic channel switching is mouse-mode only; keyboard mode still asks
  you to switch the DSP channel manually. Recalibrate channel selectors after a
  DPI change or after moving/resizing the DSP window.
- Beep output was not acoustically verified in the VM.
- Windows CI is not configured; quality gates are run locally.
- Beep output was not acoustically verified.
- The full EN/CS user manual (R6-05) is still being written.
