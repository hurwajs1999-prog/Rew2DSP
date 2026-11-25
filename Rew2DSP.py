### """ Rew2DSP (PyQt6 Edition)
# Professional, modern and clean PyQt6 GUI for managing multi-channel profiles
# with the core logic inherited from dspskript_final (max-filter cap, TAB order,
# hiding of irrelevant widgets).
###
# UI/UX: "Studio" theme — dark surface palette, two-view tabs (Import/Export), card-based
# content areas, pill channel tabs, consistent widget states, live status feedback.
### """
import os
import re
import sys
import json
import math
import time
import unicodedata
from typing import List, Dict, Tuple, Optional

### Material 3 UI kit (theme tokens + widget library)
from ui import icons as ui_icons
from ui import theme as ui_theme
from ui.stylesheet import build_stylesheet
from ui.widgets import (
    CalibrationStepper, EQCurveWidget, IconButton, M3Button, M3Chip,
    M3Dialog, M3NumberField, M3ProgressBar, M3Select, M3Snackbar, M3Switch, M3Table, M3Tabs,
    M3TextField, SectionCard, SegmentedControl, StatusBanner, WheelScrollArea,
)

### Safe pyautogui import
try:
    import pyautogui
    pyautogui.FAILSAFE = True
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    pyautogui = None
    PYAUTOGUI_AVAILABLE = False

### Sound feedback
try:
    import winsound
    BEEP_AVAILABLE = True
except ImportError:
    winsound = None
    BEEP_AVAILABLE = False

### PyQt6 imports
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QSpinBox, QComboBox,
    QCheckBox, QRadioButton, QButtonGroup, QProgressBar, QVBoxLayout,
    QHBoxLayout, QGridLayout, QFrame, QScrollArea, QStackedWidget, QFileDialog,
    QSizePolicy, QDialog, QBoxLayout
)
from PyQt6.QtCore import (
    Qt, QThread, QSettings, QSize, QTimer, pyqtSignal, QRectF, QPointF,
    QPropertyAnimation, QEasingCurve
)
from PyQt6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QFontDatabase, QFontMetrics, QPainterPath,
    QLinearGradient, QIcon, QShortcut, QKeySequence
)

### =====================================================================
### THEME (CENTRALIZED PALETTE — SINGLE SOURCE OF TRUTH)
### =====================================================================
# Legacy color keys mapped onto the Material 3 roles. Workers and older call
# sites still use COLORS['ok'] etc.; the proxy resolves them against the
# palette that is active right now, so light/dark switching keeps working.
_COLOR_ALIASES = {
    'ink': 'on_primary',
    'deep': 'surface_container_lowest',
    'surface': 'surface',
    'elevated': 'surface_container',
    'elevated_2': 'surface_container_high',
    'border': 'outline_variant',
    'border_hover': 'outline',
    'grid': 'outline_variant',
    'text': 'on_surface',
    'body': 'on_surface',
    'muted': 'on_surface_variant',
    'dim': 'outline',
    'accent': 'primary',
    'accent_hover': 'primary_hover',
    'blue': 'primary',
    'ok': 'success',
    'ok_hover': 'success',
    'warn': 'warning',
    'err': 'error',
    'purple': 'primary',
    'purple_hover': 'primary_hover',
}


class _ColorsProxy(dict):
    def __getitem__(self, key):
        return ui_theme.c(_COLOR_ALIASES.get(key, key))

    def get(self, key, default=None):
        return ui_theme.c(_COLOR_ALIASES.get(key, key))


COLORS = _ColorsProxy()

def play_sound_beep(freq: int = 1500, duration_ms: int = 200) -> None:
    if BEEP_AVAILABLE and winsound:
        try:
            winsound.Beep(freq, duration_ms)
            return
        except Exception:
            pass
    try:
        sys.stdout.write('\a')
        sys.stdout.flush()
    except Exception:
        pass

### =====================================================================
### LANGUAGE SUPPORT (CZ = source text, EN = translation; default: EN)
### =====================================================================
LANG = "en"

STRINGS = {
    # ---- top bar / status ----
    "● PŘIPRAVENO": "● READY",
    "● IMPORT OK": "● IMPORT OK",
    "● KALIBRACE": "● CALIBRATING",
    "● ZKALIBROVÁNO": "● CALIBRATED",
    "● CHYBA KALIBRACE": "● CALIBRATION ERROR",
    "● ZAPISUJI": "● WRITING",
    "● PŘEPNĚTE KANÁL": "● SWITCH CHANNEL",
    "● BĚŽÍ": "● RUNNING",
    "● HOTOVO": "● DONE",
    "● PŘERUŠENO": "● INTERRUPTED",
    "Jazyk rozhraní (čeština / angličtina)": "Interface language (Czech / English)",

    # ---- channel bar ----
    "KANÁL:": "CHANNEL:",
    "Vyberte reproduktor / kanál, se kterým pracujete": "Select the speaker / channel you are working with",
    "＋ Přidat": "＋ Add",
    "Přidat nový kanál / profil": "Add new channel / profile",
    "✏️ Upravit": "✏️ Edit",
    "Upravit název / zkratky kanálu (zkratky řídí hromadný import)": "Edit channel name / tags (tags drive bulk import)",
    "🗑 Smazat": "🗑 Delete",
    "Smazat aktuálně vybraný kanál": "Delete the currently selected channel",
    "Upozornění": "Warning",
    "Nelze smazat jediný zbývající kanál.": "Cannot delete the only remaining channel.",
    "Smazat kanál": "Delete channel",
    "Opravdu chcete smazat kanál '{name}'?": "Really delete channel '{name}'?",

    # ---- default channels ----
    "🚗 Levý přední (FL)": "🚗 Left Front (FL)",
    "🚗 Pravý přední (FR)": "🚗 Right Front (FR)",
    "🔊 Levý zadní (RL)": "🔊 Left Rear (RL)",
    "🔊 Pravý zadní (RR)": "🔊 Right Rear (RR)",
    "📢 Středový (Center)": "📢 Center (Center)",
    "🔊 Subwoofer (SW)": "🔊 Subwoofer (SW)",

    # ---- view switch ----
    "📥 Import a analýza": "📥 Import & analysis",
    "Import REW souborů, grafy EQ křivek a tabulka pásem kanálů  [Ctrl+1]": "Import REW files, EQ curve graphs and channel band table  [Ctrl+1]",
    "📤 Export do DSP": "📤 Export to DSP",
    "Vše pro zápis filtrů do DSP softwaru  [Ctrl+2]": "Everything for writing filters into the DSP software  [Ctrl+2]",

    # ---- card 1: file ----
    "📁 REW SOUBOR PRO KANÁL": "📁 REW FILE FOR CHANNEL",
    "Aktivní kanál": "Active channel",
    "Aktivní: {name}": "Active: {name}",
    "Zatím nenačten žádný soubor...": "No file loaded yet...",
    "Procházet…": "Browse…",
    "Vyberte REW export (*.txt) pro aktivní kanál": "Select a REW export (*.txt) for the active channel",
    "📂 Hromadný import…": "📂 Bulk import…",
    "Načte více REW souborů najednou a přiřadí je ke kanálům podle názvu": "Loads multiple REW files at once and assigns them to channels by name/tags",
    "Vyberte REW soubor pro: {name}": "Select a REW file for: {name}",
    "Vyberte REW soubory pro všechny kanály najednou": "Select REW files for all channels at once",
    "Textové soubory (*.txt);;Všechny soubory (*.*)": "Text files (*.txt);;All files (*.*)",
    "Hromadný import dokončen": "Bulk import finished",
    "Načteno {count} souborů:\n\n{summary}": "Loaded {count} files:\n\n{summary}",
    "✓ Hromadný import: Načteno {count} souborů.": "✓ Bulk import: Loaded {count} files.",
    "⏭ Nepřiřazeno:": "⏭ Not assigned:",
    "• {file} — v souboru nebyly nalezeny filtry": "• {file} — no filters found in the file",
    "• {file} — není volný kanál": "• {file} — no free channel",

    # ---- card 2: graph ----
    "📈 FREKVENČNÍ ODEZVA EKVALIZÉRU (EQ CURVE)": "📈 EQUALIZER FREQUENCY RESPONSE (EQ CURVE)",
    "20 Hz – 20 kHz | Logaritmická osa": "20 Hz – 20 kHz | Logarithmic axis",

    # ---- card 3: table ----
    "🎚️ PÁSMA EKVALIZÉRU A STATISTIKY": "🎚️ EQ BANDS & STATISTICS",
    "Pásma: 0 | Rozsah: -- | Gain: --": "Bands: 0 | Range: -- | Gain: --",
    "Pásma: {n} | Rozsah: {rf}–{rt} Hz | Gain: {lg}/{hg} dB": "Bands: {n} | Range: {rf}–{rt} Hz | Gain: {lg}/{hg} dB",
    "# Pásmo": "# Band",
    "Frekvence (Hz)": "Frequency (Hz)",
    "Zisk (dB)": "Gain (dB)",
    "Šířka (Q)": "Width (Q)",
    "Stav": "Status",
    "Aktivní": "Active",
    "Vypnuto": "Disabled",

    # ---- card 4: DSP ----
    "⚙️ PARAMETRY DSP HARDWARE": "⚙️ DSP HARDWARE PARAMETERS",
    "Max. počet filtrů (1–31):": "Max. number of filters (1–31):",
    "Pořadí zadávání:": "Entry order:",
    "Prodleva / pauza (ms):": "Delay / pause (ms):",
    "Frekvence -> Q -> Gain": "Frequency -> Q -> Gain",
    "Frekvence -> Gain -> Q": "Frequency -> Gain -> Q",

    # ---- card 5: mode & calibration ----
    "🎯 ZPŮSOB ZÁPISU & KALIBRACE": "🎯 WRITE METHOD & CALIBRATION",
    "Nekalibrováno": "Not calibrated",
    "🖱️ Režim B: Myš (Fyzické klikání) — DOPORUČENO": "🖱️ Mode B: Mouse (Physical clicking) — RECOMMENDED",
    "⌨️ Režim A: Klávesnice (Pouze TAB sekvence)": "⌨️ Mode A: Keyboard (TAB sequence only)",
    "Chování TAB:": "TAB behavior:",
    "Platí jen pro režim A (klávesnice) — pořadí procházení TAB": "Applies only to Mode A (keyboard) — TAB traversal order",
    "Po filtrech (F1->Q1->G1)": "By filters (F1->Q1->G1)",
    "Po řadách (Freq1->Freq2->Freq3)": "By rows (Freq1->Freq2->Freq3)",
    "Mazání hodnoty:": "Clear value:",
    "CTRL+A a Backspace (Nejjistější)": "CTRL+A and Backspace (Safest)",
    "Dvojklik": "Double-click",
    "Nic (jen kliknout)": "Nothing (just click)",
    "Změnit desetinnou tečku na čárku ',' (CZ Windows)": "Replace decimal dot with comma ',' (CZ Windows)",
    "Po zapsání každé hodnoty stisknout ENTER": "Press ENTER after writing each value",
    "🔒 Zamknout osu (zabrání uhýbání myši)": "🔒 Lock axis (prevents mouse drift)",
    "🎯 Spustit kalibraci myši (4 body)": "🎯 Run mouse calibration (4 points)",
    "✓ Zkalibrováno (ΔX:{dx}, ΔY:{dy})": "✓ Calibrated (ΔX:{dx}, ΔY:{dy})",

    # ---- card 6: run ----
    "🚀 SPUŠTĚNÍ AUTOMATIZACE": "🚀 RUN AUTOMATION",
    "▶ ZAPSAT AKTIVNÍ PROFIL": "▶ WRITE ACTIVE PROFILE",
    "🎛️ ASISTENT: VŠECHNY": "🎛️ WIZARD: ALL",
    "Prodleva před zápisem kanálu (s):": "Delay before writing channel (s):",
    "Připraveno. Vyberte kanál nebo načtěte soubory.": "Ready. Select a channel or load files.",
    "⚠️ NOUZOVÉ ZASTAVENÍ: Trhněte myší do libovolného rohu obrazovky!": "⚠️ EMERGENCY STOP: Flick the mouse into any corner of the screen!",
    "Žádný profil nemá načtené filtry.": "No profile has filters loaded.",
    "Asistent zápisu všech kanálů": "Write wizard for all channels",
    "Varování ohledně počtu filtrů": "Filter count warning",

    # ---- calibration ----
    "1. FREKVENCE 1. PÁSMA": "1. FREQUENCY OF 1ST BAND",
    "Najeďte na políčko Frekvence u 1. EQ pásma.\nNehýbejte myší, dokud nezapípá!": "Hover over the Frequency field of the 1st EQ band.\nDon't move the mouse until it beeps!",
    "2. Q (ŠÍŘKA) 1. PÁSMA": "2. Q (WIDTH) OF 1ST BAND",
    "Nyní najeďte na políčko Q u 1. pásma.\nČekejte na pípnutí...": "Now hover over the Q field of the 1st band.\nWait for the beep...",
    "3. GAIN (ZISK) 1. PÁSMA": "3. GAIN OF 1ST BAND",
    "Nyní najeďte na políčko Gain u 1. pásma.\nČekejte na pípnutí...": "Now hover over the Gain field of the 1st band.\nWait for the beep...",
    "4. FREKVENCE POSLEDNÍHO PÁSMA ({n}.)": "4. FREQUENCY OF LAST BAND ({n}.)",
    "Klíčový bod: Najeďte na Frekvenci posledního ({n}.) pásma!\nRozteč sloupců = (F_max - F1) / (max_filters - 1) — chyba kliknutí\nse tak Nerozpočítává přes celý řádek.": "Key point: hover over the Frequency of the last ({n}.) band!\nColumn spacing = (F_max - F1) / (max_filters - 1) — the click error\nis no longer accumulated across the whole row.",
    "Čekám...": "Waiting...",
    "🎯 {title}\n{desc}\n⏳ Záznam pozice za: {sec} s": "🎯 {title}\n{desc}\n⏳ Recording position in: {sec} s",
    "✓ ZAZNAMENÁNO: {title}\nSouřadnice: {coord_str}": "✓ RECORDED: {title}\nCoordinates: {coord_str}",
    "✓ Kalibrace mřížky byla úspěšně uložena!": "✓ Grid calibration was saved successfully!",
    "Chyba při kalibraci: {err}": "Calibration error: {err}",

    # ---- writing ----
    "⚠️ [{where}] {name}\nPřepněte na tento kanál v Nakamichi DSP! Zápis za: {sec} s": "⚠️ [{where}] {name}\nSwitch to this channel in Nakamichi DSP! Writing in: {sec} s",
    "🔴 ZAPISUJI [{where}]: {name}...": "🔴 WRITING [{where}]: {name}...",
    "[{where}] {name} | Pásmo {band}/{total}: Fc={f} Hz, Q={q}, Gain={g} dB": "[{where}] {name} | Band {band}/{total}: Fc={f} Hz, Q={q}, Gain={g} dB",
    "✓ HOTOVO! Všech {total} kanálů bylo úspěšně zapsáno.": "✓ DONE! All {total} channels were written successfully.",
    "Zápis byl přerušen (Failsafe: Myš v rohu obrazovky).": "The writing was interrupted (Failsafe: mouse in the corner of the screen).",
    "Chyba při zápisu: {e}": "Write error: {e}",
    "⚠️ {err}": "⚠️ {err}",
    "Přerušeno": "Interrupted",

    # ---- bulk import: wizard ----
    "Bude postupně zapsáno {count} kanálů:\n{lines}\n\nMezi kanály budete vyzváni k přepnutí kanálu v Nakamichi DSP.\nChcete pokračovat?": "{count} channels will be written one after another:\n{lines}\n\nBetween channels you will be asked to switch the channel in Nakamichi DSP.\nContinue?",
    "• {name} ({n} filtrů)": "• {name} ({n} filters)",
    "Následující profily mají více načtených filtrů, než je nastavené maximum DSP ({max_f}):\n\n{names}\n\nChcete pokračovat s tím, že se pro tyto kanály zapíše pouze prvních {max_f} filtrů?": "The following profiles have more filters loaded than the DSP maximum ({max_f}):\n\n{names}\n\nContinue writing only the first {max_f} filters for these channels?",

    # ---- errors ----
    "Chyba": "Error",
    "Knihovna 'pyautogui' není nainstalována.": "The 'pyautogui' library is not installed.",
    "UPOZORNĚNÍ: 'pyautogui' není nainstalován. Pro automatizaci: pip install pyautogui": "WARNING: 'pyautogui' is not installed. For automation: pip install pyautogui",

    # ---- channel dialog ----
    "Kanál": "Channel",
    "Název kanálu": "Channel name",
    "např. Levý přední tweeter": "e.g. Left front tweeter",
    "Zkratky / aliasy pro hromadný import": "Tags / aliases for bulk import",
    "např. FLT, TW — soubor s FLT v názvu se přiřadí sem": "e.g. FLT, TW — a file with FLT in its name is matched here",
    "Zrušit": "Cancel",
    "Uložit": "Save",
    # ---- Material 3 redesign (labels without emoji) ----
    "Import a analýza": "Import && analysis",
    "Export do DSP": "Write to DSP",
    "REW → DSP automatizace": "REW → DSP automation",
    "Přepnout světlý / tmavý režim": "Toggle light / dark theme",
    "REW soubor pro kanál": "REW file for channel",
    "Hromadný import…": "Bulk import…",
    "Frekvenční odezva (EQ křivka)": "Frequency response (EQ curve)",
    "20 Hz – 20 kHz · logaritmická osa": "20 Hz – 20 kHz · logarithmic scale",
    "Načtěte REW soubor pro zobrazení křivky": "Load a REW file to see the EQ curve",
    "Pásma a statistiky": "Bands & statistics",
    "Parametry DSP": "DSP parameters",
    "Způsob zápisu a kalibrace": "Write method & calibration",
    "Myš (fyzické klikání)": "Mouse (physical clicks)",
    "Klávesnice (TAB)": "Keyboard (TAB)",
    "Kalibrace mřížky": "Grid calibration",
    "Spuštění automatizace": "Run automation",
    "Zapsat aktivní profil": "Write active profile",
    "Asistent: všechny kanály": "Wizard: all channels",
    "Nouzové zastavení: trhněte myší do libovolného rohu obrazovky.": "Emergency stop: flick the mouse into any screen corner.",
    "Frekvence 1": "Frequency 1",
    "Frekvence max.": "Frequency max.",
    "Frekvence {n}.": "Frequency {n}.",
    "{n} filtrů": "{n} filters",
    "Název a zkratky se používají při hromadném importu.": "Name and aliases are used by the bulk import.",
    "Spustit kalibraci myši (4 body)": "Run mouse calibration (4 points)",
    "Zamknout osu (zabrání uhýbání myši)": "Lock axis (prevents mouse drift)",
    # ---- Material 3 dialogs / empty states ----
    "Zapsat vše": "Write all",
    "Pokračovat": "Continue",
    "Kalibrace myši se v režimu klávesnice nepoužívá.": "Mouse calibration is not used in keyboard mode.",
    "Tento kanál zatím nemá filtry. Načtěte REW export v pohledu Import a analýza.": "This channel has no filters yet. Load a REW export in the Import view.",
    "Zatím žádná pásma. Načtěte REW export pro tento kanál.": "No bands yet. Load a REW export for this channel.",
}


def set_language(code: str) -> None:
    """Switches the language (\"en\" / \"cs\"). The default language is English."""
    global LANG
    if code in ("en", "cs"):
        LANG = code


def _t(text: str) -> str:
    """Translates the source (Czech) text into the current language."""
    if LANG == "en":
        return STRINGS.get(text, text)
    return text


def _tf(template: str, *args, **kwargs) -> str:
    """Translates the template and applies .format(*args, **kwargs)."""
    s = _t(template)
    if args or kwargs:
        try:
            return s.format(*args, **kwargs)
        except (KeyError, IndexError, ValueError):
            return s
    return s


# Canonical combo box codes — logic must never depend on translated text.
_NORM_ORDER = {
    'freq_q_gain': 'freq_q_gain',
    'freq_gain_q': 'freq_gain_q',
    'Frekvence -> Q -> Gain': 'freq_q_gain',
    'Frequency -> Q -> Gain': 'freq_q_gain',
    'Frekvence -> Gain -> Q': 'freq_gain_q',
    'Frequency -> Gain -> Q': 'freq_gain_q',
}

_NORM_TAB_MODE = {
    'filters': 'filters',
    'rows': 'rows',
    'Po filtrech (F1->Q1->G1)': 'filters',
    'By filters (F1->Q1->G1)': 'filters',
    'Po řadách (Freq1->Freq2->Freq3)': 'rows',
    'By rows (Freq1->Freq2->Freq3)': 'rows',
    'Po sloupcích': 'rows',                 # legacy name (tests / old configs)
    'Po sloupcích (Freq->Gain->Q)': 'rows',  # legacy name
}

_NORM_CLEAR = {
    'ctrla': 'ctrla',
    'dblclick': 'dblclick',
    'none': 'none',
    'CTRL+A a Backspace (Nejjistější)': 'ctrla',
    'CTRL+A and Backspace (Safest)': 'ctrla',
    'Dvojklik': 'dblclick',
    'Double-click': 'dblclick',
    'Nic (jen kliknout)': 'none',
    'Nothing (just click)': 'none',
}


def _normalize_order(v) -> str:
    return _NORM_ORDER.get(str(v), 'freq_q_gain')


def _normalize_tab_mode(v) -> str:
    return _NORM_TAB_MODE.get(str(v), 'filters')


def _normalize_clear(v) -> str:
    return _NORM_CLEAR.get(str(v), 'ctrla')


class Point:
    def __init__(self, x: float, y: float):
        self.x = float(x)
        self.y = float(y)

    def to_dict(self) -> Dict[str, float]:
        return {'x': self.x, 'y': self.y}

    @classmethod
    def from_dict(cls, data: Dict[str, float]) -> 'Point':
        return cls(data.get('x', 0), data.get('y', 0))

    def __repr__(self):
        return f"Point(x={self.x:.0f}, y={self.y:.0f})"


class ChannelProfile:
    def __init__(self, name: str, file_path: str = "", filters: Optional[List[Dict[str, any]]] = None, tags: Optional[List[str]] = None):
        self.name = name
        self.file_path = file_path
        self.filters = filters or []
        self.tags = [t.strip() for t in (tags or []) if t.strip()]

    def to_dict(self) -> Dict[str, any]:
        return {
            'name': self.name,
            'file_path': self.file_path,
            'filters': self.filters,
            'tags': self.tags
        }

    @classmethod
    def from_dict(cls, data: Dict[str, any]) -> 'ChannelProfile':
        return cls(
            name=data.get('name', 'Nový kanál'),
            file_path=data.get('file_path', ''),
            filters=data.get('filters', []),
            tags=data.get('tags', [])
        )


def _norm_text(s: str) -> str:
    """Lower-case without diacritics — for comparing file names and tags."""
    return ''.join(
        c for c in unicodedata.normalize('NFKD', (s or '').lower())
        if not unicodedata.combining(c)
    )


def parse_tags(text: str) -> List[str]:
    """Splits the input 'FLT, TW / flt tw' into a list of tags."""
    return [t.strip() for t in re.split(r'[,;\s]+', text or '') if t.strip()]


def match_batch_target(fname: str, profiles: List[ChannelProfile]) -> Optional[int]:
    """Finds the channel for a bulk-loaded file. Priority:

    1. CHANNEL TAGS — whole words in the file name (the longest tag wins,
       so 'FLT' beats 'FL'); case and diacritics are ignored.
    2. Fixed patterns (FL/FR/RL/RR/C/SW + a Czech keyword in the channel name).
    3. Fallback — the first channel without any loaded filters.
    """
    fname_n = _norm_text(fname)

    # 1) Channel tags (longest match wins)
    best_idx, best_len = None, -1
    for idx, prof in enumerate(profiles):
        for tag in prof.tags:
            tag_n = _norm_text(tag)
            if not tag_n:
                continue
            # whole word: FLT matches "FLT_levy" and "FLT-levy" but not "FLT2"
            # (boundaries are alphanumeric only — underscore is not part of a
            # word, unlike \w which includes _)
            if re.search(r'(?<![A-Za-z0-9])' + re.escape(tag_n) + r'(?![A-Za-z0-9])', fname_n):
                if len(tag_n) > best_len:
                    best_idx, best_len = idx, len(tag_n)
    if best_idx is not None:
        return best_idx

    # 2) Fixed patterns (original logic; keywords in Czech and English)
    patterns = [
        (r'FL|front.*left|lev.*pred', ("levy predni", "left front", "front left")),
        (r'FR|front.*right|prav.*pred', ("pravy predni", "right front", "front right")),
        (r'RL|rear.*left|lev.*zad', ("levy zadni", "left rear", "rear left")),
        (r'RR|rear.*right|prav.*zad', ("pravy zadni", "right rear", "rear right")),
        (r'C|center|stred', ("stredovy", "center", "centre")),
        (r'SW|sub|subwoofer', ("subwoofer", "sub")),
    ]
    for regex, keyws in patterns:
        if re.search(regex, fname_n, re.IGNORECASE):
            for idx, prof in enumerate(profiles):
                norm = _norm_text(prof.name)
                if any(k in norm for k in keyws):
                    return idx
            break

    # 3) Fallback: first channel without filters
    for idx, prof in enumerate(profiles):
        if not prof.filters:
            return idx
    return None

### =====================================================================
### PURE BUSINESS LOGIC
### =====================================================================
def parse_rew_text(content: str) -> List[Dict[str, any]]:
    filters = []
    lines = content.splitlines()

    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue

        band_match = re.search(r'Filter\s+(\d+):', line_clean, re.IGNORECASE)
        if not band_match:
            continue

        band_num = int(band_match.group(1))
        f_data = {
            'band': band_num,
            'freq': '1000.0',
            'gain': '0.0',
            'q': '1.0',
            'enabled': True
        }

        if 'None' in line_clean or 'OFF' in line_clean.upper():
            f_data['enabled'] = False
            continue

        freq_m = re.search(r'Fc\s+([\d\.]+)\s*Hz', line_clean, re.IGNORECASE)
        gain_m = re.search(r'Gain\s+([-\+\d\.]+)\s*dB', line_clean, re.IGNORECASE)
        q_m = re.search(r'Q\s+([\d\.]+)', line_clean, re.IGNORECASE)

        if freq_m:
            f_data['freq'] = freq_m.group(1)
        if gain_m:
            gain_val = gain_m.group(1)
            if gain_val.startswith('+'):
                gain_val = gain_val[1:]
            f_data['gain'] = gain_val
        if q_m:
            f_data['q'] = q_m.group(1)

        filters.append(f_data)

    return filters

def format_val(val_str: str, use_comma: bool) -> str:
    if use_comma:
        return str(val_str).replace('.', ',')
    return str(val_str)

def calculate_eq_response_curve(filters: List[Dict[str, any]], num_points: int = 250) -> List[Tuple[float, float]]:
    min_log = math.log10(20.0)
    max_log = math.log10(20000.0)
    freqs = [10.0 ** (min_log + (max_log - min_log) * (i / (num_points - 1))) for i in range(num_points)]

    if not filters:
        return [(f, 0.0) for f in freqs]

    parsed_filters = []
    for f in filters:
        if not f.get('enabled', True):
            continue
        try:
            fc = float(f.get('freq', 1000.0))
            gain = float(f.get('gain', 0.0))
            q = max(0.1, float(f.get('q', 1.0)))
            if fc > 0:
                parsed_filters.append((fc, gain, q))
        except ValueError:
            continue

    curve = []
    for f in freqs:
        total_gain = 0.0
        for fc, gain, q in parsed_filters:
            f_ratio = (f**2 - fc**2) / (f * fc)
            denom = 1.0 + (q * f_ratio) ** 2
            total_gain += gain / denom
        curve.append((f, total_gain))

    return curve

def calculate_mouse_grid(points: List[Point], filter_count: int, lock_axis: bool = True, max_filters: Optional[int] = None) -> List[Dict[str, Tuple[int, int]]]:
    if len(points) < 4:
        raise ValueError("Je vyžadováno 4 kalibrační body (F1, Q1, G1, F_max).")

    p_f1, p_q1, p_g1, p_flast = points[0], points[1], points[2], points[3]

    # The band step is derived from the FIRST and LAST band (F1..F_last), where
    # F_last is the frequency of band no. max_filters. The older approach (F1..F2
    # = spacing of bands 1 and 2) accumulated linearly: a click error of epsilon
    # per band amounted to 30*epsilon by band 31. With the span covering the whole
    # row the error only spreads around a single step — the worst-case deviation
    # is ~epsilon, not 30*epsilon.
    span = max(2, (max_filters or filter_count))
    vec_band_x = (p_flast.x - p_f1.x) / (span - 1)
    vec_band_y = (p_flast.y - p_f1.y) / (span - 1)

    if lock_axis:
        if abs(vec_band_x) >= abs(vec_band_y):
            vec_band_y = 0.0
        else:
            vec_band_x = 0.0

    delta_q_x = p_q1.x - p_f1.x
    delta_q_y = p_q1.y - p_f1.y
    delta_g_x = p_g1.x - p_f1.x
    delta_g_y = p_g1.y - p_f1.y

    grid = []
    for i in range(filter_count):
        base_x = p_f1.x + (i * vec_band_x)
        base_y = p_f1.y + (i * vec_band_y)

        grid.append({
            'freq': (round(base_x), round(base_y)),
            'q': (round(base_x + delta_q_x), round(base_y + delta_q_y)),
            'gain': (round(base_x + delta_g_x), round(base_y + delta_g_y))
        })

    return grid

def generate_keyboard_sequence(filters: List[Dict[str, any]], max_filters: int, order: str = "Frekvence -> Q -> Gain", tab_mode: str = "Po filtrech", use_comma: bool = False) -> List[str]:
    # The DSP ALWAYS has exactly max_filters bands. The sequence must therefore
    # walk the whole matrix: missing bands (fewer loaded filters than max_filters)
    # are padded with the default values freq=20, q=1, gain=0, otherwise the
    # remaining bands would be written to the DSP incorrectly (values would shift
    # to the wrong positions).
    order = _normalize_order(order)
    tab_mode = _normalize_tab_mode(tab_mode)
    is_rows = (tab_mode == 'rows')
    is_fqg = (order == 'freq_q_gain')
    master_seq = []

    if is_rows:
        keys = ['freq', 'q', 'gain'] if is_fqg else ['freq', 'gain', 'q']
        for k in keys:
            for band_idx in range(max_filters):
                if band_idx < len(filters):
                    master_seq.append(format_val(filters[band_idx][k], use_comma))
                else:
                    master_seq.append(format_val({'freq': '20', 'q': '1', 'gain': '0'}[k], use_comma))
    else:
        for band_idx in range(max_filters):
            if band_idx < len(filters):
                f = filters[band_idx]
                val_freq = format_val(f['freq'], use_comma)
                val_gain = format_val(f['gain'], use_comma)
                val_q = format_val(f['q'], use_comma)
            else:
                val_freq = format_val('20', use_comma)
                val_gain = format_val('0', use_comma)
                val_q = format_val('1', use_comma)
            if is_fqg:
                master_seq.extend([val_freq, val_q, val_gain])
            else:
                master_seq.extend([val_freq, val_gain, val_q])

    return master_seq

### =====================================================================
### INTERACTIVE VECTOR GRAPH (QPAINTER EQ CURVE WIDGET)
### =====================================================================
### =====================================================================
### WORKER THREADS (QTHREAD FOR SAFE AUTOMATION AND CALIBRATION)
### =====================================================================
class CalibrationWorker(QThread):
    step_updated = pyqtSignal(int, str, str)
    countdown_updated = pyqtSignal(str, str)
    calibration_finished = pyqtSignal(list)
    calibration_failed = pyqtSignal(str)

    def __init__(self, max_filters: int = 31, parent=None):
        super().__init__(parent)
        self.max_filters = max_filters

    def run(self):
        C = COLORS
        last_band = max(2, self.max_filters)
        prompts = [
            (_t("1. FREKVENCE 1. PÁSMA"), _t("Najeďte na políčko Frekvence u 1. EQ pásma.\nNehýbejte myší, dokud nezapípá!")),
            (_t("2. Q (ŠÍŘKA) 1. PÁSMA"), _t("Nyní najeďte na políčko Q u 1. pásma.\nČekejte na pípnutí...")),
            (_t("3. GAIN (ZISK) 1. PÁSMA"), _t("Nyní najeďte na políčko Gain u 1. pásma.\nČekejte na pípnutí...")),
            (_tf("4. FREKVENCE POSLEDNÍHO PÁSMA ({n}.)", n=last_band),
             _tf("Klíčový bod: Najeďte na Frekvenci posledního ({n}.) pásma!\nRozteč sloupců = (F_max - F1) / (max_filters - 1) — chyba kliknutí\nse tak Nerozpočítává přes celý řádek.", n=last_band)),
        ]
        points = []
        try:
            for idx, (title, desc) in enumerate(prompts):
                self.step_updated.emit(idx, _t("Čekám..."), C['warn'])
                for sec in range(3, 0, -1):
                    self.countdown_updated.emit(_tf("🎯 {title}\n{desc}\n⏳ Záznam pozice za: {sec} s", title=title, desc=desc, sec=sec), C['warn'])
                    time.sleep(1)

                pos = pyautogui.position()
                points.append(Point(pos.x, pos.y))
                play_sound_beep(1600, 200)

                coord_str = f"[{int(pos.x)}, {int(pos.y)}]"
                self.step_updated.emit(idx, coord_str, C['ok'])
                self.countdown_updated.emit(_tf("✓ ZAZNAMENÁNO: {title}\nSouřadnice: {coord_str}", title=title, coord_str=coord_str), C['ok'])
                time.sleep(1.0)

            self.calibration_finished.emit(points)
        except Exception as e:
            self.calibration_failed.emit(str(e))


class AutomationWorker(QThread):
    status_updated = pyqtSignal(str, str)
    progress_updated = pyqtSignal(float)
    macro_finished = pyqtSignal(str)
    macro_failed = pyqtSignal(str)

    def __init__(self, profiles: List[ChannelProfile], mode: str, order: str,
                 delay_sec: float, max_filters: int, use_comma: bool,
                 calib_points: Optional[List[Point]], clear_method: str,
                 press_enter: bool, lock_axis: bool, is_wizard: bool, tab_mode: str,
                 countdown_sec: int = 3):
        super().__init__()
        self.profiles = profiles
        self.mode = mode
        self.order = _normalize_order(order)
        self.delay_sec = delay_sec
        self.max_filters = max_filters
        self.use_comma = use_comma
        self.calib_points = calib_points
        self.clear_method = _normalize_clear(clear_method)
        self.press_enter = press_enter
        self.lock_axis = lock_axis
        self.is_wizard = is_wizard
        self.tab_mode = _normalize_tab_mode(tab_mode)
        self.countdown_sec = countdown_sec

    def run(self):
        C = COLORS
        try:
            total_channels = len(self.profiles)
            for c_idx, prof in enumerate(self.profiles):
                where = f"{c_idx + 1}/{total_channels}"
                # User-configurable delay (3-10 s) before each channel is written
                countdown = self.countdown_sec
                for i in range(countdown, 0, -1):
                    self.status_updated.emit(
                        _tf("⚠️ [{where}] {name}\nPřepněte na tento kanál v Nakamichi DSP! Zápis za: {sec} s",
                            where=where, name=prof.name, sec=i),
                        C['warn']
                    )
                    time.sleep(1)

                self.status_updated.emit(_tf("🔴 ZAPISUJI [{where}]: {name}...", where=where, name=prof.name), C['err'])

                active_filters = prof.filters[:self.max_filters]
                total_bands = len(active_filters)

                # MOUSE MODE
                if self.mode == "mouse":
                    # max_filters = number of bands in the DSP table: the spacing
                    # is derived from the first and last band, not from the gap
                    # between bands 1 and 2.
                    grid_coords = calculate_mouse_grid(self.calib_points, total_bands, self.lock_axis, self.max_filters)
                    for b_idx, filt in enumerate(active_filters):
                        coords = grid_coords[b_idx]
                        vf = format_val(filt['freq'], self.use_comma)
                        vg = format_val(filt['gain'], self.use_comma)
                        vq = format_val(filt['q'], self.use_comma)

                        is_fqg = (self.order == 'freq_q_gain')
                        actions = [
                            (coords['freq'], vf),
                            (coords['q'] if is_fqg else coords['gain'], vq if is_fqg else vg),
                            (coords['gain'] if is_fqg else coords['q'], vg if is_fqg else vq)
                        ]

                        self.status_updated.emit(
                            _tf("[{where}] {name} | Pásmo {band}/{total}: Fc={f} Hz, Q={q}, Gain={g} dB",
                                where=where, name=prof.name, band=b_idx + 1, total=total_bands,
                                f=vf, q=vq, g=vg),
                            C['accent']
                        )

                        for pos, val in actions:
                            pyautogui.moveTo(pos[0], pos[1], duration=0.15)
                            time.sleep(0.04)
                            pyautogui.click()
                            time.sleep(0.04)

                            if self.clear_method == 'ctrla':
                                pyautogui.hotkey('ctrl', 'a')
                                time.sleep(0.04)
                                pyautogui.press('backspace')
                            elif self.clear_method == 'dblclick':
                                pyautogui.doubleClick()

                            time.sleep(0.04)
                            pyautogui.write(val)
                            time.sleep(self.delay_sec)

                            if self.press_enter:
                                pyautogui.press('enter')
                                time.sleep(0.04)

                        prog = ((c_idx + (b_idx + 1) / total_bands) / total_channels) * 100.0
                        self.progress_updated.emit(prog)

                # KEYBOARD MODE
                else:
                    seq = generate_keyboard_sequence(prof.filters, self.max_filters, self.order, self.tab_mode, self.use_comma)
                    for s_idx, val in enumerate(seq):
                        pyautogui.write(val)
                        time.sleep(self.delay_sec)
                        pyautogui.press('tab')
                        time.sleep(self.delay_sec)

                        prog = ((c_idx + (s_idx + 1) / len(seq)) / total_channels) * 100.0
                        self.progress_updated.emit(prog)

                play_sound_beep(1200, 150)
                if self.is_wizard and c_idx < total_channels - 1:
                    time.sleep(1.5)

            self.progress_updated.emit(100.0)
            self.macro_finished.emit(_tf("✓ HOTOVO! Všech {total} kanálů bylo úspěšně zapsáno.", total=total_channels))
            play_sound_beep(1000, 150)
            time.sleep(0.1)
            play_sound_beep(1600, 300)

        except pyautogui.FailSafeException:
            self.macro_failed.emit(_t("Zápis byl přerušen (Failsafe: Myš v rohu obrazovky)."))
        except Exception as e:
            self.macro_failed.emit(_tf("Chyba při zápisu: {e}", e=e))


class ChannelEditDialog(QDialog):
    """Material 3 dialog for adding/editing a channel (name + import aliases).

    Tags drive the bulk import: a file containing ``FLT`` in its name is
    assigned exactly to the channel tagged ``FLT`` (priority over patterns).
    """

    def __init__(self, parent=None, name: str = "", tags: Optional[List[str]] = None):
        super().__init__(parent)
        self.setWindowTitle(_t("Kanál"))
        self.setModal(True)
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        header.setSpacing(16)
        icon_box = QFrame()
        icon_box.setObjectName("dialogIcon")
        icon_box.setFixedSize(44, 44)
        icon_layout = QVBoxLayout(icon_box)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_label = QLabel()
        icon_label.setPixmap(ui_icons.pixmap("edit", ui_theme.c("primary"), 22))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout.addWidget(icon_label)
        header.addWidget(icon_box)

        titles = QVBoxLayout()
        titles.setSpacing(2)
        headline = QLabel(_t("Kanál"))
        headline.setObjectName("typeHeadline")
        supporting = QLabel(_t("Název a zkratky se používají při hromadném importu."))
        supporting.setObjectName("typeBodySmall")
        supporting.setWordWrap(True)
        titles.addWidget(headline)
        titles.addWidget(supporting)
        header.addLayout(titles, 1)
        layout.addLayout(header)

        self.edit_name = M3TextField(_t("Název kanálu"), name, _t("např. Levý přední tweeter"))
        layout.addWidget(self.edit_name)

        self.edit_tags = M3TextField(
            _t("Zkratky / aliasy pro hromadný import"),
            ", ".join(tags) if tags else "",
            _t("např. FLT, TW — soubor s FLT v názvu se přiřadí sem"),
        )
        layout.addWidget(self.edit_tags)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 8, 0, 0)
        buttons.addStretch(1)
        btn_cancel = M3Button(_t("Zrušit"), "text")
        btn_cancel.clicked.connect(self.reject)
        btn_ok = M3Button(_t("Uložit"), "filled")
        btn_ok.setDefault(True)
        btn_ok.clicked.connect(self.accept)
        buttons.addWidget(btn_cancel)
        buttons.addWidget(btn_ok)
        layout.addLayout(buttons)

    def tags_value(self) -> List[str]:
        return parse_tags(self.edit_tags.text())


class NakamichiMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rew2DSP")
        self.setMinimumSize(900, 640)
        self._theme_mode = "dark"
        self._init_window_state()

        self._config_file = self._get_config_path()
        self.profiles: List[ChannelProfile] = []
        self.active_profile_idx: int = 0
        self.calibrated_points: Optional[List[Point]] = None

        self.calib_worker: Optional[CalibrationWorker] = None
        self.auto_worker: Optional[AutomationWorker] = None

        self._init_default_profiles()
        self._load_config()

        ui_theme.set_mode(self._theme_mode)
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(build_stylesheet())
        self.setStyleSheet(build_stylesheet())

        self._build_ui()
        self._check_pyautogui()
        self.refresh_active_profile_ui()
        self._restore_window_state()

    def _init_window_state(self):
        self._settings = QSettings("Studio", "NakamichiDSP")
        self._default_size = QSize(1180, 860)

    def _restore_window_state(self):
        try:
            last_view = int(self._settings.value("last_view", 0) or 0)
        except (TypeError, ValueError):
            last_view = 0
        geom = self._settings.value("geometry")
        if geom is not None and len(geom) > 0:
            self.restoreGeometry(geom)
        else:
            screen = QApplication.primaryScreen()
            available = screen.availableGeometry() if screen else None
            size = self._default_size
            if available is not None:
                size = QSize(min(size.width(), available.width() - 40),
                             min(size.height(), available.height() - 60))
            self.resize(size)
            self.move(available.center() - self.rect().center() if available else self.pos())
        if hasattr(self, "view_stack"):
            self._set_view(last_view, animate=False)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._apply_responsive_layout(event.size().width())
        if hasattr(self, "_snackbar") and self._snackbar.isVisible():
            self._snackbar._place()

    def closeEvent(self, event):
        try:
            if hasattr(self, 'view_stack'):
                self._settings.setValue("last_view", self.view_stack.currentIndex())
            self._settings.setValue("geometry", self.saveGeometry())
            self.save_config()
        except Exception as e:
            print(f"Error saving window geometry: {e}")
        super().closeEvent(event)

    def _get_config_path(self) -> str:
        try:
            config_dir = os.path.join(os.path.expanduser('~'), '.config', 'nakamichi_dsp')
            os.makedirs(config_dir, exist_ok=True)
            return os.path.join(config_dir, 'config.json')
        except Exception:
            return "config.json"

    def _init_default_profiles(self):
        default_names = [
            _t("🚗 Levý přední (FL)"), _t("🚗 Pravý přední (FR)"),
            _t("🔊 Levý zadní (RL)"), _t("🔊 Pravý zadní (RR)"),
            _t("📢 Středový (Center)"), _t("🔊 Subwoofer (SW)")
        ]
        self.profiles = [ChannelProfile(name=n) for n in default_names]
        self.active_profile_idx = 0

    def _load_config(self):
        self._pending_settings = {}
        if not os.path.exists(self._config_file):
            return
        try:
            with open(self._config_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            loaded = data.get('profiles', [])
            if loaded:
                self.profiles = [ChannelProfile.from_dict(p) for p in loaded]
                self.active_profile_idx = min(data.get('active_profile_idx', 0), len(self.profiles) - 1)
            calib = data.get('calibration_points', [])
            # New calibration scheme = F1, Q1, G1 + FREQUENCY OF THE LAST BAND.
            # The old stored calibration (F1..F2 = spacing of bands 1 and 2) has
            # different semantics — without recomputation the bands would be
            # written incorrectly. We ignore it and the user recalibrates after
            # the update (the UI shows "Not calibrated").
            if len(calib) == 4 and data.get('calibration_scheme') == 'first_last_max':
                self.calibrated_points = [Point.from_dict(p) for p in calib]
            else:
                self.calibrated_points = None
            self._pending_settings = data.get('settings', {}) or {}
            lang_code = str(self._pending_settings.get('lang', 'en') or 'en')
            if lang_code in ("en", "cs"):
                global LANG
                LANG = lang_code
            self._theme_mode = 'light' if str(self._pending_settings.get('theme', 'dark')).lower() == 'light' else 'dark'
        except Exception as e:
            print(f"Error reading config: {e}")

    def save_config(self):
        try:
            data = {
                'active_profile_idx': self.active_profile_idx,
                'profiles': [p.to_dict() for p in self.profiles],
                'calibration_points': [p.to_dict() for p in self.calibrated_points] if self.calibrated_points else [],
                'calibration_scheme': 'first_last_max',
                'settings': {
                    'lang': LANG,
                    'theme': ui_theme.mode(),
                    'max_filters': self.spin_max_filters.value() if hasattr(self, 'spin_max_filters') else 31,
                    'use_comma': self.chk_comma.isChecked() if hasattr(self, 'chk_comma') else False,
                    'order': self.combo_order.currentData() if hasattr(self, 'combo_order') else 'freq_q_gain',
                    'delay_ms': self.spin_delay.value() if hasattr(self, 'spin_delay') else 100,
                    'countdown_sec': self.spin_countdown.value() if hasattr(self, 'spin_countdown') else 5,
                    'nav_mode': "mouse" if hasattr(self, 'rb_mouse') and self.rb_mouse.isChecked() else "keyboard",
                    'tab_mode': self.combo_tab_mode.currentData() if hasattr(self, 'combo_tab_mode') else 'filters',
                    'clear_mode': self.combo_clear.currentData() if hasattr(self, 'combo_clear') else 'ctrla',
                    'enter_after': self.chk_enter.isChecked() if hasattr(self, 'chk_enter') else True,
                    'lock_axis': self.chk_lock_axis.isChecked() if hasattr(self, 'chk_lock_axis') else True,
                }
            }
            with open(self._config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config: {e}")

    # ------------------------------------------------------------------
    # UI CONSTRUCTION: TWO-VIEW LAYOUT (Import / Export)
    # ------------------------------------------------------------------
    def _build_ui(self):
        central = QWidget(self)
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._build_app_bar(root)
        self._build_tabs(root)
        self._build_channel_bar(root)

        self.analyze_scroll = QScrollArea()
        self.analyze_scroll.setWidgetResizable(True)
        self.analyze_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.analyze_scroll.setWidget(self._build_analyze_view())

        self.write_scroll = QScrollArea()
        self.write_scroll.setWidgetResizable(True)
        self.write_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.write_scroll.setWidget(self._build_write_view())

        self.view_stack = QStackedWidget()
        self.view_stack.addWidget(self.analyze_scroll)
        self.view_stack.addWidget(self.write_scroll)
        root.addWidget(self.view_stack, 1)

        self._build_status_footer(root)

        self._snackbar = M3Snackbar(self)
        self.setAcceptDrops(True)

        self._apply_pending_settings()
        self._apply_responsive_layout(self.width())

    # -- top app bar ----------------------------------------------------
    def _build_app_bar(self, root: QVBoxLayout):
        bar = QFrame()
        bar.setObjectName("appBar")
        bar.setFixedHeight(64)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 12, 0)
        layout.setSpacing(12)

        logo = QLabel()
        logo.setPixmap(ui_icons.pixmap("tune", ui_theme.c("primary"), 28))
        logo.setFixedSize(28, 28)
        layout.addWidget(logo)

        titles = QVBoxLayout()
        titles.setSpacing(0)
        title = QLabel("Rew2DSP")
        title.setObjectName("appTitle")
        subtitle = QLabel(_t("REW → DSP automatizace"))
        subtitle.setObjectName("appSubtitle")
        titles.addWidget(title)
        titles.addWidget(subtitle)
        layout.addLayout(titles)
        layout.addStretch(1)

        self.badge_status = QLabel(_t("● PŘIPRAVENO"))
        self.badge_status.setObjectName("statusChip")
        self.badge_status.setProperty("kind", "info")
        self.badge_status.setFixedHeight(32)
        self.badge_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.badge_status, 0, Qt.AlignmentFlag.AlignVCenter)

        self.btn_theme = IconButton(
            "light_mode" if ui_theme.is_dark() else "dark_mode",
            _t("Přepnout světlý / tmavý režim"),
        )
        self.btn_theme.clicked.connect(self._toggle_theme)
        layout.addWidget(self.btn_theme)

        self.combo_lang = M3Select()
        self.combo_lang.addItem("English", "en")
        self.combo_lang.addItem("Čeština", "cs")
        self.combo_lang.setFixedWidth(150)
        self.combo_lang.setToolTip(_t("Jazyk rozhraní (čeština / angličtina)"))
        lang_ix = self.combo_lang.findData(LANG)
        self.combo_lang.setCurrentIndex(lang_ix if lang_ix >= 0 else 0)
        self.combo_lang.currentIndexChanged.connect(self._on_lang_changed)
        layout.addWidget(self.combo_lang)

        root.addWidget(bar)

    # -- view tabs -------------------------------------------------------
    def _build_tabs(self, root: QVBoxLayout):
        self.tabs = M3Tabs()
        self.tabs.add_tab(_t("Import a analýza"), "upload_file")
        self.tabs.add_tab(_t("Export do DSP"), "tune")
        self.tabs.add_stretch()
        self.tabs.currentChanged.connect(self._set_view)
        self.view_buttons = self.tabs.buttons
        root.addWidget(self.tabs)

        self.sc_import = QShortcut(QKeySequence("Ctrl+1"), self)
        self.sc_import.activated.connect(lambda: self._set_view(0))
        self.sc_export = QShortcut(QKeySequence("Ctrl+2"), self)
        self.sc_export.activated.connect(lambda: self._set_view(1))

    # -- channel selector -------------------------------------------------
    def _build_channel_bar(self, root: QVBoxLayout):
        bar = QFrame()
        bar.setObjectName("channelBar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(10)

        tag = QLabel(_t("KANÁL:"))
        tag.setObjectName("typeLabelSmall")
        layout.addWidget(tag)

        self.channel_scroll = WheelScrollArea()
        self.channel_scroll.setWidgetResizable(True)
        self.channel_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.channel_scroll.setFixedHeight(56)
        self.channel_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.channel_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.channel_row = QWidget()
        self.channel_layout = QHBoxLayout(self.channel_row)
        self.channel_layout.setContentsMargins(0, 0, 0, 0)
        self.channel_layout.setSpacing(8)
        self.channel_scroll.setWidget(self.channel_row)
        layout.addWidget(self.channel_scroll, 1)

        self.btn_add_channel = IconButton("add", _t("Přidat nový kanál / profil"))
        self.btn_add_channel.clicked.connect(self.add_new_channel)
        self.btn_edit_channel = IconButton("edit", _t("Upravit název / zkratky kanálu (zkratky řídí hromadný import)"))
        self.btn_edit_channel.clicked.connect(self.edit_current_channel)
        self.btn_delete_channel = IconButton("delete", _t("Smazat aktuálně vybraný kanál"),
                                             color=ui_theme.c("error"))
        self.btn_delete_channel.clicked.connect(self.delete_current_channel)
        layout.addWidget(self.btn_add_channel)
        layout.addWidget(self.btn_edit_channel)
        layout.addWidget(self.btn_delete_channel)

        root.addWidget(bar)
        self._render_channel_tabs()

    # -- view A: import & analysis ----------------------------------------
    def _build_analyze_view(self) -> QWidget:
        page = QWidget()
        outer = QHBoxLayout(page)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(0)
        outer.addStretch(1)

        inner = QWidget()
        inner.setMaximumWidth(1280)
        column = QVBoxLayout(inner)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(16)
        outer.addWidget(inner, 12)
        outer.addStretch(1)

        # 1. REW file
        self.card_file = SectionCard(_t("REW soubor pro kanál"), "description", variant="outlined")
        self.lbl_channel_tag = QLabel(_t("Aktivní kanál"))
        self.lbl_channel_tag.setObjectName("chipStatic")
        self.card_file.add_trailing(self.lbl_channel_tag)

        file_row = QHBoxLayout()
        file_row.setSpacing(12)
        self.edit_file_path = M3TextField("", placeholder=_t("Zatím nenačten žádný soubor..."))
        self.edit_file_path.setReadOnly(True)
        file_row.addWidget(self.edit_file_path, 1)
        self.btn_browse = M3Button(_t("Procházet…"), "tonal", "folder_open")
        self.btn_browse.clicked.connect(self.load_single_file)
        self.btn_browse.setToolTip(_t("Vyberte REW export (*.txt) pro aktivní kanál"))
        file_row.addWidget(self.btn_browse)
        self.btn_batch = M3Button(_t("Hromadný import…"), "text", "upload_file")
        self.btn_batch.clicked.connect(self.batch_load_files)
        self.btn_batch.setToolTip(_t("Načte více REW souborů najednou a přiřadí je ke kanálům podle názvu"))
        file_row.addWidget(self.btn_batch)
        self.card_file.body.addLayout(file_row)
        column.addWidget(self.card_file)

        # 2. EQ curve
        self.card_graph = SectionCard(_t("Frekvenční odezva (EQ křivka)"), "equalizer",
                                      _t("20 Hz – 20 kHz · logaritmická osa"))
        self.eq_widget = EQCurveWidget()
        self.eq_widget.set_empty_text(_t("Načtěte REW soubor pro zobrazení křivky"))
        self.card_graph.body.addWidget(self.eq_widget, 1)
        column.addWidget(self.card_graph, 3)

        # 3. Band table
        self.card_table = SectionCard(_t("Pásma a statistiky"), "table_rows")
        self.lbl_stats = QLabel(_t("Pásma: 0 | Rozsah: -- | Gain: --"))
        self.lbl_stats.setObjectName("chipStatic")
        self.card_table.add_trailing(self.lbl_stats)
        self.table_filters = M3Table(0, 5)
        self.table_filters.setHorizontalHeaderLabels([
            _t("# Pásmo"), _t("Frekvence (Hz)"), _t("Zisk (dB)"), _t("Šířka (Q)"), _t("Stav"),
        ])
        self.table_filters.setMinimumHeight(240)
        self.table_filters.set_empty_text(_t("Zatím žádná pásma. Načtěte REW export pro tento kanál."))
        self.card_table.body.addWidget(self.table_filters, 1)
        column.addWidget(self.card_table, 2)
        return page

    # -- view B: write to DSP ---------------------------------------------
    def _build_write_view(self) -> QWidget:
        page = QWidget()
        self.write_page = page
        self.write_outer = QBoxLayout(QBoxLayout.Direction.LeftToRight, page)
        self.write_outer.setContentsMargins(24, 24, 24, 24)
        self.write_outer.setSpacing(16)

        self.write_left = QWidget()
        left = QVBoxLayout(self.write_left)
        left.setContentsMargins(0, 0, 0, 0)
        left.setSpacing(16)

        self.write_right = QWidget()
        right = QVBoxLayout(self.write_right)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(16)

        self.write_outer.addWidget(self.write_left, 1)
        self.write_outer.addWidget(self.write_right, 1)
        self.write_outer.addStretch(1)
        self._write_narrow = False

        # ---- left column: DSP parameters + write method ----------------
        self.card_dsp = SectionCard(_t("Parametry DSP"), "tune")
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)

        self.spin_max_filters = M3NumberField()
        self.spin_max_filters.setRange(1, 31)
        self.spin_max_filters.setValue(31)
        grid.addLayout(self._labeled(_t("Max. počet filtrů (1–31):"), self.spin_max_filters), 0, 0)

        self.combo_order = M3Select()
        self.combo_order.addItem(_t("Frekvence -> Q -> Gain"), "freq_q_gain")
        self.combo_order.addItem(_t("Frekvence -> Gain -> Q"), "freq_gain_q")
        grid.addLayout(self._labeled(_t("Pořadí zadávání:"), self.combo_order), 0, 1)

        self.spin_delay = M3NumberField()
        self.spin_delay.setRange(10, 500)
        self.spin_delay.setSingleStep(10)
        self.spin_delay.setValue(100)
        grid.addLayout(self._labeled(_t("Prodleva / pauza (ms):"), self.spin_delay), 1, 0)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        self.card_dsp.body.addLayout(grid)
        left.addWidget(self.card_dsp)

        self.card_mode = SectionCard(_t("Způsob zápisu a kalibrace"), "mouse")
        self.lbl_calib_status = QLabel(_t("Nekalibrováno"))
        self.lbl_calib_status.setObjectName("chipStatic")
        self.lbl_calib_status.setProperty("kind", "warn")
        self.card_mode.add_trailing(self.lbl_calib_status)

        mode = SegmentedControl()
        self.rb_mouse = mode.add_segment(_t("Myš (fyzické klikání)"), "mouse")
        self.rb_kb = mode.add_segment(_t("Klávesnice (TAB)"), "keyboard")
        self.rb_mouse.setChecked(True)
        self.rb_mouse.toggled.connect(self._on_mode_toggled)
        self.card_mode.body.addWidget(mode)

        self.lbl_mode_hint = QLabel(_t("Kalibrace myši se v režimu klávesnice nepoužívá."))
        self.lbl_mode_hint.setObjectName("typeBodySmall")
        self.lbl_mode_hint.setWordWrap(True)
        self.lbl_mode_hint.setVisible(False)
        self.card_mode.body.addWidget(self.lbl_mode_hint)

        self.combo_tab_mode = M3Select()
        self.combo_tab_mode.addItem(_t("Po filtrech (F1->Q1->G1)"), "filters")
        self.combo_tab_mode.addItem(_t("Po řadách (Freq1->Freq2->Freq3)"), "rows")
        self.combo_tab_mode.setToolTip(_t("Platí jen pro režim A (klávesnice) — pořadí procházení TAB"))
        self.lbl_tab = QLabel(_t("Chování TAB:"))
        self.card_mode.body.addLayout(self._labeled(self.lbl_tab, self.combo_tab_mode))

        self.combo_clear = M3Select()
        self.combo_clear.addItem(_t("CTRL+A a Backspace (Nejjistější)"), "ctrla")
        self.combo_clear.addItem(_t("Dvojklik"), "dblclick")
        self.combo_clear.addItem(_t("Nic (jen kliknout)"), "none")
        self.card_mode.body.addLayout(self._labeled(_t("Mazání hodnoty:"), self.combo_clear))

        self.chk_comma = M3Switch(_t("Změnit desetinnou tečku na čárku ',' (CZ Windows)"))
        self.chk_enter = M3Switch(_t("Po zapsání každé hodnoty stisknout ENTER"))
        self.chk_enter.setChecked(True)
        self.chk_lock_axis = M3Switch(_t("Zamknout osu (zabrání uhýbání myši)"))
        self.chk_lock_axis.setChecked(True)
        for switch in (self.chk_comma, self.chk_enter, self.chk_lock_axis):
            self.card_mode.body.addWidget(switch)
        left.addWidget(self.card_mode)
        left.addStretch(1)

        # ---- right column: run first (primary action), calibration below
        self.card_start = SectionCard(_t("Spuštění automatizace"), "play_arrow")
        run_row = QHBoxLayout()
        run_row.setSpacing(8)
        self.btn_start_active = M3Button(_t("Zapsat aktivní profil"), "filled", "play_arrow")
        self.btn_start_active.clicked.connect(self.start_automation_active)
        self.btn_start_all = M3Button(_t("Asistent: všechny kanály"), "tonal", "auto_awesome")
        self.btn_start_all.clicked.connect(self.start_automation_all)
        run_row.addWidget(self.btn_start_active, 1)
        run_row.addWidget(self.btn_start_all, 1)
        self.card_start.body.addLayout(run_row)

        self.lbl_run_hint = QLabel(_t("Tento kanál zatím nemá filtry. Načtěte REW export v pohledu Import a analýza."))
        self.lbl_run_hint.setObjectName("typeBodySmall")
        self.lbl_run_hint.setWordWrap(True)
        self.card_start.body.addWidget(self.lbl_run_hint)

        self.spin_countdown = M3NumberField()
        self.spin_countdown.setRange(3, 10)
        self.spin_countdown.setValue(5)
        self.spin_countdown.setFixedWidth(96)
        self.card_start.body.addLayout(
            self._labeled(_t("Prodleva před zápisem kanálu (s):"), self.spin_countdown)
        )

        failsafe_row = QHBoxLayout()
        failsafe_row.setSpacing(8)
        warn_icon = QLabel()
        warn_icon.setPixmap(ui_icons.pixmap("warning", ui_theme.c("error"), 16))
        warn_icon.setFixedSize(16, 16)
        failsafe = QLabel(_t("Nouzové zastavení: trhněte myší do libovolného rohu obrazovky."))
        failsafe.setObjectName("typeBodySmall")
        failsafe.setWordWrap(True)
        failsafe_row.addWidget(warn_icon, 0, Qt.AlignmentFlag.AlignTop)
        failsafe_row.addWidget(failsafe, 1)
        self.card_start.body.addLayout(failsafe_row)
        right.addWidget(self.card_start)

        self.card_calib = SectionCard(_t("Kalibrace mřížky"), "my_location")
        self.calib_box = QFrame()
        self.calib_box.setObjectName("card")
        self.calib_box.setProperty("variant", "low")
        calib_layout = QVBoxLayout(self.calib_box)
        calib_layout.setContentsMargins(12, 12, 12, 12)
        calib_layout.setSpacing(12)

        titles = [_t("Frekvence 1"), _t("Q 1"), _t("Gain 1"), _t("Frekvence max.")]
        self.stepper = CalibrationStepper(titles)
        self.step_widgets = [item.value_label for item in self.stepper.items]
        self.step_tags = [item.title_label for item in self.stepper.items]
        calib_layout.addWidget(self.stepper)

        self.btn_calibrate = M3Button(_t("Spustit kalibraci myši (4 body)"), "tonal", "my_location")
        self.btn_calibrate.clicked.connect(self.start_calibration)
        calib_layout.addWidget(self.btn_calibrate)
        self.card_calib.body.addWidget(self.calib_box)
        right.addWidget(self.card_calib)
        right.addStretch(1)
        return page

    # -- fixed status footer ----------------------------------------------
    def _build_status_footer(self, root: QVBoxLayout):
        footer = QFrame()
        footer.setObjectName("statusFooter")
        layout = QVBoxLayout(footer)
        layout.setContentsMargins(20, 8, 20, 8)
        layout.setSpacing(6)

        row = QHBoxLayout()
        row.setSpacing(12)
        self.banner = StatusBanner(
            _t("Připraveno. Vyberte kanál nebo načtěte soubory."), compact=True
        )
        self.banner.set_status(self.banner.label.text(), "neutral")
        self.lbl_status = self.banner.label
        row.addWidget(self.banner, 1)

        self.lbl_progress = QLabel("")
        self.lbl_progress.setObjectName("progressLabel")
        self.lbl_progress.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        row.addWidget(self.lbl_progress, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(row)

        self.progressbar = M3ProgressBar()
        layout.addWidget(self.progressbar)
        root.addWidget(footer)

    def _apply_responsive_layout(self, width: int):
        """Stacks the two write columns on narrow windows (<1080 px)."""
        if not hasattr(self, "write_outer"):
            return
        narrow = width < 1080
        if narrow == getattr(self, "_write_narrow", None):
            return
        self._write_narrow = narrow
        self.write_outer.setDirection(
            QBoxLayout.Direction.TopToBottom if narrow else QBoxLayout.Direction.LeftToRight
        )
        for index in (0, 1):
            self.write_outer.setStretch(index, 0 if narrow else 1)

    @staticmethod
    def _elide_label(label: QLabel, text: str, max_width: int = 320):
        metrics = label.fontMetrics()
        label.setText(metrics.elidedText(text, Qt.TextElideMode.ElideRight, max_width))
        label.setToolTip(text)
        label.setMaximumWidth(max_width + 24)

    @staticmethod
    def _labeled(label, widget) -> QVBoxLayout:
        """Label above its field (Material form pattern)."""
        box = QVBoxLayout()
        box.setSpacing(4)
        if isinstance(label, str):
            text = QLabel(label)
            text.setObjectName("typeLabelSmall")
            box.addWidget(text)
        else:
            label.setObjectName("typeLabelSmall")
            box.addWidget(label)
        box.addWidget(widget)
        return box

    def _set_view(self, idx: int, animate: bool = False):
        if 0 <= idx < len(self.view_buttons):
            self.view_buttons[idx].setChecked(True)
        if hasattr(self, "view_stack"):
            self.view_stack.setCurrentIndex(idx)

    def _update_badge(self, text: str, color: str):
        self.badge_status.setText(text)
        kind = "info"
        if color == ui_theme.c("success"):
            kind = "ok"
        elif color == ui_theme.c("warning"):
            kind = "warn"
        elif color == ui_theme.c("error"):
            kind = "err"
        if self.badge_status.property("kind") != kind:
            self.badge_status.setProperty("kind", kind)
            self.badge_status.style().unpolish(self.badge_status)
            self.badge_status.style().polish(self.badge_status)

    def _set_status(self, text: str, kind: str = "info"):
        self.banner.set_status(text, kind)

    def _set_chip(self, label: QLabel, text: str, kind: str = "info"):
        label.setText(text)
        if label.property("kind") != kind:
            label.setProperty("kind", kind)
            label.style().unpolish(label)
            label.style().polish(label)

    def _render_channel_tabs(self):
        while self.channel_layout.count():
            item = self.channel_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                # Remove from screen immediately; deleteLater alone would leave
                # the old chips visible until the event loop runs.
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()

        self.channel_chips: List[M3Chip] = []
        for idx, prof in enumerate(self.profiles):
            count = len(prof.filters)
            full = prof.name + (f"  ·  {count}" if count else "")
            chip = M3Chip("", checkable=True)
            # Measure with the same font the stylesheet uses (14 px medium);
            # the widget's default font would produce a slightly too narrow chip.
            font = QFont(ui_theme.FONT_FAMILY)
            font.setPixelSize(ui_theme.TYPE["label_large"][0])
            font.setWeight(QFont.Weight.Medium)
            metrics = QFontMetrics(font)
            text = metrics.elidedText(full, Qt.TextElideMode.ElideRight, 180)
            chip.setText(text)
            chip.setToolTip(f"{full}\n" + _tf("{n} filtrů", n=count))
            chip.setFixedWidth(max(96, min(metrics.horizontalAdvance(text) + 40, 224)))
            chip.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            chip.setChecked(idx == self.active_profile_idx)
            chip.clicked.connect(lambda _=False, i=idx: self.select_channel(i))
            self.channel_layout.addWidget(chip)
            self.channel_chips.append(chip)
        self.channel_layout.addStretch(1)

        if self.channel_chips:
            self._active_chip = self.channel_chips[min(self.active_profile_idx, len(self.channel_chips) - 1)]
            QTimer.singleShot(0, self._scroll_active_chip)

    def _scroll_active_chip(self):
        """Scrolls the selected chip into view (only when the strip overflows)."""
        chip = getattr(self, "_active_chip", None)
        if chip is None:
            return
        bar = self.channel_scroll.horizontalScrollBar()
        if bar.maximum() <= 0:
            return  # everything fits — do not force a scrollbar to appear
        self.channel_scroll.ensureWidgetVisible(chip, 24, 0)

    def select_channel(self, index: int):
        if 0 <= index < len(self.profiles):
            self.active_profile_idx = index
            self._render_channel_tabs()
            self.refresh_active_profile_ui()
            self.save_config()

    def add_new_channel(self):
        dlg = ChannelEditDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        name = dlg.edit_name.text().strip()
        if not name:
            return
        self.profiles.append(ChannelProfile(name=name, tags=dlg.tags_value()))
        self.active_profile_idx = len(self.profiles) - 1
        self._render_channel_tabs()
        self.refresh_active_profile_ui()
        self.save_config()

    def edit_current_channel(self):
        idx = self.active_profile_idx
        prof = self.profiles[idx]
        dlg = ChannelEditDialog(self, name=prof.name, tags=prof.tags)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        name = dlg.edit_name.text().strip()
        if not name:
            return
        prof.name = name
        prof.tags = dlg.tags_value()
        self._render_channel_tabs()
        self.refresh_active_profile_ui()
        self.save_config()

    def delete_current_channel(self):
        if len(self.profiles) <= 1:
            M3Dialog.info(self, _t("Upozornění"), _t("Nelze smazat jediný zbývající kanál."),
                          icon_name="warning", kind="warn")
            return
        curr = self.profiles[self.active_profile_idx]
        if M3Dialog.ask(self, _t("Smazat kanál"),
                        _tf("Opravdu chcete smazat kanál '{name}'?", name=curr.name),
                        _t("Smazat"), _t("Zrušit"), icon_name="delete",
                        kind="error", danger=True):
            del self.profiles[self.active_profile_idx]
            self.active_profile_idx = max(0, self.active_profile_idx - 1)
            self._render_channel_tabs()
            self.refresh_active_profile_ui()
            self.save_config()

    def load_single_file(self):
        prof = self.profiles[self.active_profile_idx]
        path, _ = QFileDialog.getOpenFileName(
            self, _tf("Vyberte REW soubor pro: {name}", name=prof.name), "", _t("Textové soubory (*.txt);;Všechny soubory (*.*)")
        )
        if path:
            self._load_file_into_profile(self.active_profile_idx, path)
            self._render_channel_tabs()
            self.refresh_active_profile_ui()
            self.save_config()

    def _load_file_into_profile(self, profile_idx: int, filepath: str) -> bool:
        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            filters = parse_rew_text(content)
            self.profiles[profile_idx].file_path = filepath
            self.profiles[profile_idx].filters = filters
            return len(filters) > 0
        except Exception as e:
            print(f"Error reading {filepath}: {e}")
            return False

    def batch_load_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, _t("Vyberte REW soubory pro všechny kanály najednou"), "", _t("Textové soubory (*.txt);;Všechny soubory (*.*)")
        )
        if paths:
            self._assign_files(paths)

    def _assign_files(self, paths: List[str]):
        """Assigns REW exports to channels by file name and reports the result."""
        loaded_count = 0
        assigned_names = []
        skipped = []

        for filepath in paths:
            matched_idx = match_batch_target(os.path.basename(filepath), self.profiles)

            if matched_idx is not None:
                if self._load_file_into_profile(matched_idx, filepath):
                    loaded_count += 1
                    assigned_names.append(f"• {os.path.basename(filepath)} ➔ {self.profiles[matched_idx].name}")
                else:
                    skipped.append(_tf("• {file} — v souboru nebyly nalezeny filtry", file=os.path.basename(filepath)))
            else:
                skipped.append(_tf("• {file} — není volný kanál", file=os.path.basename(filepath)))

        self._render_channel_tabs()
        self.refresh_active_profile_ui()
        self.save_config()

        if loaded_count > 0 or skipped:
            summary = "\n".join(assigned_names)
            if skipped:
                summary += ("\n\n" + _t("⏭ Nepřiřazeno:") + "\n" + "\n".join(skipped))
            self._snackbar.show_message(summary, timeout=9000)
            self._set_status(_tf("✓ Hromadný import: Načteno {count} souborů.", count=loaded_count), "ok")
            self._update_badge(_t("● IMPORT OK"), COLORS['ok'])

    # -- drag & drop ------------------------------------------------------
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        paths = [
            url.toLocalFile()
            for url in event.mimeData().urls()
            if url.isLocalFile() and url.toLocalFile().lower().endswith(".txt")
        ]
        if not paths:
            return
        event.acceptProposedAction()
        if len(paths) == 1:
            if self._load_file_into_profile(self.active_profile_idx, paths[0]):
                self._render_channel_tabs()
                self.refresh_active_profile_ui()
                self.save_config()
                self._update_badge(_t("● IMPORT OK"), COLORS['ok'])
                self._set_status(_tf("Načteno: {name}", name=os.path.basename(paths[0])), "ok")
        else:
            self._assign_files(paths)

    def refresh_active_profile_ui(self):
        if not self.profiles:
            return

        prof = self.profiles[self.active_profile_idx]
        self._elide_label(self.lbl_channel_tag, _tf("Aktivní: {name}", name=prof.name), 260)
        path_text = prof.file_path or _t("Zatím nenačten žádný soubor...")
        self.edit_file_path.setText(path_text)
        self.edit_file_path.setToolTip(path_text)

        filters = prof.filters
        self.table_filters.setRowCount(len(filters))
        if filters:
            mono = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
            mono.setPixelSize(13)
            for row_idx, filt in enumerate(filters):
                gain_val = float(filt['gain'])
                gain_color = QColor(ui_theme.c('success') if gain_val >= 0 else ui_theme.c('error'))
                cells = [
                    (str(filt['band']), Qt.AlignmentFlag.AlignLeft, None, False),
                    (f"{filt['freq']} Hz", Qt.AlignmentFlag.AlignRight, None, True),
                    (f"{gain_val:+.1f} dB", Qt.AlignmentFlag.AlignRight, gain_color, True),
                    (str(filt['q']), Qt.AlignmentFlag.AlignRight, None, True),
                    (_t("Aktivní") if filt.get('enabled', True) else _t("Vypnuto"),
                     Qt.AlignmentFlag.AlignLeft, None, False),
                ]
                for col, (text, align, color, numeric) in enumerate(cells):
                    item = QTableWidgetItem(text)
                    item.setTextAlignment(int(align | Qt.AlignmentFlag.AlignVCenter))
                    if numeric:
                        item.setFont(mono)
                    if color is not None:
                        item.setForeground(color)
                    self.table_filters.setItem(row_idx, col, item)

            freqs = [float(f['freq']) for f in filters if f['freq'].replace('.', '', 1).isdigit()]
            gains = [float(f['gain']) for f in filters if f['gain'].replace('.', '', 1).replace('-', '', 1).isdigit()]
            min_f = min(freqs) if freqs else 0
            max_f = max(freqs) if freqs else 0
            max_g = max(gains) if gains else 0
            min_g = min(gains) if gains else 0

            self._elide_label(self.lbl_stats, _tf("Pásma: {n} | Rozsah: {rf}–{rt} Hz | Gain: {lg}/{hg} dB",
                                   n=len(filters), rf=f"{min_f:.0f}", rt=f"{max_f:.0f}",
                                   lg=f"{min_g:+.1f}", hg=f"{max_g:+.1f}"), 420)
        else:
            self._elide_label(self.lbl_stats, _t("Pásma: 0 | Rozsah: -- | Gain: --"), 420)

        self.table_filters.set_empty(not filters)
        self.eq_widget.set_filters(filters)
        self.check_ready()

    def _on_mode_toggled(self):
        is_mouse = self.rb_mouse.isChecked()
        self.card_calib.setVisible(is_mouse)         # calibration belongs to the mouse only
        self.lbl_mode_hint.setVisible(not is_mouse)
        self.chk_lock_axis.setEnabled(is_mouse)      # axis lock = mouse movement
        self.lbl_tab.setEnabled(not is_mouse)        # TAB sequence = keyboard only
        self.combo_tab_mode.setEnabled(not is_mouse)
        self.check_ready()
        self.save_config()

    def _apply_pending_settings(self):
        """Restores saved widget settings (loaded in _load_config)."""
        s = getattr(self, '_pending_settings', None) or {}
        if not s:
            return
        try:
            if 'max_filters' in s:
                self.spin_max_filters.setValue(int(s['max_filters']))
            if 'delay_ms' in s:
                self.spin_delay.setValue(int(s['delay_ms']))
            if 'countdown_sec' in s:
                self.spin_countdown.setValue(int(s['countdown_sec']))
            if 'order' in s:
                ix = self.combo_order.findData(_normalize_order(s['order']))
                if ix >= 0:
                    self.combo_order.setCurrentIndex(ix)
            if 'tab_mode' in s:
                ix = self.combo_tab_mode.findData(_normalize_tab_mode(s['tab_mode']))
                if ix >= 0:
                    self.combo_tab_mode.setCurrentIndex(ix)
            if 'clear_mode' in s:
                ix = self.combo_clear.findData(_normalize_clear(s['clear_mode']))
                if ix >= 0:
                    self.combo_clear.setCurrentIndex(ix)
            if 'use_comma' in s:
                self.chk_comma.setChecked(bool(s['use_comma']))
            if 'enter_after' in s:
                self.chk_enter.setChecked(bool(s['enter_after']))
            if 'lock_axis' in s:
                self.chk_lock_axis.setChecked(bool(s['lock_axis']))
            # mode last — toggles enable/visibility and also saves the other values
            if str(s.get('nav_mode', 'mouse')) == 'keyboard':
                self.rb_kb.setChecked(True)
        except Exception as e:
            print(f"Error restoring settings: {e}")

    def _check_pyautogui(self):
        if not PYAUTOGUI_AVAILABLE:
            self.lbl_status.setText(_t("UPOZORNĚNÍ: 'pyautogui' není nainstalován. Pro automatizaci: pip install pyautogui"))
            self._set_status(_t("UPOZORNĚNÍ: 'pyautogui' není nainstalován. Pro automatizaci: pip install pyautogui"), "warn")

    def check_ready(self):
        has_active_filters = bool(self.profiles and self.profiles[self.active_profile_idx].filters)
        has_any_filters = any(bool(p.filters) for p in self.profiles)
        is_mouse = self.rb_mouse.isChecked()
        is_calibrated = (self.calibrated_points is not None) if is_mouse else True

        self.btn_start_active.setEnabled(has_active_filters and is_calibrated)
        self.btn_start_all.setEnabled(has_any_filters and is_calibrated)
        if hasattr(self, "lbl_run_hint"):
            self.lbl_run_hint.setVisible(not has_active_filters)

        if self.calibrated_points:
            p0, p3 = self.calibrated_points[0], self.calibrated_points[3]
            dx, dy = int(p3.x - p0.x), int(p3.y - p0.y)
            self._set_chip(self.lbl_calib_status, _tf("✓ Zkalibrováno (ΔX:{dx}, ΔY:{dy})", dx=dx, dy=dy), "ok")
            for idx, pt in enumerate(self.calibrated_points):
                self.step_widgets[idx].setText(f"[{int(pt.x)}, {int(pt.y)}]")
                self.stepper.items[idx].set_state("done")

    def start_calibration(self):
        if not PYAUTOGUI_AVAILABLE:
            M3Dialog.info(self, _t("Chyba"), _t("Knihovna 'pyautogui' není nainstalována."),
                          icon_name="error", kind="error")
            return

        self.btn_calibrate.setEnabled(False)
        self.btn_start_active.setEnabled(False)
        self.btn_start_all.setEnabled(False)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(False)

        max_f = self.spin_max_filters.value()
        if hasattr(self, 'step_tags') and len(self.step_tags) == 4:
            self.step_tags[3].setText(_tf("Frekvence {n}.", n=max_f))

        self.calib_worker = CalibrationWorker(max_filters=max_f)
        self.calib_worker.step_updated.connect(self._on_calib_step_updated)
        self.calib_worker.countdown_updated.connect(self._on_calib_countdown)
        self.calib_worker.calibration_finished.connect(self._on_calib_finished)
        self.calib_worker.calibration_failed.connect(self._on_calib_failed)
        self.calib_worker.start()

    def _on_calib_step_updated(self, idx: int, coords: str, color_hex: str):
        self.step_widgets[idx].setText(coords)
        self.stepper.set_active(idx)

    def _on_calib_countdown(self, msg: str, color_hex: str):
        self.lbl_status.setText(msg)
        self._set_status(msg, "warn")
        self._update_badge(_t("● KALIBRACE"), COLORS['warn'])

    def _on_calib_finished(self, points: List[Point]):
        self.calibrated_points = points
        self.save_config()
        self.btn_calibrate.setEnabled(True)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(True)
        for item in self.stepper.items:
            item.set_state("done")
        self._set_status(_t("✓ Kalibrace mřížky byla úspěšně uložena!"), "ok")
        self._update_badge(_t("● ZKALIBROVÁNO"), COLORS['ok'])
        self.check_ready()

    def _on_calib_failed(self, err: str):
        self.btn_calibrate.setEnabled(True)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(True)
        self._set_status(_tf("Chyba při kalibraci: {err}", err=err), "err")
        self._update_badge(_t("● CHYBA KALIBRACE"), COLORS['err'])
        self.check_ready()

    def start_automation_active(self):
        self._run_macro_worker([self.profiles[self.active_profile_idx]], is_wizard=False)

    def start_automation_all(self):
        valid = [p for p in self.profiles if p.filters]
        if not valid:
            M3Dialog.info(self, _t("Upozornění"), _t("Žádný profil nemá načtené filtry."),
                          icon_name="warning", kind="warn")
            return

        lines = "\n".join(_tf("• {name} ({n} filtrů)", name=p.name, n=len(p.filters)) for p in valid)
        msg = _tf("Bude postupně zapsáno {count} kanálů:\n{lines}\n\nMezi kanály budete vyzváni k přepnutí kanálu v Nakamichi DSP.\nChcete pokračovat?",
                  count=len(valid), lines=lines)
        if M3Dialog.ask(self, _t("Asistent zápisu všech kanálů"), msg,
                        _t("Zapsat vše"), _t("Zrušit"), icon_name="auto_awesome"):
            self._run_macro_worker(valid, is_wizard=True)

    def _run_macro_worker(self, profiles_to_run: List[ChannelProfile], is_wizard: bool):
        if not PYAUTOGUI_AVAILABLE:
            M3Dialog.info(self, _t("Chyba"), _t("Knihovna 'pyautogui' není nainstalována."),
                          icon_name="error", kind="error")
            return

        # ADDED: validation of the DSP max. filter count from dspskript_final
        max_f = self.spin_max_filters.value()
        excess_profiles = [p.name for p in profiles_to_run if len(p.filters) > max_f]

        if excess_profiles:
            names = ", ".join(excess_profiles)
            msg = _tf("Následující profily mají více načtených filtrů, než je nastavené maximum DSP ({max_f}):\n\n{names}\n\nChcete pokračovat s tím, že se pro tyto kanály zapíše pouze prvních {max_f} filtrů?",
                      max_f=max_f, names=names)
            if not M3Dialog.ask(self, _t("Varování ohledně počtu filtrů"), msg,
                               _t("Pokračovat"), _t("Zrušit"), icon_name="warning", kind="warn"):
                return

        self.btn_start_active.setEnabled(False)
        self.btn_start_all.setEnabled(False)
        self.btn_calibrate.setEnabled(False)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(False)
        self.progressbar.setValue(0)
        self.lbl_progress.setText("0 %")

        mode = "mouse" if self.rb_mouse.isChecked() else "keyboard"
        order = self.combo_order.currentData()
        delay_sec = max(0.01, self.spin_delay.value() / 1000.0)
        use_comma = self.chk_comma.isChecked()
        clear_method = self.combo_clear.currentData()
        press_enter = self.chk_enter.isChecked()
        lock_axis = self.chk_lock_axis.isChecked()
        tab_mode = self.combo_tab_mode.currentData()

        self.auto_worker = AutomationWorker(
            profiles=profiles_to_run,
            mode=mode,
            order=order,
            delay_sec=delay_sec,
            max_filters=max_f,
            use_comma=use_comma,
            calib_points=self.calibrated_points,
            clear_method=clear_method,
            press_enter=press_enter,
            lock_axis=lock_axis,
            is_wizard=is_wizard,
            tab_mode=tab_mode,
            countdown_sec=self.spin_countdown.value()
        )
        self.auto_worker.status_updated.connect(self._on_macro_status)
        self.auto_worker.progress_updated.connect(self._on_macro_progress)
        self.auto_worker.macro_finished.connect(self._on_macro_finished)
        self.auto_worker.macro_failed.connect(self._on_macro_failed)
        self.auto_worker.start()

    def _on_macro_status(self, msg: str, color_hex: str):
        kind = "info"
        if color_hex == COLORS['err']:
            kind = "err"
        elif color_hex == COLORS['warn']:
            kind = "warn"
        elif color_hex == COLORS['ok']:
            kind = "ok"
        self._set_status(msg, kind)
        if kind == "err":
            self._update_badge(_t("● ZAPISUJI"), COLORS['err'])
        elif kind == "warn":
            self._update_badge(_t("● PŘEPNĚTE KANÁL"), COLORS['warn'])
        else:
            self._update_badge(_t("● BĚŽÍ"), COLORS['accent'])

    def _on_macro_progress(self, val: float):
        self.progressbar.setValue(int(val))
        self.lbl_progress.setText(f"{int(val)} %")

    def _on_macro_finished(self, msg: str):
        self._set_status(msg, "ok")
        self.btn_calibrate.setEnabled(True)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(True)
        self._update_badge(_t("● HOTOVO"), COLORS['ok'])
        self.check_ready()

    def _on_macro_failed(self, err: str):
        self._set_status(_tf("⚠️ {err}", err=err), "err")
        self._snackbar.show_message(err, timeout=8000)
        self.btn_calibrate.setEnabled(True)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(True)
        self._update_badge(_t("● PŘERUŠENO"), COLORS['err'])
        self.check_ready()

    def _on_lang_changed(self, index: int):
        global LANG
        code = str(self.combo_lang.itemData(index) or '')
        if code == LANG or code not in ("en", "cs"):
            return
        LANG = code
        self.save_config()
        self._recreate_window()

    def _toggle_theme(self):
        ui_theme.set_mode("light" if ui_theme.is_dark() else "dark")
        self.save_config()
        self._recreate_window()

    def _recreate_window(self):
        """Rebuilds the window so all icons and the stylesheet pick up the new theme.

        The current geometry and view are persisted first — otherwise the new
        window would restore the geometry of the last *closed* session.
        """
        global _MAIN_WINDOW
        old = self
        geometry = self.saveGeometry()
        self._settings.setValue("geometry", geometry)
        if hasattr(self, "view_stack"):
            self._settings.setValue("last_view", self.view_stack.currentIndex())
        self.save_config()

        new_win = NakamichiMainWindow()
        new_win.restoreGeometry(geometry)
        # restoreGeometry clamps to the current screen; keep the exact size the
        # user had before the rebuild.
        new_win.resize(self.size())
        new_win.move(self.pos())
        _MAIN_WINDOW = new_win
        new_win.show()
        old.close()
        old.deleteLater()


def _is_admin() -> bool:
    """Returns True if the process runs with administrator rights (Windows only)."""
    if sys.platform != "win32":
        return True  # other platforms do not deal with elevation
    try:
        import ctypes
        # shell32.IsUserAnAdmin() — no handles, no 32-bit truncation
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


# Flag for the elevated copy — guards against an infinite relaunch (loop)
_ADMIN_FLAG = "--admin-elevated"

# Keeps the current window alive so Python does not garbage-collect it
# while rebuilding after a language change
_MAIN_WINDOW = None


def _relaunch_as_admin() -> bool:
    """Relaunches the app with admin rights (UAC prompt) if it is not running as admin.

    Returns True if the relaunch was started → the original process should exit.
    """
    if sys.platform != "win32":
        return False
    if _ADMIN_FLAG in sys.argv:
        return False  # we are the elevated copy — never again (loop protection)
    if _is_admin():
        return False
    try:
        import ctypes
        from ctypes import wintypes

        shell32 = ctypes.windll.shell32
        shell32.ShellExecuteW.argtypes = [
            wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR,
            wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_int
        ]
        shell32.ShellExecuteW.restype = ctypes.c_void_p  # 64-bit handle

        # Always launch via python.exe / exe — the runas verb often fails on .py
        args = []
        if not getattr(sys, "frozen", False):
            args.append(f'"{os.path.abspath(sys.argv[0])}"')
        args.extend(f'"{a}"' for a in sys.argv[1:])
        args.append(_ADMIN_FLAG)
        target = sys.executable
        params = " ".join(args)

        result = shell32.ShellExecuteW(None, "runas", target, params, None, 1)
        if isinstance(result, int) and result > 32:  # SE_ERR_* <= 32 = chyba
            return True
    except Exception:
        pass
    return False  # user cancelled UAC / error → continue without elevation


def main():
    global _MAIN_WINDOW
    if _relaunch_as_admin():
        sys.exit(0)
    app = QApplication(sys.argv)
    try:
        app.setStyle("Fusion")
    except Exception:
        pass
    ui_theme.load_fonts()
    app.setStyleSheet(build_stylesheet())
    _apply_app_icon(app)
    window = NakamichiMainWindow()
    _MAIN_WINDOW = window
    window.show()
    sys.exit(app.exec())


def _apply_app_icon(app):
    """Sets the app icon (window + taskbar) from assets/, if it exists."""
    try:
        from PyQt6.QtGui import QIcon
        base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        png_path = os.path.join(base, 'assets', 'Rew2DSP_logo.png')
        if os.path.exists(png_path):
            app.setWindowIcon(QIcon(png_path))
    except Exception:
        pass


if __name__ == "__main__":
    main()