#!/usr/bin/env python3
"""Round 43 part D — fit the per-line decision rule.

Data: lines43.json (1089 lines: vmod_k, phi_k, pitch/asc/desc mods, bold,
k, n_k = Word offset from phase floor in units of 0.12, chunk dec, ...).

Tests:
  D1. DROP per line = bands AND vmod<t AND NOT(phi>0.05 AND vmod>0.02)
      (the first-line rule with G2 phi-gate), scanned over t, on all /
      non-first / first lines.
  D2. Sequential-ideal model: ideal_k = Word_{k-1} + pitch; vmod'_k from it;
      does the first-line rule on vmod'_k predict the STEP n_k - n_{k-1}?
  D3. CEILING per line: R1-analog, G5-analog, high-vmod (vmod>0.10?) scans.
  D4. n_k vs n_{k-1} transition table (carry?).
  D5. Group-B first lines with phi (true vs false).
  D6. Eyeball n_k sequences of long 39.785 paragraphs with vmod/phi.
  D7. Projected per-line accuracy of the best rule + Tm-exact gain vs the
      per-chunk model.
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r43-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r43-scratch/features43.json'))
BY = {r['block']: r for r in EX}
GRID64 = 0.11999999731779099

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)

def drop_rule(L, t=0.06, phi_gate=True):
    if not bands(L): return False
    if not (L['vmod'] < t): return False
    if phi_gate and L['phi'] > 0.05 and L['vmod'] > 0.02: return False
    return True

def report_drop(ls, label, t=0.06, phi_gate=True):
    tp = sum(1 for L in ls if drop_rule(L, t, phi_gate) and L['n'] == -1)
    fn = sum(1 for L in ls if not drop_rule(L, t, phi_gate) and L['n'] == -1)
    fp = sum(1 for L in ls if drop_rule(L, t, phi_gate) and L['n'] != -1)
    tn = sum(1 for L in ls if not drop_rule(L, t, phi_gate) and L['n'] != -1)
    print(f'  {label}: TP={tp} FN={fn} FP={fp} TN={tn} err={fn+fp} (n={len(ls)})')
    return fn + fp

print('=== D1. DROP rule per line (bands + vmod<t + G2 phi-gate) ===')
ALL = LINES
NF = [L for L in LINES if L['k'] > 0]
F0 = [L for L in LINES if L['k'] == 0]
for t in (0.0325, 0.04, 0.05, 0.06, 0.08, 0.10):
    print(f'--- t={t} (phi-gate ON) ---')
    report_drop(ALL, 'all lines   ')
    report_drop(NF, 'non-first   ')
    report_drop(F0, 'first lines ')
print('--- t=0.06, phi-gate OFF ---')
for ls, lab in ((ALL, 'all'), (NF, 'non-first'), (F0, 'first')):
    tp = sum(1 for L in ls if drop_rule(L, 0.06, False) and L['n'] == -1)
    fn = sum(1 for L in ls if not drop_rule(L, 0.06, False) and L['n'] == -1)
    fp = sum(1 for L in ls if drop_rule(L, 0.06, False) and L['n'] != -1)
    tn = sum(1 for L in ls if not drop_rule(L, 0.06, False) and L['n'] != -1)
    print(f'  {lab}: TP={tp} FN={fn} FP={fp} TN={tn} err={fn+fp}')

print('\n=== D1b. DROP errors at t=0.06 + phi-gate: who are the FPs/FNs? (non-first) ===')
fp = [L for L in NF if drop_rule(L) and L['n'] != -1]
fn = [L for L in NF if not drop_rule(L) and L['n'] == -1]
print(f'FPs (rule says drop, Word does not): n={len(fp)}; by pitch: {Counter(round(L["pitch"],3) for L in fp)}; by phi: {Counter(L["phi"] for L in fp)}; by n: {Counter(L["n"] for L in fp)}')
print(f'FNs (rule says no drop, Word drops): n={len(fn)}; by pitch: {Counter(round(L["pitch"],3) for L in fn)}; by phi: {Counter(L["phi"] for L in fn)}')
print('FN vmods:', sorted(round(L['vmod'], 4) for L in fn))
print('FP vmods:', sorted(round(L['vmod'], 4) for L in fp)[:40])

print('\n=== D2. Sequential-ideal model ===')
# sequential ideal for line k>=1: Word_{k-1} + pitch; vmod' from it.
# Word_{k-1} = floor_{k-1} + n_{k-1}*0.12; ideal_k - floor_k = ?
# vmod'_k = (ideal_k - phi_k) mod 0.12. Compute via offsets:
#   ideal_k = floor_{k-1} + n_{k-1}*0.12 + pitch
#   floor_k - floor_{k-1} = pitch - (vmod_k - vmod_{k-1})  [no phi jump]
#     with phi jump dj: floor_k - floor_{k-1} = pitch - (vmod_k - vmod_{k-1}) - dj... 
#   simpler: ideal_k - floor_k = n_{k-1}*0.12 + pitch - (floor_k - floor_{k-1})
#   and floor_k - floor_{k-1} = (v_k - vmod_k) - (v_{k-1} - vmod_{k-1})
#                            = pitch - vmod_k + vmod_{k-1}
#   so ideal_k - floor_k = n_{k-1}*0.12 + vmod_k - vmod_{k-1}
#   vmod'_k = (ideal_k - phi_k) mod 0.12 = (ideal_k - floor_k) mod 0.12
#           = (n_{k-1}*0.12 + vmod_k - vmod_{k-1}) mod 0.12
#           = (vmod_k - vmod_{k-1}) mod 0.12
by_chunk = defaultdict(list)
for L in LINES:
    by_chunk[(L['page'], L['block'])].append(L)
for ls in by_chunk.values():
    ls.sort(key=lambda x: x['k'])
    for i, L in enumerate(ls):
        if i == 0:
            L['n_prev'] = None; L['vmod_seq'] = L['vmod']; L['step'] = None
        else:
            L['n_prev'] = ls[i-1]['n']
            L['vmod_seq'] = (L['vmod'] - ls[i-1]['vmod']) % 0.12
            L['step'] = L['n'] - ls[i-1]['n']
print('step (n_k - n_{k-1}) distribution:', Counter(L['step'] for L in LINES if L['step'] is not None))
print('vmod_seq vs step (non-first, in bands):')
inb = [L for L in LINES if L['k'] > 0 and bands(L)]
for s in (-1, 0, 1):
    vs = sorted(round(L['vmod_seq'], 4) for L in inb if L['step'] == s)
    print(f'  step={s:+d}: n={len(vs)} vmod_seq min {vs[0] if vs else None} max {vs[-1] if vs else None}')
    print(f'     values: {vs[:30]}')
print('step vs vmod_seq threshold: drop-step iff vmod_seq < t?')
for t in (0.03, 0.06, 0.09):
    tp = sum(1 for L in inb if L['vmod_seq'] < t and L['step'] == -1)
    fn = sum(1 for L in inb if L['vmod_seq'] >= t and L['step'] == -1)
    fp = sum(1 for L in inb if L['vmod_seq'] < t and L['step'] != -1)
    print(f'  t={t}: TP={tp} FN={fn} FP={fp} err={fn+fp}')

print('\n=== D3. CEILING per line ===')
# candidates on all lines: R1-analog (bold & vmod>0.0325 & phi>0.035),
# G5-analog (not bold & pitch_mod<0.023 & vmod>=0.05), high-vmod (vmod>0.10)
def r1_analog(L):
    return L['bold'] and L['vmod'] > 0.0325 and L['phi'] > 0.035
def g5_analog(L):
    return (not L['bold']) and L['pitch_mod'] < 0.023 and L['vmod'] >= 0.05
def hi_vmod(L):
    return L['vmod'] > 0.10
for name, fn_ in [('R1-analog', r1_analog), ('G5-analog', g5_analog), ('vmod>0.10', hi_vmod),
                  ('R1|G5', lambda L: r1_analog(L) or g5_analog(L)),
                  ('R1|G5|hi', lambda L: r1_analog(L) or g5_analog(L) or hi_vmod(L))]:
    for ls, lab in ((ALL, 'all'), (NF, 'non-first'), (F0, 'first')):
        tp = sum(1 for L in ls if fn_(L) and L['n'] == 1)
        fnn = sum(1 for L in ls if not fn_(L) and L['n'] == 1)
        fp = sum(1 for L in ls if fn_(L) and L['n'] != 1)
        tn = sum(1 for L in ls if not fn_(L) and L['n'] != 1)
        print(f'  {name:10s} {lab:10s}: TP={tp:2d} FN={fnn:2d} FP={fp:2d} TN={tn:3d} err={fnn+fp}')
    print()
print('ceiling lines (n=+1) NOT caught by R1|G5|hi (all lines):')
for L in ALL:
    if L['n'] == 1 and not (r1_analog(L) or g5_analog(L) or hi_vmod(L)):
        print(f'   blk{L["block"]} p{L["page"]} k={L["k"]} dec={L["dec"]:+d} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} bold={L["bold"]} pitch={L["pitch"]:.3f} pitch_mod={L["pitch_mod"]:.3f}')
print('R1|G5|hi false positives (first lines):')
for L in F0:
    if (r1_analog(L) or g5_analog(L) or hi_vmod(L)) and L['n'] != 1:
        print(f'   blk{L["block"]} p{L["page"]} dec={L["dec"]:+d} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} bold={L["bold"]} pitch={L["pitch"]:.3f} n={L["n"]}')

print('\n=== D4. n_k vs n_{k-1} transition table (non-first lines) ===')
trans = Counter((L['n_prev'], L['n']) for L in LINES if L['n_prev'] is not None)
for prev in sorted(set(p for p, _ in trans)):
    row = {n: trans.get((prev, n), 0) for n in (-2, -1, 0, 1, 2)}
    print(f'  prev n={prev:+d}: -> {row}')

print('\n=== D5. Group-B first lines with phi ===')
GB = [L for L in F0 if abs(L['pitch'] - 20.970) < 0.01 and bands(L) and L['vmod'] < 0.06]
print(f'Group-B first-line firers: {len(GB)}')
for L in sorted(GB, key=lambda x: (x['n'], x['vmod'])):
    print(f'  blk{L["block"]} p{L["page"]} n={L["n"]:+d} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} '
          f'la={L["lines_above"]} tab={L["table_above"]}')

print('\n=== D6. n_k sequences of long 39.785 paragraphs ===')
for b in (117, 123, 110, 41, 92):
    ls = sorted([L for L in LINES if L['block'] == b], key=lambda x: x['k'])
    if not ls: continue
    print(f'blk{b} p{ls[0]["page"]} dec={ls[0]["dec"]:+d} pitch={ls[0]["pitch"]:.3f}:')
    print('   k : ' + ' '.join(f'{L["k"]:>6d}' for L in ls))
    print('   n : ' + ' '.join(f'{L["n"]:>+6d}' for L in ls))
    print('   vm: ' + ' '.join(f'{L["vmod"]:6.3f}' for L in ls))
    print('   ph: ' + ' '.join(f'{L["phi"]:6.2f}' for L in ls))
