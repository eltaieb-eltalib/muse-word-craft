#!/usr/bin/env python3
"""Round 47 step 1 — 26.6 pitch family.

(a) "G5 AND NOT bold" on BOTH documents: G5 = pitch_mod<=0.0421 & vp>0.095
    (v3.1 ceil_rule first branch). Confusion matrices per document, then a
    full v3.1 re-score with the bold exclusion.
(b) Fit a 26.602 rule on doc2 (pitch_mod 0.082 -> G5 never fires) and check
    0 regressions on SM's 26.6-family lines.
Inputs: ~/workspace/r45-scratch/lines45.json (SM), doc2_lines.json (doc2).
"""
import json
from collections import Counter

SM = json.load(open('/home/hatch/workspace/r45-scratch/lines45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_lines.json'))

def vp(X):
    return X['vmod'] + X['phi']

def bands(X):
    return (X['pitch_mod'] > 0.06 and 0.01 < X['asc_mod'] < 0.08
            and 0.05 < X['desc_mod'] < 0.10)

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

def ceil_rule(X, g5_not_bold=False):
    if X['pitch_mod'] <= 0.0421 and vp(X) > 0.095:
        if g5_not_bold and X['bold']:
            pass
        else:
            return True
    if X['k'] >= 12 and X['k'] % 2 == 0 and vp(X) > 0.17 and X['lines_above'] == 0:
        return True
    return False

def v31(X, g5_not_bold=False):
    if X['k'] == 0:
        return None
    if drop_rule(X):
        return -1
    if ceil_rule(X, g5_not_bold):
        return 1
    return 0

# r46f adds dvp per line; recompute here for the drop rule
from collections import defaultdict
for L in (SM, D2):
    by_chunk = defaultdict(list)
    for X in L:
        by_chunk[(X['page'], X['block'])].append(X)
    for ls in by_chunk.values():
        ls.sort(key=lambda x: x['k'])
    for X in L:
        ls = by_chunk[(X['page'], X['block'])]
        X['dvp'] = vp(X) - vp(ls[0])

for name, L in (('SM', SM), ('doc2', D2)):
    NF = [X for X in L if X['k'] > 0]
    print(f'===== {name}: {len(L)} lines, {len(NF)} non-first =====')
    # --- (a) G5 confusion, non-first lines ---
    g5 = [X for X in NF if X['pitch_mod'] <= 0.0421 and vp(X) > 0.095]
    print(f'G5 fires on {len(g5)} non-first lines')
    for bold in (True, False):
        g = [X for X in g5 if X['bold'] == bold]
        tp = sum(1 for X in g if X['n'] == 1)
        fp = sum(1 for X in g if X['n'] != 1)
        print(f'  bold={bold}: fires={len(g)} TP(n=+1)={tp} FP={fp} '
              f'(n dist {dict(Counter(X["n"] for X in g))}; '
              f'pitches {dict(Counter(round(X["pitch"],3) for X in g))})')
    g5miss = [X for X in NF if X['n'] == 1 and not (X['pitch_mod'] <= 0.0421 and vp(X) > 0.095)]
    print(f'  G5 misses {len(g5miss)} true ceilings (n=+1, G5 silent); '
          f'bold split {dict(Counter(X["bold"] for X in g5miss))}; '
          f'pitches {dict(Counter(round(X["pitch"],3) for X in g5miss))}')
    # G5 by pitch family
    for p in (26.523, 26.602):
        fam = [X for X in NF if round(X['pitch'], 3) == p]
        gf = [X for X in fam if X['pitch_mod'] <= 0.0421 and vp(X) > 0.095]
        print(f'  pitch {p}: non-first={len(fam)} G5 fires={len(gf)} '
              f'TP={sum(1 for X in gf if X["n"]==1)} FP={sum(1 for X in gf if X["n"]!=1)} '
              f'n dist {dict(Counter(X["n"] for X in fam))} bold={sum(1 for X in fam if X["bold"])}')
    # --- full v3.1 rescore, baseline vs G5-AND-NOT-bold ---
    for label, nb in (('v3.1 baseline', False), ('v3.1 G5 AND NOT bold', True)):
        errs = [X for X in NF if v31(X, nb) != X['n']]
        ok = len(NF) - len(errs)
        fixed = sum(1 for X in NF if v31(X, nb) == X['n'] and X['dec'] != X['n'])
        regr = sum(1 for X in NF if v31(X, nb) != X['n'] and X['dec'] == X['n'])
        print(f'  {label}: {ok}/{len(NF)} = {ok/len(NF):.4f} errors={len(errs)} '
              f'fixed-vs-r61={fixed} regressed-vs-r61={regr}')
        if nb:
            new_errs = [X for X in errs if v31(X, False) == X['n']]
            fixed_errs = [X for X in NF if v31(X, False) != X['n'] and v31(X, nb) == X['n']]
            print(f'    newly fixed by the bold exclusion: {len(fixed_errs)}')
            for X in fixed_errs:
                print(f'      FIX p{X["page"]} blk{X["block"]} k{X["k"]} n={X["n"]:+d} '
                      f'pitch={round(X["pitch"],3)} vp={vp(X):.4f} bold={X["bold"]}')
            print(f'    newly broken by the bold exclusion: {len(new_errs)}')
            for X in new_errs:
                print(f'      BREAK p{X["page"]} blk{X["block"]} k{X["k"]} n={X["n"]:+d} '
                      f'pitch={round(X["pitch"],3)} vp={vp(X):.4f} bold={X["bold"]}')
