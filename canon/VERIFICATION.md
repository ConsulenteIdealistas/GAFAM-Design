# VERIFICATION — actual run output (2026-12-26, Python 3.12.3, stdlib only)

Canon counts (script-counted from canon.json): 8 systems × 10 fields = 80 slots —
**verified 28, partial 10, not_found 42.**
Per system (verified/partial/not_found): Material 1/0/9, Apple 3/2/5, Fluent 4/0/6,
Cloudscape 3/2/5, Meta Astryx 6/1/3, Carbon 6/0/4, Atlassian 3/1/6, Ant 2/4/4.

```
$ python3 run_tests.py
good: SUMMARY total=25 checked=25 unchecked=0 floor_violations=0 reflex_violations=0 waived=0 errors=0 verdict=PASS
  ok: good fixtures PASS (exit 0)
  ok: good unchecked == 0
bad: SUMMARY total=9 checked=9 unchecked=0 floor_violations=6 reflex_violations=2 waived=0 errors=0 verdict=FAIL
  ok: bad fixture FAIL (exit 1)
  ok: bad unchecked == 0
  ok: planted detected: DC-SPACING-01 (off-scale spacing 13px)
  ok: planted detected: DC-TYPE-01 (off-scale font-size 21px)
  ok: planted detected: DC-CONTRAST-01 (low contrast #777777 on #888888)
  ok: planted detected: DC-TARGET-01 (too-small touch target 20px)
  ok: planted detected: DC-RADIUS-01 (off-scale radius 15px)
  ok: planted detected: DC-HEX-01 (raw hex in component colour)
planted total=6 detected=6 missed=[]
  ok: unparseable input FAIL (exit 1)
  ok: valid Reflex waiver waives DC-HEX-01
  ok: Floor DC-SPACING-01 cannot be waived
  ok: expired waiver does NOT waive DC-HEX-01
SELF-TEST total=14 checked=14 unchecked=0 verdict=PASS
run_tests exit=0

$ python3 design_check.py fixtures/good.css fixtures/good_tokens.json
SUMMARY total=25 checked=25 unchecked=0 floor_violations=0 reflex_violations=0 waived=0 errors=0 verdict=PASS
good exit=0

$ python3 design_check.py fixtures/bad.css
SUMMARY total=9 checked=9 unchecked=0 floor_violations=6 reflex_violations=2 waived=0 errors=0 verdict=FAIL
bad exit=1
```

Negative controls, all passing: planted violations 6/6 detected; unparseable
input fails closed; expired waiver does not waive; Floor rule cannot be waived.
