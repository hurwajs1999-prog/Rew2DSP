<p align="center">
  <img src="assets/Rew2DSP_logo.png" alt="Rew2DSP logo" width="160">
</p>

<h1 align="center">Rew2DSP</h1>

<p align="center">
  <strong>Z exportů Room EQ Wizard udělejte nastavení DSP — automaticky.</strong><br>
  Načtěte REW soubory po kanálech, zkontrolujte EQ křivky a nechte aplikaci,
  aby hodnoty do DSP softwaru opsala za vás.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="GUI" src="https://img.shields.io/badge/GUI-PyQt6-41cd52?logo=qt&logoColor=white">
  <img alt="Automation" src="https://img.shields.io/badge/automation-pyautogui-FF5722">
  <img alt="License" src="https://img.shields.io/badge/license-GPLv3-blue">
  <img alt="i18n" src="https://img.shields.io/badge/i18n-EN%20%7C%20CS-blue">
</p>

<p align="center">
  🇨🇿 Český README · <a href="README.md">🇬🇧 English README</a>
</p>

---

## Obsah

- [Co program dělá](#co-program-dělá)
- [Screenshoty](#screenshoty)
- [Hlavní funkce](#hlavní-funkce)
- [Jak to funguje](#jak-to-funguje)
- [Instalace](#instalace)
- [Rychlý start](#rychlý-start)
- [Sestavení Windows .exe](#sestavení-windows-exe)
- [Klávesové zkratky](#klávesové-zkratky)
- [Konfigurační soubor](#konfigurační-soubor)
- [Bezpečnost](#bezpečnost)
- [Struktura projektu](#struktura-projektu)
- [Dokumentace](#dokumentace)
- [Licence](#licence)

---

## Co program dělá

**Rew2DSP** je desktopový nástroj pro ladění DSP v automobilech. Propojuje dva
světy:

1. **Analýza** — z [Room EQ Wizard](https://www.roomeqwizard.com/) vyexportujete
   parametrické EQ filtry (jeden `.txt` soubor na reproduktor/kanál) a Rew2DSP
   je načte, zobrazí interaktivní EQ křivku a tabulku pásem se statistikami.
2. **Export** — aplikace pak *sama ovládne myš a klávesnici* a hodnoty do DSP
   softwaru (cíleno na editor Nakamichi DSP) postupně napíše — pásmo po pásmu,
   kanál po kanálu — místo abyste desítky čísel zadávali ručně.

Vše běží lokálně, žádné soubory neopouštějí váš počítač.

## Screenshoty

| Import a analýza | Export do DSP |
|---|---|
| ![Import a analýza — tmavé](docs/images/ui-dark-import.png) | ![Export do DSP — tmavé](docs/images/ui-dark-write.png) |
| ![Import a analýza — světlé](docs/images/ui-light-import.png) | ![Export do DSP — světlé](docs/images/ui-light-write.png) |

Rozhraní používá **Material 3** (fialový akcent), v horní liště přepíná
**tmavý a světlý režim** a všechny ovládací prvky jsou dostupné klávesnicí.

## Hlavní funkce

| Oblast | Funkce |
|---|---|
| **Kanály** | Neomezený počet profilů kanálů (6 výchozích: FL, FR, RL, RR, Center, SW), přidání / úprava / mazání, **zkratky/aliasy** pro kanály |
| **Import** | Načtení jednoho souboru, **drag & drop** nebo **hromadný import** — soubory se párují podle zkratek, pak podle pevných vzorů (FL/FR/RL/RR/C/SW, klíčová slova CZ+EN), pak na první volný kanál |
| **Analýza** | Vektorová EQ křivka na logaritmické ose 20 Hz – 20 kHz (−18…+12 dB), tabulka pásem se statistikou rozsahu a zisku |
| **Parametry DSP** | Max. filtrů **1–31**, pořadí `Frekvence → Q → Zisk` nebo `Frekvence → Zisk → Q`, prodleva na hodnotu 10–500 ms |
| **Režim zápisu B (myš)** | Fyzické klikání do mřížky DSP — **kalibrace myši na 4 body** (F1, Q1, G1, poslední pásmo) s roztečí počítanou přes celou tabulku, volitelné zamčení osy |
| **Režim zápisu A (klávesnice)** | Čisté procházení `TAB` — *po filtrech* (F1→Q1→G1) nebo *po řadách* (Freq1→Freq2→…) |
| **Formát** | Desetinná **čárka** pro CZ Windows, volitelný `ENTER` po každé hodnotě, tři způsoby mazání pole |
| **Asistent** | Zápis všech kanálů za sebou, s odpočtem a hláškou „přepněte kanál v Nakamichi DSP“ mezi kanály |
| **UX** | Design **Material 3**, **světlé/tmavé téma**, ovládání klávesnicí, stavový banner a snackbar, zvuková pípnutí, **nouzové zastavení**, rozhraní EN/CZ |
| **Platforma** | Automatické vyžádání práv administrátora na Windows (jeden relaunch s ochranou proti smyčce), one-file build přes PyInstaller |

## Jak to funguje

```text
 REW export (.txt)          Rew2DSP                    DSP software
┌──────────────────┐   ┌──────────────────────┐   ┌──────────────────────┐
│ Filter 1: ON     │   │ 1. Import a analýza  │   │  Mřížka polí / TAB   │
│  Fc 63.2 Hz      │──▶│    • EQ křivka        │──▶│                      │
│  Gain -4.5 dB    │   │    • tabulka pásem    │   │  klikání myší nebo   │
│  Q 1.40          │   │ 2. Export do DSP      │   │  klávesnice + TAB    │
│ Filter 2: …      │   │    • kalibrace myši   │   └──────────────────────┘
└──────────────────┘   │    • zápis profilu /  │
                       │      asistent (vše)   │
                       └──────────────────────┘
```

1. **Import a analýza** (`Ctrl+1`) — načtěte REW `.txt` soubory pro aktivní
   kanál (nebo hromadně pro všechny), zkontrolujte křivku a tabulku.
2. **Export do DSP** (`Ctrl+2`) — nastavte parametry DSP, zkalibruujte myš
   (jen režim B), zaostřete DSP software a stiskněte **Zapsat aktivní profil**
   nebo **Asistent: vše**, mezi kanály potvrďte přepnutí.

Kalibrace měří rozteč polí DSP z **prvního a posledního pásma**, takže malá
chyba kliku se už nesčítá přes celý řádek.

## Instalace

Požadavky: **Python 3.10+**, desktopové prostředí (doporučeno Windows —
automatizace myši/klávesnice míří na Windows DSP editor).

```bash
git clone <url-repo>.git
cd Rew2DSP

python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
python Rew2DSP.py
```

> **Poznámka:** mimo Windows potřebuje `pyautogui` zobrazovací server
> (X11/Wayland) a aplikace nemá zvuková pípnutí (`winsound` je pouze pro
> Windows) — funguje to, ale Windows jsou hlavní cílová platforma.

## Rychlý start

1. **Vyberte kanál** v liště *KANÁL* (výchozí: FL, FR, RL, RR, Center, SW),
   nebo **＋ Přidat** vytvořte vlastní (např. *Levý přední tweeter* se zkratkou
   `FLT`).
2. **Načtěte filtry** — *Procházet…* pro jeden soubor, *Hromadný import…* pro
   přiřazení více souborů najednou. Souhrnné okno ukáže, kam který soubor
   přiřadil.
3. **Zkontrolujte křivku** a tabulku pásem (rozsah frekvencí, min/max zisk).
4. Přepněte se na **Export do DSP**, nastavte *Max. filtrů*, pořadí a prodlevu.
5. **Zkalibrujte myš** (režim B): najeďte na `Frekvenci`, `Q` a `Zisk` 1. pásma
   a na `Frekvenci` **posledního** pásma — aplikace po odpočtu 3 s každý bod
   pípnutím zapíše. Myším nehýbejte!
6. Zaostřete DSP software a stiskněte **▶ ZAPSAT AKTIVNÍ PROFIL** (nebo
   **🎛️ ASISTENT: VŠECHNY** pro všechny kanály). Sledujte odpočty a podle
   výzvy přepínejte kanály.
7. **Nouzové zastavení:** trhněte myší do libovolného rohu obrazovky.

Podrobný návod ke všem možnostem: **[docs/user-guide.cs.md](docs/user-guide.cs.md)**.

## Sestavení Windows .exe

```bash
pip install pyinstaller
pyinstaller Rew2DSP.spec
```

Výstup: `dist/Rew2DSP.exe` — jednosouborové, okenní (bez konzole), s ikonou
aplikace a vloženým `assets/`. Soubor `.spec` je jediný zdroj pravdy pro build
(`datas=[('assets', 'assets')]`, `console=False`,
`icon=['assets/Rew2DSP_logo.ico']`).

## Klávesové zkratky

| Zkratka | Akce |
|---|---|
| `Ctrl+1` | Přepnutí na pohled **Import a analýza** |
| `Ctrl+2` | Přepnutí na pohled **Export do DSP** |
| Myš v rohu obrazovky | **Nouzové zastavení** běžícího makra (pyautogui failsafe) |

## Konfigurační soubor

Nastavení, kanály, filtry a kalibrace myši se ukládají automaticky:

| Co | Kde |
|---|---|
| Konfigurace aplikace (JSON) | `~/.config/nakamichi_dsp/config.json`<br>(Windows: `C:\Users\<vy>\.config\nakamichi_dsp\config.json`) |
| Geometrie okna + poslední pohled | `QSettings("Studio", "NakamichiDSP")`<br>(registry Windows: `HKCU\Software\Studio\NakamichiDSP`) |

Schéma `config.json` (zkráceně):

```jsonc
{
  "active_profile_idx": 0,
  "profiles": [
    { "name": "🚗 Levý přední (FL)", "file_path": "…/FL.txt",
      "filters": [ { "band": 1, "freq": "63.2", "gain": "-4.5", "q": "1.4", "enabled": true } ],
      "tags": ["FL"] }
  ],
  "calibration_points": [ {"x": 0, "y": 0}, "… 4 body …" ],
  "calibration_scheme": "first_last_max",
  "settings": {
    "lang": "cs", "max_filters": 31, "use_comma": false,
    "order": "freq_q_gain", "delay_ms": 100, "countdown_sec": 5,
    "nav_mode": "mouse", "tab_mode": "filters", "clear_mode": "ctrla",
    "enter_after": true, "lock_axis": true
  }
}
```

Smazání tohoto souboru vrátí aplikaci do továrního nastavení. Kalibrace
uložená ve starším schématu (`calibration_scheme` ≠ `first_last_max`) se
vědomě ignoruje — po aktualizaci jednou zkalibrujte znovu.

## Bezpečnost

- **pyautogui failsafe** je zapnutý vždy: trhněte myší do **libovolného rohu
  obrazovky** a běžící makro se okamžitě přeruší.
- Zápisu předchází **odpočet** (3–10 s, nastavitelný), abyste stihli zaostřit
  správné okno/kanál.
- Profily s více filtry než *Max. filtrů* vyvolají potvrzení a zapíše se jen
  prvních *N* filtrů.
- Relaunch pro UAC je chráněn příznakem `--admin-elevated`, takže nikdy
  neudělá smyčku.
- Žádný přístup k síti, žádná telemetrie — vše je lokální.

## Struktura projektu

```text
Rew2DSP/
├── Rew2DSP.py          # Vstupní bod: byznys logika, vlákna, automatizace
├── ui/                 # Material 3 kit (tokeny, widgety, stylesheet)
├── Rew2DSP.spec        # recept pro PyInstaller build
├── requirements.txt    # Závislosti pro běh
├── assets/
│   ├── fonts/          # Roboto (Regular / Medium / Bold)
│   ├── icons/          # Material Symbols (SVG)
│   └── Rew2DSP_logo.*  # Logo aplikace (SVG / PNG / ICO)
├── docs/               # Uživatelský manuál, architektura, vývoj (EN + CZ)
│   └── images/         # Screenshoty rozhraní
├── README.md           # Anglický README
├── README.cs.md        # Tento soubor
├── CONTRIBUTING.md
└── LICENSE             # GPL-3.0
```

## Dokumentace

| Dokument | EN | CZ |
|---|---|---|
| README | [README.md](README.md) | [README.cs.md](README.cs.md) |
| Uživatelský manuál | [docs/user-guide.md](docs/user-guide.md) | [docs/user-guide.cs.md](docs/user-guide.cs.md) |
| Architektura | [docs/architecture.md](docs/architecture.md) | [docs/architecture.cs.md](docs/architecture.cs.md) |
| Vývoj a build | [docs/development.md](docs/development.md) | [docs/development.cs.md](docs/development.cs.md) |
| Příspěvky do projektu | [CONTRIBUTING.md](CONTRIBUTING.md) | — |

## Licence

Distribuováno pod [GNU General Public License v3.0](LICENSE).

GPLv3 je vyžadována proto, že GUI staví na **PyQt6**, který je sám šířen pod
GPLv3 (nebo pod komerční licencí Riverbank). Pokud pro svůj fork potřebuješ
permisivní licenci, přepni GUI vrstvu na **PySide6** (LGPLv3) — autor pak může
projekt přelicencovat.

> **Prohlášení:** Rew2DSP automatizuje zadávání do cizího DSP softwaru
> simulací událostí myši/klávesnice. Používejte na vlastní nebezpečí a mějte
> vždy na paměti nouzové zastavení (myš v rohu obrazovky). „Nakamichi“ je
> ochranná známka příslušného vlastníka; tento projekt s ní není spojen.
