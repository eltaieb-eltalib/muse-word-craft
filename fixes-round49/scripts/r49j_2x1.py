#!/usr/bin/env python3
"""Round 49 step 2h: the '2.x.1' intermediate group (bold, sa=8, dy0 0.17-0.25).
Full feature records + neighbours; is Word_first on the phase grid?
Also: bold_ex misses style-bold (Heading1 rows are bold via style) — recount
bold with style-bold corrected, and re-test the gap/2-typo rule with the
corrected bold flag. And check the option rows' pitch_ex (line spacing?).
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

def grid_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0

def on_grid(v):
    phi = grid_phase(v)
    return abs((v - phi) % GRID) < 0.005 or abs((v - phi) % GRID - GRID) < 0.005

print('=== 2.x.1 rows: full records ===')
sub = [r for r in POM if r.get('bold_ex') and r.get('sa') == 8.0]
print(f'bold sa=8: n={len(sub)}')
for r in sub:
    wf = r['v_ex'] - dy0(r)
    print(f"  p{r['page']} blk{r['block']} dy0={dy0(r):+.3f} v_ex={r['v_ex']:.3f} Word_first={wf:.3f} "
          f"on_grid={on_grid(wf)} phi={r['phi_ex']} vmod={r['vmod_ex']:.3f} at_top={r.get('at_top')} "
          f"la={r.get('lines_above')} prev_dec={r.get('prev_dec')} next_dec={r.get('next_dec')} "
          f"nlines={r.get('n_lines_chunk')} single={r.get('single_line_para')} "
          f"prev_type={r.get('prev_type')} prev_pstyle={r.get('prev_pstyle')} text={r.get('text','')[:40]!r}")

print('\n=== on-grid rate of Word_first by group ===')
for label, rows in [('all', POM),
                    ('bold', [r for r in POM if r.get('bold_ex')]),
                    ('regular', [r for r in POM if not r.get('bold_ex')]),
                    ('bold sa=8', sub),
                    ('Heading1', [r for r in POM if r.get('pstyle') == 'Heading1']),
                    ('sa=2 regular', [r for r in POM if r.get('sa') == 2.0 and not r.get('bold_ex')])]:
    n = len(rows)
    ong = sum(1 for r in rows if on_grid(r['v_ex'] - dy0(r)))
    print(f'  {label:>16}: Word_first on-grid {ong}/{n} ({100.0*ong/n:.0f}%)')

print('\n=== corrected bold: style-bold Heading1 rows count as bold ===')
for r in POM:
    r['_bold_corr'] = bool(r.get('bold_ex')) or r.get('pstyle') == 'Heading1'
print('  corrected bold n =', sum(1 for r in POM if r['_bold_corr']))
groups = defaultdict(list)
for r in POM:
    groups['bold_corr' if r['_bold_corr'] else 'regular_corr'].append(dy0(r))
for k, v in groups.items():
    print(f'  {k}: n={len(v)} median dy0={statistics.median(v):+.3f} range {min(v):+.3f}..{max(v):+.3f}')

def nearest_grid(v):
    phi = grid_phase(v)
    return math.floor((v - phi) / GRID + 0.5) * GRID + phi

def gap2(sz):
    return GAP / UPM * sz / 2.0

def rate(fn, label, rows=POM):
    ok = sum(1 for r in rows if abs(nearest_grid(fn(r)) - (r['v_ex'] - dy0(r))) <= 0.005)
    print(f'  {label}: {ok}/{len(rows)} ({100.0*ok/len(rows):.1f}%)')
    return ok

print('\n=== Tm-exact with corrected bold ===')
rate(lambda r: r['v_ex'] - (gap2(size_of(r)) - (TYPO_DIFF / UPM * size_of(r) if r['_bold_corr'] else 0.0)),
     'gap/2 - typoDiff(corrected-bold)')
rate(lambda r: r['v_ex'] - (gap2(size_of(r)) - (TYPO_DIFF / UPM * size_of(r) if r.get('bold_ex') else 0.0)),
     'gap/2 - typoDiff(raw bold_ex) [198/313 before]')
# bold-only offset variants with corrected bold
for const in (0.20, 0.22, 0.24, 0.25, 0.26):
    rate(lambda r, c=const: r['v_ex'] - (gap2(size_of(r)) - (c if r['_bold_corr'] else 0.0)),
         f'gap/2 - {const}(corrected-bold)')

print('\n=== option rows: pitch_ex (line spacing?) ===')
opt = [r for r in POM if r.get('sa') == 2.0 and not r.get('bold_ex')]
print('  option pitch_ex:', dict(Counter(round(r.get('pitch_ex', 0), 3) for r in opt)))
print('  body regular pitch_ex:', dict(Counter(round(r.get('pitch_ex', 0), 3) for r in POM if not r.get('bold_ex') and r.get('sa') != 2.0)))
print('  option line_tw:', dict(Counter(r.get('line_tw') for r in opt)))
print('  option asc_ex:', dict(Counter(round(r.get('asc_ex', 0), 3) for r in opt)))
print('  option size_ex:', dict(Counter(r.get('size_ex') for r in opt)))
print('  option first lines text sample:', [r.get('text','')[:30] for r in opt[:5]])
