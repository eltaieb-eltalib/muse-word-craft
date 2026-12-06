#!/usr/bin/env python3
"""Round 44 part B — dec/la/pitch gates: tree errors + the k-parity signal.

Round 43's fitted tree (closed form, r43h H2) has 66 train errors on
non-first lines: 41 missed drops, 14 missed ceilings, rest FPs.
This script:
  B1. Enumerates the tree-rule errors on non-first lines, by pitch/dec.
  B2. Tests the k-parity signal spotted in r44a: at fixed vmod_phi above
      the threshold, even-k lines drop and odd-k lines floor (dec=-1
      chunks, pitch 39.785). Cross-tabs: (dec, k%2, vp-band) -> drop rate;
      (n_prev, vp-band) -> drop rate.
  B3. The 20.970 dec=0 later-line drops (blk260 lines 1,5): what
      distinguishes them from floors in the same subset?
  B4. Optimal DROP threshold per dec value (in-band lines).
  B5. Does dec=-1 + bands imply drop? (chunk-level stickiness)
"""
import json
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r44-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r44-scratch/features43.json'))
EXK = {(r['page'], r['block']): r for r in EX}

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)

def vp(L):
    return L['vmod'] + L['phi']

def tree_rule(L):
    if vp(L) <= 0.0932:
        if L['dec'] == -1:
            return -1
        if L['lines_above'] <= 0.5:
            return -1 if L['vmod'] <= 0.0188 else 0
        return 0 if L['pitch'] <= 35.1885 else -1
    return 1 if L['pitch_mod'] <= 0.0421 else 0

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
    L['phi_0'] = ls[0]['phi']
    L['is_cont'] = 1 if EXK[(L['page'], L['block'])]['is_continuation'] else 0

NF = [L for L in LINES if L['k'] > 0]
print('=== B1. tree-rule errors on non-first lines ===')
errs = [L for L in NF if tree_rule(L) != L['n']]
print(f'errors: {len(errs)}/{len(NF)}')
print('  by true n:', Counter(L['n'] for L in errs))
print('  by pitch:', Counter(round(L['pitch'], 3) for L in errs))
print('  by dec:', Counter(L['dec'] for L in errs))
miss_drop = [L for L in errs if L['n'] == -1]
miss_ceil = [L for L in errs if L['n'] == 1]
fp = [L for L in errs if L['n'] == 0]
print(f'  missed drops: {len(miss_drop)}; missed ceilings: {len(miss_ceil)}; '
      f'false moves (true 0): {len(fp)}')
print('  missed drops by pitch:', Counter(round(L['pitch'], 3) for L in miss_drop),
      ' by dec:', Counter(L['dec'] for L in miss_drop))
print('  missed ceilings by pitch:', Counter(round(L['pitch'], 3) for L in miss_ceil),
      ' by dec:', Counter(L['dec'] for L in miss_ceil),
      ' bold:', Counter(L['bold'] for L in miss_ceil),
      ' phi:', Counter(L['phi'] for L in miss_ceil))
print('  false moves by pitch:', Counter(round(L['pitch'], 3) for L in fp),
      ' pred:', Counter(tree_rule(L) for L in fp))

print('\n=== B2. k-parity / n_prev cross-tabs (in-band lines, pitch 39.785) ===')
sub = [L for L in LINES if bands(L) and round(L['pitch'], 3) == 39.785]
def rate(ls):
    if not ls: return '  n=0'
    d = sum(1 for L in ls if L['n'] == -1)
    return f'  n={len(ls)} drop={d} ({100.0*d/len(ls):.0f}%)'
print('  dec=-1, vp>0.0932, by k parity:')
for par in (0, 1):
    print(f'    k%2={par}:', rate([L for L in sub if L['dec'] == -1 and vp(L) > 0.0932 and L['k'] % 2 == par]))
print('  dec=-1, vp>0.0932, by n_prev:')
for np_ in (-1, 0, 1):
    print(f'    n_prev={np_:+d}:', rate([L for L in sub if L['dec'] == -1 and vp(L) > 0.0932 and L['n_prev'] == np_]))
print('  dec=-1, vp<=0.0932, by k parity:')
for par in (0, 1):
    print(f'    k%2={par}:', rate([L for L in sub if L['dec'] == -1 and vp(L) <= 0.0932 and L['k'] % 2 == par]))
print('  dec=0, vp>0.0932, by k parity:')
for par in (0, 1):
    print(f'    k%2={par}:', rate([L for L in sub if L['dec'] == 0 and vp(L) > 0.0932 and L['k'] % 2 == par]))
print('  dec=0, vp<=0.0932, by k parity:')
for par in (0, 1):
    print(f'    k%2={par}:', rate([L for L in sub if L['dec'] == 0 and vp(L) <= 0.0932 and L['k'] % 2 == par]))
print('  dec=0, ALL vp, by n_prev:')
for np_ in (-1, 0, 1):
    print(f'    n_prev={np_:+d}:', rate([L for L in sub if L['dec'] == 0 and L['n_prev'] == np_]))
print('  dec=0, vp<=0.0932, by n_prev:')
for np_ in (-1, 0, 1):
    print(f'    n_prev={np_:+d}:', rate([L for L in sub if L['dec'] == 0 and vp(L) <= 0.0932 and L['n_prev'] == np_]))
print('  ALL dec, vp>0.0932, by n_prev:')
for np_ in (-1, 0, 1):
    print(f'    n_prev={np_:+d}:', rate([L for L in sub if vp(L) > 0.0932 and L['n_prev'] == np_]))
print('  ALL dec, vp<=0.0932, by n_prev:')
for np_ in (-1, 0, 1):
    print(f'    n_prev={np_:+d}:', rate([L for L in sub if vp(L) <= 0.0932 and L['n_prev'] == np_]))

print('\n=== B2b. n-sequences of the big dec=-1 chunks (pitch 39.785) ===')
for (pg, blk) in [(29, 117), (26, 110), (33, 123), (42, 135), (46, 142), (69, 171), (74, 177), (55, 152), (73, 175)]:
    ls = by_chunk.get((pg, blk), [])
    if not ls: continue
    print(f'  blk{blk} p{pg} dec={ls[0]["dec"]:+d} vmod0={ls[0]["vmod"]:.4f} la={ls[0]["lines_above"]}:')
    print('    k : ' + ' '.join(f'{L["k"]:>6d}' for L in ls))
    print('    n : ' + ' '.join(f'{L["n"]:>+6d}' for L in ls))
    print('    vp: ' + ' '.join(f'{vp(L):6.3f}' for L in ls))

print('\n=== B3. pitch 20.970, dec=0, non-first lines: drops vs floors ===')
sub20 = [L for L in NF if round(L['pitch'], 3) == 20.97 and L['dec'] == 0]
print(f'  n={len(sub20)} drops={sum(1 for L in sub20 if L["n"]==-1)} '
      f'floors={sum(1 for L in sub20 if L["n"]==0)} ceilings={sum(1 for L in sub20 if L["n"]==1)}')
print('  drops:')
for L in sub20:
    if L['n'] == -1:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} n_prev={L["n_prev"]} la={L["lines_above"]} tab={L["table_above"]} '
              f'vmod0={L["vmod_0"]:.4f} is_cont={L["is_cont"]} bands={bands(L)}')
print('  floors with vp<=0.0932 (would-be FPs of the threshold rule):')
for L in sub20:
    if L['n'] == 0 and bands(L) and vp(L) <= 0.0932:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} n_prev={L["n_prev"]} la={L["lines_above"]} tab={L["table_above"]} '
              f'vmod0={L["vmod_0"]:.4f} is_cont={L["is_cont"]}')

print('\n=== B4. optimal DROP threshold per dec (in-band lines) ===')
def best_T(ls, lo=0.06, hi=0.13, step=0.001):
    best = None
    T = lo
    while T <= hi + 1e-9:
        tp = sum(1 for L in ls if bands(L) and vp(L) < T and L['n'] == -1)
        fn = sum(1 for L in ls if not (bands(L) and vp(L) < T) and L['n'] == -1)
        fp = sum(1 for L in ls if bands(L) and vp(L) < T and L['n'] != -1)
        e = fn + fp
        if best is None or e < best[1]:
            best = (round(T, 4), e)
        T += step
    return best
for d in (-1, 0, 1, 2):
    s = [L for L in LINES if bands(L) and L['dec'] == d]
    if s:
        print(f'  dec={d:+d}: n={len(s)} drops={sum(1 for L in s if L["n"]==-1)} best T={best_T(s)} '
              f'err@0.0932: ', end='')
        tp = sum(1 for L in s if vp(L) < 0.0932 and L['n'] == -1)
        fn = sum(1 for L in s if not (vp(L) < 0.0932) and L['n'] == -1)
        fp = sum(1 for L in s if vp(L) < 0.0932 and L['n'] != -1)
        print(f'{fn+fp} (FN={fn} FP={fp})')

print('\n=== B5. dec=-1 + bands: drop rate (chunk stickiness) ===')
for d in (-1, 0, 1):
    s = [L for L in LINES if bands(L) and L['dec'] == d]
    c = Counter(L['n'] for L in s)
    print(f'  dec={d:+d}: n={len(s)} {dict(c)}')
print('  dec=-1 + bands, non-first only:')
s = [L for L in NF if bands(L) and L['dec'] == -1]
print(f'    n={len(s)} {dict(Counter(L["n"] for L in s))}')
print('  dec=-1 + bands, non-first, vp>0.0932 (the FN zone):')
s = [L for L in NF if bands(L) and L['dec'] == -1 and vp(L) > 0.0932]
print(f'    n={len(s)} {dict(Counter(L["n"] for L in s))}  k parity: '
      f'{Counter(L["k"] % 2 for L in s if L["n"] == -1)} drops-even vs '
      f'{Counter(L["k"] % 2 for L in s if L["n"] == 0)} floors')
print('  dec=0 + bands, non-first, vp<=0.0932 (the FP zone):')
s = [L for L in NF if bands(L) and L['dec'] == 0 and vp(L) <= 0.0932]
print(f'    n={len(s)} {dict(Counter(L["n"] for L in s))}')

print('\n=== B6. missed ceilings detail ===')
for L in miss_ceil:
    print(f'  blk{L["block"]} p{L["page"]} k={L["k"]} n=+1 vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
          f'vp={vp(L):.4f} bold={L["bold"]} pitch={L["pitch"]:.3f} pitch_mod={L["pitch_mod"]:.3f} '
          f'dec={L["dec"]:+d} n_prev={L["n_prev"]} la={L["lines_above"]} size={L["size"]} '
          f'tree_pred={tree_rule(L)}')
print('  missed drops detail (all 41):')
for L in miss_drop:
    print(f'  blk{L["block"]} p{L["page"]} k={L["k"]} n=-1 vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
          f'vp={vp(L):.4f} bold={L["bold"]} pitch={L["pitch"]:.3f} dec={L["dec"]:+d} '
          f'n_prev={L["n_prev"]} la={L["lines_above"]} tab={L["table_above"]} '
          f'vmod0={L["vmod_0"]:.4f} tree_pred={tree_rule(L)}')
