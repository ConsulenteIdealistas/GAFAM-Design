# SWISS.md — Swiss Style (International Typographic Style) canon note (DRAFT)

Status: **DRAFT canon note**, added 2026-12-27 on Yasutaka's
direction (「デザインのデザインもスイス・スタイルあたりも良い
ね」). It is a source note for the "design of the design" layer of
this repository: the ordering discipline that sits above component
tokens. It has not been merged into `canon.json` / `CONSENSUS.md`;
the machine-checkable parts are enforced by
`site/tools/check_grid.py` and the existing verifiers (REPORT §13).

## Source discipline

Same rule as the colour-psychology layer: every claim states what
was **actually read** vs what comes from **secondary** summaries.
The classic books were **not** read directly in this pass (no
copies in this environment); claims drawn from them are marked
[secondary] and rest on the museum / academic / reference sources
listed per claim. Anything that could not be verified is
NOT_FOUND and left unfilled — in particular, **no page numbers and
no verbatim quotations from the books are recorded**, because none
were directly verified.

### Sources ledger

| # | Source | What was actually read |
|---|---|---|
| S1 | Josef Müller-Brockmann, *Grid Systems in Graphic Design* (Niggli, 1981) | NOT read directly. Bibliographic existence and subject (grid systems, worked examples of divided fields) via secondary summaries (S4, S5). |
| S2 | Emil Ruder, *Typographie* (Niggli, 1967) | NOT read directly. Bibliographic record read in full at a bookseller's catalogue page (modernism101: first edition, Teufen AR: Verlag Arthur Niggli, 1967; trilingual DE/EN/FR; 274 pp.; chapter list incl. "Function and form", "Proportions", "Unity of text and form"). Chapter titles = read; chapter contents = NOT read. |
| S3 | Jan Tschichold, *Die neue Typographie* (1928) | NOT read directly. Role as precursor (asymmetric typography argued in 1928, before the Swiss school) via secondary (S4, S5). |
| S4 | Wikipedia, "International Typographic Style" (encyclopaedic secondary) | Read (search extract): hallmarks listed as asymmetric layouts, use of a grid, sans-serif typefaces (Akzidenz-Grotesk, Helvetica), flush-left ragged-right text, preference for photography over illustration. |
| S5 | MoMA collection records (museum primary records for works) | Read (search extracts): MoMA holds Josef Müller-Brockmann works incl. *Der Film* (1960), *Musica Viva* (1957/1958), Tonhalle concert posters (from 1953) — evidence the style's canonical artefacts are the grid posters; MoMA records state medium/dates only, no design principles. |
| S6 | Richard Hollis, "Emil Ruder: Craftsman with Words" (neugraphic.com; Hollis is a design historian, author of *Swiss Graphic Design*) | Read (search extract): Ruder's 1957 *Graphis* article "The Typography of Order"; *Typography* (1967) as a compendium of his Basel teaching, organised around function/form, unprinted spaces, overall design (Durchgestaltung), grid. Secondary-scholarly. |
| S7 | V&A Explore the Collections | Searched; no general Swiss-Style characteristics page was found (only object records). Recorded as NOT_FOUND for a V&A statement of principles — not filled from other sources. |

## Operative principles

Each principle: statement, source, and how it is checked on this
site (or "judgment-only" where no machine check exists).

### SW-1 — The grid is the ordering system, decided first
- **Statement:** Layout is built on a modular/column grid with
  fixed margins and gutters; elements occupy whole grid spans;
  the grid is fixed before content is placed, not fitted after.
- **Source:** Müller-Brockmann 1981 [secondary: S4, S5 — the grid
  posters as canonical artefacts; the book itself not read].
- **Check on this site:** declared grid (unit 2px, 12 columns,
  gutter = `--card-gap` 16px, shared measure 1080px) verified by
  `site/tools/check_grid.py`: total=77 checked=77 unchecked=0
  (REPORT §13).

### SW-2 — Flush left, ragged right; no justification, no centring
- **Statement:** Text is set flush left with a ragged right edge;
  centred and justified setting are excluded (even word spacing is
  worth more than a straight second edge).
- **Source:** Style hallmark [secondary: S4]. Consistent with
  Ruder's teaching as summarised in S6 [secondary-scholarly].
- **Check on this site:** `text-align:left` is explicit on `body`;
  no `text-align:center` / `justify` declarations exist in
  `style.css` (grep-verifiable). **Recorded exception:** the
  `.initial` fallback tile centres its single glyph inside its
  frame via flex (`align-items`/`justify-content:center`) — that
  is glyph placement inside a component, not text setting; kept
  and recorded here rather than silently exempted.

### SW-3 — Typography is the primary carrier; objective sans-serif
- **Statement:** The message is carried by typography itself —
  a neutral grotesque sans (historically Akzidenz-Grotesk,
  Helvetica, Univers) — not by illustration or decoration.
- **Source:** [secondary: S4].
- **Check on this site:** judgment-only in part. The UI text is
  set in the self-hosted Noto Sans JP (a grotesque-style sans);
  the display serif (Noto Serif JP) for the hero/feature names is
  a **recorded deviation** from the classic rule, kept from
  REPORT §11 (Yasutaka's font direction and full kanji coverage).
  Swiss governs the discipline of the setting, not the §11 font
  choice; the deviation is stated, not hidden.

### SW-4 — Hierarchy by size, weight and space only
- **Statement:** Rank is expressed through type size, weight and
  white space — not through ornament, frames or colour tricks.
- **Source:** [secondary: S4, S6 — Ruder's function/form and
  contrast teaching].
- **Check on this site:** partially machine-checked — the type
  sizes all sit on the canon type scale (both verifiers,
  DC-TYPE-01). The ornament half is checked by the removal log in
  REPORT §13 (two purely decorative rules removed this pass;
  functional hairlines kept, each with its reason).

### SW-5 — Asymmetry with balance
- **Statement:** Composition is asymmetric; balance is achieved
  by the grid and by counterweight (large element vs. empty
  field), not by a central axis.
- **Source:** [secondary: S4].
- **Check on this site:** judgment-only. Concrete instances: the
  hero is a left-set title block with the stats row as
  counterweight; the feature panel is an uneven 7 + 5 column
  split (machine-checked as a span sum in check_grid.py), not a
  centred 6 + 6.

### SW-6 — White space is an active element
- **Statement:** Unprinted space is designed, not leftover: it
  groups, separates and gives the eye rest (Ruder's "unprinted
  spaces" / counter-form).
- **Source:** Ruder 1967, chapter structure as catalogued
  [read: S2 catalogue record — "Form and counter-form" chapter;
  contents secondary: S6].
- **Check on this site:** spacing comes only from
  `layout_tokens.json` via variables (margin literal scan:
  52 declarations, violations=0); this pass raised the section
  gap token 32 → 48 so sections are separated by space rather
  than by the removed decorative rule (REPORT §13).

### SW-7 — Photography is objective / documentary
- **Statement:** Photography is preferred over illustration, and
  is used as documentation, not decoration or mood imagery.
- **Source:** [secondary: S4].
- **Check on this site:** judgment-only. The site's 99 photos are
  material photographs from the source index data (unchanged);
  no illustration, stock mood imagery or generated imagery was
  introduced by any design pass. Whether each source photo is
  "documentary" in the classic sense is NOT assessed —
  NOT_FOUND as a per-photo judgement, not filled.

## Composition with the other layers [PROPOSED — not yet ruled on]

- **Swiss Style governs layout/typography discipline** — the
  "design of the design": grid, alignment, hierarchy, space.
- **Official GAFAM systems govern component tokens** (colour
  roles, materials, motion) per `canon.json` / `EFFECTS.md`.
- **Colour stays as already decided:** the Apple medium-blue
  accent (REPORT §12) + the colour-psychology draft canon.
  **The classic Swiss red accent is explicitly NOT adopted** —
  Yasutaka's Apple-blue direction (§12) wins; this layer takes
  Swiss *form*, not Swiss *colour*.
- **Kenya Hara, 『デザインのデザイン』** is the second
  "design of design" reference Yasutaka named; its composition
  with this layer is stated in `canon/DESIGNING_DESIGN.md`
  [PROPOSED].

## Gaps / NOT_FOUND

- Direct reading of Müller-Brockmann (1981), Ruder (1967) and
  Tschichold (1928): NOT done in this pass — every book-derived
  claim above is [secondary]. A future pass with the physical or
  scanned books could upgrade SW-1/SW-2/SW-6 to primary.
- A V&A statement of Swiss-Style principles: NOT_FOUND (S7).
- Any numeric grid prescription attributed to Müller-Brockmann
  (specific column counts or field counts for a page like ours):
  NOT_FOUND from a verified source — the site's 12-column grid
  is [judgment: web translation], declared in REPORT §13, not
  presented as his prescription.
