# Rew2DSP Rust — Progress

| | |
|---|---|
| **Aktualizováno** | 2026-12-08 |
| **Aktuální fáze** | 5 — Windows E2E (keyboard ✅, mouse blocked) |
| **Tasky** | 18 / 51 ✅ · 7 🟨 · 18 🧪 · 8 ⬜ |
| **Parita** | 29 / 77 ✅ · 37 🧪 · 8 🟨 · 3 ⬜ |
| **Baseline** | Python `005071d` |
| **GUI rozhodnutí** | Tauri 2 + React/TS (ADR-001) |
| **Windows build** | `x86_64-pc-windows-msvc` release, hash `0c6ae50b…` (E2E build) |

Legenda: ✅ hotovo + test · 🧪 implementováno, čeká Windows/vizuální ověření ·
🟨 částečné · ⬜ nezačato.

## Co se změnilo 2026-12-08

- **Windows build:** cross-build přes `cargo xwin` + Tauri CLI prošel; aplikace
  se spustila ve Windows 11 VM (`boxes-unknown`) s WebView2 a původním Python
  configem.
- **Keyboard E2E PASS:** zápis aktivního profilu do simulátoru zapsal 10 bandů
  přesně podle `Subaru_FL_EQ.txt` a bandy 11–31 doplnil `20 / 1 / 0`.
  Důkazy: `docs/porting/evidence/2026-12-08/`.
- **Kritická oprava vstupu:** `KEYEVENTF_UNICODE` je v Chromiu/WebView2 v některých
  textových polích ignorován. Typování teď používá `VkKeyScanW` + virtuální
  klávesy (podle aktuálního layoutu) s Unicode fallbackem.
- **Mouse mode:** přidán absolutní pointer sync před klik
  (`MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE`). Ve VM se však injected klikání
  chová se zpožděním a fokus zůstává na předchozím poli; stejně selhal nezávislý
  PowerShell click test. Pravděpodobně limit QEMU/Boxes inputu, ne grid logiky.
- **Simulátory:** HTML 31/10band simulátor s live JSON panelem a nativní WinForms
  simulátor s logem fokusu (`tools/dsp_sim/`).
- **Config robustnost:** přijímá UTF-8 BOM; záloha `config.json.python-backup`.
- **Zkratky:** `Ctrl+Enter` zápis aktivního, `Ctrl+Shift+Enter` wizard,
  `Ctrl+Shift+C` kalibrace, `Esc` stop.
- **Úklid:** původní config byl po testech obnoven (`keyboard`, 31 filtrů,
  4 kalibrační body); reálný Nakamichi DSP nebyl zapsán, testovalo se pouze do
  simulátoru.

## Aktuální focus

- [ ] Vyřešit/obejít mouse click injection ve VM (fyzický Windows nebo SPICE).
- [ ] Ověřit mouse mód na simulátoru; potom wizard a DPI 100/125/150 %.
- [ ] Vizuální kontrola React UI proti Python screenshotům a installer.

## Další 3 kroky

1. Ověřit mouse klikání na fyzickém Windows nebo přes SPICE (VM injected click
   nezmění fokus dostatečně rychle, i když `SetCursorPos` funguje).
2. Projít wizard, DPI matrix, clean-machine build a installer.
3. Doplnit zbývající překlady (audit 159 stringů) a vizuální screenshoty.

## Blokery / rozhodnutí

| # | Věc | Stav |
|---|---|---|
| 1 | Mouse click injection ve VM `boxes-unknown` | otevřeno; fyzický Windows/SPICE |
| 2 | Reálné DSP | záměrně nezapisováno; test jen simulátor |
| 3 | Vizuální parita | UI běží na Linuxu i Windows; screenshoty chybí |
| 4 | Všech 159 překladů | zatím stringy používané UI; doplnit audit |
| 5 | Windows CI | lokální build funguje; CI zatím není |

## Milníky

| Gate | Stav | Důkaz |
|---|---|---|
| G0 Bootstrap | ✅ | workspace, toolchain, fixtures, tracking |
| G1 Core parita | ✅ | 44 unit + 7 golden testů zelené; i18n audit zbývá |
| G2 UI shell | 🟨 | React shell běží v Tauri na Linuxu i Windows; UI testy chybí |
| G3 Import & analysis | 🟨 | implementováno; vizuální test chybí |
| G4 Write UI | 🟨 | implementováno; keyboard E2E prošel |
| G5 Automation E2E | 🟨 | keyboard ✅, calibration/failsafe/UAC ✅, mouse blocked |
| G6 Release | ⬜ | packaging/logging/installer chybí |

## Task check-list

### Fáze 0 — Bootstrap

- [x] **P0-01** Baseline freeze a inventura (Python commit zaznamenán, beze změn)
- [ ] **P0-02** Toolchain + Windows VM + CI skeleton (Rust ✅, Windows VM ✅, CI ⬜)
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

- [ ] **U2-01** Material 3 theme tokeny, dark/light (implementováno; 🧪)
- [ ] **U2-02** Fonty, SVG ikony, assety (implementováno; 🧪)
- [ ] **U2-03** Widget kit A (button/card/chip/field; 🧪)
- [ ] **U2-04** Widget kit B (select/switch/tabs/table/progress/banner/stepper/dialog/snackbar; 🧪)
- [ ] **U2-05** App shell, taby, channel bar, footer (běží; 🧪)
- [ ] **U2-06** Dialogy a file pickery (implementováno; 🧪)
- [ ] **U2-07** Stav, config persistence, geometrie okna (implementováno; 🧪)
- [ ] **U2-08** UI test harness (chybí)

### Fáze 3 — Import & analysis

- [ ] **U3-01** File card, browse, drag & drop (implementováno; 🧪)
- [ ] **U3-02** Bulk import + souhrn (implementováno; 🧪)
- [ ] **U3-03** EQ chart (implementováno; 🧪)
- [ ] **U3-04** Tabulka a statistiky (implementováno; 🧪)
- [ ] **U3-05** Integrace kanálů (implementováno; 🧪)
- [ ] **U3-06** Vizuální parita proti Pythonu (chybí)

### Fáze 4 — Write view

- [ ] **U4-01** DSP parametry (implementováno; 🧪)
- [ ] **U4-02** Metoda zápisu (implementováno; 🧪)
- [ ] **U4-03** Run card + footer (implementováno; 🧪)
- [ ] **U4-04** Kalibrační UI (implementováno; Windows calibration ✅)
- [ ] **U4-05** Wizard a varování (implementováno; wizard E2E chybí)
- [ ] **U4-06** Stavové testy a vizuální parita (chybí)

### Fáze 5 — Automatizace

- [x] **A5-01** WritePlan builder + unit testy
- [x] **A5-02** InputBackend + mock backend
- [ ] **A5-03** Windows backend (type-check ✅, keyboard E2E ✅, mouse click blocked VM)
- [x] **A5-04** Worker, eventy, cancellation (Windows keyboard E2E ✅)
- [x] **A5-05** Kalibrační flow (Windows 4 points ✅)
- [ ] **A5-06** Mouse write executor (grid/plan ✅, E2E blocked VM)
- [x] **A5-07** Keyboard write executor (Windows E2E ✅)
- [ ] **A5-08** Failsafe, beep, UAC (failsafe/UAC ✅, beep netestován)
- [ ] **A5-09** DSP simulátor + Windows E2E (keyboard ✅, mouse blocked)
- [ ] **A5-10** DPI, timing, hardening (chybí)

### Fáze 6 — Packaging

- [ ] **R6-01** Release build, ikona, manifest, metadata (Windows exe ✅, installer chybí)
- [ ] **R6-02** Logging a diagnostika (worker.log ✅, user log chybí)
- [ ] **R6-03** Portable ZIP + installer (chybí)
- [ ] **R6-04** Clean-machine + migrace (core migrace ✅, clean VM chybí)
- [ ] **R6-05** Dokumentace EN/CS (základ ✅, doplnit)
- [ ] **R6-06** Release candidate 2.0.0 (chybí)

## Poslední verifikace

| Datum | Příkaz / scénář | Výsledek |
|---|---|---|
| 2026-12-08 | `cargo test --workspace` | ✅ 44 core + 7 golden + 8 app |
| 2026-12-08 | `cargo clippy --workspace --all-targets -- -D warnings` | ✅ Linux |
| 2026-12-08 | `cargo clippy -p rew2dsp --target x86_64-pc-windows-msvc --all-targets -- -D warnings` | ✅ Windows target |
| 2026-12-08 | `cargo fmt --all -- --check` | ✅ |
| 2026-12-08 | `npm run build` | ✅ TypeScript + Vite |
| 2026-12-08 | `cargo xwin build` / `tauri build --runner cargo-xwin --target …` | ✅ Windows exe |
| 2026-12-08 | Windows 11 VM: start + config + UAC | ✅ |
| 2026-12-08 | Windows 11 VM: calibration 4 points | ✅ |
| 2026-12-08 | Windows 11 VM: keyboard write 10 bands + padding | ✅ exact values, evidence |
| 2026-12-08 | Windows 11 VM: failsafe | ✅ interrupted |
| 2026-12-08 | Windows 11 VM: mouse write | ⛔ blocked by VM click injection |
| 2026-12-07 | `npm run tauri dev` (Linux) | ✅ okno spuštěno, bez pádu |

## Poznámky k prostředí

- Windows VM je `boxes-unknown` (QEMU/Boxes, Windows 11 26200), SSH přes
  `127.0.0.1:2222` (hostfwd) a klíč `~/.ssh/rew2dsp_vm`. Původní název
  `win11-2` v poznámkách už neplatí.
- Windows exe: `target/x86_64-pc-windows-msvc/release/rew2dsp.exe`; v VM na
  ploše `C:\Users\Kuba\Desktop\rew2dsp.exe`.
- Rust je nainstalovaný v `~/.cargo` (stable 1.100.1).
- Pro Linux build Tauri jsou potřeba WebKitGTK devel soubory; v tomto prostředí
  byly bez roota extrahované do `/tmp/opencode/tauri-prefix` a `PKG_CONFIG_PATH`
  ukazuje na něj.
- Aplikace při startu **nemění** existující Python config; pouze vytvoří
  `config.json.python-backup`. Původní config byl po E2E obnoven.
- Reálný Nakamichi DSP nebyl zapsán; testovalo se do simulátoru.

## Odkazy

- [Plán](docs/porting/PLAN.md)
- [Parita](docs/porting/PARITY.md)
- [Rozhodnutí](docs/porting/DECISIONS.md)
- [Journal](docs/porting/JOURNAL.md)
- [Windows E2E](docs/porting/WINDOWS-E2E.md)
- [Evidence](docs/porting/evidence/2026-12-08/)
- [AGENTS.md](AGENTS.md)
