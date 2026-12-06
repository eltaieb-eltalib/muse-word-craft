#!/usr/bin/env python3
"""Round 42 — exact-input discriminator search.

Inputs:
  r41-scratch/anchor41b.log  (engine anchor dump, f32 values printed {:.9} —
                               exact: 9 decimals resolve every f32 ulp here)
  r39-scratch/features39.json (docx-level features + 3-decimal decision data)

Recomputes every decision feature from the EXACT anchor values:
  grid64 = f64(f32 0.12) = 0.11999999731779099 (the engine's grid)
  phi    = grid_phase(v)  (Round-40 solved phase, origin 83.5 / T 167.5)
  vmod   = f64 floor math at the solved phase, cast to f32 (as the engine does)
  pitch/asc/desc mods: BOTH f32 rem_euclid (DROP rule) and f64 mod grid64
  top_mod: (v-asc) mod grid64 (f64) AND f32 rem_euclid variant
Compares exact values against the 3-decimal features39 values and flags every
chunk whose decision-relevant value crosses a gate threshold.
Then: (2) blk191 / blk272 discriminator search, (3) the six dec=+2 headings.
"""
import json, math, re, struct
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

F32 = np.float32
GRID64 = float(np.float32(0.12))          # 0.11999999731779099
GRID32 = np.float32(0.12)
PHASE0 = float(np.float32(0.02))

def f32(x):
    return float(np.float32(x))

def rem_euclid_f32(x):
    """Rust f32::rem_euclid(LINE_GRID) for x >= 0."""
    return float(np.float32(x) % GRID32)

def mod64(x):
    return x - math.floor(x / GRID64) * GRID64

def grid_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0

def vmod_at(v, phase):
    k = math.floor((v - phase) / GRID64 + 1e-9)
    floor = k * GRID64 + phase
    return f32(v - floor)   # engine casts to f32

# ---------------------------------------------------------------- load exact
anchor = {}
pat = re.compile(r'ANCHOR41 page=(\d+) block=(\d+) v=([\d.]+) shift=([-\d.]+) '
                 r'pitch=([\d.]+) asc=([\d.]+) desc=([\d.]+) bold=(\w+) la=(\d+) '
                 r'tab=(\w+) size=(\S+)')
for ln in Path('/home/hatch/workspace/r41-scratch/anchor41b.log').read_text().splitlines():
    m = pat.match(ln)
    if not m:
        continue
    pg, blk = int(m.group(1)), int(m.group(2))
    anchor[(pg, blk)] = dict(v=float(m.group(3)), pitch=float(m.group(5)),
                             asc=float(m.group(6)), desc=float(m.group(7)),
                             bold=(m.group(8) == 'true'), la=int(m.group(9)),
                             size=(None if m.group(11) == 'None'
                                   else float(m.group(11)[5:-1])))
feats = json.load(open('/home/hatch/workspace/r39-scratch/features39.json'))
by_key = {(x['page'], x['block']): x for x in feats}
assert set(by_key) <= set(anchor), 'features chunk missing from anchor dump'
print(f'anchor keys: {len(anchor)}; features chunks: {len(feats)}; joined: {len(by_key)}')

rows = []
for key, x in by_key.items():
    a = anchor[key]
    # sanity: anchor vs 3-decimal features agree to rounding
    assert abs(a['v'] - x['v']) < 0.002, (key, a['v'], x['v'])
    assert abs(a['pitch'] - x['pitch']) < 0.002, (key, a['pitch'], x['pitch'])
    phi = grid_phase(a['v'])
    vm = vmod_at(a['v'], phi)
    vm02 = vmod_at(a['v'], PHASE0)
    r = dict(x)  # keep all docx-level features
    r.update(v_ex=a['v'], pitch_ex=a['pitch'], asc_ex=a['asc'], desc_ex=a['desc'],
             bold_ex=a['bold'], la_ex=a['la'], size_ex=a['size'],
             phi_ex=phi, vmod_ex=vm, vmod02_ex=vm02,
             pitch_mod32=rem_euclid_f32(a['pitch']),
             asc_mod32=rem_euclid_f32(a['asc']),
             desc_mod32=rem_euclid_f32(a['desc']),
             pitch_mod64=mod64(a['pitch']), asc_mod64=mod64(a['asc']),
             desc_mod64=mod64(a['desc']),
             top_mod64=mod64(a['v'] - a['asc']),
             top_mod32=rem_euclid_f32(f32(a['v'] - a['asc'])))
    rows.append(r)
rows.sort(key=lambda r: (r['page'], r['block']))
json.dump(rows, open('/home/hatch/workspace/r42-scratch/exact42.json', 'w'),
          ensure_ascii=False, indent=1)

# ------------------------------------------------- §1 threshold crossings
print('\n=== exact vs 3-decimal: values that cross a gate threshold ===')
GATES = [('vmod 0.0325 (R1)', 'vmod', 'vmod_ex', 0.0325),
         ('phi 0.035 (R1)', 'phi_new', 'phi_ex', 0.035),
         ('pitch_mod 0.06 (DROP)', 'pitch_mod', 'pitch_mod32', 0.06),
         ('asc_mod 0.01 (DROP lo)', 'asc_mod', 'asc_mod32', 0.01),
         ('asc_mod 0.08 (DROP hi)', 'asc_mod', 'asc_mod32', 0.08),
         ('desc_mod 0.05 (DROP lo)', 'desc_mod', 'desc_mod32', 0.05),
         ('desc_mod 0.10 (DROP hi)', 'desc_mod', 'desc_mod32', 0.10),
         ('vmod02 0.06 (DROP)', 'vmod02', 'vmod02_ex', 0.06),
         ('top_mod 0.08 (G4)', 'top_mod', 'top_mod64', 0.08),
         ('desc_mod 0.058 (G4)', 'desc_mod', 'desc_mod64', 0.058),
         ('pitch_mod 0.023 (G5)', 'pitch_mod', 'pitch_mod64', 0.023),
         ('vmod 0.05 (G5)', 'vmod', 'vmod_ex', 0.05)]
for name, old_k, new_k, t in GATES:
    moved = [r for r in rows if (r[old_k] > t) != (r[new_k] > t)
             or (r[old_k] == t) != (r[new_k] == t)]
    if moved:
        print(f'  {name}: {len(moved)} chunk(s) flip side:')
        for r in moved:
            print(f"    blk{r['block']} p{r['page']} dec={r['dec']:+d} "
                  f"old={r[old_k]:.6f} exact={r[new_k]:.6f}")
    else:
        print(f'  {name}: no flips')
# max abs deltas
for old_k, new_k in [('vmod', 'vmod_ex'), ('pitch_mod', 'pitch_mod32'),
                     ('top_mod', 'top_mod64'), ('desc_mod', 'desc_mod64')]:
    d = max(abs(r[old_k] - r[new_k]) for r in rows)
    print(f'  max |{old_k} - {new_k}| = {d:.6f}')

# R1 / DROP recomputed exactly — do the TP/FP/FN counts move?
def r1_fires(r):
    return r['bold_ex'] and r['vmod_ex'] > 0.0325 and (r['phi_ex'] > 0.035 or r['la_ex'] <= 1)

def drop_fires(r):
    return (r['pitch_mod32'] > 0.06 and 0.01 < r['asc_mod32'] < 0.08
            and 0.05 < r['desc_mod32'] < 0.10 and r['vmod_ex'] < 0.06)

tp = [r for r in rows if r1_fires(r) and r['dec'] == 1]
fp = [r for r in rows if r1_fires(r) and r['dec'] != 1]
fn = [r for r in rows if not r1_fires(r) and r['dec'] == 1]
print(f'\nR1 (exact inputs): TP={len(tp)} FP={len(fp)} FN={len(fn)}')
print('  FPs:', [(r['block'], r['page'], r['dec']) for r in fp])
print('  FNs:', [(r['block'], r['page']) for r in fn])
dr_t = [r for r in rows if drop_fires(r) and r['dec'] == -1]
dr_f = [r for r in rows if drop_fires(r) and r['dec'] != -1]
print(f'DROP (exact inputs, solved-phase vmod): true={len(dr_t)} false={len(dr_f)}')
print('  false DROPs:', [(r['block'], r['page'], r['dec']) for r in dr_f])
