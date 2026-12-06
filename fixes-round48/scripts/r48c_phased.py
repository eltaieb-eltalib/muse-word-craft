#!/usr/bin/env python3
"""Round 48 step 2a (continued): phased-vmod vs vmod02 for the DROP/ceiling
gates, on SM + doc2 first lines (exact _ex/_64 fields).

Hypothesis H-phase: Word's DROP/ceiling decisions see the PHASED vmod
(grid_phase jumps (83.5,167.5)), while the engine's gate sees vmod02
(fixed 0.02 phase). The 27 SM false drops (vmod02<0.066, Word floors)
may have phased vmod > 0.066; the 31 low-vmod02 ceilings may have
phased vmod > 0.066.

r61 baseline: SM from shift+vmod02 (exact); doc2 from drop_fires
(engine DROP flag) -> step -1 iff drop_fires else 0.
vmod02 for doc2 computed from v_ex: (v_ex-0.02) mod 0.12.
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


def r61_step_sm(r):
    return round((r['shift'] + r['vmod02']) / 0.12)


def r61_step_d2(r):
    return -1 if r['drop_fires'] else 0


# sanity: SM drop_fires == r61_step -1 ?
print('SM sanity drop_fires==r61drop:',
      sum(1 for r in SM if r['drop_fires'] == (r61_step_sm(r) == -1)), '/', len(SM))
print('SM sanity vmod02 field == computed:',
      sum(1 for r in SM if abs(r['vmod02'] - vmod02(r)) < 1e-6), '/', len(SM))

for name, EX, r61f in [('SM', SM, r61_step_sm), ('doc2', D2, r61_step_d2)]:
    print(f'=== {name}: {len(EX)} first lines ===')
    r61 = sum(1 for r in EX if r61f(r) == r['dec'])
    print(f'  r61 step-correct: {r61}/{len(EX)}')
    for T in (0.06, 0.065, 0.066, 0.067, 0.07):
        def mk(vmkey):
            def u(r):
                vm = r[vmkey] if vmkey in r else vmod02(r)
                if bands(r) and r['allow_drop']:
                    return -1 if vm < T else 0
                if not bands(r):
                    return 1 if vm > T else 0
                return 0
            return u
        u02 = mk('vmod02')
        uph = mk('vmod_ex')
        c02 = sum(1 for r in EX if u02(r) == r['dec'])
        cph = sum(1 for r in EX if uph(r) == r['dec'])
        print(f'  T={T:.3f}: U-all[vmod02] {c02}/{len(EX)}  U-all[phased] {cph}/{len(EX)}')
    # phased-vmod residual detail at T=0.066
    T = 0.066
    def uph(r):
        vm = r['vmod_ex']
        if bands(r) and r['allow_drop']:
            return -1 if vm < T else 0
        if not bands(r):
            return 1 if vm > T else 0
        return 0
    errs = [r for r in EX if uph(r) != r['dec']]
    print(f'  U-all[phased] T=0.066 errors: {len(errs)}; (pred,dec): '
          f'{dict(sorted(Counter((uph(r), r["dec"]) for r in errs).items()))}')
    fd = [r for r in EX if bands(r) and r['allow_drop'] and r['vmod_ex'] < T and r['dec'] == 0]
    td = [r for r in EX if bands(r) and r['allow_drop'] and r['vmod_ex'] < T and r['dec'] == -1]
    print(f'    phased false drops: {len(fd)}; true drops: {len(td)}')
    if fd:
        print(f'    false-drop vmod02: {[round(vmod02(r),3) for r in fd]}')
        print(f'    false-drop phi: {Counter(round(r["phi_ex"],2) for r in fd)}; '
              f'true-drop phi: {Counter(round(r["phi_ex"],2) for r in td)}')
        print(f'    false-drop la: {Counter(r.get("lines_above") for r in fd)}; '
              f'true-drop la: {Counter(r.get("lines_above") for r in td)}')
        print(f'    false-drop bold: {Counter(r.get("bold_ex") for r in fd)}; '
              f'true-drop bold: {Counter(r.get("bold_ex") for r in td)}')
        print(f'    false-drop size: {Counter(r.get("size_ex") for r in fd)}; '
              f'true-drop size: {Counter(r.get("size_ex") for r in td)}')
        print(f'    false-drop at_top: {Counter(r.get("at_top") for r in fd)}; '
              f'true-drop at_top: {Counter(r.get("at_top") for r in td)}')
    mc = [r for r in EX if uph(r) == 0 and r['dec'] == 1]
    print(f'    missed ceilings (pred 0, dec +1): {len(mc)}; bold: '
          f'{sum(1 for r in mc if r.get("bold_ex"))}/{len(mc)}; '
          f'vmod02 range: {min((vmod02(r) for r in mc), default=None):.3f}..'
          f'{max((vmod02(r) for r in mc), default=None):.3f}' if mc else '    missed ceilings: 0')
    print(f'      phased vmod of missed ceilings: {[round(r["vmod_ex"],3) for r in mc]}')
    fc = [r for r in EX if uph(r) == 1 and r['dec'] == 0]
    print(f'    false ceilings (pred +1, dec 0): {len(fc)}; '
          f'bold: {sum(1 for r in fc if r.get("bold_ex"))}/{len(fc)}; '
          f'texts: {[r.get("text","")[:28] for r in fc]}')
    md = [r for r in EX if uph(r) == 0 and r['dec'] == -1]
    print(f'    missed drops (pred 0, dec -1): {len(md)}; allow_drop False: '
          f'{sum(1 for r in md if not r["allow_drop"])}/{len(md)}; '
          f'bands: {sum(1 for r in md if bands(r))}/{len(md)}; '
          f'vmod_ex: {[round(r["vmod_ex"],3) for r in md]}; '
          f'vmod02: {[round(vmod02(r),3) for r in md]}')
    print()
