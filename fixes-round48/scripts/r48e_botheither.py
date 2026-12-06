#!/usr/bin/env python3
"""Round 48 step 2a (continued): (both/either) refinement.
  DROP iff bands & allow_drop & vmod02<T & phased<T
  CEIL iff non-bands & (vmod02>T | phased>T)
Questions:
  1. T-scan (joint + independent T_drop/T_ceil) on SM+doc2 first lines.
  2. Regressions vs r61 (r61 right, rule wrong) — the ship metric.
  3. + bold-low ceiling (R1-style) on top of (both/either).
  4. Per-pitch-class DROP edge table (bands&allow_drop): max drop vmod vs
     min floor vmod, per pitch, using both vmod02 and phased.
  5. la==0 / at_top subset: DROP behaviour (blk166/205/110 drop at 0.073).
  6. Non-bands droppers: 26.523 (pm 0.003) and bold 39.902 captions.
"""
import json
from collections import Counter, defaultdict

SM = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))


def bands(r):
    return (r['pitch_mod64'] > 0.06 and 0.01 < r['asc_mod64'] < 0.08
            and 0.05 < r['desc_mod64'] < 0.10)


def vmod02(r):
    return (r['v_ex'] - 0.02) % 0.12


def r61_step(r):
    if 'shift' in r:
        return round((r['shift'] + r['vmod02']) / 0.12)
    return -1 if r['drop_fires'] else 0


def rule(r, Td, Tc, bold_low=None):
    vm02, vmph = vmod02(r), r['vmod_ex']
    if bands(r) and r['allow_drop'] and vm02 < Td and vmph < Td:
        return -1
    if not bands(r):
        if vm02 > Tc or vmph > Tc:
            return 1
        if bold_low is not None and r.get('bold_ex') and vmph > bold_low:
            return 1
    return 0


for name, EX in [('SM', SM), ('doc2', D2)]:
    print(f'=== {name} ({len(EX)}) ===')
    r61ok = sum(1 for r in EX if r61_step(r) == r['dec'])
    print(f'  r61 step-correct: {r61ok}')
    for T in (0.06, 0.065, 0.066, 0.067, 0.07, 0.075, 0.08):
        ok = sum(1 for r in EX if rule(r, T, T) == r['dec'])
        regr = sum(1 for r in EX if r61_step(r) == r['dec'] and rule(r, T, T) != r['dec'])
        fix = sum(1 for r in EX if r61_step(r) != r['dec'] and rule(r, T, T) == r['dec'])
        print(f'  T={T:.3f}: correct {ok}/{len(EX)}  regressions vs r61: {regr}  fixes: {fix}')
    print('  independent T_drop/T_ceil scan (best 6):')
    res = []
    for Td in (0.06, 0.066, 0.07, 0.075, 0.08):
        for Tc in (0.06, 0.066, 0.07, 0.075, 0.08):
            ok = sum(1 for r in EX if rule(r, Td, Tc) == r['dec'])
            regr = sum(1 for r in EX if r61_step(r) == r['dec'] and rule(r, Td, Tc) != r['dec'])
            res.append((ok, -regr, Td, Tc))
    for ok, nregr, Td, Tc in sorted(res, reverse=True)[:6]:
        print(f'    Td={Td:.3f} Tc={Tc:.3f}: correct {ok} regressions {-nregr}')
    print('  + bold-low ceiling (phased>0.0325) on (both/either) T=0.066:')
    ok = sum(1 for r in EX if rule(r, 0.066, 0.066, bold_low=0.0325) == r['dec'])
    regr = sum(1 for r in EX if r61_step(r) == r['dec'] and rule(r, 0.066, 0.066, bold_low=0.0325) != r['dec'])
    print(f'    correct {ok}/{len(EX)} regressions {regr}')
    # error breakdown at T=0.066
    errs = [r for r in EX if rule(r, 0.066, 0.066) != r['dec']]
    print(f'  (both/either) T=0.066 errors: {len(errs)}; (pred,dec): '
          f'{dict(sorted(Counter((rule(r, 0.066, 0.066), r["dec"]) for r in errs).items()))}')
    print()

# --- per-pitch DROP edge table (bands & allow_drop, SM+doc2 pooled) ---
print('=== per-pitch DROP edge (bands & allow_drop first lines, SM+doc2) ===')
pool = SM + D2
by_pitch = defaultdict(list)
for r in pool:
    if bands(r) and r['allow_drop']:
        by_pitch[round(r['pitch_ex'], 3)].append(r)
for p in sorted(by_pitch):
    rs = by_pitch[p]
    dr = [r for r in rs if r['dec'] == -1]
    fl = [r for r in rs if r['dec'] == 0]
    ce = [r for r in rs if r['dec'] >= 1]
    def rng(sub, key):
        return f'{min((key(r) for r in sub), default=float("nan")):.3f}..{max((key(r) for r in sub), default=float("nan")):.3f}' if sub else '-'
    print(f'  pitch {p:7.3f} n={len(rs):3d} drop={len(dr):3d} floor={len(fl):3d} ceil={len(ce):3d} | '
          f'drop vm02 {rng(dr, vmod02)} vmph {rng(dr, lambda r: r["vmod_ex"])} | '
          f'floor vm02 {rng(fl, vmod02)} vmph {rng(fl, lambda r: r["vmod_ex"])}')

# --- la==0 / at_top subset ---
print()
print('=== la==0 first lines (SM+doc2): dec dist by bands ===')
for name, EX in [('SM', SM), ('doc2', D2)]:
    sub = [r for r in EX if r.get('lines_above') == 0]
    print(f'  {name}: la==0 n={len(sub)} dec={dict(sorted(Counter(r["dec"] for r in sub).items()))} '
          f'at_top={sum(1 for r in sub if r.get("at_top"))}')
    for r in sub:
        if r['dec'] == -1 and not (bands(r) and r['allow_drop'] and vmod02(r) < 0.066 and r['vmod_ex'] < 0.066):
            print(f'    DROP not caught by (both/either): p{r["page"]} blk{r["block"]} '
                  f'pitch={r["pitch_ex"]:.3f} bands={bands(r)} allow={r["allow_drop"]} '
                  f'vm02={vmod02(r):.3f} vmph={r["vmod_ex"]:.3f} bold={r.get("bold_ex")} '
                  f'text={r.get("text","")[:30]!r}')

# --- non-bands droppers pooled ---
print()
print('=== non-bands first lines with dec==-1 (SM+doc2) ===')
nb = [r for r in pool if not bands(r) and r['dec'] == -1]
print(f'  n={len(nb)}; pitch dist: {Counter(round(r["pitch_ex"],3) for r in nb)}')
print(f'  bold: {Counter(r.get("bold_ex") for r in nb)}; la==0: {sum(1 for r in nb if r.get("lines_above")==0)}')
for r in nb:
    print(f'    pitch={r["pitch_ex"]:.3f} pm={r["pitch_mod64"]:.3f} am={r["asc_mod64"]:.3f} '
          f'dm={r["desc_mod64"]:.3f} bold={r.get("bold_ex")} vm02={vmod02(r):.3f} '
          f'vmph={r["vmod_ex"]:.3f} phi={r["phi_ex"]:.2f} la={r.get("lines_above")} '
          f'text={r.get("text","")[:36]!r}')
