# CONSENSUS — cross-system comparison and derived rules

Governing rationale: **"Follow established footsteps first"** (ethics principle,
recorded by Yasutaka in `MEMORY.md`, 2026-12-26 — that file is the canonical home;
this document only points to it). This canon *is* that principle applied to design:
established systems' published forms are followed by default; deviation needs a
labelled reason (Reflex waiver) or a measurement showing the precedent is wrong.

Researched 2026-12-26. Source of every value: `canon.json` (official pages only).
Counts below are computed from `canon.json`; denominators state how many systems
actually publish that field — NOT_FOUND fields are never counted as agreement
or as disagreement.

## Comparison table (verified / partial values only; NF = NOT_FOUND on official pages opened)

| Field | Material 3 | Apple HIG | Fluent 2 | Cloudscape (Amazon) | Meta Astryx | IBM Carbon | Atlassian | Ant Design |
|---|---|---|---|---|---|---|---|---|
| Spacing base | NF | NF (no ladder published) | NF (ramp in images) | 4px | 4px | 8px mini-unit | 8px (space.100) | 4px (sizeUnit) |
| Spacing scale | NF | NF | NF | 2–40 | 0–48 | 2–160 | 0–80 | partial (derived) |
| Type base | NF | 17pt (iOS) | 14px (web Body 1) | NF (min 12px) | 14px ×1.2 | 12px start, body 14 | NF (no size tokens) | 14px |
| Radius scale | NF | NF | 0,2,4,8,12 | NF | 0,2,8,12,16,28,32,full | NF | 2,4,6,8,12,16,full | seed 6 (partial) |
| Target | NF | 44 default / 28 min (iOS pt) | NF | NF | control h 28/32/36 (partial) | NF | NF | controlHeight 32 (partial) |
| Breakpoints | 600/840/1200/1600dp | NF | NF | NF | NF | 320/672/1056/1312/1584 | NF | NF |
| Motion durations | NF | NF (guidance only) | NF | 115/165/250ms | 130–1300ms bands | 70/110/150/240/400/700ms | NF | unit 0.1s (partial) |
| Contrast rule | NF | WCAG AA 4.5 / 3.0 | WCAG 4.5 / 3.0 | NF | NF | NF | NF | NF |

Field totals (script-counted from canon.json, 8 systems × 10 fields = 80 slots):
**verified 28, partial 10, not_found 42.**

## a) CONSENSUS / Floor

- **DC-TOKENS (principle, ≥6 of 8):** components consume design tokens / semantic
  roles, never raw values. Explicit on official pages opened for Fluent 2, Carbon,
  Atlassian, Cloudscape, Meta Astryx, Ant Design = **6/8**. (Material and Apple
  publish token/style systems too, but that was not extractable in this pass →
  not counted.) Machine-checked in part by DC-HEX-01 (Reflex tier in the verifier,
  because token *definition* sites legitimately hold raw values).
- **DC-SCALE (principle, 6 of 8):** spacing, type and radius come from a fixed
  published scale; off-scale values are forbidden or explicitly "to be avoided"
  (Carbon's wording). Systems: Carbon, Atlassian, Cloudscape, Astryx, Ant, Fluent.
- **DC-SPACING-01 (Floor):** spacing on the consensus scale. Of the 4 systems with a
  full verified numeric scale (Carbon, Atlassian, Cloudscape, Astryx), the values
  2, 4, 8, 12, 16, 24, 32, 40 appear in **4/4**; 20, 48 in 3/4; 0, 6, 64, 80 in 2/4.
  Verifier scale = those ≥2/4 values `{0,2,4,6,8,12,16,20,24,32,40,48,64,80}`
  plus `96` [judgment: Carbon large-layout step, retained as a harmless superset].
- **DC-TYPE-01 (Floor):** font-size on a fixed scale. Full verified scales: Fluent
  web, Carbon, Astryx (3). Values in ≥2/3: 10, 12, 14, 16, 20, 24, 28, 32, 42, 68.
  Verifier scale is the union of the three scales [judgment: union, because each
  system's scale is legitimate; the Floor claim is "on *a* published scale",
  not "on one universal scale"].
- **DC-RADIUS-01 (Floor):** radius on scale. Full verified scales: Fluent,
  Atlassian, Astryx (3). In ≥2/3: 0, 2, 4, 8, 12, 16. Verifier set adds 6
  (Atlassian + Ant seed) and 20, 28, 32 (Astryx steps / interpolation) [judgment].
- **DC-CONTRAST-01 (Floor):** WCAG contrast ≥ 4.5:1 normal text, ≥ 3.0:1 large
  text. Agreed by **every system in this canon that publishes a contrast rule:
  2/2** (Apple HIG, Fluent 2); the other 6 are NOT_FOUND, not dissenting.
  Labelled **WCAG** everywhere. APCA is *not* mixed in: Apple mentions APCA as a
  standard of measure but publishes no APCA thresholds on the page opened, and
  Yasutaka's APCA-primary preference (design-principles) stays a separate,
  unimplemented-here layer — the verifier reports WCAG only, labelled as such.
- **DC-TARGET-01 (Floor):** a declared interactive size must not be below
  **28px** [source: Apple HIG official minimum control size, iOS 28×28pt;
  corroborated as a size that exists in dense systems by Astryx --size-element-sm
  28px and Ant controlHeight 32px — judgment in treating control height as
  corroboration].

## b) DIVERGENT / Reflex — no silent winner

- **Touch/pointer target:** Material 48dp — *NOT verified on an official page in
  this pass, excluded from canon*; Apple 44pt default / 28pt minimum; Astryx
  control heights 28/32/36; Ant controlHeight 32. **Yasutaka default [judgment]:
  44px recommended (DC-TARGET-02, Reflex), 28px Floor.** Rationale: 44 is the only
  *recommended* target verified on an official page (Apple); 48 could not be
  verified officially here, so it is not silently adopted.
- **Body size:** 14px (Fluent web, Carbon productive, Astryx, Ant = 4 systems)
  vs 17pt (Apple iOS) vs 16 (Material — NOT verified here). **Default [judgment]:
  14 for dense/product UI, 16–17 for reading surfaces** — both stay on-scale, so
  the verifier does not pick one; the choice is per-project, stated in the review.
- **Radius philosophy:** Carbon publishes no radius scale on pages opened
  ("square" is third-party phrasing, not canon) vs Fluent max 12 vs Astryx up to
  32/page radius. **Default [judgment]:** small scale 0–16 for controls/cards;
  larger radii are a Finish choice, never a Floor matter beyond being on-scale.
- **Spacing base unit:** 4px (Cloudscape, Astryx, Ant) vs 8px (Carbon mini-unit,
  Atlassian space.100). Both produce largely the same scale (see DC-SPACING-01);
  **default [judgment]:** think in 4px steps, name tokens on the 8px anchor.
- **Motion durations:** no consensus set exists (Carbon 70–700, Cloudscape
  115/165/250, Astryx bands 130–1300, Ant unit 0.1s). DC-MOTION-01 is therefore
  **Reflex** over the union set; inventing a single "consensus" scale would be
  filling an unknown.
- **Breakpoints:** only Material (600/840/1200/1600dp) and Carbon
  (320/672/1056/1312/1584px) publish verified sets, and they disagree.
  No derived rule; per-project choice, stated explicitly. NOT a verifier check.

## c) NOT_FOUND list (42 of 80 slots — see canon.json per field)

- Material 3: everything except breakpoints (official pages are JS-heavy; the
  type-scale page returned no extractable text, the spacing page no numeric scale).
  48dp target, 4/8dp grid, type scale and shape scale are all **UNVERIFIED here**,
  however widely third parties repeat them.
- Licences: NOT_FOUND for 7 of 8 systems on official pages opened (Cloudscape:
  "open source" verified, licence *name* NOT_FOUND). Do not state MIT/Apache for
  any of these from this canon.
- Fluent 2 numeric spacing ramp and motion durations (tokens confirmed to exist;
  values sat in images on the official page).
- Cloudscape radius values, type scale, breakpoints, target, contrast rule.
- Carbon radius scale, target, contrast rule.
- Atlassian type sizes (officially: there are no font-size tokens), target,
  breakpoints, motion, contrast.
- Ant Design full spacing/type/radius ladders (seed tokens verified; derived
  ladders not extracted), breakpoints, contrast.
- Meta: the legacy Facebook Design System (FDS) as a public token system —
  NOT_FOUND. What exists publicly and officially is **Astryx** (verified above).
- Amazon: no Amazon-wide public design system other than Cloudscape was found;
  using Cloudscape as the Amazon entry is **[judgment]**, recorded in canon.json.
