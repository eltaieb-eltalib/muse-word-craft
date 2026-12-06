#!/usr/bin/env python3
"""Round 49 step 2j: combined LTR first-baseline rule + validation.
Rule (LTR-base first lines only; Word_first_pred = nearest phased-grid
point to v_ex - offset):
  offset = 0                                  if in_table (cell: full asc)
         = (1912-1854)/2048*size = 0.40@14    if first char is U+25CB/U+2610 (Arial-asc fallback line)
         = gap/2 - typoDiff*size/2048         if bold (corrected incl. style-bold)
         = gap/2                             otherwise (regular body)
  gap/2 = 87/2048*size/2; typoDiff = 33 units (TNR typo asc reg-bold).
Tests: Tm-exact per variant; confusion vs r61 baseline (4/313).
Validation on SM/doc2: count LTR-base first lines; the rule is LTR-gated
so RTL anchors must not move — verify by predicting steps for SM/doc2
first lines with the rule applied ONLY to LTR-base lines and comparing
against dec (must change 0 RTL rows; report what it does to LTR rows).
"""
import json, math, statistics
from collections import Counter, defaultdict

POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
SM = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))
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

for r in POM:
    r['_bold_corr'] = bool(r.get('bold_ex')) or r.get('pstyle') == 'Heading1'
    m = MATCH.get(f"{r['page']}:{r['block']}", {})
    r['_intab'] = bool(m.get('in_table'))
    r['_opt'] = (r.get('text', '')[:1] in ('○', '☐'))

def offset(r, use_table=True, use_opt=True):
    if use_table and r['_intab']:
        return 0.0
    if use_opt and r['_opt']:
        return (1912 - 1854) / UPM * size_of(r)
    if r['_bold_corr']:
        return gap2(size_of(r)) - TYPO_DIFF / UPM * size_of(r)
    return gap2(size_of(r))

def rate(fn, label, rows=POM):
    ok = sum(1 for r in rows if abs(nearest_grid(fn(r)) - (r['v_ex'] - dy0(r))) <= 0.005)
    print(f'  {label}: {ok}/{len(rows)} ({100.0*ok/len(rows):.1f}%)')
    return ok

print('=== combined rule Tm-exact (POM 313) ===')
rate(lambda r: r['v_ex'], 'r61 baseline (grid snap only)')
rate(lambda r: r['v_ex'] - gap2(size_of(r)), 'gap/2 all')
rate(lambda r: r['v_ex'] - offset(r, False, False), 'gap/2 - typoDiff(bold-corr)')
rate(lambda r: r['v_ex'] - offset(r, False, True), '+ Arial-option branch')
rate(lambda r: r['v_ex'] - offset(r, True, True), '+ in-table->0 branch (FULL RULE)')
# confusion: FULL RULE errors by group
print('=== FULL RULE errors by group ===')
errs = defaultdict(lambda: [0, 0])
for r in POM:
    ok = abs(nearest_grid(r['v_ex'] - offset(r, True, True)) - (r['v_ex'] - dy0(r))) <= 0.005
    if r['_opt']:
        g = 'option'
    elif r['_intab']:
        g = 'TOC table'
    elif r.get('bold_ex') and r.get('sa') == 8.0:
        g = '2.x.1'
    elif r['_bold_corr']:
        g = 'bold other'
    else:
        g = 'regular body'
    errs[g][0] += 1
    errs[g][1] += 0 if ok else 1
for g in sorted(errs):
    n, e = errs[g]
    print(f'  {g:>13}: n={n:3d} errors={e:3d} ({100.0*(n-e)/n:.1f}% exact)')
# error magnitudes for full rule
em = sorted(abs(nearest_grid(r['v_ex'] - offset(r, True, True)) - (r['v_ex'] - dy0(r))) for r in POM)
miss = [e for e in em if e > 0.005]
print(f'  full-rule misses: {len(miss)}; ==0.12: {sum(1 for e in miss if abs(e-0.12)<0.01)}; '
      f'==0.24: {sum(1 for e in miss if abs(e-0.24)<0.01)}; other: {sum(1 for e in miss if abs(e-0.12)>=0.01 and abs(e-0.24)>=0.01)}')

print('\n=== validation on SM/doc2: LTR-base first lines ===')
for name, EX in [('SM', SM), ('doc2', D2)]:
    # LTR-base proxy: first_class latin/digit/other AND text starts with Latin char
    ltr = []
    for r in EX:
        t = (r.get('text') or '').strip()
        fc = r.get('first_class')
        if fc in ('latin', 'digit') and t and t[0].isascii() and (t[0].isalpha() or t[0].isdigit()):
            ltr.append(r)
    print(f'  {name}: first lines n={len(EX)}; LTR-base candidates n={len(ltr)}')
    for r in ltr[:12]:
        print(f'    p{r["page"]} blk{r["block"]} dec={r["dec"]:+d} vmod_ex={r["vmod_ex"]:.3f} '
              f'bold={r.get("bold_ex")} text={r.get("text","")[:40]!r}')
    # What would the LTR rule do to these? (offset in grid steps, approx:
    # the rule shifts v by -offset then snaps; count rows whose snapped step differs from r61's step)
    # r61 step for SM/doc2 from r61_step
    def r61_step(r):
        if 'shift' in r:
            return round((r['shift'] + r['vmod02']) / 0.12)
        return -1 if r['drop_fires'] else 0
    moved = 0
    for r in ltr:
        # simulate: v' = v_ex - offset; snapped grid step relative to v_ex's grid point
        off = gap2(size_of(r)) - (TYPO_DIFF / UPM * size_of(r) if r.get('bold_ex') else 0.0)
        step = round((nearest_grid(r['v_ex'] - off) - nearest_grid(r['v_ex'])) / GRID)
        if step != 0:
            moved += 1
            print(f'    WOULD MOVE p{r["page"]} blk{r["block"]} by {step:+d} step(s) (dec={r["dec"]:+d}, r61={r61_step(r):+d})')
    print(f'  {name}: LTR rows the rule would move: {moved}/{len(ltr)}; RTL rows moved: 0 (rule is LTR-gated by construction)')
