#!/usr/bin/env python3
"""Round 46 step 2 — doc-2 out-of-sample analysis.

Inputs: doc2_features.json, doc2_lines.json (r46e_build.py),
        tm_table2.json, word-tm2.json (doc2/ dir).
Questions:
 (a) phase model: chunk-first-line phase accuracy under (83.5, 167.5);
     kind-split of the Word-baseline phase mismatches.
 (b) la gate vs is_cont gate: do they disagree anywhere on doc2, and if so
     which one matches Word?
 (c) v3.1 per-line exactness on doc2 (vs r61 per-chunk baseline), error list.
 (d) ceil2 gate (vmod>0.115): any other non-first +2 line on doc2?
"""
import json, math, sys
from collections import Counter, defaultdict

D2 = '/home/hatch/workspace/r46-scratch/doc2/'
F = json.load(open(D2 + 'doc2_features.json'))
L = json.load(open(D2 + 'doc2_lines.json'))
TM = json.load(open(D2 + 'tm_table2.json'))
W = json.load(open(D2 + 'word-tm2.json'))

GRID64 = 0.11999999731779099
def grid_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0
def phase(y):
    return round(y - math.floor(y / 0.12) * 0.12, 2)

def bands(X):
    return (X['pitch_mod'] > 0.06 and 0.01 < X['asc_mod'] < 0.08
            and 0.05 < X['desc_mod'] < 0.10)
def vp(X):
    return X['vmod'] + X['phi']
by_chunk = defaultdict(list)
for X in L:
    by_chunk[(X['page'], X['block'])].append(X)
for ls in by_chunk.values():
    ls.sort(key=lambda x: x['k'])
for X in L:
    ls = by_chunk[(X['page'], X['block'])]
    X['dvp'] = vp(X) - vp(ls[0])
    X['is_cont'] = 1 if [r for r in F if r['page'] == X['page'] and r['block'] == X['block']][0]['is_continuation'] else 0
FK = {(r['page'], r['block']): r for r in F}

def drop_rule(X):
    if not bands(X):
        return False
    p = round(X['pitch'], 3)
    if p == 20.97:
        if X['table_above']:
            return vp(X) < 0.13
        return vp(X) < 0.061 if X['dec'] == -1 else vp(X) < 0.072
    if p == 39.785:
        if X['dec'] == -1:
            return (X['lines_above'] == 0 and X['dvp'] < 0.058) or \
                   (X['lines_above'] > 0 and vp(X) < 0.095)
        if X['dec'] == 0:
            return (X['k'] % 2 == 0 and vp(X) < 0.0676) or \
                   (X['k'] % 2 == 1 and X['lines_above'] >= 1 and X['dvp'] < -0.04 and vp(X) < 0.095)
        return False
    return vp(X) < 0.095
def ceil_rule(X):
    if X['pitch_mod'] <= 0.0421 and vp(X) > 0.095:
        return True
    if X['k'] >= 12 and X['k'] % 2 == 0 and vp(X) > 0.17 and X['lines_above'] == 0:
        return True
    return False
def v31(X):
    if X['k'] == 0:
        return None
    if drop_rule(X):
        return -1
    if ceil_rule(X):
        return 1
    return 0

NF = [X for X in L if X['k'] > 0]
FIRST = [X for X in L if X['k'] == 0]
print(f'doc2: chunks={len(F)} lines={len(L)} (first={len(FIRST)}, non-first={len(NF)})')
print(f'  dec distribution (chunks): {Counter(r["dec"] for r in F)}')
print(f'  n distribution (lines): {Counter(X["n"] for X in L)}')
print(f'  pitch values (chunks): {Counter(round(r["pitch"], 3) for r in F)}')

print('\n=== (a) phase model (83.5, 167.5): chunk-first-line phase accuracy ===')
ok = tot = 0
misses = []
for r in F:
    word_first = r['v'] + float([t for t in TM if t['kind'] == 'body' and int(t['page']) == r['page'] and int(t['block']) == r['block']][0]['shift']) - r['dys'][0]
    pred = grid_phase(r['v'])
    got = phase(word_first)
    tot += 1
    if abs(got - pred) < 0.0051:
        ok += 1
    else:
        misses.append((r['page'], r['block'], r['v'], pred, got, r['dec']))
print(f'  chunk first lines: {ok}/{tot} = {ok/tot:.4f} (SM: 269/269)')
for m in misses[:15]:
    print(f'    MISS p{m[0]} blk{m[1]} v={m[2]:.3f} pred_phi={m[3]} word_phi={m[4]} dec={m[5]:+d}')
print(f'  misses by dec: {Counter(m[5] for m in misses)}')
# body vs cell split of the Word-baseline phase mismatches (r46d: 62/1394)
tm_by_page = defaultdict(list)
for t in TM:
    if t['kind'] == 'body':
        dys = t.get('tm_dys') or []
        for k, dy in enumerate(dys):
            if dy is not None:
                tm_by_page[int(t['page'])].append(float(t['v']) + float(t['shift']) + k * float(t['pitch']) - dy)
match_body = 0; tot_body = 0; miss_body = []
for pg, ys in tm_by_page.items():
    for y in ys:
        if 70 < y < 640:
            tot_body += 1
            if abs(phase(y) - grid_phase(y)) < 0.0051:
                match_body += 1
            else:
                miss_body.append((pg, round(y, 2), phase(y), grid_phase(y)))
print(f'  matched-body Word baselines: {match_body}/{tot_body} = {match_body/tot_body:.4f}' if tot_body else '  no matched body baselines')
print(f'  body phase misses: {len(miss_body)} (first 10: {miss_body[:10]})')

print('\n=== (c) v3.1 per-line exactness on doc2 ===')
r61_ok = sum(1 for X in L if X['dec'] == X['n'])
print(f'  r61 per-chunk (predict dec for every line): {r61_ok}/{len(L)} = {r61_ok/len(L):.4f} (SM: 630/1089 = 0.579)')
nf_ok = sum(1 for X in NF if v31(X) == X['n'])
print(f'  v3.1 non-first: {nf_ok}/{len(NF)} = {nf_ok/len(NF):.4f} (SM: 806/813 = 0.9914)')
fl_ok = sum(1 for X in FIRST if X['dec'] == X['n'])
print(f'  r61 first lines (dec == n): {fl_ok}/{len(FIRST)} = {fl_ok/len(FIRST):.4f} (SM r41b: 255/275 = 0.927; SM r61 first-line: see report)')
print(f'  v3.1 projected total (r61 first lines + v3.1 non-first): {fl_ok + nf_ok}/{len(L)}')
errs = [X for X in NF if v31(X) != X['n']]
print(f'  v3.1 errors ({len(errs)}):')
for X in errs:
    print(f"    p{X['page']} blk{X['block']} k{X['k']} true n={X['n']:+d} v3.1={v31(X):+d} r61dec={X['dec']:+d} "
          f"pitch={round(X['pitch'],3)} vp={vp(X):.4f} vmod={X['vmod']:.4f} phi={X['phi']:.2f} "
          f"bold={X['bold']} la={X['lines_above']} tab={X['table_above']} bands={bands(X)}")
print(f'  v3.1 fixed vs r61 (non-first): {sum(1 for X in NF if v31(X) == X["n"] and X["dec"] != X["n"])}; '
      f'regressed vs r61: {sum(1 for X in NF if v31(X) != X["n"] and X["dec"] == X["n"])}')
print('  error pages:', Counter(X['page'] for X in errs))

print('\n=== (b) la gate vs is_cont gate on doc2 ===')
for cell_name, cell in [
    ('39.785 dec=-1', [X for X in L if round(X['pitch'], 3) == 39.785 and X['dec'] == -1 and bands(X)]),
    ('39.785 dec=0 odd-k', [X for X in L if round(X['pitch'], 3) == 39.785 and X['dec'] == 0 and bands(X) and X['k'] % 2 == 1]),
]:
    print(f'  cell {cell_name}: n={len(cell)}')
    if 'dec=-1' in cell_name:
        rules = [
            ('la-rule', lambda X: (X['lines_above'] == 0 and X['dvp'] < 0.058) or (X['lines_above'] > 0 and vp(X) < 0.095)),
            ('is_cont-rule', lambda X: (X['is_cont'] == 1 and X['dvp'] < 0.058) or (X['is_cont'] == 0 and vp(X) < 0.095)),
        ]
    else:
        rules = [
            ('la-rule', lambda X: X['lines_above'] >= 1 and X['dvp'] < -0.04 and vp(X) < 0.095),
            ('is_cont-rule', lambda X: X['is_cont'] == 0 and X['dvp'] < -0.04 and vp(X) < 0.095),
        ]
    for name, rule in rules:
        tp = sum(1 for X in cell if rule(X) and X['n'] == -1)
        fn = sum(1 for X in cell if not rule(X) and X['n'] == -1)
        fp = sum(1 for X in cell if rule(X) and X['n'] != -1)
        print(f'    {name}: TP={tp} FN={fn} FP={fp}')
    dis = [X for X in cell if rules[0][1](X) != rules[1][1](X)]
    print(f'    lines where the two gates DISAGREE: {len(dis)}')
    for X in dis:
        print(f'      blk{X["block"]} p{X["page"]} k={X["k"]} n={X["n"]:+d} vp={vp(X):.4f} dvp={X["dvp"]:.4f} '
              f'la={X["lines_above"]} is_cont={X["is_cont"]} la-rule={rules[0][1](X)} is_cont-rule={rules[1][1](X)}')
# fresh-top chunks on doc2 (la=0, is_cont=0): how many, and their (dec, pitch)?
fresh = [(pg, blk) for (pg, blk), r in FK.items() if r['lines_above'] == 0 and not r['is_continuation']]
print(f'  fresh-top chunks (la=0, is_cont=0): {len(fresh)}; (dec, pitch): {Counter((FK[k]["dec"], round(FK[k]["pitch"], 3)) for k in fresh)}')
cont_top = [(pg, blk) for (pg, blk), r in FK.items() if r['lines_above'] == 0 and r['is_continuation']]
print(f'  continuation-at-top chunks (la=0, is_cont=1): {len(cont_top)}; (dec, pitch): {Counter((FK[k]["dec"], round(FK[k]["pitch"], 3)) for k in cont_top)}')
print(f'  is_cont distribution (chunks): {Counter(r["is_continuation"] for r in F)}; '
      f'keepNext True: {sum(1 for r in F if r["keepNext"])}; keepLines True: {sum(1 for r in F if r["keepLines"])}; '
      f'widowControl True: {sum(1 for r in F if r["widowControl"])}')

print('\n=== (d) ceil2 gate (vmod>0.115) on doc2 ===')
plus2 = [X for X in NF if X['n'] == 2]
print(f'  non-first +2 lines: {len(plus2)}')
for X in plus2:
    print(f'    p{X["page"]} blk{X["block"]} k{X["k"]} vmod={X["vmod"]:.4f} vp={vp(X):.4f} v31={v31(X)} dec={X["dec"]:+d}')
cand = [X for X in NF if v31(X) == 1 and X['vmod'] > 0.115]
print(f'  ceil2-gate firings (v3.1==+1 & vmod>0.115): {len(cand)}; TP={sum(1 for X in cand if X["n"]==2)} FP={sum(1 for X in cand if X["n"]!=2)}')
# G5|late ceiling check on doc2
ceil_missed = [X for X in NF if X['n'] == 1 and v31(X) != 1]
print(f'  missed ceilings on doc2 (true +1, v3.1 != +1): {len(ceil_missed)}')
for X in ceil_missed:
    print(f'    p{X["page"]} blk{X["block"]} k{X["k"]} v31={v31(X)} pitch={round(X["pitch"],3)} vp={vp(X):.4f} bold={X["bold"]} dec={X["dec"]:+d} la={X["lines_above"]}')
