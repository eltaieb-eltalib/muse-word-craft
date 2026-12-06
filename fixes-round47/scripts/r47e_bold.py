#!/usr/bin/env python3
"""Round 47 step 1(a2) — bold mechanism + bold-adjusted G5 threshold.

Q1: is bold vmod systematically shifted vs non-bold at the same phi?
Q2: does G5 with a bold-adjusted threshold (vp > 0.095 + delta) fix doc2's
    2 bold FPs without breaking anything, and does it catch any bold
    ceiling that "G5 AND NOT bold" would miss?
Full v3.1 rescore on both documents for each variant.
"""
import json
from collections import Counter, defaultdict

SM = json.load(open('/home/hatch/workspace/r45-scratch/lines45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_lines.json'))

def vp(X):
    return X['vmod'] + X['phi']

def bands(X):
    return (X['pitch_mod'] > 0.06 and 0.01 < X['asc_mod'] < 0.08
            and 0.05 < X['desc_mod'] < 0.10)

for L in (SM, D2):
    by_chunk = defaultdict(list)
    for X in L:
        by_chunk[(X['page'], X['block'])].append(X)
    for ls in by_chunk.values():
        ls.sort(key=lambda x: x['k'])
    for X in L:
        ls = by_chunk[(X['page'], X['block'])]
        X['dvp'] = vp(X) - vp(ls[0])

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

def make_v31(mode, delta=0.08):
    def ceil_rule(X):
        if X['pitch_mod'] <= 0.0421 and vp(X) > 0.095:
            if mode == 'plain':
                return True
            if mode == 'not_bold':
                return not X['bold']
            if mode == 'adjusted':
                return (not X['bold']) or vp(X) > 0.095 + delta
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
    return v31

for name, L in (('SM', SM), ('doc2', D2)):
    NF = [X for X in L if X['k'] > 0]
    print(f'===== {name} =====')
    # Q1: vmod by bold within (phi, pitch-family) cells
    for p in (26.523, 26.602, 39.785):
        for phi in (0.02, 0.05, 0.07, 0.10):
            cell = [X for X in NF if round(X['pitch'], 3) == p and X['phi'] == phi]
            b = [X['vmod'] for X in cell if X['bold']]
            nb = [X['vmod'] for X in cell if not X['bold']]
            if b and nb:
                print(f'  pitch {p} phi {phi}: bold vmod mean={sum(b)/len(b):.4f} (n={len(b)}) '
                      f'vs non-bold mean={sum(nb)/len(nb):.4f} (n={len(nb)}) diff={sum(b)/len(b)-sum(nb)/len(nb):+.4f}')
    # bold lines where G5 fires, by vp and n
    g5b = [X for X in NF if X['bold'] and X['pitch_mod'] <= 0.0421 and vp(X) > 0.095]
    print(f'  bold G5-firing lines: {len(g5b)}: ' +
          ', '.join(f"p{X['page']} blk{X['block']} k{X['k']} n={X['n']:+d} vp={vp(X):.4f} pitch={round(X['pitch'],3)}"
                    for X in g5b))
    # Q2: variants
    for mode, delta in (('plain', 0), ('not_bold', 0), ('adjusted', 0.06),
                        ('adjusted', 0.08), ('adjusted', 0.10)):
        v31 = make_v31(mode, delta)
        errs = [X for X in NF if v31(X) != X['n']]
        regr = sum(1 for X in NF if v31(X) != X['n'] and X['dec'] == X['n'])
        print(f'  v3.1[{mode} delta={delta}]: {len(NF)-len(errs)}/{len(NF)} errors={len(errs)} regr-vs-r61={regr}')
