/**
 * app.ts — typed source of assets/app.js (compiled with tsc, see
 * tsconfig.json and site/README.md for the build command).
 * Behaviour: theme switch (apple default / gafam, persisted),
 * page-margin variable (canon scale only, persisted), scroll-edge
 * effect + condense on the functional-layer glass toolbar, scroll
 * reveal of cards (feature panels + index rows;
 * IntersectionObserver, staggered), search + category filter,
 * photo fallback.
 */
type ThemeName = "gafam" | "apple";

const SPACING_SCALE: readonly number[] = [0, 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96];
const THEME_KEY = "bm-theme";
const MARGIN_KEY = "bm-page-margin";

function storageGet(key: string): string | null {
  try { return localStorage.getItem(key); } catch { return null; }
}
function storageSet(key: string, value: string): void {
  try { localStorage.setItem(key, value); } catch { /* storage unavailable: session-only */ }
}

/* ---- theme switch: token overrides live in CSS under
        :root[data-theme="apple"]; here we only flip the attribute. */
const root = document.documentElement;
function applyTheme(theme: ThemeName): void {
  root.dataset["theme"] = theme;
  document.querySelectorAll<HTMLButtonElement>(".themeswitch button[data-theme-name]").forEach((b) => {
    b.setAttribute("aria-pressed", String(b.dataset["themeName"] === theme));
  });
}
const savedTheme = storageGet(THEME_KEY);
/* Default (no saved preference) is apple; a saved preference wins. */
applyTheme(savedTheme === "gafam" ? "gafam" : "apple");
document.querySelectorAll<HTMLButtonElement>(".themeswitch button[data-theme-name]").forEach((b) => {
  b.addEventListener("click", () => {
    const t = b.dataset["themeName"];
    if (t === "gafam" || t === "apple") { applyTheme(t); storageSet(THEME_KEY, t); }
  });
});

/* ---- page margin: layout_tokens.json page_margin_px is the default
        (baked into the CSS variable). A value chosen here overrides
        it for this browser and persists. Canon scale only:
        off-scale input is rejected fail-closed with a message. */
const marginInput = document.getElementById("page-margin") as HTMLInputElement | null;
const marginMsg = document.getElementById("page-margin-msg");
function applyPageMargin(v: number): void {
  root.style.setProperty("--page-margin", `${v}px`);
}
if (marginInput) {
  const saved = Number.parseInt(storageGet(MARGIN_KEY) ?? "", 10);
  if (Number.isInteger(saved) && SPACING_SCALE.includes(saved)) {
    applyPageMargin(saved);
    marginInput.value = String(saved);
  }
  marginInput.addEventListener("change", () => {
    const v = Number.parseInt(marginInput.value, 10);
    if (!Number.isInteger(v) || !SPACING_SCALE.includes(v)) {
      if (marginMsg) marginMsg.textContent = "スケールの値（0,2,4,6,8,12,16,20,24,32,40,48,64,80,96）から選んでください";
      const current = getComputedStyle(root).getPropertyValue("--page-margin").replace(/[^0-9]/g, "");
      marginInput.value = current || "24";
      return;
    }
    if (marginMsg) marginMsg.textContent = "";
    applyPageMargin(v);
    storageSet(MARGIN_KEY, String(v));
  });
}

/* ---- scroll edge effect: when content scrolls under the sticky
        functional layer, the header gains its edge/shadow
        (HIG Materials scroll edge effect — web translation). */
const head = document.querySelector<HTMLElement>(".site-head");
if (head) {
  const onScroll = (): void => { head.classList.toggle("scrolled", window.scrollY > 0); };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
}

/* ---- search + category filter */
const q = document.getElementById("q") as HTMLInputElement | null;
const cards = Array.from(document.querySelectorAll<HTMLElement>(".card[data-name]"));
const countEl = document.getElementById("hit-count");
let activeTrack = "all";
function applyFilter(): void {
  const word = q ? q.value.trim().toLowerCase() : "";
  let hits = 0;
  for (const c of cards) {
    const okTrack = activeTrack === "all" || c.dataset["track"] === activeTrack;
    const name = (c.dataset["name"] ?? "").toLowerCase();
    const show = okTrack && (!word || name.includes(word));
    c.hidden = !show;
    const shell = c.closest<HTMLElement>(".glow-shell");
    if (shell) shell.hidden = !show;
    if (show) hits += 1;
    const sec = c.closest<HTMLElement>("[data-section]");
    if (sec && show) sec.dataset["any"] = "1";
  }
  document.querySelectorAll<HTMLElement>("[data-section]").forEach((sec) => {
    sec.style.display = sec.dataset["any"] === "1" ? "" : "none";
    sec.dataset["any"] = "";
  });
  if (countEl) countEl.textContent = `${hits} / ${cards.length} ページ`;
}
if (q) q.addEventListener("input", applyFilter);
document.querySelectorAll<HTMLButtonElement>(".chip[data-track]").forEach((ch) => {
  ch.addEventListener("click", () => {
    document.querySelectorAll<HTMLButtonElement>(".chip[data-track]").forEach((x) => x.setAttribute("aria-pressed", "false"));
    ch.setAttribute("aria-pressed", "true");
    activeTrack = ch.dataset["track"] ?? "all";
    applyFilter();
  });
});
if (cards.length) applyFilter();

/* ---- scroll reveal: cards fade/slide in with a slight stagger as
        they enter the viewport (both themes; the initial
        hidden state exists only while body.reveal-on is set here, so
        no-JS still shows every card). The stagger delay is cleared
        after the reveal so hover transitions are not delayed.
        prefers-reduced-motion: the CSS turns this into a plain fade. */
if ("IntersectionObserver" in window) {
  document.body.classList.add("reveal-on");
  let revealBatch = 0;
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      const el = e.target as HTMLElement;
      const delay = (revealBatch % 8) * 40;
      revealBatch += 1;
      el.style.setProperty("--reveal-delay", `${delay}ms`);
      el.classList.add("revealed");
      io.unobserve(el);
      window.setTimeout(() => { el.style.removeProperty("--reveal-delay"); }, 1200);
    }
  }, { threshold: 0.12 });
  cards.forEach((c) => { io.observe(c); });
}

/* ---- glow animation budget: the aurora, the rotating conic ring
        and the gradient headline animate only while on screen.
        Off-screen they get .glow-paused (animation-play-state:
        paused), so the compositor is not repainting glow layers
        for content nobody is looking at. */
if ("IntersectionObserver" in window) {
  const glowIo = new IntersectionObserver((entries) => {
    for (const e of entries) {
      (e.target as HTMLElement).classList.toggle("glow-paused", !e.isIntersecting);
    }
  }, { threshold: 0.02 });
  document.querySelectorAll<HTMLElement>(".hero-aurora, .glow-wrap, .display").forEach((el) => { glowIo.observe(el); });
}

/* ---- photo fallback: a failed photo becomes an initial-letter tile
        (the material name is still shown as text on the card). */
document.querySelectorAll<HTMLImageElement>(".thumb img").forEach((img) => {
  img.addEventListener("error", () => {
    const thumb = img.closest<HTMLElement>(".thumb");
    if (!thumb) return;
    const tile = document.createElement("div");
    tile.className = "initial";
    tile.textContent = (img.alt || "?").slice(0, 1);
    thumb.replaceChildren(tile);
  });
});
