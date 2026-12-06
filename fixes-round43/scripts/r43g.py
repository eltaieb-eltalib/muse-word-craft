#!/usr/bin/env python3
"""Round 43 part G — corrected per-line tree (keyed by (page,block)).

Fixes the r43f bug (BY keyed by block only -> wrong chunk for multi-page
paragraphs; 206 rows lost). Features are engine-observable at emit time.
Also brute-forces the sequential-ideal family:
  n_k = round_mode((n_{k-1}*0.12 + (vmod_k - vmod_{k-1}) + c) / 0.12)
for c in [-0.06, 0.06] and modes floor/ceil/round.
"""
import json, math, re
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r43-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r43-scratch/features43.json'))
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
EXK = {(r['page'], r['block']): r for r in EX}

def parse_bbox(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    pages = re.split(r'<page ', txt)[1:]
    out = {}
    for i, pg in enumerate(pages, start=1):
        words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pg)
        out[i] = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in words]
    return out
WB = parse_bbox('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/comparison-baseline/word-bbox.xml')
AR = set(range(0x0600, 0x0700)) | set(range(0xFB50, 0xFE00)) | set(range(0xFE70, 0xFF00))
def cls(ch):
    o = ord(ch)
    if o in AR: return 0
    if ch.isdigit() or o in range(0x0660, 0x066A) or o in range(0x06F0, 0x06FA): return 1
    if ch.isalpha(): return 2
    return 3
def line_content(pg, blk, k):
    r = EXK[(pg, blk)]; t = TMK[(pg, blk)]
    dys = r['dys']
    if k >= len(dys): return None
    base_k = float(t['v']) + float(t['shift']) + k * float(t['pitch']) - dys[k]
    pred_ink = base_k - r['asc_ex']
    near = [w for w in WB[pg] if abs(w[1] - pred_ink) < 2.5]
    if not near: return None
    near.sort(key=lambda w: -w[0])
    n_ar = sum(1 for w in near if any(ord(c) in AR for c in w[4]))
    rtl = n_ar >= len(near) / 2
    if rtl:
        first_w, last_w = near[0][4], near[-1][4]
        first_ch = first_w[::-1][0] if first_w else ''
        last_ch = last_w[::-1][-1] if last_w else ''
    else:
        first_w, last_w = near[-1][4], near[0][4]
        first_ch = first_w[0] if first_w else ''
        last_ch = last_w[-1] if last_w else ''
    return dict(nwords=len(near), first_cls=cls(first_ch) if first_ch else 3,
                last_cls=cls(last_ch) if last_ch else 3,
                has_digit=1 if any(any(c.isdigit() for c in w[4]) for w in near) else 0,
                starts_bullet=1 if first_ch == '•' else 0)

by_chunk = defaultdict(list)
for L in LINES:
    by_chunk[(L['page'], L['block'])].append(L)
for ls in by_chunk.values():
    ls.sort(key=lambda x: x['k'])

def jumps_below(y):
    return sum(1 for j in (251.00, 418.53, 586.05) if y >= j)

rows = []
n_nocontent = 0
for (pg, blk), ls in by_chunk.items():
    r = EXK[(pg, blk)]
    for i, L in enumerate(ls):
        if L['k'] == 0 or L['n'] not in (-1, 0, 1):
            continue
        c = line_content(pg, blk, L['k'])
        if c is None:
            n_nocontent += 1
            c = dict(nwords=-1, first_cls=-1, last_cls=-1, has_digit=-1, starts_bullet=-1)
        yk = r['v_ex'] + L['k'] * r['pitch_ex']
        rows.append(dict(
            page=pg, block=blk, k=L['k'], y=L['n'],
            vmod=L['vmod'], phi=L['phi'], pitch_mod=L['pitch_mod'],
            asc_mod=L['asc_mod'], desc_mod=L['desc_mod'],
            bold=1 if L['bold'] else 0, lines_above=L['lines_above'],
            pitch=L['pitch'], size=L['size'] if L['size'] is not None else -1,
            n_prev=ls[i-1]['n'], dec=ls[0]['n'],
            is_cont=1 if r['is_continuation'] else 0,
            line_idx=r['line_idx_in_para'], para_lines=r['para_lines_all'],
            yk=yk, band=jumps_below(yk), vmod_phi=L['vmod'] + L['phi'],
            nwords=c['nwords'], first_cls=c['first_cls'], last_cls=c['last_cls'],
            has_digit=c['has_digit'], starts_bullet=c['starts_bullet']))
print(f'rows: {len(rows)} (non-first, n in -1/0/+1); content missing: {n_nocontent}')
print('target dist:', Counter(r['y'] for r in rows))

LAYOUT_FEATS = ['vmod', 'phi', 'pitch_mod', 'asc_mod', 'desc_mod', 'bold', 'k',
                'lines_above', 'pitch', 'size', 'n_prev', 'dec', 'is_cont',
                'line_idx', 'para_lines', 'yk', 'band', 'vmod_phi']
ALL_FEATS = LAYOUT_FEATS + ['nwords', 'first_cls', 'last_cls', 'has_digit', 'starts_bullet']

def gini(ys):
    n = len(ys)
    if n == 0: return 0.0
    c = Counter(ys)
    return 1.0 - sum((v / n) ** 2 for v in c.values())

def best_split(data, feats, min_leaf=20):
    base = gini([d['y'] for d in data])
    best = None
    for f in feats:
        vals = sorted(set(d[f] for d in data))
        if len(vals) < 2: continue
        cands = [(a + b) / 2 for a, b in zip(vals, vals[1:])]
        if len(cands) > 60:
            step = len(cands) / 60
            cands = [cands[int(i * step)] for i in range(60)]
        for t in cands:
            lo = [d for d in data if d[f] <= t]
            hi = [d for d in data if d[f] > t]
            if len(lo) < min_leaf or len(hi) < min_leaf: continue
            imp = (len(lo) * gini([d['y'] for d in lo]) + len(hi) * gini([d['y'] for d in hi])) / len(data)
            gain = base - imp
            if best is None or gain > best[0]:
                best = (gain, f, t, lo, hi)
    return best

def fit(data, feats, depth=0, max_depth=4, min_leaf=20):
    ys = [d['y'] for d in data]
    maj = Counter(ys).most_common(1)[0][0]
    node = dict(pred=maj, n=len(data), dist=dict(Counter(ys)))
    if depth >= max_depth or len(data) < 2 * min_leaf or gini(ys) == 0:
        return node
    b = best_split(data, feats, min_leaf)
    if b is None or b[0] <= 0.001:
        return node
    gain, f, t, lo, hi = b
    node.update(feat=f, thr=t, gain=round(gain, 4),
                left=fit(lo, feats, depth + 1, max_depth, min_leaf),
                right=fit(hi, feats, depth + 1, max_depth, min_leaf))
    return node

def predict(node, d):
    while 'feat' in node:
        node = node['left'] if d[node['feat']] <= node['thr'] else node['right']
    return node['pred']

def show(node, ind=0):
    print('  ' * ind + f"n={node['n']} dist={node['dist']} -> pred {node['pred']:+d}")
    if 'feat' in node:
        print('  ' * ind + f"if {node['feat']} <= {node['thr']:.4f} (gain {node['gain']}):")
        show(node['left'], ind + 1)
        print('  ' * ind + 'else:')
        show(node['right'], ind + 1)

def accuracy(node, data):
    return sum(1 for d in data if predict(node, d) == d['y']) / len(data)

for name, feats in [('LAYOUT-ONLY', LAYOUT_FEATS), ('LAYOUT+CONTENT', ALL_FEATS)]:
    tree = fit(rows, feats)
    print(f'\n=== tree {name} (depth<=4) ===')
    show(tree)
    print(f'train acc: {accuracy(tree, rows):.4f}')
    tr = [d for d in rows if d['page'] % 2 == 1]
    te = [d for d in rows if d['page'] % 2 == 0]
    tree2 = fit(tr, feats)
    print(f'held-out (odd->even): train {accuracy(tree2, tr):.4f} test {accuracy(tree2, te):.4f}')
    print(f'per-chunk baseline on all rows: {sum(1 for d in rows if d["dec"]==d["y"])/len(rows):.4f}; '
          f'on even pages: {sum(1 for d in te if d["dec"]==d["y"])/len(te):.4f}')
    print('confusion (true -1/0/+1 -> pred):')
    for t in (-1, 0, 1):
        print(f'  true {t:+d}: ' + str({p: sum(1 for d in rows if d["y"] == t and predict(tree, d) == p) for p in (-1, 0, 1)}))

# ---- sequential-ideal brute force ----
print('\n=== sequential-ideal family: n_k = mode((n_prev*0.12 + dvmod + c)/0.12) ===')
# d_k = n_prev*0.12 + (vmod_k - vmod_{k-1}); predict n_k by floor/ceil/round((d_k + c)/0.12)
seq = []
for (pg, blk), ls in by_chunk.items():
    for i, L in enumerate(ls):
        if i == 0: continue
        seq.append((L, ls[i-1]))
print(f'sequential pairs: {len(seq)} (incl. n=+/-2 targets)')
import math as m
for mode in ('floor', 'ceil', 'round'):
    best = None
    for ci in range(-12, 13):
        c = ci * 0.005
        ok = 0
        for L, P in seq:
            d = P['n'] * 0.12 + (L['vmod'] - P['vmod']) + c
            if mode == 'floor': pred = m.floor(d / 0.12 + 1e-9)
            elif mode == 'ceil': pred = m.ceil(d / 0.12 - 1e-9)
            else: pred = m.floor(d / 0.12 + 0.5)
            if pred == L['n']: ok += 1
        if best is None or ok > best[1]:
            best = (c, ok)
    print(f'  mode={mode}: best c={best[0]:+.3f} acc={best[1]}/{len(seq)} = {best[1]/len(seq):.4f}')

json.dump(rows, open('/home/hatch/workspace/r43-scratch/treerows43b.json', 'w'), ensure_ascii=False, indent=1)
