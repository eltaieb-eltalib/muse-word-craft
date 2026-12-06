#!/usr/bin/env python3
"""Round 48 step 2a (final form): 2D quadrant analysis of the (both/either)
first-line rule + page-top subset + false-ceiling profile.
  DROP quadrant: (vm02<T, vmph<T) -> (-1,-1) etc.
  CEIL quadrant: (vm02>T, vmph>T) -> (+1,+1) etc.
"""
import json
from collections import Counter

SM = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))
T = 0.066


def bands(r):
    return (r['pitch_mod64'] > 0.06 and 0.01 < r['asc_mod64'] < 0.08
            and 0.05 < r['desc_mod64'] < 0.10)


def vmod02(r):
    return (r['v_ex'] - 0.02) % 0.12


pool = [('SM', SM), ('doc2', D2)]
print('=== DROP quadrants (bands & allow_drop first lines) ===')
print('quadrant = (vm02<T, vmph<T); dec dist per quadrant')
for name, EX in pool:
    sub = [r for r in EX if bands(r) and r['allow_drop']]
    q = Counter()
    for r in sub:
        q[((vmod02(r) < T), (r['vmod_ex'] < T), r['dec'])] += 1
    print(f'  {name} n={len(sub)}')
    for k in sorted(q):
        print(f'    vm02<T={k[0]!s:5} vmph<T={k[1]!s:5} dec={k[2]:+d}: {q[k]}')
print()
print('=== CEIL quadrants (non-bands first lines) ===')
for name, EX in pool:
    sub = [r for r in EX if not bands(r)]
    q = Counter()
    for r in sub:
        q[((vmod02(r) > T), (r['vmod_ex'] > T), r['dec'])] += 1
    print(f'  {name} n={len(sub)}')
    for k in sorted(q):
        print(f'    vm02>T={k[0]!s:5} vmph>T={k[1]!s:5} dec={k[2]:+d}: {q[k]}')
print()
print('=== page-top (at_top) first lines: dec by bands/vm ===')
for name, EX in pool:
    sub = [r for r in EX if r.get('at_top')]
    print(f'  {name} at_top n={len(sub)} dec={dict(sorted(Counter(r["dec"] for r in sub).items()))}')
    # bands & allow_drop at_top: dec vs max(vm02,vmph)
    b = [r for r in sub if bands(r) and r['allow_drop']]
    print(f'    bands&allow at_top n={len(b)}: dec vs maxvmod:')
    for r in sorted(b, key=lambda r: max(vmod02(r), r['vmod_ex'])):
        print(f'      maxvm={max(vmod02(r), r["vmod_ex"]):.3f} dec={r["dec"]:+d} '
              f'pitch={r["pitch_ex"]:.3f} bold={r.get("bold_ex")} text={r.get("text","")[:24]!r}')
print()
print('=== false ceilings under (both/either) T=0.066: profile ===')
for name, EX in pool:
    fc = [r for r in EX if not bands(r) and (vmod02(r) > T or r['vmod_ex'] > T) and r['dec'] == 0]
    print(f'  {name}: {len(fc)} false ceilings; centered={sum(1 for r in fc if r.get("centered"))} '
          f'bold={sum(1 for r in fc if r.get("bold_ex"))} at_top={sum(1 for r in fc if r.get("at_top"))} '
          f'jc={Counter(r.get("jc") for r in fc)} size={Counter(r.get("size_ex") for r in fc)}')
    for r in fc:
        print(f'    p{r["page"]} blk{r["block"]} vm02={vmod02(r):.3f} vmph={r["vmod_ex"]:.3f} '
              f'phi={r["phi_ex"]:.2f} bold={r.get("bold_ex")} size={r.get("size_ex")} '
              f'jc={r.get("jc")} centered={r.get("centered")} at_top={r.get("at_top")} '
              f'la={r.get("lines_above")} text={r.get("text","")[:30]!r}')
print()
print('=== true ceilings under (both/either): same profile (for contrast) ===')
for name, EX in pool:
    tc = [r for r in EX if not bands(r) and (vmod02(r) > T or r['vmod_ex'] > T) and r['dec'] == 1]
    print(f'  {name}: {len(tc)} true ceilings; centered={sum(1 for r in tc if r.get("centered"))} '
          f'bold={sum(1 for r in tc if r.get("bold_ex"))} at_top={sum(1 for r in tc if r.get("at_top"))} '
          f'jc={Counter(r.get("jc") for r in tc)} size={Counter(r.get("size_ex") for r in tc)}')
