#!/usr/bin/env python3
"""Round 44 part H — final verifications for rule v3.1.

H1. Line-count audit: WC lines (anchor l1-l0+1) vs matched Word lines
    (tm_nmatched) vs features43 n_lines; Word baselines with no WC match.
H2. la==0 <=> is_cont across all chunks.
H3. Recompute blk39 k1 / blk76 k2 / blk83 k3 from raw numbers
    (word_k, ideal_k, floor, off, n, Word-ideal, Word step vs pitch).
H4. G5 threshold gap (non-first G5-class lines).
H5. (k<=2 & vp>0.20) ceiling test.
H6. Rule v3.1 assembly (midpoint thresholds) train / odd / even,
    and on the clean scope (line-count-artifact lines excluded).
H7. Per-page SSIM for p12/p18 (from the r61 Phase-11 measurement).
"""
import json, math
from collections import Counter, defaultdict

LINES = json.load(open('/home/hatch/workspace/r44-scratch/lines43.json'))
EX = json.load(open('/home/hatch/workspace/r44-scratch/features43.json'))
EXK = {(r['page'], r['block']): r for r in EX}
WTM = json.load(open('/home/hatch/workspace/r34-scratch/word-tm.json'))
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
ANCH = json.load(open('/home/hatch/workspace/r34-scratch/anchor_table.json'))
ANCHK = {(int(r['page']), int(r['block'])): r for r in ANCH if 'block' in r}

def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)
def vp(L):
    return L['vmod'] + L['phi']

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
    L['is_cont'] = 1 if EXK[(L['page'], L['block'])]['is_continuation'] else 0

print('=== H1. line-count audit ===')
mism = []
missing = []
for (pg, blk), a in sorted(ANCHK.items()):
    t = TMK.get((pg, blk))
    wc = int(a['l1']) - int(a['l0']) + 1
    matched = t['tm_nmatched'] if t else None
    ex = EXK.get((pg, blk))
    if ex is None:
        missing.append((pg, blk, wc, matched))
        continue
    nfeat = ex['n_lines_chunk']
    if wc != matched or wc != nfeat:
        mism.append((pg, blk, wc, matched, nfeat))
print(f'  anchor chunks missing from features43: {len(missing)}: {missing}')
print(f'  chunks with WC lines != matched Word lines: {len(mism)}')
for pg, blk, wc, m, nf in mism:
    print(f'    blk{blk} p{pg}: WC lines={wc} matched={m} features43 n_lines={nf}')
# Word baselines with no WC match: collect matched word_y per page
matched_y = defaultdict(set)
for (pg, blk), t in TMK.items():
    b0 = float(t['v']) + float(t['shift'])
    p = float(t['pitch'])
    for k, dy in enumerate(t['tm_dys']):
        if dy is not None:
            matched_y[pg].add(round(b0 + k * p - dy, 2))
unmatched = {}
for pg, wl in WTM.items():
    pg = int(pg)
    un = [y for y in wl if not any(abs(y - m) < 0.01 for m in matched_y[pg])]
    if un:
        unmatched[pg] = un
print(f'  pages with Word baselines unmatched to any WC line: {len(unmatched)}')
for pg in sorted(unmatched)[:10]:
    print(f'    p{pg}: {len(unmatched[pg])} unmatched Word baselines: {unmatched[pg][:8]}')

print('\n=== H2. la==0 <=> is_cont ===')
c = Counter()
for L in LINES:
    if L['k'] == 0:
        c[(L['lines_above'] == 0, bool(L['is_cont']))] += 1
print('  first lines (la==0, is_cont):', dict(c))
c2 = Counter()
for (pg, blk), r in EXK.items():
    c2[(r['lines_above'] == 0, bool(r['is_continuation']))] += 1
print('  all chunks (la==0, is_cont):', dict(c2))

print('\n=== H3. recompute +/-2 lines from raw numbers ===')
GRID64 = 0.11999999731779099
def grid_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0
def floor_phase(v):
    phi = grid_phase(v)
    k = math.floor((v - phi) / GRID64 + 1e-9)
    return k * GRID64 + phi, phi
for (pg, blk, kk) in [(12, 39, 1), (18, 76, 2), (18, 83, 3)]:
    r = EXK[(pg, blk)]
    t = TMK[(pg, blk)]
    v_ex = float(r['v_ex']); p_ex = float(r['pitch_ex'])
    vk = v_ex + kk * p_ex
    fl, phi = floor_phase(vk)
    b0 = float(t['v']) + float(t['shift']); p = float(t['pitch'])
    dy = t['tm_dys'][kk]
    word_k = b0 + kk * p - dy
    off = word_k - fl
    n = round(off / 0.12)
    print(f'  blk{blk} p{pg} k={kk}: v_ex={v_ex:.3f} pitch_ex={p_ex:.3f} '
          f'ideal_k={vk:.3f} fl={fl:.3f} word_k={word_k:.3f} dy={dy:+.3f} '
          f'off={off:.4f} n={n:+d} Word-ideal={word_k - vk:+.4f}')
    # Word steps around this line
    dys = t['tm_dys']
    for j in range(1, len(dys)):
        if dys[j] is not None and dys[j - 1] is not None:
            step = (b0 + j * p - dys[j]) - (b0 + (j - 1) * p - dys[j - 1])
            print(f'    Word step k{j-1}->k{j}: {step:.3f} (pitch {p:.3f}, diff {step - p:+.3f})')

print('\n=== H4. G5 threshold gap (non-first G5-class lines) ===')
NF = [L for L in LINES if L['k'] > 0]
g5c = [L for L in NF if L['pitch_mod'] <= 0.0421 and L['n'] in (0, 1)]
ceil_vp = sorted(vp(L) for L in g5c if L['n'] == 1)
floor_vp = sorted(vp(L) for L in g5c if L['n'] == 0)
print(f'  G5-class non-first: ceilings={len(ceil_vp)} floors={len(floor_vp)}')
print(f'  min ceiling vp = {ceil_vp[0]:.4f} (blk{[L["block"] for L in g5c if L["n"]==1 and abs(vp(L)-ceil_vp[0])<1e-9]})')
print(f'  max floor vp = {floor_vp[-1]:.4f} (blk{[L["block"] for L in g5c if L["n"]==0 and abs(vp(L)-floor_vp[-1])<1e-9]})')
print(f'  ceilings by pitch: {Counter(round(L["pitch"],3) for L in g5c if L["n"]==1)}')
print(f'  floors with vp>0.0932 (G5 FPs at T=0.0932): '
      f'{[(L["block"], L["page"], L["k"], round(vp(L),4)) for L in g5c if L["n"]==0 and vp(L)>0.0932]}')

print('\n=== H5. (k<=2 & vp>0.20) ceiling test ===')
for cond, label in [(lambda L: L['k'] <= 2 and vp(L) > 0.20, 'k<=2 & vp>0.20'),
                    (lambda L: vp(L) > 0.20, 'vp>0.20 (any k)'),
                    (lambda L: L['k'] <= 2 and vp(L) > 0.17, 'k<=2 & vp>0.17')]:
    tp = sum(1 for L in NF if cond(L) and L['n'] == 1)
    fp = sum(1 for L in NF if cond(L) and L['n'] != 1)
    fn = sum(1 for L in NF if not cond(L) and L['n'] == 1)
    print(f'  {label}: TP={tp} FP={fp} FN={fn}')
    if fp:
        print('   FPs:', [(L['block'], L['page'], L['k'], L['n'], round(vp(L), 4)) for L in NF if cond(L) and L['n'] != 1])

print('\n=== H6. rule v3.1 (midpoint thresholds) ===')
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
def full_rule(L):
    if L['k'] == 0:
        return None
    if drop_rule(L):
        return -1
    if ceil_rule(L):
        return 1
    return 0
ARTIFACT = {(12, 39, 1), (18, 76, 1), (18, 76, 2)}
for name, ls in [('all non-first', NF),
                 ('odd pages', [L for L in NF if L['page'] % 2 == 1]),
                 ('even pages', [L for L in NF if L['page'] % 2 == 0]),
                 ('clean scope (excl. 3 line-count artifacts)',
                  [L for L in NF if (L['page'], L['block'], L['k']) not in ARTIFACT])]:
    ok = sum(1 for L in ls if full_rule(L) == L['n'])
    print(f'  {name}: exact {ok}/{len(ls)} = {ok/len(ls):.4f}')
print('  v3.1 errors:')
for L in NF:
    if full_rule(L) != L['n']:
        print(f'    true {L["n"]:+d} pred {full_rule(L):+d} blk{L["block"]} p{L["page"]} k={L["k"]} '
              f'pitch={L["pitch"]:.3f} bold={L["bold"]} dec={L["dec"]:+d} vp={vp(L):.4f} '
              f'dvp={L["dvp"]:.4f} vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} la={L["lines_above"]} '
              f'n_prev={L["n_prev"]} bands={bands(L)}')
print(f'  projected total with r41b first lines (255/275): '
      f'{255 + sum(1 for L in NF if full_rule(L) == L["n"])}/1089')
print(f'  projected total, clean scope: '
      f'{255 + sum(1 for L in NF if (L["page"], L["block"], L["k"]) not in ARTIFACT and full_rule(L) == L["n"])}/'
      f'{1089 - 3}')
print('  v3.1 errors by page:', sorted(Counter(L['page'] for L in NF if full_rule(L) != L['n']).items()))
