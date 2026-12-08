# Rew2DSP Rust — Progress

| | |
|---|---|
| **Aktualizováno** | 2026-12-07 |
| **Aktuální fáze** | 2–5 (UI shell + Windows ověření) |
| **Tasky** | 18 / 51 ✅ · 7 🟨 · 18 🧪 · 8 ⬜ |
| **Parita** | 29 / 77 ✅ · 37 🧪 · 8 🟨 · 3 ⬜ |
| **Baseline** | Python `005071d` |
| **GUI rozhodnutí** | Tauri 2 + React/TS (ADR-001) |

Legenda: ✅ hotovo + test · 🧪 implementováno, čeká Windows/vizuální ověření ·
🟨 částečné · ⬜ nezačato.

## Aktuální focus

- [ ] Vyřešit/obejít mouse click injection ve VM (fyzický Windows nebo SPICE input).
- [ ] Ověřit mouse mód na simulátoru; potom wizard a DPI 100/125/150 %.
- [ ] Vizuální kontrola React UI proti Python screenshotům a installer.

## Další 3 kroky

1. Ověřit mouse klikání na fyzickém Windows nebo přes SPICE (VM `mouse_event`
   nezmění fokus, i když `SetCursorPos` funguje).
2. Projít wizard, DPI matrix, clean-machine build a installer.
3. Doplnit zbývající překlady a vizuální screenshoty.

## Blokery / rozhodnutí

| # | Věc | Stav |
|---|---|---|
| 1 | Windows VM `win11-2` | vypnutá; připravit SSH/port forward a toolchain |
| 2 | Windows build `windows` crate | kód napsán, needitován na Windows |
| 3 | Vizuální parita | UI běží na Linuxu, screenshoty je třeba porovnat |
| 4 | Všech 159 překladů | zatím implementovány stringy používané UI; doplnit audit |

## Milníky

| Gate | Stav | Důkaz |
|---|---|---|
| G0 Bootstrap | ✅ | workspace, toolchain, fixtures, tracking |
| G1 Core parita | ✅/🟨 | 43 unit + 7 golden testů zelené; i18n částečné |
| G2 UI shell | 🟨 | React shell běží v Tauri na Linuxu; bez UI testů |
| G3 Import & analysis | 🟨 | implementováno; vizuální test chybí |
| G4 Write UI | 🟨 | implementováno; mock run netestován |
| G5 Automation E2E | ⬜ | Windows VM test chybí |
| G6 Release | ⬜ | packaging/logging chybí |

## Task check-list

### Fáze 0 — Bootstrap

- [x] **P0-01** Baseline freeze a inventura (Python commit zaznamenán, beze změn)
- [ ] **P0-02** Toolchain + Windows VM + CI skeleton (Rust ✅, VM/CI 🟨)
- [x] **P0-03** Workspace `core` + Tauri app, licence, gitignore, toolchain
- [x] **P0-04** Tracking dokumenty + AGENTS.md
- [x] **P0-05** `tools/gen_golden.py` + fixture korpus
- [x] **P0-06** GUI spike → Tauri vybráno, shell běží

### Fáze 1 — Core parita

- [x] **C1-01** Doménový model a serde schema
- [x] **C1-02** REW parser + golden testy
- [x] **C1-03** Formátování + keyboard sequence
- [x] **C1-04** EQ response curve
- [x] **C1-05** Mouse grid
- [x] **C1-06** Tagy a bulk matching
- [x] **C1-07** Config load/save/migrace/záloha
- [ ] **C1-08** i18n katalogy EN/CS (částečné; audit 159 stringů)
- [x] **C1-09** Golden hardening + clippy + core docs

### Fáze 2 — UI foundation

- [ ] **U2-01** Material 3 theme tokeny, dark/light (implementováno, netestováno)
- [ ] **U2-02** Fonty, SVG ikony, assety (implementováno)
- [ ] **U2-03** Widget kit A (button/card/chip/field)
- [ ] **U2-04** Widget kit B (select/switch/tabs/table/progress/banner/stepper/dialog/snackbar)
- [ ] **U2-05** App shell, taby, channel bar, footer
- [ ] **U2-06** Dialogy a file pickery
- [ ] **U2-07** Stav, config persistence, geometrie okna
- [ ] **U2-08** UI test harness (chybí)

### Fáze 3 — Import & analysis

- [ ] **U3-01** File card, browse, drag & drop
- [ ] **U3-02** Bulk import + souhrn
- [ ] **U3-03** EQ chart
- [ ] **U3-04** Tabulka a statistiky
- [ ] **U3-05** Integrace kanálů
- [ ] **U3-06** Vizuální parita proti Pythonu (chybí)

### Fáze 4 — Write view

- [ ] **U4-01** DSP parametry
- [ ] **U4-02** Metoda zápisu
- [ ] **U4-03** Run card + footer
- [ ] **U4-04** Kalibrační UI
- [ ] **U4-05** Wizard a varování
- [ ] **U4-06** Stavové testy a vizuální parita (chybí)

### Fáze 5 — Automatizace

- [x] **A5-01** WritePlan builder + unit testy
- [x] **A5-02** InputBackend + mock backend
- [ ] **A5-03** Windows backend (type-check ✅, keyboard E2E ✅, mouse click E2E blocked VM inputem)
- [x] **A5-04** Worker, eventy, cancellation
- [x] **A5-05** Kalibrační flow
- [ ] **A5-06** Mouse write executor (E2E blocked VM inputem)
- [x] **A5-07** Keyboard write executor
- [ ] **A5-08** Failsafe, beep, UAC (failsafe/UAC ✅, beep netestován)
- [ ] **A5-09** DSP simulátor + Windows E2E (keyboard ✅, mouse blocked)
- [ ] **A5-10** DPI, timing, hardening (chybí)

### Fáze 6 — Packaging

- [ ] **R6-01** Release build, ikona, manifest, metadata (ikony ✅, build chybí)
- [ ] **R6-02** Logging a diagnostika (chybí)
- [ ] **R6-03** Portable ZIP + installer (chybí)
- [ ] **R6-04** Clean-machine + migrace (core migrace ✅, clean VM chybí)
- [ ] **R6-05** Dokumentace EN/CS (základ ✅, doplnit)
- [ ] **R6-06** Release candidate 2.0.0 (chybí)

## Poslední verifikace

| Datum | Příkaz / scénář | Výsledek |
|---|---|---|
| 2026-12-07 | `cargo test -p rew2dsp-core` | ✅ 43 unit + 7 golden |
| 2026-12-07 | `cargo test -p rew2dsp` | ✅ 8 Tauri state testů |
| 2026-12-07 | `cargo clippy --workspace --all-targets -- -D warnings` | ✅ |
| 2026-12-07 | `cargo fmt --all -- --check` | ✅ |
| 2026-12-07 | `cargo clippy -p rew2dsp --target x86_64-pc-windows-msvc` | ✅ (type-check) |
| 2026-12-07 | `npm run tauri build -- --debug --no-bundle` | ✅ embedded frontend + binary |
| 2026-12-08 | Windows 11 VM: keyboard write to simulator | ✅ 10 bands + padding, evidence |
| 2026-12-08 | Windows 11 VM: calibration + failsafe + UAC | ✅ |
| 2026-12-08 | Windows 11 VM: mouse write | ⛔ blocked by VM click injection |
| 2026-12-07 | `npm run build` | ✅ TypeScript + Vite |
| 2026-12-07 | `cargo check -p rew2dsp` (Linux) | ✅ |
| 2026-12-07 | `npm run tauri dev` (Linux) | ✅ okno spuštěno, bez pádu |
| — | Windows build / E2E | ⬜ |

## Poznámky k prostředí

- Rust je nainstalovaný v `~/.cargo` (stable 1.100.1).
- Pro Linux build Tauri jsou potřeba WebKitGTK devel soubory; v tomto prostředí
  byly bez roota extrahované do `/tmp/opencode/tauri-prefix` a `PKG_CONFIG_PATH`
  ukazuje na něj. Na Windows tento problém není.
- Aplikace při startu **nemění** existující Python config; pouze vytvoří
  `config.json.python-backup`. Zápis proběhne až při uživatelské akci.

## Odkazy

- [Plán](docs/porting/PLAN.md)
- [Parita](docs/porting/PARITY.md)
- [Rozhodnutí](docs/porting/DECISIONS.md)
- [Journal](docs/porting/JOURNAL.md)
- [AGENTS.md](AGENTS.md)
