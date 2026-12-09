# Rew2DSP brand mark

The 2.0.0 logo is a simple rounded-square app mark: a DSP chip outline with
six pins and a bold gradient frequency-response curve inside it. The chip
reads as the product category, the curve as the filter/EQ domain. It uses the
application palette:

- background `#0b1120` → `#101a2e` → `#151c2c`
- border `#2a3754`
- mark `#38bdf8` → `#8b5cf6` → `#2563eb`

## Files

- `Rew2DSP_logo.vectorcraft` — native editable VectorCraft document
- `build-logo.json` — VectorCraft CLI batch used to create it
- `../../src/assets/Rew2DSP_logo.svg` — SVG used by the React UI/favicon
- `../../src/assets/Rew2DSP_logo.png` — 512×512 raster fallback
- `../../src-tauri/icons/` — generated Windows/macOS/Linux icons

## Rebuild

The mark was made with **VectorCraft 0.25.3** (`vectorcraft-cli`). From the
repository root:

```bash
vectorcraft-cli run --commands docs/brand/build-logo.json \
  --export src/assets/Rew2DSP_logo.svg \
  --export /tmp/Rew2DSP_logo-1024.png --width 1024
npx tauri icon /tmp/Rew2DSP_logo-1024.png
```

The SVG/PNG in `src/assets` are the canonical UI assets; the `.vectorcraft`
file is kept so the mark can be edited non-destructively later.
