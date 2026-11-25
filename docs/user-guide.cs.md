# Rew2DSP — Uživatelský manuál

[🇬🇧 English guide](user-guide.md) · 🇨🇿 Český návod

Manuál prochází celý pracovní postup v Rew2DSP, od načtení REW souborů až po
zápis filtrů do DSP softwaru.

- [1. Přehled rozhraní](#1-přehled-rozhraní)
- [2. Kanály](#2-kanály)
- [3. Pohled: Import a analýza](#3-pohled-import-a-analýza)
- [4. Pohled: Export do DSP](#4-pohled-export-do-dsp)
- [5. Kalibrace myši (režim B)](#5-kalibrace-myši-režim-b)
- [6. Spuštění automatizace](#6-spuštění-automatizace)
- [7. Stavové odznaky a zvuky](#7-stavové-odznaky-a-zvuky)
- [8. Jazyk](#8-jazyk)
- [9. Řešení potíží a FAQ](#9-řešení-potíží-a-faq)
- [10. Návrat do továrního nastavení](#10-návrat-do-továrního-nastavení)

---

## 1. Přehled rozhraní

Okno je rozděleno do čtyř vodorovných pruhů:

| Pruh | Obsah |
|---|---|
| **Horní lišta** | Logo a název, **stavový chip**, přepínač světlého/tmavého režimu, jazyk (English / Čeština) |
| **Taby** | **Import a analýza** (`Ctrl+1`) a **Export do DSP** (`Ctrl+2`) |
| **Lišta kanálů** | Chipy kanálů (název + počet načtených filtrů), ikony **＋**, **✏️**, **🗑** |
| **Obsah** | Scrollovatelné karty vybraného pohledu |
| **Stavový footer** | Živý průběh, procenta a aktuální stavová zpráva — vždy viditelné |

Okno drží jednu velikost (už nepřeskakuje při změně pohledu) a pamatuje si
geometrii i poslední otevřený pohled mezi spuštěními. Pod 1080 px se oba
sloupce exportu poskládají pod sebe, takže nic není uříznuté.

**Stavový chip** (vpravo nahoře) vždy ukazuje aktuální stav, např.
`● PŘIPRAVENO`, `● IMPORT OK`, `● KALIBRACE`, `● ZKALIBROVÁNO`, `● ZAPISUJI`,
`● PŘEPNĚTE KANÁL`, `● BĚŽÍ`, `● HOTOVO`, `● PŘERUŠENO`.

Tlačítko **slunce / měsíc** přepíná tmavé a světlé téma Material 3; volba se
ukládá do `config.json`.

## 2. Kanály

**Kanál (profil)** = jeden reproduktor plus k němu načtené REW filtry. Výchozí
je šest kanálů:

- 🚗 Levý přední (FL), 🚗 Pravý přední (FR)
- 🔊 Levý zadní (RL), 🔊 Pravý zadní (RR)
- 📢 Středový (Center), 🔊 Subwoofer (SW)

Vlastních kanálů můžete mít libovolný počet (např. *Levý přední tweeter*,
*Pravý přední tweeter*, *Zadní plata*…).

### Zkratky / aliasy

Tlačítko **✏️ Upravit** otevře dialog se dvěma poli:

- **Název kanálu** — jak se kanál zobrazuje v celém rozhraní.
- **Zkratky / aliasy pro hromadný import** — zkratky oddělené čárkou, např.
  `FLT, TW`. Soubor, jehož název obsahuje zkratku jako **celé slovo**, se při
  hromadném importu přiřadí na tento kanál.

Porovnávání ignoruje velikost písmen i diakritiku a podtržítko, pomlčku i
mezeru bere jako oddělovač: zkratka `FLT` sedne na `FLT_levy.txt` a
`my-FLT-final.txt`, ale **ne** na `FLT2.txt`. Vítězí **nejdelší** shoda
(takže `FLT` předběhne `FL`).

### Mazání kanálů

Poslední zbývající kanál smazat nelze. U ostatních aplikace vyžadá potvrzení.

## 3. Pohled: Import a analýza

### Karta — REW soubor pro kanál

- Zobrazuje aktivní kanál a cestu k jeho načtenému souboru.
- **Procházet…** — načte jeden REW export (`.txt`) pro *aktivní* kanál.
- **📂 Hromadný import…** — vyberete libovolný počet souborů najednou, každý
  se přiřadí ke kanálu automaticky.

#### Pravidla párování při hromadném importu

1. **Zkratky kanálů** — hledá se celé slovo v názvu souboru proti zkratkám
   všech kanálů (nejdelší zkratka vyhrává).
2. **Pevné vzory** — `FL`, `FR`, `RL`, `RR`, `C/center`, `SW/sub` v názvu
   souboru v kombinaci s českými/anglickými klíčovými slovy v názvu kanálu
   (*levý přední / left front*, *pravý zadní / right rear*, *střed / center*,
   *subwoofer*…).
3. **Záloha** — první kanál, který zatím nemá načtené filtry.

Soubory, které nenašly kanál (nebo neobsahují žádné filtry), se v souhrnném
okně objeví pod *Nepřiřazeno*.

### Karta — Frekvenční odezva ekvalizéru

Vektorově kreslená EQ křivka na logaritmické ose (20 Hz – 20 kHz, −18…+12 dB):

- čára je součet odezev všech zapnutých peakových filtrů,
- tečky označují jednotlivá pásmo s popiskem `#číslo` (popisky se skryjí,
  když jsou pásma příliš blízko u sebe),
- linka 0 dB je zvýrazněná, výplň pod křivkou se směrem dolů rozpouští.

Křivka se přepočítá při každém načtení souboru nebo změně kanálu.

### Karta — Pásma ekvalizéru a statistiky

Tabulka `# Pásmo | Frekvence (Hz) | Zisk (dB) | Šířka (Q) | Stav` a štítek
se statistikou: počet pásem, rozsah frekvencí a minimální/maximální zisk.
Kladné zisky jsou zelené, záporné červené.

> **Poznámka k parsování:** čtou se jen řádky začínající `Filter N:`; položky
> označené v exportu jako `OFF`/`None` se **celé přeskakují**, proto tabulka
> vždy ukazuje jen zapnutá pásma.

## 4. Pohled: Export do DSP

### Karta — Parametry DSP hardware

| Nastavení | Rozsah / hodnoty | Význam |
|---|---|---|
| **Max. počet filtrů** | 1–31 | Kolik pásem má tabulka v DSP. Tvoří i rozpětí kalibrace myši. |
| **Pořadí zadávání** | `Frekvence → Q → Zisk` / `Frekvence → Zisk → Q` | V jakém pořadí se hodnoty píší |
| **Prodleva / pauza** | 10–500 ms (krok 10) | Pauza po **každé** napsané hodnotě — zvyšte ji, pokud DSP aplikace zapisuje znaky |

Pokud obsahuje profil **více filtrů** než *Max. filtrů*, aplikace před zápisem
varuje; zapíše se jen prvních *N* filtrů.

### Karta — Způsob zápisu & kalibrace

**🖱️ Režim B: Myš (fyzické klikání) — doporučeno**

- Pro každé načtené pásmo se myš přesune na políčka *Frekvence*, *Q* a *Zisk*
  v mřížce DSP, klikne, pole vymaže a napíše hodnotu.
- Vyžaduje jednorázovou **kalibraci na 4 body** (níže).
- **🔒 Zamknout osu** (ve výchozím stavu zapnuto) znehybňuje osu, která je
  méně důležitá, aby mírně nakloněná kalibrační linka neodbíhala od řádku.

**⌨️ Režim A: Klávesnice (pouze TAB sekvence)**

- Kalibrace není potřeba. Aplikace napíše hodnotu a stiskne `TAB`, pro celou
  matici.
- **Chování TAB:**
  - *Po filtrech (F1→Q1→G1)* — dokončí jedno pásmo celé, pak přejde dál.
  - *Po řadách (Freq1→Freq2→…)* — vyplní jeden sloupec přes všechna pásma,
    pak další sloupec.
- Chybějící pásma se **doplní výchozími hodnotami** (`Frekvence 20`, `Q 1`,
  `Zisk 0`), aby dostalo hodnotu každé pole v DSP a nic se neposunulo na
  špatnou pozici.

**Společné volby (oba režimy)**

| Volba | Účinek |
|---|---|
| **Mazání hodnoty** | `CTRL+A + Backspace` (nejjistější), `Dvojklik` nebo `Nic` (jen kliknout) — jak se odstraní starý obsah pole |
| **Změnit desetinnou tečku na čárku** | Píše `63,2` místo `63.2` — nutné na CZ Windows |
| **Po zapsání každé hodnoty stisknout ENTER** | Každé pole hned potvrdí |
| **Zamknout osu** | (Režim B) brání odbíhání myši od řádku |

V režimu B je vidět kalibrační box, v režimu A je skrytý a naopak se aktivuje
řádek *Chování TAB* (záměrně se vzájemně vylučují).

### Karta — Spuštění automatizace

| Ovládání | Význam |
|---|---|
| **▶ ZAPSAT AKTIVNÍ PROFIL** | Zapíše jen právě vybraný kanál |
| **🎛️ ASISTENT: VŠECHNY** | Zapíše postupně všechny kanály, které mají filtry |
| **Prodleva před zápisem kanálu (s)** | Odpočet 3–10 s *před každým kanálem* — využijte ho k přepnutí kanálu v DSP aplikaci |
| **Průběh** | Celkový postup právě zapisovaných kanálů |
| **Stavová konzole** | Živý log aktuálního pásma, hodnot a výzev |

## 5. Kalibrace myši (režim B)

Stiskněte **🎯 Spustit kalibraci myši (4 body)**. Aplikace vás provede čtyřmi
kroky; každý krok ukáže **odpočet 3 sekund**, pak pozici kurzoru zapíše
s pípnutím:

1. **Frekvence 1. pásma** — najeďte na pole *Frekvence* u 1. EQ pásma.
2. **Q (šířka) 1. pásma** — najeďte na pole *Q* u 1. pásma.
3. **Zisk 1. pásma** — najeďte na pole *Zisk* u 1. pásma.
4. **Frekvence POSLEDNÍHO pásma** — najeďte na pole *Frekvence* pásma
   *Max. filtrů*. Jde o klíčový bod: rozteč sloupců se počítá jako

   ```text
   Δ = (pozice posledního pásma − pozice pásma 1) / (max_filters − 1)
   ```

   Protože rozpětí pokrývá celý řádek, malá chyba kliku zůstává omezená
   místo aby se 30× sčítala přes celou tabulku.

Čtyři souřadnice se uloží (spolu s `calibration_scheme: "first_last_max"`) a
zobrazí ve čtyřech krabičkách kroků jako `[x, y]`. Stavový štítek se změní na
`✓ Zkalibrováno (ΔX:…, ΔY:…)` a tlačítka spuštění se odemknou.

**Zkalibrujte znovu vždy, když** změníte rozlišení obrazovky, měřítko DPI,
pozici/velikost okna DSP aplikace nebo hodnotu *Max. filtrů* (4. krok sleduje
*Max. filtrů*, takže se jeho popisek mění s ním).

**Tipy**

- Během odpočtu myším nehýbejte — poloha se odečte jednou.
- Okno DSP nechte na stejném místě a v stejném zoomu, ve kterém budete zapisovat.
- Staré kalibrace z předchozích verzí aplikace se vědomě ignorují; uvidíte
  *Nekalibrováno* a prostě zkalibrujete znovu.

## 6. Spuštění automatizace

1. Uložte rozpracovanou práci v ostatních aplikacích — makro převezme vstup.
2. Zaostřete **DSP software** a vyberte kanál, který chcete zapsat.
3. Stiskněte **▶ ZAPSAT AKTIVNÍ PROFIL** (jeden) nebo **🎛️ ASISTENT: VŠECHNY**
   (všechny).
4. U asistenta potvrďte seznam kanálů, které se zapíšou.
5. Sledujte odpočet: *„Přepněte na tento kanál v Nakamichi DSP! Zápis za: 5 s“*
   — využijte ho k výběru správného kanálu a pak do myši/klávesnice
   nezasahujte.
6. Aplikace zapíše jednotlivá pásma, po dokončení kanálu zapipe a vyzve
   k přepnutí na další. Mezi kanály je ještě krátká pauza navíc.
7. Na konci: `✓ HOTOVO! Všech N kanálů bylo úspěšně zapsáno.`

**Nouzové zastavení:** kdykoliv **trhněte myší do libovolného rohu
obrazovky** — failsafe v pyautogui makro přeruší a aplikace nahlásí
*„Zápis byl přerušen (Failsafe: Myš v rohu obrazovky).“*

**Režim myši zapisuje jen skutečně načtená pásma** (nejvýše *Max. filtrů*);
zbývající pásma v DSP si ponechají předchozí hodnoty. Klávesnicový režim
vyplní celou matici, chybějící pásma doplní výchozími hodnotami.

## 7. Stavové odznaky a zvuky

| Odznak | Význam |
|---|---|
| `● PŘIPRAVENO` | Nečinnost, čeká na vstup |
| `● IMPORT OK` | Hromadný import dokončen |
| `● KALIBRACE` / `● ZKALIBROVÁNO` | Kalibrace probíhá / je uložena |
| `● CHYBA KALIBRACE` | Kalibrace selhala — spusťte ji znovu |
| `● ZAPISUJI` | Hodnoty se právě píší |
| `● PŘEPNĚTE KANÁL` | Odpočet — přepněte kanál v DSP aplikaci |
| `● BĚŽÍ` | Automatizace běží (ostatní kroky) |
| `● HOTOVO` / `● PŘERUŠENO` | Dokončeno / přerušeno failsafem |

Zvuková pípnutí (`winsound`) označují záznam kalibračních bodů, dokončení
kanálu a konec celého běhu; mimo Windows se místo toho používá znak BEL.

## 8. Jazyk

V horní liště je volba **English** (výchozí) a **Čeština**. Přepnutí jazyka
okno restartuje v novém jazyce; volba se ukládá do `config.json` do
`settings.lang`.

## 9. Řešení potíží a FAQ

**Tlačítka spuštění jsou šedá.**
Buď nejsou načtené filtry, nebo jste v režimu B bez kalibrace. Stavová
konzole napoví, který případ platí.

**`pyautogui` není nainstalovaný.**
Stavová konzole ukáže varování. Nainstalujte ho přes `pip install pyautogui`
(pohled analýzy funguje i bez něj).

**DSP aplikace nepřijímá některé hodnoty / přeskakuje znaky.**
Zvyšte *Prodlevu / pauzu* (např. 150–250 ms). Hlídejte, aby okno DSP bylo
v popředí a nic mu nekradlo fokus.

**Hodnoty padají do špatných polí.**
Zkalibrujte znovu (režim B) — obvykle se okno DSP pohnulo, změnilo velikost
nebo jste měnili *Max. filtrů*. V režimu A zkontrolujte *Chování TAB*.

**Špatný desetinný oddělovač.**
Zapněte *Změnit desetinnou tečku na čárku* pro CZ Windows.

**Kurzor odbíhá od řádku.**
Nechte zapnuté *Zamknout osu* a zkalibrujte znovu s jistější rukou.

**Po stisku Zapsat se nic neděje (režim A).**
Klikněte nejdřív do prvního pole DSP aplikace, aby měla klávesnici fokus, a
teprve pak spusťte.

**Mohu použít jiný DSP software?**
Ano — s režimem myši stačí mřížka polí *Frekvence / Q / Zisk*; klávesnicový
režim vyžaduje stejné pořadí TAB, jaké nastavíte v aplikaci.

**Funguje to na Linuxu/macOS?**
Část analýzy ano. Automatizace potřebuje zobrazovací server a nemá garantovaný
failsafe — primární platformou jsou Windows.

## 10. Návrat do továrního nastavení

Ukončete aplikaci a smažte:

- `~/.config/nakamichi_dsp/config.json` (Windows:
  `C:\Users\<vy>\.config\nakamichi_dsp\config.json`) — profily, filtry,
  nastavení a kalibraci;
- případně záznam `QSettings` `HKCU\Software\Studio\NakamichiDSP` (registry
  Windows) nebo `~/.config/Studio/NakamichiDSP.conf` — geometrii okna
  a poslední pohled.

Viz také: [README](../README.cs.md) · [Architektura](architecture.cs.md) ·
[Vývoj](development.cs.md)
