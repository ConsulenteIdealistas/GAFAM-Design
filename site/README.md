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

Composition (2026-12-27, from scratch — rationale in `../REPORT.md`
§10): floating glass toolbar, display-type hero with data stats,
glass category nav, per-category feature panels (first item, split
photo + side title), standard entries as numbered index rows. The
inherited Blender-site layout (uniform small-card grid) is retired.

Two full themes, switchable on the page, persisted in localStorage
(`bm-theme`), content identical:

- **apple** (default when no theme is saved): dark, quiet,
  photo-led — bg `#101014`, surfaces `#17171c` / `#1e1e24`, ink
  `#f5f5f7`, desaturated steel-blue accent `#8fb8dd`, floating
  glass toolbar + glass category nav (Liquid Glass functional
  layer only — see `../REPORT.md` §8/§10), scroll reveal and
  hover/press effects, display title 60px, feature radius 28px,
  entries radius 18px hairline (standard material, no glass),
  vibrancy-style text tiers (`--ink` / `--ink2` / `--ink3`).
- **gafam**: the same structure in the light GAFAM synthesis —
  bg `#f8f9fa`, accent `#0b57d0`, display title 54px, feature
  radius 20px, entries radius 16px with Material elevation
  shadow, tonal tag chips, body 17px.

Theme = token overrides + component variants via
`[data-theme="apple"]` on `<html>`; shared component CSS uses
variables only.

Fonts (2026-12-27, `../REPORT.md` §11): self-hosted OFL faces —
Noto Serif JP 700 (display, apple theme) and Noto Sans JP
400/600/700 (body/UI), true-subsetted by `tools/build_fonts.py`
(fontTools, one woff2 per family/weight — 4 files, 814,412 bytes)
to the characters the page renders plus a recorded basic/UI set,
licence texts in `assets/fonts/`.
The glass toolbar/nav also carry an SVG-refraction enhancement
(Chromium-only, `@supports`-gated, plain blur fallback) and a
`prefers-reduced-transparency` opaque fallback.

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
python3 tools/build_fonts.py     # google/fonts full fonts -> fontTools subsets in assets/fonts/ + assets/fonts.css (network)
# app.js is the tsc output of src/app.ts:
../tools/design-check-ts/node_modules/.bin/tsc -p tsconfig.json
cp build-ts/app.js assets/app.js
```

Verification (both themes PASS, Floor 0 / Reflex 0): `../REPORT.md`.
