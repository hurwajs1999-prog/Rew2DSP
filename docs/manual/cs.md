# Rew2DSP 2.0.0 — uživatelský manuál (CZ)

Rew2DSP převádí export parametrické ekvalizace z **Room EQ Wizard (REW)** do
Nakamichi DSP editoru. Umí zapsat jeden aktivní profil nebo postupně všechny
kanály, včetně automatického přepínání kanálů v režimu myši.

> Tato příručka je pro Windows verzi 2.0.0. Konfigurace zůstává kompatibilní
> s původní Python/PyQt6 aplikací.

## 1. Co aplikace dělá

1. Načte REW export (`*.txt`) a vytáhne z něj filtry (Freq, Gain, Q).
2. Zobrazí EQ křivku, tabulku pásem a statistiky.
3. Podle nastavení a kalibrace zapíše hodnoty do DSP editoru:
   - **myší** – kliká na pole a přepisuje hodnoty,
   - **klávesnicí** – posílá hodnoty a TAB/ENTER.
4. U hromadného zápisu může automaticky přepínat kanály v DSP.

Aplikace **needituje** původní Python projekt. Používá vlastní config
`~/.config/rew2dsp/config.json`; existující config z původní Python aplikace
při prvním startu jednorázově zkopíruje. Před prvním zápisem vytvoří záložní
soubor.

## 2. Požadavky a instalace

### Windows

- Windows 10 nebo 11 (64bit)
- WebView2 Runtime — na aktuálních Windows bývá předinstalovaný
- Pro instalaci nejsou potřeba práva správce

### Instalace

Použij jeden z artefaktů:

- **NSIS installer**: `Rew2DSP_2.0.0_x64-setup.exe`
  - nainstaluje se per-user do `%LOCALAPPDATA%\Rew2DSP`
  - vytvoří položku v nabídce Start a odinstalátor
- **Portable ZIP**: rozbal `Rew2DSP_2.0.0_portable.zip` a spusť
  `Rew2DSP.exe`

Installer ani portable verze není podepsaná certifikátem. Windows SmartScreen
může zobrazit upozornění — jde o lokální build, ne o podvržený soubor.

### První spuštění

Aplikace při startu požádá o **elevaci (UAC)**. Je to nutné, aby mohla posílat
vstup do DSP editoru, který může běžet jako správce (Windows UIPI). Pokud
elevaci odmítneš, zápis do elevovaného DSP nebude fungovat.

## 3. Rychlý start

1. Spusť Rew2DSP a nech aplikaci elevovat.
2. V DSP editoru otevři kanál, který chceš zapsat.
3. V Rew2DSP načti REW export pro aktivní kanál.
4. Zkontroluj **Parametry DSP** (max. filtry, pořadí, prodleva).
5. V režimu myši proveď **kalibraci mřížky** (4 body).
6. Klikni na **Zapsat aktivní profil**.
7. Pro více kanálů nastav pořadí/limit a spusť **Asistent: všechny kanály**.

## 4. Přehled rozhraní

### Horní lišta

- název a verze aplikace,
- stavový štítek (READY, WRITING, DONE, …),
- přepínač světlého/tmavého režimu,
- výběr jazyka **English / Čeština**.

### Taby

- **Import a analýza** — soubor, EQ křivka, tabulka a statistiky.
- **Export do DSP** — parametry zápisu, kalibrace a spuštění.

### Lišta kanálů

- jednotlivé profily (kanály) s počtem filtrů,
- číslo v malém štítku = pořadí zápisu,
- **Kanály:** maximální počet kanálů pro hromadný zápis,
- **Pořadí zápisu** — dialog s pořadím a šipkami,
- přidání / úprava / smazání kanálu.

### Patička

- stavová zpráva,
- ukazatel průběhu,
- verze aplikace,
- odkaz **Otevřít log**.

## 5. Kanály a profily

Každý kanál má:

- **název** (např. „Levý přední (FL)“),
- **zkratky / aliasy** pro hromadný import (např. `FL, FLT`),
- načtený REW soubor a filtry.

### Přidání a úprava

- **+** přidá nový kanál,
- **tužka** upraví název a zkratky,
- **koš** smaže kanál (poslední kanál smazat nelze).

Zkratky se používají při hromadném importu: soubor, jehož název obsahuje
některou zkratku, se přiřadí danému kanálu.

### Pořadí zápisu

Dialog **Pořadí zápisu** zobrazí všechny profily v pořadí, v jakém je bude
asistent zapisovat.

- Šipky ↑/↓ mění pořadí.
- Kanály bez filtrů se přeskočí.
- Počet zapsaných kanálů omezí pole **Kanály:**.
  - `0` / prázdné = všechny kanály s filtry,
  - například `2` = první dva kanály v pořadí.

Pořadí a limit se ukládají do konfigurace.

## 6. Import a analýza

### Jeden soubor

1. Vyber aktivní kanál.
2. Klikni na **Procházet…**.
3. Vyber REW export `*.txt`.

### Hromadný import

1. Klikni na **Hromadný import…**.
2. Vyber více souborů najednou.
3. Aplikace je přiřadí podle názvu a zkratek kanálů.
4. Po importu se zobrazí souhrn: načtené, přiřazené a nepřiřazené soubory.

### Drag & drop

Soubory `*.txt` můžeš přetáhnout přímo do okna aplikace. Jeden soubor se
načte do aktivního kanálu, více souborů spustí hromadný import.

### EQ křivka a tabulka

- Graf zobrazuje frekvenční odezvu 20 Hz – 20 kHz.
- Po najetí na bod se zobrazí tooltip s Freq, Gain a Q.
- Tabulka obsahuje pásma, frekvenci, gain, Q a stav.
- Statistiky ukazují počet pásem, rozsah a min/max gain.

## 7. Parametry DSP

| Položka | Význam |
|---|---|
| **Max. počet filtrů (1–31)** | Kolik pásem DSP má; chybějící pásma se doplní `20 Hz / Q 1 / 0 dB`. |
| **Pořadí zadávání** | `Frekvence → Q → Gain` nebo `Frekvence → Gain → Q`. |
| **Prodleva / pauza (ms)** | Pauza mezi hodnotami (10–500 ms). |
| **Prodleva před zápisem kanálu (s)** | Countdown před každým kanálem (3–10 s). |
| **Způsob zápisu** | Myš (fyzické klikání) nebo klávesnice (TAB). |
| **Mazání hodnoty** | CTRL+A + Backspace, dvojklik, nebo nic. |
| **Desetinná čárka** | Převést `.` na `,` pro české Windows. |
| **ENTER po každé hodnotě** | Po zápisu stiskne Enter. |
| **Zamknout osu** | Zabrání uhýbání myši při vertikálním/horizontálním pohybu. |

V režimu klávesnice se používají jen TAB sekvence; kalibrace myši se nevyužívá.

## 8. Kalibrace

Kalibrace se dělá v záložce **Export do DSP**.

### 8.1 Kalibrace mřížky (4 body)

Nutná pro režim **myši**. Potřebuješ 4 body:

1. Frekvence 1. pásma
2. Q 1. pásma
3. Gain 1. pásma
4. Frekvence posledního pásma (`max_filters`)

Postup:

1. Klikni na **Spustit kalibraci myši (4 body)**.
2. U každého bodu najeď myší na odpovídající pole v DSP.
3. Nehýbej myší, dokud nezapípá a neuloží se pozice.
4. Po 4. bodu se kalibrace uloží.

Kalibrace se používá pro výpočet pozic všech pásem. Pokud se změní DPI,
rozlišení nebo se výrazně změní okno DSP, kalibraci zopakuj.

### 8.2 Kalibrace přepínání kanálů

Nutná jen pro **automatické přepínání kanálů** v režimu myši.

1. V záložce **Export do DSP** zapni
   **Přepínat kanály v DSP automaticky**.
2. Klikni na **Zkalibrovat přepínání kanálů (N)**.
3. Postupně najeď na přepínač 1. kanálu, 2. kanálu… v DSP.
4. Každá pozice se zaznamená po 3 s.

Počet `N` odpovídá počtu kanálů, které se mají zapsat (pořadí + limit).
Kalibrace se ukládá jako pozice přepínačů; po změně DPI nebo přesunu okna DSP
ji zopakuj.

## 9. Zápis do DSP

### 9.1 Aktivní profil

- Tlačítko **Zapsat aktivní profil** nebo `Ctrl+Enter`.
- Zapíše jen aktuálně vybraný kanál.
- V režimu myši musí být hotová kalibrace mřížky.

### 9.2 Asistent: všechny kanály

- Tlačítko **Asistent: všechny kanály** nebo `Ctrl+Shift+Enter`.
- Použije pořadí a limit z horní lišty.
- Před každým kanálem proběhne countdown.
- V režimu myši s automatickým přepínáním aplikace klikne na zkalibrovaný
  přepínač kanálu a pak zapisuje filtry.
- V režimu klávesnice je potřeba kanál v DSP přepnout ručně během countdownu.
- Po dokončení se zobrazí **HOTOVO** a 100 %.

### 9.3 Stop a failsafe

- **Esc** nebo tlačítko **Zastavit automatizaci** zápis přeruší.
- **Failsafe**: během zápisu trhni myší do libovolného rohu obrazovky.
  Aplikace se zastaví a zobrazí „Přerušeno“.

### 9.4 Průběh

Patička ukazuje stav a procenta. Během zápisu se v tabulce/statusu zobrazuje
aktuální kanál, pásmo a hodnoty.

## 10. Logy a diagnostika

Aplikace zapisuje lokální log:

```text
~/.config/rew2dsp/logs/rew2dsp.log
```

Na Windows:

```text
C:\Users\<uživatel>\.config\rew2dsp\logs\rew2dsp.log
```

- Log se při 5 MB přesune na `rew2dsp.log.1`.
- Obsahuje start, načtení/uložení configu, kalibraci, zápis, chyby a paniky.
- Odkaz **Otevřít log** v patičce otevře složku s logem.
- Pracovní log workeru je `worker.log` ve stejné složce jako config.

Log zůstává pouze na tvém PC.

## 11. Config, záloha a kompatibilita

Rew2DSP používá vlastní config:

```text
~/.config/rew2dsp/config.json
```

Na Windows:

```text
C:\Users\<uživatel>\.config\rew2dsp\config.json
```

Při prvním startu se existující config z původní Python aplikace automaticky
zkopíruje do nové složky. Původní složka zůstává beze změny, takže Python a Rust
aplikace mají po migraci oddělené configy. JSON schéma zůstává kompatibilní.

- Před prvním zápisem vznikne `config.json.python-backup`.
- Config obsahuje profily, filtry, tagy, nastavení, kalibrační body a geometrii
  okna.
- Nová pole (pořadí, limit, automatické přepínání, kalibrace přepínačů) Python
  aplikace ignoruje; při uložení v Pythonu je může zahodit.
- Pokud config nejde načíst, aplikace nabídne výchozí nastavení a zobrazí
  varování.

## 12. Klávesové zkratky

| Zkratka | Akce |
|---|---|
| `Ctrl+1` | Import a analýza |
| `Ctrl+2` | Export do DSP |
| `Ctrl+Enter` | Zapsat aktivní profil |
| `Ctrl+Shift+Enter` | Asistent: všechny kanály |
| `Ctrl+Shift+C` | Spustit kalibraci myši |
| `Esc` | Zastavit automatizaci |

## 13. Řešení problémů

| Problém | Řešení |
|---|---|
| Aplikace se nechce elevovat | Spusť ji ručně „Jako správce“; UAC nesmí být zablokované. |
| Zápis do DSP nic nedělá | Ověř, že DSP je v popředí a běží se stejnou/elevovanou integritou. |
| Hodnoty padají do špatných polí | Zopakuj kalibraci mřížky; zkontroluj DPI a pozici okna DSP. |
| Automatické přepínání nereaguje | Zapni ho, zkalibruj přepínače a zkontroluj počet `N`. |
| Po změně DPI se rozbije layout | Restartuj aplikaci; zopakuj kalibraci. |
| WebView2 chybí | Nainstaluj WebView2 Runtime (nebo použij offline installer). |
| SmartScreen varuje u installeru | Installer není podepsaný; povol spuštění jen pokud soubor pochází z tvého buildu. |
| Config se nenačetl | Zkontroluj JSON a použij `config.json.python-backup`. |
| Potřebuji zjistit příčinu | Otevři `rew2dsp.log` a `worker.log`. |

## 14. Omezení

- Automatické přepínání kanálů je jen v režimu **myši**.
- Režim klávesnice vyžaduje ruční přepnutí kanálu v DSP.
- Po změně DPI, rozlišení nebo pozice/velikosti DSP okna je potřeba
  rekalibrovat.
- Beep výstup nebyl akusticky ověřen ve VM.
- Linux/mobile backend je mock; reálný vstup je Windows-only.

## 15. Odinstalace a aktualizace

- **NSIS**: Nastavení → Aplikace → Rew2DSP → Odinstalovat, nebo
  `%LOCALAPPDATA%\Rew2DSP\uninstall.exe`.
- **Portable**: stačí smazat rozbalenou složku.
- Config a logy zůstávají v `~/.config/rew2dsp` a při odinstalaci se
  nemažou; legacy config původní Python aplikace zůstává ve své staré složce. Zálohu lze obnovit z `config.json.python-backup`.

## 16. Kde najít další informace

- [Release 2.0.0](../porting/RELEASE-2.0.0.md)
- [Parita a stav](../porting/PARITY.md)
- [Windows E2E a důkazy](../porting/WINDOWS-E2E.md)
- [Progress](../../PROGRESS.md)
