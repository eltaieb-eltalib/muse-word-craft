#!/usr/bin/env python3
"""Round 49 step 2: LTR per-type offset mechanism hunt (POM).
dy0 = Word first baseline - WC first baseline (first line of chunk).
Candidates: pstyle, outline level (from docx), sb/sa (twips), lineRule,
line spacing, first-line indent, jc, keepNext, position (first body para
after a heading vs later), run properties (size, caps, smallCaps, color),
SECTION (front matter vs body vs appendices).
Also: dy0 by section via sectPr mapping in the POM docx; validation of
the best separator on SM/doc2 (must move no RTL anchor).
"""
import json, zipfile, re
from collections import Counter, defaultdict
import statistics

POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
SM = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))

print(f'POM first lines n={len(POM)}; dec dist {dict(sorted(Counter(r["dec"] for r in POM).items()))}')
print('pstyle dist:', dict(Counter(str(r.get("pstyle")) for r in POM)))
print('first_sz dist:', dict(sorted(Counter(r.get("first_sz") for r in POM).items(), key=lambda kv: str(kv[0]))))
print('first_class dist:', dict(Counter(r.get("first_class") for r in POM)))
print('jc dist:', dict(Counter(r.get("jc") for r in POM)))
print('lineRule dist:', dict(Counter(r.get("lineRule") for r in POM)))
print('bold_ex dist:', dict(Counter(r.get("bold_ex") for r in POM)))
print('sa dist (pt):', dict(sorted(Counter(r.get("sa") for r in POM).items(), key=lambda kv: str(kv[0]))))
print('sb dist (pt):', dict(sorted(Counter(r.get("sb") for r in POM).items(), key=lambda kv: str(kv[0]))))
print('keepNext dist:', dict(Counter(r.get("keepNext") for r in POM)))
print('centered dist:', dict(Counter(r.get("centered") for r in POM)))

def med(vals):
    return statistics.median(vals) if vals else float('nan')

def summ(name, keyfn):
    groups = defaultdict(list)
    for r in POM:
        groups[keyfn(r)].append((r.get('dys') or [0.0])[0])
    print(f'--- dy0 by {name} ---')
    for k in sorted(groups, key=str):
        v = groups[k]
        print(f'  {str(k):>28}: n={len(v):3d} median dy0={med(v):+.3f} mean={sum(v)/len(v):+.3f} min={min(v):+.3f} max={max(v):+.3f}')

summ('pstyle', lambda r: r.get('pstyle'))
summ('first_sz', lambda r: r.get('first_sz'))
summ('bold_ex', lambda r: r.get('bold_ex'))
summ('first_class', lambda r: r.get('first_class'))
summ('jc', lambda r: r.get('jc'))
summ('lineRule', lambda r: r.get('lineRule'))
summ('sa', lambda r: r.get('sa'))
summ('sb', lambda r: r.get('sb'))
summ('keepNext', lambda r: r.get('keepNext'))
summ('centered', lambda r: r.get('centered'))
summ('(bold,sa)', lambda r: (r.get('bold_ex'), r.get('sa')))
summ('(pstyle,sa)', lambda r: (r.get('pstyle'), r.get('sa')))
summ('prev_pstyle', lambda r: r.get('prev_pstyle'))
summ('(prev is heading?)', lambda r: str(r.get('prev_pstyle')) in ('Heading1', 'Heading2', 'Heading3'))
summ('page bucket', lambda r: r['page'] // 10 * 10)
summ('is_heading-ish (first_sz>=28 & bold)', lambda r: (r.get('first_sz') or 0) >= 28 and r.get('bold_ex') is True)
