#!/usr/bin/env python3
"""Round 49 step 1b: deeper FP refinement.
  A. min-gate ceiling: CEIL iff (vm02>T or vmph>T) AND min(vm02,vmph)>m.
  B. asymmetric both-clause: CEIL iff vm02>T1 AND vmph>T2 (scan T2).
  C. sequential +2: among ceiling candidates, predict +2 when prev_dec==+1.
  D. extra-feature cross-tabs on the FP clusters (doc2 26.523 p17-18,
     doc2 39.902 headings, p1 title-page FPs): single_line_para,
     is_continuation, n_lines_chunk, para_lines_all, at_top, chunk_idx,
     prev_type, prev_dec, next_dec, gap_since_table, table_above_page,
     page==1, dy0.
  E. Td/Tc joint scan finer around (0.07, 0.075) incl. Td up to 0.08.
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


def base_rule(r, Td=0.066, Tc=0.066):
    vm02, vmph = vmod02(r), r['vmod_ex']
    if bands(r) and r['allow_drop'] and vm02 < Td and vmph < Td:
        return -1
    if not bands(r) and (vm02 > Tc or vmph > Tc):
        return 1
    return 0


def score(fn, EX):
    ok = sum(1 for r in EX if fn(r) == r['dec'])
    regr = sum(1 for r in EX if r61_step(r) == r['dec'] and fn(r) != r['dec'])
    fix = sum(1 for r in EX if r61_step(r) != r['dec'] and fn(r) == r['dec'])
    return ok, regr, fix


print('=== A. min-gate ceiling (either>T AND min>m) ===')
for m in (0.0, 0.02, 0.03, 0.04, 0.05, 0.055):
    def fn(r, m=m):
        vm02, vmph = vmod02(r), r['vmod_ex']
        if bands(r) and r['allow_drop'] and vm02 < T and vmph < T:
            return -1
        if not bands(r) and (vm02 > T or vmph > T) and min(vm02, vmph) > m:
            return 1
        return 0
    sm, d2 = score(fn, SM), score(fn, D2)
    print(f'  m={m:.3f}: SM ok {sm[0]}/275 regr {sm[1]} fix {sm[2]} | doc2 ok {d2[0]}/337 regr {d2[1]} fix {d2[2]}')

print('=== B. asymmetric both-clause ceiling (vm02>T1 AND vmph>T2) ===')
for T1, T2 in [(0.066, 0.0), (0.066, 0.02), (0.066, 0.04), (0.066, 0.05),
               (0.08, 0.04), (0.08, 0.05), (0.10, 0.04), (0.10, 0.05)]:
    def fn(r, T1=T1, T2=T2):
        vm02, vmph = vmod02(r), r['vmod_ex']
        if bands(r) and r['allow_drop'] and vm02 < T and vmph < T:
            return -1
        if not bands(r) and vm02 > T1 and vmph > T2:
            return 1
        return 0
    sm, d2 = score(fn, SM), score(fn, D2)
    print(f'  T1={T1:.3f} T2={T2:.3f}: SM ok {sm[0]}/275 regr {sm[1]} fix {sm[2]} | doc2 ok {d2[0]}/337 regr {d2[1]} fix {d2[2]}')

print('=== C. sequential +2: ceiling candidates with prev_dec==+1 predict +2 ===')
for name, EX in [('SM', SM), ('doc2', D2)]:
    cand = [r for r in EX if not bands(r) and (vmod02(r) > T or r['vmod_ex'] > T)]
    print(f'  {name}: ceiling candidates n={len(cand)}')
    print(f'    prev_dec dist by dec: ')
    for dec in sorted(set(r['dec'] for r in cand)):
        sub = [r for r in cand if r['dec'] == dec]
        print(f'      dec={dec:+d} n={len(sub)} prev_dec={dict(sorted(Counter(str(r.get("prev_dec")) for r in sub).items()))} '
              f'next_dec={dict(sorted(Counter(str(r.get("next_dec")) for r in sub).items()))}')
    # rule: +2 if prev_dec==+1 else +1, among candidates
    def fn(r):
        vm02, vmph = vmod02(r), r['vmod_ex']
        if bands(r) and r['allow_drop'] and vm02 < T and vmph < T:
            return -1
        if not bands(r) and (vm02 > T or vmph > T):
            return 2 if r.get('prev_dec') == 1 else 1
        return 0
    print(f'    with seq+2: ok {score(fn, EX)[0]}/{len(EX)} regr {score(fn, EX)[1]} fix {score(fn, EX)[2]} (base {score(base_rule, EX)})')

print('=== D. extra-feature cross-tabs ===')
for name, EX in [('SM', SM), ('doc2', D2)]:
    fps0 = [r for r in EX if not bands(r) and base_rule(r) == 1 and r['dec'] == 0]
    tps = [r for r in EX if not bands(r) and base_rule(r) == 1 and r['dec'] == 1]
    print(f'  {name}: FP0 n={len(fps0)} TP n={len(tps)}')
    for feat in ('single_line_para', 'is_continuation', 'at_top', 'chunk_idx',
                 'prev_type', 'next_type', 'table_above_page', 'gap_since_table'):
        if feat not in EX[0]:
            continue
        print(f'    {feat}: FP0={dict(sorted(Counter(str(r.get(feat)) for r in fps0).items()))} '
              f'TP={dict(sorted(Counter(str(r.get(feat)) for r in tps).items()))}')
    print(f'    page==1: FP0={sum(1 for r in fps0 if r["page"]==1)} TP={sum(1 for r in tps if r["page"]==1)}')
    print(f'    n_lines_chunk: FP0={dict(sorted(Counter(r.get("n_lines_chunk") for r in fps0).items()))} '
          f'TP={dict(sorted(Counter(r.get("n_lines_chunk") for r in tps).items()))}')
    print(f'    para_lines_all: FP0={dict(sorted(Counter(r.get("para_lines_all") for r in fps0).items()))} '
          f'TP={dict(sorted(Counter(r.get("para_lines_all") for r in tps).items()))}')
    print(f'    dy0: FP0 mean {sum(r.get("dy0") or 0 for r in fps0)/max(len(fps0),1):.3f} '
          f'TP mean {sum(r.get("dy0") or 0 for r in tps)/max(len(tps),1):.3f}')
    # doc2 26.523 cluster vs 26.523 TPs
    if name == 'doc2':
        c_fp = [r for r in fps0 if abs(r['pitch_ex'] - 26.523) < 0.01]
        c_tp = [r for r in tps if abs(r['pitch_ex'] - 26.523) < 0.01]
        print(f'    26.523 cluster: FP0 n={len(c_fp)} TP n={len(c_tp)}')
        for r in c_fp:
            print(f'      FP26 p{r["page"]} blk{r["block"]} vm02={vmod02(r):.3f} vmph={r["vmod_ex"]:.3f} '
                  f'phi={r["phi_ex"]:.2f} la={r.get("lines_above")} single={r.get("single_line_para")} '
                  f'cont={r.get("is_continuation")} chunk={r.get("chunk_idx")} nchunk={r.get("n_lines_chunk")} '
                  f'para_all={r.get("para_lines_all")} prev={r.get("prev_type")} prev_dec={r.get("prev_dec")} '
                  f'sa={r.get("sa")} sb={r.get("sb")} lineRule={r.get("lineRule")} text={r.get("text","")[:30]!r}')
        for r in c_tp:
            print(f'      TP26 p{r["page"]} blk{r["block"]} vm02={vmod02(r):.3f} vmph={r["vmod_ex"]:.3f} '
                  f'phi={r["phi_ex"]:.2f} la={r.get("lines_above")} single={r.get("single_line_para")} '
                  f'cont={r.get("is_continuation")} chunk={r.get("chunk_idx")} nchunk={r.get("n_lines_chunk")} '
                  f'para_all={r.get("para_lines_all")} prev={r.get("prev_type")} prev_dec={r.get("prev_dec")} '
                  f'sa={r.get("sa")} sb={r.get("sb")} lineRule={r.get("lineRule")} text={r.get("text","")[:30]!r}')
        # 39.902 heading FPs vs 39.902 TPs
        h_fp = [r for r in fps0 if abs(r['pitch_ex'] - 39.902) < 0.01]
        h_tp = [r for r in tps if abs(r['pitch_ex'] - 39.902) < 0.01]
        print(f'    39.902: FP0 n={len(h_fp)} TP n={len(h_tp)}')
        print(f'      FP39 keepNext={dict(Counter(r.get("keepNext") for r in h_fp))} jc={dict(Counter(r.get("jc") for r in h_fp))} '
              f'la={dict(sorted(Counter(r.get("lines_above") for r in h_fp).items()))} phi={dict(Counter(r.get("phi_ex") for r in h_fp))} '
              f'prev_dec={dict(Counter(str(r.get("prev_dec")) for r in h_fp))} at_top={dict(Counter(r.get("at_top") for r in h_fp))}')
        print(f'      TP39 keepNext={dict(Counter(r.get("keepNext") for r in h_tp))} jc={dict(Counter(r.get("jc") for r in h_tp))} '
              f'la={dict(sorted(Counter(r.get("lines_above") for r in h_tp).items()))} phi={dict(Counter(r.get("phi_ex") for r in h_tp))} '
              f'prev_dec={dict(Counter(str(r.get("prev_dec")) for r in h_tp))} at_top={dict(Counter(r.get("at_top") for r in h_tp))}')

print('=== E. finer Td/Tc joint scan ===')
best = []
for Td in (0.066, 0.07, 0.072, 0.075, 0.08):
    for Tc in (0.066, 0.07, 0.075, 0.08, 0.085):
        sm, d2 = score(lambda r, Td=Td, Tc=Tc: base_rule(r, Td, Tc), SM), score(lambda r, Td=Td, Tc=Tc: base_rule(r, Td, Tc), D2)
        best.append((sm[0] + d2[0], -(sm[1] + d2[1]), Td, Tc, sm, d2))
for tot, nregr, Td, Tc, sm, d2 in sorted(best, reverse=True)[:8]:
    print(f'  Td={Td:.3f} Tc={Tc:.3f}: total ok {tot}/612 regr {-nregr} | SM ok {sm[0]} regr {sm[1]} fix {sm[2]} | doc2 ok {d2[0]} regr {d2[1]} fix {d2[2]}')
