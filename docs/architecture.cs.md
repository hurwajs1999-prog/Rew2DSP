# Rew2DSP — Architektura

[🇬🇧 English version](architecture.md) · 🇨🇿 Česká verze

Technický přehled kódu pro přispěvatele a recenzenty.

- [1. Tvar projektu](#1-tvar-projektu)
- [2. Vrstvy `Rew2DSP.py`](#2-vrstvy-rew2dsppy)
- [3. Doménový model](#3-doménový-model)
- [4. Čistá byznys logika](#4-čistá-byznys-logika)
- [5. internacionalizace (i18n)](#5-internacionalizace-i18n)
- [6. Téma (vzhled)](#6-téma-vzhled)
- [7. Struktura UI](#7-struktura-ui)
- [8. Souběžnost](#8-souběžnost)
- [9. Perzistence](#9-perzistence)
- [10. Platformní specifika](#10-platformní-specifika)
- [11. Tok dat od začátku do konce](#11-tok-dat-od-začátku-do-konce)
- [12. Designová rozhodnutí](#12-designová-rozhodnutí)

---

## 1. Tvar projektu

Program je rozdělený na **logický modul** a **UI kit**:

```text
Rew2DSP.py        vstupní bod: i18n, doménový model, čistá logika, vlákna, okno
ui/theme.py       Material 3 tokeny (světlá + tmavá paleta, typografie, tvary)
ui/stylesheet.py  QSS generovaný z aktivních tokenů
ui/icons.py       načítání Material Symbols s obarvením za běhu
ui/widgets/       knihovna widgetů (tlačítka, karty, chipy, pole, taby, …)
Rew2DSP.spec      recept pro PyInstaller (vkládá assets/, windowed, ikona)
assets/fonts/     Roboto Regular / Medium / Bold
assets/icons/     Material Symbols (SVG)
requirements.txt  PyQt6, pyautogui
```

Závislosti jsou záměrně minimální: **PyQt6** pro GUI a **pyautogui** pro
automatizaci myši/klávesnice. `winsound` je volitelný import jen pro Windows;
`pyautogui` se importuje defenzivně, takže analytická část aplikace funguje
i bez něj.

## 2. Vrstvy `Rew2DSP.py`

| # | Sekce | Obsah |
|---|---|---|
| 1 | Importy & volitelné závislosti | defenzivní importy `pyautogui` / `winsound`, importy PyQt6 |
| 2 | **Téma** | `ui/theme.py` — Material 3 role pro tmavý/světlý režim, typografie, tvary |
| 3 | Zvuk | `play_sound_beep(freq, ms)` — `winsound.Beep` s fallbackem na BEL |
| 4 | **i18n** | `LANG`, `STRINGS`, `set_language()`, `_t()`, `_tf()` |
| 5 | Normalizace combo boxů | `_NORM_ORDER`, `_NORM_TAB_MODE`, `_NORM_CLEAR` + `_normalize_*()` |
| 6 | Doménový model | `Point`, `ChannelProfile` (+ `to_dict`/`from_dict`) |
| 7 | Textové pomůcky | `_norm_text()`, `parse_tags()`, `match_batch_target()` |
| 8 | **Čistá byznys logika** | `parse_rew_text`, `format_val`, `calculate_eq_response_curve`, `calculate_mouse_grid`, `generate_keyboard_sequence` |
| 9 | Graf | `ui/widgets/chart.py` — `EQCurveWidget` + výpočet odezvy |
| 10 | **Vlákna** | `CalibrationWorker(QThread)`, `AutomationWorker(QThread)` |
| 11 | Stylesheet | `ui/stylesheet.py` — `build_stylesheet()` z aktivních tokenů |
| 12 | Dialogy | `ChannelEditDialog` (Material 3 dialog + `M3TextField`) |
| 13 | **Hlavní okno** | `NakamichiMainWindow` — stavba UI, handlery, konfigurace |
| 14 | Platforma | `_is_admin()`, `_relaunch_as_admin()`, `_ADMIN_FLAG` |
| 15 | Vstupní bod | `main()`, `_apply_app_icon()`, `if __name__ == "__main__"` |

Sekce 4–8 **nevolají Qt** (kromě type hintů), takže se dají testovat bez
display serveru.

## 3. Doménový model

### `Point(x, y)`

Jeden kalibrační bod; serializovatelný přes `to_dict()`/`from_dict()`.

### `ChannelProfile`

```python
ChannelProfile(
    name: str,                       # zobrazovaný název, např. "🚗 Levý přední (FL)"
    file_path: str = "",             # poslední načtený REW soubor
    filters: List[FilterDict] = [],  # načtená pásma
    tags: List[str] = [],            # aliasy pro hromadný import, např. ["FLT", "TW"]
)
```

### `FilterDict`

Prostý slovník (záměrně JSON-friendly — ukládá se takto rovnou do
`config.json`):

```jsonc
{
  "band":   1,          // číslo filtru tak, jak je v REW exportu
  "freq":   "63.2",     // hodnoty zůstávají ŘETĚZCE — vkládají se
  "gain":   "-4.5",     //   do DSP programu doslova (tečka/čárka se řeší
  "q":      "1.4",      //   až při zápisu)
  "enabled": true
}
```

> **Invariant:** `parse_rew_text()` vrací jen **zapnuté** filtry — řádky
> obsahující `OFF`/`None` se přeskakují ještě před přidáním slovníku. Vše
> následující proto může předpokládat `enabled == true` (vlajka zůstává
> pro kompatibilitu a zobrazuje se v tabulce pásem).

## 4. Čistá byznys logika

### `parse_rew_text(content) -> List[FilterDict]`

Prochází REW export řádek po řádku; řádek platí, jen pokud sedí
`Filter\s+(\d+):`. Z něj se vytáhne:

- `Fc\s+([\d\.]+)\s*Hz` → `freq`
- `Gain\s+([-\+\d\.]+)\s*dB` → `gain` (odstraní se úvodní `+`)
- `Q\s+([\d\.]+)` → `q`

Výchozí hodnoty chybějících polí: `freq=1000.0`, `gain=0.0`, `q=1.0`.

### `format_val(value, use_comma)`

Při zápisu volitelně přepíše `.` → `,` pro lokality s desetinnou čárkou
(CZ Windows).

### `calculate_eq_response_curve(filters, num_points=250)`

Sčítá odezvu všech zapnutých **peakových filtrů** na logaritmické síti
20 Hz – 20 kHz:

```text
G(f) = Σ  gain_i / (1 + (Q_i · (f² − fc_i²) / (f · fc_i))²)
```

Vrací `[(freq, dB), …]`, ořezává `Q ≥ 0.1` a přeskakuje nečíselné nebo
vypnuté položky.

### `calculate_mouse_grid(points, filter_count, lock_axis, max_filters)`

Převádí **4 kalibrační body** (F1, Q1, G1, F_last) na pixely každého pásma:

```text
Δband = (P_last − P_first) / (max_filters − 1)     # krok sloupce
ΔQ    = P_Q1 − P_F1                                 # odsazení sloupce Q
ΔG    = P_G1 − P_F1                                 # odsazení sloupce Zisk

P(band_i)  = P_F1 + i · Δband
P_q(i)     = P(band_i) + ΔQ
P_gain(i)  = P(band_i) + ΔG
```

- **Rozpřa přes celý řádek** (F1 → F_last) místo sousedních pásem F1 → F2:
  starší přístup sčítal chybu kliku ε až 30× u 31. pásma; s celořádkovým
  rozpětím zůstává maximální odchylka ≈ ε.
- **`lock_axis`** vynuluje menší z hodnot `Δband.x / Δband.y`, takže mírně
  nakloněná kalibrace nevyžene kurzor z řádku.
- Vyžaduje přesně 4 body (jinak `ValueError`); hodnoty se zaokrouhlují na
  celé pixely.

### `generate_keyboard_sequence(filters, max_filters, order, tab_mode, use_comma)`

Vrací plochý seznam řetězců k načtení pro **celou matici DSP**:

- `order` = `freq_q_gain` | `freq_gain_q` → pořadí hodnot uvnitř pásma.
- `tab_mode` = `filters` (F1→Q1→G1, další pásmo) | `rows` (všechny frekvence,
  pak všechna Q, pak všechny zisky).
- **Chybějící pásma se doplní** hodnotami `freq=20`, `q=1`, `gain=0`, protože
  DSP má vždy přesně `max_filters` polí — bez doplnění by se každá další
  hodnota posunula o jedno pole vpravo.

### `match_batch_target(file_name, profiles)`

Přiřazení souboru při hromadném importu se třemi úrovněmi priority:

1. **Zkratky** — shoda celého slova (`(?<![A-Za-z0-9])tag(?![A-Za-z0-9])`)
   v názvu souboru bez diakritiky a velikosti písmen; **vyhrává nejdelší
   zkratka**.
2. **Pevné vzory** — regularní výrazy `FL|FR|RL|RR|C|SW` (+ česká/anglická
   klíčová slova) proti názvu souboru, dohledané na kanál, jehož normalizovaný
   název klíčové slovo obsahuje.
3. **Záloha** — první profil s prázdným seznamem `filters`, jinak `None`.

### Normalizace combo boxů

Combo boxy ukládají **kanonický kód** (`freq_q_gain`, `filters`, `ctrla`, …)
do `currentData()`; `_normalize_order/tab_mode/clear()` přijmou jak kód, tak
(historické) zobrazované řetězce. **Logika nikdy neporovnává přeložený text** —
právě to dělá bezpečné přepínání jazyka.

## 5. Internacionalizace (i18n)

- **Zdrojovým jazykem je čeština:** `_t("…")` hledá český řetězec ve slovníku
  `STRINGS` a při `LANG == "en"` (výchozí) vrací anglický překlad.
  `LANG == "cs"` vrací klíč beze změny.
- `_tf(template, **kwargs)` = přeložit + `.format(...)`; chyby formátování se
  tiše vrátí k nepřeložené šabloně.
- Statické texty se překládají **při stavbě widgetů**, proto přepnutí jazyka
  hlavní okno přestaví (`_on_lang_changed` vymění `_MAIN_WINDOW`, ukáže novou
  instanci a zavře starou) — předtím se uloží konfigurace.
- Zvolený jazyk se ukládá jako `settings.lang` do `config.json`.
- Runtime hlášky (signály workerů) se překládají ve workeru před emisí, takže
  signály nesou finální text.

## 6. Téma (vzhled)

- Všechny barevné role jsou v **`ui/theme.py`** jako Material 3 tokeny
  (`primary`, `on_primary`, `surface_container`, `outline_variant`, `error`, …)
  pro **tmavou** i **světlou** paletu.
- `theme.set_mode("dark" | "light")` přepne paletu; stavové vrstvy
  (hover/pressed), disabled odstíny i výplň grafu se **odvozují** pomocí
  `theme.mix()`, takže nový akcent vyžaduje jen dvě základní barvy.
- `ui/stylesheet.py:build_stylesheet()` generuje celý QSS z tokenů a aplikuje
  se na `QApplication` (dialogy a file dialogy nevyjímaje).
- Widgety se identifikují object names a dynamickými vlastnostmi
  (`card[variant="outlined"]`, `banner[kind="err"]`, `step[state="done"]`,
  `QPushButton[variant="filled"]`) — žádný inline `setStyleSheet`.
- Ikony jsou SVG z Material Symbols, obarví se při načtení (`ui/icons.py`)
  a cachují podle (název, barva, velikost).
- Téma se ukládá do `config.json` (`settings.theme`). Přepnutí uloží config
  a znovu postaví okno, aby ikony dostaly novou barvu.
- `M3Select.showPopup()` přebarví rám popupu — Fusion styl by jinak kreslil
  světlý rámeček.

## 7. Struktura UI

```text
NakamichiMainWindow (QMainWindow)
└── centrální widget (QVBoxLayout, marginy 0)
    ├── app bar           : logo · název/podtitul · stavový chip · téma · jazyk
    ├── taby              : [Import a analýza] [Export do DSP]   (Ctrl+1 / Ctrl+2)
    ├── lišta kanálů      : chipy kanálů (scrollovatelné) · přidat / upravit / smazat
    ├── view_stack (QStackedWidget)
    │   ├── analyze_scroll ── page_analyze (max. šířka 1280, vycentrováno)
    │   │     ├── card_file   (drop zóna, procházet, hromadný import)
    │   │     ├── card_graph  (EQCurveWidget + tooltipy)
    │   │     └── card_table  (M3 tabulka + štítek statistik + prázdný stav)
    │   └── write_scroll ──── page_write (dva sloupce ≥ 1080 px, pod tím pod sebou)
    │         ├── vlevo : parametry DSP · způsob zápisu
    │         └── vpravo: spuštění automatizace · kalibrace mřížky (skrytá v režimu klávesnice)
    └── stavový footer    : progress bar + procenta + stavový banner
```

- Každý pohled je `QScrollArea`; okno drží jednu velikost (výchozí 1180×860)
  místo přeskakování šířek při změně pohledu.
- `_set_view(idx)` používají taby **i** zkratky `Ctrl+1`/`Ctrl+2`.
- `EQCurveWidget.paintEvent()` kreslí: zaoblený povrch → mřížku dB (0 dB
  zvýrazněno) → frekvenční mřížku → gradientovou výplň → křivku 2,4 px →
  tečky pásem s popisky `#n` → tooltip s Fc/Gain/Q.
- Soubory lze přetáhnout na okno: jeden `.txt` se načte do aktivního kanálu,
  více souborů projde párováním hromadného importu.
- Zapínání/vypínání se soustředí do `check_ready()` (potřeba filtry; v režimu
  myši i platnou kalibraci) a `_on_mode_toggled()` (kalibrační karta ↔ řádek
  TAB).

## 8. Souběžnost

Obě dlouhé operace běží v **`QThread` workerech**, aby UI zůstalo
responzivní; komunikace je výhradně signál → slot (worker nikdy neosahuje
widgety přímo):

### `CalibrationWorker`

```text
step_updated(int, str, str)      → index kroku, souřadnice, barva
countdown_updated(str, str)      → text stavové konzole, barva
calibration_finished(list[Point])→ 4 nahrané body
calibration_failed(str)          → chybová hláška
```

Průběh: 4 × (odpočet 3 s → odečet `pyautogui.position()` → pípnutí → 1 s
klidu).

### `AutomationWorker`

```text
status_updated(str, str)   → stavová konzole + odznak
progress_updated(float)    → průběh (0–100)
macro_finished(str)        → hláška o úspěchu + dvojité pípnutí
macro_failed(str)          → hláška o chybě / failsafe
```

Konstruktor dostává neměnnou snímku všeho, co potřebuje (profily, režim,
pořadí, prodlevu, max_filters, use_comma, kalibrační body, způsob mazání,
příznak enter, zamčení osy, příznak asistenta, tab mode, odpočet) — UI lze
bezpečně zamknout, než worker doběhne.

Cyklus v režimu myši pro každé pásmo: `moveTo(0.15 s)` → klik → mazání
(`ctrl+a`+`backspace` / dvojklik / nic) → `write(hodnota)` → *prodleva* →
volitelně `ENTER`. Cyklus v režimu klávesnice: `write(hodnota)` → *prodleva* →
`TAB` → *prodleva*. `pyautogui.FailSafeException` se zachytí a nahlásí jako
přerušený běh.

Po dobu běhu workera jsou vypnutá tlačítka spuštění, kalibrace a jazykové
combo; obnovují se v handlerech dokončení/chyby.

## 9. Perzistence

| Úložiště | Obsah |
|---|---|
| `~/.config/nakamichi_dsp/config.json` | profily, filtry, zkratky, kalibrace + schéma, všechna nastavení včetně jazyka |
| `QSettings("Studio", "NakamichiDSP")` | geometrie okna, poslední aktivní pohled |

`config.json` se zapíše přes `save_config()` při každé významné změně i při
zavření okna; při startu se načte jednou v `_load_config()` (ještě před stavbou
UI — hodnoty skončí v `self._pending_settings` a použije je
`_apply_pending_settings()` po vytvoření widgetů).

**Verzování schématu:** kalibrace se přijme, jen pokud
`calibration_scheme == "first_last_max"` a existují přesně 4 body. Starší
kalibrace (rozpětí sousedních pásem, F1→F2) mají jinou sémantiku a zapsaly by
pásma na špatné pozice — proto se vědomě zahodí a UI ukáže *Nekalibrováno*.

## 10. Platformní specifika

- **Práva administrátora na Windows:** `main()` nejdřív volá
  `_relaunch_as_admin()`. Pokud proces není elevovaný, přepustí se přes
  `ShellExecuteW(…, "runas", …)` s příponou `--admin-elevated` a skončí.
  Příznak (plus rozližení `sys.frozen` pro zmrazenou verzi) zaručuje, že
  relaunch nikdy neudělá smyčku; odmítnutá UAC výzva jen pokračuje bez práv.
  Na jiných platformách jsou obě funkce no-op.
- **Ikona:** `_apply_app_icon()` hledá `assets/Rew2DSP_logo.png` vůči
  `sys._MEIPASS` (zmrazená verze), jinak vedle skriptu — stejný kód tedy
  funguje ze zdrojů i z one-file exe.
- **Zvuk:** `winsound`, kde je k dispozici, jinak BEL zapsaný na stdout.

## 11. Tok dat od začátku do konce

```text
REW .txt ──parse_rew_text──▶ FilterDict[] ──▶ ChannelProfile.filters
                                   │
       ┌───────────────────────────┼──────────────────────────────┐
       ▼                           ▼                              ▼
EQCurveWidget            štítek statistik / tabulka   config.json (uloženo)
(calculate_eq_response)                             │
                                                    ▼
                                   ┌── Režim B: calculate_mouse_grid(calib, …)
                                   │        └─▶ pixely pro každé pásmo
                                   │
                                   └── Režim A: generate_keyboard_sequence(…)
                                            └─▶ plochý seznam řetězců
                                                    │
                                                    ▼
                                          AutomationWorker (QThread)
                                            pyautogui click / write / TAB
                                                    │
                                                    ▼
                                            okno DSP softwaru
```

## 12. Designová rozhodnutí

| Rozhodnutí | Proč |
|---|---|
| Jednosouborový zdroj | Aplikace je jeden sourodý celek; dělení by přidalo import boilerplate bez zpětného užitku |
| Hodnoty filtrů jako **řetězce** | Vkládají se doslova do jiného programu; na float se převádí jen pro křivku a statistiky |
| Kanonické **kódy** combo boxů | Brání přeloženým popiskům vniknout do logiky; umožňuje bezpečné přepnutí jazyka |
| Celořádková mřížka myši | Drží chybu kliku v mezích místo aby se sčítala přes 31 pásem |
| Doplněná klávesnicová sekvence | Matrice DSP má vždy `max_filters` polí; doplnění brání posunu hodnot |
| Verzování schématu kalibrace | Tichá migrace staré kalibrace by zapsala špatné hodnoty — raději jedno nutné překalibrování |
| `QThread` + signály | Jediný bezpečný způsob, jak sahat na widgety; UI zůstává responzivní při zápisu více kanálů |
| Failsafe ponechán zapnutý (`pyautogui.FAILSAFE = True`) | Makro píšící do živého DSP je přesně ten případ, kdy panické zastavení musí vždy fungovat |

Viz také: [Uživatelský manuál](user-guide.cs.md) · [Vývoj](development.cs.md) ·
[README](../README.cs.md)
