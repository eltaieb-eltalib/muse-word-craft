#!/usr/bin/env python3
"""Round 45 part G — gate hunt for the step/v3.1 combination.

F9 showed B-round-teacher fixes exactly 3 of v3.1's 7 errors (blk174 k1,
blk192 k1, blk279 k1 — all true +1 where v3.1 says 0 and the step rule says
"keep the chunk offset"). The question: does ANY gate select the step
prediction exactly on those lines and never where v3.1 is right? A gate
found by search must survive the odd<->even held-out split (blk174/blk279
are odd pages, blk192 even — a gate fitted on one parity must catch the
positive on the other).

Also: verify the Q-round collapse claim (Q-round prediction == dec on all
lines?), the B-ceil blk39 (+2) win gate, and the B-floor blk76 k2 (-2)
win gate.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r45-scratch/lines45.json'))
EX = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
EXK = {(r['page'], r['block']): r for r in EX}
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

def Bteach(L, mode='round'):
    ls = by_chunk[(L['page'], L['block'])]
    return mode_val((ls[L['k'] - 1]['n'] * GRID + L['dvmod_step']) / GRID, mode)
for L in NF:
    L['b_rnd'] = Bteach(L, 'round')
    L['b_ceil'] = Bteach(L, 'ceil')
    L['b_flr'] = Bteach(L, 'floor')
    L['v31'] = v31(L)

print('=== G1. Q-round collapse check: is Q-round == dec everywhere? ===')
def pred_Q(ls, L, snap='round'):
    n_prev = ls[0]['n']
    pitch = ls[0]['pitch']
    for j in range(1, L['k'] + 1):
        dvmod_step = ls[j]['vmod'] - ls[j - 1]['vmod']
        s_star = pitch - dvmod_step
        m = mode_val((s_star - pitch) / GRID, 'round')
        step_q = pitch + m * GRID
        n_prev = mode_val((n_prev * GRID + step_q - s_star) / GRID, snap)
    return n_prev
nonconst = [(L['page'], L['block'], L['k'], pred_Q(by_chunk[(L['page'], L['block'])], L), L['dec'])
            for L in NF if pred_Q(by_chunk[(L['page'], L['block'])], L) != L['dec']]
print(f'  Q-round predictions != dec: {len(nonconst)} of {len(NF)}: {nonconst[:10]}')
print(f'  Q-round exact: {sum(1 for L in NF if pred_Q(by_chunk[(L["page"], L["block"])], L) == L["n"])}/{len(NF)} '
      f'(r61 per-chunk: {sum(1 for L in NF if L["dec"] == L["n"])}/{len(NF)})')

print('\n=== G2. ceiling-add gate: v3.1=0, B-round=+1 ===')
cand = [L for L in NF if L['v31'] == 0 and L['b_rnd'] == 1]
print(f'  candidate lines (v3.1=0, B=+1): {len(cand)}; true-n breakdown: '
      f'{dict(sorted(Counter(L["n"] for L in cand).items()))}')
print('  the true +1 candidates (positives):')
for L in cand:
    if L['n'] == 1:
        print(f'    POS blk{L["block"]} p{L["page"]} k={L["k"]} pitch={L["pitch"]:.3f} '
              f'bold={L["bold"]} dec={L["dec"]:+d} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} la={L["lines_above"]} dvmod_step={L["dvmod_step"]:+.4f} '
              f'dvp={L["dvp"]:+.4f} bands={bands(L)}')
print('  negatives (true 0) in the candidate set: feature ranges:')
neg = [L for L in cand if L['n'] == 0]
print(f'    n_neg={len(neg)}; k: {dict(sorted(Counter(L["k"] for L in neg).items()))}; '
      f'dec: {dict(sorted(Counter(L["dec"] for L in neg).items()))}; '
      f'bold: {dict(Counter(L["bold"] for L in neg))}; '
      f'pitch: {dict(sorted(Counter(round(L["pitch"], 3) for L in neg).items()))}')
print(f'    vp range neg: {min(vp(L) for L in neg):.4f}..{max(vp(L) for L in neg):.4f}; '
      f'n_prev: {dict(sorted(Counter(L["n_prev"] for L in neg).items()))}; '
      f'la=0: {sum(1 for L in neg if L["lines_above"] == 0)}, la>=1: {sum(1 for L in neg if L["lines_above"] >= 1)}')
print('  single-feature gates on the candidate set (TP / FP):')
pos = [L for L in cand if L['n'] == 1]
gates = [
    ('k==1', lambda L: L['k'] == 1),
    ('dec==+1', lambda L: L['dec'] == 1),
    ('dec==+1 & k==1', lambda L: L['dec'] == 1 and L['k'] == 1),
    ('bold', lambda L: L['bold']),
    ('bold & k==1', lambda L: L['bold'] and L['k'] == 1),
    ('bold & dec==+1', lambda L: L['bold'] and L['dec'] == 1),
    ('bold & dec==+1 & k==1', lambda L: L['bold'] and L['dec'] == 1 and L['k'] == 1),
    ('vp>0.15', lambda L: vp(L) > 0.15),
    ('vp>0.19', lambda L: vp(L) > 0.19),
    ('vp>0.15 & k==1', lambda L: vp(L) > 0.15 and L['k'] == 1),
    ('vp>0.15 & dec==+1', lambda L: vp(L) > 0.15 and L['dec'] == 1),
    ('n_prev==+1', lambda L: L['n_prev'] == 1),
    ('n_prev==+1 & k==1', lambda L: L['n_prev'] == 1 and L['k'] == 1),
    ('n_prev==+1 & vp>0.15', lambda L: L['n_prev'] == 1 and vp(L) > 0.15),
    ('pitch!=39.785', lambda L: round(L['pitch'], 3) != 39.785),
    ('pitch!=39.785 & k==1', lambda L: round(L['pitch'], 3) != 39.785 and L['k'] == 1),
    ('dvmod_step>0', lambda L: L['dvmod_step'] > 0),
    ('dvmod_step>-0.02', lambda L: L['dvmod_step'] > -0.02),
    ('dvmod_step>-0.02 & k==1', lambda L: L['dvmod_step'] > -0.02 and L['k'] == 1),
    ('la>=1', lambda L: L['lines_above'] >= 1),
    ('la>=1 & k==1', lambda L: L['lines_above'] >= 1 and L['k'] == 1),
    ('bands==False', lambda L: not bands(L)),
]
for name, g in gates:
    tp = sum(1 for L in pos if g(L))
    fp = sum(1 for L in neg if g(L))
    print(f'    {name}: TP={tp}/3 FP={fp}')
    if tp == 3 and fp == 0:
        print('      *** 0-FP gate covering all 3 positives ***')
print('  held-out check for the best gates (fit parity -> test parity):')
for name, g in gates:
    tp_o = sum(1 for L in pos if L['page'] % 2 == 1 and g(L))
    tp_e = sum(1 for L in pos if L['page'] % 2 == 0 and g(L))
    fp_o = sum(1 for L in neg if L['page'] % 2 == 1 and g(L))
    fp_e = sum(1 for L in neg if L['page'] % 2 == 0 and g(L))
    if tp_o + tp_e >= 2:
        print(f'    {name}: odd TP={tp_o}/2 FP={fp_o}; even TP={tp_e}/1 FP={fp_e}')

print('\n=== G3. blk39 (+2) gate: v3.1=+1, B-ceil=+2 ===')
cand2 = [L for L in NF if L['v31'] == 1 and L['b_ceil'] == 2]
print(f'  candidates: {len(cand2)}; true-n: {dict(sorted(Counter(L["n"] for L in cand2).items()))}')
for L in cand2:
    print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} true {L["n"]:+d} pitch={L["pitch"]:.3f} '
          f'vmod={L["vmod"]:.4f} dvmod_step={L["dvmod_step"]:+.4f} dec={L["dec"]:+d}')

print('\n=== G4. blk76 k2 (-2) gate: v3.1=0, B-floor=-2 ===')
cand3 = [L for L in NF if L['v31'] == 0 and L['b_flr'] == -2]
print(f'  candidates: {len(cand3)}; true-n: {dict(sorted(Counter(L["n"] for L in cand3).items()))}')
for L in cand3:
    print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} true {L["n"]:+d} pitch={L["pitch"]:.3f} '
          f'vmod={L["vmod"]:.4f} dvmod_step={L["dvmod_step"]:+.4f} dec={L["dec"]:+d} n_prev={L["n_prev"]:+d}')

print('\n=== G5. blk5 k2 / blk76 k1: does ANY step variant predict them? ===')
for (pg, blk, k) in [(1, 5, 2), (18, 76, 1)]:
    L = [x for x in LINES if x['page'] == pg and x['block'] == blk and x['k'] == k][0]
    print(f'  blk{blk} p{pg} k={k}: true {L["n"]:+d} v3.1 {L["v31"]:+d} '
          f'B-rnd {L["b_rnd"]:+d} B-ceil {L["b_ceil"]:+d} B-flr {L["b_flr"]:+d} '
          f'dvmod_step={L["dvmod_step"]:+.4f} vp={vp(L):.4f}')
