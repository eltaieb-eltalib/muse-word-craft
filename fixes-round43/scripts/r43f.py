#!/usr/bin/env python3
"""Round 43 part F — decision-tree fit for the per-line decision n_k.

Target: n in {-1, 0, +1} on NON-first lines (k>=1), features all
engine-observable at emit time (the engine places lines sequentially, so
its own previous decision n_prev and the chunk's first-line decision dec
are legitimate inputs). Lines with n=+/-2 (9) are excluded from training
and reported separately. A shallow tree (depth<=4, min leaf 20) is fit;
generalization is checked by training on odd pages and testing on even
pages. If no shallow tree fits, the per-line rule is not fittable from
these features.
"""
import json, math, re
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r43-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r43-scratch/features43.json'))
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
BY = {r['block']: r for r in EX}

# ---- per-line content features (reuse r43b line_content) ----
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
def line_content(r, k):
    t = TMK[(r['page'], r['block'])]
    dys = r['dys']
    if k >= len(dys): return None
    base_k = float(t['v']) + float(t['shift']) + k * float(t['pitch']) - dys[k]
    pred_ink = base_k - r['asc_ex']
    near = [w for w in WB[r['page']] if abs(w[1] - pred_ink) < 2.5]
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

FEATS = ['vmod', 'phi', 'pitch_mod', 'asc_mod', 'desc_mod', 'bold', 'k',
         'lines_above', 'pitch', 'size', 'n_prev', 'dec', 'is_cont',
         'line_idx', 'para_lines', 'nwords', 'first_cls', 'last_cls',
         'has_digit', 'starts_bullet']
rows = []
for (pg, blk), ls in by_chunk.items():
    r = BY[blk]
    for i, L in enumerate(ls):
        if L['k'] == 0 or L['n'] not in (-1, 0, 1):
            continue
        c = line_content(r, L['k'])
        if c is None:
            continue
        rows.append(dict(
            page=pg, block=blk, k=L['k'], y=L['n'],
            vmod=L['vmod'], phi=L['phi'], pitch_mod=L['pitch_mod'],
            asc_mod=L['asc_mod'], desc_mod=L['desc_mod'],
            bold=1 if L['bold'] else 0, lines_above=L['lines_above'],
            pitch=L['pitch'], size=L['size'] if L['size'] is not None else -1,
            n_prev=ls[i-1]['n'], dec=ls[0]['n'],
            is_cont=1 if r['is_continuation'] else 0,
            line_idx=r['line_idx_in_para'], para_lines=r['para_lines_all'],
            nwords=c['nwords'], first_cls=c['first_cls'], last_cls=c['last_cls'],
            has_digit=c['has_digit'], starts_bullet=c['starts_bullet']))
print(f'training rows (non-first lines, n in -1/0/+1, content found): {len(rows)}')
print('target dist:', Counter(r['y'] for r in rows))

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
        # candidate thresholds: midpoints, capped at 60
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

tree = fit(rows, FEATS)
print('\n=== tree (all non-first lines, depth<=4) ===')
show(tree)
print(f'train accuracy: {accuracy(tree, rows):.4f} ({sum(1 for d in rows if predict(tree, d)==d["y"])}/{len(rows)})')
# per-chunk baseline: predict n_k = dec (first-line decision)
base_ok = sum(1 for d in rows if d['dec'] == d['y'])
print(f'per-chunk baseline (predict dec): {base_ok/len(rows):.4f} ({base_ok}/{len(rows)})')
# majority baseline
maj = Counter(d['y'] for d in rows).most_common(1)[0][0]
print(f'majority baseline (predict {maj:+d}): {sum(1 for d in rows if d["y"]==maj)/len(rows):.4f}')

# held-out: train odd pages, test even pages
tr = [d for d in rows if d['page'] % 2 == 1]
te = [d for d in rows if d['page'] % 2 == 0]
tree2 = fit(tr, FEATS)
print(f'\nheld-out (train odd pgs n={len(tr)}, test even pgs n={len(te)}): '
      f'train acc {accuracy(tree2, tr):.4f}, test acc {accuracy(tree2, te):.4f}')
print(f'held-out per-chunk baseline: {sum(1 for d in te if d["dec"]==d["y"])/len(te):.4f}')

# confusion of the full tree by target
print('\ntree confusion (rows: true, cols: pred):')
for t in (-1, 0, 1):
    print(f'  true {t:+d}: ' + str({p: sum(1 for d in rows if d["y"] == t and predict(tree, d) == p) for p in (-1, 0, 1)}))

# ---- the +-2 lines ----
print('\n=== lines with n=+/-2 (excluded from training) ===')
for L in LINES:
    if L['n'] in (2, -2):
        print(f"  blk{L['block']} p{L['page']} k={L['k']} n={L['n']:+d} vmod={L['vmod']:.4f} "
              f"phi={L['phi']:.2f} bold={L['bold']} pitch={L['pitch']:.3f} dec={L['dec']:+d}")

# ---- projected per-line accuracy of a full per-line model ----
# predict every line (incl. first lines, where the per-line rule = the
# first-line rule already known): use tree for k>=1; first lines use dec (known).
print('\n=== projection: per-line model vs per-chunk model (all 1089 lines) ===')
# first lines: current engine (r61) gets 114/275 exact; r41b package 255/275.
# For k>=1, tree accuracy on rows; first lines counted at r41b level (255/275)
# as the optimistic bound (the per-line rules subsume the first-line rules).
tree_ok = sum(1 for d in rows if predict(tree, d) == d['y'])
print(f'non-first lines exact under tree: {tree_ok}/{len(rows)} = {tree_ok/len(rows):.3f}')
print(f'non-first lines exact under per-chunk (dec): {base_ok}/{len(rows)} = {base_ok/len(rows):.3f}')
print(f'first lines exact under r41b package: 255/275 = 0.927')
print(f'projected total exact: {255 + tree_ok}/1089 = {(255 + tree_ok)/1089:.3f} '
      f'(vs current r61 per-line exact: {(114 + base_ok)}/1089 = {(114 + base_ok)/1089:.3f})')
json.dump(rows, open('/home/hatch/workspace/r43-scratch/treerows43.json', 'w'), ensure_ascii=False, indent=1)
