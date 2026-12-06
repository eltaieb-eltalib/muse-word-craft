#!/usr/bin/env python3
"""Round 45 part A — audit + phase-model re-check, parameterised by tm_table.

A1. Anchor-vs-tm line-count audit: for every body chunk in anchor_table,
    n_anchor = number of comma-separated entries in the `lines` string
    (one per WC line; offsets 0, pitch, 2*pitch, ...); n_tm = number of
    non-None entries in tm_table's tm_dys. Any mismatch is a phantom or a
    missing line.
A2. Round-39 phase model re-check, replicating task1e.py's by-kind phase
    accuracy (inv built from tm_dys lengths, exactly as task1e does) for
    (origin, T) = (83.5, 167.5) [final] and (85, 166) [task1e's].
A3. Chunk-first-line phase accuracy 269/269 with (83.5, 167.5) against
    features39.json word_phase_first (269 chunks with a known Word phase).
A4. tm_table summary totals.

Usage: r45a_audit.py [tm_table_path]   (default: r34-scratch/tm_table.json)
"""
import json, math, sys
from collections import Counter, defaultdict

R34 = '/home/hatch/workspace/r34-scratch/'
TM_PATH = sys.argv[1] if len(sys.argv) > 1 else R34 + 'tm_table.json'
W = json.load(open(R34 + 'word-tm.json'))
C = json.load(open(R34 + 'wc-tm.json'))
TM = json.load(open(TM_PATH))
ANCH = json.load(open(R34 + 'anchor_table.json'))
F39 = json.load(open('/home/hatch/workspace/r39-scratch/features39.json'))
GRID = 0.12
SIZES = [0.03, 0.02, 0.03]

print(f'=== A1. anchor-vs-tm line-count audit ({TM_PATH}) ===')
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
mism = []
tot_anchor = tot_tm = 0
for a in ANCH:
    if a['kind'] != 'body':
        continue
    n_anchor = len([s for s in str(a['lines']).split(',') if s.strip()])
    t = TMK[(int(a['page']), int(a['block']))]
    n_tm = sum(1 for d in (t.get('tm_dys') or []) if d is not None)
    tot_anchor += n_anchor
    tot_tm += n_tm
    if n_anchor != n_tm:
        mism.append((int(a['page']), int(a['block']), n_anchor, n_tm,
                     t.get('tm_dys'), int(a['l0']), int(a['l1'])))
print(f'  body chunks audited: 288; total anchor lines: {tot_anchor}; '
      f'total matched tm lines: {tot_tm}')
print(f'  mismatches: {len(mism)}')
for pg, blk, na, nt, dys, l0, l1 in mism:
    print(f'    MISMATCH blk{blk} p{pg}: anchor={na} tm={nt} l0={l0} l1={l1} tm_dys={dys}')

print('\n=== A2. phase accuracy by line kind (task1e replication) ===')
def phase(y):
    return round(y - math.floor(y / GRID) * GRID, 2)
def phi_at(v, origin, T):
    J = 0.0
    m = 1
    while True:
        if (v - origin) - J > m * T:
            J += SIZES[(m - 1) % 3]
            m += 1
        else:
            break
    return round(0.02 + J, 2)
inv = defaultdict(list)
for r in TM:
    pg = int(r['page'])
    v = float(r['v']); shift = float(r['shift']); p = float(r['pitch'])
    if r['kind'] == 'body':
        n = len(r.get('tm_dys') or [1])
        for k in range(n):
            inv[pg].append((v + shift + k * p, 'body'))
cell_rows = {}
for r in TM:
    if r['kind'] != 'cell':
        continue
    key = (int(r['page']), r['table'], int(r['rowseq']))
    cell_rows.setdefault(key, (float(r['v']), float(r['shift']), float(r['pitch']),
                              float(r['row_top']), float(r['row_h'])))
for (pg, tab, rs), (v, shift, p, top, h) in sorted(cell_rows.items()):
    cys = sorted(C[str(pg)])
    n = max(1, sum(1 for y in cys if top - 1.0 <= y < top + h - 0.5))
    for k in range(n):
        inv[pg].append((v + shift + k * p, 'cell'))
for pg in inv:
    inv[pg].sort()
for (origin, T) in ((83.5, 167.5), (85.0, 166.0)):
    tot = Counter(); ok = Counter()
    miss = defaultdict(list)
    for pg, ys0 in sorted(W.items(), key=lambda kv: int(kv[0])):
        pg = int(pg)
        ys = sorted(y for y in ys0 if 70 < y < 640)
        for y in ys:
            pred = phi_at(y, origin, T)
            obs = phase(y)
            best = min(inv[pg], key=lambda t: abs(t[0] - y)) if pg in inv and inv[pg] else None
            kind = best[1] if best and abs(best[0] - y) < 1.5 else 'other'
            tot[kind] += 1
            if abs(pred - obs) < 0.005:
                ok[kind] += 1
            elif len(miss[kind]) < 8:
                miss[kind].append((pg, round(y, 2), obs, pred))
    print(f'  model ({origin}, {T}): ' +
          ', '.join(f'{k}: {ok[k]}/{tot[k]}' for k in sorted(tot)))
    for k in sorted(miss):
        for e in miss[k]:
            print(f'     miss {k} p{e[0]} y={e[1]} obs={e[2]} pred={e[3]}')

print('\n=== A3. chunk-first-line phase accuracy, model (83.5, 167.5) ===')
known = [r for r in F39 if r['word_phase_first'] is not None]
ok = sum(1 for r in known
         if abs(phi_at(float(r['v']), 83.5, 167.5) - r['word_phase_first']) < 0.005)
print(f'  {ok}/{len(known)} chunk phases correct')
for r in known:
    if abs(phi_at(float(r['v']), 83.5, 167.5) - r['word_phase_first']) >= 0.005:
        print(f'    MISS blk{r["block"]} p{r["page"]} v={float(r["v"]):.2f} '
              f'word_ph={r["word_phase_first"]} pred={phi_at(float(r["v"]), 83.5, 167.5)}')

print('\n=== A4. tm_table summary ===')
body = [r for r in TM if r['kind'] == 'body']
print(f'  body rows: {len(body)}; sum tm_nmatched: '
      f'{sum(r.get("tm_nmatched", 0) for r in body)}; '
      f'sum len(tm_dys): {sum(len(r.get("tm_dys") or []) for r in body)}')
print(f'  body rows with tm_dy: {sum(1 for r in body if r.get("tm_dy") is not None)}')
