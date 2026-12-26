/**
 * Self-test / negative controls for the TS verifier. Mirrors
 * canon/run_tests.py: good fixtures PASS (exit 0); bad fixture FAILs
 * (exit 1) with every planted violation detected; unparseable input
 * FAILs (fail-closed). Prints total/checked/unchecked.
 */
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..");
const DC = join(ROOT, "dist", "design_check.js");
const PLANTED = {
  "DC-SPACING-01": "off-scale spacing 13px",
  "DC-TYPE-01": "off-scale font-size 21px",
  "DC-CONTRAST-01": "low contrast #777777 on #888888",
  "DC-TARGET-01": "too-small touch target 20px",
  "DC-RADIUS-01": "off-scale radius 15px",
  "DC-HEX-01": "raw hex in component colour",
};

function run(...args) {
  const p = spawnSync(process.execPath, [DC, ...args], { encoding: "utf8" });
  const out = p.stdout || "";
  const js = JSON.parse(out.slice(0, out.indexOf("\nSUMMARY")));
  const summary = out.slice(out.indexOf("SUMMARY")).trim();
  return { rc: p.status, js, summary };
}

let total = 0, checked = 0;
const failures = [];
function expect(name, cond, detail = "") {
  total += 1;
  if (cond) { checked += 1; console.log(`  ok: ${name}`); }
  else { failures.push(name); console.log(`  FAIL: ${name} ${detail}`); }
}

let r = run(join(ROOT, "fixtures", "good.css"), join(ROOT, "fixtures", "good_tokens.json"));
console.log("good:", r.summary);
expect("good fixtures PASS (exit 0)", r.rc === 0, `rc=${r.rc} violations=${JSON.stringify(r.js.violations)}`);
expect("good unchecked == 0", r.js.unchecked === 0);

r = run(join(ROOT, "fixtures", "bad.css"));
console.log("bad:", r.summary);
expect("bad fixture FAIL (exit 1)", r.rc === 1);
expect("bad unchecked == 0", r.js.unchecked === 0);
const found = new Set(r.js.violations.map((v) => v.rule));
for (const [rule, desc] of Object.entries(PLANTED)) {
  expect(`planted detected: ${rule} (${desc})`, found.has(rule));
}
const missed = Object.keys(PLANTED).filter((k) => !found.has(k));
console.log(`planted total=${Object.keys(PLANTED).length} detected=${Object.keys(PLANTED).length - missed.length} missed=${JSON.stringify(missed)}`);

r = run(join(ROOT, "fixtures", "does-not-exist.css"));
expect("unparseable/missing input FAIL (exit 1)", r.rc === 1, `rc=${r.rc}`);

console.log(`SELF-TEST total=${total} checked=${checked} unchecked=${total - checked} verdict=${failures.length ? "FAIL" : "PASS"}`);
process.exit(failures.length ? 1 : 0);
