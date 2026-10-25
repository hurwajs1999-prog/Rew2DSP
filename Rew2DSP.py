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
    QMessageBox, QInputDialog, QSizePolicy, QDialog
)
from PyQt6.QtCore import (
    Qt, QThread, QSettings, QSize, pyqtSignal, QRectF, QPointF,
    QPropertyAnimation, QEasingCurve
)
from PyQt6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QPainterPath, QLinearGradient, QIcon,
    QShortcut, QKeySequence
)

### =====================================================================
### THEME (CENTRALIZED PALETTE — SINGLE SOURCE OF TRUTH)
### =====================================================================
COLORS = {
    'ink':          '#0b0f19',   # darkest ink (text on accent surfaces)
    'deep':         '#0b1120',   # canvas / graph background
    'surface':      '#151c2c',   # main window, dialogs
    'elevated':     '#1b253b',   # cards, headers
    'elevated_2':   '#1e293b',   # hover surfaces, inactive tab
    'border':       '#2a3754',   # input borders
    'border_hover': '#3c4f79',   # border on card hover
    'grid':         '#1e293b',   # graph grid
    'text':         '#f8fafc',   # primary text
    'body':         '#cbd5e1',   # regular text
    'muted':        '#94a3b8',   # secondary text
    'dim':          '#64748b',   # disabled text
    'accent':       '#38bdf8',   # primary accent (sky)
    'accent_hover': '#0284c7',   # accent hover
    'blue':         '#2563eb',   # selection / links
    'ok':           '#10b981',   # success
    'ok_hover':     '#059669',   # success hover
    'warn':         '#fbbf24',   # warning / waiting
    'err':          '#f87171',   # error / writing
    'purple':       '#8b5cf6',   # secondary accent
    'purple_hover': '#7c3aed',   # secondary accent hover
}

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
class EQCurveWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.filters: List[Dict[str, any]] = []
        self.setMinimumHeight(300)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMouseTracking(True)

    def set_filters(self, filters: List[Dict[str, any]]):
        self.filters = filters or []
        self.update()

    def paintEvent(self, event):
        C = COLORS
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        w = self.width()
        h = self.height()
        radius = 10.0

        # Rounded background with a clipped paint canvas
        bg_path = QPainterPath()
        bg_path.addRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), radius, radius)
        painter.fillPath(bg_path, QColor(C['deep']))
        painter.save()
        painter.setClipPath(bg_path)

        pad_left = 55
        pad_right = 25
        pad_top = 22
        pad_bottom = 28

        plot_w = w - pad_left - pad_right
        plot_h = h - pad_top - pad_bottom

        if plot_w <= 0 or plot_h <= 0:
            painter.restore()
            return

        min_f = 20.0
        max_f = 20000.0
        log_min = math.log10(min_f)
        log_max = math.log10(max_f)

        db_min = -18.0
        db_max = 12.0
        db_range = db_max - db_min

        def f_to_x(freq: float) -> float:
            lf = math.log10(max(min_f, min(max_f, freq)))
            return pad_left + ((lf - log_min) / (log_max - log_min)) * plot_w

        def db_to_y(db: float) -> float:
            clamped = max(db_min, min(db_max, db))
            return pad_top + ((db_max - clamped) / db_range) * plot_h

        db_lines = [12, 6, 0, -6, -12, -18]
        # The axis carries numbers → monospace for precise alignment (skill §3)
        font_axis = QFont("Consolas", 8, QFont.Weight.Bold)
        font_axis.setStyleHint(QFont.StyleHint.Monospace)
        painter.setFont(font_axis)

        for db in db_lines:
            y = db_to_y(db)
            if db == 0:
                pen_zero = QPen(QColor(C['accent']), 1.5, Qt.PenStyle.SolidLine)
                painter.setPen(pen_zero)
                painter.drawLine(int(pad_left), int(y), int(pad_left + plot_w), int(y))
                painter.setPen(QColor(C['accent']))
                painter.drawText(QRectF(0, y - 8, pad_left - 8, 16), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, "0 dB")
            else:
                pen_grid = QPen(QColor(C['grid']), 1, Qt.PenStyle.DashLine)
                painter.setPen(pen_grid)
                painter.drawLine(int(pad_left), int(y), int(pad_left + plot_w), int(y))
                painter.setPen(QColor(C['muted']))
                label = f"{db:+d} dB"
                painter.drawText(QRectF(0, y - 8, pad_left - 8, 16), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, label)

        grid_freqs = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000]
        for gf in grid_freqs:
            x = f_to_x(gf)
            pen_grid = QPen(QColor(C['grid']), 1, Qt.PenStyle.DashLine)
            painter.setPen(pen_grid)
            painter.drawLine(int(x), int(pad_top), int(x), int(pad_top + plot_h))
            label = f"{int(gf/1000)}k" if gf >= 1000 else str(gf)
            painter.setPen(QColor(C['muted']))
            painter.drawText(QRectF(x - 20, pad_top + plot_h + 4, 40, 18), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, label)

        curve_data = calculate_eq_response_curve(self.filters, num_points=260)
        zero_y = db_to_y(0.0)

        path_line = QPainterPath()
        path_fill = QPainterPath()

        first_pt = True
        for f, db in curve_data:
            x = f_to_x(f)
            y = db_to_y(db)
            if first_pt:
                path_line.moveTo(x, y)
                path_fill.moveTo(x, zero_y)
                path_fill.lineTo(x, y)
                first_pt = False
            else:
                path_line.lineTo(x, y)
                path_fill.lineTo(x, y)

        path_fill.lineTo(f_to_x(20000.0), zero_y)
        path_fill.closeSubpath()

        accent_c = QColor(C['accent'])
        gradient = QLinearGradient(0, pad_top, 0, pad_top + plot_h)
        c_top = QColor(accent_c)
        c_top.setAlpha(60)
        c_bot = QColor(accent_c)
        c_bot.setAlpha(5)
        gradient.setColorAt(0.0, c_top)
        gradient.setColorAt(1.0, c_bot)
        painter.fillPath(path_fill, QBrush(gradient))

        pen_curve = QPen(accent_c, 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path_line, pen_curve)

        font_node = QFont("Segoe UI", 7, QFont.Weight.Bold)
        painter.setFont(font_node)

        last_label_x: Optional[float] = None
        for filt in self.filters:
            if not filt.get('enabled', True):
                continue
            try:
                fc = float(filt['freq'])
                g = float(filt['gain'])
                b_num = str(filt['band'])
                fx = f_to_x(fc)
                fy = db_to_y(g)

                painter.setPen(QPen(QColor(C['text']), 1.5))
                painter.setBrush(QBrush(accent_c))
                painter.drawEllipse(QPointF(fx, fy), 4.5, 4.5)

                # Band number labels must not overlap their neighbours (dense bands in the highs)
                if last_label_x is None or abs(fx - last_label_x) >= 26.0:
                    offset_y = -13 if g >= 0 else 7
                    painter.setPen(accent_c)
                    painter.drawText(QRectF(fx - 15, fy + offset_y, 30, 14), Qt.AlignmentFlag.AlignCenter, f"#{b_num}")
                    last_label_x = fx
            except ValueError:
                continue

        painter.restore()

        # Subtle frame around the graph
        painter.setPen(QPen(QColor(C['border']), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), radius, radius)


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


### =====================================================================
### STYLESHEET (SINGLE SOURCE OF TRUTH — BUILT FROM THE PALETTE)
### =====================================================================
def build_stylesheet() -> str:
    C = COLORS
    return f"""
* {{ outline: none; }}

QMainWindow {{ background-color: {C['deep']}; }}
QWidget {{
    font-family: 'Segoe UI', -apple-system, sans-serif;
    color: {C['text']};
    font-size: 11px;
    selection-background-color: {C['blue']};
    selection-color: #ffffff;
}}

/* ---------------- Dialogy ---------------- */
QDialog, QMessageBox, QInputDialog {{ background-color: {C['surface']}; }}
QDialog QLabel, QMessageBox QLabel, QInputDialog QLabel {{
    color: {C['text']}; font-size: 11px; font-weight: 600;
}}
QDialog QPushButton, QMessageBox QPushButton, QInputDialog QPushButton {{
    background-color: {C['elevated']}; color: {C['text']};
    border: 1px solid {C['border']}; border-radius: 8px;
    padding: 8px 18px; min-width: 84px; font-size: 11px; font-weight: bold;
}}
QDialog QPushButton:hover, QMessageBox QPushButton:hover, QInputDialog QPushButton:hover {{
    background-color: {C['accent']}; color: {C['ink']}; border-color: {C['accent']};
}}
QDialog QPushButton:pressed, QMessageBox QPushButton:pressed, QInputDialog QPushButton:pressed {{
    background-color: {C['accent_hover']}; color: #ffffff;
}}

/* ---------------- Souborové dialogy ---------------- */
QFileDialog QTreeView, QFileDialog QListView, QFileDialog QTableView, QTreeView, QListView {{
    background-color: {C['deep']}; color: {C['text']}; border: 1px solid {C['border']};
    border-radius: 8px; selection-background-color: {C['blue']}; selection-color: #ffffff;
    outline: none; font-size: 11px;
}}
QFileDialog QTreeView::item, QFileDialog QListView::item {{ padding: 5px; color: {C['text']}; }}
QFileDialog QTreeView::item:hover, QFileDialog QListView::item:hover {{ background-color: {C['elevated']}; color: {C['accent']}; }}
QFileDialog QTreeView::item:selected, QFileDialog QListView::item:selected {{ background-color: {C['blue']}; color: #ffffff; }}
QFileDialog QHeaderView::section {{
    background-color: {C['elevated']}; color: {C['accent']}; font-size: 10px; font-weight: bold;
    border: none; border-bottom: 1px solid {C['border']}; padding: 6px;
}}
QFileDialog QToolButton {{
    background-color: {C['elevated']}; color: {C['text']}; border: 1px solid {C['border']};
    border-radius: 6px; padding: 5px 10px; font-size: 11px;
}}
QFileDialog QToolButton:hover {{ background-color: {C['elevated_2']}; border-color: {C['accent']}; }}
QFileDialog QToolButton:pressed {{ background-color: {C['accent']}; color: {C['ink']}; }}

/* ---------------- Plocha obsahu ---------------- */
QScrollArea {{ background-color: {C['deep']}; border: none; }}
QScrollArea > QWidget > QWidget {{ background-color: {C['deep']}; }}
QWidget#content {{ background-color: {C['deep']}; }}

/* ---------------- Karty sekcí ---------------- */
QFrame#card {{
    background-color: {C['elevated']}; border: 1px solid {C['border']}; border-radius: 14px;
}}
QFrame#card:hover {{ border-color: {C['border_hover']}; }}
QFrame#card_alt {{ background-color: {C['surface']}; border: 1px solid {C['border']}; border-radius: 10px; }}
QFrame#tabs_bar {{ background-color: {C['surface']}; border: 1px solid {C['border']}; border-radius: 12px; }}
QFrame#status_console {{
    background-color: {C['deep']}; border: 1px solid {C['border']};
    border-left: 3px solid {C['accent']}; border-radius: 8px;
}}
QFrame#step_box {{ background-color: {C['surface']}; border: 1px solid {C['border']}; border-radius: 8px; }}

/* ---------------- Texty ---------------- */
QLabel#title {{ font-size: 17px; font-weight: bold; color: {C['text']}; }}
QLabel#card_title {{ font-size: 11px; font-weight: bold; color: {C['accent']}; }}
QLabel#start_title {{ font-size: 11px; font-weight: bold; color: {C['ok']}; }}
QLabel#card_subtitle {{ font-size: 10px; color: {C['muted']}; }}
QLabel#label_normal {{ font-size: 11px; color: {C['body']}; }}
QLabel#chip {{
    background-color: {C['blue']}; color: #ffffff; border-radius: 8px;
    padding: 4px 10px; font-size: 10px; font-weight: bold;
}}
QLabel#chip_stats {{
    background-color: {C['elevated_2']}; color: {C['body']}; border: 1px solid {C['border']};
    border-radius: 8px; padding: 4px 10px; font-size: 10px; font-weight: bold;
}}
QLabel#status_badge {{
    background-color: {C['elevated']}; color: {C['accent']}; border: 1px solid {C['border']};
    border-radius: 8px; padding: 6px 12px; font-weight: bold; font-size: 10px;
}}
QLabel#failsafe_note {{ color: {C['err']}; font-weight: bold; font-size: 10px; }}
QLabel#step_tag {{ font-size: 9px; font-weight: bold; color: {C['muted']}; }}
QLabel#step_val {{ font-size: 10px; font-weight: bold; color: {C['warn']}; }}

/* ---------------- Vstupy ---------------- */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background-color: {C['deep']}; border: 1px solid {C['border']}; border-radius: 8px;
    padding: 7px 10px; font-size: 11px; color: {C['text']};
}}
QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {{ border-color: {C['border_hover']}; }}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
    border: 1px solid {C['accent']}; background-color: #0e1626;
}}
QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled, QComboBox:disabled {{
    color: {C['dim']}; background-color: {C['surface']}; border-color: {C['border']};
}}
QComboBox::drop-down {{ border: none; width: 26px; }}
QComboBox::down-arrow {{
    border-left: 4px solid transparent; border-right: 4px solid transparent;
    border-top: 5px solid {C['accent']}; margin-right: 6px;
}}
QComboBox QAbstractItemView {{
    background-color: {C['surface']}; color: {C['text']}; border: none;
    selection-background-color: {C['blue']}; selection-color: #ffffff; outline: none;
}}
QComboBox QAbstractItemView::item {{ min-height: 28px; padding: 4px 10px; color: {C['text']}; }}
QComboBox QAbstractItemView::item:hover {{ background-color: {C['elevated']}; color: {C['accent']}; }}
QComboBox QAbstractItemView::item:selected {{ background-color: {C['blue']}; color: #ffffff; }}
QSpinBox::up-button, QSpinBox::down-button {{
    background-color: {C['elevated_2']}; border: 1px solid {C['border']};
    border-radius: 5px; width: 18px; margin: 1px;
}}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {{ background-color: {C['accent']}; border-color: {C['accent']}; }}
QSpinBox::up-button:pressed, QSpinBox::down-button:pressed {{ background-color: {C['accent_hover']}; }}

/* ---------------- Zaškrtávací a přepínací prvky ---------------- */
QCheckBox, QRadioButton {{ font-size: 11px; color: {C['body']}; spacing: 8px; }}
QCheckBox::indicator, QRadioButton::indicator {{
    width: 16px; height: 16px; border: 1.5px solid {C['accent']};
    background-color: {C['deep']}; border-radius: 4px;
}}
QCheckBox::indicator:hover, QRadioButton::indicator:hover {{ background-color: {C['elevated_2']}; }}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
    background-color: {C['accent']}; border-color: {C['accent']};
}}
QCheckBox::indicator:disabled, QRadioButton::indicator:disabled {{
    border-color: {C['border']}; background-color: {C['surface']};
}}
QRadioButton::indicator {{ border-radius: 8px; }}

/* ---------------- Tlačítka ---------------- */
QPushButton {{
    background-color: {C['elevated']}; color: {C['text']}; border: 1px solid {C['border']};
    border-radius: 8px; padding: 8px 14px; font-size: 11px; font-weight: 600;
}}
QPushButton:hover {{ background-color: {C['elevated_2']}; border-color: {C['accent']}; color: {C['text']}; }}
QPushButton:pressed {{ background-color: {C['accent']}; color: {C['ink']}; }}
QPushButton:disabled {{ background-color: {C['elevated']}; color: {C['dim']}; border-color: {C['border']}; }}
QPushButton:focus {{ border-color: {C['accent']}; }}
QPushButton#btn_accent {{ background-color: {C['accent']}; color: {C['ink']}; border: none; }}
QPushButton#btn_accent:hover {{ background-color: {C['accent_hover']}; color: #ffffff; }}
QPushButton#btn_accent:pressed {{ background-color: #0369a1; color: #ffffff; }}
QPushButton#btn_accent:disabled {{ background-color: {C['elevated']}; color: {C['dim']}; }}
QPushButton#btn_purple {{ background-color: {C['purple']}; color: #ffffff; border: none; padding: 12px; font-size: 11px; border-radius: 10px; }}
QPushButton#btn_purple:hover {{ background-color: {C['purple_hover']}; }}
QPushButton#btn_purple:pressed {{ background-color: #6d28d9; }}
QPushButton#btn_purple:disabled {{ background-color: {C['elevated_2']}; color: {C['dim']}; }}
QPushButton#btn_start {{
    background-color: {C['ok']}; color: #ffffff; border: none;
    font-size: 12px; padding: 12px; border-radius: 10px;
}}
QPushButton#btn_start:hover {{ background-color: {C['ok_hover']}; }}
QPushButton#btn_start:pressed {{ background-color: #047857; }}
QPushButton#btn_start:disabled {{ background-color: {C['elevated_2']}; color: {C['dim']}; }}
QPushButton#btn_danger {{
    background-color: rgba(248, 113, 113, 0.10); color: {C['err']};
    border: 1px solid rgba(248, 113, 113, 0.35);
}}
QPushButton#btn_danger:hover {{ background-color: {C['err']}; color: #ffffff; border-color: {C['err']}; }}
QPushButton#btn_danger:disabled {{ background-color: {C['elevated']}; color: {C['dim']}; border-color: {C['border']}; }}

/* ---------------- Popisek sekce (malý tučný) ---------------- */
QLabel#section_tag {{ color: {C['muted']}; font-size: 10px; font-weight: bold; }}

/* ---------------- Přepínač pohledů (Analýza × Zápis) ---------------- */
QPushButton#view_btn {{
    background-color: {C['elevated_2']}; color: {C['body']}; border: 1px solid {C['border']};
    border-radius: 9px; padding: 8px 22px; font-weight: 700; font-size: 11px;
}}
QPushButton#view_btn:hover {{ background-color: {C['elevated']}; color: {C['accent']}; border-color: {C['accent']}; }}
QPushButton#view_btn:checked {{
    background-color: {C['accent']}; color: {C['ink']}; border: 1px solid {C['accent']};
}}

/* ---------------- Tabulka pásem ---------------- */
QTableWidget {{
    background-color: {C['deep']}; alternate-background-color: #101a2e;
    border: 1px solid {C['border']}; border-radius: 8px; gridline-color: {C['grid']};
    font-size: 11px; color: {C['text']};
}}
QTableWidget::item {{ padding: 6px 8px; border: none; }}
QTableWidget::item:selected {{ background-color: {C['blue']}; color: #ffffff; }}
QHeaderView::section {{
    background-color: {C['elevated']}; color: {C['accent']}; font-size: 10px; font-weight: bold;
    border: none; border-bottom: 1px solid {C['border']}; padding: 8px;
}}
QTableCornerButton::section {{ background-color: {C['elevated']}; border: none; border-bottom: 1px solid {C['border']}; }}

/* ---------------- Scrollbary ---------------- */
QScrollBar:vertical {{ background-color: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background-color: {C['border']}; min-height: 30px; border-radius: 5px; }}
QScrollBar::handle:vertical:hover {{ background-color: {C['accent']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background-color: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background-color: {C['border']}; min-width: 30px; border-radius: 5px; }}
QScrollBar::handle:horizontal:hover {{ background-color: {C['accent']}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ---------------- Progress bar ---------------- */
QProgressBar {{
    background-color: {C['deep']}; border: 1px solid {C['border']}; border-radius: 6px;
    min-height: 12px; color: {C['body']}; font-size: 9px; font-weight: bold; text-align: center;
}}
QProgressBar::chunk {{
    border-radius: 5px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {C['accent']}, stop:0.55 {C['ok']}, stop:1 {C['purple']});
}}

/* ---------------- Tooltip ---------------- */
QToolTip {{
    background-color: {C['elevated']}; color: {C['text']};
    border: 1px solid {C['accent']}; padding: 6px; border-radius: 6px; font-size: 11px;
}}
"""

QSS_STYLE = build_stylesheet()

### =====================================================================
### MAIN APPLICATION WINDOW (PYQT6 MODERN UI)
### =====================================================================
class ComboPopup(QComboBox):
    """QComboBox with a dark dropdown list.

    Without a fix, Qt (Fusion) draws its own light "menu" frame around the list,
    which shows up as a white stripe in a dark theme. After the popup opens we
    recolor it with the surface color — note the CSS frame must NOT contain the
    ``border`` property (it causes a light stripe inside the list), a plain
    ``background-color`` is enough.
    """

    def showPopup(self):
        super().showPopup()
        popup = self.view().window()
        if popup is not self.window():
            popup.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            popup.setStyleSheet(f"QFrame {{ background-color: {COLORS['surface']}; }}")


class ChannelEditDialog(QDialog):
    """Dialog for adding/editing a channel: name + optional tags/aliases.

    Tags drive the bulk import: a file containing 'FLT' in its name is assigned
    exactly to the channel tagged FLT (with priority over the fixed patterns).
    Styling is inherited from the global QSS (QDialog, QLineEdit, btn_accent).
    """

    def __init__(self, parent=None, name: str = "", tags: Optional[List[str]] = None):
        super().__init__(parent)
        self.setWindowTitle(_t("Kanál"))
        self.setModal(True)
        self.setMinimumWidth(400)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(12)

        lbl_name = QLabel(_t("Název kanálu"))
        self.edit_name = QLineEdit(name)
        self.edit_name.setPlaceholderText(_t("např. Levý přední tweeter"))
        lay.addWidget(lbl_name)
        lay.addWidget(self.edit_name)

        lbl_tags = QLabel(_t("Zkratky / aliasy pro hromadný import"))
        self.edit_tags = QLineEdit(", ".join(tags) if tags else "")
        self.edit_tags.setPlaceholderText(_t("např. FLT, TW — soubor s FLT v názvu se přiřadí sem"))
        lay.addWidget(lbl_tags)
        lay.addWidget(self.edit_tags)

        btns = QHBoxLayout()
        btns.setContentsMargins(0, 8, 0, 0)
        btns.addStretch(1)
        btn_cancel = QPushButton(_t("Zrušit"))
        btn_cancel.setMinimumWidth(96)
        btn_cancel.clicked.connect(self.reject)
        btn_ok = QPushButton(_t("Uložit"))
        btn_ok.setObjectName("btn_accent")
        btn_ok.setMinimumWidth(96)
        btn_ok.setDefault(True)
        btn_ok.clicked.connect(self.accept)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_ok)
        lay.addLayout(btns)

    def tags_value(self) -> List[str]:
        return parse_tags(self.edit_tags.text())


class NakamichiMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rew2DSP")
        self.setMinimumSize(640, 620)
        self.setStyleSheet(QSS_STYLE)
        self._init_window_state()

        self._config_file = self._get_config_path()
        self.profiles: List[ChannelProfile] = []
        self.active_profile_idx: int = 0
        self.calibrated_points: Optional[List[Point]] = None

        self.calib_worker: Optional[CalibrationWorker] = None
        self.auto_worker: Optional[AutomationWorker] = None

        self._init_default_profiles()
        self._load_config()

        self._build_ui()
        self._check_pyautogui()
        self.refresh_active_profile_ui()
        self._restore_window_state()

    def _init_window_state(self):
        self._settings = QSettings("Studio", "NakamichiDSP")
        # Window size per view: import = wide graph, export = narrow column
        self._view_widths = {0: 920, 1: 660}
        # Minimum view height so all cards are visible without scrolling
        # (measured: chrome 182 + import 740 / export 781, rounded to 8)
        self._view_min_heights = {0: 928, 1: 968}
        self._default_height = 928

    def _restore_window_state(self):
        try:
            last_view = int(self._settings.value("last_view", 0) or 0)
        except (TypeError, ValueError):
            last_view = 0
        geom = self._settings.value("geometry")
        if geom is not None and len(geom) > 0:
            self.restoreGeometry(geom)
            height = self.height()
        else:
            height = self._default_height
        target_w = self._view_widths.get(last_view, 920)
        self.resize(target_w, height)
        if hasattr(self, 'view_stack'):
            self._set_view(last_view, animate=False)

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
        C = COLORS
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        root = QHBoxLayout(central_widget)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._build_content(root, C)

    def _build_content(self, root: QHBoxLayout, C: dict):
        self.content_wrap = QWidget()
        self.content_wrap.setObjectName("content")
        main_layout = QVBoxLayout(self.content_wrap)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(8)

        # -------------------------------------------------------------
        # 1. TOP BAR (compact row)
        # -------------------------------------------------------------
        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)

        lbl_title = QLabel("🎛️ Rew2DSP")
        lbl_title.setObjectName("title")
        top_bar.addWidget(lbl_title)

        top_bar.addStretch()

        self.combo_lang = ComboPopup()
        self.combo_lang.addItem("English", "en")
        self.combo_lang.addItem("Čeština", "cs")
        self.combo_lang.setFixedWidth(110)
        self.combo_lang.setCursor(Qt.CursorShape.PointingHandCursor)
        self.combo_lang.setToolTip(_t("Jazyk rozhraní (čeština / angličtina)"))
        lang_ix = self.combo_lang.findData(LANG)
        self.combo_lang.setCurrentIndex(lang_ix if lang_ix >= 0 else 0)
        self.combo_lang.currentIndexChanged.connect(self._on_lang_changed)
        top_bar.addWidget(self.combo_lang)

        self.badge_status = QLabel(_t("● PŘIPRAVENO"))
        self.badge_status.setObjectName("status_badge")
        top_bar.addWidget(self.badge_status)
        self._update_badge(_t("● PŘIPRAVENO"), C['accent'])

        main_layout.addLayout(top_bar)

        # -------------------------------------------------------------
        # 2. CHANNEL SELECTION + CHANNEL MANAGEMENT (compact)
        # -------------------------------------------------------------
        self.tabs_container = QWidget()
        self.tabs_container.setObjectName("tabs_bar")
        tabs_inner = QHBoxLayout(self.tabs_container)
        tabs_inner.setContentsMargins(8, 8, 8, 8)
        tabs_inner.setSpacing(8)

        lbl_chan = QLabel(_t("KANÁL:"))
        lbl_chan.setObjectName("section_tag")
        tabs_inner.addWidget(lbl_chan)

        self.combo_channel = ComboPopup()
        self.combo_channel.setMinimumWidth(280)
        self.combo_channel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.combo_channel.setToolTip(_t("Vyberte reproduktor / kanál, se kterým pracujete"))
        self.combo_channel.currentIndexChanged.connect(self.select_channel)
        tabs_inner.addWidget(self.combo_channel)

        tabs_inner.addStretch(1)

        btn_add_ch = QPushButton(_t("＋ Přidat"))
        btn_add_ch.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add_ch.setToolTip(_t("Přidat nový kanál / profil"))
        btn_add_ch.clicked.connect(self.add_new_channel)
        tabs_inner.addWidget(btn_add_ch)

        btn_edit_ch = QPushButton(_t("✏️ Upravit"))
        btn_edit_ch.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_edit_ch.setToolTip(_t("Upravit název / zkratky kanálu (zkratky řídí hromadný import)"))
        btn_edit_ch.clicked.connect(self.edit_current_channel)
        tabs_inner.addWidget(btn_edit_ch)

        btn_del_ch = QPushButton(_t("🗑 Smazat"))
        btn_del_ch.setObjectName("btn_danger")
        btn_del_ch.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_del_ch.setToolTip(_t("Smazat aktuálně vybraný kanál"))
        btn_del_ch.clicked.connect(self.delete_current_channel)
        tabs_inner.addWidget(btn_del_ch)

        main_layout.addWidget(self.tabs_container)
        self._render_channel_tabs()

        # -------------------------------------------------------------
        # 3. VIEW SWITCH: ANALYSIS × WRITE TO DSP
        # -------------------------------------------------------------
        view_switch = QFrame()
        view_switch.setObjectName("tabs_bar")
        vs_layout = QHBoxLayout(view_switch)
        vs_layout.setContentsMargins(8, 8, 8, 8)
        vs_layout.setSpacing(8)

        self.view_buttons: List[QPushButton] = []
        self.view_group = QButtonGroup(self)
        self.view_group.setExclusive(True)
        view_defs = [
            (_t("📥 Import a analýza"), _t("Import REW souborů, grafy EQ křivek a tabulka pásem kanálů  [Ctrl+1]")),
            (_t("📤 Export do DSP"), _t("Vše pro zápis filtrů do DSP softwaru  [Ctrl+2]")),
        ]
        for view_idx, (vtext, vtip) in enumerate(view_defs):
            vbtn = QPushButton(vtext)
            vbtn.setObjectName("view_btn")
            vbtn.setCheckable(True)
            vbtn.setToolTip(vtip)
            vbtn.setCursor(Qt.CursorShape.PointingHandCursor)
            vbtn.clicked.connect(lambda checked=False, idx=view_idx: self._set_view(idx))
            self.view_group.addButton(vbtn, view_idx)
            self.view_buttons.append(vbtn)
            vs_layout.addWidget(vbtn)
        vs_layout.addStretch()
        self.view_buttons[0].setChecked(True)

        # View shortcuts (skill §7: keyboard control)
        sc_import = QShortcut(QKeySequence("Ctrl+1"), self)
        sc_import.activated.connect(lambda: self._set_view(0))
        sc_export = QShortcut(QKeySequence("Ctrl+2"), self)
        sc_export.activated.connect(lambda: self._set_view(1))

        main_layout.addWidget(view_switch)

        # -------------------------------------------------------------
        # 4. VIEW STACK
        # -------------------------------------------------------------
        self.view_stack = QStackedWidget()
        self.view_stack.setStyleSheet("QStackedWidget { background: transparent; border: none; }")
        self.view_stack.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # --- VIEW A: ANALYSIS & FILTERS ---
        self.page_analyze = QWidget()
        pa_layout = QVBoxLayout(self.page_analyze)
        pa_layout.setContentsMargins(0, 0, 0, 0)
        pa_layout.setSpacing(16)

        # CARD 1: File selection
        self.card_file = QFrame()
        self.card_file.setObjectName("card")
        cf_layout = QVBoxLayout(self.card_file)
        cf_layout.setContentsMargins(16, 16, 16, 16)
        cf_layout.setSpacing(8)

        cf_head = QHBoxLayout()
        lbl_cf1 = QLabel(_t("📁 REW SOUBOR PRO KANÁL"))
        lbl_cf1.setObjectName("card_title")
        self.lbl_channel_tag = QLabel(_t("Aktivní kanál"))
        self.lbl_channel_tag.setObjectName("chip")
        cf_head.addWidget(lbl_cf1)
        cf_head.addStretch()
        cf_head.addWidget(self.lbl_channel_tag)
        cf_layout.addLayout(cf_head)

        cf_row = QHBoxLayout()
        cf_row.setSpacing(8)
        self.edit_file_path = QLineEdit(_t("Zatím nenačten žádný soubor..."))
        self.edit_file_path.setReadOnly(True)
        btn_browse = QPushButton(_t("Procházet…"))
        btn_browse.setObjectName("btn_accent")
        btn_browse.setToolTip(_t("Vyberte REW export (*.txt) pro aktivní kanál"))
        btn_browse.clicked.connect(self.load_single_file)
        cf_row.addWidget(self.edit_file_path)
        cf_row.addWidget(btn_browse)
        btn_batch = QPushButton(_t("📂 Hromadný import…"))
        btn_batch.setToolTip(_t("Načte více REW souborů najednou a přiřadí je ke kanálům podle názvu"))
        btn_batch.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_batch.clicked.connect(self.batch_load_files)
        cf_row.addWidget(btn_batch)
        cf_layout.addLayout(cf_row)
        pa_layout.addWidget(self.card_file)

        # CARD 2: Frequency response (vector EQ widget)
        self.card_graph = QFrame()
        self.card_graph.setObjectName("card")
        cg_layout = QVBoxLayout(self.card_graph)
        cg_layout.setContentsMargins(16, 16, 16, 16)
        cg_layout.setSpacing(8)

        cg_head = QHBoxLayout()
        lbl_cg = QLabel(_t("📈 FREKVENČNÍ ODEZVA EKVALIZÉRU (EQ CURVE)"))
        lbl_cg.setObjectName("card_title")
        lbl_cg_sub = QLabel(_t("20 Hz – 20 kHz | Logaritmická osa"))
        lbl_cg_sub.setObjectName("card_subtitle")
        cg_head.addWidget(lbl_cg)
        cg_head.addStretch()
        cg_head.addWidget(lbl_cg_sub)
        cg_layout.addLayout(cg_head)

        self.eq_widget = EQCurveWidget()
        cg_layout.addWidget(self.eq_widget)
        pa_layout.addWidget(self.card_graph)

        # CARD 3: Band table
        self.card_table = QFrame()
        self.card_table.setObjectName("card")
        ct_layout = QVBoxLayout(self.card_table)
        ct_layout.setContentsMargins(16, 16, 16, 16)
        ct_layout.setSpacing(8)

        ct_head = QHBoxLayout()
        lbl_ct = QLabel(_t("🎚️ PÁSMA EKVALIZÉRU A STATISTIKY"))
        lbl_ct.setObjectName("card_title")
        self.lbl_stats = QLabel(_t("Pásma: 0 | Rozsah: -- | Gain: --"))
        self.lbl_stats.setObjectName("chip_stats")
        ct_head.addWidget(lbl_ct)
        ct_head.addStretch()
        ct_head.addWidget(self.lbl_stats)
        ct_layout.addLayout(ct_head)

        self.table_filters = QTableWidget(0, 5)
        self.table_filters.setHorizontalHeaderLabels([
            _t("# Pásmo"), _t("Frekvence (Hz)"), _t("Zisk (dB)"), _t("Šířka (Q)"), _t("Stav")
        ])
        self.table_filters.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_filters.verticalHeader().setVisible(False)
        self.table_filters.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_filters.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table_filters.setAlternatingRowColors(True)
        ct_layout.addWidget(self.table_filters)

        pa_layout.addWidget(self.card_table)

        # --- VIEW B: WRITE TO DSP ---
        self.page_write = QWidget()
        pw_layout = QVBoxLayout(self.page_write)
        pw_layout.setContentsMargins(0, 0, 0, 0)
        pw_layout.setSpacing(16)
        pw_inner = QWidget()
        pw_inner.setMaximumWidth(660)
        pw_inner_layout = QVBoxLayout(pw_inner)
        pw_inner_layout.setContentsMargins(0, 0, 0, 0)
        pw_inner_layout.setSpacing(16)

        # CARD 4: DSP parameters
        self.card_dsp = QFrame()
        self.card_dsp.setObjectName("card")
        cd_layout = QVBoxLayout(self.card_dsp)
        cd_layout.setContentsMargins(16, 16, 16, 16)
        cd_layout.setSpacing(8)

        cd_head = QHBoxLayout()
        lbl_cd = QLabel(_t("⚙️ PARAMETRY DSP HARDWARE"))
        lbl_cd.setObjectName("card_title")
        cd_head.addWidget(lbl_cd)
        cd_head.addStretch()
        cd_layout.addLayout(cd_head)

        grid_dsp = QGridLayout()
        grid_dsp.setHorizontalSpacing(12)
        grid_dsp.setVerticalSpacing(8)

        lbl_max = QLabel(_t("Max. počet filtrů (1–31):"))
        lbl_max.setObjectName("label_normal")
        lbl_max.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.spin_max_filters = QSpinBox()
        self.spin_max_filters.setRange(1, 31)
        self.spin_max_filters.setValue(31)
        self.spin_max_filters.setFixedWidth(150)
        grid_dsp.addWidget(lbl_max, 0, 0)
        grid_dsp.addWidget(self.spin_max_filters, 0, 1)

        lbl_ord = QLabel(_t("Pořadí zadávání:"))
        lbl_ord.setObjectName("label_normal")
        lbl_ord.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.combo_order = ComboPopup()
        self.combo_order.addItem(_t("Frekvence -> Q -> Gain"), "freq_q_gain")
        self.combo_order.addItem(_t("Frekvence -> Gain -> Q"), "freq_gain_q")
        self.combo_order.setMinimumWidth(220)
        grid_dsp.addWidget(lbl_ord, 1, 0)
        grid_dsp.addWidget(self.combo_order, 1, 1)

        lbl_del = QLabel(_t("Prodleva / pauza (ms):"))
        lbl_del.setObjectName("label_normal")
        lbl_del.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.spin_delay = QSpinBox()
        self.spin_delay.setRange(10, 500)
        self.spin_delay.setSingleStep(10)
        self.spin_delay.setValue(100)
        self.spin_delay.setFixedWidth(150)
        grid_dsp.addWidget(lbl_del, 2, 0)
        grid_dsp.addWidget(self.spin_delay, 2, 1)

        cd_layout.addLayout(grid_dsp)
        pw_inner_layout.addWidget(self.card_dsp)

        # CARD 5: Write mode & calibration
        self.card_mode = QFrame()
        self.card_mode.setObjectName("card")
        cm_layout = QVBoxLayout(self.card_mode)
        cm_layout.setContentsMargins(16, 16, 16, 16)
        cm_layout.setSpacing(8)

        cm_head = QHBoxLayout()
        lbl_cm = QLabel(_t("🎯 ZPŮSOB ZÁPISU & KALIBRACE"))
        lbl_cm.setObjectName("card_title")
        self.lbl_calib_status = QLabel(_t("Nekalibrováno"))
        self.lbl_calib_status.setStyleSheet(f"color: {C['warn']}; font-weight: bold; font-size: 10px;")
        cm_head.addWidget(lbl_cm)
        cm_head.addStretch()
        cm_head.addWidget(self.lbl_calib_status)
        cm_layout.addLayout(cm_head)

        self.rb_mouse = QRadioButton(_t("🖱️ Režim B: Myš (Fyzické klikání) — DOPORUČENO"))
        self.rb_kb = QRadioButton(_t("⌨️ Režim A: Klávesnice (Pouze TAB sekvence)"))
        self.rb_mouse.setChecked(True)
        self.rb_mouse.toggled.connect(self._on_mode_toggled)

        mode_group = QButtonGroup(self)
        mode_group.addButton(self.rb_mouse)
        mode_group.addButton(self.rb_kb)
        cm_layout.addWidget(self.rb_mouse)
        cm_layout.addWidget(self.rb_kb)

        # Write behavior rows (form: label to the right of the input)
        kb_layout = QHBoxLayout()
        lbl_tab = QLabel(_t("Chování TAB:"))
        lbl_tab.setObjectName("label_normal")
        lbl_tab.setFixedWidth(170)
        lbl_tab.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        lbl_tab.setToolTip(_t("Platí jen pro režim A (klávesnice) — pořadí procházení TAB"))
        self.lbl_tab = lbl_tab
        self.combo_tab_mode = ComboPopup()
        self.combo_tab_mode.addItem(_t("Po filtrech (F1->Q1->G1)"), "filters")
        self.combo_tab_mode.addItem(_t("Po řadách (Freq1->Freq2->Freq3)"), "rows")
        self.combo_tab_mode.setMinimumWidth(250)
        self.combo_tab_mode.setToolTip(_t("Platí jen pro režim A (klávesnice) — pořadí procházení TAB"))
        # Default mode = mouse → TAB sequence not used yet (skill §5: disable)
        self.lbl_tab.setEnabled(False)
        self.combo_tab_mode.setEnabled(False)
        kb_layout.addWidget(lbl_tab)
        kb_layout.addWidget(self.combo_tab_mode)
        kb_layout.addStretch()
        cm_layout.addLayout(kb_layout)

        clr_row = QHBoxLayout()
        lbl_clr = QLabel(_t("Mazání hodnoty:"))
        lbl_clr.setObjectName("label_normal")
        lbl_clr.setFixedWidth(170)
        lbl_clr.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.combo_clear = ComboPopup()
        self.combo_clear.addItem(_t("CTRL+A a Backspace (Nejjistější)"), "ctrla")
        self.combo_clear.addItem(_t("Dvojklik"), "dblclick")
        self.combo_clear.addItem(_t("Nic (jen kliknout)"), "none")
        self.combo_clear.setMinimumWidth(250)
        clr_row.addWidget(lbl_clr)
        clr_row.addWidget(self.combo_clear)
        clr_row.addStretch()
        cm_layout.addLayout(clr_row)

        # Format & confirmation of typed values (applies to both modes)
        self.chk_comma = QCheckBox(_t("Změnit desetinnou tečku na čárku ',' (CZ Windows)"))
        self.chk_enter = QCheckBox(_t("Po zapsání každé hodnoty stisknout ENTER"))
        self.chk_enter.setChecked(True)
        self.chk_lock_axis = QCheckBox(_t("🔒 Zamknout osu (zabrání uhýbání myši)"))
        self.chk_lock_axis.setChecked(True)
        cm_layout.addWidget(self.chk_comma)
        cm_layout.addWidget(self.chk_enter)
        cm_layout.addWidget(self.chk_lock_axis)

        # Mouse calibration — action right before starting (hidden in keyboard mode)
        self.calib_box = QFrame()
        self.calib_box.setObjectName("card_alt")
        cb_layout = QVBoxLayout(self.calib_box)
        cb_layout.setContentsMargins(12, 12, 12, 12)
        cb_layout.setSpacing(8)

        steps_row = QHBoxLayout()
        steps_row.setSpacing(4)
        self.step_widgets: List[QLabel] = []
        self.step_tags: List[QLabel] = []
        step_titles = ["1. Freq 1", "2. Q 1", "3. Gain 1", "4. Freq max."]
        for stitle in step_titles:
            s_box = QFrame()
            s_box.setObjectName("step_box")
            sb_layout = QVBoxLayout(s_box)
            sb_layout.setContentsMargins(4, 4, 4, 4)
            sb_layout.setSpacing(2)
            lbl_st = QLabel(stitle)
            lbl_st.setObjectName("step_tag")
            lbl_st.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_val = QLabel("--")
            lbl_val.setObjectName("step_val")
            lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
            sb_layout.addWidget(lbl_st)
            sb_layout.addWidget(lbl_val)
            self.step_tags.append(lbl_st)
            self.step_widgets.append(lbl_val)
            steps_row.addWidget(s_box)
        cb_layout.addLayout(steps_row)

        self.btn_calibrate = QPushButton(_t("🎯 Spustit kalibraci myši (4 body)"))
        self.btn_calibrate.setObjectName("btn_accent")
        self.btn_calibrate.clicked.connect(self.start_calibration)
        cb_layout.addWidget(self.btn_calibrate)

        cm_layout.addWidget(self.calib_box)
        pw_inner_layout.addWidget(self.card_mode)

        # CARD 6: Run automation
        self.card_start = QFrame()
        self.card_start.setObjectName("card")
        cs_layout = QVBoxLayout(self.card_start)
        cs_layout.setContentsMargins(16, 16, 16, 16)
        cs_layout.setSpacing(8)

        cs_head = QHBoxLayout()
        lbl_cs = QLabel(_t("🚀 SPUŠTĚNÍ AUTOMATIZACE"))
        lbl_cs.setObjectName("start_title")
        cs_head.addWidget(lbl_cs)
        cs_head.addStretch()
        cs_layout.addLayout(cs_head)

        btn_grid = QHBoxLayout()
        btn_grid.setSpacing(8)
        self.btn_start_active = QPushButton(_t("▶ ZAPSAT AKTIVNÍ PROFIL"))
        self.btn_start_active.setObjectName("btn_start")
        self.btn_start_active.clicked.connect(self.start_automation_active)

        self.btn_start_all = QPushButton(_t("🎛️ ASISTENT: VŠECHNY"))
        self.btn_start_all.setObjectName("btn_purple")
        self.btn_start_all.clicked.connect(self.start_automation_all)

        btn_grid.addWidget(self.btn_start_active, 1)
        btn_grid.addWidget(self.btn_start_all, 1)
        cs_layout.addLayout(btn_grid)

        delay_row = QHBoxLayout()
        delay_row.setSpacing(8)
        lbl_cd = QLabel(_t("Prodleva před zápisem kanálu (s):"))
        lbl_cd.setObjectName("label_normal")
        lbl_cd.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.spin_countdown = QSpinBox()
        self.spin_countdown.setRange(3, 10)
        self.spin_countdown.setSingleStep(1)
        self.spin_countdown.setValue(5)
        self.spin_countdown.setFixedWidth(90)
        delay_row.addWidget(lbl_cd)
        delay_row.addWidget(self.spin_countdown)
        delay_row.addStretch()
        cs_layout.addLayout(delay_row)

        self.progressbar = QProgressBar()
        self.progressbar.setValue(0)
        self.progressbar.setTextVisible(True)
        self.progressbar.setFormat("%p%")
        cs_layout.addWidget(self.progressbar)

        self.status_box = QFrame()
        self.status_box.setObjectName("status_console")
        sb_l = QVBoxLayout(self.status_box)
        sb_l.setContentsMargins(12, 8, 12, 8)
        self.lbl_status = QLabel(_t("Připraveno. Vyberte kanál nebo načtěte soubory."))
        self.lbl_status.setStyleSheet(f"color: {C['accent']}; font-weight: bold; font-size: 11px;")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb_l.addWidget(self.lbl_status)
        cs_layout.addWidget(self.status_box)

        lbl_failsafe = QLabel(_t("⚠️ NOUZOVÉ ZASTAVENÍ: Trhněte myší do libovolného rohu obrazovky!"))
        lbl_failsafe.setObjectName("failsafe_note")
        lbl_failsafe.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_failsafe.setWordWrap(True)
        cs_layout.addWidget(lbl_failsafe)

        pw_inner_layout.addWidget(self.card_start)
        pw_layout.addWidget(pw_inner, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        pw_layout.addStretch(1)

        # Each view has its own scroll area (stays compact while writing)
        self.analyze_scroll = QScrollArea()
        self.analyze_scroll.setWidgetResizable(True)
        self.analyze_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.analyze_scroll.setWidget(self.page_analyze)

        self.write_scroll = QScrollArea()
        self.write_scroll.setWidgetResizable(True)
        self.write_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.write_scroll.setWidget(self.page_write)

        self.view_stack.addWidget(self.analyze_scroll)
        self.view_stack.addWidget(self.write_scroll)
        main_layout.addWidget(self.view_stack, 1)

        self._apply_pending_settings()
        root.addWidget(self.content_wrap, 1)

    def _set_view(self, idx: int, animate: bool = True):
        if 0 <= idx < len(self.view_buttons):
            self.view_buttons[idx].setChecked(True)
        if hasattr(self, 'view_stack'):
            self.view_stack.setCurrentIndex(idx)
        self._resize_for_view(idx, animate)

    def _resize_for_view(self, idx: int, animate: bool = True):
        target_w = self._view_widths.get(idx, 920)
        # Height: never smaller than what the view needs (grow only), never off-screen
        target_h = max(self.height(), self._view_min_heights.get(idx, 928))
        screen = self.screen()
        if screen is not None:
            target_h = min(target_h, max(self.minimumHeight(), screen.availableGeometry().height() - 40))
        if animate and self.isVisible():
            try:
                self._size_anim.stop()
            except AttributeError:
                pass
            anim = QPropertyAnimation(self, b"size", self)
            anim.setDuration(240)
            anim.setStartValue(self.size())
            anim.setEndValue(QSize(target_w, target_h))
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._size_anim = anim
            anim.start()
        else:
            self.resize(target_w, target_h)

    def _update_badge(self, text: str, color: str):
        self.badge_status.setText(text)
        self.badge_status.setStyleSheet(
            f"background-color: {COLORS['elevated']}; color: {color};"
            f"border: 1px solid {COLORS['border']}; border-radius: 8px;"
            f"padding: 6px 12px; font-weight: bold; font-size: 10px;"
        )

    def _render_channel_tabs(self):
        self.combo_channel.blockSignals(True)
        self.combo_channel.clear()
        for prof in self.profiles:
            count = len(prof.filters)
            text = f"{prof.name}" + (f"   ·   {count}×" if count > 0 else "")
            self.combo_channel.addItem(text)
        self.combo_channel.setCurrentIndex(self.active_profile_idx)
        self.combo_channel.blockSignals(False)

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
            QMessageBox.warning(self, _t("Upozornění"), _t("Nelze smazat jediný zbývající kanál."))
            return
        curr = self.profiles[self.active_profile_idx]
        reply = QMessageBox.question(self, _t("Smazat kanál"), _tf("Opravdu chcete smazat kanál '{name}'?", name=curr.name))
        if reply == QMessageBox.StandardButton.Yes:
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
        if not paths:
            return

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
            QMessageBox.information(self, _t("Hromadný import dokončen"),
                                    _tf("Načteno {count} souborů:\n\n{summary}", count=loaded_count, summary=summary))
            self.lbl_status.setText(_tf("✓ Hromadný import: Načteno {count} souborů.", count=loaded_count))
            self.lbl_status.setStyleSheet(f"color: {COLORS['ok']}; font-weight: bold;")
            self._update_badge(_t("● IMPORT OK"), COLORS['ok'])

    def refresh_active_profile_ui(self):
        if not self.profiles:
            return

        prof = self.profiles[self.active_profile_idx]
        self.lbl_channel_tag.setText(_tf("Aktivní: {name}", name=prof.name))
        self.edit_file_path.setText(prof.file_path or _t("Zatím nenačten žádný soubor..."))

        filters = prof.filters
        self.table_filters.setRowCount(len(filters))
        if filters:
            font_num = QFont("Consolas", 10)
            font_num.setStyleHint(QFont.StyleHint.Monospace)
            for row_idx, filt in enumerate(filters):
                item_band = QTableWidgetItem(str(filt['band']))
                item_band.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item_band.setFont(font_num)
                item_freq = QTableWidgetItem(f"{filt['freq']} Hz")
                item_freq.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item_freq.setFont(font_num)

                gain_val = float(filt['gain'])
                gain_col = QColor(COLORS['ok']) if gain_val >= 0 else QColor(COLORS['err'])
                item_gain = QTableWidgetItem(f"{filt['gain']} dB")
                item_gain.setForeground(gain_col)
                item_gain.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item_gain.setFont(font_num)

                item_q = QTableWidgetItem(str(filt['q']))
                item_q.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item_q.setFont(font_num)

                item_status = QTableWidgetItem(_t("Aktivní") if filt.get('enabled', True) else _t("Vypnuto"))
                item_status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                self.table_filters.setItem(row_idx, 0, item_band)
                self.table_filters.setItem(row_idx, 1, item_freq)
                self.table_filters.setItem(row_idx, 2, item_gain)
                self.table_filters.setItem(row_idx, 3, item_q)
                self.table_filters.setItem(row_idx, 4, item_status)

            freqs = [float(f['freq']) for f in filters if f['freq'].replace('.', '', 1).isdigit()]
            gains = [float(f['gain']) for f in filters if f['gain'].replace('.', '', 1).replace('-', '', 1).isdigit()]
            min_f = min(freqs) if freqs else 0
            max_f = max(freqs) if freqs else 0
            max_g = max(gains) if gains else 0
            min_g = min(gains) if gains else 0

            self.lbl_stats.setText(_tf("Pásma: {n} | Rozsah: {rf}–{rt} Hz | Gain: {lg}/{hg} dB",
                                    n=len(filters), rf=f"{min_f:.0f}", rt=f"{max_f:.0f}",
                                    lg=f"{min_g:+.1f}", hg=f"{max_g:+.1f}"))
        else:
            self.lbl_stats.setText(_t("Pásma: 0 | Rozsah: -- | Gain: --"))

        self.eq_widget.set_filters(filters)
        self.check_ready()

    def _on_mode_toggled(self):
        is_mouse = self.rb_mouse.isChecked()
        self.calib_box.setVisible(is_mouse)          # calibration belongs to the mouse only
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
            self.lbl_status.setStyleSheet(f"color: {COLORS['warn']}; font-weight: bold;")

    def check_ready(self):
        has_active_filters = bool(self.profiles and self.profiles[self.active_profile_idx].filters)
        has_any_filters = any(bool(p.filters) for p in self.profiles)
        is_mouse = self.rb_mouse.isChecked()
        is_calibrated = (self.calibrated_points is not None) if is_mouse else True

        self.btn_start_active.setEnabled(has_active_filters and is_calibrated)
        self.btn_start_all.setEnabled(has_any_filters and is_calibrated)

        if self.calibrated_points:
            p0, p3 = self.calibrated_points[0], self.calibrated_points[3]
            dx, dy = int(p3.x - p0.x), int(p3.y - p0.y)
            self.lbl_calib_status.setText(_tf("✓ Zkalibrováno (ΔX:{dx}, ΔY:{dy})", dx=dx, dy=dy))
            self.lbl_calib_status.setStyleSheet(f"color: {COLORS['ok']}; font-weight: bold; font-size: 10px;")
            for idx, pt in enumerate(self.calibrated_points):
                self.step_widgets[idx].setText(f"[{int(pt.x)}, {int(pt.y)}]")
                self.step_widgets[idx].setStyleSheet(f"font-size: 10px; font-weight: bold; color: {COLORS['ok']};")

    def start_calibration(self):
        if not PYAUTOGUI_AVAILABLE:
            QMessageBox.critical(self, _t("Chyba"), _t("Knihovna 'pyautogui' není nainstalována."))
            return

        self.btn_calibrate.setEnabled(False)
        self.btn_start_active.setEnabled(False)
        self.btn_start_all.setEnabled(False)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(False)

        max_f = self.spin_max_filters.value()
        if hasattr(self, 'step_tags') and len(self.step_tags) == 4:
            self.step_tags[3].setText(f"4. Freq {max_f}.")

        self.calib_worker = CalibrationWorker(max_filters=max_f)
        self.calib_worker.step_updated.connect(self._on_calib_step_updated)
        self.calib_worker.countdown_updated.connect(self._on_calib_countdown)
        self.calib_worker.calibration_finished.connect(self._on_calib_finished)
        self.calib_worker.calibration_failed.connect(self._on_calib_failed)
        self.calib_worker.start()

    def _on_calib_step_updated(self, idx: int, coords: str, color_hex: str):
        self.step_widgets[idx].setText(coords)
        self.step_widgets[idx].setStyleSheet(f"font-size: 10px; font-weight: bold; color: {color_hex};")

    def _on_calib_countdown(self, msg: str, color_hex: str):
        self.lbl_status.setText(msg)
        self.lbl_status.setStyleSheet(f"color: {color_hex}; font-weight: bold;")
        self._update_badge(_t("● KALIBRACE"), COLORS['warn'])

    def _on_calib_finished(self, points: List[Point]):
        self.calibrated_points = points
        self.save_config()
        self.btn_calibrate.setEnabled(True)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(True)
        self.lbl_status.setText(_t("✓ Kalibrace mřížky byla úspěšně uložena!"))
        self.lbl_status.setStyleSheet(f"color: {COLORS['ok']}; font-weight: bold;")
        self._update_badge(_t("● ZKALIBROVÁNO"), COLORS['ok'])
        self.check_ready()

    def _on_calib_failed(self, err: str):
        self.btn_calibrate.setEnabled(True)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(True)
        self.lbl_status.setText(_tf("Chyba při kalibraci: {err}", err=err))
        self.lbl_status.setStyleSheet(f"color: {COLORS['err']}; font-weight: bold;")
        self._update_badge(_t("● CHYBA KALIBRACE"), COLORS['err'])
        self.check_ready()

    def start_automation_active(self):
        self._run_macro_worker([self.profiles[self.active_profile_idx]], is_wizard=False)

    def start_automation_all(self):
        valid = [p for p in self.profiles if p.filters]
        if not valid:
            QMessageBox.warning(self, _t("Upozornění"), _t("Žádný profil nemá načtené filtry."))
            return

        lines = "\n".join(_tf("• {name} ({n} filtrů)", name=p.name, n=len(p.filters)) for p in valid)
        msg = _tf("Bude postupně zapsáno {count} kanálů:\n{lines}\n\nMezi kanály budete vyzváni k přepnutí kanálu v Nakamichi DSP.\nChcete pokračovat?",
                  count=len(valid), lines=lines)
        reply = QMessageBox.question(self, _t("Asistent zápisu všech kanálů"), msg)
        if reply == QMessageBox.StandardButton.Yes:
            self._run_macro_worker(valid, is_wizard=True)

    def _run_macro_worker(self, profiles_to_run: List[ChannelProfile], is_wizard: bool):
        if not PYAUTOGUI_AVAILABLE:
            QMessageBox.critical(self, _t("Chyba"), _t("Knihovna 'pyautogui' není nainstalována."))
            return

        # ADDED: validation of the DSP max. filter count from dspskript_final
        max_f = self.spin_max_filters.value()
        excess_profiles = [p.name for p in profiles_to_run if len(p.filters) > max_f]

        if excess_profiles:
            names = ", ".join(excess_profiles)
            msg = _tf("Následující profily mají více načtených filtrů, než je nastavené maximum DSP ({max_f}):\n\n{names}\n\nChcete pokračovat s tím, že se pro tyto kanály zapíše pouze prvních {max_f} filtrů?",
                      max_f=max_f, names=names)
            reply = QMessageBox.question(self, _t("Varování ohledně počtu filtrů"), msg)
            if reply != QMessageBox.StandardButton.Yes:
                return

        self.btn_start_active.setEnabled(False)
        self.btn_start_all.setEnabled(False)
        self.btn_calibrate.setEnabled(False)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(False)
        self.progressbar.setValue(0)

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
        self.lbl_status.setText(msg)
        self.lbl_status.setStyleSheet(f"color: {color_hex}; font-weight: bold;")
        if color_hex == COLORS['err']:
            self._update_badge(_t("● ZAPISUJI"), color_hex)
        elif color_hex == COLORS['warn']:
            self._update_badge(_t("● PŘEPNĚTE KANÁL"), color_hex)
        else:
            self._update_badge(_t("● BĚŽÍ"), COLORS['accent'])

    def _on_macro_progress(self, val: float):
        self.progressbar.setValue(int(val))

    def _on_macro_finished(self, msg: str):
        self.lbl_status.setText(msg)
        self.lbl_status.setStyleSheet(f"color: {COLORS['ok']}; font-weight: bold;")
        self.btn_calibrate.setEnabled(True)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(True)
        self._update_badge(_t("● HOTOVO"), COLORS['ok'])
        self.check_ready()

    def _on_macro_failed(self, err: str):
        self.lbl_status.setText(_tf("⚠️ {err}", err=err))
        self.lbl_status.setStyleSheet(f"color: {COLORS['err']}; font-weight: bold;")
        QMessageBox.warning(self, _t("Přerušeno"), err)
        self.btn_calibrate.setEnabled(True)
        if hasattr(self, 'combo_lang'):
            self.combo_lang.setEnabled(True)
        self._update_badge(_t("● PŘERUŠENO"), COLORS['err'])
        self.check_ready()

    def _on_lang_changed(self, index: int):
        global LANG, _MAIN_WINDOW
        code = str(self.combo_lang.itemData(index) or '')
        if code == LANG or code not in ("en", "cs"):
            return
        LANG = code
        self.save_config()
        old = self
        new_win = NakamichiMainWindow()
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
    app.setStyleSheet(QSS_STYLE)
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