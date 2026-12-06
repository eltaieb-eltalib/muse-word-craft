#!/usr/bin/env python3
"""Round 48 step 2a (final refinements):
  1. at_top-boosted DROP edge: DROP iff bands&allow & vmph<T & (vm02<T | (at_top & vm02<0.08)).
  2. (T,T) false-drop floors vs (F,T) true drops: detail.
  3. Ceiling candidates: cross-tab dec by pstyle / keepNext / numbering /
     is_heading / jc — can a docx feature remove the false ceilings?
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


def r61_step(r):
    if 'shift' in r:
        return round((r['shift'] + r['vmod02']) / 0.12)
    return -1 if r['drop_fires'] else 0


def rule_base(r):
    vm02, vmph = vmod02(r), r['vmod_ex']
    if bands(r) and r['allow_drop'] and vm02 < T and vmph < T:
        return -1
    if not bands(r) and (vm02 > T or vmph > T):
        return 1
    return 0


def rule_attop(r):
    vm02, vmph = vmod02(r), r['vmod_ex']
    if bands(r) and r['allow_drop'] and vmph < T and (vm02 < T or (r.get('at_top') and vm02 < 0.08)):
        return -1
    if not bands(r) and (vm02 > T or vmph > T):
        return 1
    return 0


for name, EX in [('SM', SM), ('doc2', D2)]:
    b = sum(1 for r in EX if rule_base(r) == r['dec'])
    a = sum(1 for r in EX if rule_attop(r) == r['dec'])
    rb = sum(1 for r in EX if r61_step(r) == r['dec'] and rule_base(r) != r['dec'])
    ra = sum(1 for r in EX if r61_step(r) == r['dec'] and rule_attop(r) != r['dec'])
    print(f'{name}: base {b}/{len(EX)} regr {rb}; at_top-boost {a}/{len(EX)} regr {ra}')
    # (T,T) floors detail
    print('  (T,T) floors (base false drops):')
    for r in EX:
        if bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T and r['dec'] == 0:
            print(f'    p{r["page"]} blk{r["block"]} vm02={vmod02(r):.3f} vmph={r["vmod_ex"]:.3f} '
                  f'phi={r["phi_ex"]:.2f} at_top={r.get("at_top")} la={r.get("lines_above")} '
                  f'bold={r.get("bold_ex")} pitch={r["pitch_ex"]:.3f} text={r.get("text","")[:26]!r}')
    print('  (F,T) drops (base missed drops):')
    for r in EX:
        if bands(r) and r['allow_drop'] and vmod02(r) >= T and r['vmod_ex'] < T and r['dec'] == -1:
            print(f'    p{r["page"]} blk{r["block"]} vm02={vmod02(r):.3f} vmph={r["vmod_ex"]:.3f} '
                  f'phi={r["phi_ex"]:.2f} at_top={r.get("at_top")} la={r.get("lines_above")} '
                  f'bold={r.get("bold_ex")} pitch={r["pitch_ex"]:.3f} text={r.get("text","")[:26]!r}')
    print()

print('=== ceiling candidates: dec by docx feature ===')
for name, EX in [('SM', SM), ('doc2', D2)]:
    cand = [r for r in EX if not bands(r) and (vmod02(r) > T or r['vmod_ex'] > T)]
    print(f'--- {name}: {len(cand)} candidates; dec={dict(sorted(Counter(r["dec"] for r in cand).items()))}')
    for feat in ('pstyle', 'keepNext', 'jc', 'is_heading'):
        if feat not in EX[0]:
            print(f'  {feat}: n/a')
            continue
        tab = Counter()
        for r in cand:
            tab[(str(r.get(feat)), r['dec'])] += 1
        print(f'  by {feat}:')
        for k in sorted(tab):
            print(f'    {feat}={k[0]:>18} dec={k[1]:+d}: {tab[k]}')
    # numbering? check keys
    print('  keys w/ num:', [k for k in EX[0].keys() if 'num' in k.lower() or 'list' in k.lower() or 'ilvl' in k.lower()])
