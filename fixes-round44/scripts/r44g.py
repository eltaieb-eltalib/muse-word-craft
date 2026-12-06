#!/usr/bin/env python3
"""Round 44 part G — verify the la-split DROP rules, the parity-split
dec=0 rule, the 20.97 tab cells, ceiling v3 (no R1-analog), blk76/77/83
baseline verification, and assemble rule v3 with held-out evaluation.

G1. dec=-1 pitch 39.785: (la==0 & dvp<0.052) | (la>0 & vp<0.0932) — errors
    by parity; is_cont as alternative gate.
G2. dec=0 pitch 39.785: (k even & vp<T_even) | (k odd & la>=1 & dvp<-0.04 &
    vp<0.0932) — exact even-k vp gap; la vs is_cont gate for odd k.
G3. 20.97 tab cells under vp<0.13, split by dec and k=0 / non-first.
G4. Ceiling v3: G5 threshold scan; R1-analog removed; late rule k>=12.
G5. blk76/77/83: Word baselines vs word-tm.json; line-count check.
G6. Rule v3 assembly + train / odd / even + per-page error map.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r44-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r44-scratch/features43.json'))
EXK = {(r['page'], r['block']): r for r in EX}
WTM = json.load(open('/home/hatch/workspace/r34-scratch/word-tm.json'))
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
ANCH = json.load(open('/home/hatch/workspace/r34-scratch/anchor_table.json'))
ANCHK = {(int(r['page']), int(r['block'])): r for r in ANCH if 'block' in r}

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

NF = [L for L in LINES if L['k'] > 0]
IB = [L for L in LINES if bands(L)]

def drop_err(pred, ls):
    tp = sum(1 for L in ls if pred(L) and L['n'] == -1)
    fn = sum(1 for L in ls if not pred(L) and L['n'] == -1)
    fp = sum(1 for L in ls if pred(L) and L['n'] != -1)
    return tp, fn, fp, fn + fp

print('=== G1. dec=-1 pitch 39.785 la-split rule ===')
s = [L for L in IB if round(L['pitch'], 3) == 39.785 and L['dec'] == -1]
rule = lambda L: (L['lines_above'] == 0 and L['dvp'] < 0.052) or \
                 (L['lines_above'] > 0 and vp(L) < 0.0932)
print('  all:', drop_err(rule, s))
print('  odd pages:', drop_err(rule, [L for L in s if L['page'] % 2 == 1]))
print('  even pages:', drop_err(rule, [L for L in s if L['page'] % 2 == 0]))
print('  non-first only:', drop_err(rule, [L for L in s if L['k'] > 0]))
print('  errors:')
for L in s:
    if rule(L) != (L['n'] == -1):
        print(f'    {"FN" if L["n"]==-1 else "FP"} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'n={L["n"]:+d} vp={vp(L):.4f} dvp={L["dvp"]:.4f} la={L["lines_above"]} '
              f'is_cont={L["is_cont"]} n_prev={L["n_prev"]}')
print('  is_cont as gate instead of la: (is_cont & dvp<0.052) | (not is_cont & vp<0.0932):',
      drop_err(lambda L: (L['is_cont'] == 1 and L['dvp'] < 0.052) or
               (L['is_cont'] == 0 and vp(L) < 0.0932), s))
print('  la-split with T(la=0) scan (dvp threshold) and T(la>0) scan (vp threshold):')
for t_dvp in (0.045, 0.05, 0.052, 0.055, 0.06):
    print(f'    dvp<{t_dvp} (la=0) & vp<0.0932 (la>0):',
          drop_err(lambda L, t=t_dvp: (L['lines_above'] == 0 and L['dvp'] < t) or
                   (L['lines_above'] > 0 and vp(L) < 0.0932), s))
for t_vp in (0.09, 0.0928, 0.0932, 0.095, 0.0975):
    print(f'    dvp<0.052 (la=0) & vp<{t_vp} (la>0):',
          drop_err(lambda L, t=t_vp: (L['lines_above'] == 0 and L['dvp'] < 0.052) or
                   (L['lines_above'] > 0 and vp(L) < t), s))

print('\n=== G2. dec=0 pitch 39.785 parity-split rule ===')
s0 = [L for L in IB if round(L['pitch'], 3) == 39.785 and L['dec'] == 0]
ev = [L for L in s0 if L['k'] % 2 == 0]
od = [L for L in s0 if L['k'] % 2 == 1]
print('  even-k: max drop vp =', max(vp(L) for L in ev if L['n'] == -1),
      ' min floor vp =', min(vp(L) for L in ev if L['n'] == 0),
      ' min ceiling vp =', min((vp(L) for L in ev if L['n'] == 1), default=None))
print('  odd-k drops: dvp range:', min(L['dvp'] for L in od if L['n'] == -1),
      '..', max(L['dvp'] for L in od if L['n'] == -1),
      ' vp range:', min(vp(L) for L in od if L['n'] == -1),
      '..', max(vp(L) for L in od if L['n'] == -1))
print('  odd-k floors with dvp<-0.04 & vp<0.0932: la values:',
      Counter(L['lines_above'] for L in od if L['n'] == 0 and L['dvp'] < -0.04 and vp(L) < 0.0932),
      ' is_cont values:',
      Counter(L['is_cont'] for L in od if L['n'] == 0 and L['dvp'] < -0.04 and vp(L) < 0.0932))
print('  odd-k drops: la values:', Counter(L['lines_above'] for L in od if L['n'] == -1),
      ' is_cont:', Counter(L['is_cont'] for L in od if L['n'] == -1))
rule0 = lambda L: (L['k'] % 2 == 0 and vp(L) < 0.065) or \
                  (L['k'] % 2 == 1 and L['lines_above'] >= 1 and L['dvp'] < -0.04 and vp(L) < 0.0932)
print('  parity-split rule, all:', drop_err(rule0, s0))
print('  parity-split rule, odd pages:', drop_err(rule0, [L for L in s0 if L['page'] % 2 == 1]))
print('  parity-split rule, even pages:', drop_err(rule0, [L for L in s0 if L['page'] % 2 == 0]))
print('  parity-split rule, non-first only:', drop_err(rule0, [L for L in s0 if L['k'] > 0]))
print('  errors:')
for L in s0:
    if rule0(L) != (L['n'] == -1):
        print(f'    {"FN" if L["n"]==-1 else "FP"} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'n={L["n"]:+d} vp={vp(L):.4f} dvp={L["dvp"]:.4f} la={L["lines_above"]} '
              f'is_cont={L["is_cont"]} n_prev={L["n_prev"]}')
print('  odd-k gate = is_cont==0 instead of la>=1:',
      drop_err(lambda L: (L['k'] % 2 == 0 and vp(L) < 0.065) or
               (L['k'] % 2 == 1 and L['is_cont'] == 0 and L['dvp'] < -0.04 and vp(L) < 0.0932), s0))
print('  even-k vp threshold scan:')
for T in (0.06, 0.065, 0.07, 0.075):
    print(f'    even vp<{T}:', drop_err(lambda L, T=T: L['k'] % 2 == 0 and vp(L) < T, ev))

print('\n=== G3. 20.97 tab cells under vp<0.13 ===')
for dec in (-1, 0):
    cell = [L for L in IB if round(L['pitch'], 3) == 20.97 and L['dec'] == dec and L['table_above']]
    print(f'  dec={dec:+d} tab: n={len(cell)} drops={sum(1 for L in cell if L["n"]==-1)}',
          'vp<0.13:', drop_err(lambda L: vp(L) < 0.13, cell),
          ' non-first:', drop_err(lambda L: vp(L) < 0.13, [L for L in cell if L['k'] > 0]))
    for L in cell:
        if (vp(L) < 0.13) != (L['n'] == -1):
            print(f'    {"FN" if L["n"]==-1 else "FP"} blk{L["block"]} p{L["page"]} k={L["k"]} '
                  f'n={L["n"]:+d} vp={vp(L):.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f}')
for dec in (-1, 0):
    cell = [L for L in IB if round(L['pitch'], 3) == 20.97 and L['dec'] == dec and not L['table_above']]
    T = 0.061 if dec == -1 else 0.072
    print(f'  dec={dec:+d} non-tab: n={len(cell)} drops={sum(1 for L in cell if L["n"]==-1)}',
          f'vp<{T}:', drop_err(lambda L, T=T: vp(L) < T, cell),
          ' non-first:', drop_err(lambda L, T=T: vp(L) < T, [L for L in cell if L['k'] > 0]))

print('\n=== G4. ceiling v3 (no R1-analog) ===')
def ceil_conf(pred, ls, label):
    tp = sum(1 for L in ls if pred(L) and L['n'] == 1)
    fn = sum(1 for L in ls if not pred(L) and L['n'] == 1)
    fp = sum(1 for L in ls if pred(L) and L['n'] != 1)
    print(f'  {label}: TP={tp} FN={fn} FP={fp}')
    return tp, fn, fp
g5 = lambda L, T=0.0932: L['pitch_mod'] <= 0.0421 and vp(L) > T
late = lambda L: L['k'] >= 12 and L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0
for T in (0.0932, 0.094, 0.095, 0.10):
    ceil_conf(lambda L, T=T: g5(L, T) or late(L), NF, f'G5(vp>{T}) | late (non-first)')
ceil_conf(lambda L: g5(L) or late(L), LINES, 'G5|late (all lines)')
print('  G5|late errors (non-first):')
for L in NF:
    if (g5(L) or late(L)) != (L['n'] == 1):
        print(f'    {"FN" if L["n"]==1 else "FP"} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'n={L["n"]:+d} vp={vp(L):.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'pitch={L["pitch"]:.3f} pitch_mod={L["pitch_mod"]:.3f} bold={L["bold"]} '
              f'dec={L["dec"]:+d} la={L["lines_above"]} n_prev={L["n_prev"]}')
print('  R1-analog (for comparison, non-first):')
r1 = lambda L: L['bold'] and L['vmod'] > 0.0325 and (L['phi'] > 0.035 or L['lines_above'] <= 1)
ceil_conf(lambda L: g5(L) or late(L) or r1(L), NF, 'G5|late|R1 (non-first)')

print('\n=== G5. blk76/77/83 baseline verification ===')
for (pg, blk) in [(18, 76), (18, 77), (18, 83), (12, 39)]:
    t = TMK.get((pg, blk))
    a = ANCHK.get((pg, blk))
    wl = WTM.get(str(pg), [])
    print(f'  blk{blk} p{pg}: anchor l0={a.get("l0") if a else "?"} l1={a.get("l1") if a else "?"} '
          f'-> wc lines={int(a["l1"]) - int(a["l0"]) + 1 if a else "?"}; '
          f'tm_nmatched={t.get("tm_nmatched") if t else "?"} tm_dys={t.get("tm_dys") if t else "?"}')
    if t:
        b0 = float(t['v']) + float(t['shift'])
        p = float(t['pitch'])
        for k, dy in enumerate(t['tm_dys']):
            y = b0 + k * p
            w = None if dy is None else round(y - dy, 3)
            print(f'    k={k}: wc_y={y:.2f} word_y={w} in_word_tm={w in wl if w else "-"} '
                  f'(nearest tm: {min(wl, key=lambda x: abs(x - y)) if wl else "-"})')
    print(f'    word-tm p{pg} baselines near chunk: '
          f'{[x for x in wl if abs(x - (float(t["v"]) + float(t["shift"]))) < 200] if t else "?"}')

print('\n=== G6. rule v3 assembly ===')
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
            return (L['lines_above'] == 0 and L['dvp'] < 0.052) or \
                   (L['lines_above'] > 0 and vp(L) < 0.0932)
        if L['dec'] == 0:
            return (L['k'] % 2 == 0 and vp(L) < 0.065) or \
                   (L['k'] % 2 == 1 and L['lines_above'] >= 1 and L['dvp'] < -0.04 and vp(L) < 0.0932)
        return False
    return vp(L) < 0.0932
def ceil_rule(L):
    if L['pitch_mod'] <= 0.0421 and vp(L) > 0.0932:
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
print('  v3 errors on non-first lines:')
errs = [L for L in NF if full_rule(L) != L['n']]
print('   by true n:', Counter(L['n'] for L in errs),
      ' by pitch:', Counter(round(L['pitch'], 3) for L in errs),
      ' by dec:', Counter(L['dec'] for L in errs),
      ' by page:', sorted(Counter(L['page'] for L in errs).items()))
for L in errs:
    print(f'    true {L["n"]:+d} pred {full_rule(L):+d} blk{L["block"]} p{L["page"]} k={L["k"]} '
          f'pitch={L["pitch"]:.3f} bold={L["bold"]} dec={L["dec"]:+d} vp={vp(L):.4f} '
          f'dvp={L["dvp"]:.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} la={L["lines_above"]} '
          f'tab={L["table_above"]} n_prev={L["n_prev"]} bands={bands(L)}')
print('  first lines under v3 DROP+CEIL (informational; assembly uses r41b 255/275):')
F0 = [L for L in LINES if L['k'] == 0]
ok_f0 = sum(1 for L in F0 if (drop_rule(L) and L['n'] == -1) or
            (not drop_rule(L) and ceil_rule(L) and L['n'] == 1) or
            (not drop_rule(L) and not ceil_rule(L) and L['n'] == 0))
print(f'    {ok_f0}/275 exact')
