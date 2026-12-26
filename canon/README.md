# design-canon — canonical design reference + verifier (prototype v0.1)

> Moved 2026-12-26: this folder is the `canon/` directory of the
> GAFAM-Design repository (copied from `~/workspace/design-canon/`).
> Content is unchanged except `canon.json`, which gained an `effects`
> key, and the new `EFFECTS.md` (materials/effects/motion layer).
> Paths in the documents below that mention `~/workspace/design-canon/`
> refer to the original prototype location.

## Why this exists

Design feedback fails when it is vague ("make it pop", "feels off"). This package
replaces vague direction with a **canonical source**: the published design systems
of Google, Apple, Microsoft, Amazon, Meta, IBM, Atlassian and Ant Group, researched
from **official pages only**, plus a machine verifier that checks artefacts against
the derived rules.

Governing rationale: **"Follow established footsteps first"** — the ethics principle
recorded in `MEMORY.md` (2026-12-26; canonical home is MEMORY.md, this file only
points to it). Established forms are followed by default; going your own way is for
after the form is mastered, where no precedent exists, or where measurement shows
the precedent is wrong.

## Files

| File | Role |
|---|---|
| `canon.json` | Per-system canon: official URL + per-field value, status (`verified`/`partial`/`not_found`) and source. NOT_FOUND means *not found on an official page* — never filled in. |
| `CONSENSUS.md` | Cross-system table; Floor (consensus) rules, Reflex (divergent — each system's value listed, Yasutaka's default labelled `[judgment]`), and the full NOT_FOUND list. |
| `design_check.py` | Verifier (Python 3, stdlib only). CSS + HTML + tokens-JSON. |
| `fixtures/good.css`, `fixtures/good_tokens.json` | Must PASS. |
| `fixtures/bad.css` | Negative control: 6 planted violations, all must be flagged. |
| `run_tests.py` | Self-test incl. negative controls, waiver and fail-closed tests. |
| `VERIFICATION.md` | Actual measured run output. |
| `GRANDIOSO_NOTE.md` | Pandora-grandioso candidacy assessment (assessment only — nothing moved). |

## How to give design feedback with this canon

A critique is only actionable if it cites, for each point:

1. **Rule ID** (e.g. `DC-SPACING-01`) from CONSENSUS.md,
2. **System(s)** backing it (e.g. Carbon + Atlassian + Cloudscape + Astryx),
3. **Measured value vs canon value** (e.g. "padding 13px measured; consensus scale
   has 12/16 — off-scale").

Anything that cannot be tied to a rule is labelled what it is: `[judgment]` (a
preference, overridable) or **Finish** (polish, never blocks). "It feels off" with
no rule, no system and no measurement is not feedback — send it back for those
three items.

### Feedback template

```
Point:
  Rule: DC-____-__ (Floor / Reflex / Finish)
  Backed by: <system(s)> — <canon.json field / CONSENSUS.md section>
  Measured: <actual value in the artefact>
  Canon:    <required value / scale>
  Fix:      <change that brings it onto the canon value>
  (Reflex only) If keeping the deviation: waiver reason + expiry date.
```

## Using the verifier

```sh
python3 design_check.py file.css [file2.html tokens.json ...]
python3 design_check.py --waivers waivers.json file.css
python3 run_tests.py        # self-test with negative controls
```

- Output: JSON report + one-line summary `total / checked / unchecked`
  (unchecked must be 0 for any PASS claim), exit 0 = PASS, 1 = FAIL.
- **Fail-closed:** unparseable input is FAIL, never a skip.
- **Tiers:** Floor = never ships, cannot be waived. Reflex = may be waived with
  `reason` + `expires` (YYYY-MM-DD) in a waivers JSON; an expired waiver fails
  again. Finish = not machine-checked here.
- **Contrast is WCAG only, labelled WCAG.** APCA is never mixed into these
  numbers unlabelled (per design-principles: APCA is Yasutaka's primary, but no
  APCA thresholds were verified in this canon — see CONSENSUS.md NOT_FOUND list).

Waivers file shape:

```json
{"waivers": [{"rule": "DC-HEX-01", "selector": ".legacy", "reason": "...", "expires": "2027-03-31"}]}
```

## Limits (honest)

- 42 of 80 canon slots are NOT_FOUND — mostly Material 3 (JS-heavy official
  pages) and licences. The canon is a floor to build on, not complete coverage.
  Filling a gap means opening the official page and updating `canon.json` with
  its URL, never copying a third-party summary.
- The verifier checks declared values in CSS/HTML/JSON. It does not render, so
  computed layout, real tap areas from padding, and image contrast are out of scope.
