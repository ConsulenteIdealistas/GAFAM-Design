#!/usr/bin/env python3
"""build_index.py — generate site/index.html from site/items.json.

Design (2026-12-27, from scratch — see ../REPORT.md §10): editorial
photo index. Structure: floating glass toolbar / display-type hero /
glass category nav / per-category FEATURE panel (first item, split
photo + side title) / standard entries as numbered index rows.
Glow layer (2026-12-27): hero aurora + gradient display type, and
the FIRST feature panel only is wrapped in .glow-shell/.glow-wrap
(rotating conic ring). Asset URLs carry a ?v= cache-bust version —
bump GLOW_V when style.css/app.js change so browsers drop the old
cached copy instead of painting over it.
Content is data only: items keep their live-site order, categories
appear in first-seen order, no item-page links are invented (only
items whose `link` is non-null in items.json — the verified marble
page — get an <a>; the rest show the same label as plain text).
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

total_papers = sum(it["papers"] for it in items)
n_photos = sum(1 for it in items if it.get("image"))

def esc(s):
    return html.escape(str(s), quote=True)

def thumb(it, cls="thumb"):
    if it.get("image"):
        return f'<div class="{cls}"><img src="{esc(it["image"])}" alt="{esc(it["name"])}" loading="lazy"></div>'
    return f'<div class="{cls}"><div class="initial">{esc(it["name"][:1])}</div></div>'

def go(it):
    if it.get("link"):
        return f'<a class="go" href="{esc(it["link"])}">個別ページ →</a>'
    return '<span class="go">個別ページ →</span>'

chips = ['<button class="chip" data-track="all" aria-pressed="true">すべて</button>']
for c in cats:
    chips.append(f'<button class="chip" data-track="{esc(c)}" aria-pressed="false">{esc(c)}</button>')

sections = []
n = 0  # global index number across all items, in data order
for ci, c in enumerate(cats):
    group = [it for it in items if it["category"] == c]
    parts = []
    for j, it in enumerate(group):
        n += 1
        idx = f"{n:03d}"
        if j == 0:
            feat = (
                f'<article class="card feature" data-name="{esc(it["name"])}" data-track="{esc(c)}">'
                + thumb(it, "thumb feature-media")
                + '<div class="feature-body">'
                + f'<span class="tag">{esc(c)}</span>'
                + f'<span class="feat-idx">No. {idx}</span>'
                + f'<b class="feat-name">{esc(it["name"])}</b>'
                + f'<span class="meta">{esc(c)} ／ 論文 {it["papers"]} 件</span>'
                + go(it) + "</div></article>"
            )
            if ci == 0:
                feat = f'<div class="glow-shell"><div class="glow-wrap">{feat}</div></div>'
            parts.append(feat)
        else:
            parts.append(
                f'<article class="card entry" data-name="{esc(it["name"])}" data-track="{esc(c)}">'
                + f'<span class="entry-idx">{idx}</span>'
                + thumb(it)
                + '<div class="entry-main">'
                + f'<b>{esc(it["name"])}</b>'
                + f'<span class="meta">{esc(c)} ／ 論文 {it["papers"]} 件</span>'
                + "</div>" + go(it) + "</article>"
            )
    sections.append(
        f'<section data-section="{esc(c)}"><h2><span class="h2-idx">{ci + 1:02d}</span>'
        f'<span class="h2-name">{esc(c)}</span>'
        f'<span class="count">{len(group)} 件</span></h2>'
        f'<div class="entries">{"".join(parts)}</div></section>'
    )

doc = f"""<!DOCTYPE html>
<html lang="ja" data-theme="apple">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>素材個別ページ 索引 — GAFAM Design worked example</title>
<link rel="stylesheet" href="assets/style.css?v=20261227-font2">
<link rel="stylesheet" href="assets/fonts.css?v=20261227-font2">
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs><filter id="glass-refract" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.008 0.012" numOctaves="2" seed="7" result="n"/><feGaussianBlur in="n" stdDeviation="4" result="nb"/><feDisplacementMap in="SourceGraphic" in2="nb" scale="24" xChannelSelector="R" yChannelSelector="G"/></filter></defs></svg>
<header class="site-head">
 <div class="head-in">
  <div class="brand">
   <span class="brand-name">素材索引</span>
   <span class="brand-count">{len(items)} 点 ／ {len(cats)} カテゴリ</span>
  </div>
  <div class="themeswitch" role="group" aria-label="テーマ切替">
   <button type="button" data-theme-name="gafam" aria-pressed="false">GAFAM</button>
   <button type="button" data-theme-name="apple" aria-pressed="true">Apple</button>
  </div>
  <div class="margin-setting">
   <label for="page-margin">ページ余白 (px)</label>
   <input type="number" id="page-margin" value="24" min="0" step="2">
   <span class="msg" id="page-margin-msg" role="alert"></span>
  </div>
 </div>
</header>
<main>
 <div class="hero">
  <div class="hero-aurora" aria-hidden="true"></div>
  <p class="eyebrow">Blender Materials — Index</p>
  <h1 class="display">素材個別ページ<br>索引</h1>
  <p class="lede">写真（出典は各ページに明記）＋個別統計（R/robustbase）＋論文へのリンク。ページはデータから自動生成される（tools/build_index.py）。</p>
  <div class="stats">
   <div class="stat"><span class="stat-num">{len(items)}</span><span class="stat-label">ページ</span></div>
   <div class="stat"><span class="stat-num">{len(cats)}</span><span class="stat-label">カテゴリ</span></div>
   <div class="stat"><span class="stat-num">{total_papers}</span><span class="stat-label">論文件数（合計）</span></div>
   <div class="stat"><span class="stat-num">{n_photos}</span><span class="stat-label">写真</span></div>
  </div>
 </div>
 <nav class="chips" aria-label="カテゴリ">{"".join(chips)}</nav>
 <div class="controls">
  <div class="search"><input type="search" id="q" placeholder="素材名で検索" aria-label="素材名で検索"></div>
  <span class="count" id="hit-count"></span>
 </div>
 {"".join(sections)}
</main>
<footer>出典: 各素材ページに明記。デザイン: assets/style.css（正本 ../canon/）／ 挙動: assets/app.js（型付きソース src/app.ts）。テーマ（GAFAM / Apple）とページ余白はこのブラウザに保存される。</footer>
<script src="assets/app.js?v=20261227-glow1"></script>
</body>
</html>
"""
(SITE / "index.html").write_text(doc, encoding="utf-8")
print(f"index.html written: {len(cats)} categories, {len(items)} cards, {len(doc)} bytes")
