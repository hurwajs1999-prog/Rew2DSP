# Parita s Python baseline

Legenda: ⬜ nezačato · 🟨 rozpracováno · ✅ hotovo + test · 🧪 implementováno,
čeká manuální Windows/vizuální ověření · ➖ záměrně neportováno · 🔁 změněné
chování.

Baseline: Python Rew2DSP commit `005071daeb903047d30714ee213daf22025873fa`.
Poslední aktualizace: 2026-12-07.

## Startup a config

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| CONF-01 | 6 výchozích kanálů | `_init_default_profiles` | `core::model::Config::default` | `default_config_has_six_profiles` | ✅ |
| CONF-02 | Načtení profilů/filtrů/tagů | `_load_config` | `core::config::load` | `roundtrip_*` | ✅ |
| CONF-03 | Uložení při změně | `save_config` | `core::config::save` | `roundtrip_*` | ✅ |
| CONF-04 | Restore settings + clampy | `_apply_pending_settings` | `core::model::Settings::normalize` | `settings_are_clamped` | ✅ |
| CONF-05 | Validace kalibrace | `_load_config` | `Config::normalize` | `old_calibration_is_dropped` | ✅ |
| CONF-06 | Jazyk persisted | `settings.lang` | `Settings.lang` | config roundtrip | ✅ |
| CONF-07 | Theme persisted | `settings.theme` | `Settings.theme` | config roundtrip | ✅ |
| CONF-08 | Geometrie okna / view | QSettings | `Config.window` + Tauri | — | ✅ |
| CONF-09 | Config cesta | `_get_config_path` | `platform::config_path` | — | ✅ |
| CONF-10 | Záloha Python configu | — | `config::ensure_python_backup` | `creates_python_backup_once` | ✅ |
| CONF-11 | UAC elevace | `_relaunch_as_admin` | `platform::relaunch_as_admin` | UI harness | ✅ |
| CONF-12 | Ikona a metadata exe | `Rew2DSP.spec` | Tauri bundle + icons | Windows build | ✅ |

## Kanály

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| CHAN-01 | Výchozí názvy | `_init_default_profiles` | `DEFAULT_PROFILE_NAMES` | `default_config_*` | ✅ |
| CHAN-02 | Add/edit/delete | `add_new_channel` … | `AppState` + React dialogs | UI harness | ✅ |
| CHAN-03 | Chipy + počty + scroll | `_render_channel_tabs` | `App.tsx` channel bar | UI harness | ✅ |
| CHAN-04 | Přepnutí + persist | `select_channel` | `select_channel` command | UI harness | ✅ |

## Import

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| IMP-01 | Browse jednoho `.txt` | `load_single_file` | `load_rew_file` + dialog | UI harness | ✅ |
| IMP-02 | Bulk výběr | `batch_load_files` | `bulk_import` + dialog | UI harness | ✅ |
| IMP-03 | Drag & drop | `dropEvent` | Tauri drag-drop | UI harness | ✅ |
| IMP-04 | Parsování REW | `parse_rew_text` | `core::rew::parse` | golden | ✅ |
| IMP-05 | OFF/None, `+` | `parse_rew_text` | `core::rew::parse` | golden | ✅ |
| IMP-06 | Chyby čtení | `_load_file_into_profile` | lossy read + error | UI harness | ✅ |
| IMP-07 | Tag separátory | `parse_tags` | `matching::parse_tags` | golden | ✅ |
| IMP-08 | Diakritika/case | `_norm_text` | `matching::normalize_text` | golden | ✅ |
| IMP-09 | Whole-word, longest | `match_batch_target` | `matching::match_batch_target` | golden | ✅ |
| IMP-10 | Pevné vzory | `match_batch_target` | `matching` | golden | ✅ |
| IMP-11 | Fallback | `match_batch_target` | `matching` | golden | ✅ |
| IMP-12 | Souhrn importu | `_assign_files` | `state::bulk_import` + snackbar | UI harness | ✅ |

## Analýza

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| AN-01 | EQ response | `calculate_eq_response_curve` | `core::curve::response` | golden | ✅ |
| AN-02 | Prázdný stav | `_paint_empty` | `Chart.tsx` | UI harness | ✅ |
| AN-03 | Grid/labely | `paintEvent` | `Chart.tsx` | UI harness | ✅ |
| AN-04 | Fill/body/labely | `paintEvent` | `Chart.tsx` | UI harness | ✅ |
| AN-05 | Hover tooltip | `mouseMoveEvent` | `Chart.tsx` | UI harness | ✅ |
| AN-06 | Tabulka + stats | `refresh_active_profile_ui` | `App.tsx` + `core::stats` | UI harness | ✅ |

## Write UI

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| WR-01 | Max 1–31 | `spin_max_filters` | `Settings` + UI | UI harness | ✅ |
| WR-02 | Pořadí F-Q-G/F-G-Q | `combo_order` | `Order` | golden | ✅ |
| WR-03 | Delay 10–500 | `spin_delay` | `Settings` + UI | UI harness | ✅ |
| WR-04 | Mouse/keyboard toggle | `_on_mode_toggled` | React state | UI harness | ✅ |
| WR-05 | TAB režim | `combo_tab_mode` | `TabMode` | golden | ✅ |
| WR-06 | Clear metoda | `combo_clear` | `ClearMethod` | legacy test | ✅ |
| WR-07 | Decimal comma | `chk_comma` | `rew::format_value` | golden | ✅ |
| WR-08 | ENTER | `chk_enter` | `plan` | unit | ✅ |
| WR-09 | Axis lock | `chk_lock_axis` | `grid` | golden | ✅ |
| WR-10 | Countdown 3–10 | `spin_countdown` | `Settings` + UI | UI harness | ✅ |
| WR-11 | Write active enablement | `check_ready` | React `canWrite` | UI harness | ✅ |
| WR-12 | Wizard confirm | `start_automation_all` | dialog | wizard E2E | ✅ |
| WR-13 | Overflow warning | `_run_macro_worker` | dialog | UI harness | ✅ |
| WR-14 | Progress/status | `progress_updated` | footer + events | wizard + active E2E | ✅ |
| WR-15 | Failsafe hláška | `AutomationWorker` | worker | Windows E2E | ✅ |
| WR-16 | Explicit Stop | — | `cancel_automation` | UI harness | ✅ |
| WR-17 | Pořadí zápisu kanálů | — | `Settings.write_order` + UI | unit + UI | ✅ |
| WR-18 | Limit počtu kanálů | — | `Settings.channel_limit` | unit + UI | ✅ |

## Kalibrace

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| CAL-01 | 4 kroky | `CalibrationWorker` | worker + stepper | UI harness | ✅ |
| CAL-02 | 3s/beep/1s | `CalibrationWorker.run` | worker | mock/Windows | 🟨 |
| CAL-03 | Stepper koordináty | `_on_calib_step_updated` | React | UI harness | ✅ |
| CAL-04 | Persistence + Δ | `_on_calib_finished` | `set_calibration` | UI harness | ✅ |
| CAL-05 | Chyba/cancel | `_on_calib_failed` | worker | UI harness | ✅ |
| CAL-06 | Kalibrace přepínačů kanálů | — | `channel_points` + worker | VM E2E | ✅ |

## Automatizace

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| AUT-01 | Mouse grid | `calculate_mouse_grid` | `core::grid` | golden | ✅ |
| AUT-02 | Mouse akce | `AutomationWorker.run` | `WritePlan` + worker | plan test + real NDS | ✅ |
| AUT-03 | Keyboard sequence | `generate_keyboard_sequence` | `core::sequence` | golden | ✅ |
| AUT-04 | Wizard pause/prompt | `AutomationWorker` | worker | wizard E2E | ✅ |
| AUT-05 | Progress formule | `progress_updated` | `plan` | unit | ✅ |
| AUT-06 | Beepy | `play_sound_beep` | backend | beep audio not verified | 🟨 |
| AUT-07 | UI lock během běhu | `_run_macro_worker` | React `busy` | wizard/active E2E | ✅ |
| AUT-08 | Failsafe | `pyautogui.FailSafeException` | worker | Windows E2E | ✅ |
| AUT-09 | Chyby | `_on_macro_failed` | events | UI harness | ✅ |
| AUT-10 | Elevace/UIPI | `_relaunch_as_admin` | platform | Windows E2E | ✅ |
| AUT-11 | DPI/multi-monitor | — | Windows backend | 100/125/150 % E2E | ✅ |
| AUT-12 | Timing | — | worker | E2E timing/status | ✅ |
| AUT-13 | Automatické přepínání kanálů | — | plan channel switch | unit + VM E2E | ✅ |

## UI, i18n, theme

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| UI-01 | Všechny stringy EN/CS | `STRINGS` (159) | `src/i18n.ts` | key audit + I18N-AUDIT | ✅ |
| UI-02 | Okamžité přepnutí jazyka | `_on_lang_changed` | React | UI harness | ✅ |
| UI-03 | Dark/light tokeny | `ui/theme.py` | `App.css` | visual parity | ✅ |
| UI-04 | Roboto/ikony/emoji | `ui/icons.py` | CSS mask + fonts | visual parity | ✅ |
| UI-05 | Zkratky/focus/responsive | QShortcut + layout | React | visual parity + E2E | ✅ |

## Packaging

| ID | Funkce | Python reference | Rust cíl | Test | Stav |
|---|---|---|---|---|---|
| PKG-01 | Windows clean run | PyInstaller | Tauri bundle | installed + clean config | ✅ |
| PKG-02 | Exe/installer/ikona | `Rew2DSP.spec` | Tauri icons/bundle | NSIS installer 2.0.0 | ✅ |
| PKG-03 | Logy/diagnostika | — | `logging.rs` + footer link | unit test | ✅ |
| PKG-04 | Dokumentace | docs | README/docs + `docs/manual` | review | ✅ |
| PKG-05 | Licence/attribuce | MIT (staré verze GPLv3) | LICENSE/NOTICE | review | ✅ |


## Poznámky k E2E (2026-12-08 / 2026-12-09)

- Keyboard write na Windows 11 VM prošel; důkazy jsou v
  `docs/porting/evidence/2026-12-08/`.
- Mouse write je v této VM blokován: injected mouse click nezmění fokus
  (ověřeno i nezávislým PowerShell click testem). Grid matematika a plán jsou
  golden/unit testované; je potřeba fyzický Windows nebo SPICE input.
- `AUT-08` a `AUT-10` jsou označeny ✅ na základě pozorovaného failsafe a UAC.
- **2026-12-09:** mouse mode prošel na reálném NDS4831A (bandy 1–10, DONE 100 %,
  Freq/Gain přesně, Q kvantizuje NDS). Důkazy:
  `docs/porting/evidence/2026-12-09/nds-mouse/`.
- **2026-12-09:** reálné NDS4831A bylo po testu obnoveno na původní hodnoty a
  config je byte-identical s `config.json.python-backup`
  (`3B507FC7…986E2B`, max_filters 31). Důkazy:
  `docs/porting/evidence/2026-12-09/nds-restore/`.
- **2026-12-09:** wizard 3 kanály (FL/FR/Sub) PASS na simulátoru, DONE 100 %;
  DPI 100/125/150 % PASS; NSIS installer + portable ZIP + clean-config start
  PASS; vizuální parita Python vs Rust. Důkazy:
  `docs/porting/evidence/2026-12-09/{wizard,dpi,packaging,visual}/`.

- **2026-12-09 — pořadí a automatické přepínání:** horní lišta umožňuje
  pořadí kanálů, limit počtu a volitelné automatické klikání na zkalibrované
  přepínače. VM E2E 2 kanály FL → FR, finální FR, DONE 100 %. Důkazy:
  `docs/porting/evidence/2026-12-09/auto-switch/`.

- **2026-12-09 — UI harness:** `npm run test:ui` (Vitest + Testing Library)
  pokrývá dialogy kanálů, pořadí/limit, overflow, wizard, kalibraci, Stop,
  import, drag & drop, jazyk, chybové stavy a Chart tooltip. Tím jsou ruční
  „UI manual“ body uzavřené; zůstávají jen beep (CAL-02/AUT-06) a dokumentace
  (PKG-04).

- **2026-12-09 — manuál:** `docs/manual/cs.md` a `docs/manual/en.md` pokrývají
  instalaci, kanály/pořadí, import, parametry, kalibrace, wizard, automatické
  přepínání, logy, config, zkratky, troubleshooting a odinstalaci. PKG-04 je
  uzavřené; zbývají už jen beep body (CAL-02/AUT-06).

- **2026-12-09 — config rename:** nová cesta `~/.config/rew2dsp/config.json`;
  legacy config se při startu jednorázově kopíruje, stará složka zůstává.
  Důkazy: `docs/porting/evidence/2026-12-09/config-rename/`.
