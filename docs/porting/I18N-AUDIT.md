# i18n audit — Python `STRINGS` vs. Rust UI

Baseline: `/home/jakubcwiertka/opencode/Rew2DSP/Rew2DSP.py`, commit `005071d`.

The Python dictionary contains **159 source strings**. The Rust UI uses a
key-based catalog (`src/i18n.ts`, 151 keys) instead of translating Czech source
text at runtime. This audit maps every Python string to its Rust equivalent.

## Automated check

```bash
npm run check:i18n
```

The check verifies three things:

1. every key used by the React UI or emitted by the Rust automation layer
   exists in both `EN` and `CS`;
2. `EN` and `CS` have exactly the same key set;
3. no dictionary contains unused one-sided keys.

Current result: `EN=151, CS=151, used=105 — OK`.

## Result

- **132 / 159** Python strings map directly (after normalising emoji and
  whitespace) to a Czech value in `src/i18n.ts`.
- **27 / 159** are intentionally replaced. Most are legacy emoji card headings,
  dynamic status formats that were split into structured keys, or strings that
  no longer exist because the Rust backend has no Python dependency.
- All replacements are listed below; none removes user-facing functionality.

| # | Python string | Rust equivalent / decision |
|---|---|---|
| 1 | `＋ Přidat` | `channel.add` (icon-only add button, same tooltip) |
| 2 | `🚗 Levý přední (FL)` | `DEFAULT_PROFILE_NAMES` in `crates/rew2dsp-core/src/model.rs` — canonical English default, user-editable |
| 3 | `🚗 Pravý přední (FR)` | same as above |
| 4 | `🔊 Levý zadní (RL)` | same as above |
| 5 | `🔊 Pravý zadní (RR)` | same as above |
| 6 | `📢 Středový (Center)` | same as above (`📢 Center`) |
| 7 | `🔊 Subwoofer (SW)` | same as above |
| 8 | `Načteno {count} souborů:\n\n{summary}` | `file.import_loaded` + structured `file.assigned` / `file.skipped` lines |
| 9 | `📈 FREKVENČNÍ ODEZVA EKVALIZÉRU (EQ CURVE)` | `graph.title` — Material 3 heading without emoji |
| 10 | `20 Hz – 20 kHz \| Logaritmická osa` | `graph.subtitle` — dot separator (`·`) |
| 11 | `🎚️ PÁSMA EKVALIZÉRU A STATISTIKY` | `table.title` — Material 3 heading without emoji |
| 12 | `Pásma: {n} \| Rozsah: {rf}–{rt} Hz \| Gain: {lg}/{hg} dB` | `table.stats` with named placeholders `{count}`, `{min}`, `{max}` |
| 13 | `🎯 ZPŮSOB ZÁPISU & KALIBRACE` | `method.title` — Material 3 heading without emoji |
| 14 | `⌨️ Režim A: Klávesnice (Pouze TAB sekvence)` | `method.keyboard` (`Klávesnice (TAB)`) |
| 15 | `Platí jen pro režim A (klávesnice) — pořadí procházení TAB` | `method.tab_hint` |
| 16 | `2. Q (ŠÍŘKA) 1. PÁSMA` | `calibration.step2` + `calibration.step2_desc` |
| 17 | `3. GAIN (ZISK) 1. PÁSMA` | `calibration.step3` + `calibration.step3_desc` |
| 18 | `4. FREKVENCE POSLEDNÍHO PÁSMA ({n}.)` | `calibration.step4` + `calibration.step4_desc` |
| 19 | `🎯 {title}\n{desc}\n⏳ Záznam pozice za: {sec} s` | `calibration.recording` (title/description rendered separately) |
| 20 | `✓ ZAZNAMENÁNO: {title}\nSouřadnice: {coord_str}` | `calibration.recorded` |
| 21 | `🔴 ZAPISUJI [{where}]: {name}...` | `status.writing_message` |
| 22 | `[{where}] {name} \| Pásmo {band}/{total}: Fc={f} Hz, Q={q}, Gain={g} dB` | `status.band` |
| 23 | `⚠️ {err}` | `status.failed` / `status.error_message` |
| 24 | `• {name} ({n} filtrů)` | `channel.filters` + `run.wizard_message` |
| 25 | `Knihovna 'pyautogui' není nainstalována.` | not applicable — Rust uses native `SendInput`, no Python dependency |
| 26 | `Frekvence {n}.` | `calibration.step4_desc` with `{n}` |
| 27 | `{n} filtrů` | `channel.filters` |
