#!/usr/bin/env python3
"""Round 44 part C — per-cell DROP boundaries, sequential modes, ceiling rules,
and the blk110/blk117 contradiction.

C1. Sequential modes (floor/ceil/round of d/0.12, d = n_prev*0.12 + dvmod)
    per (dec, pitch) cell.
C2. Per-chunk DROP boundary: for every in-band chunk with both drops and
    floors, max-drop / min-floor on vp, vmod, vp-vp0, vmod-vmod0.
C3. Per-cell DROP threshold scans with clean-gap check.
C4. Ceiling rule candidates (R1-analog per line, vp-high, vmod-high, k>=12,
    combos) — confusion on all lines and non-first lines.
C5. All k>=10 lines in pitch-39.785 chunks (the late ceilings vs floors).
C6. blk110/blk117 contradiction: full sequences + candidate separators.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r44-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r44-scratch/features43.json'))
EXK = {(r['page'], r['block']): r for r in EX}

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)

def vp(L):
    return L['vmod'] + L['phi']

by_chunk = defaultdict(list)
for L in LINES:
    by_chunk[(L['page'], L['block'])].append(L)
for ls in by_chunk.values():
    ls.sort(key=lambda x: x['k'])
for L in LINES:
    ls = by_chunk[(L['page'], L['block'])]
    i = L['k']
    L['n_prev'] = ls[i - 1]['n'] if i > 0 else None
    L['vmod_0'] = ls[0]['vmod']
    L['vp_0'] = vp(ls[0])
    L['phi_0'] = ls[0]['phi']
    L['dvmod'] = (L['vmod'] - ls[i - 1]['vmod']) if i > 0 else None
    L['is_cont'] = 1 if EXK[(L['page'], L['block'])]['is_continuation'] else 0
    # band = number of phase jumps below the line's y (approx via phi)
    L['band'] = {0.02: 0, 0.05: 1, 0.07: 2, 0.10: 3}.get(L['phi'], -1)

NF = [L for L in LINES if L['k'] > 0]

print('=== C1. sequential modes per (dec, pitch) cell ===')
def seq_pred(L, mode, c=0.0):
    d = L['n_prev'] * 0.12 + L['dvmod'] + c
    if mode == 'floor':
        return math.floor(d / 0.12 + 1e-9)
    if mode == 'ceil':
        return math.ceil(d / 0.12 - 1e-9)
    return math.floor(d / 0.12 + 0.5)
for dec in (-1, 0, 1):
    for p in (39.785, 20.97):
        s = [L for L in NF if L['dec'] == dec and round(L['pitch'], 3) == p]
        if len(s) < 10:
            continue
        accs = {}
        for mode in ('floor', 'ceil', 'round'):
            ok = sum(1 for L in s if seq_pred(L, mode) == L['n'])
            accs[mode] = f'{ok}/{len(s)}={ok/len(s):.3f}'
        print(f'  dec={dec:+d} pitch={p}: n={len(s)} ' + ' '.join(f'{m}:{a}' for m, a in accs.items()))
print('  --- best c for round-mode, dec=-1 pitch 39.785 ---')
s = [L for L in NF if L['dec'] == -1 and round(L['pitch'], 3) == 39.785]
best = []
for ci in range(-12, 13):
    c = ci * 0.005
    ok = sum(1 for L in s if seq_pred(L, 'round', c) == L['n'])
    best.append((ok, c))
best.sort(reverse=True)
print('   ', best[:5], ' total', len(s))

print('\n=== C2. per-chunk DROP boundary (in-band chunks with both drops and floors) ===')
print('  chunk: max_drop_vp / min_floor_vp | max_drop_vmod / min_floor_vmod | '
      'max_drop(vp-vp0) / min_floor(vp-vp0) | max_drop(vmod-vmod0) / min_floor(vmod-vmod0)')
for (pg, blk), ls in sorted(by_chunk.items()):
    if not bands(ls[0]):
        continue
    dr = [L for L in ls if L['n'] == -1]
    fl = [L for L in ls if L['n'] == 0]
    if not dr or not fl:
        continue
    md_vp, mf_vp = max(vp(L) for L in dr), min(vp(L) for L in fl)
    md_vm, mf_vm = max(L['vmod'] for L in dr), min(L['vmod'] for L in fl)
    md_dvp = max(vp(L) - L['vp_0'] for L in dr)
    mf_dvp = min(vp(L) - L['vp_0'] for L in fl)
    md_dvm = max(L['vmod'] - L['vmod_0'] for L in dr)
    mf_dvm = min(L['vmod'] - L['vmod_0'] for L in fl)
    gap_vp = 'CLEAN' if md_vp < mf_vp else 'OVERLAP'
    gap_vm = 'CLEAN' if md_vm < mf_vm else 'OVERLAP'
    print(f'  blk{blk} p{pg} dec={ls[0]["dec"]:+d} pitch={ls[0]["pitch"]:.3f} la={ls[0]["lines_above"]} '
          f'tab={ls[0]["table_above"]} vmod0={ls[0]["vmod_0"]:.4f}: '
          f'vp {md_vp:.4f}/{mf_vp:.4f} {gap_vp} | vmod {md_vm:.4f}/{mf_vm:.4f} {gap_vm} | '
          f'dvp {md_dvp:.4f}/{mf_dvp:.4f} | dvm {md_dvm:.4f}/{mf_dvm:.4f}')

print('\n=== C3. per-cell DROP threshold scans (in-band lines) ===')
def best_T(ls, var, lo=0.0, hi=0.22, step=0.001):
    best = None
    T = lo
    while T <= hi + 1e-9:
        fn = sum(1 for L in ls if not (var(L) < T) and L['n'] == -1)
        fp = sum(1 for L in ls if var(L) < T and L['n'] != -1)
        e = fn + fp
        if best is None or e < best[1]:
            best = (round(T, 4), e, fn, fp)
        T += step
    return best
cells = [
    ('39.785 dec=-1', [L for L in LINES if bands(L) and round(L['pitch'], 3) == 39.785 and L['dec'] == -1]),
    ('39.785 dec=0', [L for L in LINES if bands(L) and round(L['pitch'], 3) == 39.785 and L['dec'] == 0]),
    ('20.97 dec=0 non-tab', [L for L in LINES if bands(L) and round(L['pitch'], 3) == 20.97 and L['dec'] == 0 and not L['table_above']]),
    ('20.97 dec=0 tab', [L for L in LINES if bands(L) and round(L['pitch'], 3) == 20.97 and L['dec'] == 0 and L['table_above']]),
    ('20.97 dec=-1 tab', [L for L in LINES if bands(L) and round(L['pitch'], 3) == 20.97 and L['dec'] == -1 and L['table_above']]),
    ('20.97 dec=-1 non-tab', [L for L in LINES if bands(L) and round(L['pitch'], 3) == 20.97 and L['dec'] == -1 and not L['table_above']]),
]
for name, s in cells:
    nd = sum(1 for L in s if L['n'] == -1)
    print(f'  {name}: n={len(s)} drops={nd}')
    for vname, var in [('vp', vp), ('vmod', lambda L: L['vmod']),
                       ('vp-vp0', lambda L: vp(L) - L['vp_0']),
                       ('vmod-vmod0', lambda L: L['vmod'] - L['vmod_0'])]:
        b = best_T(s, var)
        print(f'    {vname}: best T={b[0]} err={b[1]} (FN={b[2]} FP={b[3]})')
    # clean gap on vp?
    dr = [vp(L) for L in s if L['n'] == -1]
    fl = [vp(L) for L in s if L['n'] == 0]
    if dr and fl:
        print(f'    vp gap: max drop {max(dr):.4f} vs min floor {min(fl):.4f} -> '
              f'{"CLEAN" if max(dr) < min(fl) else "OVERLAP"}')

print('\n=== C4. ceiling rule candidates ===')
def ceil_conf(pred, ls, label):
    tp = sum(1 for L in ls if pred(L) and L['n'] == 1)
    fn = sum(1 for L in ls if not pred(L) and L['n'] == 1)
    fp = sum(1 for L in ls if pred(L) and L['n'] != 1)
    print(f'  {label}: TP={tp} FN={fn} FP={fp} (ceilings total {sum(1 for L in ls if L["n"]==1)})')
    return tp, fn, fp
# R1 per-line: bold AND vmod > 0.0325 AND (phi > 0.035 OR lines_above <= 1)
r1 = lambda L: L['bold'] and L['vmod'] > 0.0325 and (L['phi'] > 0.035 or L['lines_above'] <= 1)
g5 = lambda L: L['pitch_mod'] <= 0.0421 and vp(L) > 0.0932
print('  --- all 1089 lines ---')
ceil_conf(r1, LINES, 'R1-analog')
ceil_conf(g5, LINES, 'G5-analog (pitch_mod<=0.0421 & vp>0.0932)')
ceil_conf(lambda L: r1(L) or g5(L), LINES, 'R1 OR G5')
print('  --- non-first lines ---')
ceil_conf(r1, NF, 'R1-analog')
ceil_conf(g5, NF, 'G5-analog')
ceil_conf(lambda L: r1(L) or g5(L), NF, 'R1 OR G5')
print('  --- vp-high scans (non-first) ---')
for T in (0.15, 0.16, 0.17, 0.175, 0.18, 0.19, 0.20):
    ceil_conf(lambda L, T=T: vp(L) > T, NF, f'vp>{T}')
print('  --- vmod-high scans (non-first) ---')
for T in (0.09, 0.10, 0.105, 0.11):
    ceil_conf(lambda L, T=T: L['vmod'] > T, NF, f'vmod>{T}')
print('  --- k>=12 & vp>0.17 (non-first) ---')
ceil_conf(lambda L: L['k'] >= 12 and vp(L) > 0.17, NF, 'k>=12 & vp>0.17')
ceil_conf(lambda L: L['k'] >= 12 and vp(L) > 0.17, LINES, 'k>=12 & vp>0.17 (all)')
print('  --- combined: G5 OR R1 OR (k>=12 & vp>0.17) ---')
ceil_conf(lambda L: g5(L) or r1(L) or (L['k'] >= 12 and vp(L) > 0.17), NF, 'G5|R1|late')
ceil_conf(lambda L: g5(L) or r1(L) or (L['k'] >= 12 and vp(L) > 0.17), LINES, 'G5|R1|late (all)')
print('  --- R1-analog FPs (all lines): who would wrongly ceiling? ---')
for L in LINES:
    if r1(L) and L['n'] != 1:
        print(f'    FP blk{L["block"]} p{L["page"]} k={L["k"]} n={L["n"]:+d} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} pitch={L["pitch"]:.3f} la={L["lines_above"]} dec={L["dec"]:+d}')
print('  --- R1-analog FNs among ceilings (all lines) ---')
for L in LINES:
    if L['n'] == 1 and not r1(L):
        print(f'    FN blk{L["block"]} p{L["page"]} k={L["k"]} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
              f'bold={L["bold"]} pitch={L["pitch"]:.3f} pitch_mod={L["pitch_mod"]:.3f} '
              f'la={L["lines_above"]} dec={L["dec"]:+d} n_prev={L["n_prev"]}')

print('\n=== C5. all k>=10 lines, pitch 39.785 (late lines: ceilings vs floors) ===')
late = [L for L in LINES if round(L['pitch'], 3) == 39.785 and L['k'] >= 10]
for L in sorted(late, key=lambda x: (x['page'], x['block'], x['k'])):
    print(f'  blk{L["block"]} p{L["page"]} k={L["k"]} n={L["n"]:+d} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
          f'phi={L["phi"]:.2f} dec={L["dec"]:+d} n_prev={L["n_prev"]} la={L["lines_above"]} '
          f'bold={L["bold"]} band={L["band"]}')

print('\n=== C6. blk110/blk117 contradiction ===')
for (pg, blk) in [(25, 110), (26, 110), (28, 117), (29, 117), (32, 123), (33, 123)]:
    ls = by_chunk.get((pg, blk), [])
    if not ls:
        continue
    r = EXK[(pg, blk)]
    print(f'  blk{blk} p{pg} dec={ls[0]["dec"]:+d} vmod0={ls[0]["vmod"]:.4f} vp0={vp(ls[0]):.4f} '
          f'la={ls[0]["lines_above"]} is_cont={ls[0]["is_cont"]} pitch={ls[0]["pitch"]:.3f}:')
    print('    k : ' + ' '.join(f'{L["k"]:>6d}' for L in ls))
    print('    n : ' + ' '.join(f'{L["n"]:>+6d}' for L in ls))
    print('    vm: ' + ' '.join(f'{L["vmod"]:6.3f}' for L in ls))
    print('    ph: ' + ' '.join(f'{L["phi"]:6.2f}' for L in ls))
    print('    vp: ' + ' '.join(f'{vp(L):6.3f}' for L in ls))
print('  --- the Round-43 contradiction restated: phi=0.07 lines ---')
for (pg, blk) in [(25, 110), (28, 117), (29, 117)]:
    ls = by_chunk.get((pg, blk), [])
    for L in ls:
        if L['phi'] == 0.07:
            print(f'    blk{blk} p{pg} k={L["k"]} vmod={L["vmod"]:.4f} vp={vp(L):.4f} n={L["n"]:+d} '
                  f'n_prev={L["n_prev"]} vmod0={L["vmod_0"]:.4f} la={L["lines_above"]}')
print('  --- ALL phi=0.07 in-band lines: drop vs floor by (vmod, k, n_prev, vmod0) ---')
s = [L for L in LINES if bands(L) and L['phi'] == 0.07]
print(f'    n={len(s)} drops={sum(1 for L in s if L["n"]==-1)} floors={sum(1 for L in s if L["n"]==0)}')
for L in sorted(s, key=lambda x: x['vmod']):
    print(f'    blk{L["block"]} p{L["page"]} k={L["k"]} vmod={L["vmod"]:.4f} vp={vp(L):.4f} '
          f'n={L["n"]:+d} n_prev={L["n_prev"]} vmod0={L["vmod_0"]:.4f} la={L["lines_above"]} '
          f'dec={L["dec"]:+d} pitch={L["pitch"]:.3f}')
