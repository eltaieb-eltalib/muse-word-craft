#!/usr/bin/env python3
"""Round 42 part 3 — systematic discriminator search (blk191, blk272) + the +2s."""
import json, math, itertools
from collections import Counter

rows = json.load(open('/home/hatch/workspace/r42-scratch/exact42.json'))
by_blk = {r['block']: r for r in rows}
order = {(r['page'], r['block']): i for i, r in enumerate(rows)}

def r1(r):
    return r['bold_ex'] and r['vmod_ex'] > 0.0325 and (r['phi_ex'] > 0.035 or r['la_ex'] <= 1)

def g4(r, eps=1e-4):
    return r['top_mod64'] <= 0.08 + eps and r['desc_mod64'] >= 0.058 - eps

# --- feature universe (exact where it matters) ---
def feats(r):
    p = rows[order[(r['page'], r['block'])] - 1] if order[(r['page'], r['block'])] > 0 else None
    return {
        'vmod': r['vmod_ex'], 'phi': r['phi_ex'], 'v': r['v_ex'],
        'pitch_mod': r['pitch_mod64'], 'asc_mod': r['asc_mod64'],
        'desc_mod': r['desc_mod64'], 'top_mod': r['top_mod64'],
        'top_mod32': r['top_mod32'], 'la': r['la_ex'], 'size': r['size_ex'] or -1,
        'sb': r['sb'], 'sa': r['sa'], 'sb_tw': r['sb_tw'] if r['sb_tw'] is not None else -1,
        'sa_tw': r['sa_tw'] if r['sa_tw'] is not None else -1,
        'line_tw': r['line_tw'] if r['line_tw'] is not None else -1,
        'chunk_idx': r['chunk_idx'], 'lines_above': r['lines_above'],
        'n_lines_chunk': r['n_lines_chunk'], 'para_lines_all': r['para_lines_all'],
        'gap': r['gap'] if r['gap'] is not None else -999,
        'gap_mod': r['gap_mod'] if r['gap_mod'] is not None else -999,
        'prev_vmod': r['prev_vmod'] if r['prev_vmod'] is not None else -1,
        'prev_dec': r['prev_dec'] if r['prev_dec'] is not None else -99,
        'para_n_runs': r['para_n_runs'], 'n_trans_before': r['n_trans_before'],
        'trans_next_dist': r['trans_next_dist'] if r['trans_next_dist'] is not None else -1,
        'is_first': 1 if r['is_first_chunk'] else 0,
        'keepNext': 1 if r['keepNext'] else 0,
        'keepLines': 1 if r['keepLines'] else 0,
        'at_top': 1 if r['at_top'] else 0,
    }

TP = [r for r in rows if r1(r) and r['dec'] == 1]
FP5 = [r for r in rows if r1(r) and r['dec'] == 0]   # the 5 true FPs
print(f'R1 TP={len(TP)} true-FP(dec=0)={[r["block"] for r in FP5]}')
# After G4 (eps 1e-4) the only surviving true FP is blk191:
surv_fp = [r for r in FP5 if not g4(r)]
print('FPs surviving G4:', [r['block'] for r in surv_fp])
F191 = by_blk[191]
F = {r['block']: feats(r) for r in rows}
KEYS = list(F[191].keys())

def confusion(pred, positives, negatives):
    """pred: fn(feat)->bool meaning 'exclude from R1'. Returns (excluded_pos, excluded_neg)."""
    return ([r['block'] for r in positives if pred(F[r['block']])],
            [r['block'] for r in negatives if pred(F[r['block']])])

print('\n=== SINGLE-feature gates excluding blk191 (0 TPs lost required) ===')
for k in KEYS:
    vals_tp = sorted(F[r['block']][k] for r in TP)
    b = F[191][k]
    # threshold below: exclude if feat <= t  (t between b and next TP above b)
    above = [v for v in vals_tp if v > b]
    below = [v for v in vals_tp if v < b]
    lo = f'feat<{min(above):.4f}' if above else 'NONE above'
    hi = f'feat>{max(below):.4f}' if below else 'NONE below'
    # does a threshold exist that excludes ONLY blk191 among R1 firers? need b strictly
    # outside the TP range on one side, or a gap: b < min(TP) or b > max(TP)
    out = ''
    if b < min(vals_tp):
        out = f'CLEAN-LOW gap to TP min: {min(vals_tp)-b:.6f}'
    elif b > max(vals_tp):
        out = f'CLEAN-HIGH gap to TP max: {b-max(vals_tp):.6f}'
    print(f'  {k:16s} blk191={b:.6f} TP range [{min(vals_tp):.4f},{max(vals_tp):.4f}] '
          f'nearest-above={lo} nearest-below={hi} {out}')

print('\n=== PAIR gates (AND of two single-sided thresholds) excluding blk191, 0 TPs lost ===')
found = []
for k1, k2 in itertools.combinations(KEYS, 2):
    b1, b2 = F[191][k1], F[191][k2]
    for d1 in ('lo', 'hi'):
        for d2 in ('lo', 'hi'):
            def pred(f, k1=k1, k2=k2, d1=d1, d2=d2, b1=b1, b2=b2):
                c1 = f[k1] <= b1 if d1 == 'lo' else f[k1] >= b1
                c2 = f[k2] <= b2 if d2 == 'lo' else f[k2] >= b2
                return c1 and c2
            lost, _ = confusion(pred, TP, [])
            if not lost and pred(F[191]):
                # margin: distance from blk191 to nearest TP on each side
                m1 = min((abs(F[r['block']][k1] - b1) for r in TP
                          if (F[r['block']][k1] <= b1) == (d1 == 'lo')), default=9e9)
                m2 = min((abs(F[r['block']][k2] - b2) for r in TP
                          if (F[r['block']][k2] <= b2) == (d2 == 'lo')), default=9e9)
                found.append((k1, d1, k2, d2, min(m1, m2)))
for f in sorted(found, key=lambda x: -x[4])[:15]:
    print(f'  {f[0]} {f[1]} AND {f[2]} {f[3]}  (min margin to a TP: {f[4]:.6f})')
print(f'  total pair gates with 0 TPs lost: {len(found)}')
# how many of the other 4 FPs do the pair gates also exclude? (a gate that only
# catches blk191 and none of blk1/44/247/267 is suspiciously narrow)
print('\n=== TRIPLE gates, 0 TPs lost (count only) ===')
tri = 0
for ks in itertools.combinations(KEYS, 3):
    bs = [F[191][k] for k in ks]
    for ds in itertools.product(('lo', 'hi'), repeat=3):
        def pred(f, ks=ks, ds=ds, bs=bs):
            return all((f[k] <= b) if d == 'lo' else (f[k] >= b)
                       for k, d, b in zip(ks, ds, bs))
        if pred(F[191]) and not any(pred(F[r['block']]) for r in TP):
            tri += 1
print(f'  triple gates with 0 TPs lost: {tri} (of {len(list(itertools.combinations(KEYS,3)))*8})')

print('\n=== blk191 vs its pitch-30.592 R1-firing siblings ===')
for r in sorted([x for x in rows if abs(x['pitch_ex'] - 30.592) < 0.01 and r1(x)],
                key=lambda x: x['vmod_ex']):
    print(f"  blk{r['block']:3d} p{r['page']:3d} dec={r['dec']:+d} vmod={r['vmod_ex']:.6f} "
          f"top={r['top_mod64']:.6f} phi={r['phi_ex']:.2f} la={r['la_ex']} "
          f"nlines={r['para_lines_all']} gap={r['gap']:.3f} prev_dec={r['prev_dec']} "
          f"text={r['text'][:28]!r}")
print('blk191 text:', repr(by_blk[191]['text']))
print('blk191 para: n_runs=%d first_class=%s jc=%s keepNext=%s' % (
    by_blk[191]['para_n_runs'], by_blk[191]['first_class'], by_blk[191]['jc'],
    by_blk[191]['keepNext']))
