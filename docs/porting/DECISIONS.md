# Rozhodnutí (ADR)

## ADR-001 — GUI: Tauri 2 + React/TypeScript

**Datum:** 2026-12-07
**Stav:** přijato (rozhodnutí uživatele)

**Kontext:** Původní aplikace je PyQt6 s vlastním Material 3 UI. Uživatel zvolil
Tauri, Windows-first, 1:1 chování + bezpečná vylepšení. Egui varianta z prvního
návrhu se tím ruší.

**Rozhodnutí:** Tauri 2, frontend React 19 + TypeScript + Vite, backend Rust.
Tauri dává nejrychlejší cestu k věrnému Material 3 vzhledu (CSS) a zároveň
nechává veškerou logiku a Windows automatizaci v Rustu.

**Důsledky:**
- Frontend používá `@tauri-apps/api` a `@tauri-apps/plugin-dialog`.
- Business logika je v `crates/rew2dsp-core` (bez GUI/OS).
- Tauri commands v `src-tauri/src/commands.rs` jsou tenká vrstva nad state.
- Windows build používá WebView2 (na Windows 10/11 preinstalovaný).
- Linux build je jen pro vývoj; automatizace zde používá mock backend.

**Alternativa:** egui/eframe (zamítnuto uživatelem), Slint, iced.

## ADR-002 — Windows automatizace

**Datum:** 2026-12-07
**Stav:** přijato

**Rozhodnutí:** Vlastní `InputBackend` trait:
- Windows: `windows` crate, `SendInput` s `KEYEVENTF_UNICODE`, `SetCursorPos`,
  `GetCursorPos`, `Beep`, `ShellExecuteW` pro UAC elevaci.
- Ostatní platformy: `MockBackend` (žádný reálný vstup), aby šel vyvíjet a
  testovat GUI a plán zápisu na Linuxu.

**Důvody:** Přesná kontrola nad failsafe, časováním a UIPI. Mock backend činí
plán zápisu testovatelný bez OS.

## ADR-003 — Config kompatibilita

**Datum:** 2026-12-07
**Stav:** nahrazeno ADR-008 (cesta), JSON schéma zůstává

**Rozhodnutí:** Zachovat cestu i JSON schéma Python verze:
`~/.config/nakamichi_dsp/config.json`. Před prvním zápisem vytvořit
`config.json.python-backup`. Přidat pouze volitelné `schema_version: 2` a
`window` objekt; Python je ignoruje.

**Důsledky:** Uživatel může přejít tam/zpět bez ruční migrace profilů, filtrů a
kalibrace. Geometrie okna z QSettings se jednorázově neobnoví, ale uloží se do
configu.

## ADR-004 — i18n

**Datum:** 2026-12-07
**Stav:** přijato

**Rozhodnutí:** Překlady v TypeScriptu (`src/i18n.ts`) s klíči a placeholdery.
Backend posílá automatizační eventy jako `{key, params}`, frontend je překládá.
Přepnutí jazyka je okamžité, bez rebuildu okna.

**Důsledky:** Všechny user-facing texty musí být v obou slovnících. Backend nesmí
posílat hotové věty (kromě chybových řetězců, které jsou technické).

## ADR-005 — Parita a testování

**Datum:** 2026-12-07
**Stav:** přijato

**Rozhodnutí:** Python baseline je orák. `tools/gen_golden.py` generuje JSON
fixtures z původních funkcí; Rust testy je musejí reprodukovat. Dále unit testy,
mock automation testy a Windows E2E v VM.

**Důsledky:** Python zůstává jen vývojová pomůcka, nikdy runtime závislost.
Každá odchylka musí být zapsaná v `PARITY.md`.

## ADR-006 — Repo a distribuce

**Datum:** 2026-12-07
**Stav:** přijato; licenční část nahrazena ADR-009, publikace upravena ADR-010

**Rozhodnutí:** Samostatný git repo. Původní projekt se needituje.
Licence GPL-3.0-or-later (změněno ADR-009). Build na Windows přes
`npm run tauri build`; assety jsou součástí frontendu nebo Tauri resources.

## ADR-007 — Licence assetů

**Datum:** 2026-12-07
**Stav:** přijato; licence loga změněna ADR-009

**Rozhodnutí:** Roboto a Material Symbols jsou Apache-2.0; logo je z původního
GPL projektu. Attribuce v `NOTICE`.


## ADR-008 — Config cesta `rew2dsp`

**Datum:** 2026-12-09
**Stav:** přijato

**Kontext:** Původní cesta `~/.config/nakamichi_dsp` je matoucí a uživatel
chtěl výstižnější název bez „nakamichi“.

**Rozhodnutí:** Používat `~/.config/rew2dsp/config.json`. Při startu, pokud
nová cesta neexistuje a existuje legacy config původní Python aplikace,
jednorázově zkopírovat `config.json`, `config.json.python-backup`, `worker.log`
a logy. Legacy složku nemazat ani needitovat.

**Důsledky:** JSON schéma zůstává kompatibilní, ale Python a Rust aplikace mají
po migraci oddělené configy. Manuál a README popisují migraci i ruční obnovu
z `config.json.python-backup`.


## ADR-009 — Licence MIT

**Datum:** 2026-12-10
**Stav:** přijato; mění licenční část ADR-006 a licenci loga v ADR-007

**Kontext:** Projekt je od 2.0 vlastní rewrite; commity jsou od držitele práv
(Jakub Cwiertka, včetně identity `hasacz`). Závislosti jsou MIT/Apache-2.0.

**Rozhodnutí:** Nový kód, assety a dokumentace rewritu jsou pod MIT. Původní
Python projekt, jeho historie a tag `v1.0-legacy` zůstávají GPL-3.0-or-later;
MIT se nevztahuje na už vydané GPL verze. Apache-2.0 attribuce zůstávají
v `NOTICE`.

**Důsledky:** GitHub i installer nově zobrazují MIT. Staré GPL commity a
releasy zůstávají dostupné a nemění se.


## ADR-010 — Publikace na GitHubu

**Datum:** 2026-12-10
**Stav:** přijato; mění repo/remote část ADR-006

**Kontext:** Rewrite 2.0 je hotový a uživatel ho chce mít jako výchozí verzi.

**Rozhodnutí:** Rewrite je `main` v `hurwajs1999-prog/Rew2DSP`; původní Python
verze zůstává v tagu `v1.0-legacy` a branchi `legacy-ui`. Force-push je
zakázaný. Interní portovací dokumentace a evidence zůstávají součástí repa.

**Důsledky:** GitHub je kanonický zdroj 2.0; staré GPL commity a releasy
zůstávají dostupné. Binárky se publikují jako GitHub Release, ne v gitu.
