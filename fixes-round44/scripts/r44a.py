#!/usr/bin/env python3
"""Round 44 part A — vmod_phi DROP threshold stability.

vmod_phi = vmod + phi = ideal's offset from the nearest lower multiple of
0.12 on the ABSOLUTE grid. Round 43 found DROP iff bands AND vmod_phi <
0.0932 gives err 119/1089 (vs 149 for the old vmod+phi-gate form).
Questions:
  A1. Is 0.0932 a real boundary (a gap in the data) or a fitted edge?
  A2. Is the optimal threshold stable across held-out splits (odd/even
      pages, and odd->even / even->odd both ways)?
  A3. Does the optimal threshold depend on pitch (39.785 vs 20.970 vs rest)?
  A4. Does the threshold depend on phi (is vmod_phi really the right
      single variable, or is the edge at different vmod_phi per phi)?
"""
import json
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r44-scratch/lines43.json'))

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)

def vp(L):
    return L['vmod'] + L['phi']

def conf_drop(ls, T):
    tp = sum(1 for L in ls if bands(L) and vp(L) < T and L['n'] == -1)
    fn = sum(1 for L in ls if not (bands(L) and vp(L) < T) and L['n'] == -1)
    fp = sum(1 for L in ls if bands(L) and vp(L) < T and L['n'] != -1)
    return tp, fn, fp, fn + fp

def best_T(ls, lo=0.06, hi=0.13, step=0.001):
    best = None
    T = lo
    while T <= hi + 1e-9:
        e = conf_drop(ls, T)[3]
        if best is None or e < best[1]:
            best = (round(T, 4), e)
        T += step
    return best

ALL = LINES
ODD = [L for L in LINES if L['page'] % 2 == 1]
EVEN = [L for L in LINES if L['page'] % 2 == 0]
NF = [L for L in LINES if L['k'] > 0]
F0 = [L for L in LINES if L['k'] == 0]

print('=== A1. threshold scan, all lines ===')
for T in (0.08, 0.085, 0.09, 0.092, 0.093, 0.0932, 0.094, 0.095, 0.096, 0.10, 0.11):
    tp, fn, fp, e = conf_drop(ALL, T)
    print(f'  T={T:.4f}: TP={tp} FN={fn} FP={fp} err={e}')
print('  best T (all):', best_T(ALL))
print('  best T (odd pages):', best_T(ODD), ' err@0.0932 on odd:', conf_drop(ODD, 0.0932)[3])
print('  best T (even pages):', best_T(EVEN), ' err@0.0932 on even:', conf_drop(EVEN, 0.0932)[3])
print('  best T (non-first):', best_T(NF), ' err@0.0932 non-first:', conf_drop(NF, 0.0932)[3])
print('  best T (first):', best_T(F0), ' err@0.0932 first:', conf_drop(F0, 0.0932)[3])

print('\n=== A2. cross-split stability ===')
for name, train, test in [('odd->even', ODD, EVEN), ('even->odd', EVEN, ODD)]:
    bt, be = best_T(train)
    print(f'  {name}: best train T={bt} (err {be}); that T on test: err={conf_drop(test, bt)[3]}; '
          f'T=0.0932 on test: err={conf_drop(test, 0.0932)[3]}; best test T={best_T(test)}')
    # error curve flatness on test: err at T in [bt-0.005, bt+0.005]
    errs = [(round(bt + d, 4), conf_drop(test, bt + d)[3]) for d in (-0.005, -0.002, 0.0, 0.002, 0.005)]
    print(f'    test err vs T offset: {errs}')

print('\n=== A1b. is there a GAP at the edge? sorted vmod_phi in bands, [0.07, 0.12] ===')
inband = [L for L in ALL if bands(L)]
vals = sorted((round(vp(L), 4), L['n'], L['block'], L['page'], L['k']) for L in inband
              if 0.07 <= vp(L) <= 0.12)
for v, n, b, p, k in vals:
    print(f'  vp={v:.4f} n={n:+d} blk{b} p{p} k={k}')
print('  count in [0.07,0.12]:', len(vals),
      ' drops:', sum(1 for v, n, *_ in vals if n == -1),
      ' floors:', sum(1 for v, n, *_ in vals if n == 0),
      ' ceilings:', sum(1 for v, n, *_ in vals if n == 1))
# largest gap between consecutive drop/floor values straddling the boundary
drops = sorted(vp(L) for L in inband if L['n'] == -1)
floors = sorted(vp(L) for L in inband if L['n'] == 0)
print('  max drop vmod_phi (in bands):', max(drops))
print('  min floor vmod_phi (in bands):', min(floors))
print('  drops above 0.0932:', [(round(v, 4)) for v in drops if v >= 0.0932])
print('  floors below 0.0932:', sorted(round(v, 4) for v in floors if v < 0.0932))

print('\n=== A3. optimal T per pitch (in-band lines) ===')
for p in sorted(set(round(L['pitch'], 3) for L in inband)):
    sub = [L for L in inband if round(L['pitch'], 3) == p]
    nd = sum(1 for L in sub if L['n'] == -1)
    print(f'  pitch {p}: n={len(sub)} drops={nd} best T={best_T(sub)} err@0.0932={conf_drop(sub, 0.0932)[3]}')

print('\n=== A4. edge per phi value (in-band lines) ===')
for ph in sorted(set(L['phi'] for L in inband)):
    sub = [L for L in inband if L['phi'] == ph]
    d = sorted(vp(L) for L in sub if L['n'] == -1)
    f = sorted(vp(L) for L in sub if L['n'] == 0)
    c = sorted(vp(L) for L in sub if L['n'] == 1)
    print(f'  phi={ph:.2f}: n={len(sub)} drops={len(d)} max_drop_vp={max(d) if d else None} '
          f'min_floor_vp={min(f) if f else None} best_T={best_T(sub)}')
    if d and f:
        print(f'      drops vp: {[round(x,4) for x in d]}')
        print(f'      floors vp < 0.12: {[round(x,4) for x in f if x < 0.12]}')

print('\n=== A5. what are the 82 FPs and 37 FNs at T=0.0932? ===')
print('  FPs (rule says drop, Word does not drop): by pitch/dec:')
fp = [L for L in ALL if bands(L) and vp(L) < 0.0932 and L['n'] != -1]
print('   pitch:', Counter(round(L['pitch'], 3) for L in fp),
      ' n:', Counter(L['n'] for L in fp), ' dec:', Counter(L['dec'] for L in fp),
      ' k=0:', sum(1 for L in fp if L['k'] == 0))
print('  FNs (Word drops, rule says floor): by pitch/dec:')
fn = [L for L in ALL if not (bands(L) and vp(L) < 0.0932) and L['n'] == -1]
print('   pitch:', Counter(round(L['pitch'], 3) for L in fn),
      ' bands=False:', sum(1 for L in fn if not bands(L)),
      ' dec:', Counter(L['dec'] for L in fn),
      ' k=0:', sum(1 for L in fn if L['k'] == 0))
print('  FNs with bands=True (vmod_phi >= 0.0932):')
for L in fn:
    if bands(L):
        print(f'   blk{L["block"]} p{L["page"]} k={L["k"]} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} pitch={L["pitch"]:.3f} dec={L["dec"]:+d} la={L["lines_above"]} '
              f'tab={L["table_above"]}')
print('  FNs with bands=False (which band fails?):')
for L in fn:
    if not bands(L):
        print(f'   blk{L["block"]} p{L["page"]} k={L["k"]} vp={vp(L):.4f} pitch_mod={L["pitch_mod"]:.3f} '
              f'asc_mod={L["asc_mod"]:.3f} desc_mod={L["desc_mod"]:.3f} pitch={L["pitch"]:.3f} '
              f'dec={L["dec"]:+d}')
