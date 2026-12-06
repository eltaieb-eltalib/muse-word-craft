#!/usr/bin/env python3
"""Round 44 part E — mechanism hunt: the anchor-stepping (Model A) and
sequential-stepping (Model B) delta fits, 2D DROP-rule search, dec=0 dvp
scan, late-ceiling FPs, and blk83/blk76 forensics.

E1. 2D DROP grid search, dec=-1 pitch 39.785: (dvp x vmod), (dvp x phi),
    (vp x vmod); fit on odd pages, test on even, and vice versa.
E2. dec=0 pitch 39.785: dvp<T scan; odd-k floors by k; (dvp<-0.04).
E3. The 3 FPs of the late-ceiling rule on all non-first lines.
E4. Model A (anchor): n_k = dec + mode((dvmod_k + k*delta)/0.12);
    Model B (sequential): n_k = mode((n_prev*0.12 + dvmod_step + delta)/0.12).
    Per-chunk delta intervals + global scan, round/ceil/floor modes.
E5. blk83/blk76 forensics: line counts, last-line status, band membership.
E6. Reassembled full rule with E1/E2 improvements + held-out evaluation.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r44-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r44-scratch/features43.json'))
EXK = {(r['page'], r['block']): r for r in EX}
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}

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
    L['dvp'] = vp(L) - L['vp_0']
    L['dvmod'] = L['vmod'] - L['vmod_0']
    L['dvmod_step'] = (L['vmod'] - ls[i - 1]['vmod']) if i > 0 else None
    L['n_lines'] = EXK[(L['page'], L['block'])]['n_lines_chunk']
    L['is_last'] = 1 if L['k'] == L['n_lines'] - 1 else 0

NF = [L for L in LINES if L['k'] > 0]
IB = [L for L in LINES if bands(L)]

def drop_err(pred, ls):
    tp = sum(1 for L in ls if pred(L) and L['n'] == -1)
    fn = sum(1 for L in ls if not pred(L) and L['n'] == -1)
    fp = sum(1 for L in ls if pred(L) and L['n'] != -1)
    return tp, fn, fp, fn + fp

print('=== E1. 2D DROP grid, dec=-1 pitch 39.785 (in-band) ===')
s = [L for L in IB if round(L['pitch'], 3) == 39.785 and L['dec'] == -1]
s_odd = [L for L in s if L['page'] % 2 == 1]
s_even = [L for L in s if L['page'] % 2 == 0]
def grid_search(ls_tr, ls_te, var1, t1s, var2, t2s, label):
    best = None
    for t1 in t1s:
        for t2 in t2s:
            e = drop_err(lambda L, t1=t1, t2=t2: var1(L) < t1 and var2(L) > t2, ls_tr)[3]
            if best is None or e < best[0]:
                best = (e, t1, t2)
    e_te = drop_err(lambda L: var1(L) < best[1] and var2(L) > best[2], ls_te)[3]
    print(f'  {label}: train best err={best[0]} at ({best[1]}, {best[2]}) -> test err={e_te}')
    return best
# dvp < T1 AND vmod > T2
grid_search(s_odd, s_even, lambda L: L['dvp'], [0.04, 0.045, 0.05, 0.052, 0.055, 0.06, 0.0652, 0.07],
            lambda L: L['vmod'], [0.0, 0.02, 0.03, 0.04, 0.045, 0.05], 'dvp<T1 & vmod>T2 (odd->even)')
grid_search(s_even, s_odd, lambda L: L['dvp'], [0.04, 0.045, 0.05, 0.052, 0.055, 0.06, 0.0652, 0.07],
            lambda L: L['vmod'], [0.0, 0.02, 0.03, 0.04, 0.045, 0.05], 'dvp<T1 & vmod>T2 (even->odd)')
# dvp < T1 AND phi < T2
grid_search(s_odd, s_even, lambda L: L['dvp'], [0.04, 0.05, 0.052, 0.055, 0.06, 0.07],
            lambda L: -L['phi'], [-0.11, -0.08, -0.06, -0.03], 'dvp<T1 & phi<T2 (odd->even)')
# vp < T1 AND dvp < T2 (both upper bounds)
def grid2(ls_tr, ls_te, label):
    best = None
    for t1 in (0.09, 0.0932, 0.10, 0.11, 0.12, 0.13, 0.14):
        for t2 in (0.03, 0.04, 0.052, 0.06, 0.07, 0.09):
            e = drop_err(lambda L, t1=t1, t2=t2: vp(L) < t1 and L['dvp'] < t2, ls_tr)[3]
            if best is None or e < best[0]:
                best = (e, t1, t2)
    e_te = drop_err(lambda L: vp(L) < best[1] and L['dvp'] < best[2], ls_te)[3]
    print(f'  {label}: train best err={best[0]} at vp<{best[1]} & dvp<{best[2]} -> test err={e_te}')
grid2(s_odd, s_even, 'vp<T1 & dvp<T2 (odd->even)')
grid2(s_even, s_odd, 'vp<T1 & dvp<T2 (even->odd)')
print('  baseline dvp<0.052: train odd err=%d even err=%d' % (
    drop_err(lambda L: L['dvp'] < 0.052, s_odd)[3],
    drop_err(lambda L: L['dvp'] < 0.052, s_even)[3]))
print('  dvp<0.052 & vmod>0.04 on ALL of s:',
      drop_err(lambda L: L['dvp'] < 0.052 and L['vmod'] > 0.04, s))
print('  dvp<0.052 & vmod>0.04: odd err=%d even err=%d' % (
    drop_err(lambda L: L['dvp'] < 0.052 and L['vmod'] > 0.04, s_odd)[3],
    drop_err(lambda L: L['dvp'] < 0.052 and L['vmod'] > 0.04, s_even)[3]))
print('  errors of (dvp<0.052 & vmod>0.04) on s:')
for L in s:
    pred = L['dvp'] < 0.052 and L['vmod'] > 0.04
    if pred != (L['n'] == -1):
        print(f'    {"FN" if L["n"]==-1 else "FP"} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'n={L["n"]:+d} dvp={L["dvp"]:.4f} vmod={L["vmod"]:.4f} vp={vp(L):.4f} '
              f'phi={L["phi"]:.2f} n_prev={L["n_prev"]} la={L["lines_above"]}')

print('\n=== E2. dec=0 pitch 39.785: dvp scan + odd-k floors by k ===')
s0 = [L for L in IB if round(L['pitch'], 3) == 39.785 and L['dec'] == 0]
for T in (-0.06, -0.055, -0.05, -0.045, -0.04, -0.035, -0.03, -0.02, 0.0):
    print(f'  dvp<{T}: {drop_err(lambda L, T=T: L["dvp"] < T, s0)}')
print('  odd-k floors with vp<=0.0932, by k:')
print('   ', Counter(L['k'] for L in s0 if L['n'] == 0 and L['k'] % 2 == 1 and vp(L) <= 0.0932))
print('  odd-k drops with vp<=0.0932, by k:')
print('   ', Counter(L['k'] for L in s0 if L['n'] == -1 and L['k'] % 2 == 1 and vp(L) <= 0.0932))
print('  (dvp<-0.04) errors:')
for L in s0:
    pred = L['dvp'] < -0.04
    if pred != (L['n'] == -1):
        print(f'    {"FN" if L["n"]==-1 else "FP"} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'n={L["n"]:+d} dvp={L["dvp"]:.4f} vp={vp(L):.4f} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} n_prev={L["n_prev"]} la={L["lines_above"]} vp0={L["vp_0"]:.4f}')
print('  dvp<-0.04: odd err=%d even err=%d' % (
    drop_err(lambda L: L['dvp'] < -0.04, [L for L in s0 if L['page'] % 2 == 1])[3],
    drop_err(lambda L: L['dvp'] < -0.04, [L for L in s0 if L['page'] % 2 == 0])[3]))
print('  dvp<-0.04 & vp<0.0932: ', drop_err(lambda L: L['dvp'] < -0.04 and vp(L) < 0.0932, s0))
print('  dvp<-0.045: ', drop_err(lambda L: L['dvp'] < -0.045, s0))
print('  dvp<-0.0445: ', drop_err(lambda L: L['dvp'] < -0.0445, s0))

print('\n=== E3. late-ceiling rule FPs on all non-first lines ===')
def late(L):
    return L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0
for L in NF:
    if late(L) and L['n'] != 1:
        print(f'  FP blk{L["block"]} p{L["page"]} k={L["k"]} n={L["n"]:+d} vp={vp(L):.4f} '
              f'vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} pitch={L["pitch"]:.3f} '
              f'bold={L["bold"]} dec={L["dec"]:+d} n_prev={L["n_prev"]} la={L["lines_above"]}')
print('  late-rule TPs by pitch:', Counter(round(L['pitch'], 3) for L in NF if late(L) and L['n'] == 1))

print('\n=== E4. Model A / Model B delta fits ===')
def mode_val(x, mode):
    if mode == 'round':
        return math.floor(x + 0.5)
    if mode == 'floor':
        return math.floor(x + 1e-9)
    return math.ceil(x - 1e-9)
# Model A per-chunk delta interval: n_k = dec + mode((dvmod_k + k*delta)/0.12)
def modelA_interval(ls, mode):
    lo, hi = -1.0, 1.0
    for L in ls[1:]:
        k = L['k']
        e = L['n'] - ls[0]['n']
        dvm = L['vmod'] - ls[0]['vmod']
        # mode((dvm + k*d)/0.12) == e
        if mode == 'round':
            a, b = (e - 0.5) * 0.12 - dvm, (e + 0.5) * 0.12 - dvm
        elif mode == 'floor':
            a, b = e * 0.12 - dvm, (e + 1) * 0.12 - dvm
        else:  # ceil: (e-1, e]
            a, b = (e - 1) * 0.12 - dvm, e * 0.12 - dvm
        lo = max(lo, a / k)
        hi = min(hi, b / k)
    return lo, hi
# Model B per-chunk: n_k = mode((n_prev*0.12 + dvmod_step + delta)/0.12)
def modelB_interval(ls, mode):
    lo, hi = -1.0, 1.0
    for i in range(1, len(ls)):
        L, P = ls[i], ls[i - 1]
        e = L['n']
        base = P['n'] * 0.12 + (L['vmod'] - P['vmod'])
        if mode == 'round':
            a, b = (e - 0.5) * 0.12 - base, (e + 0.5) * 0.12 - base
        elif mode == 'floor':
            a, b = e * 0.12 - base, (e + 1) * 0.12 - base
        else:
            a, b = (e - 1) * 0.12 - base, e * 0.12 - base
        lo = max(lo, a)
        hi = min(hi, b)
    return lo, hi
for model_name, fn in [('A-anchor', modelA_interval), ('B-sequential', modelB_interval)]:
    for mode in ('round', 'floor', 'ceil'):
        ok_chunks = 0
        tot_chunks = 0
        intervals = []
        bad = []
        for key, ls in sorted(by_chunk.items()):
            if len(ls) < 2:
                continue
            tot_chunks += 1
            lo, hi = fn(ls, mode)
            if lo < hi:
                ok_chunks += 1
                intervals.append((lo, hi, key))
            else:
                bad.append(key)
        # common intersection over OK chunks
        if intervals:
            clo = max(i[0] for i in intervals)
            chi = min(i[1] for i in intervals)
        else:
            clo, chi = None, None
        print(f'  Model {model_name} mode={mode}: chunks with non-empty delta interval: '
              f'{ok_chunks}/{tot_chunks}; common intersection: '
              f'[{clo if clo is None else round(clo, 5)}, {chi if chi is None else round(chi, 5)}] '
              f'{"NON-EMPTY" if clo is not None and clo < chi else "empty"}')
        if model_name == 'A-anchor' and mode == 'round':
            print(f'    failing chunks (sample): {bad[:20]} (total {len(bad)})')
# global delta scan for Model A round: count exact lines
print('  Model A round, global delta scan (all non-first lines):')
for delta in (-0.01, -0.005, -0.003, 0.0, 0.003, 0.005, 0.0058, 0.01):
    ok = 0
    for L in NF:
        ls = by_chunk[(L['page'], L['block'])]
        pred = ls[0]['n'] + mode_val((L['vmod'] - ls[0]['vmod'] + L['k'] * delta) / 0.12, 'round')
        if pred == L['n']:
            ok += 1
    print(f'    delta={delta:+.4f}: exact {ok}/{len(NF)} = {ok/len(NF):.4f}')
print('  Model A round, per-pitch best delta (non-first lines):')
for p in (39.785, 20.97, 30.502, 26.523):
    sub = [L for L in NF if round(L['pitch'], 3) == p]
    if not sub:
        continue
    best = None
    for di in range(-20, 21):
        delta = di * 0.001
        ok = 0
        for L in sub:
            ls = by_chunk[(L['page'], L['block'])]
            pred = ls[0]['n'] + mode_val((L['vmod'] - ls[0]['vmod'] + L['k'] * delta) / 0.12, 'round')
            if pred == L['n']:
                ok += 1
        if best is None or ok > best[1]:
            best = (delta, ok)
    print(f'    pitch {p}: best delta={best[0]:+.3f} exact {best[1]}/{len(sub)} = {best[1]/len(sub):.4f}')

print('\n=== E5. blk83 / blk76 forensics ===')
for (pg, blk) in [(18, 83), (18, 76), (12, 39)]:
    t = TMK.get((pg, blk))
    r = EXK.get((pg, blk))
    ls = by_chunk.get((pg, blk), [])
    print(f'  blk{blk} p{pg}: n_lines_chunk={r["n_lines_chunk"] if r else "?"} '
          f'tm dys={len(t["dys"]) if t else "?"} dec={ls[0]["dec"] if ls else "?"} '
          f'bands={bands(ls[0]) if ls else "?"} pitch={ls[0]["pitch"] if ls else "?"} '
          f'asc_mod={ls[0]["asc_mod"] if ls else "?"} desc_mod={ls[0]["desc_mod"] if ls else "?"} '
          f'pitch_mod={ls[0]["pitch_mod"] if ls else "?"} bold={ls[0]["bold"] if ls else "?"} '
          f'size={ls[0]["size"] if ls else "?"} la={ls[0]["lines_above"] if ls else "?"} '
          f'tab={ls[0]["table_above"] if ls else "?"} centered={ls[0]["centered"] if ls else "?"}')
    if t:
        print(f'    tm v={t["v"]} shift={t["shift"]} pitch={t["pitch"]} dys={t["dys"]}')
    for L in ls:
        print(f'    k={L["k"]} n={L["n"]:+d} is_last={L["is_last"]} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} vp={vp(L):.4f}')
