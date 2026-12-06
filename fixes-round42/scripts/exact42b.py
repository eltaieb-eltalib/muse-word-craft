#!/usr/bin/env python3
"""Round 42 part 2 — G4 re-check with exact inputs; blk191 / blk272 search; +2s."""
import json, math
from collections import Counter

rows = json.load(open('/home/hatch/workspace/r42-scratch/exact42.json'))
by_blk = {r['block']: r for r in rows}
prev = {r['block']: rows[i - 1] if i else None for i, r in enumerate(rows)}

def show(r, keys):
    return ' '.join(f'{k}={r[k]}' if not isinstance(r[k], float) else f'{k}={r[k]:.6f}'
                    for k in keys)

print('=== rounding-only effect: vmod_new/phi_new (3-dec, solved phase) vs exact ===')
d = max(abs(r['vmod_new'] - r['vmod_ex']) for r in rows)
print(f'max |vmod_new - vmod_ex| = {d:.6f}')
flips = [r for r in rows if (r['vmod_new'] > 0.0325) != (r['vmod_ex'] > 0.0325)]
print('vmod 0.0325 flips (rounding only):', [(r['block'], round(r['vmod_new'], 6), round(r['vmod_ex'], 6)) for r in flips])
print('phi flips:', [(r['block'], r['phi_new'], r['phi_ex']) for r in rows if r['phi_new'] != r['phi_ex']])
print('max |top_mod - top_mod64| (rounding only):',
      max(abs(r['top_mod'] - r['top_mod64']) for r in rows))
print('max |desc_mod - desc_mod64|:', max(abs(r['desc_mod'] - r['desc_mod64']) for r in rows))
print('max |pitch_mod - pitch_mod64|:', max(abs(r['pitch_mod'] - r['pitch_mod64']) for r in rows))

print('\n=== G4 re-check with EXACT inputs (top_mod64, desc_mod64) ===')
def g4(r, eps=0.0):
    return r['top_mod64'] <= 0.08 + eps and r['desc_mod64'] >= 0.058 - eps

def r1(r):
    return r['bold_ex'] and r['vmod_ex'] > 0.0325 and (r['phi_ex'] > 0.035 or r['la_ex'] <= 1)

for eps in (0.0, 1e-4):
    excl_tp = [r for r in rows if r1(r) and r['dec'] == 1 and g4(r, eps)]
    excl_fp = [r for r in rows if r1(r) and r['dec'] != 1 and g4(r, eps)]
    print(f'eps={eps}: G4 excludes TPs {[r["block"] for r in excl_tp]} ; '
          f'excludes FPs {[r["block"] for r in excl_fp]}')
print('\nR1 firers, exact top_mod64/desc_mod64 (TP dec=+1, FP dec!=+1):')
for r in sorted([x for x in rows if r1(x)], key=lambda x: x['block']):
    print(f"  blk{r['block']:3d} p{r['page']:3d} dec={r['dec']:+d} "
          f"top64={r['top_mod64']:.6f} top32={r['top_mod32']:.6f} "
          f"desc64={r['desc_mod64']:.6f} desc32={r['desc_mod32']:.6f} "
          f"vmod={r['vmod_ex']:.6f} phi={r['phi_ex']:.2f} la={r['la_ex']} "
          f"sz={r['size_ex']} pitch={r['pitch_ex']:.3f}")

print('\n=== blk191 (p78) vs the 51 R1 TPs: full exact feature row ===')
b191 = by_blk[191]
KEYS = ['v_ex', 'pitch_ex', 'asc_ex', 'desc_ex', 'vmod_ex', 'phi_ex',
        'pitch_mod64', 'asc_mod64', 'desc_mod64', 'top_mod64', 'top_mod32',
        'la_ex', 'size_ex', 'sb_tw', 'sa_tw', 'sb', 'sa', 'line_tw',
        'keepNext', 'keepLines', 'widowControl', 'chunk_idx', 'lines_above',
        'n_lines_chunk', 'para_lines_all', 'is_first_chunk', 'is_continuation',
        'at_top', 'gap', 'gap_mod', 'prev_dec', 'prev_vmod', 'first_sz',
        'first_class', 'para_n_runs', 'n_trans_before', 'trans_next_dist']
print('blk191:', show(b191, KEYS))
print('blk191 prev chunk:', show(prev[191], ['block', 'page', 'dec', 'vmod_ex', 'pitch_ex']) if prev[191] else None)
tps = [r for r in rows if r1(r) and r['dec'] == 1]
print(f'\nTP ranges (n={len(tps)}):')
for k in ['vmod_ex', 'phi_ex', 'pitch_mod64', 'asc_mod64', 'desc_mod64',
          'top_mod64', 'top_mod32', 'la_ex', 'size_ex', 'sb_tw', 'sa_tw',
          'gap', 'prev_vmod']:
    vals = [r[k] for r in tps if r[k] is not None]
    if vals:
        print(f'  {k}: min={min(vals):.6f} max={max(vals):.6f} | blk191={b191[k]}')
print('\nTPs bracketing blk191 on top_mod64 (nearest below/above):')
for r in sorted(tps, key=lambda x: x['top_mod64']):
    if abs(r['top_mod64'] - b191['top_mod64']) < 0.02:
        print(f"  blk{r['block']} top64={r['top_mod64']:.6f} desc64={r['desc_mod64']:.6f} "
              f"vmod={r['vmod_ex']:.6f} phi={r['phi_ex']:.2f} la={r['la_ex']} sz={r['size_ex']}")
