#!/usr/bin/env python3
"""build_fonts.py — self-host the site's webfonts as true subsets.

Fonts:
  - "BIZ UDPGothic" 400/700 — the site's Japanese font (body / UI /
    display, both themes via --font-sans and --font-display).
    SIL Open Font License 1.1 (Morisawa; licence verified from the
    google/fonts repository metadata + OFL.txt). Adopted
    2026-12-27 by the owner over GenJyuu Gothic, Chiron Hei HK and
    Sawarabi Gothic. The font ships only 400/700, so the site's 600
    requests are mapped to the 700 file by an explicit @font-face
    (see fonts.css generation below).
  - "Cretino" 400 — logo wordmark only (Latin; hero eyebrow).
    CC0 / public domain (Ray Larabie / Typodermic Fonts; licence
    text inside the author's distribution archive, written out as
    fonts/CC0-cretino.txt). Adopted 2026-12-27 by the owner.

Method:
  1. Download the official full fonts (cached under
     tools/.font-src-cache/, not shipped):
       BIZ UDPGothic — static TTFs from the google/fonts repository
         ofl/bizudpgothic/BIZUDPGothic-Regular.ttf / -Bold.ttf
       Cretino — the author's dafont distribution zip.
  2. Subset with fontTools (pyftsubset engine) to the required
     character set and save as woff2 — exactly ONE file per
     (family, weight).

Required character set:
  - the measured page set (same extraction as before: all text
    rendered by index.html; the display classes .display /
    .feat-name / .h2-name are part of it)
  - UNION a recorded basic set: ASCII printable (U+0020-U+007E),
    Japanese punctuation (see BASIC_EXTRA below), full-width
    space U+3000, full-width tilde U+FF5E
  - UNION the characters used by the site's UI strings (string
    literals in src/app.ts; index.html text is already in the
    page set)

After subsetting, every output file is verified with fontTools:
each required character for its role must have a glyph in the
file's cmap. The check prints total/checked/unchecked and the
build FAILS (exit 1) if any glyph is missing.

The OFL text (from the google/fonts repository) is written next
to the files, as OFL redistribution requires the licence to
accompany the fonts. Characters outside the subset fall back to
the system fonts in the CSS stacks — re-run this script after
items.json changes to refresh coverage.

Outputs: assets/fonts/<family-id>/<family-id>-<weight>.woff2,
assets/fonts/OFL-*.txt, assets/fonts/CC0-cretino.txt,
assets/fonts.css (one @font-face per family/weight, plus the
600->700 mapping face for BIZ UDPGothic, font-display: swap,
local relative URLs).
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

GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/bizudpgothic/"
BIZ_SOURCES = {  # weight -> (source filename, url)
    400: ("BIZUDPGothic-Regular.ttf", GF + "BIZUDPGothic-Regular.ttf"),
    700: ("BIZUDPGothic-Bold.ttf", GF + "BIZUDPGothic-Bold.ttf"),
}
BIZ_OFL_URL = GF + "OFL.txt"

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


def page_chars(index_html):
    """All characters rendered by index.html (body text)."""
    body = re.search(r"<body>(.*)</body>", index_html, flags=re.S).group(1)
    return set(strip_tags(body))


def ui_chars():
    """Characters used by UI strings in src/app.ts (string literals)."""
    src = (SITE / "src" / "app.ts").read_text(encoding="utf-8")
    chars = set()
    for m in re.finditer(r'"([^"\n]*)"|\'([^\'\n]*)\'|`([^`]*)`', src):
        chars |= set(next(g for g in m.groups() if g is not None))
    return chars


def subset_font(src_path, chars, out_path):
    """Subset a static font, save woff2."""
    from fontTools import subset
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
    from fontTools.ttLib import TTFont
    font = TTFont(str(src_path))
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
    page = page_chars(index_html)
    ui = ui_chars()
    # Control characters (newline/tab from HTML formatting and
    # app.ts template literals) are layout, not rendered glyphs —
    # no font maps them in its cmap, so they are excluded from the
    # required set (and counted here, not silently dropped).
    raw = page | BASIC | ui
    req = {c for c in raw if 0x20 <= ord(c) and not 0x7F <= ord(c) <= 0x9F}
    print(f"control chars excluded (not glyphs): {len(raw) - len(req)}")
    print(f"page chars={len(page)} basic set={len(BASIC)} "
          f"ui chars (app.ts literals)={len(ui)}")
    print(f"required (BIZ UDPGothic, all roles): {len(req)}")

    CACHE.mkdir(exist_ok=True)
    FONTS_DIR.mkdir(exist_ok=True)
    css_blocks = []
    total_bytes = 0
    total_files = 0
    failures = 0

    # --- BIZ UDPGothic 400/700 ---
    fid, fname = "biz-udpgothic", "BIZ UDPGothic"
    fam_dir = FONTS_DIR / fid
    fam_dir.mkdir(exist_ok=True)
    for old in fam_dir.glob("*.woff2"):
        old.unlink()
    for weight, (src_name, url) in sorted(BIZ_SOURCES.items()):
        src_path = CACHE / src_name
        if not src_path.exists():
            src_path.write_bytes(fetch(url))
            print(f"downloaded source: {src_name} "
                  f"({src_path.stat().st_size} bytes)")
        out_name = f"{fid}-{weight}.woff2"
        out_path = fam_dir / out_name
        size = subset_font(src_path, req, out_path)
        total, checked, missing = check_coverage(out_path, req)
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
    # The font ships no 600; map the site's 600 requests to the
    # 700 file explicitly instead of relying on browser synthesis.
    css_blocks.append(
        "@font-face{\n"
        " font-family:\"BIZ UDPGothic\";\n"
        " font-style:normal;\n"
        " font-weight:600;\n"
        " font-display:swap;\n"
        " src:url(\"fonts/biz-udpgothic/biz-udpgothic-700.woff2\")"
        " format(\"woff2\");\n"
        "}")
    (FONTS_DIR / "OFL-biz-udpgothic.txt").write_bytes(fetch(BIZ_OFL_URL))
    print("licence written: assets/fonts/OFL-biz-udpgothic.txt")

    # --- Cretino — static OTF in a zip archive (the author's
    # dafont distribution). Logo role only: ASCII printable + the
    # hero eyebrow string, intersected with the source cmap;
    # characters the font does not carry are counted and printed,
    # not dropped silently (they fall back to the CSS stack).
    import zipfile
    zip_path = CACHE / "cretino.zip"
    if not zip_path.exists():
        zip_path.write_bytes(fetch("https://dl.dafont.com/dl/?f=cretino"))
        print(f"downloaded source: cretino.zip ({zip_path.stat().st_size} bytes)")
    with zipfile.ZipFile(zip_path) as z:
        otf_path = CACHE / "Cretino.otf"
        otf_path.write_bytes(z.read("Cretino.otf"))
        (FONTS_DIR / "CC0-cretino.txt").write_text(
            z.read("License.txt").decode("cp1252"), encoding="utf-8")
    print("licence written: assets/fonts/CC0-cretino.txt")
    from fontTools.ttLib import TTFont as _TTFont
    src_cmap = _TTFont(str(otf_path)).getBestCmap()
    wanted = {chr(cp) for cp in range(0x20, 0x7F)} | set("Blender Materials — Index")
    logo_req = {c for c in wanted if ord(c) in src_cmap}
    not_in_font = wanted - logo_req
    print(f"cretino: wanted={len(wanted)} in-cmap={len(logo_req)} "
          f"not-in-font={len(not_in_font)} ({''.join(sorted(not_in_font))})")
    fam_dir = FONTS_DIR / "cretino"
    fam_dir.mkdir(exist_ok=True)
    for old in fam_dir.glob("*.woff2"):
        old.unlink()
    out_path = fam_dir / "cretino-400.woff2"
    size = subset_font(otf_path, logo_req, out_path)
    total, checked, missing = check_coverage(out_path, logo_req)
    status = "OK" if not missing else "MISSING: " + "".join(missing)
    print(f"cretino-400.woff2: {size} bytes; cmap coverage "
          f"total={total} checked={checked} "
          f"unchecked={total - checked} [{status}]")
    if missing:
        failures += 1
    total_bytes += size
    total_files += 1
    css_blocks.append(
        "@font-face{\n"
        " font-family:\"Cretino\";\n"
        " font-style:normal;\n"
        " font-weight:400;\n"
        " font-display:swap;\n"
        " src:url(\"fonts/cretino/cretino-400.woff2\") format(\"woff2\");\n"
        "}")

    header = (
        "/* Self-hosted webfonts — generated by tools/build_fonts.py.\n"
        "   BIZ UDPGothic (Japanese: body / UI / display), SIL Open\n"
        "   Font License 1.1 (licence text:\n"
        "   fonts/OFL-biz-udpgothic.txt); the font ships 400/700\n"
        "   only, so weight 600 is mapped to the 700 file by an\n"
        "   explicit @font-face above. Cretino (logo only), CC0 /\n"
        "   public domain (fonts/CC0-cretino.txt). One true-subset\n"
        "   woff2 per (family, weight), built with fontTools from\n"
        "   the official full fonts and subset to the characters\n"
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
