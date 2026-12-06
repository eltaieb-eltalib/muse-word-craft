#!/usr/bin/env python3
"""Round 47 step 3 — first-line +2 headings vs +1 headings, both documents.

SM: 6 +2 first-line chunks; doc2: 10. Compare FULL pPr/style/spacing of
+2 vs +1 (bold) headings: style name, outline level, space_before/after,
keepNext/keepLines, line spacing, font size/bold, numbering, indent, and
the FOLLOWING paragraph's properties. Test single features and pairs for
a clean separator on the combined set.
"""
import json, sys
sys.path.insert(0, '/home/hatch/workspace/r47-scratch')
from r47docx import load_docx
from collections import Counter

SM_DOCX = '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.docx'
D2_DOCX = '/home/hatch/workspace/wv-analysis/from-vm/marketing-thesis-final.docx'
SMF = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2F = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))

SMELS, SMP = load_docx(SM_DOCX)
D2ELS, D2P = load_docx(D2_DOCX)

def groups(F, P, els, label):
    plus2 = [(r['page'], r['block']) for r in F if r['dec'] == 2 and r['l0'] == 0]
    plus1 = [(r['page'], r['block']) for r in F if r['dec'] == 1 and r['l0'] == 0 and r['bold_ex']]
    plus1nb = [(r['page'], r['block']) for r in F if r['dec'] == 1 and r['l0'] == 0 and not r['bold_ex']]
    print(f'{label}: +2 first-line chunks={len(plus2)}; +1 bold first-line={len(plus1)}; +1 non-bold={len(plus1nb)}')
    return plus2, plus1, plus1nb

SM2, SM1, SM1nb = groups(SMF, SMP, SMELS, 'SM  ')
D22, D21, D21nb = groups(D2F, D2P, D2ELS, 'doc2')

def dump(name, keys, P, els):
    print(f'\n--- {name} ({len(keys)}) ---')
    for pg, b in keys:
        p = P.get(b, {})
        nxt = P.get(b + 1, {})
        print(f"  p{pg} blk{b} style={p.get('pstyle')}({p.get('style_name')}) ol={p.get('outlineLvl')} "
              f"sb={p.get('before')} sa={p.get('after')} line={p.get('line')}/{p.get('lineRule')} "
              f"kN={p.get('keepNext')} kL={p.get('keepLines')} wc={p.get('widowControl')} "
              f"jc={p.get('jc')} indL={p.get('ind_left')} indR={p.get('ind_right')} "
              f"indF={p.get('ind_first')} indH={p.get('ind_hang')} num={p.get('numId')}/{p.get('ilvl')} "
              f"sz={p.get('first_sz')} szCs={p.get('first_szCs')} b={p.get('first_bold')} "
              f"font={p.get('first_fontCs')} | next: style={nxt.get('pstyle')} sb={nxt.get('before')} "
              f"sa={nxt.get('after')} kN={nxt.get('keepNext')} jc={nxt.get('jc')} sz={nxt.get('first_sz')} "
              f"b={nxt.get('first_bold')} | {p.get('first_text','')[:26]!r} / {p.get('full_text','')[:40]!r}")

dump('SM +2', SM2, SMP, SMELS)
dump('SM +1 bold', SM1, SMP, SMELS)
dump('doc2 +2', D22, D2P, D2ELS)
dump('doc2 +1 bold', D21, D2P, D2ELS)

# --- separator search: single features and pairs over combined +2 (16) vs +1 bold ---
ALL2 = [('SM', k) for k in SM2] + [('D2', k) for k in D22]
ALL1 = [('SM', k) for k in SM1] + [('D2', k) for k in D21]
PMAP = {'SM': SMP, 'D2': D2P}
FMAP = {'SM': { (r['page'], r['block']): r for r in SMF},
        'D2': { (r['page'], r['block']): r for r in D2F}}

def feat(doc, key, fname):
    pg, b = key
    p = PMAP[doc].get(b, {})
    f = FMAP[doc].get(key, {})
    if fname == 'pitch': return round(f.get('pitch', 0), 3)
    if fname == 'nlines': return f.get('n_lines_chunk')
    if fname == 'sb_pt': return (p.get('before') or 0) / 20.0
    if fname == 'sa_pt': return (p.get('after') or 0) / 20.0
    if fname == 'size_pt': return (p.get('first_sz') or 0) / 2.0
    if fname == 'next_sb_pt': return (PMAP[doc].get(b+1, {}).get('before') or 0) / 20.0
    if fname == 'next_sa_pt': return (PMAP[doc].get(b+1, {}).get('after') or 0) / 20.0
    if fname == 'vmod': return round(f.get('vmod', 0), 4)
    if fname == 'shift': return round(f.get('shift', 0), 3)
    return p.get(fname)

FEATS = ['pstyle', 'style_name', 'outlineLvl', 'before', 'after', 'line', 'lineRule',
         'keepNext', 'keepLines', 'widowControl', 'jc', 'ind_left', 'ind_right',
         'ind_first', 'ind_hang', 'numId', 'ilvl', 'first_bold', 'first_sz',
         'first_szCs', 'first_fontCs', 'pitch', 'nlines', 'sb_pt', 'sa_pt',
         'size_pt', 'vmod', 'shift']
print('\n=== single-feature separation (+2 vs +1 bold, combined 16 vs N) ===')
for fn in FEATS:
    v2 = Counter(feat(d, k, fn) for d, k in ALL2)
    v1 = Counter(feat(d, k, fn) for d, k in ALL1)
    only2 = set(v2) - set(v1)
    only1 = set(v1) - set(v2)
    if only2 or only1:
        print(f'  {fn}: +2 values {dict(v2)} | +1bold values {dict(v1)} | only-in-+2: {sorted(only2, key=str)}')
    else:
        print(f'  {fn}: IDENTICAL value sets {dict(v2)}')
