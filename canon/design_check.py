#!/usr/bin/env python3
"""Design canon verifier (stdlib only).

Checks CSS / HTML / tokens-JSON against CONSENSUS.md rules.
Fail-closed: unparseable input = FAIL. Exit 0 = PASS, 1 = FAIL.

Rules (see CONSENSUS.md):
  DC-SPACING-01  Floor   spacing values on consensus scale
  DC-TYPE-01     Floor   font-size on consensus scale
  DC-TYPE-02     Reflex  line-height ratio in [1.0, 1.8] when paired in same rule
  DC-RADIUS-01   Floor   border-radius on consensus scale
  DC-CONTRAST-01 Floor   WCAG contrast >=4.5 text / >=3.0 large (labelled WCAG, not APCA)
  DC-TARGET-01   Floor   interactive width/height (declared) >= 28px
  DC-TARGET-02   Reflex  interactive width/height (declared) >= 44px recommended
  DC-HEX-01      Reflex  raw hex colour outside :root token definitions
  DC-MOTION-01   Reflex  transition/animation duration on consensus motion set
Waivers: JSON {"waivers":[{"rule":..., "selector":...(optional),
  "property":...(optional), "value":...(optional), "reason":..., "expires":"YYYY-MM-DD"}]}
  Reflex only. Floor cannot be waived. Expired waiver = violation stands.
"""
import json, math, re, sys
from datetime import date

SPACING_SCALE = {0,2,4,6,8,12,16,20,24,32,40,48,64,80,96}
TYPE_SCALE = {10,11,12,13,14,15,16,17,18,20,22,24,28,32,36,40,42,48,54,60,68}
RADIUS_SCALE = {0,2,4,6,8,12,16,20,28,32}
MOTION_MS = {70,110,115,130,150,165,175,200,230,240,250,300,310,400,410,550,700}
TARGET_FLOOR = 28
TARGET_RECOMMENDED = 44
INTERACTIVE = ("button","a","input","select","textarea","[role=button]","[role=link]",".btn")

SEVERITY = {
 "DC-SPACING-01":"Floor","DC-TYPE-01":"Floor","DC-TYPE-02":"Reflex",
 "DC-RADIUS-01":"Floor","DC-CONTRAST-01":"Floor","DC-TARGET-01":"Floor",
 "DC-TARGET-02":"Reflex","DC-HEX-01":"Reflex","DC-MOTION-01":"Reflex"}

def px_values(value):
    """Return list of numeric px-equivalents (px, rem/em at 16px root). Non-length tokens ignored."""
    out=[]
    for tok in re.findall(r'(-?\d+(?:\.\d+)?)(px|rem|em|dp|pt)?', value):
        num=float(tok[0]); unit=tok[1]
        if unit in ("rem","em"): num*=16
        elif unit=="pt": num*=96/72
        out.append(num)
    return out

def parse_css(text):
    text=re.sub(r'/\*.*?\*/','',text,flags=re.S)
    rules=[]
    for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', text):
        sel=m.group(1).strip()
        decls=[]
        for d in m.group(2).split(';'):
            if ':' in d:
                p,v=d.split(':',1); decls.append((p.strip().lower(), v.strip().strip()))
        rules.append((sel,decls))
    return rules

def hex_to_rgb(h):
    h=h.lstrip('#')
    if len(h)==3: h=''.join(c*2 for c in h)
    if len(h)==8: h=h[:6]
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))

def lum(rgb):
    def f(c): return c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    r,g,b=[f(c) for c in rgb]; return 0.2126*r+0.7152*g+0.0722*b

def wcag_ratio(fg,bg):
    l1,l2=lum(hex_to_rgb(fg)),lum(hex_to_rgb(bg))
    hi,lo=max(l1,l2),min(l1,l2); return (hi+0.05)/(lo+0.05)

HEXRE=re.compile(r'#[0-9a-fA-F]{3,8}\b')

class Checker:
    def __init__(self, waivers=None):
        self.violations=[]; self.total=0; self.checked=0; self.waived=[]
        self.waivers=waivers or []
    def add(self, rule, file, sel, prop, value, detail):
        v={"rule":rule,"severity":SEVERITY[rule],"file":file,"selector":sel,
           "property":prop,"value":value,"detail":detail}
        if SEVERITY[rule]=="Reflex" and self._waive(v): self.waived.append(v)
        else: self.violations.append(v)
    def _waive(self, v):
        today=date.today().isoformat()
        for w in self.waivers:
            if w.get("rule")!=v["rule"]: continue
            if w.get("selector") and w["selector"]!=v["selector"]: continue
            if w.get("property") and w["property"]!=v["property"]: continue
            if w.get("value") and str(w["value"])!=str(v["value"]): continue
            if not w.get("reason"): continue
            exp=w.get("expires","")
            if exp and exp>=today: return True
            v["detail"]+=f" [waiver EXPIRED {exp}]"
            return False
        return False
    def check_decls(self, file, sel, decls):
        d=dict(decls)
        interactive=any(s in sel for s in INTERACTIVE)
        is_root = sel.strip()==":root"
        fs=None
        for prop,val in decls:
            self.total+=1; self.checked+=1  # every parsed declaration is classified below or as no-rule-applies
            if prop.startswith(("margin","padding")) or prop in ("gap","row-gap","column-gap"):
                for n in px_values(val):
                    if abs(n) not in SPACING_SCALE:
                        self.add("DC-SPACING-01",file,sel,prop,val,f"{n:g}px off consensus spacing scale")
            elif prop=="font-size":
                for n in px_values(val):
                    fs=n
                    if n not in TYPE_SCALE:
                        self.add("DC-TYPE-01",file,sel,prop,val,f"{n:g}px off consensus type scale")
            elif prop=="line-height":
                if fs:
                    nums=px_values(val)
                    ratio=None
                    if re.fullmatch(r'[\d.]+', val): ratio=float(val)
                    elif nums: ratio=nums[0]/fs
                    if ratio is not None and not (1.0<=ratio<=1.8):
                        self.add("DC-TYPE-02",file,sel,prop,val,f"line-height ratio {ratio:.2f} outside 1.0-1.8")
            elif prop.startswith("border") and "radius" in prop or prop=="border-radius":
                for n in px_values(val):
                    if n not in RADIUS_SCALE and n<999:
                        self.add("DC-RADIUS-01",file,sel,prop,val,f"{n:g}px off consensus radius scale")
            elif prop in ("width","height","min-width","min-height") and interactive:
                for n in px_values(val):
                    if n<TARGET_FLOOR:
                        self.add("DC-TARGET-01",file,sel,prop,val,f"{n:g}px < {TARGET_FLOOR}px Floor target minimum")
                    elif n<TARGET_RECOMMENDED:
                        self.add("DC-TARGET-02",file,sel,prop,val,f"{n:g}px < {TARGET_RECOMMENDED}px recommended target")
            elif prop in ("transition-duration","animation-duration"):
                for tok in re.findall(r'([\d.]+)(ms|s)\b', val):
                    ms=float(tok[0])*(1 if tok[1]=="ms" else 1000)
                    if ms and ms not in MOTION_MS:
                        self.add("DC-MOTION-01",file,sel,prop,val,f"{ms:g}ms off consensus motion set")
            elif prop=="transition" or prop=="animation":
                for tok in re.findall(r'([\d.]+)(ms|s)\b', val):
                    ms=float(tok[0])*(1 if tok[1]=="ms" else 1000)
                    if ms and ms not in MOTION_MS:
                        self.add("DC-MOTION-01",file,sel,prop,val,f"{ms:g}ms off consensus motion set")
            # raw hex anywhere except :root definitions
            if not is_root and HEXRE.search(val) and ("color" in prop or "background" in prop or "border" in prop or "fill" in prop or "stroke" in prop):
                self.add("DC-HEX-01",file,sel,prop,val,"raw hex in component CSS; use a token/var")
        # contrast: color + background in same rule
        fg=None; bg=None
        for prop,val in decls:
            m=HEXRE.search(val)
            if prop=="color" and m: fg=m.group(0)
            if prop in ("background","background-color") and m: bg=m.group(0)
        if fg and bg:
            self.total+=1; self.checked+=1
            r=wcag_ratio(fg,bg); large = fs is not None and fs>=24
            thr=3.0 if large else 4.5
            if r<thr:
                self.add("DC-CONTRAST-01",file,sel,"color/background",f"{fg} on {bg}",
                         f"WCAG contrast {r:.2f}:1 < {thr}:1 ({'large' if large else 'normal'} text) [WCAG, not APCA]")

def load_waivers(path):
    if not path: return []
    with open(path) as f: data=json.load(f)
    return data.get("waivers",[])

def run(paths, waivers=None):
    c=Checker(waivers)
    errors=[]
    for path in paths:
        try: text=open(path).read()
        except OSError as e: errors.append(f"{path}: unreadable: {e}"); continue
        if path.endswith(".json"):
            try: data=json.loads(text)
            except json.JSONDecodeError as e: errors.append(f"{path}: unparseable JSON: {e}"); continue
            c.total+=1; c.checked+=1
            for pair in data.get("pairs",[]):
                c.total+=1; c.checked+=1
                try:
                    r=wcag_ratio(pair["fg"],pair["bg"])
                except Exception as e: errors.append(f"{path}: bad pair {pair}: {e}"); continue
                thr=3.0 if pair.get("large") else 4.5
                if r<thr:
                    c.add("DC-CONTRAST-01",path,"manifest","color/background",
                          f'{pair["fg"]} on {pair["bg"]}', f"WCAG contrast {r:.2f}:1 < {thr}:1 [WCAG, not APCA]")
            for key,val in data.get("tokens",{}).items():
                c.total+=1; c.checked+=1
                if not isinstance(val,str): continue
                kl=key.lower()
                if "spacing" in kl or "space" in kl:
                    for n in px_values(val):
                        if abs(n) not in SPACING_SCALE: c.add("DC-SPACING-01",path,key,key,val,f"{n:g}px off scale")
                elif "font-size" in kl or "fontsize" in kl:
                    for n in px_values(val):
                        if n not in TYPE_SCALE: c.add("DC-TYPE-01",path,key,key,val,f"{n:g}px off scale")
                elif "radius" in kl:
                    for n in px_values(val):
                        if n not in RADIUS_SCALE and n<999: c.add("DC-RADIUS-01",path,key,key,val,f"{n:g}px off scale")
        elif path.endswith((".html",".htm")):
            styles=re.findall(r'<style[^>]*>(.*?)</style>', text, flags=re.S)
            inline=re.findall(r'style="([^"]*)"', text)
            if not styles and not inline and "<" not in text:
                errors.append(f"{path}: unparseable HTML"); continue
            for s in styles:
                for sel,decls in parse_css(s): c.check_decls(path,sel,decls)
            for s in inline:
                decls=[(p.strip().lower(),v.strip()) for p,v in
                       (d.split(':',1) for d in s.split(';') if ':' in d)]
                c.check_decls(path,"(inline style)",decls)
        else:  # CSS and anything else: must parse as CSS with at least one rule, else fail-closed
            rules=parse_css(text)
            if not rules:
                errors.append(f"{path}: unparseable as CSS (no rules found)"); continue
            for sel,decls in rules: c.check_decls(path,sel,decls)
    return c, errors

def main(argv):
    waivers_path=None; paths=[]
    i=0
    while i<len(argv):
        if argv[i]=="--waivers": waivers_path=argv[i+1]; i+=2
        else: paths.append(argv[i]); i+=1
    if not paths:
        print("usage: design_check.py [--waivers waivers.json] file.css|file.html|tokens.json [...]"); return 1
    try: waivers=load_waivers(waivers_path)
    except Exception as e:
        print(f"FAIL: waivers file unparseable: {e}"); return 1
    c,errors=run(paths,waivers)
    floor=[v for v in c.violations if v["severity"]=="Floor"]
    reflex=[v for v in c.violations if v["severity"]=="Reflex"]
    passed = not errors and not floor and not reflex
    result={"verdict":"PASS" if passed else "FAIL",
            "total":c.total,"checked":c.checked,"unchecked":c.total-c.checked,
            "errors":errors,"violations":c.violations,"waived":c.waived,
            "counts":{"floor":len(floor),"reflex":len(reflex),"waived":len(c.waived)}}
    print(json.dumps(result,indent=2,ensure_ascii=False))
    print(f"SUMMARY total={c.total} checked={c.checked} unchecked={c.total-c.checked} "
          f"floor_violations={len(floor)} reflex_violations={len(reflex)} waived={len(c.waived)} "
          f"errors={len(errors)} verdict={'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1

if __name__=="__main__":
    sys.exit(main(sys.argv[1:]))
