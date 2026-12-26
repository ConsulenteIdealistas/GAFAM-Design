# design-check-ts

TypeScript port of the design-canon verifier core
(`canon/design_check.py` in this repository). Same rule IDs, same
scales, same fail-closed semantics:

- DC-SPACING-01 (Floor) — spacing on the consensus scale
- DC-TYPE-01 (Floor) / DC-TYPE-02 (Reflex) — type scale / line-height
- DC-RADIUS-01 (Floor) — radius on scale
- DC-CONTRAST-01 (Floor) — WCAG contrast ≥4.5 text / ≥3.0 large
  (labelled WCAG, not APCA)
- DC-TARGET-01 (Floor ≥28px) / DC-TARGET-02 (Reflex ≥44px)
- DC-HEX-01 (Reflex) — raw hex outside `:root` token definitions
- DC-MOTION-01 (Reflex) — durations on the consensus motion set

Differences from the Python version: no waiver-file support (the
Python verifier remains the reference implementation).

## Run

```sh
npm install
npm test            # tsc build + self-test with negative controls
npm run check -- ../../site/themes/gafam.css ../../site/contrast_pairs.json
```

Verified 2026-12-26 in this environment (Node v24.22.1, TypeScript
5.9.3, local `npm install` inside this folder): self-test
`total=11 checked=11 unchecked=0 verdict=PASS`, with good-fixture
numbers identical to the Python verifier (total=25 PASS) and the bad
fixture failing with all 6 planted violations detected. Full record:
`../../REPORT.md`.
