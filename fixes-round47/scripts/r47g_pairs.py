#!/usr/bin/env python3
"""Round 47 step 3 (pairs) — systematic separator search for +2 vs +1 bold.

Features per first-line chunk (dec +2 vs +1 bold, combined 16 vs 115):
docx props (style/outline/spacing/keep/line/num/indent/jc/size/bold/font),
layout (pitch/vmod/phi/la/at_top/prev_dec/prev_type/prev_table/n_lines),
next-para props, text length. Test every single predicate and every PAIR
of predicates for TP=16 FP=0 separation.
"""
import json, sys, itertools
sys.path.insert(0, '/home/hatch/workspace/r47-scratch')
from r47docx import load_docx

SM_DOCX = '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.docx'
D2_DOCX = '/home/hatch/workspace/wv-analysis/from-vm/marketing-thesis-final.docx'
SMF = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2F = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))
SMELS, SMP = load_docx(SM_DOCX)
D2ELS, D2P = load_docx(D2_DOCX)

def build(F, P):
    Fmap = {(r['page'], r['block']): r for r in F}
    rows = []
    for r in F:
        if r['l0'] != 0 or not r['bold_ex']:
            continue
        if r['dec'] not in (1, 2):
            continue
        pg, b = r['page'], r['block']
        p = P.get(b, {})
        nx = P.get(b + 1, {})
        pv = P.get(b - 1, {})
        d = {'doc': 'SM' if F is SMF else 'D2', 'key': (pg, b), 'y': r['dec'],
             'pstyle': p.get('pstyle'), 'ol': p.get('outlineLvl'),
             'sb': p.get('before'), 'sa': p.get('after'),
             'line': p.get('line'), 'lineRule': p.get('lineRule'),
             'kN': p.get('keepNext'), 'kL': p.get('keepLines'), 'wc': p.get('widowControl'),
             'jc': p.get('jc'), 'num': p.get('numId'),
             'indL': p.get('ind_left'), 'indR': p.get('ind_right'),
             'sz': p.get('first_sz'), 'szCs': p.get('first_szCs'),
             'pitch': round(r['pitch'], 3), 'vmod': round(r['vmod'], 4),
             'phi': r['phi'], 'la': r['lines_above'], 'at_top': r['at_top'],
             'nlines': r['n_lines_chunk'], 'prev_dec': r.get('prev_dec'),
             'prev_type': r.get('prev_type'), 'prev_table': r.get('prev_table'),
             'prev_pstyle': r.get('prev_pstyle'),
             'next_pstyle': nx.get('pstyle'), 'next_sb': nx.get('before'),
             'next_sa': nx.get('after'), 'next_kN': nx.get('keepNext'),
             'next_jc': nx.get('jc'), 'next_sz': nx.get('first_sz'),
             'next_bold': nx.get('first_bold'),
             'prev_sb': pv.get('before'), 'prev_sa': pv.get('after'),
             'prev_kN': pv.get('keepNext'),
             'text_len': len(p.get('full_text', '')),
             'first_word': (p.get('full_text', '').split() or [''])[0][:12],
             }
        rows.append(d)
    return rows

R = build(SMF, SMP) + build(D2F, D2P)
pos = [r for r in R if r['y'] == 2]
neg = [r for r in R if r['y'] == 1]
print(f'combined: +2={len(pos)} +1bold={len(neg)}')

# candidate unary predicates: (name, fn)
preds = []
def cat(name, field):
    vals = sorted(set(r[field] for r in R), key=lambda v: str(v))
    for v in vals:
        preds.append((f'{field}=={v!r}', lambda r, f=field, v=v: r[f] == v))
        preds.append((f'{field}!={v!r}', lambda r, f=field, v=v: r[f] != v))
def num(name, field, cuts):
    for c in cuts:
        preds.append((f'{field}<={c}', lambda r, f=field, c=c: r[f] is not None and r[f] <= c))
        preds.append((f'{field}>{c}', lambda r, f=field, c=c: r[f] is not None and r[f] > c))
    preds.append((f'{field} is None', lambda r, f=field: r[f] is None))
    preds.append((f'{field} is not None', lambda r, f=field: r[f] is not None))

for f in ('pstyle', 'ol', 'line', 'lineRule', 'kN', 'kL', 'wc', 'jc', 'num',
          'prev_type', 'prev_table', 'next_pstyle', 'next_jc', 'next_bold',
          'prev_pstyle', 'pitch'):
    cat(f, f)
for f, cuts in (('sb', [0, 120, 160, 240, 360]), ('sa', [0, 60, 80, 160, 240]),
                ('sz', [28, 32]), ('vmod', [0.02, 0.04, 0.06, 0.08, 0.10]),
                ('phi', [0.02, 0.05, 0.07]), ('la', [0, 1, 2, 5, 10]),
                ('nlines', [1, 2]), ('text_len', [5, 10, 15, 20, 30]),
                ('prev_dec', [-1, 0, 1]), ('next_sb', [0, 120, 240]),
                ('next_sa', [0, 60, 80, 160])):
    num(f, f, cuts)
for f in ('at_top',):
    preds.append((f'{f}==True', lambda r, f=f: r[f] is True))
    preds.append((f'{f}==False', lambda r, f=f: r[f] is False))

def ev(fn):
    tp = sum(1 for r in pos if fn(r)); fp = sum(1 for r in neg if fn(r))
    return tp, fp

best = []
for name, fn in preds:
    tp, fp = ev(fn)
    best.append((tp, -fp, name))
best.sort(reverse=True)
print('top single predicates (TP, FP):')
for tp, nfp, name in best[:12]:
    print(f'  TP={tp} FP={-nfp}: {name}')

print('pair search (TP=16, FP=0):')
found = []
for (n1, f1), (n2, f2) in itertools.combinations(preds, 2):
    tp = sum(1 for r in pos if f1(r) and f2(r))
    if tp < 16:
        continue
    fp = sum(1 for r in neg if f1(r) and f2(r))
    if fp == 0:
        found.append((n1, n2))
        print(f'  CLEAN PAIR: {n1} AND {n2}')
print(f'pairs tested: {len(preds)*(len(preds)-1)//2}; clean pairs: {len(found)}')
# closest pairs: TP=16 with fewest FP
close = []
for (n1, f1), (n2, f2) in itertools.combinations(preds, 2):
    tp = sum(1 for r in pos if f1(r) and f2(r))
    if tp != 16:
        continue
    fp = sum(1 for r in neg if f1(r) and f2(r))
    close.append((fp, n1, n2))
close.sort()
print('closest TP=16 pairs (fewest FP):')
for fp, n1, n2 in close[:10]:
    print(f'  FP={fp}: {n1} AND {n2}')
# +2 rows: la / at_top / prev context, to eyeball the gap
print('\n+2 rows (la, at_top, prev_dec, prev_type, prev_table, pitch, vmod, phi):')
for r in pos:
    print(f"  {r['doc']} p{r['key'][0]} blk{r['key'][1]} la={r['la']} at_top={r['at_top']} "
          f"prev_dec={r['prev_dec']} prev_type={r['prev_type']} prev_table={r['prev_table']} "
          f"pitch={r['pitch']} vmod={r['vmod']} phi={r['phi']} line={r['line']} kN={r['kN']} "
          f"sb={r['sb']} sa={r['sa']} text={r['first_word']!r}")
