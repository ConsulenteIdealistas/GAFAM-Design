#!/usr/bin/env python3
"""set_layout.py — the single place where this site's layout margins
are decided. Adapted from ~/workspace/blender-materials-redesign/ for
this repo's layout (tokens in ../assets/, CSS in ../assets/).

Usage:
  python3 set_layout.py [--page-margin N] [--page-margin-mobile N]
                        [--section-gap N] [--card-gap N] [--card-padding N]
                        [--header-gap N] [--section-padding N]
  python3 set_layout.py --show

Behaviour (fail-closed):
  * Every value must be an integer on the canon consensus spacing
    scale (DC-SPACING-01 in canon/CONSENSUS.md):
    {0,2,4,6,8,12,16,20,24,32,40,48,64,80,96}. Off-scale (e.g. 13, 21)
    is REJECTED with exit 1 and NOTHING is written.
  * On success it writes assets/layout_tokens.json and regenerates the
    GENERATED-LAYOUT block in assets/style.css. No other file holds a
    margin literal: style.css outside that block uses var(--...) only.
"""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
TOKENS_FILE = ASSETS / "layout_tokens.json"
CSS_FILE = ASSETS / "style.css"
SCALE = {0, 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96}

# cli name -> (json key, css variable)
FIELDS = {
    "page-margin":        ("page_margin_px",        "--page-margin"),
    "page-margin-mobile": ("page_margin_mobile_px", "--page-margin-mobile"),
    "section-gap":        ("section_gap_px",        "--section-gap"),
    "card-gap":           ("card_gap_px",           "--card-gap"),
    "card-padding":       ("card_padding_px",       "--card-padding"),
    "header-gap":         ("header_gap_px",         "--header-gap"),
    "section-padding":    ("section_padding_px",    "--section-padding"),
}
# fixed scale steps also exposed as variables (DC-SPACING-01 scale)
SCALE_VARS = [0, 2, 4, 6, 8, 12, 16, 20, 24, 32, 48]

START = "/* GENERATED-LAYOUT-START (set_layout.py — do not edit by hand) */"
END = "/* GENERATED-LAYOUT-END */"

def generated_block(tokens):
    lines = [START, ":root{"]
    for cli, (key, var) in FIELDS.items():
        lines.append(f" {var}:{tokens[key]}px;")
    lines.append(" " + " ".join(f"--space-{n}:{n}px;" for n in SCALE_VARS))
    lines.append("}")
    lines.append(END)
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser()
    for cli in FIELDS:
        ap.add_argument(f"--{cli}", type=int, default=None)
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args(argv)

    tokens = json.loads(TOKENS_FILE.read_text(encoding="utf-8"))
    if args.show:
        print(json.dumps(tokens, indent=1, sort_keys=True))
        return 0

    updates = {}
    for cli, (key, var) in FIELDS.items():
        v = getattr(args, cli.replace("-", "_"))
        if v is not None:
            if v not in SCALE:
                print(f"REJECTED: --{cli} {v} is off the canon spacing scale {sorted(SCALE)}; nothing written", file=sys.stderr)
                return 1
            updates[key] = v
    if not updates:
        print("no changes requested (use --show or pass a value)")
        return 0
    tokens.update(updates)

    css = CSS_FILE.read_text(encoding="utf-8")
    block = generated_block(tokens)
    if START in css and END in css:
        css = re.sub(re.escape(START) + r".*?" + re.escape(END), block, css, flags=re.S)
    else:
        css = block + "\n\n" + css
    TOKENS_FILE.write_text(json.dumps(tokens, sort_keys=True) + "\n", encoding="utf-8")
    CSS_FILE.write_text(css, encoding="utf-8")
    print(f"updated {sorted(updates)}; layout_tokens.json + style.css regenerated")
    return 0

if __name__ == "__main__":
    sys.exit(main())
