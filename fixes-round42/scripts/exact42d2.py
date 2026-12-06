#!/usr/bin/env python3
"""Round 42 part 4b — Group-B fixed: r61-rule vs solved-phase sets, G1-edge subset."""
import json, itertools
from collections import Counter

rows = json.load(open('/home/hatch/workspace/r42-scratch/exact42.json'))
by_blk = {r['block']: r for r in rows}

def drop_solved(r):
    return (r['pitch_mod32'] > 0.06 and 0.01 < r['asc_mod32'] < 0.08
            and 0.05 < r['desc_mod32'] < 0.10 and r['vmod_ex'] < 0.06)

def drop_r61(r):
    return (r['pitch_mod32'] > 0.06 and 0.01 < r['asc_mod32'] < 0.08
            and 0.05 < r['desc_mod32'] < 0.10 and r['vmod02_ex'] < 0.06)

for name, fn in (('r61-engine (vmod02)', drop_r61), ('solved-phase (vmod)', drop_solved)):
    gb = [r for r in rows if abs(r['pitch_ex'] - 20.970) < 0.01 and fn(r)]
    t = [r for r in gb if r['dec'] == -1]
    f = [r for r in gb if r['dec'] != -1]
    print(f'{name}: firers={len(gb)} true={len(t)} false={len(f)}')
    print(f'   true: {[r["block"] for r in t]}')
    print(f'   false: {[r["block"] for r in f]}')

gb = [r for r in rows if abs(r['pitch_ex'] - 20.970) < 0.01 and drop_solved(r)]
TRUE = [r for r in gb if r['dec'] == -1]
FALSE = [r for r in gb if r['dec'] != -1]

print('\n=== G1-edge subset: DROP fires, NOT table_above, lines_above >= 8 ===')
edge = [r for r in gb if not r['table_above_page'] and r['lines_above'] >= 8]
print(f'edge n={len(edge)}: true={[r["block"] for r in edge if r["dec"]==-1]} '
      f'false={[r["block"] for r in edge if r["dec"]!=-1]}')
for r in sorted(edge, key=lambda x: x['vmod_ex']):
    print(f"  blk{r['block']:3d} p{r['page']:3d} dec={r['dec']:+d} vmod={r['vmod_ex']:.6f} "
          f"vmod02={r['vmod02_ex']:.6f} top={r['top_mod64']:.6f} phi={r['phi_ex']:.2f} "
          f"la={r['la_ex']} lines_above={r['lines_above']} nlines={r['para_lines_all']} "
          f"chunk_idx={r['chunk_idx']} class={r['first_class']} gap={r['gap']}")
print('\nG1 with edge raised to <=8 (table_above OR lines_above<=8) on solved-phase Group-B:')
kept_t = [r for r in TRUE if r['table_above_page'] or r['lines_above'] <= 8]
kept_f = [r for r in FALSE if r['table_above_page'] or r['lines_above'] <= 8]
print(f'  keeps {len(kept_t)}/{len(TRUE)} true, {len(kept_f)}/{len(FALSE)} false; '
      f'kept false: {[r["block"] for r in kept_f]}')

print('\n=== first_class breakdown (all Group-B firers, solved phase) ===')
print('  TRUE by class:', Counter(r['first_class'] for r in TRUE))
print('  FALSE by class:', Counter(r['first_class'] for r in FALSE))
print('  edge true by class:', Counter(r['first_class'] for r in edge if r['dec'] == -1))
print('  edge false by class:', Counter(r['first_class'] for r in edge if r['dec'] != -1))

def val(r, k):
    v = r[k]
    return -999.0 if v is None else v

print('\n=== pair-gate search on FULL Group-B (32 firers), 0 errors ===')
FEATS = ['vmod_ex', 'vmod02_ex', 'phi_ex', 'v_ex', 'pitch_mod64', 'asc_mod64',
         'desc_mod64', 'top_mod64', 'la_ex', 'lines_above', 'size_ex', 'sb',
         'sa', 'chunk_idx', 'n_lines_chunk', 'para_lines_all', 'gap',
         'gap_mod', 'prev_vmod', 'para_n_runs']
found = []
for k1, k2 in itertools.combinations(FEATS, 2):
    for d1 in ('lo', 'hi'):
        for d2 in ('lo', 'hi'):
            for t1 in sorted(set(val(r, k1) for r in gb)):
                for t2 in sorted(set(val(r, k2) for r in gb)):
                    def ok(r, k1=k1, k2=k2, d1=d1, d2=d2, t1=t1, t2=t2):
                        c1 = val(r, k1) <= t1 if d1 == 'lo' else val(r, k1) >= t1
                        c2 = val(r, k2) <= t2 if d2 == 'lo' else val(r, k2) >= t2
                        return c1 and c2
                    err = sum(1 for r in TRUE if not ok(r)) + sum(1 for r in FALSE if ok(r))
                    if err == 0:
                        found.append((k1, d1, round(t1, 4), k2, d2, round(t2, 4)))
print(f'  0-error pair gates: {len(found)}')
for e in found[:12]:
    print('   ', e)

print('\n=== pair-gate search on the G1-EDGE subset only (separate 272 from 260) ===')
ET = [r for r in edge if r['dec'] == -1]
EF = [r for r in edge if r['dec'] != -1]
found_e = []
for k1, k2 in itertools.combinations(FEATS, 2):
    for d1 in ('lo', 'hi'):
        for d2 in ('lo', 'hi'):
            for t1 in sorted(set(val(r, k1) for r in edge)):
                for t2 in sorted(set(val(r, k2) for r in edge)):
                    def ok(r, k1=k1, k2=k2, d1=d1, d2=d2, t1=t1, t2=t2):
                        c1 = val(r, k1) <= t1 if d1 == 'lo' else val(r, k1) >= t1
                        c2 = val(r, k2) <= t2 if d2 == 'lo' else val(r, k2) >= t2
                        return c1 and c2
                    err = sum(1 for r in ET if not ok(r)) + sum(1 for r in EF if ok(r))
                    if err == 0:
                        found_e.append((k1, d1, round(t1, 4), k2, d2, round(t2, 4)))
print(f'  0-error pair gates on edge subset (n={len(edge)}): {len(found_e)}')
for e in found_e[:12]:
    print('   ', e)
# single-feature 0-error on the edge subset?
print('  single-feature 0-error on edge subset:')
for k in FEATS:
    vs_t = sorted(val(r, k) for r in ET)
    vs_f = sorted(val(r, k) for r in EF)
    if vs_t and vs_f and (max(vs_t) < min(vs_f) or max(vs_f) < min(vs_t)):
        print(f'    {k}: TRUE [{vs_t[0]:.4f},{vs_t[-1]:.4f}] FALSE [{vs_f[0]:.4f},{vs_f[-1]:.4f}]')
