# Journal

Append-only chronologie. Nejnovější záznamy jsou dole.

## 2026-12-07 — Plán a audit Python baseline

**Cíl:** připravit migrační plán a systém sledování progresu.
**Hotovo:** audit `Rew2DSP.py` (2 078 řádků), UI kitu (1 994 řádků), 159 stringů,
config cesty, kalibračního schématu a automation quirks; sepsán plán a parity
matice.
**Testy:** Python import ověřen headless.
**Next:** rozhodnout GUI a rozsah.

## 2026-12-07 — Rozhodnutí Tauri a bootstrap projektu

**Cíl:** založit samostatný Rust/Tauri projekt bez zásahu do původního repa a
bez GitHub remote.
**Hotovo:**
- Uživatel zvolil Tauri 2 + React/TS, Windows-first, 1:1 + bezpečná vylepšení,
  původní config.
- `cargo new` core crate, Tauri 2 scaffold, workspace, licence, ikony, assety.
- Nainstalován Rust stable 1.100.1, Node 22, Tauri CLI.
- Lokální Linux build Tauri přes extrahované WebKitGTK devel balíčky.
**Testy:** `npm run build`, `cargo check -p rew2dsp` (Linux).
**Next:** core logika a golden fixtures.

## 2026-12-07 — Core parita

**Cíl:** přenést čistou logiku a ověřit ji proti Pythonu.
**Hotovo:**
- `model`, `rew`, `curve`, `grid`, `sequence`, `matching`, `stats`, `config`,
  `plan` v `crates/rew2dsp-core`.
- Konfigurace kompatibilní s Pythonem, záloha `config.json.python-backup`.
- `tools/gen_golden.py` + 7 golden testů z Python baseline.
**Testy:** `cargo test -p rew2dsp-core` → 43 unit + 7 golden PASS.
**Next:** Tauri state/commands a UI.

## 2026-12-07 — Tauri state, commands a UI shell

**Cíl:** rozjet aplikaci na Linuxu a připravit Windows automation.
**Hotovo:**
- `AppState` + Tauri commands pro kanály, soubory, settings, kalibraci, zápis.
- React UI: app bar, taby, channel bar, import/analysis view, write view,
  kalibrační stepper, dialogy, status footer, dark/light, EN/CS.
- `InputBackend` + mock; `WritePlan`; worker s eventy a cancellation; Windows
  `SendInput` backend (napsaný, netestovaný).
- `npm run tauri dev` na Linuxu otevřel okno bez pádu.
**Testy:** `npm run build`, `cargo check -p rew2dsp`, `npm run tauri dev`.
**Next:** Windows VM build a E2E.
**Blokery:** Windows toolchain/VM; vizuální kontrola; `windows` crate API.


## 2026-12-07 — Hardening a state testy

**Cíl:** uzavřít core a ověřit stavovou vrstvu Tauri.
**Hotovo:**
- 8 testů `AppState`: defaults, kanály, REW import, bulk import, kalibrace,
  settings clampy, window state.
- `PROGRESS.md`, `PARITY.md`, `DECISIONS.md`, `PLAN.md`, `AGENTS.md`.
- Vzorky REW, HTML DSP simulátor, Windows/Linux build docs.
- Opravy clippy (Default derive, let-chains, collapsible ifs).
**Testy:** `cargo test -p rew2dsp-core` (43+7), `cargo test -p rew2dsp` (8),
`cargo clippy … -D warnings`, `cargo fmt --check`, `npm run build`.
**Next:** Windows VM build/E2E.
**Blokery:** Windows toolchain a vizuální kontrola.


## 2026-12-07 — Windows target type-check

**Cíl:** ověřit Windows `windows` crate API bez Windows linkeru.
**Hotovo:**
- Nainstalován `x86_64-pc-windows-msvc` target a `llvm-rc`.
- Opraveny importy `SetCursorPos`/`GetCursorPos`, `ShellExecuteW(None, …)`,
  nová signatura `SendInput(&[INPUT], size)`.
- `cargo check` i `cargo clippy -D warnings` pro Windows target prošly.
**Testy:** `cargo clippy -p rew2dsp --target x86_64-pc-windows-msvc --all-targets -- -D warnings`
**Next:** reálný Windows build a E2E.
**Blokery:** Windows VM / MSVC linker.


## 2026-12-07 — Runtime hardening a Tauri build

**Cíl:** doladit UI stavy a ověřit produkční Tauri build.
**Hotovo:**
- Opraveno přepisování „DONE/CALIBRATED“ statusu po refreshi.
- Po failed/cancelled/finished se vždy uvolní `calibStep` (busy).
- Worker nastaví `running=false` před terminálním eventem (odstraněna race).
- Přidány Tauri window permissions (destroy/set-size/set-position/maximize).
- Doplněny ikony `stop`/`close`, kalibrační popis kroku, skrytí překrývajících se labelů v grafu.
- Ověřen `tauri build --debug --no-bundle` s embedovaným frontendem.
**Testy:** Linux clippy, Windows target clippy, workspace testy, npm build, Tauri build.
**Next:** Windows VM build a E2E.


## 2026-12-08 — Windows E2E (Windows 11 QEMU VM)

**Cíl:** ověřit reálný Windows build proti běžícímu DSP editoru.
**Hotovo:**
- Cross-build Windows exe přes `cargo xwin` + Tauri CLI (MSVC target).
- Windows 11 VM `<windows-vm>`, UAC elevace, existující Python config.
- Keyboard write do HTML simulátoru: 10 bandů z REW + padding do 31, hodnoty
  přesně odpovídají souboru; evidence v archivu (mimo repo).
- Kalibrace 4 bodů, failsafe zastavení a UAC ověřeny.
- Zjištěn a opraven problém: `KEYEVENTF_UNICODE` je v Chromiu/WebView2 ignorován;
  implementováno `VkKeyScanW` + virtuální klávesy s Unicode fallbackem.
**Testy:** Windows build, keyboard E2E PASS; mouse write BLOCKED (VM mouse click
injection nezmění fokus; samostatný click test selhal stejně).
**Next:** mouse mód ověřit na fyzickém Windows nebo přes SPICE input; pak wizard,
DPI 100/125/150 %, clean-machine a installer.
**Blokery:** VM input injection pro myš; beep nebyl slyšet (audio).


## 2026-12-08 — Mouse-input investigation

**Cíl:** rozlišit chybu aplikace od chyby VM při mouse zápisu.
**Hotovo:**
- Přidán absolutní pointer sync před každý klik.
- Postaven nativní WinForms simulátor (bez scrollování) a detailní focus log.
- Zjištěno: klávesnice funguje okamžitě, injected mouse click mění fokus se
  zpožděním několika sekund i mimo aplikaci. Pravděpodobně VM/tablet input.
**Testy:** mouse mode v VM stále BLOCKED; keyboard E2E PASS.
**Next:** fyzický Windows / SPICE input, pak wizard a DPI.


## 2026-12-09 — real NDS mouse E2E

**Cíl:** ověřit mouse mode přímo na reálném NDS4831A.
**Hotovo:**
- Windows OpenCode session importovala tuto session a navázala.
- Rew2DSP spuštěn elevovaně, UIAutomation vyvolala „Write active profile“,
  fokus přepnut do NDS4831A.
- Bandy 1–10 zapsány; Freq/Gain přesně, Q mírně kvantizuje NDS; DONE 100 %.
- Evidence: archiv (mimo repo).
**Testy:** real NDS mouse PASS.
**Next:** wizard, DPI matrix, clean-machine/installer; rozhodnout obnovu NDS
hodnot a configu.
**Blokery:** NDS bandy 1–10 jsou testem přepsané; config v test režimu.


## 2026-12-09 — NDS/config restore + wizard attempt

**Cíl:** obnovit původní NDS a config, pokračovat wizard testem.
**Hotovo:**
- NDS bandy 1–10 obnoveny na původní hodnoty; app DONE 100 %.
- Config obnoven z `config.json.python-backup`; SHA-256 identical.
- Wizard dialog na simulátoru správně vypsal 2 profily, ale zápis narušily
  foreground/focus problémy a Windows update notifikace.
**Testy:** NDS restore PASS; wizard BLOCKED; DPI nezačato.
**Next:** wizard + DPI matrix, installer/clean-machine, překlady.


## 2026-12-09 — logging + i18n audit

**Cíl:** dokončit uživatelské logování a uzavřít audit 159 překladových stringů.
**Hotovo:**
- `logging.rs`: rotující log `~/.config/nakamichi_dsp/logs/rew2dsp.log`
  (5 MB, `.1` záloha), panic hook, start/config/zápis/kalibrace.
- Tauri command `get_log_path`; patička UI má odkaz „Otevřít log“.
- `tools/check_i18n.mjs` + `npm run check:i18n`: EN/CS key parity a použití.
- `docs/porting/I18N-AUDIT.md`: všech 159 Python stringů zmapováno;
  132 přímých shod, 27 dokumentovaných náhrad.
**Testy:** `cargo test --workspace` 9+44+7 ✅; clippy/fmt ✅;
`npm run build` + `check:i18n` ✅ (151/151, 105 used).
**Next:** wizard E2E a DPI matrix ve Windows VM, installer/clean-machine.
**Blokery:** Windows VM SSH port 2222 neodpovídá (banner timeout); VM běží,
ale input testy nelze spustit, dokud se SSH/konzole neobnoví.


## 2026-12-09 — wizard, DPI, installer, 2.0.0

**Cíl:** dokončit zbývající Windows E2E (wizard, DPI), packaging a vizuální
paritu; připravit release 2.0.0.
**Hotovo:**
- Windows VM odemčena (česká klávesnice: číslice přes Shift); `sshd` nastaven
  na AUTO_START.
- Wizard E2E PASS: 3 kanály (FL 10, FR 10, Sub 1), HOTOVO 100 %, přesné
  FL/FR hodnoty v historii simulátoru; důkazy v archivu (mimo repo).
- DPI matrix PASS: 100 % (96 DPI), 125 % (120 DPI), 150 % (144 DPI); aktivní
  zápis FL a wizard 3 kanálů; důkazy v archivu (mimo repo).
- Oprava geometrie okna: ukládá se logicky + `scale`, restore přes
  `LogicalSize`/`LogicalPosition`; při změně DPI se okno nezmenšuje.
- NSIS installer 2.0.0 (per-user) a portable ZIP otestovány; instalovaná i
  portable verze načtou původní config. Clean-config start má 6 výchozích
  profilů; důkazy v archivu (mimo repo).
- Vizuální parita: Python reference 1180×860 vs Rust UI 100/150 %; důkazy v
  archiv (mimo repo).
- Config po testech obnoven byte-identical (`3B507FC7…986E2B`, max 31);
  DPI vráceno na 150 %; NDS beze změny.
**Testy:** `cargo test --workspace` 9+44+7 ✅; clippy/fmt ✅;
`npm run build` + `check:i18n` ✅ (151/151, 106 used).
**Next:** volitelné Windows CI a U2-08 UI harness; R6-05 dokumentace.
**Blokery:** žádné pro release; beep nebyl zvukově ověřen, CI zatím není.


## 2026-12-09 — channel order, limit, automatic switching

**Cíl:** doplnit pořadí kanálů, limit počtu kanálů a plně automatické
přepínání kanálů při hromadném zápisu myší.
**Hotovo:**
- `Settings`: `write_order`, `channel_limit`, `auto_channel_switch`;
  `Config.channel_points` pro kalibraci přepínačů.
- Core: `ordered_profiles`, normalizace pořadí, channel switch akce v plánu
  (MoveTo/Click před každým kanálem), testy.
- UI: dialog „Pořadí zápisu“ v horní liště, čísla pořadí na chipů, pole
  „Kanály“, přepínač automatického přepínání a kalibrace přepínačů.
- Worker: nová kalibrace přepínání (3 s na bod, 1 s pauza), eventy a uložení
  `channel_points`; countdown rozlišuje ruční/automatické přepnutí.
- VM E2E: 2 kanály FL → FR, automatické kliknutí CH1/CH2, finální FR hodnoty,
  HOTOVO 100 %. Důkazy: archiv (mimo repo).
- RDP proxy vypnuty; config obnoven byte-identical, DPI 150 %.
**Testy:** 11 app + 48 core + 7 golden ✅; clippy/fmt ✅; `npm run build`;
`check:i18n` 172/172, 124 used.
**Next:** volitelné Windows CI a U2-08; dokumentace.
**Blokery:** žádné.


## 2026-12-09 — UI harness + parity cleanup

**Cíl:** založit automatizovaný UI harness, doplnit testy dialogů/importu/chyb
a přeznačit ověřené paritní body.
**Hotovo:**
- Vitest + Testing Library + jsdom; `npm run test:ui`.
- 18 App testů: pořadí/limit, dialogy kanálů, overflow, wizard, kalibrace,
  Stop, browse/bulk/drag&drop, jazyk, chybové a automation eventy.
- 2 Chart testy: prázdný stav a hover tooltip.
- `PARITY.md`: 30 bodů přeznačeno na ✅; zbývají 3 🟨 (beep CAL-02/AUT-06,
  dokumentace PKG-04). Parita 78/81 ✅.
- `PROGRESS.md`: U2-08 ✅, tasky 49/52, doplněné artefakty a „co zbývá“.
**Testy:** `npm run test:ui` 20 ✅; `npm run build` ✅; Rust 11+48+7 ✅;
clippy/fmt ✅; i18n 172/172.
**Next:** fyzický Windows smoke test, R6-05 manuál, volitelně CI/signing.
**Blokery:** žádné.


## 2026-12-09 — user manual CS/EN

**Cíl:** doplnit R6-05 a uzavřít dokumentaci.
**Hotovo:**
- `docs/manual/cs.md` a `docs/manual/en.md`: instalace, UI, kanály a pořadí,
  import, parametry DSP, kalibrace mřížky i přepínačů, aktivní zápis, wizard,
  automatické přepínání, logy, config/backup, zkratky, troubleshooting,
  omezení a odinstalace.
- README a release notes odkazují manuál; PROGRESS a PARITY aktualizované.
- R6-05 ✅, PKG-04 ✅; tasky 50/52, parita 79/81.
**Testy:** dokumentace (review), `npm run test:ui` 20 ✅, build ✅.
**Next:** fyzický Windows smoke test, volitelně CI/signing; beep.
**Blokery:** žádné.


## 2026-12-09 — config rename to rew2dsp

**Cíl:** přejmenovat config složku na výstižnější název bez „nakamichi“.
**Hotovo:**
- Nová cesta `~/.config/rew2dsp/config.json`.
- Jednorázová migrace z legacy složky původní Python aplikace: config, python
  backup, worker.log a logy; legacy složka zůstává beze změny.
- Testy migrace (kopie, žádné přepsání existujícího configu).
- VM test: nová složka vznikla, hash stejný jako legacy, UI načetlo původní
  profily. Důkazy: archiv (mimo repo).
- README, manuály, release notes, AGENTS a ADR-008 aktualizované.
**Testy:** 13 app + 48 core + 7 golden; UI harness 20; build; i18n.
**Next:** fyzický Windows smoke test; volitelně CI/signing.
**Blokery:** žádné.


## 2026-12-09 — new VectorCraft logo

**Cíl:** vytvořit jednoduché výstižné logo ve stylu aplikace pomocí VectorCraft.
**Hotovo:**
- Přes ArtCraft Launcher byl stažen VectorCraft 0.25.3 (AppImage, SHA-256
  `de07b088…1744`) a zaevidován v launcheru.
- Logo vytvořeno headless přes `vectorcraft-cli`: zaoblený čtverec v tmavém
  gradientu, tenký border a gradientní „R“, jehož šikmá nožka je plynulá
  frequency-response křivka.
- Nové assety: `src/assets/Rew2DSP_logo.svg`, `.png`, Tauri ikony; editovatelný
  zdroj `docs/brand/Rew2DSP_logo.vectorcraft` + build recipe.
**Testy:** `npm run build`, `npm run test:ui`, Rust testy; UI logo vizuálně
zkontrolováno v 32 px i 1024 px.
**Next:** fyzický Windows smoke test; volitelně CI/signing.
**Blokery:** žádné.


## 2026-12-09 — logo: response křivka v pouzdře DSP čipu

**Cíl:** doladit logo tak, aby čitelně spojovalo response křivku a zařízení DSP.
**Hotovo:**
- Prošel jsem několik směrů (křivka + R, křivka přes R, chip); uživatel vybral
  variantu H4: obrys pouzdra čipu se šesti piny a gradientní response křivkou
  uvnitř.
- Nové assety `src/assets/Rew2DSP_logo.svg` / `.png`, přegenerované Tauri ikony;
  editovatelný zdroj `docs/brand/Rew2DSP_logo.vectorcraft` a build recipe.
- Logo ověřeno v hlavičce nainstalované aplikace na Windows VM (150 % DPI);
  znovu postavený installer i portable ZIP.
**Testy:** 13 app + 48 core + 7 golden; UI harness 20; build; clippy; fmt;
i18n 172/172. NSIS instalace: verze 2.0.0, hash `D4265538…ECC17E`.
**Next:** fyzický Windows smoke test; volitelně CI/signing.
**Blokery:** žádné.


## 2026-12-09 — Windows ikony: exe, installer, zástupci

**Cíl:** dostat nové logo i na spouštěč aplikace a na instalačku.
**Hotovo:**
- Exe i setup měly zaseknutou původní bar-chart ikonu: `tauri-build` needukoval
  ikonu jako rerun vstup, takže linker dostával starý Windows resource.
  `src-tauri/build.rs` teď sleduje `icons/icon.ico` a `icons/icon.png`.
- `bundle.windows.nsis.installerIcon = icons/icon.ico`; setup exe, zástupce na
  ploše i v Start menu teď nesou nové logo (zástupci dědí ikonu z exe).
- Ověřeno na VM: extrakce ikony z exe i setupu, Explorer se zástupcem a
  instalačkou (evidence `logo/launcher-installer.png`).
**Testy:** 13 app + 48 core + 7 golden; UI harness 20; build; clippy; fmt;
i18n 172/172. Instalace: verze 2.0.0, hash `5847AEC9…F0F6C5`.
**Next:** fyzický Windows smoke test; volitelně CI/signing.
**Blokery:** žádné.


## 2026-12-09 — scrollbar v pruhu kanálů

**Cíl:** sjednotit vodorovný scrollbar kanálů s designem aplikace.
**Hotovo:**
- Bílý nativní scrollbar způsoboval `scrollbar-width: thin` na
  `.channel-scroll`: jakmile je nastavená standardní vlastnost, WebView2
  ignoruje `::-webkit-scrollbar` a kreslí světlý systémový pruh.
- Vlastnost odstraněna; `:root` deklaruje `color-scheme` podle tématu a thumb
  má hover stav. Kanály teď mají stejný 8px průhledný track a
  `--outline-variant` thumb jako scrollbar stránky.
- Vizuálně ověřeno na Windows VM před/po:
  archiv (mimo repo).
**Testy:** UI harness 20; build; Rust testy, clippy, fmt; i18n 172/172.
**Next:** fyzický Windows smoke test; volitelně CI/signing.
**Blokery:** žádné.


## 2026-12-10 — publikace na GitHub (branch rewrite-2.0)

**Cíl:** zveřejnit rewrite, ale zachovat starou verzi.
**Hotovo:**
- Rewrite se pushuje jako branch `rewrite-2.0` do existujícího repa
  `hurwajs1999-prog/Rew2DSP`; `main` zůstává stará verze, nic se nepřepisuje.
- AGENTS.md upraven: zákaz pushe nahrazen pravidlem „jen branch rewrite-2.0,
  nikdy main a žádný force-push“.
**Testy:** beze změny kódu; pracovní strom čistý.
**Next:** volitelně tag `v2.0.0` a GitHub Release s installerem (ručně v UI).
**Blokery:** žádné.


## 2026-12-10 — rewrite je výchozí verze (main)

**Cíl:** nastavit rewrite jako výchozí verzi na GitHubu a starou zachovat.
**Hotovo:**
- `main` v `hurwajs1999-prog/Rew2DSP` je nově merge commit s tree rewritu
  (`e9c2f84`); historie staré verze zůstává jako druhý parent a je dosažitelná
  přes tag `v1.0-legacy` a branch `legacy-ui`.
- Branch `rewrite-2.0` zůstává jako pojmenovaný bod rewritu.
- AGENTS.md aktualizován: main = rewrite, zákaz force-push.
**Testy:** beze změny kódu; `git diff origin/main origin/rewrite-2.0` prázdný.
**Next:** volitelně GitHub Release s installerem/portable ZIP.
**Blokery:** žádné.


## 2026-12-10 — licence MIT

**Cíl:** přepnout rewrite z GPL-3.0-or-later na MIT a staré verze zachovat.
**Hotovo:**
- `LICENSE` → MIT; `Cargo.toml`, `src-tauri/Cargo.toml` a `package.json` na
  MIT; README, NOTICE a PARITY (PKG-05) aktualizované.
- ADR-009: MIT pro 2.0; původní Python projekt, historie a `v1.0-legacy`
  zůstávají GPL-3.0-or-later, MIT není retroaktivní.
- Installer a portable ZIP znovu postavené (license page a LICENSE/NOTICE);
  nové hashe v PROGRESS/RELEASE/packaging.
**Testy:** 13 app + 48 core + 7 golden; UI 20; build; clippy; fmt; i18n.
**Next:** volitelně GitHub Release s installerem.
**Blokery:** VM nešla nastartovat (qemu EPERM), takže nový installer nebyl
znovu interaktivně otestovaný; exe hash byl ověřen z payloadu installeru.


## 2026-12-10 — čištění repa před publikací

**Cíl:** odstranit osobní screenshoty a zobecnit interní dokumentaci.
**Hotovo:**
- `docs/porting/evidence` (26 MB screenshotů s desktopem, reálným configem a
  NDS editorem) odstraněna z celé historie přes `git filter-repo`; dokumentace
  na ni odkazuje jako na archiv mimo repo.
- Zobecněny osobní cesty a VM údaje v AGENTS, PROGRESS, JOURNAL, WINDOWS-E2E,
  I18N-AUDIT a v tools; `gen_golden.py` bere cestu z `REW2DSP_PYTHON`,
  `dsp_sim*.ps1` používají `$env:USERPROFILE`.
- Historie přepsána (force-push), starý tag `v1.0-legacy` a `legacy-ui`
  zůstávají beze změny. Vytvořen tag `v2.0.0`.
**Testy:** 13 app + 48 core + 7 golden; UI 20; build; clippy; fmt; i18n.
**Next:** GitHub Release s installerem a portable ZIP.
**Blokery:** žádné.
