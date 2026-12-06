#!/usr/bin/env python3
"""Round 44 part F — la gate for dec=0, Model A delta by (dec, la),
blk83/blk76 forensics (fixed tm keys), and the reassembled full rule v2
with held-out evaluation.

F1. Model A per-chunk delta intervals: midpoint distribution by dec / la.
F2. dec=0 pitch 39.785: (dvp<-0.04 & vp<0.0932 & la>=1) errors; even-k
    drops' la values; is the la gate clean?
F3. blk83/blk76/blk39 forensics with correct tm_table keys.
F4. Full rule v2 assembly + train / odd / even evaluation.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r44-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r44-scratch/features43.json'))
EXK = {(r['page'], r['block']): r for r in EX}
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}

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
    L['is_cont'] = 1 if EXK[(L['page'], L['block'])]['is_continuation'] else 0
    L['n_lines'] = EXK[(L['page'], L['block'])]['n_lines_chunk']
    L['is_last'] = 1 if L['k'] == L['n_lines'] - 1 else 0

NF = [L for L in LINES if L['k'] > 0]
IB = [L for L in LINES if bands(L)]

print('=== F1. Model A (round) per-chunk delta intervals by dec / la ===')
def modelA_interval(ls):
    lo, hi = -1.0, 1.0
    for L in ls[1:]:
        k = L['k']
        e = L['n'] - ls[0]['n']
        dvm = L['vmod'] - ls[0]['vmod']
        a, b = (e - 0.5) * 0.12 - dvm, (e + 0.5) * 0.12 - dvm
        lo = max(lo, a / k)
        hi = min(hi, b / k)
    return lo, hi
groups = defaultdict(list)
for key, ls in sorted(by_chunk.items()):
    if len(ls) < 2:
        continue
    lo, hi = modelA_interval(ls)
    if lo < hi:
        mid = (lo + hi) / 2
        groups[('dec', ls[0]['dec'])].append(mid)
        groups[('la0', 1 if ls[0]['lines_above'] == 0 else 0)].append(mid)
        groups[('dec+la', ls[0]['dec'], 1 if ls[0]['lines_above'] == 0 else 0)].append(mid)
        groups[('pitch', round(ls[0]['pitch'], 3))].append(mid)
for name in sorted(groups, key=str):
    v = sorted(groups[name])
    n = len(v)
    print(f'  {name}: n={n} median={v[n//2]:+.4f} min={v[0]:+.4f} max={v[-1]:+.4f} '
          f'q25={v[n//4]:+.4f} q75={v[3*n//4]:+.4f}')
print('  chunks with NO Model-A-round interval, by dec:',
      Counter(by_chunk[k][0]['dec'] for k in by_chunk
              if len(by_chunk[k]) >= 2 and modelA_interval(by_chunk[k])[0] >= modelA_interval(by_chunk[k])[1]))
print('  chunks with NO interval, by la0:',
      Counter(1 if by_chunk[k][0]['lines_above'] == 0 else 0 for k in by_chunk
              if len(by_chunk[k]) >= 2 and modelA_interval(by_chunk[k])[0] >= modelA_interval(by_chunk[k])[1]))

print('\n=== F2. dec=0 pitch 39.785: the la gate ===')
s0 = [L for L in IB if round(L['pitch'], 3) == 39.785 and L['dec'] == 0]
def drop_err(pred, ls):
    tp = sum(1 for L in ls if pred(L) and L['n'] == -1)
    fn = sum(1 for L in ls if not pred(L) and L['n'] == -1)
    fp = sum(1 for L in ls if pred(L) and L['n'] != -1)
    return tp, fn, fp, fn + fp
print('  even-k drops: la distribution:',
      Counter(L['lines_above'] for L in s0 if L['n'] == -1 and L['k'] % 2 == 0))
print('  ALL dec=0 drops: la==0 count:',
      sum(1 for L in s0 if L['n'] == -1 and L['lines_above'] == 0),
      ' of', sum(1 for L in s0 if L['n'] == -1))
print('  (dvp<-0.04 & vp<0.0932 & la>=1):', drop_err(
    lambda L: L['dvp'] < -0.04 and vp(L) < 0.0932 and L['lines_above'] >= 1, s0))
print('    odd pages:', drop_err(
    lambda L: L['dvp'] < -0.04 and vp(L) < 0.0932 and L['lines_above'] >= 1,
    [L for L in s0 if L['page'] % 2 == 1]))
print('    even pages:', drop_err(
    lambda L: L['dvp'] < -0.04 and vp(L) < 0.0932 and L['lines_above'] >= 1,
    [L for L in s0 if L['page'] % 2 == 0]))
print('  (dvp<-0.04 & vp<0.0932 & la>=1) errors:')
for L in s0:
    pred = L['dvp'] < -0.04 and vp(L) < 0.0932 and L['lines_above'] >= 1
    if pred != (L['n'] == -1):
        print(f'    {"FN" if L["n"]==-1 else "FP"} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'n={L["n"]:+d} dvp={L["dvp"]:.4f} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} la={L["lines_above"]} is_cont={L["is_cont"]} n_prev={L["n_prev"]}')
print('  same rule WITHOUT the vp gate (dvp<-0.04 & la>=1):',
      drop_err(lambda L: L['dvp'] < -0.04 and L['lines_above'] >= 1, s0))
print('  same rule WITHOUT the dvp gate (vp<0.0932 & la>=1):',
      drop_err(lambda L: vp(L) < 0.0932 and L['lines_above'] >= 1, s0))
print('  dec=0 drops with la==0 (any pitch, in-band):')
for L in IB:
    if L['dec'] == 0 and L['n'] == -1 and L['lines_above'] == 0:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} pitch={L["pitch"]:.3f} '
              f'vp={vp(L):.4f} dvp={L["dvp"]:.4f} tab={L["table_above"]}')

print('\n=== F3. blk83 / blk76 / blk39 forensics ===')
for (pg, blk) in [(18, 83), (18, 76), (12, 39), (18, 77)]:
    t = TMK.get((pg, blk))
    r = EXK.get((pg, blk))
    ls = by_chunk.get((pg, blk), [])
    print(f'  blk{blk} p{pg}: kind={t.get("kind") if t else "?"} '
          f'text={t.get("text", "?")[:60]!r} lines(wc)={t.get("lines") if t else "?"} '
          f'tm_nmatched={t.get("tm_nmatched") if t else "?"} match={t.get("match") if t else "?"} '
          f'anchor_y={t.get("anchor_y") if t else "?"} y={t.get("y") if t else "?"} '
          f'drift={t.get("drift") if t else "?"} carry={t.get("carry") if t else "?"} '
          f'at_top={t.get("at_top") if t else "?"}')
    print(f'    tm_dys={t.get("tm_dys") if t else "?"} tm_dy={t.get("tm_dy") if t else "?"} '
          f'tm_anchor_err={t.get("tm_anchor_err") if t else "?"}')
    for L in ls:
        print(f'    k={L["k"]} n={L["n"]:+d} is_last={L["is_last"]} n_lines={L["n_lines"]} '
              f'vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} vp={vp(L):.4f} bands={bands(L)}')

print('\n=== F4. full rule v2 assembly ===')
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
            return L['dvp'] < -0.04 and vp(L) < 0.0932 and L['lines_above'] >= 1
        return False
    return vp(L) < 0.0932
def ceil_rule(L):
    if L['pitch_mod'] <= 0.0421 and vp(L) > 0.0932:
        return True
    if L['bold'] and L['vmod'] > 0.0325 and (L['phi'] > 0.035 or L['lines_above'] <= 1):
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
for name, ls in [('all non-first', NF),
                 ('odd pages non-first', [L for L in NF if L['page'] % 2 == 1]),
                 ('even pages non-first', [L for L in NF if L['page'] % 2 == 0])]:
    ok = sum(1 for L in ls if full_rule(L) == L['n'])
    print(f'  {name}: exact {ok}/{len(ls)} = {ok/len(ls):.4f}')
    conf = {}
    for t in (-2, -1, 0, 1, 2):
        sub = [L for L in ls if L['n'] == t]
        if sub:
            conf[t] = {p: sum(1 for L in sub if full_rule(L) == p) for p in (-1, 0, 1)}
    print(f'    confusion: {conf}')
print(f'  projected total with r41b first lines (255/275): '
      f'{255 + sum(1 for L in NF if full_rule(L) == L["n"])}/1089')
print('  v2 errors on non-first lines (by category):')
errs = [L for L in NF if full_rule(L) != L['n']]
print('   by true n:', Counter(L['n'] for L in errs),
      ' by pitch:', Counter(round(L['pitch'], 3) for L in errs),
      ' by dec:', Counter(L['dec'] for L in errs))
print('  v2 missed drops (true -1, pred 0/+1):')
for L in errs:
    if L['n'] == -1:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} pitch={L["pitch"]:.3f} dec={L["dec"]:+d} '
              f'vp={vp(L):.4f} dvp={L["dvp"]:.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'la={L["lines_above"]} tab={L["table_above"]} n_prev={L["n_prev"]} pred={full_rule(L)}')
print('  v2 false drops (true 0, pred -1):')
for L in errs:
    if L['n'] == 0 and full_rule(L) == -1:
        print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} pitch={L["pitch"]:.3f} dec={L["dec"]:+d} '
              f'vp={vp(L):.4f} dvp={L["dvp"]:.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'la={L["lines_above"]} tab={L["table_above"]} n_prev={L["n_prev"]}')
print('  v2 ceiling errors (true +1 pred 0; true 0 pred +1):')
for L in errs:
    if (L['n'] == 1 and full_rule(L) == 0) or (L['n'] == 0 and full_rule(L) == 1):
        print(f'    true {L["n"]:+d} pred {full_rule(L):+d} blk{L["block"]} p{L["page"]} '
              f'k={L["k"]} pitch={L["pitch"]:.3f} bold={L["bold"]} dec={L["dec"]:+d} '
              f'vp={vp(L):.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} la={L["lines_above"]} '
              f'pitch_mod={L["pitch_mod"]:.3f} n_prev={L["n_prev"]}')
print('  v2 +-2 errors:')
for L in errs:
    if L['n'] in (2, -2):
        print(f'    true {L["n"]:+d} pred {full_rule(L):+d} blk{L["block"]} p{L["page"]} k={L["k"]}')
