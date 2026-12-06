#!/usr/bin/env python3
"""Round 48 step 2a (continued): variant grid for the DROP/ceiling gates.
Which vmod does each gate see — vmod02 (fixed 0.02 phase, what the engine
uses), phased (solved grid_phase jumps), both, or either?

Also resolves the features45 vmod02-field discrepancy, and inspects the
doc2 non-bands missed drops.
"""
import json
from collections import Counter

SM = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))


def bands(r):
    return (r['pitch_mod64'] > 0.06 and 0.01 < r['asc_mod64'] < 0.08
            and 0.05 < r['desc_mod64'] < 0.10)


def vmod02(r):
    return (r['v_ex'] - 0.02) % 0.12


# --- vmod02 field discrepancy (SM) ---
print('--- features45 vmod02 field vs (v_ex-0.02)%0.12 ---')
diffs = [(r['vmod02'] - vmod02(r)) for r in SM]
print('  diff range:', min(diffs), '..', max(diffs))
print('  sample rows (v_ex, vmod02 field, computed, vmod_ex, phi_ex, shift):')
for r in SM[:6]:
    print(f'    v_ex={r["v_ex"]:.4f} vmod02={r["vmod02"]:.4f} comp={vmod02(r):.4f} '
          f'vmod_ex={r["vmod_ex"]:.4f} phi={r["phi_ex"]:.2f} shift={r["shift"]:.3f}')
print('  vmod02_ex present:', 'vmod02_ex' in SM[0],
      '; vmod02_ex vs computed:',
      sum(1 for r in SM if 'vmod02_ex' in r and abs(r['vmod02_ex'] - vmod02(r)) < 1e-6)
      if 'vmod02_ex' in SM[0] else 'n/a')


def gate(vm02, vmph, mode):
    if mode == 'vmod02':
        return vm02
    if mode == 'phased':
        return vmph
    raise ValueError


def score(EX, drop_mode, ceil_mode, T, ceil_bold_low=None, ceil_centered_gate=False):
    """drop_mode/ceil_mode in {'vmod02','phased','both','either'}:
    both = gate fires only if BOTH vmods satisfy; either = if EITHER satisfies.
    ceil_bold_low: if set, non-bands&bold also ceil when phased vmod > this
    (R1-style low-vmod bold ceiling). ceil_centered_gate: centered paras never ceil."""
    ok = 0
    for r in EX:
        vm02, vmph = vmod02(r), r['vmod_ex']
        pred = 0
        if bands(r) and r['allow_drop']:
            if drop_mode == 'vmod02':
                d = vm02 < T
            elif drop_mode == 'phased':
                d = vmph < T
            elif drop_mode == 'both':
                d = vm02 < T and vmph < T
            else:
                d = vm02 < T or vmph < T
            if d:
                pred = -1
        if pred == 0 and not bands(r):
            if ceil_mode == 'vmod02':
                c = vm02 > T
            elif ceil_mode == 'phased':
                c = vmph > T
            elif ceil_mode == 'both':
                c = vm02 > T and vmph > T
            else:
                c = vm02 > T or vmph > T
            if ceil_bold_low is not None and r.get('bold_ex') and vmph > ceil_bold_low:
                c = True
            if ceil_centered_gate and r.get('centered'):
                c = False
            if c:
                pred = 1
        if pred == r['dec']:
            ok += 1
    return ok


for name, EX in [('SM', SM), ('doc2', D2)]:
    print(f'=== {name} ({len(EX)} first lines) ===')
    for dm in ('vmod02', 'phased', 'both', 'either'):
        row = []
        for cm in ('vmod02', 'phased', 'both', 'either'):
            row.append(f'{cm}:{score(EX, dm, cm, 0.066)}')
        print(f'  drop={dm:7s} ' + '  '.join(row))
    print('  --- with R1-style bold low-vmod ceiling (phased>0.0325), drop=phased, ceil=phased:')
    print(f'    {score(EX, "phased", "phased", 0.066, ceil_bold_low=0.0325)}/{len(EX)}')
    print('  --- + centered gate on ceiling:')
    print(f'    {score(EX, "phased", "phased", 0.066, ceil_bold_low=0.0325, ceil_centered_gate=True)}/{len(EX)}')
    print('  --- drop=both, ceil=phased + bold-low + centered gate:')
    print(f'    {score(EX, "both", "phased", 0.066, ceil_bold_low=0.0325, ceil_centered_gate=True)}/{len(EX)}')

# --- doc2 non-bands missed drops: detail ---
print()
print('--- doc2 missed drops under drop=phased/ceil=phased (pred 0, dec -1) ---')
for r in D2:
    vmph = r['vmod_ex']
    pred = 0
    if bands(r) and r['allow_drop'] and vmph < 0.066:
        pred = -1
    elif not bands(r) and vmph > 0.066:
        pred = 1
    if pred == 0 and r['dec'] == -1:
        print(f"  p{r['page']} blk{r['block']} pitch={r['pitch_ex']:.3f} pm={r['pitch_mod64']:.3f} "
              f"am={r['asc_mod64']:.3f} dm={r['desc_mod64']:.3f} bold={r.get('bold_ex')} "
              f"size={r.get('size_ex')} vmph={vmph:.3f} vm02={vmod02(r):.3f} phi={r['phi_ex']:.2f} "
              f"la={r.get('lines_above')} text={r.get('text','')[:40]!r}")
print('--- SM missed drops under same rule ---')
for r in SM:
    vmph = r['vmod_ex']
    pred = 0
    if bands(r) and r['allow_drop'] and vmph < 0.066:
        pred = -1
    elif not bands(r) and vmph > 0.066:
        pred = 1
    if pred == 0 and r['dec'] == -1:
        print(f"  p{r['page']} blk{r['block']} pitch={r['pitch_ex']:.3f} pm={r['pitch_mod64']:.3f} "
              f"am={r['asc_mod64']:.3f} dm={r['desc_mod64']:.3f} bold={r.get('bold_ex')} "
              f"size={r.get('size_ex')} vmph={vmph:.3f} vm02={vmod02(r):.3f} phi={r['phi_ex']:.2f} "
              f"la={r.get('lines_above')} text={r.get('text','')[:40]!r}")
