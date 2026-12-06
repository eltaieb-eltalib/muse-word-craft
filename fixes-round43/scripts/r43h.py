#!/usr/bin/env python3
"""Round 43 part H — final quantification of the per-line rule.

1. Scan DROP iff bands AND vmod_phi < T (vmod_phi = vmod + phi).
2. Closed-form tree rule (from r43g LAYOUT-ONLY tree) evaluated exactly.
3. Ceiling closed form: pitch_mod<=0.042 AND vmod_phi>0.093, plus R1-analog.
4. Full per-line rule confusion on all 1089 lines + projected exact count.
5. The +1 chunk with dy0 <= -0.20 (the +2 dy0 test's 1 error).
6. Tree-rule predictions for blk191/272/260/192/187/194 lines.
7. The +-2 lines under the rules.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r43-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r43-scratch/features43.json'))
BY = {r['block']: r for r in EX}

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)

def vmod_phi(L):
    return L['vmod'] + L['phi']

print('=== H1. DROP iff bands AND vmod_phi < T (all lines) ===')
for T in (0.08, 0.085, 0.09, 0.0932, 0.095, 0.10, 0.11, 0.12):
    tp = sum(1 for L in LINES if bands(L) and vmod_phi(L) < T and L['n'] == -1)
    fn = sum(1 for L in LINES if not (bands(L) and vmod_phi(L) < T) and L['n'] == -1)
    fp = sum(1 for L in LINES if bands(L) and vmod_phi(L) < T and L['n'] != -1)
    tn = sum(1 for L in LINES if not (bands(L) and vmod_phi(L) < T) and L['n'] != -1)
    print(f'  T={T}: TP={tp} FN={fn} FP={fp} TN={tn} err={fn+fp}')
print('--- same, first lines only ---')
F0 = [L for L in LINES if L['k'] == 0]
for T in (0.09, 0.0932, 0.10):
    tp = sum(1 for L in F0 if bands(L) and vmod_phi(L) < T and L['n'] == -1)
    fn = sum(1 for L in F0 if not (bands(L) and vmod_phi(L) < T) and L['n'] == -1)
    fp = sum(1 for L in F0 if bands(L) and vmod_phi(L) < T and L['n'] != -1)
    print(f'  T={T}: TP={tp} FN={fn} FP={fp} err={fn+fp}')

print('\n=== H2. closed-form tree rule (r43g LAYOUT-ONLY tree) ===')
# Tree (depth<=4), leaves as implemented in r43g:
#   if vmod_phi <= 0.0932:
#     if dec == -1: predict -1
#     else:
#       if lines_above <= 0.5:
#         predict -1 if vmod <= 0.0188 else 0
#       else:
#         predict 0 if pitch <= 35.1885 else -1
#   else:
#     if pitch_mod <= 0.0421: predict +1
#     else: predict 0
# NOTE: dec = chunk first-line n; for k==0 the rule is not applied (first
# lines use the known first-line rules); here evaluate on k>=1 only.
def tree_rule(L):
    vp = vmod_phi(L)
    if vp <= 0.0932:
        if L['dec'] == -1:
            return -1
        if L['lines_above'] <= 0.5:
            return -1 if L['vmod'] <= 0.0188 else 0
        return 0 if L['pitch'] <= 35.1885 else -1
    return 1 if L['pitch_mod'] <= 0.0421 else 0

NF = [L for L in LINES if L['k'] > 0]
ok = sum(1 for L in NF if tree_rule(L) == L['n'])
print(f'non-first lines: tree rule exact {ok}/{len(NF)} = {ok/len(NF):.4f}')
print('confusion (true -> pred):')
for t in (-2, -1, 0, 1, 2):
    sub = [L for L in NF if L['n'] == t]
    if sub:
        print(f'  true {t:+d} (n={len(sub)}): ' +
              str({p: sum(1 for L in sub if tree_rule(L) == p) for p in (-1, 0, 1)}))
# per-chunk baseline on the same set
bok = sum(1 for L in NF if L['dec'] == L['n'])
print(f'per-chunk baseline (predict dec): {bok}/{len(NF)} = {bok/len(NF):.4f}')
print(f'lines the tree fixes vs per-chunk: {sum(1 for L in NF if tree_rule(L)==L["n"] and L["dec"]!=L["n"])}; '
      f'lines it breaks: {sum(1 for L in NF if tree_rule(L)!=L["n"] and L["dec"]==L["n"])}')

print('\n=== H3. ceiling closed form ===')
def ceil_rule(L):
    return L['pitch_mod'] <= 0.0421 and vmod_phi(L) > 0.0932
tp = sum(1 for L in LINES if ceil_rule(L) and L['n'] == 1)
fn = sum(1 for L in LINES if not ceil_rule(L) and L['n'] == 1)
fp = sum(1 for L in LINES if ceil_rule(L) and L['n'] != 1)
print(f'pitch_mod<=0.0421 & vmod_phi>0.0932: TP={tp} FN={fn} FP={fp} (ceilings total 97)')
print('ceilings NOT caught:', [(L['block'], L['page'], L['k'], round(L['vmod'],3), L['phi'], L['bold'], round(L['pitch'],3)) for L in LINES if L['n']==1 and not ceil_rule(L)][:20])
print('false positives:', [(L['block'], L['page'], L['k'], round(L['vmod'],3), L['phi'], L['bold'], round(L['pitch'],3), L['n']) for L in LINES if ceil_rule(L) and L['n']!=1])

print('\n=== H4. full per-line rule (tree DROP + ceiling) on ALL 1089 lines ===')
# first lines: use the r41b first-line package outcome (255/275 exact) as the
# reference; non-first: tree rule. Report the combined projection.
print(f'first lines (r41b package): 255/275 exact')
print(f'non-first lines (tree rule): {ok}/{len(NF)} exact')
print(f'projected total: {255+ok}/1089 = {(255+ok)/1089:.4f}')
print(f'current r61 per-line exact: first 114/275 + non-first {bok}/{len(NF)} = {114+bok}/1089 = {(114+bok)/1089:.4f}')
print(f'current r41b per-line exact (per-chunk shifts): first 255/275 + non-first (dec==n) {bok}/{len(NF)} = {255+bok}/1089 = {(255+bok)/1089:.4f}')

print('\n=== H5. the +1 chunk with dy0 <= -0.20 ===')
for r in EX:
    if r['dec'] == 1 and r['dy0'] is not None and r['dy0'] <= -0.20:
        print(f"  blk{r['block']} p{r['page']} dy0={r['dy0']} vmod={r['vmod_ex']:.4f} "
              f"pitch={r['pitch_ex']:.3f} bold={r['bold_ex']} text={r['text'][:30]!r}")

print('\n=== H6. tree-rule predictions for the target chunks ===')
for b in (191, 192, 272, 260, 187, 194, 37, 38):
    ls = sorted([L for L in LINES if L['block'] == b], key=lambda x: x['k'])
    r = BY[b]
    print(f'blk{b} p{r["page"]} dec={r["dec"]:+d}:')
    for L in ls:
        pred = tree_rule(L) if L['k'] > 0 else '(first line: first-line rule)'
        print(f'   line{L["k"]}: true n={L["n"]:+d} tree_pred={pred} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} vmod_phi={vmod_phi(L):.4f} bands={bands(L)}')

print('\n=== H7. the +-2 lines under the rules ===')
for L in LINES:
    if L['n'] in (2, -2):
        print(f"  blk{L['block']} p{L['page']} k={L['k']} n={L['n']:+d} vmod={L['vmod']:.4f} "
              f"phi={L['phi']:.2f} vmod_phi={vmod_phi(L):.4f} bold={L['bold']} "
              f"pitch={L['pitch']:.3f} pitch_mod={L['pitch_mod']:.3f} dec={L['dec']:+d} "
              f"tree_pred={tree_rule(L) if L['k']>0 else '(first)'} ceil_rule={ceil_rule(L)}")

print('\n=== H8. best DROP rule errors, first lines (E4 rerun, t=0.07 gate phi>0.05 & vmod>0) ===')
def drop_best(L):
    return bands(L) and L['vmod'] < 0.07 and not (L['phi'] > 0.05 and L['vmod'] > 0.0)
for L in F0:
    if drop_best(L) and L['n'] != -1:
        print(f'  FP blk{L["block"]} p{L["page"]} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'pitch={L["pitch"]:.3f} la={L["lines_above"]} tab={L["table_above"]} n={L["n"]}')
for L in F0:
    if not drop_best(L) and L['n'] == -1:
        print(f'  FN blk{L["block"]} p{L["page"]} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'pitch={L["pitch"]:.3f} la={L["lines_above"]} tab={L["table_above"]} n={L["n"]}')
