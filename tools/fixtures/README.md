# Test fixtures

Sample REW exports used for manual testing and for the DSP simulator.

The automated parity fixtures are generated from the original Python project by
`tools/gen_golden.py` into
`crates/rew2dsp-core/tests/fixtures/golden.json`.

Files:

- `example_FL.txt` — 5 enabled bands, plus and minus gains.
- `example_FR.txt` — 3 bands, one `OFF` line.
- `example_center.txt` — 2 bands.
- `example_sub.txt` — 1 low-frequency band.

Bulk-import test: copy/rename these files so their names contain the channel
tags (for example `FLT_left.txt`) and use the bulk import.
