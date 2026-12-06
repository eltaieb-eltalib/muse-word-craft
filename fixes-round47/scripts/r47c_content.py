#!/usr/bin/env python3
"""Round 47 step 1(c) — is the 26.6 family a content effect?

Compare docx-level paragraph properties across:
  E  = doc2 26.6 error chunks (26.602 multi-line summaries + 26.523 bold FPs)
  T2 = doc2 G5-TP chunks (non-bold 26.523, G5 fires, n=+1 on a non-first line)
  TS = SM  G5-TP chunks (non-bold 26.523, G5 fires, n=+1 on a non-first line)
  H2 = doc2 26.602 single-line heading chunks (dec +2/+1/+0, 1 line)
  HS = SM  26.602 chunks (2, both +2 headings)
Question: does E share a style/numbering/indent/line-spacing that T lacks?
"""
import json, sys
sys.path.insert(0, '/home/hatch/workspace/r47-scratch')
from r47docx import load_docx
from collections import Counter, defaultdict

SM_DOCX = '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.docx'
D2_DOCX = '/home/hatch/workspace/wv-analysis/from-vm/marketing-thesis-final.docx'
SM = json.load(open('/home/hatch/workspace/r45-scratch/lines45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_lines.json'))
SMF = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2F = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))

def vp(X):
    return X['vmod'] + X['phi']

def g5_fires(X):
    return X['pitch_mod'] <= 0.0421 and vp(X) > 0.095

def chunk_groups(L, F):
    Fmap = {(r['page'], r['block']): r for r in F}
    by = defaultdict(list)
    for X in L:
        by[(X['page'], X['block'])].append(X)
    return Fmap, by

SMFmap, SMby = chunk_groups(SM, SMF)
D2Fmap, D2by = chunk_groups(D2, D2F)

# E: doc2 26.602 chunks with >1 line (the summaries) + bold 26.523 chunks blk96/97/98
E = [(pg, blk) for (pg, blk), r in D2Fmap.items()
     if round(r['pitch'], 3) == 26.602 and r['n_lines_chunk'] > 1]
E += [(19, 96), (19, 97), (19, 98)]
# T2: doc2 chunks with a non-first G5-fired line whose n==+1, pitch 26.523, non-bold
T2 = []
for (pg, blk), ls in D2by.items():
    if any(X['k'] > 0 and g5_fires(X) and X['n'] == 1 and round(X['pitch'], 3) == 26.523
           and not X['bold'] for X in ls):
        T2.append((pg, blk))
TS = []
for (pg, blk), ls in SMby.items():
    if any(X['k'] > 0 and g5_fires(X) and X['n'] == 1 and round(X['pitch'], 3) == 26.523
           and not X['bold'] for X in ls):
        TS.append((pg, blk))
H2 = [(pg, blk) for (pg, blk), r in D2Fmap.items()
      if round(r['pitch'], 3) == 26.602 and r['n_lines_chunk'] == 1]
HS = [(pg, blk) for (pg, blk), r in SMFmap.items() if round(r['pitch'], 3) == 26.602]

print(f'E (doc2 26.6 errors): {len(E)} chunks; T2 (doc2 G5-TP 26.523): {len(T2)}; '
      f'TS (SM G5-TP 26.523): {len(TS)}; H2 (doc2 26.602 1-line): {len(H2)}; HS (SM 26.602): {len(HS)}')

SMELS, SMP = load_docx(SM_DOCX)
D2ELS, D2P = load_docx(D2_DOCX)

FIELDS = ['pstyle', 'style_name', 'jc', 'before', 'after', 'line', 'lineRule',
          'keepNext', 'keepLines', 'widowControl', 'ind_left', 'ind_right',
          'ind_first', 'ind_hang', 'outlineLvl', 'numId', 'ilvl',
          'first_bold', 'first_italic', 'first_sz', 'first_szCs',
          'first_font', 'first_fontCs', 'first_color']

def show(name, keys, props, els):
    print(f'\n--- {name} ({len(keys)} chunks) ---')
    for f in FIELDS:
        vals = Counter(props[b].get(f) for _, b in keys if b in props)
        print(f'  {f}: {dict(vals)}')
    # following-paragraph props (next body element if it is a paragraph)
    nf = []
    for _, b in keys:
        if b + 1 in props:
            nf.append(props[b + 1])
    if nf:
        print('  NEXT para:')
        for f in ['pstyle', 'jc', 'before', 'after', 'line', 'lineRule', 'first_bold', 'first_sz']:
            print(f'    {f}: {dict(Counter(p.get(f) for p in nf))}')
    print('  first texts:', [props[b]['first_text'][:24] for _, b in keys[:6] if b in props])

show('E  doc2 26.6 errors', E, D2P, D2ELS)
show('T2 doc2 G5-TP 26.523', T2, D2P, D2ELS)
show('TS SM G5-TP 26.523', TS, SMP, SMELS)
show('H2 doc2 26.602 1-line', H2, D2P, D2ELS)
show('HS SM 26.602', HS, SMP, SMELS)
