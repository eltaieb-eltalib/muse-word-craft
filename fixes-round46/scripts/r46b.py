#!/usr/bin/env python3
"""Round 46 (b): discriminator tests for the 4 missed ceilings.

Positives: blk5 k2, blk174 k1, blk192 k1, blk279 k1 (true n=+1, v3.1 pred 0).
Universe: 813 non-first lines (clean scope). A discriminator ships only with
0 errors (TP=4, FP=0) AND a plausible mechanism.

Features tested (from lines46.json):
 (a) later-line content: w_nwords, w_first/last cls+ch+word, w_has_digit,
     w_has_latin, nx_* (next line), w_last_ch punctuation
 (b) keep behaviour: keepNext/keepLines/widowControl, is_last_line_of_para,
     keepNext_to_heading/table, prev_keepNext
 (c) next line's decision n_next (contingency)
 (d) neighbourhood: lines_to_page_end / _next_table / _next_heading /
     _next_transition (threshold scans)
 (e) "second ceiling in a ceilinging chunk": dec=+1 & bold & vp>X
"""
import json
from collections import Counter, defaultdict

SCR46 = '/home/hatch/workspace/r46-scratch/'
L46 = json.load(open(SCR46 + 'lines46.json'))

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)
def vp(L):
    return L['vmod'] + L['phi']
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
def v31(L):
    if L['k'] == 0:
        return None
    if drop_rule(L):
        return -1
    if ceil_rule(L):
        return 1
    return 0

# add dvp (needed by v3.1)
by_chunk = defaultdict(list)
for L in L46:
    by_chunk[(L['page'], L['block'])].append(L)
for ls in by_chunk.values():
    ls.sort(key=lambda x: x['k'])
for L in L46:
    ls = by_chunk[(L['page'], L['block'])]
    L['dvp'] = vp(L) - vp(ls[0])
    L['v31'] = v31(L)

NF = [L for L in L46 if L['k'] > 0]
POS = [(1, 5, 2), (71, 174, 1), (78, 192, 1), (95, 279, 1)]
pos = [L for L in NF if (L['page'], L['block'], L['k']) in POS]
assert len(pos) == 4
assert all(L['n'] == 1 and L['v31'] == 0 for L in pos), [(L['n'], L['v31']) for L in pos]
print(f'non-first lines: {len(NF)}; positives (missed ceilings): {len(pos)}')
print(f"v3.1 re-check on lines46: {sum(1 for L in NF if L['v31']==L['n'])}/{len(NF)} exact")

def logical(w):
    """Stored bbox word is visual-order; reverse to logical for identity checks."""
    return w[::-1] if w else w

def cm(name, pred):
    tp = sum(1 for L in pos if pred(L))
    fn = 4 - tp
    fp = sum(1 for L in NF if pred(L) and (L['page'], L['block'], L['k']) not in POS)
    tn = len(NF) - tp - fn - fp
    flag = '  <-- 0-ERROR' if (tp == 4 and fp == 0) else ''
    print(f'  {name:55s} TP={tp} FN={fn} FP={fp} TN={tn}{flag}')
    return tp, fp

print('\n=== (a) later-line content ===')
print('--- positives: feature values ---')
for L in pos:
    print(f"  p{L['page']} blk{L['block']} k{L['k']}: w_nwords={L['w_nwords']} "
          f"w_first={logical(L['w_first_word'])!r}({L['w_first_cls']}) "
          f"w_last={logical(L['w_last_word'])!r}({L['w_last_cls']}, ch={L['w_last_ch']!r}) "
          f"w_digit={L['w_has_digit']} w_latin={L['w_has_latin']} "
          f"nx_first={logical(L['nx_first_word']) if L['nx_first_word'] else None!r}({L['nx_first_cls']}) "
          f"nx_nwords={L['nx_nwords']} n_next={L['n_next']}")
print('--- candidate gates (non-first lines) ---')
cm('w_nwords == 1', lambda L: L['w_nwords'] == 1)
cm('w_nwords <= 2', lambda L: L['w_nwords'] is not None and L['w_nwords'] <= 2)
cm('w_last_cls == other (punct)', lambda L: L['w_last_cls'] == 'other')
cm('w_last_ch == "."', lambda L: L['w_last_ch'] == '.')
cm('w_has_digit', lambda L: L['w_has_digit'] is True)
cm('w_has_latin', lambda L: L['w_has_latin'] is True)
cm('w_first_cls == digit', lambda L: L['w_first_cls'] == 'digit')
cm('w_last_cls == digit', lambda L: L['w_last_cls'] == 'digit')
cm('nx_first_cls == other (bullet etc)', lambda L: L['nx_first_cls'] == 'other')
cm('nx_starts_bullet (nx_first_word == bullet)', lambda L: L['nx_first_word'] == '•')
cm('nx_has_digit', lambda L: L['nx_has_digit'] is True)
cm('nx_nwords == 1', lambda L: L['nx_nwords'] == 1)
cm('w_nwords==1 & bold', lambda L: L['w_nwords'] == 1 and L['bold'])
cm('w_nwords==1 & dec=+1', lambda L: L['w_nwords'] == 1 and L['dec'] == 1)
# distributions of categorical features among positives vs all ceilings vs floors
for feat in ('w_first_cls', 'w_last_cls', 'nx_first_cls'):
    print(f'  {feat}: positives={Counter(L[feat] for L in pos)} '
          f'all-ceilings(n=+1)={Counter(L[feat] for L in NF if L["n"]==1)} '
          f'floors(n=0)={Counter(L[feat] for L in NF if L["n"]==0)}')
for feat in ('w_nwords', 'nx_nwords'):
    print(f'  {feat}: positives={sorted(L[feat] for L in pos if L[feat] is not None)} '
          f'ceilings range={min(L[feat] for L in NF if L["n"]==1 and L[feat] is not None)}..'
          f'{max(L[feat] for L in NF if L["n"]==1 and L[feat] is not None)}')

print('\n=== (b) paragraph keep behaviour ===')
print('--- positives: keep values ---')
for L in pos:
    print(f"  p{L['page']} blk{L['block']} k{L['k']}: keepNext={L['keepNext']} keepLines={L['keepLines']} "
          f"widowControl={L['widowControl']} last_line_of_para={L['is_last_line_of_para']} "
          f"last_chunk={L['is_last_chunk_of_para']} prev_keepNext={L['prev_keepNext']} "
          f"next_type={L['next_type']} next_pstyle={L['next_pstyle']} next_jc={L['next_jc']} "
          f"keepNext_to_heading={L['keepNext_to_heading']} keepNext_to_table={L['keepNext_to_table']} "
          f"is_heading={L['is_heading']} pstyle={L['pstyle']}")
print('--- candidate gates ---')
cm('keepNext', lambda L: L['keepNext'] is True)
cm('keepLines', lambda L: L['keepLines'] is True)
cm('widowControl', lambda L: L['widowControl'] is True)
cm('is_last_line_of_para', lambda L: L['is_last_line_of_para'] is True)
cm('keepNext & last_line_of_para', lambda L: L['keepNext'] is True and L['is_last_line_of_para'] is True)
cm('keepNext_to_heading', lambda L: L['keepNext_to_heading'] is True)
cm('keepNext_to_table', lambda L: L['keepNext_to_table'] is True)
cm('prev_keepNext', lambda L: L['prev_keepNext'] is True)
cm('next is heading (pstyle)', lambda L: (L['next_pstyle'] or '').lower().startswith('heading'))
cm('next_type == table/cell', lambda L: L['next_type'] in ('table', 'cell'))
print(f"  keepNext overall: {Counter(L['keepNext'] for L in NF)}; "
      f"keepLines: {Counter(L['keepLines'] for L in NF)}; widowControl: {Counter(L['widowControl'] for L in NF)}")
print(f"  next_type values: {Counter(L['next_type'] for L in NF)}")
print(f"  next_pstyle values (top): {Counter(L['next_pstyle'] for L in NF).most_common(8)}")

print('\n=== (c) following line decision ===')
print('  n_next x true n (non-first lines):')
tab = Counter((L['n'], L['n_next']) for L in NF)
for n in sorted(set(L['n'] for L in NF)):
    print(f'    true n={n:+d}: ' + ', '.join(f'n_next={nn}: {tab[(n, nn)]}' for nn in sorted(set(L['n_next'] for L in NF), key=lambda x: (x is None, x))))
print('  positives n_next:', [(L['page'], L['block'], L['k'], L['n_next'], L['next_kind']) for L in pos])
cm('n_next == -1 (ceiling followed by drop)', lambda L: L['n_next'] == -1)
cm('n_next == +1', lambda L: L['n_next'] == 1)
cm('n_next is None (last body line on page)', lambda L: L['n_next'] is None)
cm('n_next == 0', lambda L: L['n_next'] == 0)

print('\n=== (d) vertical neighbourhood (threshold scans) ===')
for feat in ('lines_to_page_end', 'lines_to_next_table', 'lines_to_next_heading', 'lines_to_next_transition'):
    pv = sorted(L[feat] for L in pos if L[feat] is not None)
    print(f'  {feat}: positives={pv}')
    # best single threshold either direction over non-first lines
    allv = sorted(set(L[feat] for L in NF if L[feat] is not None))
    best = (10**9, None)
    for t in allv:
        e1 = sum(1 for L in pos if not (L[feat] is not None and L[feat] <= t)) + \
             sum(1 for L in NF if (L['page'], L['block'], L['k']) not in POS and L[feat] is not None and L[feat] <= t)
        e2 = sum(1 for L in pos if not (L[feat] is not None and L[feat] >= t)) + \
             sum(1 for L in NF if (L['page'], L['block'], L['k']) not in POS and L[feat] is not None and L[feat] >= t)
        for e, d in ((e1, f'pos<={t}'), (e2, f'pos>={t}')):
            if e < best[0]:
                best = (e, d)
    print(f'    best single threshold: errors={best[0]} ({best[1]}) over {len(NF)} lines')

print('\n=== (e) second ceiling in a ceilinging chunk ===')
for L in pos:
    print(f"  p{L['page']} blk{L['block']} k{L['k']}: dec={L['dec']:+d} bold={L['bold']} vp={L['vp']:.4f} "
          f"vmod={L['vmod']:.4f} pitch={round(L['pitch'],3)} la={L['lines_above']} k={L['k']}")
cm('dec=+1', lambda L: L['dec'] == 1)
cm('dec=+1 & bold', lambda L: L['dec'] == 1 and L['bold'])
for X in (0.13, 0.15, 0.17, 0.19):
    cm(f'dec=+1 & bold & vp>{X}', lambda L, X=X: L['dec'] == 1 and L['bold'] and L['vp'] > X)
cm('dec=+1 & bold & vp>0.15 & k==1', lambda L: L['dec'] == 1 and L['bold'] and L['vp'] > 0.15 and L['k'] == 1)
cm('dec=+1 & vp>0.15', lambda L: L['dec'] == 1 and L['vp'] > 0.15)
cm('bold & vp>0.15 & k==1', lambda L: L['bold'] and L['vp'] > 0.15 and L['k'] == 1)
# what do the FPs of the closest (e)-gate look like?
print('  FPs of dec=+1 & bold & vp>0.15 & k==1:')
for L in NF:
    if L['dec'] == 1 and L['bold'] and L['vp'] > 0.15 and L['k'] == 1 and (L['page'], L['block'], L['k']) not in POS:
        print(f"    p{L['page']} blk{L['block']} k{L['k']} n={L['n']:+d} vp={L['vp']:.4f} vmod={L['vmod']:.4f} "
              f"pitch={round(L['pitch'],3)} v31={L['v31']} w_first={logical(L['w_first_word'])!r} w_nwords={L['w_nwords']}")

print('\n=== combined: content + (e) ===')
cm('dec=+1 & bold & vp>0.15 & k==1 & w_nwords==1',
   lambda L: L['dec'] == 1 and L['bold'] and L['vp'] > 0.15 and L['k'] == 1 and L['w_nwords'] == 1)
cm('w_nwords==1 & (dec=+1 | vp>0.19)',
   lambda L: L['w_nwords'] == 1 and (L['dec'] == 1 or L['vp'] > 0.19))
