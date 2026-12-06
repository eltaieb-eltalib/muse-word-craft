#!/usr/bin/env python3
"""Round 44 part I — final: la-vs-is_cont gate disambiguation, clean-scope
v3.1 (phantom blk83 k3 excluded), v3.1-vs-r61 regression count (ship-gate
evidence), per-page error map.

I1. The 30 (la=0, is_cont=0) fresh-top chunks: do the la-gate and the
    is_cont-gate disagree on any of their lines in the 39.785 cells?
I2. v3.1 on the clean scope (1088 lines: phantom (18,83,3) excluded).
I3. v3.1 vs r61 per-line: lines fixed / lines regressed.
I4. Per-page error map.
"""
import json
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r45-scratch/lines45.json'))
EX = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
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
    L['vp_0'] = vp(ls[0])
    L['dvp'] = vp(L) - L['vp_0']
    L['is_cont'] = 1 if EXK[(L['page'], L['block'])]['is_continuation'] else 0

PHANTOM = (18, 83, 3)
CLEAN = [L for L in LINES if (L['page'], L['block'], L['k']) != PHANTOM]
NF = [L for L in CLEAN if L['k'] > 0]

print('=== I1. la-gate vs is_cont-gate on fresh-top chunks ===')
fresh_top = [(pg, blk) for (pg, blk), r in EXK.items()
             if r['lines_above'] == 0 and not r['is_continuation']]
print(f'  fresh-top chunks (la=0, is_cont=0): {len(fresh_top)}')
print('  their (dec, pitch):', Counter((EXK[k]['dec'], round(EXK[k]['pitch_ex'], 3)) for k in fresh_top))
# dec=-1 39.785: la-rule branch (dvp<0.058) vs is_cont-rule branch (vp<0.095)
cell = [L for L in LINES if round(L['pitch'], 3) == 39.785 and L['dec'] == -1 and bands(L)]
for name, rule in [
    ('la-rule', lambda L: (L['lines_above'] == 0 and L['dvp'] < 0.058) or
                          (L['lines_above'] > 0 and vp(L) < 0.095)),
    ('is_cont-rule', lambda L: (L['is_cont'] == 1 and L['dvp'] < 0.058) or
                               (L['is_cont'] == 0 and vp(L) < 0.095))]:
    tp = sum(1 for L in cell if rule(L) and L['n'] == -1)
    fn = sum(1 for L in cell if not rule(L) and L['n'] == -1)
    fp = sum(1 for L in cell if rule(L) and L['n'] != -1)
    print(f'  dec=-1 39.785 {name}: TP={tp} FN={fn} FP={fp}')
dis = [L for L in cell if ((L['lines_above'] == 0 and L['dvp'] < 0.058) or
                            (L['lines_above'] > 0 and vp(L) < 0.095)) !=
                           ((L['is_cont'] == 1 and L['dvp'] < 0.058) or
                            (L['is_cont'] == 0 and vp(L) < 0.095))]
print(f'  lines where the two gates disagree in dec=-1 39.785: {len(dis)}')
for L in dis:
    print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} n={L["n"]:+d} vp={vp(L):.4f} dvp={L["dvp"]:.4f} '
          f'la={L["lines_above"]} is_cont={L["is_cont"]}')
# dec=0 odd-k gate: la>=1 vs is_cont==0
cell0 = [L for L in LINES if round(L['pitch'], 3) == 39.785 and L['dec'] == 0 and bands(L) and L['k'] % 2 == 1]
for name, rule in [
    ('la-rule', lambda L: L['lines_above'] >= 1 and L['dvp'] < -0.04 and vp(L) < 0.095),
    ('is_cont-rule', lambda L: L['is_cont'] == 0 and L['dvp'] < -0.04 and vp(L) < 0.095)]:
    tp = sum(1 for L in cell0 if rule(L) and L['n'] == -1)
    fn = sum(1 for L in cell0 if not rule(L) and L['n'] == -1)
    fp = sum(1 for L in cell0 if rule(L) and L['n'] != -1)
    print(f'  dec=0 39.785 odd-k {name}: TP={tp} FN={fn} FP={fp}')
dis0 = [L for L in cell0 if (L['lines_above'] >= 1 and L['dvp'] < -0.04 and vp(L) < 0.095) !=
                               (L['is_cont'] == 0 and L['dvp'] < -0.04 and vp(L) < 0.095)]
print(f'  odd-k lines where the two gates disagree: {len(dis0)}')

print('\n=== I2. v3.1 on the clean scope (1088 lines) ===')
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
def full_rule(L):
    if L['k'] == 0:
        return None
    if drop_rule(L):
        return -1
    if ceil_rule(L):
        return 1
    return 0
for name, ls in [('all non-first (clean)', NF),
                 ('odd pages', [L for L in NF if L['page'] % 2 == 1]),
                 ('even pages', [L for L in NF if L['page'] % 2 == 0])]:
    ok = sum(1 for L in ls if full_rule(L) == L['n'])
    print(f'  {name}: exact {ok}/{len(ls)} = {ok/len(ls):.4f}')
print(f'  projected total with r41b first lines (255/275): '
      f'{255 + sum(1 for L in NF if full_rule(L) == L["n"])}/{len(CLEAN)}')
print('  v3.1 errors (clean scope):')
for L in NF:
    if full_rule(L) != L['n']:
        print(f'    true {L["n"]:+d} pred {full_rule(L):+d} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'pitch={L["pitch"]:.3f} bold={L["bold"]} dec={L["dec"]:+d} vp={vp(L):.4f} '
              f'dvp={L["dvp"]:.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} la={L["lines_above"]} '
              f'n_prev={L["n_prev"]} bands={bands(L)}')

print('\n=== I3. v3.1 vs r61 per-line (ship-gate evidence) ===')
# r61 per-chunk: every line in a chunk gets dec (the chunk first-line n)
fixed = regressed = 0
for L in NF:
    r61 = L['dec']
    v31 = full_rule(L)
    if v31 == L['n'] and r61 != L['n']:
        fixed += 1
    if v31 != L['n'] and r61 == L['n']:
        regressed += 1
        print(f'  REGRESSED vs r61: blk{L["block"]} p{L["page"]} k={L["k"]} true {L["n"]:+d} '
              f'r61 {r61:+d} v3.1 {v31:+d} pitch={L["pitch"]:.3f} bold={L["bold"]}')
print(f'  lines fixed vs r61: {fixed}; lines regressed vs r61: {regressed}')
print(f'  r61 non-first exact (clean): {sum(1 for L in NF if L["dec"] == L["n"])}/{len(NF)}')

print('\n=== I4. per-page error map (v3.1, clean scope) ===')
print(' ', sorted(Counter(L['page'] for L in NF if full_rule(L) != L['n']).items()))
print('  pages with v3.1 errors:', sorted(set(L['page'] for L in NF if full_rule(L) != L['n'])))
