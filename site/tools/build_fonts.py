#!/usr/bin/env python3
"""build_fonts.py — self-host the site's webfonts from Fontsource.

Fonts (both SIL Open Font License 1.1; licence verified from the
google/fonts repository metadata + OFL.txt — see ../REPORT.md §11):
  - "Noto Serif JP" 700 — display serif (hero / feature / headings,
    apple theme via --font-display)
  - "Noto Sans JP" 400/600/700 — body / UI sans (both themes)

Source: Fontsource v6 files via jsDelivr
  CSS: https://cdn.jsdelivr.net/fontsource/css/<id>@latest/<weight>.css
  woff2: the absolute URLs inside that CSS (version-pinned by
  Fontsource itself, e.g. fontsource/fonts/<id>@6.0.0/...).

Fontsource splits Japanese coverage into ~120 unicode-range subsets
per weight. Shipping all of them would be several MB per weight, so
this script keeps only the subsets whose unicode-range intersects
the characters the page actually renders in that family:
  - serif set: text of .display, .feat-name, .h2-name in index.html
  - sans set:  all text in index.html
The 'latin' subset is always kept (ASCII / eyebrow / numerals).
Characters outside the kept subsets fall back to the system fonts in
the CSS stacks — re-run this script after items.json changes to
refresh coverage. The OFL texts (from the google/fonts repository)
are written next to the files, as OFL redistribution requires the
licence to accompany the fonts.

Outputs: assets/fonts/<family-id>/*.woff2, assets/fonts/OFL-*.txt,
assets/fonts.css (@font-face rules with local relative URLs).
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
UA = {"User-Agent": "gafam-design-build-fonts/1.0"}

FAMILIES = [
    # (fontsource id, css family name, weights, char-set kind)
    ("noto-serif-jp", "Noto Serif JP", [700], "serif"),
    ("noto-sans-jp", "Noto Sans JP", [400, 600, 700], "sans"),
]
OFL_URLS = {
    "OFL-noto-serif-jp.txt":
        "https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifjp/OFL.txt",
    "OFL-noto-sans-jp.txt":
        "https://raw.githubusercontent.com/google/fonts/main/ofl/notosansjp/OFL.txt",
}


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


def parse_range(spec):
    """unicode-range spec -> list of (lo, hi) codepoint ranges."""
    out = []
    for tok in spec.split(","):
        tok = tok.strip().upper().removeprefix("U+")
        if not tok:
            continue
        if "?" in tok:  # wildcard nibble(s): U+4?? -> 0x400-0x4FF
            lo = int(tok.replace("?", "0"), 16)
            hi = int(tok.replace("?", "F"), 16)
            out.append((lo, hi))
        elif "-" in tok:
            a, b = tok.split("-", 1)
            out.append((int(a, 16), int(b, 16)))
        else:
            out.append((int(tok, 16), int(tok, 16)))
    return out


def intersects(ranges, chars):
    cps = {ord(c) for c in chars}
    return any(lo <= cp <= hi for cp in cps for lo, hi in ranges)


def main():
    index_html = (SITE / "index.html").read_text(encoding="utf-8")
    sans_chars, serif_chars = char_sets(index_html)
    charsets = {"sans": sans_chars, "serif": serif_chars}
    print(f"rendered chars: sans={len(sans_chars)} serif={len(serif_chars)}")

    FONTS_DIR.mkdir(exist_ok=True)
    css_blocks = []
    total_bytes = 0
    total_files = 0
    for fid, fname, weights, kind in FAMILIES:
        fam_dir = FONTS_DIR / fid
        fam_dir.mkdir(exist_ok=True)
        chars = charsets[kind]
        for weight in weights:
            css_url = f"https://cdn.jsdelivr.net/fontsource/css/{fid}@latest/{weight}.css"
            css = fetch(css_url).decode("utf-8")
            blocks = re.findall(r"@font-face\s*\{(.*?)\}", css, flags=re.S)
            kept = skipped = kept_bytes = 0
            for block in blocks:
                url = re.search(r"url\((https://[^)]+\.woff2)\)", block).group(1)
                base = url.rsplit("/", 1)[1]
                subset = base.split("-")[0]
                m = re.search(r"unicode-range:\s*([^;]+);", block)
                ranges = parse_range(m.group(1)) if m else []
                if subset != "latin" and not intersects(ranges, chars):
                    skipped += 1
                    continue
                data = fetch(url)
                (fam_dir / base).write_bytes(data)
                kept += 1
                kept_bytes += len(data)
                rng = m.group(1).strip() if m else ""
                css_blocks.append(
                    "@font-face{\n"
                    f" font-family:\"{fname}\";\n"
                    " font-style:normal;\n"
                    f" font-weight:{weight};\n"
                    " font-display:swap;\n"
                    f" src:url(\"fonts/{fid}/{base}\") format(\"woff2\");\n"
                    + (f" unicode-range:{rng};\n" if rng else "")
                    + "}")
            print(f"{fid} {weight}: kept {kept}/{kept + skipped} subsets, "
                  f"{kept_bytes} bytes")
            total_bytes += kept_bytes
            total_files += kept

    for name, url in OFL_URLS.items():
        (FONTS_DIR / name).write_bytes(fetch(url))
        print(f"licence written: assets/fonts/{name}")

    header = (
        "/* Self-hosted webfonts — generated by tools/build_fonts.py.\n"
        "   Noto Serif JP / Noto Sans JP, SIL Open Font License 1.1\n"
        "   (licence texts: fonts/OFL-noto-serif-jp.txt,\n"
        "   fonts/OFL-noto-sans-jp.txt). Files: Fontsource v6 woff2\n"
        "   subsets, pruned to the characters this page renders;\n"
        "   glyphs outside the kept subsets fall back to system fonts.\n"
        "   Re-run tools/build_fonts.py after items.json changes. */\n")
    (ASSETS / "fonts.css").write_text(
        header + "\n" + "\n".join(css_blocks) + "\n", encoding="utf-8")
    print(f"TOTAL: {total_files} woff2 files, {total_bytes} bytes "
          f"({total_bytes / 1048576:.2f} MiB) -> assets/fonts/, assets/fonts.css")
    return 0


if __name__ == "__main__":
    sys.exit(main())
