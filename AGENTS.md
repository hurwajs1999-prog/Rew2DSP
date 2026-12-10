# AGENTS.md — protokol pro lokální vývoj

Tento projekt je samostatný rewrite. **Nikdy** needituj původní
`<path-to-python-rew2dsp>`. Rewrite je od 2.0 výchozí verze v
`git@github.com:hurwajs1999-prog/Rew2DSP.git` (branch `main`); stará verze
zůstává v tagu `v1.0-legacy` a branchi `legacy-ui`. Force-push jen po výslovném souhlasu uživatele (např. čištění historie).

## Start session

1. Přečti `PROGRESS.md` (focus, next, blokery), `docs/porting/PARITY.md`,
   poslední záznamy `docs/porting/JOURNAL.md` a `docs/porting/DECISIONS.md`.
2. Zkontroluj `git status`; rozeznej, co je rozdělané.
3. Spusť relevantní testy:
   - `cargo test -p rew2dsp-core`
   - `npm run build`
   - `cargo check -p rew2dsp` (Linux prerequisites)
4. Vezmi první nezaškrtnutý task aktuální fáze; pokud je blokovaný, vezmi next.

## Během práce

- Jeden task = jedna logická změna.
- Core (`crates/rew2dsp-core`) nesmí importovat Tauri, `windows`, UI ani
  filesystem kromě explicitně předané cesty.
- Hodnoty filtrů zůstávají stringy; float jen pro curve/stats.
- Logika nepoužívá přeložené texty; pouze kanonické kódy.
- Nové user-facing stringy musí být v `src/i18n.ts` v EN i CS.
- Změna chování = update `docs/porting/PARITY.md`.
- Pokud měníš Windows API, označ task 🟨 do doby, než projde Windows build/E2E.

## End session

1. Spusť `cargo test -p rew2dsp-core`, `npm run build`, případně
   `cargo check -p rew2dsp`.
2. Aktualizuj `PROGRESS.md` (statusy, next 3, verifikace).
3. Aktualizuj `PARITY.md` řádky, kterých se práce dotkla.
4. Přidej záznam do `JOURNAL.md` (datum, cíl, hotovo, testy, next, blokery).
5. Commit s ID tasku, např. `C1-07: config migration and backup`.
6. Nikdy nemaž staré journal záznamy.

## Užitečné příkazy

```bash
cargo test -p rew2dsp-core
cargo clippy --workspace --all-targets -- -D warnings
cargo fmt --all
npm run build
npm run tauri dev
npm run tauri build
python3 tools/gen_golden.py <path-to-python-rew2dsp>
```

## Prostředí

- Rust: `~/.cargo` (stable).
- Linux Tauri build: `PKG_CONFIG_PATH=/tmp/opencode/tauri-prefix/usr/lib64/pkgconfig`
  v tomto kontejneru; na Windows není potřeba.
- Windows VM: `<windows-vm>` (QEMU), SSH klíč `~/.ssh/<vm-key>`; před E2E ji zapnout.
- Config: `~/.config/rew2dsp/config.json`; záloha
  `config.json.python-backup`.

## Definition of Done

- Kód v správné vrstvě, bez zbytečných závislostí.
- Unit/golden testy pro nové chování.
- `cargo fmt --check`, `cargo clippy -D warnings`, `npm run build` zelené.
- Relevantní UI/Windows ověření, nebo status 🧪 s vysvětlením.
- Dokumentace a progress/parity aktualizované.
- Commit s ID tasku.
