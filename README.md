# GAFAM Design

Design judgement with a canonical source instead of vibes: the
**official design systems** of GAFAM and peers, extracted into a
machine-checkable canon, a verifier (Python + TypeScript ports), and
a worked-example site that is checked against the canon.

**Live site:** https://consulenteidealistas.github.io/GAFAM-Design/
(entrance — redirects to the site) ·
direct: https://consulenteidealistas.github.io/GAFAM-Design/site/

## Governing principle

**Follow established footsteps first** — follow established footsteps
by default; go your own way only after the form is mastered, or where
no precedent exists. Exceptions: genuinely innovative work with no
precedent may proceed when labelled innovative; measurement that
shows a precedent is wrong overrides following it.
(Ethics principle, recorded 2026-12-26. This README is its statement
inside this repository; design work here cites it by name.)

Applied here: a design critique must cite a rule ID, the official
system(s) behind it, and the measured value vs the canon value —
never "feels off".

## Official sources (canon)

| Company | System | Official source | Canon status (80 slots: verified 28 / partial 10 / NOT_FOUND 42) |
|---|---|---|---|
| Google | Material Design 3 | https://m3.material.io | breakpoints verified; most token fields NOT_FOUND (official pages yielded no extractable text — values such as 48dp stay UNVERIFIED) |
| Apple | Human Interface Guidelines | https://developer.apple.com/design/human-interface-guidelines | type 17pt / target 44pt / WCAG verified; spacing & radius NOT_FOUND; **materials/effects verified in depth — see `canon/EFFECTS.md`** |
| Microsoft | Fluent 2 | https://fluent2.microsoft.design | type ramp / radius / contrast verified; elevation ramp verified (`canon/EFFECTS.md`); numeric spacing NOT_FOUND |
| Amazon | Cloudscape Design System | https://cloudscape.design | spacing + motion verified. Used as the GAFAM "A" entry `[judgment]`: Amazon's other public design guidance is not a full public token system |
| Meta (Facebook) | Astryx | https://astryx.atmeta.com | the complete public Meta token system (verified 6 fields). The legacy Facebook Design System as a public token system remains NOT_FOUND |
| IBM | Carbon Design System | https://carbondesignsystem.com | spacing / type / breakpoints / motion verified |
| Atlassian | Atlassian Design System | https://atlassian.design | spacing / radius verified |
| Ant Group | Ant Design | https://ant.design | sizeUnit 4 / fontSize 14 verified, several fields partial |

Full per-field values, statuses and sources: `canon/canon.json`.
Cross-system consensus vs divergence: `canon/CONSENSUS.md`.
Materials / effects / motion layer: `canon/EFFECTS.md`.
NOT_FOUND means "not extracted from an official page" — it is never
filled with a plausible guess.

## Structure

```
canon/                  the canonical source + Python verifier
  canon.json            per-system tokens & effects, per-field status/source
  CONSENSUS.md          consensus (Floor) vs divergent (Reflex) rules
  EFFECTS.md            materials / glass / elevation / vibrancy / motion layer
  design_check.py       verifier, Python stdlib only, fail-closed
  run_tests.py          self-test with negative controls (planted violations)
  fixtures/             good.css / bad.css / good_tokens.json
tools/design-check-ts/  TypeScript port of the verifier core (same rules)
  src/design_check.ts   checks: spacing, type, radius, raw hex, WCAG
                        contrast, touch target, line-height, motion
  tests/run_tests.mjs   self-test mirroring the Python one
site/                   worked example: the Blender Materials index,
                        rebuilt under the canon, two switchable themes
  index.html            generated from items.json by tools/build_index.py
  items.json            123 cards / 9 categories (data, unchanged content)
  assets/style.css      both themes; margins only via layout variables
  assets/app.js         compiled from src/app.ts (theme, margin, filter)
  assets/layout_tokens.json   the single source for every margin
  tools/set_layout.py   change a margin (on-scale only, fail-closed)
  tools/build_themes.py emit themes/*.css for per-theme verification
  themes/               generated per-theme merged CSS (checked, below)
REPORT.md               verification record with real run outputs
```

## How to run

```sh
# Python verifier self-test (negative controls included)
python3 canon/run_tests.py

# TypeScript verifier (Node 20+)
cd tools/design-check-ts && npm install && npm test && cd ../..

# Check any CSS against the canon
python3 canon/design_check.py path/to/file.css
node tools/design-check-ts/dist/design_check.js path/to/file.css

# The site: serve statically
cd site && python3 -m http.server 8000   # then open http://localhost:8000

# Change the site's page margin (rejects off-scale values, e.g. 13)
python3 site/tools/set_layout.py --page-margin 32
python3 site/tools/build_themes.py        # regenerate per-theme CSS
```

## The site in one paragraph

Same content as the live Blender Materials index (123 materials,
literature counts, photos where the source data has them). Since
2026-12-27 the composition is an original editorial photo index
(display-type hero, per-category feature panels, numbered index
rows, glass category nav — the inherited Blender-site layout is
gone; rationale in `REPORT.md` §10), in two full themes switchable
on the page and persisted: **apple** (default — dark, quiet,
photo-led; Apple HIG with the Liquid Glass functional layer from
`canon/EFFECTS.md`) and **gafam** (the light GAFAM synthesis on the
same structure). Every margin comes from
`site/assets/layout_tokens.json` through CSS variables; the on-page
margin input accepts canon-scale values only. Both themes pass the
verifier with Floor 0 / Reflex 0 — see `REPORT.md`.
