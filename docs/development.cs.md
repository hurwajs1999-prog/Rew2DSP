# Rew2DSP — Vývoj a build

[🇬🇧 English version](development.md) · 🇨🇿 Česká verze

Jak Rew2DSP spustit, upravit, otestovat a vydat.

- [1. Prostředí](#1-prostředí)
- [2. Spuštění ze zdrojů](#2-spuštění-ze-zdrojů)
- [3. Konvence kódu](#3-konvence-kódu)
- [4. Recepty na běžné změny](#4-recepty-na-běžné-změny)
- [5. Testování](#5-testování)
- [6. Sestavení Windows spustitelného souboru](#6-sestavení-windows-sputitelného-souboru)
- [7. Checklist pro vydání](#7-checklist-pro-vydání)
- [8. Práce s gitem](#8-práce-s-gitem)

---

## 1. Prostředí

- **Python 3.10+** (doporučeno 3.11/3.12)
- OS: Windows 10/11 je primární cíl (automatizace + UAC elevace +
  `winsound`). Linux/macOS fungují pro analýzu a vývoj.
- Virtuální prostředí drží PyQt6/pyautogui mimo systémový interpretér.

```bash
git clone <url-repo>.git
cd Rew2DSP

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
# jen pro balení:
pip install pyinstaller
```

## 2. Spuštění ze zdrojů

```bash
python Rew2DSP.py
```

Užitečné přepínače pro ladění:

```bash
QT_DEBUG_PLUGINS=1 python Rew2DSP.py   # problémy s Qt pluginy
python -X dev Rew2DSP.py               # režim vývojového upozorňování
```

Poznámky:

- Na Windows se aplikace hned ptá na **práva administrátora** (přepustí se
  přes `--admin-elevated`). Pro ladění elevaci dočasně vypnete návratovou
  hodnotou `False` v `_relaunch_as_admin()`.
- Bez `pyautogui` se aplikace spustí a ve stavové konzoli ukáže varování;
  nefunguje jen automatizace.
- Konfigurace se zapisuje do `~/.config/nakamichi_dsp/config.json` — smažte
  ji pro čistý stav mezi testovacími běhy.

## 3. Konvence kódu

Soubor je jeden modul s jasně oddělenými sekcemi (oddělovače
`### === SEKCE ===`). Držte se toho, co už v kódě je:

| Pravidlo | Detail |
|---|---|
| **Barvy** | Nikdy nehardkóduj barvu — používej `ui_theme.c('role')` (nebo legacy proxy `COLORS['…']`). Nové role patří do `ui/theme.py`. |
| **Widgety** | Skládej obrazovky z `ui/widgets` (`M3Button`, `SectionCard`, `M3Chip`, `M3TextField`, …), ne z holých Qt widgetů. |
| **Styly** | Žádný inline `setStyleSheet`. Styluj přes object names / dynamické vlastnosti v `ui/stylesheet.py`. |
| **Překlady** | Každý viditelný český řetězec je zabalený v `_t("…")` nebo `_tf("…", …)` a má záznam v `STRINGS`. |
| **Combo boxy** | Ukládejte kanonické kódy přes `addItem(label, data)` a čtěte `currentData()`; nikdy neporovnávejte `currentText()`. |
| **Logika vs. UI** | Cokoliv, co nesahá na widgety, patří do sekce čisté logiky (sekce 8 v mapování vrstev). |
| **Vlákna** | Z `QThread` nikdy nesahejte na widgety — odešlete signál a ošetřete ho ve slotu. |
| **Řetězce jako hodnoty** | Hodnoty filtrů zůstávají řetězci, dokud se skutečně neparsují (křivka/statistiky) nebo nepíší (automatizace). |
| **Dokumentace** | Viditelné funkce patří do `docs/user-guide.md` + `.cs.md`; změny chování/architektury do `docs/architecture.md` + `.cs.md`. |

## 4. Recepty na běžné změny

### 4.1 Přidat nový přeložitelný řetězec

```python
# 1) použijte ho s českým zdrojovým textem jako klíčem
self.lbl.setText(_t("Nový popisek"))

# 2) přidejte anglický překlad do STRINGS
"Nový_popisek": "New label",
```

Pro parametry použijte `_tf("Kanál {name} je hotov", name=…)`. Po přidání
klíče ověřte oba jazyky (přepnutím combo boxu — okno se přestaví).

### 4.2 Přidat widget do karty

Karty se staví v `_build_analyze_view()` / `_build_write_view()` pomocí kitu
`ui/widgets`:

```python
card = SectionCard(_t("Moje karta"), icon_name="tune")
self.spin_example = M3SpinBox()
self.spin_example.setRange(0, 100)
card.body.addLayout(self._labeled(_t("Popisek"), self.spin_example))
left_column.addWidget(card)
```

### 4.3 Přidat novou čistou funkci

Dejte ji do sekce čisté byznys logiky, bez Qt, s type hinty a s dokumentací
okrajových případů v docstringu. Kostra:

```python
def my_calc(values: List[str], scale: float = 1.0) -> List[float]:
    """…"""
    return [float(v) * scale for v in values]
```

### 4.4 Podpora jiného DSP rozvržení

- **Režim myši:** kalibrace si mřížku odvozuje ze 4 bodů, takže většina
  rozvržení funguje bez zásahu; `calculate_mouse_grid()` upravte jen pokud
  sloupce nejsou `Frekvence | Q | Zisk`.
- **Režim klávesnice:** upravte `generate_keyboard_sequence()` (pořadí hodnot
  přichází z `order`, procházení z `tab_mode`).

### 4.5 Změna tématu nebo akcentu

Uprav palety v `ui/theme.py` (`_DARK` / `_LIGHT`). Stavové vrstvy, disabled
odstíny, výplň grafu i celý QSS se odvozují, takže na nový akcent stačí dvě
základní barvy. Pak zkontroluj oba režimy (přepínač v horní liště) v obou
pohledech.

### 4.6 Přidání ikony

Vlož SVG z Material Symbols do `assets/icons/<nazev>.svg` a volej
`icons.icon("<nazev>", barva, velikost)`. Žádný build krok — soubory se
balí přes `datas=[('assets', 'assets')]`.

## 5. Testování

### 5.1 Unit testy čisté logiky

Čisté funkce nepotřebují display server, takže stačí obyčejný `pytest`:

```bash
pip install pytest
```

```python
# test_rew.py
from Rew2DSP import parse_rew_text, calculate_eq_response_curve, \
    generate_keyboard_sequence, match_batch_target, ChannelProfile

SAMPLE = """
Filter 1: ON  Fc 63.2 Hz  Gain -4.5 dB  Q 1.40
Filter 2: ON  Fc 1000 Hz  Gain +2 dB  Q 0.90
Filter 3: OFF Fc 8000 Hz  Gain None  Q None
"""

def test_parse_counts_enabled_only():
    f = parse_rew_text(SAMPLE)
    assert len(f) == 2                     # OFF filtry se vyhodí
    assert f[0]["freq"] == "63.2"
    assert f[1]["gain"] == "2"             # úvodní '+' odstraněno

def test_curve_flat_without_filters():
    curve = calculate_eq_response_curve([])
    assert all(abs(db) < 1e-9 for _, db in curve)

def test_keyboard_sequence_pads_to_max():
    seq = generate_keyboard_sequence(parse_rew_text(SAMPLE), 4)
    assert len(seq) == 4 * 3               # 4 pásma × 3 hodnoty
    assert seq[-3:] == ["20", "1", "0"]    # doplněné výchozí hodnoty

def test_bulk_import_prefers_tags():
    profs = [ChannelProfile("Levý přední", tags=["FLT"]),
             ChannelProfile("Pravý přední", tags=["FRT"])]
    assert match_batch_target("x_FLT_v2.txt", profs) == 0
```

> ⚠️ Import `Rew2DSP` spouští kód na úrovni modulu (sestavení stylu), ale
> **ne** `main()` — nevytváří se `QApplication`, takže testy zůstávají
> bezhlavé (headless).

### 5.2 Manuální checklist (před každým vydáním)

- [ ] Čistá konfigurace (smazaný `config.json`) startuje se 6 výchozími kanály
- [ ] Načtení jednoho souboru, hromadný import (zkratky → vzory → záloha)
      a souhrnné okno
- [ ] EQ křivka a statistiky se přepočítávají na kanál
- [ ] Přepnutí jazyka EN ↔ CS přestaví okno se všemi přeloženými popisky
- [ ] Kalibrace myši: 4 kroky, pípnutí, souřadnice v krabičkách, odemčení
      tlačítek
- [ ] Zápis myší do reálného DSP: hodnoty padají do správných polí při vašem
      nastavení prodlevy
- [ ] Zápis klávesnicí: oba režimy TAB pokryjí celou matici (zkontrolujte
      poslední pásmo!)
- [ ] Asistent: odpočet → výzva k přepnutí → další kanál → finální pípnutí
- [ ] Failsafe: myš do rohu obrazovky zastaví běh a ukáže *Přerušeno*
- [ ] Varování o počtu filtrů se ukáže, když profil překročí *Max. filtrů*
- [ ] `pyinstaller Rew2DSP.spec` vyrobí funkční `dist/Rew2DSP.exe` s ikonou
      a assets

## 6. Sestavení Windows spustitelného souboru

```bash
pip install pyinstaller
pyinstaller Rew2DSP.spec          # nebo: pyinstaller --clean Rew2DSP.spec
```

| Nastavení | Hodnota | Význam |
|---|---|---|
| `datas` | `[('assets', 'assets')]` | vkládá logo vedle vstupního bodu |
| `console` | `False` | okenní aplikace, bez terminálu |
| `icon` | `assets/Rew2DSP_logo.ico` | ikona exe |
| `upx` | `True` | komprese (vypněte, když vadí antivirové hlášky) |
| `name` | `Rew2DSP` | `dist/Rew2DSP.exe` |

Build čte ikonu za běhu přes `sys._MEIPASS`, takže stejná `_apply_app_icon()`
funguje ve vývojovém i zmrazeném režimu. Pokud `assets/` přejmenujete,
upravte cestu v `.spec` i v `_apply_app_icon()`.

## 7. Checklist pro vydání

1. Prošly všechny manuální testy výše.
2. `requirements.txt` odpovídá realitě.
3. Dokumentace je aktualizovaná (oba jazyky) a odkazy v `README.md` /
   `README.cs.md` fungují.
4. Poznámky k verzi jsou hotové (tag na commit, např. `v1.2.0`).
5. Sestavte `.exe` a otestujte ho na čistém stroji (bez Pythonu) — zvláště
   UAC výzvu a vložené assets.

## 8. Práce s gitem

- Větev: `master` je pracovní větev; na větší změny používejte krátké
  feature větve (`feature/…`, `fix/…`).
- Commit zprávy: infinitiv, souhrnná řádek ≤ 72 znaků, volné tělo vysvětlující
  *proč* (držte styl z existující historie, např.
  `Add per-channel tag/alias matching for bulk import`).
- Dokumentace patří do stejného PR jako kód, který popisuje.

Viz také: [Uživatelský manuál](user-guide.cs.md) ·
[Architektura](architecture.cs.md) · [Příspěvky](../CONTRIBUTING.md)
