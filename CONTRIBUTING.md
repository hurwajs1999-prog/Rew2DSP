# Contributing to Rew2DSP

Thanks for your interest in improving Rew2DSP! 🎛️

English is used for commits, issues and pull requests; the Czech translations
live in `README.cs.md` and `docs/*.cs.md`.

## Getting started

```bash
git clone https://github.com/hurwajs1999-prog/Rew2DSP.git
cd Rew2DSP
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python Rew2DSP.py
```

Read these first:

- [User guide](docs/user-guide.md) — what the app does and how it is used
- [Architecture](docs/architecture.md) — how the code is organised
- [Development & build](docs/development.md) — conventions, recipes, tests

## Ground rules

1. **One source of truth.** Colours and typography live only in `ui/theme.py`,
   styles only in `ui/stylesheet.py`, strings only in `STRINGS`.
2. **Everything user-visible is translated.** Add the Czech key *and* the
   English value to `STRINGS`, wrap the text in `_t()` / `_tf()`.
3. **Logic never reads translated text.** Combo boxes carry canonical data
   codes (`freq_q_gain`, `filters`, `ctrla`, …); read `currentData()`.
4. **Keep the pure-logic section Qt-free** so it stays unit-testable without a
   display.
5. **Workers emit signals, never touch widgets.**
6. **Document what you change** — user-facing changes in both user guides,
   behavioural/architectural changes in both architecture docs.

## Testing your change

- Unit tests: the pure functions are importable headlessly, see
  [Testing](docs/development.md#5-testing) for runnable `pytest` examples.
- Manual checklist before opening a PR:
  [Development §5.2](docs/development.md#52-manual-test-checklist-before-every-release).
- If you touch packaging, rebuild with `pyinstaller Rew2DSP.spec` and smoke
  test `dist/Rew2DSP.exe`.

## Pull requests

- Keep PRs focused; one feature/fix per PR.
- Use imperative commit subjects ≤ 72 characters and explain *why* in the body
  when it is not obvious.
- Describe: what changed, why, how you tested it, and screenshots for any UI
  change.
- By contributing you agree that your work is released under the
  [GNU GPL v3.0](LICENSE) of this project.

## Reporting bugs

Please include:

- OS and Python version (or the `.exe` build you used),
- whether you run from source or the frozen build,
- write mode (mouse/keyboard), *Max. filters*, delay setting,
- steps to reproduce, expected vs. actual result,
- a sanitized excerpt of the REW export (if parsing is involved) and the
  status console output.

> Safety note: Rew2DSP simulates real mouse/keyboard input. Never test
> automation while important work is unsaved — and remember the emergency
> stop: **mouse into any screen corner**.

## Questions

Open an issue with the `question` label, or start a discussion. Questions in
Czech are welcome too.
