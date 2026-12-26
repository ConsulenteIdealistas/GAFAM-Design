#!/usr/bin/env python3
"""Self-test / negative controls for design_check.py.
Asserts: good fixtures PASS (exit 0); bad fixture FAILs (exit 1) with every
planted violation detected; unparseable input FAILs (fail-closed);
expired waiver does not waive; Floor cannot be waived.
Prints total/checked/unchecked."""
import json, subprocess, sys, os, tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
DC=os.path.join(HERE,"design_check.py")
PLANTED={  # rule -> description of planted violation in bad.css
 "DC-SPACING-01":"off-scale spacing 13px",
 "DC-TYPE-01":"off-scale font-size 21px",
 "DC-CONTRAST-01":"low contrast #777777 on #888888",
 "DC-TARGET-01":"too-small touch target 20px",
 "DC-RADIUS-01":"off-scale radius 15px",
 "DC-HEX-01":"raw hex in component colour",
}
def run(*args):
    p=subprocess.run([sys.executable,DC,*args],capture_output=True,text=True)
    out=p.stdout
    js=json.loads(out[:out.index("\nSUMMARY")])
    summary=out[out.index("SUMMARY"):].strip()
    return p.returncode, js, summary
def main():
    total=0; checked=0; failures=[]
    def expect(name, cond, detail=""):
        nonlocal total, checked
        total+=1
        if cond: checked+=1; print(f"  ok: {name}")
        else: failures.append(name); print(f"  FAIL: {name} {detail}")
    rc,good,gsum=run(os.path.join(HERE,"fixtures/good.css"), os.path.join(HERE,"fixtures/good_tokens.json"))
    print("good:",gsum)
    expect("good fixtures PASS (exit 0)", rc==0, f"rc={rc} violations={good['violations']}")
    expect("good unchecked == 0", good["unchecked"]==0)
    rc,bad,bsum=run(os.path.join(HERE,"fixtures/bad.css"))
    print("bad:",bsum)
    expect("bad fixture FAIL (exit 1)", rc==1)
    expect("bad unchecked == 0", bad["unchecked"]==0)
    found={v["rule"] for v in bad["violations"]}
    for rule,desc in PLANTED.items():
        expect(f"planted detected: {rule} ({desc})", rule in found)
    print(f"planted total={len(PLANTED)} detected={len(set(PLANTED) & found)} missed={sorted(set(PLANTED)-found)}")
    # fail-closed: garbage input
    with tempfile.NamedTemporaryFile("w",suffix=".css",delete=False,dir=HERE) as f:
        f.write("this is not css at all {{{"); garbage=f.name
    rc,g,_=run(garbage); os.unlink(garbage)
    expect("unparseable input FAIL (exit 1)", rc==1)
    # waiver: valid Reflex waiver waives DC-HEX-01 only; Floor stays
    wv={"waivers":[{"rule":"DC-HEX-01","reason":"self-test","expires":"2999-01-01"},
                   {"rule":"DC-SPACING-01","reason":"self-test floor attempt","expires":"2999-01-01"}]}
    wp=os.path.join(HERE,"fixtures/_test_waivers.json")
    with open(wp,"w") as f: json.dump(wv,f)
    rc,w,_=run("--waivers",wp,os.path.join(HERE,"fixtures/bad.css")); os.unlink(wp)
    rules={v["rule"] for v in w["violations"]}
    expect("valid Reflex waiver waives DC-HEX-01", "DC-HEX-01" not in rules and len(w["waived"])>=1)
    expect("Floor DC-SPACING-01 cannot be waived", "DC-SPACING-01" in rules)
    # expired waiver
    wv["waivers"]=[{"rule":"DC-HEX-01","reason":"self-test","expires":"2000-01-01"}]
    wp=os.path.join(HERE,"fixtures/_test_waivers.json")
    with open(wp,"w") as f: json.dump(wv,f)
    rc,w,_=run("--waivers",wp,os.path.join(HERE,"fixtures/bad.css")); os.unlink(wp)
    rules={v["rule"] for v in w["violations"]}
    expect("expired waiver does NOT waive DC-HEX-01", "DC-HEX-01" in rules)
    print(f"SELF-TEST total={total} checked={checked} unchecked={total-checked} "
          f"verdict={'PASS' if not failures else 'FAIL: '+', '.join(failures)}")
    return 0 if not failures else 1
if __name__=="__main__": sys.exit(main())
