#!/usr/bin/env python3
"""Round 48 step 1 (final): split-half validation of the per-type offset rule
for POM first baselines.
  dy0_pred per (bold, sa) cell (median on FIT half), then
  Word_first_pred = nearest phased-grid point to (v - dy0_pred).
  Tm-exact iff |pred - Word_first| <= 0.005.
Fit on even pages, test on odd pages (and vice versa). Compare with:
  - baseline r61 (no correction): 4/313
  - floor_phased(v) alone: 84/313
  - bold-only offset (dy0_pred by bold): fit/test
  - (bold,sa) offset
Also report residual std after cell-median subtraction (fit quality).
"""
import json, math
from collections import defaultdict

FE = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
GRID = 0.12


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


def cell_key(r, mode):
    if mode == 'bold':
        return (r['bold_ex'],)
    if mode == 'bold_sa':
        return (r['bold_ex'], r.get('sa', 0.0))
    if mode == 'bold_sa_sb':
        return (r['bold_ex'], r.get('sa', 0.0), r.get('sb', 0.0))
    raise ValueError


def run(fit_rows, test_rows, mode, default=0.30):
    cells = defaultdict(list)
    for r in fit_rows:
        cells[cell_key(r, mode)].append(r['dys'][0])
    med = {k: sorted(v)[len(v) // 2] for k, v in cells.items()}
    # global fallback medians by bold
    fb = {}
    for b in (True, False):
        v = sorted(r['dys'][0] for r in fit_rows if r['bold_ex'] == b)
        fb[b] = v[len(v) // 2] if v else default
    ok = 0
    errs = []
    for r in test_rows:
        d = med.get(cell_key(r, mode), fb[r['bold_ex']])
        pred = nearest_grid(r['v_ex'] - d)
        w = r['v_ex'] - r['dys'][0]
        errs.append(abs(pred - w))
        if abs(pred - w) <= 0.005:
            ok += 1
    return ok, errs, med


even = [r for r in FE if r['page'] % 2 == 0]
odd = [r for r in FE if r['page'] % 2 == 1]
print(f'fit/test split: even {len(even)} odd {len(odd)}')
for mode in ('bold', 'bold_sa', 'bold_sa_sb'):
    for fit_rows, test_rows, name in ((even, odd, 'fit even -> test odd'),
                                      (odd, even, 'fit odd -> test even')):
        ok, errs, med = run(fit_rows, test_rows, mode)
        errs_s = sorted(errs)
        print(f'  {mode:12s} {name}: Tm-exact {ok}/{len(test_rows)} '
              f'median|err| {errs_s[len(errs)//2]:.3f} mean|err| {sum(errs)/len(errs):.3f}')
# residual std after full-data cell medians (fit quality, in-sample)
for mode in ('bold', 'bold_sa'):
    cells = defaultdict(list)
    for r in FE:
        cells[cell_key(r, mode)].append(r['dys'][0])
    med = {k: sorted(v)[len(v) // 2] for k, v in cells.items()}
    res = [r['dys'][0] - med[cell_key(r, mode)] for r in FE]
    m = sum(res) / len(res)
    sd = (sum((x - m) ** 2 for x in res) / len(res)) ** 0.5
    print(f'  in-sample {mode}: residual std {sd:.3f}, |res|<=0.06: '
          f'{sum(1 for x in res if abs(x) <= 0.06)}/{len(res)}')
    print(f'    cells: { {k: (len(v), round(med[k], 3)) for k, v in sorted(cells.items(), key=lambda kv: str(kv[0]))} }')
# baselines on the same splits (for comparison)
for fit_rows, test_rows, name in ((even, odd, 'even'), (odd, even, 'odd')):
    ok = sum(1 for r in test_rows if abs(nearest_grid(r['v_ex']) - (r['v_ex'] - r['dys'][0])) <= 0.005)
    print(f'  floor/nearest-grid(v) alone [{name}]: Tm-exact {ok}/{len(test_rows)}')
