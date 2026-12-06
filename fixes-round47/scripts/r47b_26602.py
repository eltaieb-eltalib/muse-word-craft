#!/usr/bin/env python3
"""Round 47 step 1(b) — fit a 26.602 rule on doc2.

doc2 26.602 non-first lines: 37, all bold, n in {+1:6, 0:16, -1:10, -2:5}.
v3.1 predicts 0 for all of them (G5 never fires: pitch_mod 0.082).
Tabulate every feature; try candidate gates; check each gate's effect on
SM's 26.523 non-first lines (15, all non-bold: n +1:8, 0:6, +2:1) and on
SM overall (full v3.1 rescore with the candidate added).
"""
import json
from collections import Counter, defaultdict

SM = json.load(open('/home/hatch/workspace/r45-scratch/lines45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_lines.json'))
D2F = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))
SMF = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))

def vp(X):
    return X['vmod'] + X['phi']

for L in (SM, D2):
    by_chunk = defaultdict(list)
    for X in L:
        by_chunk[(X['page'], X['block'])].append(X)
    for ls in by_chunk.values():
        ls.sort(key=lambda x: x['k'])
    for X in L:
        ls = by_chunk[(X['page'], X['block'])]
        X['dvp'] = vp(X) - vp(ls[0])
        X['nlines'] = len(ls)

FK2 = {(r['page'], r['block']): r for r in D2F}
FKS = {(r['page'], r['block']): r for r in SMF}

fam = [X for X in D2 if round(X['pitch'], 3) == 26.602 and X['k'] > 0]
print(f'doc2 26.602 non-first: {len(fam)}')
print(' n |  vp range  | vmod range | phi | dec | k | la | dvp range | chunk-dec | k/nlines')
for X in sorted(fam, key=lambda x: (x['n'], x['page'], x['block'], x['k'])):
    f = FK2[(X['page'], X['block'])]
    print(f" n={X['n']:+d} p{X['page']} blk{X['block']} k{X['k']}/{X['nlines']-1} "
          f"vp={vp(X):.4f} vmod={X['vmod']:.4f} phi={X['phi']:.2f} dec={X['dec']:+d} "
          f"la={X['lines_above']} dvp={X['dvp']:+.4f} chunkdec={f['dec']:+d} "
          f"ascmod={X['asc_mod']:.4f} descmod={X['desc_mod']:.4f} text={f['text'][:22]!r}")

print('\n--- feature summaries by n (doc2 26.602 non-first) ---')
for n in (1, 0, -1, -2):
    g = [X for X in fam if X['n'] == n]
    print(f"n={n:+d} count={len(g)}")
    print(f"  vp: min={min(vp(X) for X in g):.4f} max={max(vp(X) for X in g):.4f} "
          f"sorted={[round(vp(X),3) for X in sorted(g, key=vp)]}")
    print(f"  vmod: min={min(X['vmod'] for X in g):.4f} max={max(X['vmod'] for X in g):.4f}")
    print(f"  phi: {Counter(X['phi'] for X in g)} dec: {Counter(X['dec'] for X in g)} "
          f"k: {Counter(X['k'] for X in g)} la: {Counter(X['lines_above'] for X in g)}")
    print(f"  dvp: min={min(X['dvp'] for X in g):+.4f} max={max(X['dvp'] for X in g):+.4f}")
    print(f"  last-line (k==nlines-1): {sum(1 for X in g if X['k']==X['nlines']-1)}/{len(g)}; "
          f"chunkdec: {Counter(FK2[(X['page'],X['block'])]['dec'] for X in g)}")

print('\n--- candidate gates on doc2 26.602 non-first (predict n, count exact) ---')
def score(pred_fn, L, pitch):
    g = [X for X in L if round(X['pitch'], 3) == pitch and X['k'] > 0]
    ok = sum(1 for X in g if pred_fn(X) == X['n'])
    return ok, len(g)
cands = {
    'vp>0.17 -> +1 else 0': lambda X: 1 if vp(X) > 0.17 else 0,
    'vp>0.15 -> +1 else 0': lambda X: 1 if vp(X) > 0.15 else 0,
    'vp<0.10 -> -1 else (1 if vp>0.17 else 0)': lambda X: -1 if vp(X) < 0.10 else (1 if vp(X) > 0.17 else 0),
    'dec==+1 -> +1 else 0': lambda X: 1 if X['dec'] == 1 else 0,
    'dec==+1 -> +1; dec==0 -> 0': lambda X: X['dec'],
    'k==1 -> dec else 0': lambda X: X['dec'] if X['k'] == 1 else 0,
    'last-line & vp>0.15 -> +1': lambda X: 1 if (X['k'] == X['nlines']-1 and vp(X) > 0.15) else 0,
}
for name, fn in cands.items():
    ok, tot = score(fn, D2, 26.602)
    print(f'  {name}: doc2 26.602 {ok}/{tot}')
