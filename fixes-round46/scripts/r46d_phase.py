#!/usr/bin/env python3
"""Round 46 step 2(a), Word side only: phase structure of the e-marketing
thesis (second document) from its Word 2013 PDF baselines alone.

Adapted from Round 39 task1e.py: phase histogram, jump-position intervals,
and a 2D scan for (origin, T) best fit. No engine render needed.
"""
import json, math
from collections import Counter, defaultdict

W = json.load(open('/home/hatch/workspace/r46-scratch/doc2/word-tm2.json'))
GRID = 0.12
SIZES = [0.03, 0.02, 0.03]

def phase(y):
    return round(y - math.floor(y / GRID) * GRID, 2)

def phi_at(v, origin, T):
    J = 0.0
    m = 1
    while True:
        if (v - origin) - J > m * T:
            J += SIZES[(m - 1) % 3]
            m += 1
        else:
            break
    return round(0.02 + J, 2)

print('=== phase histogram (Word body-area baselines, 70<y<640) ===')
phase_hist = Counter()
n_tot = 0
for pg, ys0 in W.items():
    for y in ys0:
        if 70 < y < 640:
            phase_hist[phase(y)] += 1
            n_tot += 1
print(f'  n={n_tot}:', dict(sorted(phase_hist.items())))

print('\n=== jump-position intervals (staircase increases per page) ===')
intervals = defaultdict(list)
for pg, ys0 in W.items():
    ys = sorted(y for y in ys0 if 70 < y < 640)
    if not ys:
        continue
    phs = [phase(y) for y in ys]
    run_max = phs[0]
    level = 0
    prev_y = ys[0]
    for y, p in zip(ys[1:], phs[1:]):
        if p > run_max + 0.005:
            intervals[(int(pg), level + 1)].append((prev_y, y, round(run_max, 2), p))
            run_max = p
            level += 1
        elif p > run_max:
            run_max = p
        prev_y = y
for jump in (1, 2, 3, 4):
    rows = [(pg, lo, hi) for (pg, j), lst in intervals.items() if j == jump for (lo, hi, _, _) in lst]
    if not rows:
        print(f'  jump {jump}: no data')
        continue
    lo_max = max(lo for _, lo, hi in rows)
    hi_min = min(hi for _, lo, hi in rows)
    print(f'  jump {jump}: n={len(rows)} pages; last-old y in [{min(lo for _,lo,hi in rows):.2f}..{lo_max:.2f}], '
          f'first-new y in [{hi_min:.2f}..{max(hi for _,lo,hi in rows):.2f}] -> '
          f'jump position in ({lo_max:.2f}, {hi_min:.2f}]' + ('  <-- EMPTY/INVERTED' if lo_max >= hi_min else ''))

print('\n=== 2D scan (origin, T): fraction of body-area baselines whose phase matches the model ===')
best = []
for origin10 in range(700, 1001, 5):
    origin = origin10 / 10.0
    for T10 in range(1600, 1751, 5):
        T = T10 / 10.0
        ok = tot = 0
        for pg, ys0 in W.items():
            for y in ys0:
                if 70 < y < 640:
                    tot += 1
                    if abs(phase(y) - phi_at(y, origin, T)) < 0.0051:
                        ok += 1
        best.append((ok / tot, origin, T, ok, tot))
best.sort(reverse=True)
for frac, origin, T, ok, tot in best[:10]:
    print(f'  origin={origin} T={T}: {ok}/{tot} = {frac:.4f}')
print('  SM model (83.5, 167.5):',
      [f'{ok}/{tot} = {ok/tot:.4f}' for frac, origin, T, ok, tot in best if origin == 83.5 and T == 167.5] or 'not in top-10 grid')
# exact SM-model score
ok = tot = 0
for pg, ys0 in W.items():
    for y in ys0:
        if 70 < y < 640:
            tot += 1
            if abs(phase(y) - phi_at(y, 83.5, 167.5)) < 0.0051:
                ok += 1
print(f'  SM model (83.5, 167.5) exact: {ok}/{tot} = {ok/tot:.4f}')
