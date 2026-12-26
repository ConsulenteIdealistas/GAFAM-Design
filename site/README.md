# site/ — worked example: Blender Materials index, canon-checked

A real multi-file static site (no framework): the Blender Materials
index (123 cards / 9 categories, Japanese names, literature counts,
photo URLs for 99 cards; 24 cards have no photo in the source data
and none was invented; the only item-page link is the verified
marble page) rebuilt under `../canon/`.

## Run

```sh
python3 -m http.server 8000   # from this folder
```

## Themes

Two full themes, switchable on the page, persisted in localStorage
(`bm-theme`), content identical:

- **apple** (default when no theme is saved): bg `#f5f5f7`, accent
  `#0066cc`, floating glass toolbar + glass control pills (Liquid
  Glass functional layer only — see Effects in `../REPORT.md` §8),
  scroll reveal and hover/press card effects, large title 34px,
  cards radius 18px hairline (standard material, no glass),
  segmented-control category selector, vibrancy-style text tiers
  (`--ink` / `--ink2` / `--ink3`).
- **gafam**: bg `#f8f9fa`, accent `#0b57d0`, sticky
  translucent top bar, title 34px, pill search 52px, cards radius
  16px with Material elevation shadow, images 16:9, tonal category
  chips, section headings 24px with blue marker, body 17px.

Theme = token overrides + component variants via
`[data-theme="apple"]` on `<html>`; shared component CSS uses
variables only.

## Margin system

`assets/layout_tokens.json` is the single source of truth. All
margin/padding/gap in `assets/style.css` go through CSS variables;
the generated block at the top of the CSS is produced by:

```sh
python3 tools/set_layout.py --page-margin 32   # on-scale only
python3 tools/set_layout.py --show
```

Off-scale values (e.g. 13, 21) are rejected with exit 1 and nothing
is written (fail-closed). The on-page numeric input does the same
check in the browser and persists to localStorage (`bm-page-margin`,
default 24).

## Rebuild steps

```sh
python3 tools/build_index.py     # items.json -> index.html
python3 tools/build_themes.py    # assets/style.css -> themes/*.css
# app.js is the tsc output of src/app.ts:
../tools/design-check-ts/node_modules/.bin/tsc -p tsconfig.json
cp build-ts/app.js assets/app.js
```

Verification (both themes PASS, Floor 0 / Reflex 0): `../REPORT.md`.
