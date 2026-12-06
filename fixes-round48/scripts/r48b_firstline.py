#!/usr/bin/env python3
"""Round 48 step 2a (corrected): probe34-A unified first-baseline rule vs
SM / doc2 FIRST lines, using the fields the ENGINE's gate actually sees.

Corrections to r48a (which was invalid):
  * In features/lines files `dec` is WORD's first-line step (rel. phased
    floor), NOT r61's prediction; for k=0, n==dec by construction.
  * r61's predicted step comes from the anchor dump: shift is computed on
    the FIXED 0.02-phase grid (GRID_PHASE=0.02), so r61_step =
    round((shift + vmod02)/0.12). Tm-exactness (|dy0|<=0.005) additionally
    requires phi==0.02 (engine has no phase jumps); step-correctness is the
    rule metric, Tm-exactness is reported alongside.
  * probe34-A vmod IS vmod02 there (v~106-112 < 251, phi=0.02), so the
    0.066 edge is on vmod02.

Rule variants (T = edge, scan 0.06..0.07):
  U-all : bands&allow_drop -> -1 iff vmod02<T else 0;
          non-bands -> +1 iff vmod02>T else 0
  U-bold: same DROP side; non-bands&bold -> +1 iff vmod02>T; non-bands&!bold -> 0
  U-drop: DROP side only; non-bands -> 0
"""
import json
from collections import Counter

SM = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))


def bands(r):
    return (r['pitch_mod64'] > 0.06 and 0.01 < r['asc_mod64'] < 0.08
            and 0.05 < r['desc_mod64'] < 0.10)


def r61_step(r):
    return round((r['shift'] + r['vmod02']) / 0.12)


for name, EX in [('SM', SM), ('doc2', D2)]:
    print(f'=== {name}: {len(EX)} first lines ===')
    print(f'  fields: vmod02={("vmod02" in EX[0])} shift={("shift" in EX[0])} '
          f'dy0={("dy0" in EX[0])} allow_drop={("allow_drop" in EX[0])}')
    r61 = sum(1 for r in EX if r61_step(r) == r['dec'])
    tm = sum(1 for r in EX if abs(r['dy0']) <= 0.005)
    phi02 = sum(1 for r in EX if abs(r['phi'] - 0.02) < 1e-9)
    print(f'  r61 step-correct: {r61}/{len(EX)}; Tm-exact |dy0|<=0.005: {tm}/{len(EX)}; '
          f'phi==0.02: {phi02}/{len(EX)}')
    print(f'  Word dec dist: {dict(sorted(Counter(r["dec"] for r in EX).items()))}')
    print(f'  r61 step dist: {dict(sorted(Counter(r61_step(r) for r in EX).items()))}')
    for T in (0.06, 0.065, 0.066, 0.067, 0.07):
        def u_all(r):
            if bands(r) and r['allow_drop']:
                return -1 if r['vmod02'] < T else 0
            if not bands(r):
                return 1 if r['vmod02'] > T else 0
            return 0
        def u_bold(r):
            if bands(r) and r['allow_drop']:
                return -1 if r['vmod02'] < T else 0
            if not bands(r) and r.get('bold_ex'):
                return 1 if r['vmod02'] > T else 0
            return 0
        def u_drop(r):
            if bands(r) and r['allow_drop']:
                return -1 if r['vmod02'] < T else 0
            return 0
        ca = sum(1 for r in EX if u_all(r) == r['dec'])
        cb = sum(1 for r in EX if u_bold(r) == r['dec'])
        cd = sum(1 for r in EX if u_drop(r) == r['dec'])
        print(f'  T={T:.3f}: U-all {ca}/{len(EX)}  U-bold {cb}/{len(EX)}  U-drop {cd}/{len(EX)}')
    # residual analysis at T=0.066, U-all
    T = 0.066
    def u_all(r):
        if bands(r) and r['allow_drop']:
            return -1 if r['vmod02'] < T else 0
        if not bands(r):
            return 1 if r['vmod02'] > T else 0
        return 0
    errs = [r for r in EX if u_all(r) != r['dec']]
    print(f'  U-all T=0.066 errors: {len(errs)}; (pred,dec): '
          f'{dict(sorted(Counter((u_all(r), r["dec"]) for r in errs).items()))}')
    print(f'    errors by bold: {Counter(r.get("bold_ex") for r in errs)}; '
          f'by allow_drop: {Counter(r["allow_drop"] for r in errs)}')
    # the low-vmod +1s among non-bands: what are they?
    lowceil = [r for r in EX if not bands(r) and r['vmod02'] <= T and r['dec'] == 1]
    print(f'  non-bands vmod02<={T} with dec=+1: {len(lowceil)}; '
          f'bold: {sum(1 for r in lowceil if r.get("bold_ex"))}/{len(lowceil)}; '
          f'vmod02 range: {min((r["vmod02"] for r in lowceil), default=None)}..'
          f'{max((r["vmod02"] for r in lowceil), default=None)}')
    hiband0 = [r for r in EX if bands(r) and r['vmod02'] > T and r['dec'] == 0]
    print(f'  bands vmod02>{T} dec=0: {len(hiband0)} (U-all correct on these)')
    loband0 = [r for r in EX if bands(r) and r['allow_drop'] and r['vmod02'] < T and r['dec'] == 0]
    print(f'  bands&allow_drop vmod02<{T} dec=0 (U-all false drops): {len(loband0)}; '
          f'vmod02: {[round(r["vmod02"],3) for r in loband0[:20]]}')
    loband1 = [r for r in EX if bands(r) and r['allow_drop'] and r['vmod02'] < T and r['dec'] == -1]
    print(f'  bands&allow_drop vmod02<{T} dec=-1 (U-all true drops): {len(loband1)}')
    # false-drop discriminator: centered? size? pitch?
    if loband0:
        print(f'    false-drop centered: {sum(1 for r in loband0 if r.get("centered"))}/{len(loband0)}; '
              f'true-drop centered: {sum(1 for r in loband1 if r.get("centered"))}/{len(loband1)}')
        print(f'    false-drop pitch set: {sorted(set(round(r["pitch"],3) for r in loband0))}')
        print(f'    true-drop pitch set: {sorted(set(round(r["pitch"],3) for r in loband1))}')
    print()
