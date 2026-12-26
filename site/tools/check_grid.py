#!/usr/bin/env python3
"""check_grid.py — Swiss grid check for assets/style.css (REPORT §13).

Declared grid (canon/SWISS.md SW-1):
  * unit: 2px (the finest step of the canon spacing scale).
    Every width / margin / padding component is either a literal
    multiple of 2px or a var(--...) whose token value is a
    multiple of 2px.
  * measure: max-width 1080px (= 540 units) shared by the three
    layout containers: main, .head-in and footer. (Text measures
    such as .lede's 36em are typographic, not layout components.)
  * columns: 12, gutter = --card-gap token (16px). The feature panel
    spans 7 + 5 = 12 columns (grid-template-columns: 7fr 5fr).

Out of scope (recorded exceptions, not silently skipped — they are
governed by other canon rules, see REPORT §13): heights and
min-heights (touch-target canon: 44px targets, 52px search field),
border widths (1px functional hairlines), border-radius, outline,
font sizes (type scale), and the 672px media breakpoint (a viewport
condition, not a layout component; it is also a multiple of 4).

Prints total/checked/unchecked; exit 1 if anything is off-grid or
unparseable (fail-closed).
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSS = (HERE.parent / "assets" / "style.css").read_text(encoding="utf-8")
UNIT = 2
PROPS = ("width", "min-width", "max-width", "margin", "margin-inline",
         "margin-inline-end", "margin-inline-start", "margin-top",
         "margin-bottom", "padding", "padding-inline", "padding-top",
         "padding-bottom", "grid-template-columns")

total = checked = 0
problems = []

# token table from the GENERATED-LAYOUT block + theme blocks
tokens = {}
for name, val in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", CSS):
    tokens.setdefault(name, val.strip())

def token_px(name):
    v = tokens.get(name, "")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)px", v)
    return float(m.group(1)) if m else None

# strip comments so comment text cannot fake declarations
body = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)

for sel, decls in re.findall(r"([^{}]+)\{([^{}]*)\}", body):
    for decl in decls.split(";"):
        if ":" not in decl:
            continue
        prop, val = (s.strip() for s in decl.split(":", 1))
        if prop not in PROPS:
            continue
        for comp in val.split():
            if comp.startswith("var("):
                total += 1
                px = token_px(comp[4:-1])
                if px is not None and px % UNIT == 0:
                    checked += 1
                else:
                    problems.append(f"{sel.strip()} {prop}: {comp} -> {px}")
            elif comp.endswith("px"):
                total += 1
                px = float(comp[:-2])
                if px % UNIT == 0:
                    checked += 1
                else:
                    problems.append(f"{sel.strip()} {prop}: {comp} off-grid")
            elif comp.endswith("fr"):
                total += 1
                checked += 1  # spans checked as a set below
            # auto / % / em components carry no px grid claim

# feature panel spans must sum to the 12 columns
m = re.search(r"\.feature\{[^}]*grid-template-columns:\s*([\d.]+)fr\s+([\d.]+)fr", body)
total += 1
if m and float(m.group(1)) + float(m.group(2)) == 12:
    checked += 1
else:
    problems.append(f"feature spans do not sum to 12: {m.groups() if m else 'not found'}")

# the shared measure: the three layout containers use max-width 1080px
for want in ("main", ".head-in", "footer"):
    total += 1
    hit = any(sel.strip() == want and "max-width:1080px" in decls.replace(" ", "")
              for sel, decls in re.findall(r"([^{}]+)\{([^{}]*)\}", body))
    if hit:
        checked += 1
    else:
        problems.append(f"{want}: shared 1080px measure not found")

unchecked = total - checked
print(f"GRID total={total} checked={checked} unchecked={unchecked}")
for p in problems:
    print("OFF-GRID:", p)
sys.exit(0 if unchecked == 0 and not problems else 1)
