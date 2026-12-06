#!/usr/bin/env python3
"""Round 43 part E — fixed DROP threshold scan + per-chunk sequences.

Fixes the D1 bug (t was never passed to report_drop). Scans:
  E1. DROP rule: bands AND vmod<t AND NOT(phi>phi_t AND vmod>vg_t),
      over t and (phi_t, vg_t), on all / non-first / first lines.
  E2. Per-chunk n/vmod/phi sequences (separated by (page,block)) for the
      long 39.785 paragraphs, the 30.502 G5 paragraphs, and blk257/268/261.
  E3. Ceiling analysis: vmod>0.10 non-first lines split by n (phi/k/pitch).
  E4. First-line DROP rule with the winning per-line parameters (consistency).
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r43-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r43-scratch/features43.json'))
BY = {r['block']: r for r in EX}

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)

def drop_rule(L, t, phi_t, vg_t):
    if not bands(L): return False
    if not (L['vmod'] < t): return False
    if L['phi'] > phi_t and L['vmod'] > vg_t: return False
    return True

def conf(ls, t, phi_t, vg_t):
    tp = sum(1 for L in ls if drop_rule(L, t, phi_t, vg_t) and L['n'] == -1)
    fn = sum(1 for L in ls if not drop_rule(L, t, phi_t, vg_t) and L['n'] == -1)
    fp = sum(1 for L in ls if drop_rule(L, t, phi_t, vg_t) and L['n'] != -1)
    tn = sum(1 for L in ls if not drop_rule(L, t, phi_t, vg_t) and L['n'] != -1)
    return tp, fn, fp, tn, fn + fp

ALL = LINES
NF = [L for L in LINES if L['k'] > 0]
F0 = [L for L in LINES if L['k'] == 0]
print('=== E1. DROP scan: t x phi-gate (phi_t, vg_t) ===')
print('gate (phi_t, vg_t) = (99, 99) means gate OFF')
best = []
for t in (0.0325, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.095, 0.10):
    for (phi_t, vg_t) in ((99, 99), (0.05, 0.02), (0.05, 0.0), (0.07, 0.02), (0.07, 0.0), (0.035, 0.02)):
        e_all = conf(ALL, t, phi_t, vg_t)[4]
        e_nf = conf(NF, t, phi_t, vg_t)[4]
        e_f0 = conf(F0, t, phi_t, vg_t)[4]
        best.append((e_all, t, phi_t, vg_t, e_nf, e_f0))
best.sort()
for e_all, t, phi_t, vg_t, e_nf, e_f0 in best[:14]:
    tp, fn, fp, tn, _ = conf(ALL, t, phi_t, vg_t)
    print(f'  t={t:<7} gate=({phi_t},{vg_t}): err ALL={e_all} (TP={tp} FN={fn} FP={fp}) '
          f'non-first={e_nf} first={e_f0}')

print('\n=== E1b. best rule errors by pitch (non-first lines) ===')
t, phi_t, vg_t = best[0][1], best[0][2], best[0][3]
print(f'using t={t} gate=({phi_t},{vg_t})')
for p in sorted(set(round(L['pitch'], 3) for L in NF)):
    sub = [L for L in NF if round(L['pitch'], 3) == p]
    tp, fn, fp, tn, e = conf(sub, t, phi_t, vg_t)
    print(f'  pitch {p}: n={len(sub)} dropped={sum(1 for L in sub if L["n"]==-1)} err={e} (FN={fn} FP={fp})')

print('\n=== E2. per-chunk sequences (page, block) ===')
by_chunk = defaultdict(list)
for L in LINES:
    by_chunk[(L['page'], L['block'])].append(L)
def show(pg, blk):
    ls = sorted(by_chunk[(pg, blk)], key=lambda x: x['k'])
    if not ls: return
    print(f'blk{blk} p{pg} dec={ls[0]["dec"]:+d} pitch={ls[0]["pitch"]:.3f} bold={ls[0]["bold"]}:')
    print('   k : ' + ' '.join(f'{L["k"]:>6d}' for L in ls))
    print('   n : ' + ' '.join(f'{L["n"]:>+6d}' for L in ls))
    print('   vm: ' + ' '.join(f'{L["vmod"]:6.3f}' for L in ls))
    print('   ph: ' + ' '.join(f'{L["phi"]:6.2f}' for L in ls))
for pg, blk in [(28, 117), (29, 117), (32, 123), (33, 123), (25, 110), (13, 41), (21, 92),
                (77, 185), (78, 187), (78, 189), (58, 156), (61, 161), (95, 272), (92, 260),
                (92, 257), (95, 268), (92, 261), (18, 76), (12, 39), (12, 37), (12, 38)]:
    show(pg, blk)

print('\n=== E3. vmod>0.10 non-first lines: ceiling vs floor ===')
hi = [L for L in NF if L['vmod'] > 0.10]
print(f'non-first vmod>0.10: n={len(hi)} off={Counter(L["n"] for L in hi)}')
print('ceilings (n=+1) among them:')
for L in hi:
    if L['n'] == 1:
        print(f'   blk{L["block"]} p{L["page"]} k={L["k"]} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'pitch={L["pitch"]:.3f} bold={L["bold"]} dec={L["dec"]:+d} n_prev?')
print('floors (n=0) among them: phi dist:', Counter(L['phi'] for L in hi if L['n'] == 0),
      ' k dist:', Counter(L['k'] for L in hi if L['n'] == 0),
      ' pitch:', Counter(round(L['pitch'], 3) for L in hi if L['n'] == 0))
print('floors (n=0) vmod>0.115:', sum(1 for L in hi if L['n'] == 0 and L['vmod'] > 0.115),
      ' ceilings vmod>0.115:', sum(1 for L in hi if L['n'] == 1 and L['vmod'] > 0.115))

print('\n=== E4. first-line DROP with the winning per-line params ===')
t, phi_t, vg_t = best[0][1], best[0][2], best[0][3]
tp, fn, fp, tn, e = conf(F0, t, phi_t, vg_t)
print(f'first lines: TP={tp} FN={fn} FP={fp} TN={tn} err={e}')
print('first-line FPs (rule says drop, Word floors):')
for L in F0:
    if drop_rule(L, t, phi_t, vg_t) and L['n'] != -1:
        print(f'   blk{L["block"]} p{L["page"]} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'pitch={L["pitch"]:.3f} la={L["lines_above"]} tab={L["table_above"]} n={L["n"]}')
print('first-line FNs (rule says floor, Word drops):')
for L in F0:
    if not drop_rule(L, t, phi_t, vg_t) and L['n'] == -1:
        print(f'   blk{L["block"]} p{L["page"]} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'pitch={L["pitch"]:.3f} la={L["lines_above"]} tab={L["table_above"]} n={L["n"]}')
