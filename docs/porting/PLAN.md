# Rew2DSP Rust/Tauri — plán portu

Tento dokument je zkrácený, aktuální plán. Detailní stav je v
[`../../PROGRESS.md`](../../PROGRESS.md), acceptance body v
[`PARITY.md`](PARITY.md), rozhodnutí v [`DECISIONS.md`](DECISIONS.md).

## Cíl

Funkčně rovnocenná náhrada Python/PyQt6 aplikace:

- Tauri 2 + React/TypeScript UI s Material 3 vzhledem.
- Rust backend a čistá doménová logika bez GUI/OS závislostí.
- Windows-first; automatizace myši/klávesnice přes Win32 `SendInput`.
- Zachované `config.json` schéma i cesta.
- Bezpečná vylepšení: explicitní Stop, atomický zápis configu, záloha
  Python configu, logování (později).
- Žádný GitHub remote, původní projekt se needituje.

## Architektura

```text
src/                     React UI (Material 3, chart, dialogy)
src-tauri/src/           Tauri commands, AppState, automation
crates/rew2dsp-core/     Pure Rust domain logic + golden tests
tools/gen_golden.py      Oracle fixtures z Python baseline
docs/porting/            Plan, decisions, parity, journal
```

Tok dat:

```text
REW .txt ──Rust parser──▶ ChannelProfile.filters ──▶ config.json
                                      │
                                      ├──▶ EQ curve / stats ──▶ React
                                      └──▶ WritePlan ──▶ worker ──▶ SendInput
```

## Fáze

| Fáze | Obsah | Stav |
|---|---|---|
| 0 | Bootstrap, toolchain, workspace, fixtures, tracking | 🟨 |
| 1 | Core parita: model, parser, curve, grid, sequence, matching, config | ✅/🟨 |
| 2 | UI foundation: theme, widgety, shell, dialogy, persistence | 🟨 |
| 3 | Import & analysis: files, bulk, chart, table | 🟨 |
| 4 | Write view: parametry, metoda, run, kalibrace | 🟨 |
| 5 | Automatizace: plán, worker, Windows backend, E2E | 🟨 |
| 6 | Packaging, logging, installer, release | ⬜ |

## Co je hotové

- Rust core s golden paritou pro parser, křivku, mouse grid, keyboard sequence,
  matching, tagy a normalizaci.
- Config load/save/migrace včetně zálohy a legacy hodnot.
- Tauri commands a stav pro kanály, soubory, settings, kalibraci a zápis.
- React UI: app bar, taby, channel bar, import/analysis, write view, kalibrační
  stepper, dialogy, status footer, dark/light, EN/CS.
- Automation plán (pure) a worker s mock backendem; Windows `SendInput`
  backend napsaný, čeká na build/E2E ve Windows VM.

## Co zbývá

1. Ověřit build a běh na Windows 10/11 (MSVC, WebView2).
2. Windows E2E: myš, klávesnice, wizard, DPI, elevated target, failsafe.
3. Doplnit všechny překladové stringy a vizuální paritu.
4. UI testy / screenshoty, logging, installer, clean-machine migrace.
5. Uzavřít všechny body v [`PARITY.md`](PARITY.md).

## Testovací příkazy

```bash
cargo test -p rew2dsp-core       # core + golden fixtures
npm run build                    # TypeScript + Vite
cargo check -p rew2dsp           # Tauri app (Linux prerequisites)
npm run tauri dev                # desktop app
npm run tauri build              # Windows bundles
```

## Zásady

- Core nesmí importovat Tauri, `windows`, soubory ani UI.
- Hodnoty filtrů zůstávají stringy; float jen pro křivku/statistiky.
- Logika nikdy neporovnává přeložený text; používají se kanonické kódy.
- Každý task má ID, test a záznam v `PROGRESS.md`/`JOURNAL.md`.
- Před změnou chování aktualizovat `PARITY.md`.
