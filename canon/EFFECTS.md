# EFFECTS — materials / effects / motion layer of the canon

Added 2026-12-26. The original canon extracted only the token layer
(spacing / type / radius / target / contrast). This file adds the
**effects layer**: materials, glass/blur, elevation, vibrancy, motion.
Rule: only official sources are canonical. Anything an official page
does not publish numerically stays **NOT_FOUND** — web implementations
of these effects are `[judgment: web translation]` and must never be
presented as the platform's own numbers. Machine-readable summary:
the `effects` key in `canon.json`.

## Apple — Human Interface Guidelines (verified in depth)

Official sources (Apple Developer only):

- HIG Materials — https://developer.apple.com/design/human-interface-guidelines/materials
- Liquid Glass overview — https://developer.apple.com/documentation/technologyoverviews/liquid-glass
- Adopting Liquid Glass — https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass
- HIG Motion — https://developer.apple.com/design/human-interface-guidelines/motion

Verified (from HIG Materials, read 2026-12-26):

- Two material families: **Liquid Glass** and **standard materials**.
- Liquid Glass forms a distinct **functional layer** (controls and
  navigation: tab bars, sidebars) floating above the content layer.
  **Don't use Liquid Glass in the content layer** (exception: a
  transient interactive element in content, e.g. an activated slider
  or toggle, takes on a Liquid Glass appearance). Use it **sparingly**,
  on the most important functional elements only.
- Liquid Glass variants: **regular** (blurs and adjusts luminosity of
  background content to maintain legibility; most system components)
  and **clear** (highly translucent; only over visually rich
  backgrounds such as photos/videos).
- Clear variant over bright content: consider a **dark dimming layer
  of 35% opacity** behind the component. Over sufficiently dark
  content, no dimming layer is needed.
- **Scroll edge effects** further enhance legibility by blurring and
  reducing the opacity of background content at the scroll edge.
- Standard materials (iOS/iPadOS, for the content layer): `ultraThin`,
  `thin`, `regular` (default), `thick`. Thicker = more opaque = better
  contrast for fine text; thinner = more context shows through.
- **Vibrancy**: system vibrant colours for labels, fills, separators,
  designed per material. Label levels: `label` (default, highest
  contrast), `secondaryLabel`, `tertiaryLabel`, `quaternaryLabel`
  (lowest; avoid on thin/ultraThin). Fill levels: `fill`,
  `secondaryFill`, `tertiaryFill`. Separators: a single level.
  visionOS usage: label = standard text, secondaryLabel = descriptive
  text (footnotes/subtitles), tertiaryLabel = inactive elements only.
- **Choose materials and effects by semantic meaning and recommended
  usage, not by the apparent colour they impart** (system settings can
  change appearance). Use vibrant colours on top of materials.

Verified (from HIG Motion, read 2026-12-26):

- Motion: add purposefully; make it optional (never the only channel);
  realistic, gesture-following feedback; **brief and precise** feedback
  animations; let people **cancel** motion; use **fades** when
  relocating an object whose movement communicates nothing.
- Partial (canon accessibility entry): spring-centred motion; under
  Reduce Motion, replace axis transitions with fades and tighten
  springs.

NOT_FOUND (Apple does not publish these on the pages above):

- Numeric blur radius / tint opacity for Liquid Glass or the standard
  materials; numeric vibrancy opacity per level; numeric spring
  parameters. Any CSS `backdrop-filter: blur(Npx) saturate(M%)` is
  therefore `[judgment: web translation]`, never an Apple value.

## Google — Material Design 3 elevation (verified)

Official: https://m3.material.io/styles/elevation/applying-elevation
(read via official page, 2026-12-26)

- **Six elevation levels**: 0, +1, +2, +3, +4, +5 with dp values
  **0, 1, 3, 6, 8, 12**. Resting states live on levels 0 to +3;
  +4/+5 are reserved for user-interacted states (hover, dragged).
- Elevation is depicted by **tonal difference** (surface / surface
  container colour roles), **shadow**, or **scrim**. Colour roles are
  not tied to elevation. A surface must show edges, overlap, and
  distance.
- Shadows: smaller and sharper = closer; larger and softer = farther.
  **Less is more** — the fewer levels in a UI, the more power they
  have.
- NOT_FOUND: per-level surface-tint opacity percentages were not on
  the official page opened (third-party summaries quote 5/8/11/12/14%
  — not adopted).

## Microsoft — Fluent 2 elevation / materials (partial)

Official: https://fluent2.microsoft.design/elevation (read 2026-12-26)

- Verified: shadow ramp named by blur size — low ramp
  **shadow2 / shadow4 / shadow8 / shadow16**, high ramp
  **shadow28 / shadow64**; each shadow combines a sharp key layer and
  a soft ambient layer. Cards, grid items and list items sit at the
  shadow4 class; pop-up dialogs at shadow64.
- Partial: **Acrylic** (translucent blur for transient surfaces —
  flyouts, menus, tooltips) and **Mica** (long-lived window
  backgrounds) are Fluent's materials; official guidance exists
  (fluent2.microsoft.design/material, Microsoft Learn acrylic page)
  but was not opened in this pass, so no numeric recipe is recorded.
- NOT_FOUND: acrylic blur/tint numeric recipe (not opened).

## Other systems — NOT_FOUND in this pass

| System | Effects/materials status |
|---|---|
| Amazon Cloudscape | NOT_FOUND — not extracted in this pass |
| Meta Astryx | NOT_FOUND — not extracted in this pass |
| IBM Carbon | NOT_FOUND — not extracted in this pass |
| Atlassian | NOT_FOUND — not extracted in this pass |
| Ant Design | NOT_FOUND — not extracted in this pass |

NOT_FOUND here means "not yet extracted from an official page", not
"the system has no effects guidance". Filling a row = open the
official page, record URL + date, update this file and `canon.json`.

## How the worked-example site applies this layer

See `site/REPORT.md` §Effects for the per-theme mapping table. Every
web translation is labelled `[judgment: web translation]`; every
number taken from an official page is labelled with its source.
