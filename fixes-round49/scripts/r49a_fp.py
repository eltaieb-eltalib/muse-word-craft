#!/usr/bin/env python3
"""Round 49 step 1: refine the (both/either) ceiling FPs.
  - Decompose the 5 SM / 29 doc2 regressions of the (both/either) package
    into DROP-side vs ceiling-side.
  - For each FP cohort (SM dec=0, SM dec=+2, doc2 dec=0, doc2 dec=+2,
    doc2 dec=-1): which clause fired (vm02>T only / ph>T only / both),
    vmod02/phased ranges, pitch class, bold, la, phi, pstyle, jc,
    keepNext, centered, first_sz, lines_since_table.
  - Test candidate refinements; a refinement ships only if it removes the
    FPs with 0 TPs lost AND 0 new regressions on the other document.
"""
import json
from collections import Counter, defaultdict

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


def rule(r, Td=0.066, Tc=0.066):
    vm02, vmph = vmod02(r), r['vmod_ex']
    if bands(r) and r['allow_drop'] and vm02 < Td and vmph < Td:
        return -1
    if not bands(r):
        if vm02 > Tc or vmph > Tc:
            return 1
    return 0


def clause(r):
    """which ceiling clause fired: 'vm02', 'ph', 'both', or None"""
    vm02, vmph = vmod02(r), r['vmod_ex']
    a, b = vm02 > T, vmph > T
    if a and b:
        return 'both'
    if a:
        return 'vm02-only'
    if b:
        return 'ph-only'
    return None


for name, EX in [('SM', SM), ('doc2', D2)]:
    print(f'===== {name} ({len(EX)}) =====')
    # regression decomposition
    regr = [r for r in EX if r61_step(r) == r['dec'] and rule(r) != r['dec']]
    print(f'regressions vs r61: {len(regr)}')
    by_side = Counter()
    for r in regr:
        pred = rule(r)
        side = 'DROP-side' if pred == -1 else ('CEIL-side' if pred == 1 else 'other')
        by_side[(side, r['dec'], pred)] += 1
    print('  regression breakdown (side, dec, pred):', dict(sorted(by_side.items())))
    for r in regr:
        pred = rule(r)
        print(f'    REGR p{r["page"]} blk{r["block"]} dec={r["dec"]:+d} pred={pred:+d} '
              f'r61={r61_step(r):+d} vm02={vmod02(r):.3f} vmph={r["vmod_ex"]:.3f} '
              f'bands={bands(r)} allow={r["allow_drop"]} pitch={r["pitch_ex"]:.3f} '
              f'bold={r.get("bold_ex")} phi={r["phi_ex"]:.2f} la={r.get("lines_above")} '
              f'jc={r.get("jc")} pstyle={r.get("pstyle")} text={r.get("text","")[:24]!r}')
    print()

    # FP cohorts: ceiling branch predicted +1 but dec != +1
    fps = [r for r in EX if not bands(r) and rule(r) == 1 and r['dec'] != 1]
    tps = [r for r in EX if not bands(r) and rule(r) == 1 and r['dec'] == 1]
    print(f'ceiling FPs: {len(fps)} (dec dist {dict(sorted(Counter(r["dec"] for r in fps).items()))}); TPs: {len(tps)}')
    print('  clause fired — FP:', dict(Counter(clause(r) for r in fps)),
          ' TP:', dict(Counter(clause(r) for r in tps)))
    for dec in sorted(set(r['dec'] for r in fps)):
        cohort = [r for r in fps if r['dec'] == dec]
        print(f'  --- FP cohort dec={dec:+d} (n={len(cohort)}) ---')
        print(f'    clause: {dict(Counter(clause(r) for r in cohort))}')
        print(f'    vm02 range {min(vmod02(r) for r in cohort):.3f}..{max(vmod02(r) for r in cohort):.3f} '
              f'mean {sum(vmod02(r) for r in cohort)/len(cohort):.3f} | '
              f'TP vm02 {min(vmod02(r) for r in tps):.3f}..{max(vmod02(r) for r in tps):.3f} '
              f'mean {sum(vmod02(r) for r in tps)/len(tps):.3f}')
        print(f'    vmph range {min(r["vmod_ex"] for r in cohort):.3f}..{max(r["vmod_ex"] for r in cohort):.3f} '
              f'mean {sum(r["vmod_ex"] for r in cohort)/len(cohort):.3f} | '
              f'TP vmph {min(r["vmod_ex"] for r in tps):.3f}..{max(r["vmod_ex"] for r in tps):.3f} '
              f'mean {sum(r["vmod_ex"] for r in tps)/len(tps):.3f}')
        print(f'    pitch: {dict(sorted(Counter(round(r["pitch_ex"],3) for r in cohort).items()))}')
        print(f'    TP pitch: {dict(sorted(Counter(round(r["pitch_ex"],3) for r in tps).items()))}')
        print(f'    bold: {dict(Counter(r.get("bold_ex") for r in cohort))} | TP bold: {dict(Counter(r.get("bold_ex") for r in tps))}')
        print(f'    phi: {dict(sorted(Counter(r["phi_ex"] for r in cohort).items()))} | TP phi: {dict(sorted(Counter(r["phi_ex"] for r in tps).items()))}')
        print(f'    la: {dict(sorted(Counter(r.get("lines_above") for r in cohort).items()))} | TP la: {dict(sorted(Counter(r.get("lines_above") for r in tps).items()))}')
        print(f'    jc: {dict(Counter(r.get("jc") for r in cohort))} | TP jc: {dict(Counter(r.get("jc") for r in tps))}')
        print(f'    pstyle: {dict(Counter(str(r.get("pstyle")) for r in cohort))} | TP: {dict(Counter(str(r.get("pstyle")) for r in tps))}')
        print(f'    keepNext: {dict(Counter(r.get("keepNext") for r in cohort))} | TP: {dict(Counter(r.get("keepNext") for r in tps))}')
        print(f'    centered: {dict(Counter(r.get("centered") for r in cohort))} | TP: {dict(Counter(r.get("centered") for r in tps))}')
        print(f'    first_sz: {dict(Counter(r.get("first_sz") for r in cohort))} | TP: {dict(Counter(r.get("first_sz") for r in tps))}')
        print(f'    first_class: {dict(Counter(r.get("first_class") for r in cohort))} | TP: {dict(Counter(r.get("first_class") for r in tps))}')
        print(f'    lines_since_table: {dict(Counter(r.get("lines_since_table") for r in cohort))}')
        for r in cohort:
            print(f'      FP p{r["page"]} blk{r["block"]} vm02={vmod02(r):.3f} vmph={r["vmod_ex"]:.3f} '
                  f'clause={clause(r)} pitch={r["pitch_ex"]:.3f} bold={r.get("bold_ex")} '
                  f'phi={r["phi_ex"]:.2f} la={r.get("lines_above")} jc={r.get("jc")} '
                  f'keepNext={r.get("keepNext")} sz={r.get("first_sz")} text={r.get("text","")[:24]!r}')
    print()

print('===== candidate refinements (confusion: correct / regressions vs r61 / fixes) =====')
def score(rulefn, EX):
    ok = sum(1 for r in EX if rulefn(r) == r['dec'])
    regr = sum(1 for r in EX if r61_step(r) == r['dec'] and rulefn(r) != r['dec'])
    fix = sum(1 for r in EX if r61_step(r) != r['dec'] and rulefn(r) == r['dec'])
    return ok, regr, fix

cands = {
  'base (both/either T=.066)': lambda r: rule(r),
  'ceil vm02-only': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and vmod02(r) > T) else 0)),
  'ceil ph-only': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and r['vmod_ex'] > T) else 0)),
  'ceil both': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and vmod02(r) > T and r['vmod_ex'] > T) else 0)),
  'ceil Tc=.08': lambda r: rule(r, 0.066, 0.08),
  'ceil Tc=.09': lambda r: rule(r, 0.066, 0.09),
  'ceil Tc=.10': lambda r: rule(r, 0.066, 0.10),
  'ceil Tc=.11': lambda r: rule(r, 0.066, 0.11),
  'ceil non-bold only': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and not r.get('bold_ex') and (vmod02(r) > T or r['vmod_ex'] > T)) else 0)),
  'ceil phi!=0.10': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and r['phi_ex'] != 0.10 and (vmod02(r) > T or r['vmod_ex'] > T)) else 0)),
  'ceil phi!=0.02': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and r['phi_ex'] != 0.02 and (vmod02(r) > T or r['vmod_ex'] > T)) else 0)),
  'ceil la>0 only': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and (r.get('lines_above') or 0) > 0 and (vmod02(r) > T or r['vmod_ex'] > T)) else 0)),
  'ceil excl pitch 30.5': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and abs(r['pitch_ex'] - 30.502) > 0.2 and abs(r['pitch_ex'] - 30.592) > 0.2 and (vmod02(r) > T or r['vmod_ex'] > T)) else 0)),
  'ceil excl pitch 39.9': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and abs(r['pitch_ex'] - 39.902) > 0.2 and (vmod02(r) > T or r['vmod_ex'] > T)) else 0)),
  'ceil excl centered': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (1 if (not bands(r) and not r.get('centered') and (vmod02(r) > T or r['vmod_ex'] > T)) else 0)),
  'ceil +2-as-2 when vmph>0.10': lambda r: (-1 if (bands(r) and r['allow_drop'] and vmod02(r) < T and r['vmod_ex'] < T) else (2 if (not bands(r) and r['vmod_ex'] > 0.10 and vmod02(r) > T) else (1 if (not bands(r) and (vmod02(r) > T or r['vmod_ex'] > T)) else 0))),
}
for cname, fn in cands.items():
    sm = score(fn, SM); d2 = score(fn, D2)
    print(f'  {cname:28} SM ok {sm[0]}/275 regr {sm[1]} fix {sm[2]} | doc2 ok {d2[0]}/337 regr {d2[1]} fix {d2[2]}')
