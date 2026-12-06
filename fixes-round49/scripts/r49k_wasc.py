#!/usr/bin/env python3
"""Round 49 step 2i: cluster Word's implied first-line ascent (units) to
identify the per-group effective font.
  Word_asc_units = (asc_ex - dy0) / size * 2048.
Groups: regular body, bold headings, '2.x.1', options, TOC, 12pt centered.
Also list the 14 non-0.12 Tm-exact misses of the gap/2-typo rule.
Also test: option offset via Arial fallback ascent (1854 units) — does
dy0_pred = (WC_asc - 1854)/size*2048... i.e. Word_asc=1854 for 'o'-first lines?
And '2.x.1': what Word_asc do they imply, and which (font,size) gives it?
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
    r['_bold_corr'] = bool(r.get('bold_ex')) or r.get('pstyle') == 'Heading1'
    r['_wasc'] = (r.get('asc_ex', 0) - dy0(r)) / size_of(r) * UPM
    m = MATCH.get(f"{r['page']}:{r['block']}", {})
    r['_sect'] = m.get('section')
    r['_intab'] = m.get('in_table')

def group_label(r):
    if r.get('sa') == 2.0 and not r['_bold_corr']:
        return 'option sa=2'
    if r.get('bold_ex') and r.get('sa') == 8.0:
        return '2.x.1 bold sa=8'
    if r['_intab']:
        return 'TOC bold in-table'
    if r.get('pstyle') == 'Heading1':
        return 'Heading1'
    if r['_bold_corr']:
        return 'bold other'
    if r.get('first_sz') == 24:
        return 'regular 12pt centered'
    return 'regular body'

print('=== implied Word ascent (units) by group ===')
groups = defaultdict(list)
for r in POM:
    groups[group_label(r)].append(r['_wasc'])
for k in sorted(groups):
    v = groups[k]
    print(f'  {k:>22}: n={len(v):3d} median={statistics.median(v):.0f} mean={sum(v)/len(v):.0f} '
          f'std={statistics.pstdev(v):.0f} range {min(v):.0f}..{max(v):.0f}')
print()
print('  reference (units, upm 2048): TNR hhea asc 1825, +gap 1912, +gap/2 1868.5;')
print('  TNR typo asc reg 1420 / bold 1387; Arial hhea asc 1854; Carlito hhea asc 1950;')
print('  SA hhea asc 2416; DejaVu Sans asc 1901; Segoe UI Symbol asc 2189 (recalled).')

print('\n=== per-row Word_asc for 2.x.1 and options (size-corrected) ===')
for r in POM:
    if group_label(r) in ('2.x.1 bold sa=8', 'option sa=2'):
        print(f"  {group_label(r):>16} p{r['page']} blk{r['block']} size={size_of(r)} dy0={dy0(r):+.3f} "
              f"Word_asc={r['_wasc']:.0f} text={r.get('text','')[:40]!r}")

print('\n=== the 14 non-0.12 misses of gap/2-typo(corrected) rule ===')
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
    g = gap2(size_of(r)) - (TYPO_DIFF / UPM * size_of(r) if r['_bold_corr'] else 0.0)
    err = abs(nearest_grid(r['v_ex'] - g) - (r['v_ex'] - dy0(r)))
    if err > 0.005 and abs(err - 0.12) >= 0.01:
        print(f"  p{r['page']} blk{r['block']} err={err:.3f} group={group_label(r)} dy0={dy0(r):+.3f} "
              f"pred_off={g:.3f} size={size_of(r)} text={r.get('text','')[:40]!r}")

print('\n=== option rule test: Word_asc=1854 (Arial) for first-char-o lines ===')
def rate(fn, label):
    ok = sum(1 for r in POM if abs(nearest_grid(fn(r)) - (r['v_ex'] - dy0(r))) <= 0.005)
    print(f'  {label}: {ok}/313 ({100.0*ok/313:.1f}%)')

def base_off(r):
    return gap2(size_of(r)) - (TYPO_DIFF / UPM * size_of(r) if r['_bold_corr'] else 0.0)

def opt_off(r):
    if group_label(r) == 'option sa=2':
        # Word_asc 1854 units -> dy0 = (asc_ex_units - 1854)/upm*size ; asc_ex_units = 1912
        return (1912 - 1854) / UPM * size_of(r)
    return base_off(r)

rate(lambda r: r['v_ex'] - base_off(r), 'base gap/2-typo(corr-bold)')
rate(lambda r: r['v_ex'] - opt_off(r), '+ Arial-1854 for options')
# sa=2 split only
opt_rows = [r for r in POM if group_label(r) == 'option sa=2']
print(f"  options alone: base {sum(1 for r in opt_rows if abs(nearest_grid(r['v_ex'] - base_off(r)) - (r['v_ex'] - dy0(r))) <= 0.005)}/{len(opt_rows)}; "
      f"arial {sum(1 for r in opt_rows if abs(nearest_grid(r['v_ex'] - opt_off(r)) - (r['v_ex'] - dy0(r))) <= 0.005)}/{len(opt_rows)}")
