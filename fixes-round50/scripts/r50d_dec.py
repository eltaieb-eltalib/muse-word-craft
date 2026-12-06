#!/usr/bin/env python3
"""Round 50: for the 7 '2.x.1' rows and the 64 option rows, what is the
ENGINE-RELEVANT error (dec = Word_first - WC_rendered_first, in 0.12 steps)?
If dec==0 the WC render is already exact and the 1883/1852 clusters are
artefacts of WC's natural v_ex, not Word mechanisms needing a fix."""
import json
POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
def dy0(r): return (r.get('dys') or [0.0])[0]
print('keys of a feature row:', sorted(POM[0].keys()))
print()
print('=== 2.x.1 rows: dec / shift / v_ex / dy0 ===')
for r in [x for x in POM if x.get('bold_ex') and x.get('sa') == 8.0]:
    print(f"  p{r['page']} blk{r['block']} dec={r.get('dec')} shift={r.get('shift')} v_ex={r.get('v_ex'):.3f} "
          f"dy0={dy0(r):+.3f} phi={r.get('phi_ex')} vmod={r.get('vmod_ex'):.3f} text={(r.get('text') or '')[:35]!r}")
print()
print('=== option rows: dec distribution ===')
from collections import Counter
opt = [r for r in POM if r.get('sa') == 2.0 and not r.get('bold_ex')]
print('  dec:', dict(Counter(r.get('dec') for r in opt)))
print('  shift values:', dict(Counter(round(r.get('shift'),3) if r.get('shift') is not None else None for r in opt)))
print('  dy0 range:', min(dy0(r) for r in opt), max(dy0(r) for r in opt))
print()
print('=== all POM rows: dec distribution (baseline) ===')
print('  dec:', dict(Counter(r.get('dec') for r in POM)))
print()
print('=== bold-other rows dec ===')
bo = [r for r in POM if r.get('bold_ex') and r.get('sa') != 8.0]
print('  dec:', dict(Counter(r.get('dec') for r in bo)))
print('=== regular-body rows dec ===')
rb = [r for r in POM if not r.get('bold_ex') and r.get('sa') != 2.0]
print('  dec:', dict(Counter(r.get('dec') for r in rb)))
