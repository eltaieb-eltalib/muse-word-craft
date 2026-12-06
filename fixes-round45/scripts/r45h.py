#!/usr/bin/env python3
"""Round 45 part H — honest free-running combination test.

The gate hunt (part G) found step wins only in TEACHER-FORCED form (using
the TRUE previous n). An engine cannot do that: its n_prev is its own
previous prediction. This script simulates the actual engine procedure:
anchor k=0 on the true first-line n (r41b's package in production, 255/275),
then for k>=1 predict with v3.1, compute the step prediction from the
COMBINATION's own previous output, and apply the candidate override gates.
A gate that only works teacher-forced must fail here — that is the test.

Variants:
  C0: v3.1 alone (reference).
  C1: v3.1, except B-ceil-free-step==+2 & v3.1==+1 & vmod>T -> +2 (T scan).
  C2: v3.1, except B-floor-free-step==-2 & v3.1==0 -> -2.
  C3: C1 + C2.
  C4: v3.1, except B-round-free-step==+1 & v3.1==0 & pitch!=39.785 -> +1
      (best G2 ceiling-add gate, teacher TP=3 FP=9).
  C5: C3 + C4.
Score: non-first exact, lines fixed/regressed vs r61, and whether the two
v3.1-regressed lines (blk174 k1, blk192 k1) are fixed.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r45-scratch/lines45.json'))
GRID = 0.12

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)
def vp(L):
    return L['vmod'] + L['phi']
def mode_val(x, mode):
    if mode == 'round':
        return math.floor(x + 0.5)
    if mode == 'floor':
        return math.floor(x + 1e-9)
    return math.ceil(x - 1e-9)

by_chunk = defaultdict(list)
for L in LINES:
    by_chunk[(L['page'], L['block'])].append(L)
for ls in by_chunk.values():
    ls.sort(key=lambda x: x['k'])
for L in LINES:
    ls = by_chunk[(L['page'], L['block'])]
    i = L['k']
    L['n_prev'] = ls[i - 1]['n'] if i > 0 else None
    L['vp_0'] = vp(ls[0])
    L['dvp'] = vp(L) - L['vp_0']
    L['dvmod_step'] = (L['vmod'] - ls[i - 1]['vmod']) if i > 0 else None

NF = [L for L in LINES if L['k'] > 0]

def drop_rule(L):
    if not bands(L):
        return False
    p = round(L['pitch'], 3)
    if p == 20.97:
        if L['table_above']:
            return vp(L) < 0.13
        return vp(L) < 0.061 if L['dec'] == -1 else vp(L) < 0.072
    if p == 39.785:
        if L['dec'] == -1:
            return (L['lines_above'] == 0 and L['dvp'] < 0.058) or \
                   (L['lines_above'] > 0 and vp(L) < 0.095)
        if L['dec'] == 0:
            return (L['k'] % 2 == 0 and vp(L) < 0.0676) or \
                   (L['k'] % 2 == 1 and L['lines_above'] >= 1 and L['dvp'] < -0.04 and vp(L) < 0.095)
        return False
    return vp(L) < 0.095
def ceil_rule(L):
    if L['pitch_mod'] <= 0.0421 and vp(L) > 0.095:
        return True
    if L['k'] >= 12 and L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0:
        return True
    return False
def v31(L):
    if drop_rule(L):
        return -1
    if ceil_rule(L):
        return 1
    return 0

def run_combo(name, ceil2_T=None, floor2=False, ceil_add=None):
    """Sequential per-chunk simulation. Returns (exact, fixed, regressed, errs)."""
    exact = fixed = regressed = 0
    errs = []
    reg174 = reg192 = False
    for key, ls in sorted(by_chunk.items()):
        n_pred_prev = ls[0]['n']  # anchor: true first-line n (r41b in production)
        for L in ls[1:]:
            base = v31(L)
            b_ceil = mode_val((n_pred_prev * GRID + L['dvmod_step']) / GRID, 'ceil')
            b_flr = mode_val((n_pred_prev * GRID + L['dvmod_step']) / GRID, 'floor')
            b_rnd = mode_val((n_pred_prev * GRID + L['dvmod_step']) / GRID, 'round')
            pred = base
            if ceil2_T is not None and base == 1 and b_ceil == 2 and L['vmod'] > ceil2_T:
                pred = 2
            if floor2 and base == 0 and b_flr == -2:
                pred = -2
            if ceil_add is not None and base == 0 and b_rnd == 1 and ceil_add(L):
                pred = 1
            n_pred_prev = pred
            if pred == L['n']:
                exact += 1
            else:
                errs.append((L['page'], L['block'], L['k'], L['n'], pred))
            r61 = L['dec']
            if pred == L['n'] and r61 != L['n']:
                fixed += 1
            if pred != L['n'] and r61 == L['n']:
                regressed += 1
            if (L['page'], L['block'], L['k']) == (71, 174, 1) and pred == 1:
                reg174 = True
            if (L['page'], L['block'], L['k']) == (78, 192, 1) and pred == 1:
                reg192 = True
    print(f'  {name}: exact {exact}/813; fixed vs r61: {fixed}; regressed vs r61: {regressed}; '
          f'blk174 fixed: {reg174}; blk192 fixed: {reg192}; '
          f'projected total {255 + exact}/1088')
    return exact, fixed, regressed, errs

print('=== H1. free-running combinations ===')
run_combo('C0 v3.1 alone')
for T in (0.10, 0.11, 0.113, 0.115, 0.117):
    run_combo(f'C1 ceil2 T={T}', ceil2_T=T)
run_combo('C2 floor2', floor2=True)
run_combo('C3 ceil2 T=0.115 + floor2', ceil2_T=0.115, floor2=True)
run_combo('C4 ceil-add pitch!=39.785', ceil_add=lambda L: round(L['pitch'], 3) != 39.785)
run_combo('C5 C3 + C4', ceil2_T=0.115, floor2=True,
          ceil_add=lambda L: round(L['pitch'], 3) != 39.785)

print('\n=== H2. C3 error list (ceil2 T=0.115 + floor2) ===')
_, _, _, errs = run_combo('C3 (repeat for errors)', ceil2_T=0.115, floor2=True)
for pg, blk, k, true, pred in errs:
    L = [x for x in LINES if x['page'] == pg and x['block'] == blk and x['k'] == k][0]
    print(f'    true {true:+d} pred {pred:+d} blk{blk} p{pg} k={k} pitch={L["pitch"]:.3f} '
          f'bold={L["bold"]} dec={L["dec"]:+d} vmod={L["vmod"]:.4f} vp={vp(L):.4f}')

print('\n=== H3. does the floor2 gate even fire free-running on blk76 k2? ===')
ls = by_chunk[(18, 76)]
n_prev = ls[0]['n']
for L in ls[1:]:
    base = v31(L)
    b_flr = mode_val((n_prev * GRID + L['dvmod_step']) / GRID, 'floor')
    print(f'  blk76 k={L["k"]}: true {L["n"]:+d} v3.1 {base:+d} '
          f'n_pred_prev={n_prev:+d} B-floor-free-step={b_flr:+d} dvmod_step={L["dvmod_step"]:+.4f}')
    n_prev = base  # v3.1 path (no override fires)
