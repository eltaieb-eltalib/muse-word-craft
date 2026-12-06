#!/usr/bin/env python3
"""Round 45 part F — step-quantization model tests on the rebuilt 1088-line
decision data (lines45.json).

Ground truth per chunk: ideal baselines I_k = v + k*pitch; Word baselines
W_k = I_k - dy_k (dy from tm_dys); n_k = (W_k - floor_k)/0.12 exactly
(resid <= 0.000016).  floor_k = I_k - vmod_k; the grid step
s*_k = floor_k - floor_{k-1} = pitch - (vmod_k - vmod_{k-1}); the Word step
s_k = W_k - W_{k-1} = s*_k + (n_k - n_{k-1})*0.12.

Models (all sequential, anchored on the chunk's TRUE first line n_0 — the
same convention as Round 44's non-first scoring; an engine would anchor on
r41b's first-line package, 255/275):
  B-mode(d): teacher-forced Model B (Round 44 E4): n_k =
      mode((n_{k-1}^{true}*0.12 + (vmod_k - vmod_{k-1}) + d)/0.12).
      mode=round is "step by exactly pitch from the previous Word line,
      snap to the nearest grid point"; floor/ceil are snap-down/snap-up.
  Bf-mode(d): FREE-RUNNING Model B: same recurrence but n_{k-1} is the
      model's own previous prediction (errors compound — the honest
      engine evaluation).
  A-mode(d): Model A (Round 44 E4): n_k = n_0 +
      mode(((vmod_k - vmod_0) + k*d)/0.12).
  Q-snap: literal task variant (a): quantised step
      step_q = pitch + round((s*_k - pitch)/0.12)*0.12, pred_k =
      W_{k-1}^{pred} + step_q, n_k = snap((pred_k - floor_k)/0.12),
      snap in {round, floor, ceil}, free-running.
  D-cum: literal task variant (b): n_k = n_0 + k*dec (m = dec every step).
  N-cum: literal task variant (c): n_k = n_0 + N(k), N(k) = cumulative
      count of accumulated-fractional-pitch-error crossings:
      E_k = k*(pitch - pitch_q), pitch_q = pitch floored/rounded to a
      multiple of 0.12; N(k) = round(E_k/0.12) or floor((E_k+0.06)/0.12).
Held-out: delta fitted on odd pages, tested on even, and vice versa.
Targeted: the 7 v3.1 errors (4 missed ceilings, 2 sequential +/-2, 1
sequential drop) and the v3.1 0-error cells.
Combination: lines where a step variant disagrees with v3.1 — does the
step variant get those right without breaking v3.1-correct lines?
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r45-scratch/lines45.json'))
EX = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
EXK = {(r['page'], r['block']): r for r in EX}
GRID = 0.12

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)
def vp(L):
    return L['vmod'] + L['phi']
def mode_val(x, mode):
    if mode == 'round':
        return math.floor(x + 0.5)
    if mode == 'floor':
        return math.floor(x + 1e-9)
    return math.ceil(x - 1e-9)

by_chunk = defaultdict(list)
for L in LINES:
    by_chunk[(L['page'], L['block'])].append(L)
for ls in by_chunk.values():
    ls.sort(key=lambda x: x['k'])
for L in LINES:
    ls = by_chunk[(L['page'], L['block'])]
    i = L['k']
    L['n_prev'] = ls[i - 1]['n'] if i > 0 else None
    L['vp_0'] = vp(ls[0])
    L['dvp'] = vp(L) - L['vp_0']
    L['dvmod'] = L['vmod'] - ls[0]['vmod']
    L['dvmod_step'] = (L['vmod'] - ls[i - 1]['vmod']) if i > 0 else None
    L['dn'] = (L['n'] - ls[i - 1]['n']) if i > 0 else None
    L['is_cont'] = 1 if EXK[(L['page'], L['block'])]['is_continuation'] else 0

NF = [L for L in LINES if L['k'] > 0]
NF_ODD = [L for L in NF if L['page'] % 2 == 1]
NF_EVEN = [L for L in NF if L['page'] % 2 == 0]

def score(pred_fn, ls):
    """pred_fn(chunk_lines, L) -> predicted n. Returns (exact, n)."""
    ok = 0
    for L in ls:
        if pred_fn(by_chunk[(L['page'], L['block'])], L) == L['n']:
            ok += 1
    return ok, len(ls)

# --- Model B teacher-forced / free-running, Model A -----------------------
def pred_B(ls, L, mode, d, free):
    n_prev = ls[0]['n']
    if free:
        # walk from k=0 with own predictions
        for j in range(1, L['k'] + 1):
            n_prev = mode_val((n_prev * GRID + (ls[j]['vmod'] - ls[j - 1]['vmod']) + d) / GRID, mode)
        return n_prev
    return mode_val((ls[L['k'] - 1]['n'] * GRID + L['dvmod_step'] + d) / GRID, mode)

def pred_A(ls, L, mode, d):
    return ls[0]['n'] + mode_val((L['dvmod'] + L['k'] * d) / GRID, mode)

def scan(fn_name, fn, d_range, ls_tr, ls_te, label):
    best = None
    for d in d_range:
        ok, _ = score(lambda ls, L, d=d: fn(ls, L, d), ls_tr)
        if best is None or ok > best[1]:
            best = (d, ok)
    ok_te, _ = score(lambda ls, L, d=best[0]: fn(ls, L, d), ls_te)
    ok_all, n_all = score(lambda ls, L, d=best[0]: fn(ls, L, d), NF)
    print(f'  {label}: train best d={best[0]:+.4f} ({best[1]}/{len(ls_tr)}) '
          f'-> test {ok_te}/{len(ls_te)}; all-pages at train-best d: {ok_all}/{n_all}')
    return best

print('=== F1. Model B (sequential, step-snap) delta scans ===')
deltas = [i * 0.001 for i in range(-30, 31)]
for mode in ('round', 'floor', 'ceil'):
    for free in (False, True):
        tag = f'B-{mode} {"free" if free else "teacher"}'
        print(f'  {tag} d=0: all {score(lambda ls, L: pred_B(ls, L, mode, 0.0, free), NF)} '
              f'odd {score(lambda ls, L: pred_B(ls, L, mode, 0.0, free), NF_ODD)} '
              f'even {score(lambda ls, L: pred_B(ls, L, mode, 0.0, free), NF_EVEN)}')
        scan('B', lambda ls, L, d: pred_B(ls, L, mode, d, free), deltas,
             NF_ODD, NF_EVEN, f'{tag} odd->even')
        scan('B', lambda ls, L, d: pred_B(ls, L, mode, d, free), deltas,
             NF_EVEN, NF_ODD, f'{tag} even->odd')

print('\n=== F2. Model A (anchor) delta scans ===')
for mode in ('round', 'floor', 'ceil'):
    print(f'  A-{mode} d=0: all {score(lambda ls, L: pred_A(ls, L, mode, 0.0), NF)} '
          f'odd {score(lambda ls, L: pred_A(ls, L, mode, 0.0), NF_ODD)} '
          f'even {score(lambda ls, L: pred_A(ls, L, mode, 0.0), NF_EVEN)}')
    scan('A', lambda ls, L, d: pred_A(ls, L, mode, d), deltas,
         NF_ODD, NF_EVEN, f'A-{mode} odd->even')
    scan('A', lambda ls, L, d: pred_A(ls, L, mode, d), deltas,
         NF_EVEN, NF_ODD, f'A-{mode} even->odd')

print('\n=== F3. per-pitch best delta (d=0 baseline + best) ===')
for p in (39.785, 20.97, 30.502, 26.523, 30.592, 39.902, 59.854):
    sub = [L for L in NF if round(L['pitch'], 3) == p]
    if not sub:
        continue
    for mode in ('round',):
        for free in (False, True):
            ok0, _ = score(lambda ls, L: pred_B(ls, L, mode, 0.0, free), sub)
            best = None
            for d in deltas:
                ok, _ = score(lambda ls, L, dd=d: pred_B(ls, L, mode, dd, free), sub)
                if best is None or ok > best[1]:
                    best = (d, ok)
            oka, _ = score(lambda ls, L: pred_A(ls, L, mode, 0.0), sub)
            besta = None
            for d in deltas:
                ok, _ = score(lambda ls, L, dd=d: pred_A(ls, L, mode, dd), sub)
                if besta is None or ok > besta[1]:
                    besta = (d, ok)
            print(f'  pitch {p}: n={len(sub)} B-{"free" if free else "teach"} d=0 {ok0} '
                  f'best d={best[0]:+.3f} {best[1]}; A d=0 {oka} best d={besta[0]:+.3f} {besta[1]}')

print('\n=== F4. literal variant (a): quantised step + snap, free-running ===')
def pred_Q(ls, L, snap):
    # walk from the true first line; W_0 in grid units is n_0 (relative to floor_0)
    n_prev = ls[0]['n']
    pitch = ls[0]['pitch']
    for j in range(1, L['k'] + 1):
        dvmod_step = ls[j]['vmod'] - ls[j - 1]['vmod']
        s_star = pitch - dvmod_step          # floor_k - floor_{k-1}
        m = mode_val((s_star - pitch) / GRID, 'round')
        step_q = pitch + m * GRID
        # pred_k - floor_k, in grid units, relative to prev true grid pos:
        # pred_k = W_{k-1}^{pred} + step_q; W_{k-1}^{pred} = floor_{k-1} + n_prev*0.12
        # pred_k - floor_k = n_prev*0.12 + (floor_{k-1} + step_q - floor_k)
        #                  = n_prev*0.12 + step_q - s_star
        n_prev = mode_val((n_prev * GRID + step_q - s_star) / GRID, snap)
    return n_prev
for snap in ('round', 'floor', 'ceil'):
    print(f'  Q-{snap}: all {score(lambda ls, L: pred_Q(ls, L, snap), NF)} '
          f'odd {score(lambda ls, L: pred_Q(ls, L, snap), NF_ODD)} '
          f'even {score(lambda ls, L: pred_Q(ls, L, snap), NF_EVEN)}')

print('\n=== F5. literal variant (b): cumulative dec ===')
def pred_D(ls, L):
    return ls[0]['n'] + L['k'] * ls[0]['dec']
print(f'  D-cum: all {score(pred_D, NF)} odd {score(pred_D, NF_ODD)} even {score(pred_D, NF_EVEN)}')

print('\n=== F6. literal variant (c): cumulative-N from fractional pitch error ===')
def pred_N(ls, L, qmode, nmode):
    pitch = ls[0]['pitch']
    if qmode == 'floor':
        pq = math.floor(pitch / GRID) * GRID
    else:
        pq = math.floor(pitch / GRID + 0.5) * GRID
    E = L['k'] * (pitch - pq)
    if nmode == 'round':
        Nk = mode_val(E / GRID, 'round')
    else:  # floor((E+0.06)/0.12): increments when E crosses 0.06, 0.18, ...
        Nk = math.floor((E + 0.06) / GRID + 1e-9)
    return ls[0]['n'] + Nk
for qmode in ('floor', 'round'):
    for nmode in ('round', 'cross006'):
        print(f'  N-cum pitch_q={qmode} N={nmode}: all '
              f'{score(lambda ls, L: pred_N(ls, L, qmode, nmode), NF)} '
              f'odd {score(lambda ls, L: pred_N(ls, L, qmode, nmode), NF_ODD)} '
              f'even {score(lambda ls, L: pred_N(ls, L, qmode, nmode), NF_EVEN)}')

print('\n=== F7. step features of the 7 v3.1 errors + the +/-2 lines ===')
print('  (true dn = n_k - n_{k-1}; B-round teacher d=0 predicts dn=+1 iff '
      'dvmod_step>0.06, -1 iff dvmod_step<-0.06, else 0)')
for (pg, blk, k) in [(1, 5, 2), (12, 39, 1), (18, 76, 1), (18, 76, 2),
                     (71, 174, 1), (78, 192, 1), (95, 279, 1), (78, 192, 2)]:
    L = [x for x in LINES if x['page'] == pg and x['block'] == blk and x['k'] == k][0]
    ls = by_chunk[(pg, blk)]
    print(f'  blk{blk} p{pg} k={k}: true n={L["n"]:+d} n_prev={L["n_prev"]:+d} '
          f'dn={L["dn"]:+d} dvmod_step={L["dvmod_step"]:+.4f} '
          f'vmod={L["vmod"]:.4f} vp={vp(L):.4f} dvp={L["dvp"]:+.4f} '
          f'pitch={L["pitch"]:.3f} bold={L["bold"]} dec={L["dec"]:+d} '
          f'B-rnd-teach={pred_B(ls, L, "round", 0.0, False):+d} '
          f'B-flr-teach={pred_B(ls, L, "floor", 0.0, False):+d} '
          f'B-ceil-teach={pred_B(ls, L, "ceil", 0.0, False):+d} '
          f'B-rnd-free={pred_B(ls, L, "round", 0.0, True):+d} '
          f'A-rnd={pred_A(ls, L, "round", 0.0):+d} '
          f'Q-rnd={pred_Q(ls, L, "round"):+d}')

print('\n=== F8. distribution of true dn vs dvmod_step (does the step carry dn?) ===')
tab = Counter()
for L in NF:
    step_sign = 1 if L['dvmod_step'] > 0.06 else (-1 if L['dvmod_step'] < -0.06 else 0)
    tab[(L['dn'], step_sign)] += 1
print('  rows=true dn, cols=sign(dvmod_step) at |.|>0.06 threshold:')
for dn in sorted(set(d for d, _ in tab)):
    print(f'   dn={dn:+d}: ' +
          ', '.join(f'sign={s:+d}:{tab[(dn, s)]}' for s in (-1, 0, 1)))
print('  dn histogram (all non-first):', dict(sorted(Counter(L['dn'] for L in NF).items())))
print('  |dvmod_step|>0.06 lines:', sum(1 for L in NF if abs(L['dvmod_step']) > 0.06),
      '/', len(NF))

print('\n=== F9. combination: where do step variants disagree with v3.1? ===')
def drop_rule(L):
    if not bands(L):
        return False
    p = round(L['pitch'], 3)
    if p == 20.97:
        if L['table_above']:
            return vp(L) < 0.13
        return vp(L) < 0.061 if L['dec'] == -1 else vp(L) < 0.072
    if p == 39.785:
        if L['dec'] == -1:
            return (L['lines_above'] == 0 and L['dvp'] < 0.058) or \
                   (L['lines_above'] > 0 and vp(L) < 0.095)
        if L['dec'] == 0:
            return (L['k'] % 2 == 0 and vp(L) < 0.0676) or \
                   (L['k'] % 2 == 1 and L['lines_above'] >= 1 and L['dvp'] < -0.04 and vp(L) < 0.095)
        return False
    return vp(L) < 0.095
def ceil_rule(L):
    if L['pitch_mod'] <= 0.0421 and vp(L) > 0.095:
        return True
    if L['k'] >= 12 and L['k'] % 2 == 0 and vp(L) > 0.17 and L['lines_above'] == 0:
        return True
    return False
def v31(L):
    if drop_rule(L):
        return -1
    if ceil_rule(L):
        return 1
    return 0
for name, fn in [('B-round teacher d=0', lambda ls, L: pred_B(ls, L, 'round', 0.0, False)),
                 ('B-round free d=0', lambda ls, L: pred_B(ls, L, 'round', 0.0, True)),
                 ('B-ceil teacher d=0', lambda ls, L: pred_B(ls, L, 'ceil', 0.0, False)),
                 ('B-floor teacher d=0', lambda ls, L: pred_B(ls, L, 'floor', 0.0, False)),
                 ('A-round d=0', lambda ls, L: pred_A(ls, L, 'round', 0.0)),
                 ('Q-round', lambda ls, L: pred_Q(ls, L, 'round'))]:
    dis = [L for L in NF if fn(by_chunk[(L['page'], L['block'])], L) != v31(L)]
    step_right = sum(1 for L in dis if fn(by_chunk[(L['page'], L['block'])], L) == L['n'])
    v31_right = sum(1 for L in dis if v31(L) == L['n'])
    print(f'  {name}: disagrees with v3.1 on {len(dis)} lines; '
          f'step-variant right on {step_right}, v3.1 right on {v31_right}')
    for L in dis:
        if fn(by_chunk[(L['page'], L['block'])], L) == L['n'] and v31(L) != L['n']:
            print(f'    STEP WINS: blk{L["block"]} p{L["page"]} k={L["k"]} '
                  f'true {L["n"]:+d} v3.1 {v31(L):+d} step {fn(by_chunk[(L["page"], L["block"])], L):+d}')
print('  v3.1 non-first exact (rebuilt data):',
      f'{sum(1 for L in NF if v31(L) == L["n"])}/{len(NF)}')
