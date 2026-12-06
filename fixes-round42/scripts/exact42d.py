#!/usr/bin/env python3
"""Round 42 part 4 — Group-B (blk272 vs blk260) + the six dec=+2 headings."""
import json, math, itertools
from collections import Counter

rows = json.load(open('/home/hatch/workspace/r42-scratch/exact42.json'))
by_blk = {r['block']: r for r in rows}

def drop_fires_solved(r):
    """DROP rule at the solved phase (Round-40 pipeline form)."""
    return (r['pitch_mod32'] > 0.06 and 0.01 < r['asc_mod32'] < 0.08
            and 0.05 < r['desc_mod32'] < 0.10 and r['vmod_ex'] < 0.06)

def drop_fires_r61(r):
    """DROP rule as the r61 engine computes it (constant phase 0.02 vmod)."""
    return (r['pitch_mod32'] > 0.06 and 0.01 < r['asc_mod32'] < 0.08
            and 0.05 < r['desc_mod32'] < 0.10 and r['vmod02_ex'] < 0.06)

# Group-B = pitch ~20.970 chunks where the DROP rule fires (solved phase)
gb = [r for r in rows if abs(r['pitch_ex'] - 20.970) < 0.01 and drop_fires_solved(r)]
print(f'Group-B firers (pitch 20.970, solved-phase DROP): {len(gb)}')
print('  dec:', Counter(r['dec'] for r in gb))
print('  true (dec=-1):', [r['block'] for r in gb if r['dec'] == -1])
print('  false (dec!= -1):', [r['block'] for r in gb if r['dec'] != -1])
print('  r61-engine DROP fires on all of them too:',
      all(drop_fires_r61(r) for r in gb))

print('\n=== blk272 (true DROP, p95) vs blk260 (false DROP, p92): full rows ===')
KEYS = ['page', 'dec', 'v_ex', 'pitch_ex', 'asc_ex', 'desc_ex', 'vmod_ex',
        'vmod02_ex', 'phi_ex', 'pitch_mod64', 'asc_mod64', 'desc_mod64',
        'top_mod64', 'la_ex', 'lines_above', 'size_ex', 'sb', 'sa',
        'sb_tw', 'sa_tw', 'line_tw', 'lineRule', 'keepNext', 'keepLines',
        'chunk_idx', 'n_lines_chunk', 'para_lines_all', 'is_first_chunk',
        'is_continuation', 'at_top', 'gap', 'gap_mod', 'prev_dec', 'prev_vmod',
        'first_sz', 'first_class', 'para_n_runs', 'table_above_page',
        'lines_since_table', 'gap_since_table', 'centered', 'allow_drop',
        'prev_table', 'trans_next_dist', 'n_trans_before', 'word_phase_first']
for b in (272, 260):
    r = by_blk[b]
    print(f"blk{b}: " + ' '.join(
        f'{k}={r[k]}' if not isinstance(r[k], float) else f'{k}={r[k]:.6f}'
        for k in KEYS))
    print(f"   text={r['text'][:50]!r} prev_type={r['prev_type']} next_type={r['next_type']}")

print('\n=== Group-B single-feature separation: true (16) vs false (11) ===')
TRUE = [r for r in gb if r['dec'] == -1]
FALSE = [r for r in gb if r['dec'] != -1]
for k in ['vmod_ex', 'vmod02_ex', 'phi_ex', 'v_ex', 'pitch_mod64', 'asc_mod64',
          'desc_mod64', 'top_mod64', 'la_ex', 'lines_above', 'size_ex', 'sb',
          'sa', 'chunk_idx', 'n_lines_chunk', 'para_lines_all', 'gap',
          'gap_mod', 'prev_vmod', 'para_n_runs', 'lines_since_table',
          'gap_since_table']:
    tv = sorted(r[k] for r in TRUE if r[k] is not None)
    fv = sorted(r[k] for r in FALSE if r[k] is not None)
    if not tv or not fv:
        print(f'  {k:18s} (missing values) TRUE n={len(tv)} FALSE n={len(fv)}')
        continue
    # best single threshold: min errors over all split points
    best = (99, None)
    for t in sorted(set(tv + fv)):
        for d in ('lo', 'hi'):
            if d == 'lo':
                err = sum(1 for v in tv if v <= t) + sum(1 for v in fv if v > t)
            else:
                err = sum(1 for v in tv if v >= t) + sum(1 for v in fv if v < t)
            if err < best[0]:
                best = (err, (d, t))
    print(f'  {k:18s} TRUE [{tv[0]:.4f},{tv[-1]:.4f}] FALSE [{fv[0]:.4f},{fv[-1]:.4f}] '
          f'best single-threshold errors={best[0]} {best[1]}')
print(f'  blk272 top_mod64={by_blk[272]["top_mod64"]:.6f} vmod={by_blk[272]["vmod_ex"]:.6f} '
      f'phi={by_blk[272]["phi_ex"]:.2f} gap={by_blk[272]["gap"]}')
print(f'  blk260 top_mod64={by_blk[260]["top_mod64"]:.6f} vmod={by_blk[260]["vmod_ex"]:.6f} '
      f'phi={by_blk[260]["phi_ex"]:.2f} gap={by_blk[260]["gap"]}')

print('\n=== G1 gate on Group-B (table_above OR lines_above<=7): exact inputs ===')
kept_t = [r for r in TRUE if r['table_above_page'] or r['lines_above'] <= 7]
kept_f = [r for r in FALSE if r['table_above_page'] or r['lines_above'] <= 7]
print(f'  keeps {len(kept_t)}/16 true, {len(kept_f)}/11 false; '
      f'lost true: {[r["block"] for r in TRUE if r not in kept_t]}; '
      f'kept false: {[r["block"] for r in kept_f]}')
print('  blk272: table_above=%s lines_above=%d chunk_idx=%d' % (
    by_blk[272]['table_above_page'], by_blk[272]['lines_above'], by_blk[272]['chunk_idx']))
print('  blk260: table_above=%s lines_above=%d chunk_idx=%d' % (
    by_blk[260]['table_above_page'], by_blk[260]['lines_above'], by_blk[260]['chunk_idx']))
print('  blk257 (false, nearest twin per R41): table_above=%s lines_above=%d gap=%.3f v=%.3f' % (
    by_blk[257]['table_above_page'], by_blk[257]['lines_above'], by_blk[257]['gap'], by_blk[257]['v_ex']))
print('  blk268 (true, nearest twin per R41): table_above=%s lines_above=%d gap=%.3f v=%.3f' % (
    by_blk[268]['table_above_page'], by_blk[268]['lines_above'], by_blk[268]['gap'], by_blk[268]['v_ex']))
# pair search on Group-B: 0-error separators?
print('\n=== Group-B pair-gate search (0 errors over 27 firers) ===')
FEATS = ['vmod_ex', 'vmod02_ex', 'phi_ex', 'v_ex', 'pitch_mod64', 'asc_mod64',
         'desc_mod64', 'top_mod64', 'la_ex', 'lines_above', 'size_ex', 'sb',
         'sa', 'chunk_idx', 'n_lines_chunk', 'para_lines_all', 'gap',
         'gap_mod', 'prev_vmod', 'para_n_runs']
found = 0
examples = []
for k1, k2 in itertools.combinations(FEATS, 2):
    for d1 in ('lo', 'hi'):
        for d2 in ('lo', 'hi'):
            for t1 in sorted(set(r[k1] for r in gb if r[k1] is not None)):
                for t2 in sorted(set(r[k2] for r in gb if r[k2] is not None)):
                    def ok(r, k1=k1, k2=k2, d1=d1, d2=d2, t1=t1, t2=t2):
                        c1 = r[k1] <= t1 if d1 == 'lo' else r[k1] >= t1
                        c2 = r[k2] <= t2 if d2 == 'lo' else r[k2] >= t2
                        return c1 and c2
                    err = sum(1 for r in TRUE if not ok(r)) + sum(1 for r in FALSE if ok(r))
                    if err == 0:
                        found += 1
                        if len(examples) < 8:
                            examples.append((k1, d1, round(t1, 4), k2, d2, round(t2, 4)))
print(f'  0-error pair gates: {found}')
for e in examples:
    print('   ', e)
