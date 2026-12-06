#!/usr/bin/env python3
"""Round 50: decisive test of the sa=8 hypothesis for '2.x.1'.
If sa=160 caused the intermediate dy0, then ALL sa=8 paras (incl. the body
paras following each 2.x.1, which also carry sa=160) should show it.
Group ALL POM rows by sa and bold: does sa=8 appear outside 2.x.1, and
what is their dy0?"""
import json
from collections import defaultdict
POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
def dy0(r): return (r.get('dys') or [0.0])[0]
g = defaultdict(list)
for r in POM:
    g[(r.get('sa'), bool(r.get('bold_ex')))].append(r)
for k in sorted(g, key=lambda x: (x[0] is None, x[0], x[1])):
    v = g[k]
    ds = sorted(dy0(r) for r in v)
    print(f"sa={k[0]} bold={k[1]}: n={len(v)} dy0 median={ds[len(ds)//2]:+.3f} range {ds[0]:+.3f}..{ds[-1]:+.3f}")
print()
print('=== all sa=8.0 rows (non-2.x.1) ===')
import re
for r in POM:
    if r.get('sa') == 8.0 and not r.get('bold_ex'):
        print(f"  p{r['page']} blk{r['block']} dy0={dy0(r):+.3f} dec={r.get('dec')} text={(r.get('text') or '')[:55]!r}")
print()
print('=== sa distribution overall ===')
from collections import Counter
print(Counter(r.get('sa') for r in POM))
