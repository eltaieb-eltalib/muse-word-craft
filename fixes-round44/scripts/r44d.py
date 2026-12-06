#!/usr/bin/env python3
"""Round 44 part D — pin down the vp-vp0 DROP rule, the dec=0 39.785 cell,
the 20.97 FPs, the late-ceiling discriminator, the sequential +-2 test,
and assemble the full per-line rule with held-out validation.

D1. Errors of DROP iff bands AND vp-vp0 < 0.052 (dec=-1, pitch 39.785).
D2. dec=0 pitch 39.785: composite rules (vp x k-parity x n_prev x vp-vp0).
D3. 20.97 dec=0 non-tab: the 5 FPs of vp<0.072 (first lines?).
D4. Interval regression for T_chunk: f in {vp0+c, vmod0+c, c} per dec,
    line errors + odd/even held-out.
D5. Sequential +-2: d, d/0.12, Word step for blk39 k1, blk76 k2, blk83 k3
    and ALL +-2 lines; what distinguishes blk83 k3?
D6. Late ceilings (k>=12, pitch 39.785): test (la=0 & k even & vp>T)
    and variants; n_lines check.
D7. Full per-line rule assembly + held-out (odd->even) evaluation.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r44-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r44-scratch/features43.json'))
EXK = {(r['page'], r['block']): r for r in EX}

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)

def vp(L):
    return L['vmod'] + L['phi']

by_chunk = defaultdict(list)
for L in LINES:
    by_chunk[(L['page'], L['block'])].append(L)
for ls in by_chunk.values():
    ls.sort(key=lambda x: x['k'])
for L in LINES:
    ls = by_chunk[(L['page'], L['block'])]
    i = L['k']
    L['n_prev'] = ls[i - 1]['n'] if i > 0 else None
    L['vmod_0'] = ls[0]['vmod']
    L['vp_0'] = vp(ls[0])
    L['dvp'] = vp(L) - L['vp_0']
    L['dvmod'] = L['vmod'] - L['vmod_0']
    L['is_cont'] = 1 if EXK[(L['page'], L['block'])]['is_continuation'] else 0
    L['n_lines'] = EXK[(L['page'], L['block'])]['n_lines_chunk']
    L['is_last'] = 1 if L['k'] == L['n_lines'] - 1 else 0

NF = [L for L in LINES if L['k'] > 0]

print('=== D1. vp-vp0<0.052 errors, dec=-1 pitch 39.785 (in-band) ===')
s = [L for L in LINES if bands(L) and round(L['pitch'], 3) == 39.785 and L['dec'] == -1]
for L in s:
    pred_drop = L['dvp'] < 0.052
    if pred_drop != (L['n'] == -1):
        print(f'  {"FN" if L["n"]==-1 else "FP"} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'n={L["n"]:+d} dvp={L["dvp"]:.4f} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} vp0={L["vp_0"]:.4f} vmod0={L["vmod_0"]:.4f} '
              f'n_prev={L["n_prev"]} la={L["lines_above"]} is_cont={L["is_cont"]}')

print('\n=== D2. dec=0 pitch 39.785: composite DROP rules (in-band) ===')
s0 = [L for L in LINES if bands(L) and round(L['pitch'], 3) == 39.785 and L['dec'] == 0]
def drop_eval(pred, ls, label):
    tp = sum(1 for L in ls if pred(L) and L['n'] == -1)
    fn = sum(1 for L in ls if not pred(L) and L['n'] == -1)
    fp = sum(1 for L in ls if pred(L) and L['n'] != -1)
    print(f'  {label}: TP={tp} FN={fn} FP={fp} err={fn+fp} (drops={sum(1 for L in ls if L["n"]==-1)})')
    return fn + fp
drop_eval(lambda L: vp(L) < 0.0932, s0, 'vp<0.0932')
drop_eval(lambda L: vp(L) < 0.0932 and L['k'] % 2 == 0, s0, 'vp<0.0932 & k even')
drop_eval(lambda L: vp(L) < 0.0932 and L['k'] % 2 == 1, s0, 'vp<0.0932 & k odd')
drop_eval(lambda L: L['dvp'] < 0, s0, 'dvp<0')
drop_eval(lambda L: L['dvp'] < 0 and L['k'] % 2 == 0, s0, 'dvp<0 & k even')
drop_eval(lambda L: L['dvp'] < 0 and L['k'] % 2 == 1, s0, 'dvp<0 & k odd')
drop_eval(lambda L: vp(L) < 0.07, s0, 'vp<0.07')
drop_eval(lambda L: vp(L) < 0.07 and L['k'] % 2 == 0, s0, 'vp<0.07 & k even')
drop_eval(lambda L: L['vmod'] < 0.02, s0, 'vmod<0.02')
drop_eval(lambda L: L['vmod'] < 0.02 and L['k'] % 2 == 0, s0, 'vmod<0.02 & k even')
# scan vp threshold x k-parity
print('  scan: vp<T & k even:')
for T in (0.06, 0.07, 0.08, 0.09, 0.0932, 0.10):
    drop_eval(lambda L, T=T: vp(L) < T and L['k'] % 2 == 0, s0, f'  vp<{T} & k even')
print('  scan: vp<T & (k even OR dvp<0):')
for T in (0.07, 0.08, 0.0932):
    drop_eval(lambda L, T=T: vp(L) < T and (L['k'] % 2 == 0 or L['dvp'] < 0), s0, f'  vp<{T} & (even|dvp<0)')
print('  odd-k drops in dec=0 39.785 (vp<=0.0932): what are they?')
for L in s0:
    if L['n'] == -1 and L['k'] % 2 == 1 and vp(L) <= 0.0932:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} dvp={L["dvp"]:.4f} n_prev={L["n_prev"]} la={L["lines_above"]} '
              f'vp0={L["vp_0"]:.4f} vmod0={L["vmod_0"]:.4f}')
print('  even-k floors in dec=0 39.785 (vp<=0.0932): the 3 FPs of (vp & even):')
for L in s0:
    if L['n'] == 0 and L['k'] % 2 == 0 and vp(L) <= 0.0932:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} dvp={L["dvp"]:.4f} n_prev={L["n_prev"]} la={L["lines_above"]} '
              f'vp0={L["vp_0"]:.4f} vmod0={L["vmod_0"]:.4f}')

print('\n=== D3. 20.97 dec=0 non-tab: FPs of vp<0.072 ===')
s20 = [L for L in LINES if bands(L) and round(L['pitch'], 3) == 20.97 and L['dec'] == 0
       and not L['table_above']]
for L in s20:
    if vp(L) < 0.072 and L['n'] != -1:
        print(f'  FP blk{L["block"]} p{L["page"]} k={L["k"]} n={L["n"]:+d} vp={vp(L):.4f} '
              f'vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} n_prev={L["n_prev"]} la={L["lines_above"]} '
              f'dvp={L["dvp"]:.4f} vmod0={L["vmod_0"]:.4f}')
print('  all drops in this cell:')
for L in s20:
    if L['n'] == -1:
        print(f'  DROP blk{L["block"]} p{L["page"]} k={L["k"]} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} n_prev={L["n_prev"]} la={L["lines_above"]} dvp={L["dvp"]:.4f}')

print('\n=== D4. T_chunk interval regression ===')
# for each in-band chunk with both drops and floors, T interval; test f
# candidates on ALL in-band lines (DROP iff bands AND vp < f(chunk))
def line_err(f, ls):
    e = 0
    for L in ls:
        pred = bands(L) and vp(L) < f(L)
        if pred != (L['n'] == -1):
            e += 1
    return e
IB = [L for L in LINES if bands(L)]
IB_ODD = [L for L in IB if L['page'] % 2 == 1]
IB_EVEN = [L for L in IB if L['page'] % 2 == 0]
cands = []
for c in (0.04, 0.05, 0.052, 0.055, 0.06, 0.07, 0.08, 0.0932):
    cands.append((f'vp0+{c}', lambda L, c=c: L['vp_0'] + c))
for c in (0.06, 0.07, 0.08, 0.0835, 0.09, 0.10):
    cands.append((f'vmod0+{c}', lambda L, c=c: L['vmod_0'] + c))
cands.append(('const 0.0932', lambda L: 0.0932))
for name, f in cands:
    print(f'  {name}: all={line_err(f, IB)} odd={line_err(f, IB_ODD)} even={line_err(f, IB_EVEN)}')
print('  per-dec vp0+c (best c per dec, all in-band lines of that dec):')
for d in (-1, 0):
    sub = [L for L in IB if L['dec'] == d]
    best = None
    for ci in range(0, 121):
        c = ci * 0.001
        e = line_err(lambda L, c=c: L['vp_0'] + c, sub)
        if best is None or e < best[1]:
            best = (c, e)
    print(f'    dec={d:+d}: best vp0+c c={best[0]} err={best[1]} (n={len(sub)}, '
          f'drops={sum(1 for L in sub if L["n"]==-1)})')
    # held-out: fit c on odd, test on even and vice versa
    for tr_name, tr, te in [('odd->even', [L for L in sub if L['page'] % 2 == 1],
                             [L for L in sub if L['page'] % 2 == 0]),
                            ('even->odd', [L for L in sub if L['page'] % 2 == 0],
                             [L for L in sub if L['page'] % 2 == 1])]:
        b2 = None
        for ci in range(0, 121):
            c = ci * 0.001
            e = line_err(lambda L, c=c: L['vp_0'] + c, tr)
            if b2 is None or e < b2[1]:
                b2 = (c, e)
        print(f'      {tr_name}: train c={b2[0]} (err {b2[1]}) -> test err='
              f'{line_err(lambda L, c=b2[0]: L["vp_0"] + c, te)}')

print('\n=== D5. sequential +-2 test ===')
# d = n_prev*0.12 + dvmod_k where dvmod_k = vmod_k - vmod_{k-1}; extra step
# iff |d| crosses a multiple of 0.12
for L in LINES:
    if L['n'] in (2, -2):
        ls = by_chunk[(L['page'], L['block'])]
        P = ls[L['k'] - 1]
        d = P['n'] * 0.12 + (L['vmod'] - P['vmod'])
        # Word step for this line vs pitch
        print(f"  blk{L['block']} p{L['page']} k={L['k']} n={L['n']:+d} n_prev={P['n']:+d} "
              f"vmod={L['vmod']:.4f} vmod_prev={P['vmod']:.4f} dvmod={L['vmod']-P['vmod']:+.4f} "
              f"d={d:+.4f} d/0.12={d/0.12:+.3f} phi={L['phi']:.2f} pitch={L['pitch']:.3f} "
              f"dec={L['dec']:+d} la={L['lines_above']}")
print('  first-line +2s (k=0): vmod/phi/vp:')
for L in LINES:
    if L['k'] == 0 and L['n'] == 2:
        print(f"  blk{L['block']} p{L['page']} vmod={L['vmod']:.4f} phi={L['phi']:.2f} "
              f"vp={vp(L):.4f} bold={L['bold']} pitch={L['pitch']:.3f} la={L['lines_above']} "
              f"size={L['size']}")
print('  Word step distribution: s_k - pitch for ALL non-first lines (top values):')
steps = Counter()
for L in NF:
    ls = by_chunk[(L['page'], L['block'])]
    P = ls[L['k'] - 1]
    dvmod = L['vmod'] - P['vmod']
    dn = L['n'] - P['n']
    step = L['pitch'] - dvmod + dn * 0.12  # Word_k - Word_{k-1}... check sign below
    steps[round(step - L['pitch'], 4)] += 1
print('   (step - pitch):', steps.most_common(12))
print('  blk83 full sequence (p18):')
for L in by_chunk.get((18, 83), []):
    P = by_chunk[(18, 83)][L['k'] - 1] if L['k'] > 0 else None
    d = (P['n'] * 0.12 + (L['vmod'] - P['vmod'])) if P else None
    print(f"   k={L['k']} n={L['n']:+d} vmod={L['vmod']:.4f} phi={L['phi']:.2f} vp={vp(L):.4f} "
          f"d={d if d is None else round(d, 4)}")
print('  blk39 full sequence (p12) and blk76 (p18):')
for (pg, blk) in [(12, 39), (18, 76)]:
    for L in by_chunk.get((pg, blk), []):
        P = by_chunk[(pg, blk)][L['k'] - 1] if L['k'] > 0 else None
        d = (P['n'] * 0.12 + (L['vmod'] - P['vmod'])) if P else None
        print(f"   blk{blk} k={L['k']} n={L['n']:+d} vmod={L['vmod']:.4f} phi={L['phi']:.2f} "
              f"vp={vp(L):.4f} d={d if d is None else round(d, 4)}")

print('\n=== D6. late ceilings: discriminator hunt (pitch 39.785, k>=12) ===')
late = [L for L in LINES if round(L['pitch'], 3) == 39.785 and L['k'] >= 12]
print(f'  n={len(late)} ceilings={sum(1 for L in late if L["n"]==1)} '
      f'floors={sum(1 for L in late if L["n"]==0)} drops={sum(1 for L in late if L["n"]==-1)}')
def ceil_eval(pred, ls, label):
    tp = sum(1 for L in ls if pred(L) and L['n'] == 1)
    fn = sum(1 for L in ls if not pred(L) and L['n'] == 1)
    fp = sum(1 for L in ls if pred(L) and L['n'] != 1)
    print(f'  {label}: TP={tp} FN={fn} FP={fp}')
    return tp, fn, fp
ceil_eval(lambda L: L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0, late,
          'k even & vp>0.17 & la=0 (late only)')
ceil_eval(lambda L: L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0,
          [L for L in LINES if L['k'] > 0], 'same rule, all non-first lines')
ceil_eval(lambda L: L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0,
          LINES, 'same rule, all lines')
print('  late ceilings with n_lines / is_last:')
for L in late:
    if L['n'] == 1:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]}/{L["n_lines"]} is_last={L["is_last"]} '
              f'vp={vp(L):.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} dec={L["dec"]:+d} '
              f'la={L["lines_above"]} n_prev={L["n_prev"]}')
print('  late floors with la=0, k even, vp>0.17 (FPs of that rule):')
for L in late:
    if L['n'] != 1 and L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]}/{L["n_lines"]} n={L["n"]:+d} '
              f'vp={vp(L):.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} dec={L["dec"]:+d} '
              f'n_prev={L["n_prev"]} is_last={L["is_last"]}')

print('\n=== D7. full per-line rule assembly ===')
# DROP side (in-band lines only; out-of-band lines never drop):
#   20.97 dec=-1 tab: vp < 0.13
#   20.97 dec=-1 non-tab: vp < 0.061
#   20.97 dec=0 non-tab: vp < 0.072
#   20.97 dec=0 tab: vp < 0.13 (same as dec=-1 tab? blk251 k2 0.1092, k3 0.0793)
#   39.785 dec=-1: dvp < 0.052
#   39.785 dec=0: vp < 0.0932 & k even  (best composite found in D2; verify)
#   other pitches: vp < 0.0932 (fallback)
# CEILING side (non-first lines; first lines use r41b package):
#   G5: pitch_mod <= 0.0421 & vp > 0.0932
#   R1-analog: bold & vmod > 0.0325 & (phi > 0.035 | la <= 1)
#   late: k even & vp > 0.17 & la == 0   (only evaluated on pitch 39.785?)
#   (drop takes precedence: a line cannot both drop and ceiling)
def drop_rule(L):
    if not bands(L):
        return False
    p = round(L['pitch'], 3)
    if p == 20.97:
        if L['table_above']:
            return vp(L) < 0.13
        if L['dec'] == -1:
            return vp(L) < 0.061
        return vp(L) < 0.072
    if p == 39.785:
        if L['dec'] == -1:
            return L['dvp'] < 0.052
        if L['dec'] == 0:
            return vp(L) < 0.0932 and L['k'] % 2 == 0
        return False
    return vp(L) < 0.0932
def ceil_rule(L):
    if L['pitch_mod'] <= 0.0421 and vp(L) > 0.0932:
        return True
    if L['bold'] and L['vmod'] > 0.0325 and (L['phi'] > 0.035 or L['lines_above'] <= 1):
        return True
    if L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0:
        return True
    return False
def full_rule(L):
    if L['k'] == 0:
        return None  # first lines: r41b package
    if drop_rule(L):
        return -1
    if ceil_rule(L):
        return 1
    return 0
for name, ls in [('all non-first', NF),
                 ('odd pages non-first', [L for L in NF if L['page'] % 2 == 1]),
                 ('even pages non-first', [L for L in NF if L['page'] % 2 == 0])]:
    ok = sum(1 for L in ls if full_rule(L) == L['n'])
    print(f'  {name}: exact {ok}/{len(ls)} = {ok/len(ls):.4f}')
    print(f'    confusion true->pred: ' +
          str({t: {p: sum(1 for L in ls if L['n'] == t and full_rule(L) == p)
                   for p in (-1, 0, 1)} for t in (-2, -1, 0, 1, 2) if any(L['n'] == t for L in ls)}))
print('  projected total with r41b first lines (255/275): '
      f'{255 + sum(1 for L in NF if full_rule(L) == L["n"])}/1089')
print('  vs tree projection 1003/1089; vs r41b-per-chunk 771/1089; vs r61 630/1089')
print('  first-line check: does the DROP rule alone beat r41b first lines? (informational)')
F0 = [L for L in LINES if L['k'] == 0]
ok_f0 = sum(1 for L in F0 if (drop_rule(L) and L['n'] == -1) or
            (not drop_rule(L) and ceil_rule(L) and L['n'] == 1) or
            (not drop_rule(L) and not ceil_rule(L) and L['n'] == 0))
print(f'    full rule applied to first lines: {ok_f0}/275 exact (r41b package: 255/275)')
