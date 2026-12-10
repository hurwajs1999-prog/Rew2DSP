# Rew2DSP Rust — Progress

| | |
|---|---|
| **Aktualizováno** | 2026-12-09 |
| **Aktuální fáze** | 6 — Release 2.0.0 (Windows E2E + installer ✅) |
| **Tasky** | 50 / 52 ✅ · 2 🟨 · 0 🧪 · 0 ⬜ |
| **Parita** | 79 / 81 ✅ · 0 🧪 · 2 🟨 · 0 ⬜ |
| **Baseline** | Python `005071d` |
| **GUI rozhodnutí** | Tauri 2 + React/TS (ADR-001) |
| **Windows build** | `x86_64-pc-windows-msvc` release; NSIS 2.0.0 + portable; real NDS test 2026-12-09 |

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

## Co se změnilo 2026-12-09

- **Reálný NDS4831A test PASS (mouse mode):** Windows OpenCode session spustila
  Rew2DSP elevovaně, UIAutomation vyvolala „Write active profile“ a zápis do
  NDS proběhl. Bandy 1–10 mají přesné Freq/Gain; NDS mírně kvantizuje Q.
  Důkazy: `docs/porting/evidence/2026-12-09/nds-mouse/`.
- **Mouse blocker vyřešen obchvatem:** aplikace musí být spuštěná ručně
  elevovaně; UIAutomation umí vyvolat tlačítko a přepnout fokus do NDS.
- **NDS obnoveno:** bandy 1–10 vráceny na původní hodnoty z `nds-before.png`;
  app DONE 100 %. Config obnoven byte-identical z `config.json.python-backup`
  (SHA-256 `3B507FC7…986E2B`). Důkazy:
  `docs/porting/evidence/2026-12-09/nds-restore/`.
- **Wizard test (simulátor):** první pokus narušily foreground/focus problémy
  a Windows update notifikace; finální test později prošel se 3 kanály
  (FL/FR/Sub) a statusem HOTOVO 100 %. Žádný zápis do NDS při wizard testu.
- **Logging:** přidán rotující uživatelský log
  `~/.config/rew2dsp/logs/rew2dsp.log` (5 MB, záloha `.1`), panic hook,
  logování startu/configu/zápisu/kalibrace a odkaz „Otevřít log“ v patičce.
- **i18n audit:** 159 stringů z Pythonu zmapováno na 151 klíčů; 132 přímých
  shod, 27 dokumentovaných náhrad. Automatická kontrola `npm run check:i18n`.
  Detail: `docs/porting/I18N-AUDIT.md`.
- **Wizard E2E PASS (150 %):** 3 profily (FL 10, FR 10, Sub 1) zapsány
  v pořadí; historie simulátoru obsahuje přesné FL i FR hodnoty, finální
  stav Sub + padding, status HOTOVO 100 %. Důkazy:
  `docs/porting/evidence/2026-12-09/wizard/`.
- **DPI matrix PASS:** 100 %, 125 % a 150 %; aktivní zápis FL 10 bandů přesně
  na 100/125 %, wizard na 150 %. Důkazy:
  `docs/porting/evidence/2026-12-09/dpi/`.
- **Installer/portable PASS:** NSIS 2.0.0 per-user install, instalovaná i
  portable verze se spustily s původním configem; clean-config start má
  6 výchozích profilů. Důkazy: `docs/porting/evidence/2026-12-09/packaging/`.
- **Visual parity:** Python reference vyrenderovaná offscreen (1180×860) a
  Rust UI na 100/125/150 %; informační hierarchie a labely odpovídají.
  Důkazy: `docs/porting/evidence/2026-12-09/visual/`.
- **Window geometry fix:** geometrie se ukládá v logických pixelech + `scale`;
  při změně DPI se okno už nezmenšuje.
- **Pořadí a automatické přepínání kanálů (A5-11):** horní lišta má dialog
  „Pořadí zápisu“ (šipky, čísla, filtrů) a pole „Kanály“; wizard zapisuje jen
  zvolený počet v daném pořadí. Volitelné automatické přepínání kliká na
  zkalibrované přepínače kanálů v DSP před každým kanálem. VM E2E: 2 kanály
  FL → FR, automatické kliknutí CH1/CH2, finální FR hodnoty, HOTOVO 100 %.
  Důkazy: `docs/porting/evidence/2026-12-09/auto-switch/`.
- **UI harness:** přidán Vitest + Testing Library + jsdom; 20 testů pro
  dialogy kanálů, pořadí/limit, overflow, wizard, kalibraci, Stop, import,
  drag & drop, přepnutí jazyka, chybové stavy a Chart tooltip. Spuštění:
  `npm run test:ui`.
- **Uživatelský manuál:** `docs/manual/cs.md` a `docs/manual/en.md`; pokrývá
  instalaci, kanály/pořadí, import, parametry, kalibrace, wizard, automatické
  přepínání, logy, config, zkratky, řešení problémů a odinstalaci.
- **Config cesta:** nová `~/.config/rew2dsp/config.json`; existující config
  z původní Python složky se při startu jednorázově zkopíruje, legacy složka
  zůstává beze změny (migrace + testy).
- **Nové logo:** zaoblená ikona s obrysem DSP čipu a piny; uvnitř je gradientní
  frequency-response křivka. Vytvořeno ve VectorCraft 0.25.3. Zdroj:
  `docs/brand/Rew2DSP_logo.vectorcraft`, build recipe
  `docs/brand/build-logo.json`; SVG/PNG v `src/assets`, ikony v
  `src-tauri/icons`.
- **Licence:** rewrite (kód, assety, dokumentace) je MIT; původní Python
  aplikace, historie a `v1.0-legacy` zůstávají GPL-3.0-or-later. Změna není
  retroaktivní; zdůvodnění v ADR-009.
- **Scrollbary:** pruh kanálů má stejný 8px scrollbar jako stránka
  (transparentní track, `--outline-variant` thumb, hover `--outline`); bílý
  nativní scrollbar způsoboval `scrollbar-width: thin` v `.channel-scroll`.

## Aktuální focus

- [x] Ověřit wizard přes více kanálů a DPI 100/125/150 %.
- [x] Clean-machine build, installer a vizuální kontrola UI.
- [x] Dokončit wizard (simulátor) a DPI 100/125/150 %.
- [x] UI harness (Vitest + Testing Library, 20 testů).
- [x] Uživatelský manuál CS/EN.
- [ ] Volitelně fyzický Windows smoke test, CI a signing.
- [x] Pořadí kanálů, limit a automatické přepínání (A5-11).

## Další 3 kroky

1. Fyzický Windows smoke test (installer + jeden zápis do simulátoru/NDS).
2. Volitelně Windows CI a code signing.
3. Ověřit beep na fyzickém Windows.

## Blokery / rozhodnutí

| # | Věc | Stav |
|---|---|---|
| 1 | Mouse/real NDS ověření | ✅ mouse mode PASS (elevated + UIA) |
| 2 | Reálné NDS hodnoty | ✅ obnoveny; config byte-identical |
| 3 | Wizard/DPI testy | ✅ wizard 3 kanály + DPI 100/125/150 |
| 4 | Všech 159 překladů | ✅ audit + `check:i18n`; 27 náhrad dokumentováno |
| 5 | Windows CI | lokální build funguje; CI volitelné/není |
| 6 | Auto channel switch | ✅ mouse mode; keyboard ručně; po změně DPI/okna rekalibrovat |

## Milníky

| Gate | Stav | Důkaz |
|---|---|---|
| G0 Bootstrap | ✅ | workspace, toolchain, fixtures, tracking |
| G1 Core parita | ✅ | 48 core + 7 golden testů; i18n audit hotový |
| G2 UI shell | ✅ | React shell v Tauri; visual 100/125/150 %; UI harness 20 testů |
| G3 Import & analysis | ✅ | import/chart/table + vizuální parita |
| G4 Write UI | ✅ | keyboard + mouse + wizard + DPI + auto switch E2E |
| G5 Automation E2E | ✅ | keyboard, real NDS mouse, wizard, DPI, failsafe, restore |
| G6 Release | ✅ | 2.0.0 NSIS + portable + čistý config; CI volitelné |

## Task check-list

### Fáze 0 — Bootstrap

- [x] **P0-01** Baseline freeze a inventura (Python commit zaznamenán, beze změn)
- [ ] **P0-02** Toolchain + Windows VM + CI skeleton (Rust ✅, Windows VM ✅, CI volitelné/chybí)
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
- [x] **C1-08** i18n katalogy EN/CS (audit 159 stringů, `check:i18n`)
- [x] **C1-09** Golden hardening + clippy + core docs

### Fáze 2 — UI foundation

- [x] **U2-01** Material 3 theme tokeny, dark/light (visual 100/125/150 % ✅)
- [x] **U2-02** Fonty, SVG ikony, assety (nové logo + visual parity ✅)
- [x] **U2-03** Widget kit A (button/card/chip/field; visual/E2E ✅)
- [x] **U2-04** Widget kit B (select/switch/tabs/table/progress/banner/stepper/dialog/snackbar; visual/E2E ✅)
- [x] **U2-05** App shell, taby, channel bar, footer (visual/E2E ✅)
- [x] **U2-06** Dialogy a file pickery (order/channel/delete/wizard dialogy ✅)
- [x] **U2-07** Stav, config persistence, geometrie okna (logické px + scale ✅)
- [x] **U2-08** UI test harness (Vitest + Testing Library, 20 testů)

### Fáze 3 — Import & analysis

- [x] **U3-01** File card, browse, drag & drop (implementováno; vizuální test ✅)
- [x] **U3-02** Bulk import + souhrn (core matching + UI; E2E ✅)
- [x] **U3-03** EQ chart (vizuální parita ✅)
- [x] **U3-04** Tabulka a statistiky (vizuální parita ✅)
- [x] **U3-05** Integrace kanálů (channel bar + bulk matching ✅)
- [x] **U3-06** Vizuální parita proti Pythonu (✅)

### Fáze 4 — Write view

- [x] **U4-01** DSP parametry (implementováno; E2E ✅)
- [x] **U4-02** Metoda zápisu (mouse/keyboard E2E ✅)
- [x] **U4-03** Run card + footer (progress/status E2E ✅)
- [x] **U4-04** Kalibrační UI (grid + channel switch calibration ✅)
- [x] **U4-05** Wizard a varování (wizard 3 kanály E2E ✅)
- [x] **U4-06** Stavové testy a vizuální parita (visual + E2E ✅)

### Fáze 5 — Automatizace

- [x] **A5-01** WritePlan builder + unit testy
- [x] **A5-02** InputBackend + mock backend
- [x] **A5-03** Windows backend (type-check ✅, keyboard + real NDS mouse E2E ✅)
- [x] **A5-04** Worker, eventy, cancellation (Windows keyboard E2E ✅)
- [x] **A5-05** Kalibrační flow (Windows 4 points ✅)
- [x] **A5-06** Mouse write executor (real NDS E2E ✅)
- [x] **A5-07** Keyboard write executor (Windows E2E ✅)
- [ ] **A5-08** Failsafe, beep, UAC (failsafe/UAC ✅, beep akusticky netestován)
- [x] **A5-09** DSP simulátor + Windows E2E (keyboard, real NDS mouse, wizard, DPI ✅)
- [x] **A5-10** DPI, timing, hardening (100/125/150 % ✅)
- [x] **A5-11** Pořadí kanálů, limit a automatické přepínání (✅ VM E2E)

### Fáze 6 — Packaging

- [x] **R6-01** Release build, ikona, manifest, metadata (exe + NSIS 2.0.0 ✅)
- [x] **R6-02** Logging a diagnostika (worker.log ✅, rotující user log ✅)
- [x] **R6-03** Portable ZIP + installer (NSIS + portable testováno ✅)
- [x] **R6-04** Clean-machine + migrace (clean config + instalace ✅)
- [x] **R6-05** Dokumentace EN/CS (manuál CS/EN ✅)
- [x] **R6-06** Release 2.0.0 (NSIS + portable + hashe ✅)

## Poslední verifikace

Historické řádky z 2026-12-07/08 jsou ponechané pro kontext; aktuální stav je v řádcích 2026-12-09.

| Datum | Příkaz / scénář | Výsledek |
|---|---|---|
| 2026-12-08 | `cargo test --workspace` | ✅ 44 core + 7 golden + 8 app |
| 2026-12-08 | `cargo clippy --workspace --all-targets -- -D warnings` | ✅ Linux |
| 2026-12-08 | `cargo clippy -p rew2dsp --target x86_64-pc-windows-msvc --all-targets -- -D warnings` | ✅ Windows target |
| 2026-12-08 | `cargo fmt --all -- --check` | ✅ |
| 2026-12-08 | `npm run build` | ✅ TypeScript + Vite |
| 2026-12-09 | `cargo test --workspace` | ✅ 11 app + 48 core + 7 golden |
| 2026-12-09 | `cargo clippy --workspace --all-targets -- -D warnings` | ✅ Linux |
| 2026-12-09 | `cargo fmt --all -- --check` | ✅ |
| 2026-12-09 | `npm run build` + `npm run check:i18n` | ✅ 172 EN/CS, 124 used |
| 2026-12-09 | `npm run test:ui` | ✅ 18 App + 2 Chart testů |
| 2026-12-09 | Manuál CS/EN `docs/manual/` | ✅ recenze obsahu |
| 2026-12-09 | Windows VM: wizard 3 kanály (FL/FR/Sub) | ✅ HOTOVO 100 %, přesné FL/FR hodnoty |
| 2026-12-09 | Windows VM: DPI 100/125/150 % | ✅ aktivní zápis/wizard přesně |
| 2026-12-09 | Windows VM: NSIS installer + portable ZIP | ✅ instalace, spuštění, clean config |
| 2026-12-09 | Windows VM: vizuální parita vs Python | ✅ screenshoty, bez chybějících kontrol |
| 2026-12-09 | Windows VM: auto channel switch 2 kanály | ✅ CH1→CH2, finální FR, DONE 100 % |
| 2026-12-09 | Finální NSIS installer + portable ZIP | ✅ 2.0.0, hashe v RELEASE-2.0.0.md |
| 2026-12-09 | Windows VM: migrace configu | ✅ nová cesta `rew2dsp`, legacy beze změny |
| 2026-12-08 | `cargo xwin build` / `tauri build --runner cargo-xwin --target …` | ✅ Windows exe |
| 2026-12-08 | Windows 11 VM: start + config + UAC | ✅ |
| 2026-12-08 | Windows 11 VM: calibration 4 points | ✅ |
| 2026-12-08 | Windows 11 VM: keyboard write 10 bands + padding | ✅ exact values, evidence |
| 2026-12-08 | Windows 11 VM: failsafe | ✅ interrupted |
| 2026-12-08 | Windows 11 VM: mouse write (simulátor) | ⛔ blocked tehdejším spuštěním |
| 2026-12-09 | Windows 11 VM: **real NDS4831A mouse write** | ✅ DONE 100 %, Freq/Gain přesně, Q kvantizuje NDS |
| 2026-12-09 | Windows 11 VM: UIA invoke + fokus NDS | ✅ |
| 2026-12-09 | Windows 11 VM: obnova NDS bandů 1–10 | ✅ původní hodnoty, DONE 100 % |
| 2026-12-09 | Windows 11 VM: obnova configu | ✅ SHA-256 identical s python-backup |
| 2026-12-07 | `npm run tauri dev` (Linux) | ✅ okno spuštěno, bez pádu |

## Release 2.0.0 — artefakty

| Artefakt | Cesta | SHA-256 |
|---|---|---|
| NSIS installer (per-user) | `target/x86_64-pc-windows-msvc/release/bundle/nsis/Rew2DSP_2.0.0_x64-setup.exe` | `86297f465e205f9235310a361378f5a0c747a41d4056db25f8fe08d4d7480a9d` |
| Portable ZIP | `target/x86_64-pc-windows-msvc/release/bundle/portable/Rew2DSP_2.0.0_portable.zip` | `efb3048e45ca0666a9a9918d74a0de75c3f24ecd73b779ee7655faf0b0ce37e2` |
| Plain EXE | `target/x86_64-pc-windows-msvc/release/rew2dsp.exe` | `348dd68cf71df8b01dd0d7a4c8e83903631c3f291d489a7ec5f4b20b5f5f5349` |

Instalovaná verze: `%LOCALAPPDATA%\Rew2DSP\rew2dsp.exe`, FileVersion 2.0.0.
Podrobnosti: [`docs/porting/RELEASE-2.0.0.md`](docs/porting/RELEASE-2.0.0.md).

## Co ještě zbývá dodělat

| # | Oblast | Stav | Poznámka |
|---|---|---|---|
| 1 | **P0-02 Windows CI** | 🟨 volitelné | Lokální build/testy fungují; projekt záměrně nemá GitHub remote, takže CI by musel být lokální skript nebo jiný runner. |
| 2 | **A5-08 beep** | 🟨 | Failsafe a UAC ověřeny; zvukový beep nebyl ve VM akusticky ověřen. |
| 3 | **Code signing** | ⬜ volitelné | Installer je unsigned; pro distribuci mimo tento PC doplnit certifikát a `sign_command`. |
| 4 | **WebView2 offline installer** | ⬜ volitelné | NSIS aktuálně používá download bootstrapper; pro PC bez internetu zvážit offline installer. |
| 5 | **Fyzický Windows** | ⬜ volitelné | Vše ověřeno ve Windows 11 VM; závěrečný smoke test na fyzickém PC je doporučený, ne blokující. |
| 6 | **Parita 2 🟨** | 🟨 | Beep (CAL-02/AUT-06); viz `PARITY.md`. |

**Doporučené pořadí:** 1) fyzický Windows smoke test, 2) volitelně CI a code signing.

## Poznámky k prostředí

- Windows VM je `boxes-unknown` (QEMU/Boxes, Windows 11 26200), SSH přes
  `127.0.0.1:2222` (hostfwd) a klíč `~/.ssh/rew2dsp_vm`; služba `sshd` je
  nastavená na AUTO_START. Původní název `win11-2` v poznámkách už neplatí.
- DPI 150 % je obnoveno; config je byte-identical s `config.json.python-backup`
  (SHA-256 `3B507FC7…986E2B`, max_filters 31).
- Windows exe: `target/x86_64-pc-windows-msvc/release/rew2dsp.exe`; v VM byl
  testován jako `C:\Users\Kuba\Desktop\rew2dsp-2.0.0.exe` a nainstalovaný
  v `C:\Users\Kuba\AppData\Local\Rew2DSP\rew2dsp.exe`.
- Rust je nainstalovaný v `~/.cargo` (stable 1.100.1).
- Pro Linux build Tauri jsou potřeba WebKitGTK devel soubory; v tomto prostředí
  byly bez roota extrahované do `/tmp/opencode/tauri-prefix` a `PKG_CONFIG_PATH`
  ukazuje na něj.
- Aplikace používá nový config `~/.config/rew2dsp/config.json`; při startu
  jednorázově migruje legacy config z původní Python složky. Legacy složku
  nemění a před prvním zápisem vytváří `config.json.python-backup`.
- Reálný NDS4831A byl testem přepsán a následně **obnoven** na původní hodnoty; config je obnoven z `python-backup` (hash identical).

## Odkazy

- [Plán](docs/porting/PLAN.md)
- [Parita](docs/porting/PARITY.md)
- [Rozhodnutí](docs/porting/DECISIONS.md)
- [Journal](docs/porting/JOURNAL.md)
- [Windows E2E](docs/porting/WINDOWS-E2E.md)
- [Release 2.0.0](docs/porting/RELEASE-2.0.0.md)
- [Logo a brand](docs/brand/README.md)
- [Logo evidence](docs/porting/evidence/2026-12-09/logo/)
- [Evidence 2026-12-09](docs/porting/evidence/2026-12-09/)
- [i18n audit](docs/porting/I18N-AUDIT.md)
- [Evidence](docs/porting/evidence/2026-12-08/)
- [AGENTS.md](AGENTS.md)
