#!/usr/bin/env python3
"""Round 49 step 2f: is the variable BOLD or HEADING?
R48 noted regular '4.x' Heading1 headings have LOW dy0 — if heading-ness
(not boldness) drives the offset, some regular rows must be LOW and some
bold rows HIGH. Cross-tab dy0 by bold x keepNext / single_line / pstyle /
centered / first_sz; list regular-LOW and bold-HIGH rows with their text.
Also: Tm-exact split by group for the gap/2-typo rule (where do the 115
errors live?).
"""
import json, math, statistics
from collections import Counter, defaultdict

POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
MATCH = json.load(open('/home/hatch/workspace/r49-scratch/r49d_match.json'))
GRID = 0.12
GAP, UPM = 87, 2048
TYPO_DIFF = 33

def dy0(r):
    return (r.get('dys') or [0.0])[0]

def size_of(r):
    s = r.get('size_ex')
    if s:
        return float(s)
    fz = r.get('first_sz')
    if fz:
        return float(fz) / 2.0
    return 14.0

for r in POM:
    m = MATCH.get(f"{r['page']}:{r['block']}", {})
    r['_m'] = m

def med(v):
    return statistics.median(v) if v else float('nan')

print('=== dy0 by bold x keepNext / single / pstyle / centered / size ===')
for feat, fn in [('keepNext', lambda r: r.get('keepNext')),
                 ('single_line_para', lambda r: r.get('single_line_para')),
                 ('pstyle', lambda r: r.get('pstyle')),
                 ('centered', lambda r: r.get('centered')),
                 ('first_sz', lambda r: r.get('first_sz')),
                 ('section', lambda r: r['_m'].get('section')),
                 ('in_table', lambda r: r['_m'].get('in_table'))]:
    groups = defaultdict(list)
    for r in POM:
        groups[(r.get('bold_ex'), fn(r))].append(dy0(r))
    print(f'--- bold x {feat} ---')
    for k in sorted(groups, key=str):
        v = groups[k]
        print(f'  bold={k[0]!s:>5} {feat}={str(k[1]):>10}: n={len(v):3d} median dy0={med(v):+.3f} range {min(v):+.3f}..{max(v):+.3f}')

print('\n=== regular rows with LOW dy0 (<0.15) ===')
low_reg = [r for r in POM if not r.get('bold_ex') and dy0(r) < 0.15]
print(f'  n={len(low_reg)}')
for r in low_reg:
    print(f'    p{r["page"]} blk{r["block"]} dy0={dy0(r):+.3f} sz={r.get("first_sz")} sa={r.get("sa")} '
          f'keepNext={r.get("keepNext")} centered={r.get("centered")} pstyle={r.get("pstyle")} '
          f'sect={r["_m"].get("section")} text={r.get("text","")[:55]!r}')

print('\n=== bold rows with HIGH dy0 (>0.15) ===')
high_bold = [r for r in POM if r.get('bold_ex') and dy0(r) > 0.15]
print(f'  n={len(high_bold)}')
for r in high_bold:
    print(f'    p{r["page"]} blk{r["block"]} dy0={dy0(r):+.3f} sz={r.get("first_sz")} sa={r.get("sa")} '
          f'keepNext={r.get("keepNext")} centered={r.get("centered")} pstyle={r.get("pstyle")} '
          f'sect={r["_m"].get("section")} text={r.get("text","")[:55]!r}')

print('\n=== Tm-exact split for gap/2-typo rule ===')
def grid_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0

def nearest_grid(v):
    phi = grid_phase(v)
    return math.floor((v - phi) / GRID + 0.5) * GRID + phi

def gap2(sz):
    return GAP / UPM * sz / 2.0

def pred(r):
    g = gap2(size_of(r))
    if r.get('bold_ex'):
        g -= TYPO_DIFF / UPM * size_of(r)
    return nearest_grid(r['v_ex'] - g)

def wf(r):
    return r['v_ex'] - dy0(r)

groups = defaultdict(lambda: [0, 0])
for r in POM:
    ok = abs(pred(r) - wf(r)) <= 0.005
    for key in [('bold' if r.get('bold_ex') else 'regular'),
                ('sa=2' if r.get('sa') == 2.0 else 'sa!=2'),
                ('table' if r['_m'].get('in_table') else 'body'),
                ('centered' if r.get('centered') else 'not-centered'),
                (f"sect{r['_m'].get('section')}")]:
        groups[key][0] += 1
        groups[key][1] += 1 if ok else 0
for k in sorted(groups):
    n, ok = groups[k]
    print(f'  {k:>12}: {ok}/{n} ({100.0*ok/n:.1f}%)')
# error magnitude distribution for the misses
errs = sorted(abs(pred(r) - wf(r)) for r in POM if abs(pred(r) - wf(r)) > 0.005)
print(f'  misses n={len(errs)}; |err| dist: min {errs[0]:.3f} median {errs[len(errs)//2]:.3f} max {errs[-1]:.3f}; '
      f'==0.12: {sum(1 for e in errs if abs(e-0.12)<0.01)}; ==0.06: {sum(1 for e in errs if abs(e-0.06)<0.01)}; '
      f'other: {sum(1 for e in errs if abs(e-0.12)>=0.01 and abs(e-0.06)>=0.01)}')
