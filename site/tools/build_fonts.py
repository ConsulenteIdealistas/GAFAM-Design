#!/usr/bin/env python3
"""build_fonts.py — self-host the site's webfonts as true subsets.

Fonts (both SIL Open Font License 1.1; licence verified from the
google/fonts repository metadata + OFL.txt — see ../../REPORT.md
section 11):
  - "Noto Serif JP" 700 — display serif (hero / feature / headings,
    apple theme via --font-display)
  - "Noto Sans JP" 400/600/700 — body / UI sans (both themes)

Method (supersedes the Fontsource subset-intersection build of
2026-12-27, which produced 205 woff2 files / 2,543,268 bytes —
impractical to upload through the GitHub web UI):
  1. Download the official full variable fonts from the google/fonts
     repository (cached under tools/.font-src-cache/, not shipped):
       NotoSansJP[wght].ttf
         https://raw.githubusercontent.com/google/fonts/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf
       NotoSerifJP[wght].ttf
         https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifjp/NotoSerifJP%5Bwght%5D.ttf
  2. Pin the wght axis at the needed weight
     (fontTools.varLib.instancer).
  3. Subset with fontTools (pyftsubset engine) to the required
     character set and save as woff2 — exactly ONE file per
     (family, weight): 4 files total.

Required character set, per role:
  - the measured page set (same extraction as the previous build:
    sans = all text rendered by index.html; serif = text of
    .display / .feat-name / .h2-name + "No.0123456789 ")
  - UNION a recorded basic set: ASCII printable (U+0020-U+007E),
    Japanese punctuation (see BASIC_EXTRA below), full-width
    space U+3000, full-width tilde U+FF5E
  - UNION the characters used by the site's UI strings (string
    literals in src/app.ts; index.html text is already in the page
    sets)

After subsetting, every output file is verified with fontTools:
each required character for its role must have a glyph in the
file's cmap. The check prints total/checked/unchecked and the
build FAILS (exit 1) if any glyph is missing.

The OFL texts (from the google/fonts repository) are written next
to the files, as OFL redistribution requires the licence to
accompany the fonts. Characters outside the subset fall back to
the system fonts in the CSS stacks — re-run this script after
items.json changes to refresh coverage.

Outputs: assets/fonts/<family-id>/<family-id>-<weight>.woff2,
assets/fonts/OFL-*.txt, assets/fonts.css (one @font-face per
family/weight, font-display: swap, local relative URLs).
"""
import html as htmlmod
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
ASSETS = SITE / "assets"
FONTS_DIR = ASSETS / "fonts"
CACHE = HERE / ".font-src-cache"
UA = {"User-Agent": "gafam-design-build-fonts/2.0"}

FAMILIES = [
    # (file id, css family name, weights, char-set kind, source url)
    ("noto-serif-jp", "Noto Serif JP", [700], "serif",
     "https://raw.githubusercontent.com/google/fonts/main/ofl/"
     "notoserifjp/NotoSerifJP%5Bwght%5D.ttf"),
    ("noto-sans-jp", "Noto Sans JP", [400, 600, 700], "sans",
     "https://raw.githubusercontent.com/google/fonts/main/ofl/"
     "notosansjp/NotoSansJP%5Bwght%5D.ttf"),
]
OFL_URLS = {
    "OFL-noto-serif-jp.txt":
        "https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifjp/OFL.txt",
    "OFL-noto-sans-jp.txt":
        "https://raw.githubusercontent.com/google/fonts/main/ofl/notosansjp/OFL.txt",
}

# Recorded basic set beyond ASCII printable:
# U+30FB KATAKANA MIDDLE DOT, U+3001 IDEOGRAPHIC COMMA,
# U+3002 IDEOGRAPHIC FULL STOP, U+300C/U+300D corner brackets,
# U+300E/U+300F double corner brackets, U+FF08/U+FF09 fullwidth
# parentheses, U+3010/U+3011 black lenticular brackets,
# U+301C WAVE DASH, U+2026 HORIZONTAL ELLIPSIS,
# U+2015 HORIZONTAL BAR, U+3000 IDEOGRAPHIC SPACE,
# U+FF5E FULLWIDTH TILDE
BASIC_EXTRA = "".join(chr(cp) for cp in (
    0x30FB, 0x3001, 0x3002, 0x300C, 0x300D, 0x300E, 0x300F,
    0xFF08, 0xFF09, 0x3010, 0x3011, 0x301C, 0x2026, 0x2015,
    0x3000, 0xFF5E))
BASIC = {chr(cp) for cp in range(0x20, 0x7F)} | set(BASIC_EXTRA)


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req) as r:
        return r.read()


def strip_tags(fragment):
    return htmlmod.unescape(re.sub(r"<[^>]+>", "", fragment))


def char_sets(index_html):
    """(sans set, serif set) of characters rendered by index.html."""
    body = re.search(r"<body>(.*)</body>", index_html, flags=re.S).group(1)
    sans = set(strip_tags(body))
    serif = set()
    for cls in ("display", "feat-name", "h2-name"):
        for m in re.finditer(r'class="[^"]*\b' + cls + r'\b[^"]*"[^>]*>(.*?)</',
                             body, flags=re.S):
            serif |= set(strip_tags(m.group(1)))
    # letters/digits/punct used by serif-styled numerals and labels
    serif |= set("No.0123456789 ")
    return sans, serif


def ui_chars():
    """Characters used by UI strings in src/app.ts (string literals)."""
    src = (SITE / "src" / "app.ts").read_text(encoding="utf-8")
    chars = set()
    for m in re.finditer(r'"([^"\n]*)"|\'([^\'\n]*)\'|`([^`]*)`', src):
        chars |= set(next(g for g in m.groups() if g is not None))
    return chars


def subset_font(src_path, weight, chars, out_path):
    """Pin wght, subset to chars, save woff2; return byte size."""
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    font = TTFont(str(src_path))
    instantiateVariableFont(font, {"wght": weight}, inplace=True)
    opts = subset.Options(
        flavor="woff2",
        layout_features=["*"],
        name_IDs=["*"],
        notdef_glyph=True,
        notdef_outline=True,
        recommended_glyphs=True,
    )
    ss = subset.Subsetter(options=opts)
    ss.populate(text="".join(sorted(chars)))
    ss.subset(font)
    font.save(str(out_path))
    return out_path.stat().st_size


def check_coverage(path, required):
    """(total, checked, missing) of required chars against the cmap."""
    from fontTools.ttLib import TTFont
    font = TTFont(str(path))
    cmap = font.getBestCmap()
    missing = sorted(c for c in required if ord(c) not in cmap)
    return len(required), len(required) - len(missing), missing


def main():
    index_html = (SITE / "index.html").read_text(encoding="utf-8")
    page_sans, page_serif = char_sets(index_html)
    ui = ui_chars()
    common = BASIC | ui
    # Control characters (newline/tab from HTML formatting and
    # app.ts template literals) are layout, not rendered glyphs —
    # no font maps them in its cmap, so they are excluded from the
    # required set (and counted here, not silently dropped).
    def renderable(chars):
        kept = {c for c in chars if 0x20 <= ord(c) and not 0x7F <= ord(c) <= 0x9F}
        return kept, len(chars) - len(kept)

    sans_req, dropped_s = renderable(page_sans | common)
    serif_req, dropped_r = renderable(page_serif | common)
    required = {"sans": sans_req, "serif": serif_req}
    print(f"control chars excluded (not glyphs): "
          f"sans={dropped_s} serif={dropped_r}")
    print(f"page chars: sans={len(page_sans)} serif={len(page_serif)}")
    print(f"basic set={len(BASIC)} ui chars (app.ts literals)={len(ui)}")
    print(f"required: sans={len(required['sans'])} "
          f"serif={len(required['serif'])}")

    CACHE.mkdir(exist_ok=True)
    FONTS_DIR.mkdir(exist_ok=True)
    css_blocks = []
    total_bytes = 0
    total_files = 0
    failures = 0
    for fid, fname, weights, kind, url in FAMILIES:
        src_name = (url.rsplit("/", 1)[1]
                    .replace("%5B", "[").replace("%5D", "]"))
        src_path = CACHE / src_name
        if not src_path.exists():
            src_path.write_bytes(fetch(url))
            print(f"downloaded source: {src_name} "
                  f"({src_path.stat().st_size} bytes)")
        fam_dir = FONTS_DIR / fid
        fam_dir.mkdir(exist_ok=True)
        # drop the previous build's many-small-subsets files
        for old in fam_dir.glob("*.woff2"):
            old.unlink()
        chars = required[kind]
        for weight in weights:
            out_name = f"{fid}-{weight}.woff2"
            out_path = fam_dir / out_name
            size = subset_font(src_path, weight, chars, out_path)
            total, checked, missing = check_coverage(out_path, chars)
            status = "OK" if not missing else "MISSING: " + "".join(missing)
            print(f"{out_name}: {size} bytes; cmap coverage "
                  f"total={total} checked={checked} "
                  f"unchecked={total - checked} [{status}]")
            if missing:
                failures += 1
            total_bytes += size
            total_files += 1
            css_blocks.append(
                "@font-face{\n"
                f" font-family:\"{fname}\";\n"
                " font-style:normal;\n"
                f" font-weight:{weight};\n"
                " font-display:swap;\n"
                f" src:url(\"fonts/{fid}/{out_name}\") format(\"woff2\");\n"
                "}")

    for name, ofl_url in OFL_URLS.items():
        (FONTS_DIR / name).write_bytes(fetch(ofl_url))
        print(f"licence written: assets/fonts/{name}")

    header = (
        "/* Self-hosted webfonts — generated by tools/build_fonts.py.\n"
        "   Noto Serif JP / Noto Sans JP, SIL Open Font License 1.1\n"
        "   (licence texts: fonts/OFL-noto-serif-jp.txt,\n"
        "   fonts/OFL-noto-sans-jp.txt). One true-subset woff2 per\n"
        "   (family, weight), built with fontTools from the official\n"
        "   full fonts (google/fonts) and subset to the characters\n"
        "   this page renders + a recorded basic/UI set; glyphs\n"
        "   outside the subset fall back to system fonts.\n"
        "   Re-run tools/build_fonts.py after items.json changes. */\n")
    (ASSETS / "fonts.css").write_text(
        header + "\n" + "\n".join(css_blocks) + "\n", encoding="utf-8")
    print(f"TOTAL: {total_files} woff2 files, {total_bytes} bytes "
          f"({total_bytes / 1024:.1f} KiB) -> assets/fonts/, assets/fonts.css")
    if failures:
        print("FAIL: glyph coverage incomplete", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
