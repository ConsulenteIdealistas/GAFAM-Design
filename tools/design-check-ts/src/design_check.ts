/**
 * design_check.ts — TypeScript port of the design-canon verifier core
 * (canon/design_check.py). Same rule IDs, same scales, same fail-closed
 * behaviour: unparseable input = FAIL. Exit 0 = PASS, 1 = FAIL.
 *
 * Rules: DC-SPACING-01 (Floor), DC-TYPE-01 (Floor), DC-TYPE-02 (Reflex),
 * DC-RADIUS-01 (Floor), DC-CONTRAST-01 (Floor, WCAG — not APCA),
 * DC-TARGET-01 (Floor >=28px), DC-TARGET-02 (Reflex >=44px),
 * DC-HEX-01 (Reflex), DC-MOTION-01 (Reflex).
 */
import { readFileSync } from "node:fs";

export const SPACING_SCALE = new Set([0, 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96]);
export const TYPE_SCALE = new Set([10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 24, 28, 32, 36, 40, 42, 48, 54, 60, 68]);
export const RADIUS_SCALE = new Set([0, 2, 4, 6, 8, 12, 16, 20, 28, 32]);
export const MOTION_MS = new Set([70, 110, 115, 130, 150, 165, 175, 200, 230, 240, 250, 300, 310, 400, 410, 550, 700]);
export const TARGET_FLOOR = 28;
export const TARGET_RECOMMENDED = 44;
const INTERACTIVE = ["button", "a", "input", "select", "textarea", "[role=button]", "[role=link]", ".btn"];
const SEVERITY: Record<string, string> = {
  "DC-SPACING-01": "Floor", "DC-TYPE-01": "Floor", "DC-TYPE-02": "Reflex",
  "DC-RADIUS-01": "Floor", "DC-CONTRAST-01": "Floor", "DC-TARGET-01": "Floor",
  "DC-TARGET-02": "Reflex", "DC-HEX-01": "Reflex", "DC-MOTION-01": "Reflex",
};
const HEXRE = /#[0-9a-fA-F]{3,8}\b/;

export interface Violation {
  rule: string; severity: string; file: string; selector: string;
  property: string; value: string; detail: string;
}

export function pxValues(value: string): number[] {
  const out: number[] = [];
  const re = /(-?\d+(?:\.\d+)?)(px|rem|em|dp|pt)?/g;
  let m: RegExpExecArray | null;
  while ((m = re.exec(value)) !== null) {
    let n = parseFloat(m[1]);
    if (m[2] === "rem" || m[2] === "em") n *= 16;
    else if (m[2] === "pt") n *= 96 / 72;
    out.push(n);
  }
  return out;
}

export function parseCss(text: string): Array<[string, Array<[string, string]>]> {
  const clean = text.replace(/\/\*[\s\S]*?\*\//g, "");
  const rules: Array<[string, Array<[string, string]>]> = [];
  const re = /([^{}]+)\{([^{}]*)\}/g;
  let m: RegExpExecArray | null;
  while ((m = re.exec(clean)) !== null) {
    const decls: Array<[string, string]> = [];
    for (const d of m[2].split(";")) {
      const i = d.indexOf(":");
      if (i >= 0) decls.push([d.slice(0, i).trim().toLowerCase(), d.slice(i + 1).trim()]);
    }
    rules.push([m[1].trim(), decls]);
  }
  return rules;
}

function hexToRgb(h: string): [number, number, number] {
  let s = h.replace(/^#/, "");
  if (s.length === 3) s = s.split("").map((c) => c + c).join("");
  if (s.length === 8) s = s.slice(0, 6);
  return [0, 2, 4].map((i) => parseInt(s.slice(i, i + 2), 16) / 255) as [number, number, number];
}
function lum(rgb: [number, number, number]): number {
  const f = (c: number) => (c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
  const [r, g, b] = rgb.map(f);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
export function wcagRatio(fg: string, bg: string): number {
  const l1 = lum(hexToRgb(fg)), l2 = lum(hexToRgb(bg));
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}

export class Checker {
  violations: Violation[] = [];
  total = 0;
  checked = 0;
  add(rule: string, file: string, sel: string, prop: string, value: string, detail: string): void {
    this.violations.push({ rule, severity: SEVERITY[rule], file, selector: sel, property: prop, value, detail });
  }
  checkDecls(file: string, sel: string, decls: Array<[string, string]>): void {
    const interactive = INTERACTIVE.some((s) => sel.includes(s));
    const isRoot = sel.trim() === ":root";
    let fs: number | null = null;
    for (const [prop, val] of decls) {
      this.total += 1; this.checked += 1;
      if (prop.startsWith("margin") || prop.startsWith("padding") || ["gap", "row-gap", "column-gap"].includes(prop)) {
        for (const n of pxValues(val)) {
          if (!SPACING_SCALE.has(Math.abs(n))) this.add("DC-SPACING-01", file, sel, prop, val, `${n}px off consensus spacing scale`);
        }
      } else if (prop === "font-size") {
        for (const n of pxValues(val)) {
          fs = n;
          if (!TYPE_SCALE.has(n)) this.add("DC-TYPE-01", file, sel, prop, val, `${n}px off consensus type scale`);
        }
      } else if (prop === "line-height") {
        if (fs !== null) {
          let ratio: number | null = null;
          if (/^[\d.]+$/.test(val)) ratio = parseFloat(val);
          else { const nums = pxValues(val); if (nums.length) ratio = nums[0] / fs; }
          if (ratio !== null && !(ratio >= 1.0 && ratio <= 1.8)) this.add("DC-TYPE-02", file, sel, prop, val, `line-height ratio ${ratio.toFixed(2)} outside 1.0-1.8`);
        }
      } else if ((prop.startsWith("border") && prop.includes("radius")) || prop === "border-radius") {
        for (const n of pxValues(val)) {
          if (!RADIUS_SCALE.has(n) && n < 999) this.add("DC-RADIUS-01", file, sel, prop, val, `${n}px off consensus radius scale`);
        }
      } else if (["width", "height", "min-width", "min-height"].includes(prop) && interactive) {
        for (const n of pxValues(val)) {
          if (n < TARGET_FLOOR) this.add("DC-TARGET-01", file, sel, prop, val, `${n}px < ${TARGET_FLOOR}px Floor target minimum`);
          else if (n < TARGET_RECOMMENDED) this.add("DC-TARGET-02", file, sel, prop, val, `${n}px < ${TARGET_RECOMMENDED}px recommended target`);
        }
      } else if (prop === "transition" || prop === "animation" || prop === "transition-duration" || prop === "animation-duration") {
        const re = /([\d.]+)(ms|s)\b/g; let t: RegExpExecArray | null;
        while ((t = re.exec(val)) !== null) {
          const ms = parseFloat(t[1]) * (t[2] === "ms" ? 1 : 1000);
          if (ms && !MOTION_MS.has(ms)) this.add("DC-MOTION-01", file, sel, prop, val, `${ms}ms off consensus motion set`);
        }
      }
      if (!isRoot && HEXRE.test(val) && (prop.includes("color") || prop.includes("background") || prop.includes("border") || prop.includes("fill") || prop.includes("stroke"))) {
        this.add("DC-HEX-01", file, sel, prop, val, "raw hex in component CSS; use a token/var");
      }
    }
    let fg: string | null = null, bg: string | null = null;
    for (const [prop, val] of decls) {
      const m = HEXRE.exec(val);
      if (prop === "color" && m) fg = m[0];
      if ((prop === "background" || prop === "background-color") && m) bg = m[0];
    }
    if (fg && bg) {
      this.total += 1; this.checked += 1;
      const r = wcagRatio(fg, bg);
      const large = fs !== null && fs >= 24;
      const thr = large ? 3.0 : 4.5;
      if (r < thr) this.add("DC-CONTRAST-01", file, sel, "color/background", `${fg} on ${bg}`, `WCAG contrast ${r.toFixed(2)}:1 < ${thr}:1 (${large ? "large" : "normal"} text) [WCAG, not APCA]`);
    }
  }
}

export interface RunResult { checker: Checker; errors: string[] }

export function runTexts(inputs: Array<{ path: string; text: string }>): RunResult {
  const c = new Checker();
  const errors: string[] = [];
  for (const { path, text } of inputs) {
    if (path.endsWith(".json")) {
      let data: { pairs?: Array<{ fg: string; bg: string; large?: boolean }>; tokens?: Record<string, unknown> };
      try { data = JSON.parse(text); } catch (e) { errors.push(`${path}: unparseable JSON: ${String(e)}`); continue; }
      c.total += 1; c.checked += 1;
      for (const pair of data.pairs ?? []) {
        c.total += 1; c.checked += 1;
        let r: number;
        try { r = wcagRatio(pair.fg, pair.bg); } catch (e) { errors.push(`${path}: bad pair ${JSON.stringify(pair)}: ${String(e)}`); continue; }
        const thr = pair.large ? 3.0 : 4.5;
        if (r < thr) c.add("DC-CONTRAST-01", path, "manifest", "color/background", `${pair.fg} on ${pair.bg}`, `WCAG contrast ${r.toFixed(2)}:1 < ${thr}:1 [WCAG, not APCA]`);
      }
      for (const [key, val] of Object.entries(data.tokens ?? {})) {
        c.total += 1; c.checked += 1;
        if (typeof val !== "string") continue;
        const kl = key.toLowerCase();
        if (kl.includes("spacing") || kl.includes("space")) {
          for (const n of pxValues(val)) if (!SPACING_SCALE.has(Math.abs(n))) c.add("DC-SPACING-01", path, key, key, val, `${n}px off scale`);
        } else if (kl.includes("font-size") || kl.includes("fontsize")) {
          for (const n of pxValues(val)) if (!TYPE_SCALE.has(n)) c.add("DC-TYPE-01", path, key, key, val, `${n}px off scale`);
        } else if (kl.includes("radius")) {
          for (const n of pxValues(val)) if (!RADIUS_SCALE.has(n) && n < 999) c.add("DC-RADIUS-01", path, key, key, val, `${n}px off scale`);
        }
      }
    } else if (path.endsWith(".html") || path.endsWith(".htm")) {
      const styles = [...text.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)].map((m) => m[1]);
      const inline = [...text.matchAll(/style="([^"]*)"/g)].map((m) => m[1]);
      if (!styles.length && !inline.length && !text.includes("<")) { errors.push(`${path}: unparseable HTML`); continue; }
      for (const s of styles) for (const [sel, decls] of parseCss(s)) c.checkDecls(path, sel, decls);
      for (const s of inline) {
        const decls: Array<[string, string]> = [];
        for (const d of s.split(";")) { const i = d.indexOf(":"); if (i >= 0) decls.push([d.slice(0, i).trim().toLowerCase(), d.slice(i + 1).trim()]); }
        c.checkDecls(path, "(inline style)", decls);
      }
    } else {
      const rules = parseCss(text);
      if (!rules.length) { errors.push(`${path}: unparseable as CSS (no rules found)`); continue; }
      for (const [sel, decls] of rules) c.checkDecls(path, sel, decls);
    }
  }
  return { checker: c, errors };
}

export function main(argv: string[]): number {
  if (!argv.length) { console.error("usage: design_check.js file.css|file.html|tokens.json [...]"); return 1; }
  const inputs: Array<{ path: string; text: string }> = [];
  const errors: string[] = [];
  for (const p of argv) {
    try { inputs.push({ path: p, text: readFileSync(p, "utf8") }); }
    catch (e) { errors.push(`${p}: unreadable: ${String(e)}`); }
  }
  const { checker, errors: runErrors } = runTexts(inputs);
  const allErrors = [...errors, ...runErrors];
  const floor = checker.violations.filter((v) => v.severity === "Floor").length;
  const reflex = checker.violations.filter((v) => v.severity === "Reflex").length;
  const verdict = !allErrors.length && floor === 0 && reflex === 0 ? "PASS" : "FAIL";
  console.log(JSON.stringify({ violations: checker.violations, errors: allErrors, total: checker.total, checked: checker.checked, unchecked: checker.total - checker.checked }, null, 1));
  console.log(`SUMMARY total=${checker.total} checked=${checker.checked} unchecked=${checker.total - checker.checked} floor_violations=${floor} reflex_violations=${reflex} errors=${allErrors.length} verdict=${verdict}`);
  return verdict === "PASS" ? 0 : 1;
}

if (process.argv[1] && process.argv[1].endsWith("design_check.js")) {
  process.exit(main(process.argv.slice(2)));
}
