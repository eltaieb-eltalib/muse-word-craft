#!/usr/bin/env python3
"""Round 47 step 2 — POM analysis.

Inputs: pom_features.json, pom_lines.json (r46e_build.py on POM),
        word-tm3.json, tm_table3.json.
Questions:
 (a) phase model: chunk-first-line accuracy under (83.5, 167.5) + matched
     body baselines; also the best-fit (origin, T) if (83.5,167.5) fails.
 (b) keepNext ceilings: do `bold & keepNext & la=0 & k==1` lines exist, and
     are they ceilings (n=+1)?
 (c) v3.1b per-line exactness on POM (v3.1 + "G5 AND NOT bold").
 (d) r61 first-line Tm-exactness |dy0|<=0.005 on POM.
"""
import json, math, sys
from collections import Counter, defaultdict

D = '/home/hatch/workspace/r47-scratch/pom/'
F = json.load(open(D + 'pom2_features.json'))
L = json.load(open(D + 'pom2_lines.json'))
TM = json.load(open(D + 'tm_table.json'))
W = json.load(open(D + 'word-tm3.json'))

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
def vp(X):
    return X['vmod'] + X['phi']
def bands(X):
    return (X['pitch_mod'] > 0.06 and 0.01 < X['asc_mod'] < 0.08
            and 0.05 < X['desc_mod'] < 0.10)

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
    if X['pitch_mod'] <= 0.0421 and vp(X) > 0.095 and not X['bold']:
        return True
    if X['k'] >= 12 and X['k'] % 2 == 0 and vp(X) > 0.17 and X['lines_above'] == 0:
        return True
    return False
def v31b(X):
    if X['k'] == 0:
        return None
    if drop_rule(X):
        return -1
    if ceil_rule(X):
        return 1
    return 0

def np(X):
    return X['n'] - X['dec']
NF = [X for X in L if X['k'] > 0]
FIRST = [X for X in L if X['k'] == 0]
print(f'POM: chunks={len(F)} lines={len(L)} (first={len(FIRST)}, non-first={len(NF)})')
print(f'  dec distribution (chunks): {Counter(r["dec"] for r in F)}')
print(f'  n distribution (lines): {Counter(X["n"] for X in L)}')
print(f'  pitch values (chunks): {Counter(round(r["pitch"], 3) for r in F)}')
print(f'  max |resid|: {max(abs(X["resid"]) for X in L):.6f}; '
      f'non-grid lines (|resid|>0.002): {sum(1 for X in L if abs(X["resid"]) > 0.002)}')

print('\n=== (a) phase model (83.5, 167.5) ===')
ok = tot = 0
misses = []
for r in F:
    tm = [t for t in TM if t['kind'] == 'body' and int(t['page']) == r['page'] and int(t['block']) == r['block']]
    if not tm or not tm[0].get('tm_dys') or tm[0]['tm_dys'][0] is None:
        continue
    word_first = r['v'] + float(tm[0]['shift']) - tm[0]['tm_dys'][0]
    pred = grid_phase(r['v'])
    got = phase(word_first)
    tot += 1
    if abs(got - pred) < 0.0051:
        ok += 1
    else:
        misses.append((r['page'], r['block'], r['v'], pred, got, r['dec']))
print(f'  chunk first lines: {ok}/{tot} = {ok/tot:.4f} (SM: 269/269; doc2: 336/337)')
for m in misses[:15]:
    print(f'    MISS p{m[0]} blk{m[1]} v={m[2]:.3f} pred_phi={m[3]} word_phi={m[4]} dec={m[5]:+d}')
print(f'  misses by dec: {Counter(m[5] for m in misses)}')
tm_by_page = defaultdict(list)
for t in TM:
    if t['kind'] == 'body':
        dys = t.get('tm_dys') or []
        for k, dy in enumerate(dys):
            if dy is not None:
                tm_by_page[int(t['page'])].append(float(t['v']) + float(t['shift']) + k * float(t['pitch']) - dy)
match_body = tot_body = 0
miss_body = []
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

print('\n=== (b) keepNext ceilings: bold & keepNext & la=0 & k==1 ===')
cand = [X for X in NF if X['bold'] and FK[(X['page'], X['block'])]['keepNext']
         and X['lines_above'] == 0 and X['k'] == 1]
print(f'  candidates: {len(cand)}')
for X in cand:
    print(f"    p{X['page']} blk{X['block']} k1 n={X['n']:+d} v31b={v31b(X)} pitch={round(X['pitch'],3)} "
          f"vp={vp(X):.4f} vmod={X['vmod']:.4f} dec={X['dec']:+d} text={FK[(X['page'], X['block'])]['text'][:30]!r}")
tp = sum(1 for X in cand if np(X) == 1)
print(f'  TP (true ceilings)={tp} FP={len(cand)-tp}')
# also: keepNext=True chunk inventory
print(f"  chunks with keepNext=True: {sum(1 for r in F if r['keepNext'])}/{len(F)}; "
      f"keepLines: {sum(1 for r in F if r['keepLines'])}; widowControl: {sum(1 for r in F if r['widowControl'])}")
# the doc2 rule with la>=1 variants, for context
cand2 = [X for X in NF if X['bold'] and FK[(X['page'], X['block'])]['keepNext'] and X['k'] == 1]
print(f'  bold & keepNext & k==1 (any la): {len(cand2)}; n dist {dict(Counter(X["n"] for X in cand2))}; n\' dist {dict(Counter(np(X) for X in cand2))}')

print('\n=== (c) v3.1b per-line exactness on POM ===')
r61_ok = sum(1 for X in L if X['dec'] == X['n'])
print(f'  r61 per-chunk (predict dec for every line): {r61_ok}/{len(L)} = {r61_ok/len(L):.4f} (SM: 630/1089; doc2: 653/883)')
nf_ok = sum(1 for X in NF if v31b(X) == X['n'])
print(f'  v3.1b non-first: {nf_ok}/{len(NF)} = {nf_ok/len(NF):.4f} (SM: 806/813; doc2: 517/546)')
errs = [X for X in NF if v31b(X) != X['n']]
print(f'  v3.1b errors ({len(errs)}):')
for X in errs[:40]:
    print(f"    p{X['page']} blk{X['block']} k{X['k']} true n={X['n']:+d} v31b={v31b(X):+d} r61dec={X['dec']:+d} "
          f"pitch={round(X['pitch'],3)} vp={vp(X):.4f} vmod={X['vmod']:.4f} phi={X['phi']:.2f} "
          f"bold={X['bold']} la={X['lines_above']} tab={X['table_above']} bands={bands(X)}")
print(f'  v3.1b RELATIVE (n\' = n - dec, the honest test: v3.1 predicts the delta from the chunk first line):')
nf_ok_rel = sum(1 for X in NF if v31b(X) == np(X))
print(f'  v3.1b non-first (relative): {nf_ok_rel}/{len(NF)} = {nf_ok_rel/len(NF):.4f}; '
      f'no-decision baseline (predict 0 for every line): {sum(1 for X in NF if np(X) == 0)}/{len(NF)} = {sum(1 for X in NF if np(X) == 0)/len(NF):.4f}')
print(f'  n\' distribution: {dict(Counter(np(X) for X in NF))}')
errs_rel = [X for X in NF if v31b(X) != np(X)]
for X in errs_rel[:25]:
    print(f"    REL-ERR p{X['page']} blk{X['block']} k{X['k']} true n\'={np(X):+d} (n={X['n']:+d} dec={X['dec']:+d}) v31b={v31b(X):+d} "
          f"pitch={round(X['pitch'],3)} vp={vp(X):.4f} vmod={X['vmod']:.4f} phi={X['phi']:.2f} "
          f"bold={X['bold']} la={X['lines_above']} bands={bands(X)}")
print(f'  v3.1b fixed vs r61 (non-first): {sum(1 for X in NF if v31b(X) == X["n"] and X["dec"] != X["n"])}; '
      f'regressed vs r61: {sum(1 for X in NF if v31b(X) != X["n"] and X["dec"] == X["n"])}')
print('  error pages:', Counter(X['page'] for X in errs))
print('  error pitches:', Counter(round(X['pitch'], 3) for X in errs))

print('\n=== (d) r61 first-line Tm-exactness ===')
fl_exact = sum(1 for r in F if abs(r['dys'][0]) <= 0.005)
print(f'  |dy0|<=0.005: {fl_exact}/{len(F)} = {fl_exact/len(F):.4f} (SM: 114/275; doc2: 105/337)')
print(f'  honest v3.1b total with r61 first lines: {fl_exact + nf_ok}/{len(L)} = {(fl_exact + nf_ok)/len(L):.4f}')
# missed ceilings on POM (true +1, v3.1b != +1) — same signature as SM/doc2?
ceil_missed = [X for X in NF if np(X) == 1 and v31b(X) != 1]
print(f'  missed ceilings on POM (true n\'=+1, v3.1b != +1): {len(ceil_missed)}')
for X in ceil_missed[:20]:
    print(f'    p{X["page"]} blk{X["block"]} k{X["k"]} v31b={v31b(X)} pitch={round(X["pitch"],3)} vp={vp(X):.4f} bold={X["bold"]} dec={X["dec"]:+d} la={X["lines_above"]}')
# +2 first lines on POM?
p2 = [r for r in F if r['dec'] == 2 and r['l0'] == 0]
print(f'  +2 first-line chunks on POM: {len(p2)}')
for r in p2:
    print(f"    p{r['page']} blk{r['block']} pitch={round(r['pitch'],3)} bold={r['bold_ex']} text={r['text'][:30]!r}")

print('\n=== (e) anchor populations: what distinguishes exact vs offset chunks? ===')
# dy0 = tm_dys[0] for each chunk (WC rendered first baseline minus Word's)
TMK = {(int(t['page']), int(t['block'])): t for t in TM if t['kind'] == 'body'}
def dy0(r):
    t = TMK.get((r['page'], r['block']))
    if not t or not t.get('tm_dys') or t['tm_dys'][0] is None:
        return None
    return t['tm_dys'][0]
exact = [r for r in F if dy0(r) is not None and abs(dy0(r)) <= 0.06]
offset = [r for r in F if dy0(r) is not None and abs(dy0(r)) > 0.06]
print(f'  exact (|dy0|<=0.06): {len(exact)}; offset: {len(offset)} (of {len(F)} matched)')
print(f'  offset dy0: median {sorted(dy0(r) for r in offset)[len(offset)//2]:.3f}, range {min(dy0(r) for r in offset):.3f}..{max(dy0(r) for r in offset):.3f}')
for name, key in [('pitch', lambda r: round(r['pitch'], 3)),
                  ('at_top', lambda r: r['at_top']),
                  ('sb>0', lambda r: r['sb'] > 0),
                  ('sa>0', lambda r: r['sa'] > 0),
                  ('keepNext', lambda r: r['keepNext']),
                  ('bold_ex', lambda r: bool(r['bold_ex'])),
                  ('size', lambda r: r.get('size')),
                  ('lines_above==0', lambda r: r['lines_above'] == 0),
                  ('is_continuation', lambda r: r['is_continuation'])]:
    print(f'  {name}: exact={dict(Counter(key(r) for r in exact))} offset={dict(Counter(key(r) for r in offset))}')
# is the offset chunk the first chunk on its page? (page-top paragraphs anchor exactly?)
first_on_page = {}
for r in sorted(F, key=lambda r: (r['page'], r['block'])):
    first_on_page.setdefault(r['page'], r['block'])
print(f"  first-chunk-on-page: exact={sum(1 for r in exact if first_on_page[r['page']] == r['block'])}/{len(exact)}; "
      f"offset={sum(1 for r in offset if first_on_page[r['page']] == r['block'])}/{len(offset)}")
# pure phase test on Word's own baselines (grid_phase(word_first), no WC anchor involved)
okp = totp = 0
for r in F:
    t = TMK.get((r['page'], r['block']))
    if not t or not t.get('tm_dys') or t['tm_dys'][0] is None:
        continue
    word_first = r['v'] + float(t['shift']) - t['tm_dys'][0]
    totp += 1
    if abs(phase(word_first) - grid_phase(word_first)) < 0.0051:
        okp += 1
print(f'  PURE phase test (grid_phase(word_first) vs phase(word_first)): {okp}/{totp} = {okp/totp:.4f}')
