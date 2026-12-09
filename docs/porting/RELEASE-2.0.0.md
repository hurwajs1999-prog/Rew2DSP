# Rew2DSP 2.0.0

Windows release of the Rust/Tauri rewrite. Same config format and path as the
Python application; no GitHub remote, local project only.

## Artifacts

| Artifact | Path | SHA-256 |
|---|---|---|
| NSIS installer (per-user) | `target/x86_64-pc-windows-msvc/release/bundle/nsis/Rew2DSP_2.0.0_x64-setup.exe` | `4fd884f6b048842058a1639f0a58979a66b99cd195abc99e59eb68ec9b3ba0fa` |
| Portable ZIP | `target/x86_64-pc-windows-msvc/release/bundle/portable/Rew2DSP_2.0.0_portable.zip` | `c451769ff1eedd3068038ddbefa5e68eb697291d01dbbe101423dde1fccc3cc5` |
| Plain executable | `target/x86_64-pc-windows-msvc/release/rew2dsp.exe` | `56e1ff39680a2c3665fbec9160d1807e8902d38e039a75c4aa5434dd1f7ca30b` |

The NSIS installer installs to `%LOCALAPPDATA%\Rew2DSP` and does not require
administrator rights for installation. The app still requests elevation at
startup for input into elevated DSP editors.

## Verified

- Keyboard write: 10 bands + padding to 31.
- Real NDS4831A mouse write: 10 bands, Freq/Gain exact, NDS quantises Q.
- 3-channel wizard (FL/FR/Sub): DONE 100 %.
- DPI 100 / 125 / 150 %: active write and wizard PASS.
- NSIS install, portable ZIP, clean-config start (6 default profiles).
- Python-vs-Rust visual comparison at 1180×860 and 150 % DPI.
- `cargo test --workspace`: 9 app + 44 core + 7 golden tests.
- `npm run build` and `npm run check:i18n`: 151 EN/CS keys, 106 used.

## Config and DSP safety

- Config path: `~/.config/nakamichi_dsp/config.json` (same as Python).
- `config.json.python-backup` is created before the first write.
- The real NDS4831A was restored after testing; the VM config was restored
  byte-identical to the Python backup (`3B507FC7…986E2B`, max_filters 31).

## Known limitations

- `mobile`/Linux automation is a mock; real input is Windows-only.
- Beep output was not acoustically verified in the VM.
- Windows CI is not configured; Quality gates are run locally.
- Automated UI test harness (U2-08) is still open.
