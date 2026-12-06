#!/usr/bin/env python3
"""Round 46 (c): fixed neighbourhood features + gate-hunt framing.

Fixes r46a's (d): cell rows have no 'block' key (they carry table/rowseq),
so r46a's anchor filter dropped them all and lines_to_next_table was None
everywhere. Here: order ALL anchor rows on a page by ideal v; walk forward
from the chunk counting body lines until the next cell row (table), next
heading body chunk, or next at_transition body chunk.

Gate-hunt framing (as Round 45 G2): universe = non-first lines where v3.1
predicts 0 (the only lines an add-on ceiling gate could change); positives
= the 4 missed ceilings. A gate ships only with TP=4 FP=0 + mechanism.
"""
import json
from collections import Counter, defaultdict

SCR46 = '/home/hatch/workspace/r46-scratch/'
R45 = '/home/hatch/workspace/r45-scratch/'
R34 = '/home/hatch/workspace/r34-scratch/'

L46 = json.load(open(SCR46 + 'lines46.json'))
# v3.1 predictions (rule copied from r45e_v31.py; r46b computed them in-memory only)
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
_by_chunk = defaultdict(list)
for _L in L46:
    _by_chunk[(_L['page'], _L['block'])].append(_L)
for _ls in _by_chunk.values():
    _ls.sort(key=lambda x: x['k'])
for _L in L46:
    _ls = _by_chunk[(_L['page'], _L['block'])]
    _L['dvp'] = vp(_L) - vp(_ls[0])
    _L['v31'] = v31(_L)
assert sum(1 for _L in L46 if _L['k'] > 0 and _L['v31'] == _L['n']) == 806
EX = json.load(open(R45 + 'features45.json'))
EXK = {(r['page'], r['block']): r for r in EX}
ANCH = json.load(open(R34 + 'anchor_table.json'))

# ---- page order: all anchor rows (body + cell) sorted by ideal v ----
page_rows = defaultdict(list)
for r in ANCH:
    page_rows[int(r['page'])].append(r)
for pg in page_rows:
    page_rows[pg].sort(key=lambda r: float(r['v']))
body_by_page = defaultdict(list)
for r in sorted(EX, key=lambda r: (r['page'], r['block'])):
    body_by_page[r['page']].append(r)

def n_lines_body_row(r):
    return int(r['l1']) - int(r['l0'])

for L in L46:
    pg, blk, k = L['page'], L['block'], L['k']
    ch = EXK[(pg, blk)]
    # position of this chunk in the page's anchor order
    rows = page_rows[pg]
    idx = next(i for i, r in enumerate(rows)
               if r.get('kind') == 'body' and int(r['block']) == blk)
    # lines to next table (cell row): remaining lines in this chunk + body
    # lines of chunks in between
    n = ch['n_lines_chunk'] - k - 1
    dist_table = None
    for r in rows[idx + 1:]:
        if r.get('kind') != 'body':
            dist_table = n
            break
        n += n_lines_body_row(r)
    L['lines_to_next_table'] = dist_table
    # lines to next heading / transition body chunk (EX order)
    bl = body_by_page[pg]
    bidx = next(i for i, r in enumerate(bl) if r['block'] == blk)
    n = ch['n_lines_chunk'] - k - 1
    dh = dt = None
    for r in bl[bidx + 1:]:
        if dh is None and r.get('is_heading'):
            dh = n
        if dt is None and r.get('at_transition'):
            dt = n
        if dh is not None and dt is not None:
            break
        n += r['n_lines_chunk']
    L['lines_to_next_heading'] = dh
    L['lines_to_next_transition'] = dt

json.dump(L46, open(SCR46 + 'lines46.json', 'w'), ensure_ascii=False, indent=1)

NF = [L for L in L46 if L['k'] > 0]
POS = [(1, 5, 2), (71, 174, 1), (78, 192, 1), (95, 279, 1)]
pos = [L for L in NF if (L['page'], L['block'], L['k']) in POS]
CAND = [L for L in NF if L['v31'] == 0]  # lines a ceiling-add gate could change
print(f'non-first: {len(NF)}; v3.1==0 candidates: {len(CAND)}; positives: {len(pos)}')

def cm_gate(name, pred, universe=CAND):
    tp = sum(1 for L in pos if pred(L))
    fn = 4 - tp
    fp = sum(1 for L in universe if pred(L) and (L['page'], L['block'], L['k']) not in POS)
    flag = '  <-- 0-ERROR' if (tp == 4 and fp == 0) else ''
    print(f'  {name:58s} TP={tp} FN={fn} FP={fp}{flag}')
    return tp, fp

print('\n=== (d) fixed neighbourhood values for the 4 positives ===')
for L in pos:
    print(f"  p{L['page']} blk{L['block']} k{L['k']}: to_page_end={L['lines_to_page_end']} "
          f"to_table={L['lines_to_next_table']} to_heading={L['lines_to_next_heading']} "
          f"to_transition={L['lines_to_next_transition']}")
print('  lines_to_page_end distribution: true ceilings (n=+1):',
      sorted(Counter(L['lines_to_page_end'] for L in NF if L['n'] == 1).items()))
print('  lines_to_page_end distribution: floors (n=0):',
      sorted(Counter(L['lines_to_page_end'] for L in NF if L['n'] == 0).items())[:12], '...')

print('\n=== (d) gate hunt: page-end and neighbourhood add-ons (universe v3.1==0) ===')
for T in (2, 3, 4, 5, 6, 8):
    cm_gate(f'lines_to_page_end <= {T}', lambda L, T=T: L['lines_to_page_end'] <= T)
for T in (4, 6, 8, 10):
    cm_gate(f'lines_to_page_end <= {T} & bold & dec=+1',
            lambda L, T=T: L['lines_to_page_end'] <= T and L['bold'] and L['dec'] == 1)
    cm_gate(f'lines_to_page_end <= {T} & bold',
            lambda L, T=T: L['lines_to_page_end'] <= T and L['bold'])
    cm_gate(f'lines_to_page_end <= {T} & k==1',
            lambda L, T=T: L['lines_to_page_end'] <= T and L['k'] == 1)
cm_gate('lines_to_next_table <= 2', lambda L: L['lines_to_next_table'] is not None and L['lines_to_next_table'] <= 2)
cm_gate('lines_to_next_table <= 5', lambda L: L['lines_to_next_table'] is not None and L['lines_to_next_table'] <= 5)
cm_gate('lines_to_next_heading <= 2', lambda L: L['lines_to_next_heading'] is not None and L['lines_to_next_heading'] <= 2)
cm_gate('lines_to_next_transition <= 2', lambda L: L['lines_to_next_transition'] is not None and L['lines_to_next_transition'] <= 2)
cm_gate('lines_to_next_table is None (no table after on page)',
        lambda L: L['lines_to_next_table'] is None)

print('\n=== (e) vs (d): separating blk174/blk192 from the (e)-gate FPs ===')
print('  (e)-gate dec=+1 & bold & vp>0.15 & k==1 FPs + positives, full rows:')
for L in NF:
    key = (L['page'], L['block'], L['k'])
    if (L['dec'] == 1 and L['bold'] and L['vp'] > 0.15 and L['k'] == 1):
        tag = 'POS' if key in POS else ('FP ' if L['n'] != 1 else 'TP?')
        print(f"  [{tag}] p{L['page']} blk{L['block']} k{L['k']} n={L['n']:+d} vp={L['vp']:.4f} "
              f"vmod={L['vmod']:.4f} la={L['lines_above']} to_end={L['lines_to_page_end']} "
              f"to_table={L['lines_to_next_table']} to_head={L['lines_to_next_heading']} "
              f"w_nwords={L['w_nwords']} w_first={L['w_first_word']!r} last_line={L['is_last_line_of_para']}")
print('  (e)-gate without k==1 (vp>0.15): all firings:')
for L in NF:
    if L['dec'] == 1 and L['bold'] and L['vp'] > 0.15:
        key = (L['page'], L['block'], L['k'])
        tag = 'POS' if key in POS else ('FP ' if L['n'] != 1 else 'TP ')
        print(f"  [{tag}] p{L['page']} blk{L['block']} k{L['k']} n={L['n']:+d} vp={L['vp']:.4f} to_end={L['lines_to_page_end']} w_nwords={L['w_nwords']}")

print('\n=== combined: page-end + content ===')
cm_gate('to_end<=4 & w_nwords==1 & bold',
        lambda L: L['lines_to_page_end'] <= 4 and L['w_nwords'] == 1 and L['bold'])
cm_gate('to_end<=4 & bold & vp>0.15',
        lambda L: L['lines_to_page_end'] <= 4 and L['bold'] and L['vp'] > 0.15)
cm_gate('to_end<=4 & bold & dec=+1 & vp>0.15',
        lambda L: L['lines_to_page_end'] <= 4 and L['bold'] and L['dec'] == 1 and L['vp'] > 0.15)
cm_gate('to_end<=4 & (dec=+1 & bold | w_nwords==1 & bold)',
        lambda L: L['lines_to_page_end'] <= 4 and ((L['dec'] == 1 and L['bold']) or (L['w_nwords'] == 1 and L['bold'])))
