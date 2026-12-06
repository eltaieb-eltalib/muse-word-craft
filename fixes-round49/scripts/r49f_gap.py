#!/usr/bin/env python3
"""Round 49 step 2d: test the lineGap/2 hypothesis quantitatively.
  TNR hhea lineGap = 87 units (upm 2048) for ALL FOUR faces (bold==regular),
  so gap/2 = 0.297 pt @14pt, 0.255 @12pt, 0.340 @16pt, 0.234 @11pt, 0.213 @10pt.
  (Note: r49e printed the FULL gap under a 'gap/2' label; corrected here.)
  Tests:
  1. dy0 vs gap/2(size) residual by bold / table / indent / centered.
  2. Tm-exact rate of: v - gap/2 -> nearest phased-grid point (vs r61 4/313,
     grid alone 84/313, (bold,sa) fit ~80%).
  3. Same with gap/2 applied to regular only (bold -> 0).
  4. In-table rows: which vAlign? Questionnaire rows: numPr?
"""
import json, math, zipfile, re, statistics
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET

POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
MATCH = json.load(open('/home/hatch/workspace/r49-scratch/r49d_match.json'))
for r in POM:
    m = MATCH.get(f"{r['page']}:{r['block']}")
    if m:
        r['in_table_docx'] = m['in_table']
        r['vAlign_docx'] = m['vAlign']
        r['numPr_docx'] = m['numPr']
        r['section_docx'] = m['section']
        r['ind_left_docx'] = m['ind_left']
    else:
        r['in_table_docx'] = None
GRID = 0.12
GAP_UNITS, UPM = 87, 2048

def dy0(r):
    return (r.get('dys') or [0.0])[0]

def size_of(r):
    # size_ex is half-points? check: sample had size_ex 12.0 for a 12pt line
    # and first_sz 24 for 12pt (half-points). size_ex looks like points.
    s = r.get('size_ex')
    if s:
        return float(s)
    fz = r.get('first_sz')
    if fz:
        return float(fz) / 2.0
    return 14.0  # POM body default

print('size_ex dist:', dict(sorted(Counter(r.get('size_ex') for r in POM).items(), key=lambda kv: str(kv[0]))))

def gap2(sz):
    return GAP_UNITS / UPM * sz / 2.0

print('=== 1. dy0 - gap/2(size) residual ===')
groups = defaultdict(list)
for r in POM:
    resid = dy0(r) - gap2(size_of(r))
    groups[('bold' if r.get('bold_ex') else 'regular')].append(resid)
    groups[('table' if r.get('in_table_docx') else 'body')].append(resid)
for k in sorted(groups):
    v = groups[k]
    print(f'  {k}: n={len(v)} median resid={statistics.median(v):+.3f} mean={sum(v)/len(v):+.3f} '
          f'std={statistics.pstdev(v):.3f} range {min(v):+.3f}..{max(v):+.3f}')

# finer: regular body only, by sa / indent proxy (use sa + first_sz)
print('  regular, non-table, by (sa):')
reg = [r for r in POM if not r.get('bold_ex')]
bysa = defaultdict(list)
for r in reg:
    bysa[r.get('sa')].append(dy0(r) - gap2(size_of(r)))
for k in sorted(bysa, key=str):
    v = bysa[k]
    print(f'    sa={k}: n={len(v)} median resid={statistics.median(v):+.3f} range {min(v):+.3f}..{max(v):+.3f}')
print('  bold by (sa):')
bol = [r for r in POM if r.get('bold_ex')]
bysa = defaultdict(list)
for r in bol:
    bysa[r.get('sa')].append(dy0(r) - gap2(size_of(r)))
for k in sorted(bysa, key=str):
    v = bysa[k]
    print(f'    sa={k}: n={len(v)} median resid={statistics.median(v):+.3f} range {min(v):+.3f}..{max(v):+.3f}')

# raw dy0 by size (regular only) vs gap/2 prediction
print('  regular dy0 by size_ex:')
bysize = defaultdict(list)
for r in reg:
    bysize[size_of(r)].append(dy0(r))
for k in sorted(bysize):
    v = bysize[k]
    print(f'    size {k}: n={len(v)} median dy0={statistics.median(v):+.3f} gap/2={gap2(k):.3f}')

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
    k = math.floor((v - phi) / GRID + 0.5)
    return k * GRID + phi

def word_first(r):
    return r['v_ex'] - dy0(r)

print('=== 2/3. Tm-exact (<=0.005) rates ===')
def rate(fn, label):
    ok = 0
    for r in POM:
        pred = nearest_grid(fn(r))
        if abs(pred - word_first(r)) <= 0.005:
            ok += 1
    print(f'  {label}: {ok}/313 ({100.0*ok/313:.1f}%)')
    return ok

rate(lambda r: r['v_ex'], 'v alone (grid snap, r61 baseline-ish)')
rate(lambda r: r['v_ex'] - gap2(size_of(r)), 'v - gap/2(all)')
rate(lambda r: r['v_ex'] - (0.0 if r.get('bold_ex') else gap2(size_of(r))), 'v - gap/2(regular only)')
rate(lambda r: r['v_ex'] - (0.0 if r.get('bold_ex') else 0.30), 'v - 0.30(regular only, const)')
# split-half for the regular-only gap/2 rule (fit nothing; it is a derived law, but check held-out anyway)
even = [r for r in POM if r['page'] % 2 == 0]
odd = [r for r in POM if r['page'] % 2 == 1]
for sub, lbl in ((even, 'even pages'), (odd, 'odd pages')):
    ok = sum(1 for r in sub if abs(nearest_grid(r['v_ex'] - (0.0 if r.get('bold_ex') else gap2(size_of(r)))) - word_first(r)) <= 0.005)
    print(f'  v - gap/2(regular only), {lbl}: {ok}/{len(sub)}')

# residual after gap/2(regular only) + grid: distribution of |err|
errs = []
for r in POM:
    pred = nearest_grid(r['v_ex'] - (0.0 if r.get('bold_ex') else gap2(size_of(r))))
    errs.append(abs(pred - word_first(r)))
errs.sort()
print(f'  |err| after gap/2-regular+grid: median {errs[len(errs)//2]:.3f} p90 {errs[int(len(errs)*0.9)]:.3f} '
      f'<=0.005: {sum(1 for e in errs if e<=0.005)} <=0.06: {sum(1 for e in errs if e<=0.06)}')
