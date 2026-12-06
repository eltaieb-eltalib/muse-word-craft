#!/usr/bin/env python3
"""Round 48 step 1: LTR anchor work on POM (TNR 14, 48pp).
Diagnosis first, then mechanism tests at decision level (no engine change).

Facts (Round 47): r61 first-line Tm-exact 4/313; dy0 median +0.315
(range 0.061-0.504); bold anchors ~exact; asc/desc identical bold/reg
(13.070/3.028); WC pitch 18.513 vs Word effective 18.48 (+0.033/line).

Hypothesis: LTR pitch chain is NOT quantized (quantize_line_grid is
RTL-only), so +0.033/line accumulates within a page; RTL chains are
quantized to anchor + k*0.12, so they do not drift.

Tests (POM first lines, 313; Word_first = v_ex - dys[0]):
  D0 baseline: |dy0|<=0.005 count.
  D1 dy0 vs lines_above: slope (expect ~0.033 if drift model holds);
     dy0 for lines_above==0.
  D2 drift correction v' = v - 0.033*lines_above: |v'-Word_first| dist;
     then + phase snap: floor_phased(v') vs Word_first step agreement.
  D3 per-pitch drift from chunk sequence: drift_j = sum over previous
     chunks on page of (n_lines_i-1)*(pitch_i - q(pitch_i)),
     q(p)=round(p/0.12)*0.12; v' = v - drift_j.
  D4 phase-snap alone (a): floor_phased(v) + (both/either) rule -> Tm-exact.
  D5 combined (b)+(a): drift-corrected v' + snap + rule -> Tm-exact.
Rule (both/either) from step 2a: DROP iff bands&allow & vm02<T & vmph<T;
  CEIL iff non-bands & (vm02>T | vmph>T); T=0.066. POM bands(): 0/313
  (pitch_mod 0.029 etc. fail) so rule predicts 0/+1 only.
"""
import json, math
from collections import Counter, defaultdict

POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
GRID = 0.12


def grid_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0


def floor_ph(v):
    phi = grid_phase(v)
    return math.floor((v - phi) / GRID + 1e-9) * GRID + phi, phi


def bands(r):
    return (r['pitch_mod64'] > 0.06 and 0.01 < r['asc_mod64'] < 0.08
            and 0.05 < r['desc_mod64'] < 0.10)


def vmod02_of(v):
    return (v - 0.02) % GRID


def rule_dec(v, allow=True):
    fl, phi = floor_ph(v)
    vmph = v - fl
    vm02 = vmod02_of(v)
    # bands() needs pitch/asc/desc mods; caller passes them via closure hack:
    return vmph, vm02


def rule_pred(r, v):
    vmph = v - floor_ph(v)[0]
    vm02 = vmod02_of(v)
    if bands(r) and r['allow_drop'] and vm02 < 0.066 and vmph < 0.066:
        return -1
    if not bands(r) and (vm02 > 0.066 or vmph > 0.066):
        return 1
    return 0


# --- D0/D1 ---
print(f'POM first lines: {len(POM)}')
dy0 = [r['dys'][0] for r in POM]
print(f'D0 baseline Tm-exact |dy0|<=0.005: {sum(1 for d in dy0 if abs(d) <= 0.005)}/{len(POM)}')
print(f'   dy0 median {sorted(dy0)[len(dy0)//2]:.3f} range {min(dy0):.3f}..{max(dy0):.3f}')
la = [r.get('lines_above', 0) for r in POM]
# slope of dy0 vs lines_above (least squares)
n = len(POM)
mx, my = sum(la) / n, sum(dy0) / n
sxy = sum((a - mx) * (b - my) for a, b in zip(la, dy0))
sxx = sum((a - mx) ** 2 for a in la)
print(f'D1 dy0 vs lines_above: slope {sxy/sxx:.4f} pt/line (expect 0.033 if drift model holds); '
      f'corr {sxy / math.sqrt(sxx * sum((b-my)**2 for b in dy0)):.3f}')
for lo, hi in [(0, 0), (1, 3), (4, 6), (7, 10), (11, 15), (16, 40)]:
    sub = [r for r in POM if lo <= r.get('lines_above', 0) <= hi]
    if sub:
        ds = sorted(r['dys'][0] for r in sub)
        print(f'   lines_above {lo}-{hi}: n={len(sub)} dy0 median {ds[len(ds)//2]:.3f} '
              f'range {ds[0]:.3f}..{ds[-1]:.3f}')
# bold vs regular slope
for b in (True, False):
    sub = [(r.get('lines_above', 0), r['dys'][0]) for r in POM if r.get('bold_ex') == b]
    mx = sum(a for a, _ in sub) / len(sub); my = sum(c for _, c in sub) / len(sub)
    sxy = sum((a - mx) * (c - my) for a, c in sub); sxx = sum((a - mx) ** 2 for a, _ in sub)
    print(f'   bold={b}: n={len(sub)} slope {sxy/sxx:.4f} dy0 median {sorted(c for _, c in sub)[len(sub)//2]:.3f}')

# --- D2: uniform 0.033 * lines_above correction ---
print()
print('D2 uniform drift correction v\' = v - 0.033*lines_above:')
res = []
for r in POM:
    v2 = r['v_ex'] - 0.033 * r.get('lines_above', 0)
    w = r['v_ex'] - r['dys'][0]
    res.append(abs(v2 - w))
res_s = sorted(res)
print(f'   |v\'-Word| median {res_s[len(res)//2]:.3f}; <=0.005: {sum(1 for x in res if x <= 0.005)}; '
      f'<=0.06: {sum(1 for x in res if x <= 0.06)}; <=0.12: {sum(1 for x in res if x <= 0.12)}')
# after phase snap + rule on corrected v'
ok = 0
for r in POM:
    v2 = r['v_ex'] - 0.033 * r.get('lines_above', 0)
    w = r['v_ex'] - r['dys'][0]
    fl, _ = floor_ph(v2)
    pred = fl + rule_pred(r, v2) * GRID
    if abs(pred - w) <= 0.005:
        ok += 1
print(f'   + phase snap + (both/either) rule on v\': Tm-exact {ok}/{len(POM)}')

# --- D3: per-pitch drift from chunk sequence (per page, in order) ---
print()
print('D3 per-pitch drift from chunk sequence:')
pages = defaultdict(list)
for r in POM:
    pages[r['page']].append(r)
for p in pages:
    pages[p].sort(key=lambda r: (r['block'], r['chunk_idx']))
q = lambda p: round(p / GRID) * GRID
ok_snap = ok_rule = 0
res3 = []
for p, rs in pages.items():
    drift = 0.0
    for r in rs:
        v2 = r['v_ex'] - drift
        w = r['v_ex'] - r['dys'][0]
        res3.append(abs(v2 - w))
        fl, _ = floor_ph(v2)
        if abs(fl - w) <= 0.005:
            ok_snap += 1
        pred = fl + rule_pred(r, v2) * GRID
        if abs(pred - w) <= 0.005:
            ok_rule += 1
        # accumulate: steps inside this chunk + the step to the next chunk?
        # within-chunk steps: (n_lines-1) at this pitch; the inter-chunk step
        # is spacing (same in WC and Word) so it contributes 0 drift.
        drift += (r['n_lines_chunk'] - 1) * (r['pitch_ex'] - q(r['pitch_ex']))
res3s = sorted(res3)
print(f'   |v\'-Word| median {res3s[len(res3)//2]:.3f}; <=0.005: {sum(1 for x in res3 if x <= 0.005)}; '
      f'<=0.06: {sum(1 for x in res3 if x <= 0.06)}')
print(f'   phase snap on drift-corrected v\': Tm-exact {ok_snap}/{len(POM)}')
print(f'   + (both/either) rule: Tm-exact {ok_rule}/{len(POM)}')

# --- D4: phase snap alone (no drift correction) ---
print()
print('D4 phase snap alone (a):')
ok = 0
for r in POM:
    w = r['v_ex'] - r['dys'][0]
    fl, _ = floor_ph(r['v_ex'])
    pred = fl + rule_pred(r, r['v_ex']) * GRID
    if abs(pred - w) <= 0.005:
        ok += 1
print(f'   floor_phased(v) + rule -> Tm-exact {ok}/{len(POM)}')
ok0 = sum(1 for r in POM if abs(floor_ph(r['v_ex'])[0] - (r['v_ex'] - r['dys'][0])) <= 0.005)
print(f'   floor_phased(v) alone (no rule) -> Tm-exact {ok0}/{len(POM)}')

# --- which pitch classes dominate the drift? ---
print()
print('pitch classes on POM (first-line pitch):',
      dict(sorted(Counter(round(r['pitch_ex'], 3) for r in POM).items())))
print('q(pitch)-pitch per class:',
      {round(p, 3): round(q(p) - p, 4) for p in sorted(set(round(r['pitch_ex'], 3) for r in POM))})
