#!/usr/bin/env python3
"""build_index.py — generate site/index.html from site/items.json.

Content is data, design is assets/style.css + assets/app.js. Items
keep their live-site order; categories appear in first-seen order.
No item-page links are invented: only items whose `link` is non-null
in items.json (the verified marble page) get an <a>; the rest show
the same label as plain text.
"""
import html, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
items = json.loads((SITE / "items.json").read_text(encoding="utf-8"))

cats = []
for it in items:
    if it["category"] not in cats:
        cats.append(it["category"])

def esc(s):
    return html.escape(str(s), quote=True)

chips = ['<button class="chip" data-track="all" aria-pressed="true">すべて</button>']
for c in cats:
    chips.append(f'<button class="chip" data-track="{esc(c)}" aria-pressed="false">{esc(c)}</button>')

sections = []
for c in cats:
    group = [it for it in items if it["category"] == c]
    cards = []
    for it in group:
        if it.get("image"):
            thumb = f'<div class="thumb"><img src="{esc(it["image"])}" alt="{esc(it["name"])}" loading="lazy"></div>'
        else:
            thumb = f'<div class="thumb"><div class="initial">{esc(it["name"][:1])}</div></div>'
        if it.get("link"):
            go = f'<a class="go" href="{esc(it["link"])}">個別ページ →</a>'
        else:
            go = '<span class="go">個別ページ →</span>'
        cards.append(
            f'<article class="card" data-name="{esc(it["name"])}" data-track="{esc(c)}">'
            + thumb
            + f'<span class="tag">{esc(c)}</span><b>{esc(it["name"])}</b>'
            + f'<span class="meta">{esc(c)} ／ 論文 {it["papers"]} 件</span>'
            + go + "</article>"
        )
    sections.append(
        f'<section data-section="{esc(c)}"><h2><span class="h2-name">{esc(c)}</span>'
        f'<span class="count">{len(group)} 件</span></h2>'
        f'<div class="grid">{"".join(cards)}</div></section>'
    )

doc = f"""<!DOCTYPE html>
<html lang="ja" data-theme="gafam">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>素材個別ページ 索引 — GAFAM Design worked example</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<header class="site-head">
 <div class="head-in">
  <div class="brand">
   <h1>素材個別ページ 索引</h1>
   <p class="subtitle">写真（出典は各ページに明記）＋個別統計（R/robustbase）＋論文へのリンク。ページはデータから自動生成される（tools/build_index.py）。デザイン: assets/style.css ／ 挙動: assets/app.js（型付きソース src/app.ts）</p>
  </div>
  <div class="themeswitch" role="group" aria-label="テーマ切替">
   <button type="button" data-theme-name="gafam" aria-pressed="true">GAFAM</button>
   <button type="button" data-theme-name="apple" aria-pressed="false">Apple</button>
  </div>
  <div class="margin-setting">
   <label for="page-margin">ページ余白 (px)</label>
   <input type="number" id="page-margin" value="24" min="0" step="2">
   <span class="msg" id="page-margin-msg" role="alert"></span>
  </div>
 </div>
</header>
<main>
 <div class="controls">
  <div class="search"><input type="search" id="q" placeholder="素材名で検索" aria-label="素材名で検索"></div>
  <span class="count" id="hit-count"></span>
 </div>
 <div class="chips">{"".join(chips)}</div>
 {"".join(sections)}
</main>
<footer>出典: 各素材ページに明記。テーマ（GAFAM / Apple）とページ余白はこのブラウザに保存される。</footer>
<script src="assets/app.js"></script>
</body>
</html>
"""
(SITE / "index.html").write_text(doc, encoding="utf-8")
print(f"index.html written: {len(cats)} categories, {len(items)} cards, {len(doc)} bytes")
