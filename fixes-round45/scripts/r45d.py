#!/usr/bin/env python3
"""Round 43 part C — the per-line decision model.

Discovery from part B: Word's grid decisions are PER LINE, not per chunk.
  blk272 (true DROP): line offsets [0, -0.12] (in units of 0.12: [0,-1])
  blk260 (false DROP): line offsets [0, -1, 0, 0, 0, -1] -- lines 2 and 6 drop
  blk191: offsets [0, 0, 0] -- all three lines exactly on the floor.
Word's lines sit EXACTLY on floor + n*0.12 (resid <= 0.0005 for all 275
first lines); this script extends that to ALL 1089 matched body lines.

For every line k of every chunk compute:
  vmod_k = (v + k*pitch - phi_k) mod grid, phi_k = grid_phase(v + k*pitch)
  off_k  = Word_k - floor(v + k*pitch), in units of 0.12 (should be integers)
Then test whether the DROP rule / R1 ceiling rule, applied PER LINE with
that line's own vmod_k/phi_k, predicts off_k -- on non-first lines first,
then check first lines for consistency (first-line-only gates like G1).
"""
import json, math
from collections import Counter, defaultdict

EX = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
BY = {r['block']: r for r in EX}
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

def vmod_at(v):
    fl, phi = floor_phase(v)
    return v - fl, phi

# build per-line table
LINES = []
for r in EX:
    t = TMK[(r['page'], r['block'])]
    for k, dy in enumerate(r['dys']):
        vk = r['v_ex'] + k * r['pitch_ex']
        fl, phi = floor_phase(vk)
        word_k = float(t['v']) + float(t['shift']) + k * float(t['pitch']) - dy
        off = word_k - fl
        n = round(off / 0.12)
        resid = off - n * 0.12
        vm, _ = vmod_at(vk)
        LINES.append(dict(page=r['page'], block=r['block'], k=k, dec=r['dec'],
                          vmod=vm, phi=phi, off=off, n=n, resid=resid,
                          pitch_mod=r['pitch_mod64'], asc_mod=r['asc_mod64'],
                          desc_mod=r['desc_mod64'], bold=r['bold_ex'],
                          pitch=r['pitch_ex'], size=r['size_ex'],
                          lines_above=r['lines_above'],
                          table_above=r['table_above_page'],
                          allow_drop=r['allow_drop'], centered=r['centered'],
                          n_lines=r['n_lines_chunk']))
print(f'lines: {len(LINES)}; off/0.12 distribution: {Counter(L["n"] for L in LINES)}')
print(f'max |resid| from exact 0.12 multiples: {max(abs(L["resid"]) for L in LINES):.6f}')
print(f'lines with |resid| > 0.002 (non-grid): '
      f'{sum(1 for L in LINES if abs(L["resid"]) > 0.002)}')
bad = [L for L in LINES if abs(L['resid']) > 0.002]
for L in bad[:10]:
    print('  non-grid line:', L)

# --- DROP rule per line: bands + vmod threshold scan (non-first lines) ---
def bands(L):
    return (L['pitch_mod'] > 0.06 and 0.01 < L['asc_mod'] < 0.08
            and 0.05 < L['desc_mod'] < 0.10)
NONFIRST = [L for L in LINES if L['k'] > 0]
FIRST = [L for L in LINES if L['k'] == 0]
print(f'\nnon-first lines: {len(NONFIRST)}; first lines: {len(FIRST)}')
print('non-first off/0.12 by DROP-band membership:')
for b in (True, False):
    sub = [L for L in NONFIRST if bands(L) == b]
    print(f'  bands={b}: n={len(sub)} off={Counter(L["n"] for L in sub)}')
print('first-line off/0.12 by DROP-band membership:')
for b in (True, False):
    sub = [L for L in FIRST if bands(L) == b]
    print(f'  bands={b}: n={len(sub)} off={Counter(L["n"] for L in sub)}')

print('\n=== DROP threshold scan on non-first lines IN bands ===')
inband = [L for L in NONFIRST if bands(L)]
for t in (0.02, 0.025, 0.03, 0.0325, 0.035, 0.04, 0.045, 0.05, 0.055, 0.06):
    tp = sum(1 for L in inband if L['vmod'] < t and L['n'] == -1)
    fn = sum(1 for L in inband if L['vmod'] >= t and L['n'] == -1)
    fp = sum(1 for L in inband if L['vmod'] < t and L['n'] != -1)
    tn = sum(1 for L in inband if L['vmod'] >= t and L['n'] != -1)
    print(f'  vmod<{t:.4f}: TP(drop)={tp:2d} FN={fn:2d} FP={fp:2d} TN={tn:2d} '
          f'err={fn+fp}')
print('\nnon-first in-band lines with n=-1 (dropped): vmod values:')
print(' ', sorted(round(L['vmod'], 4) for L in inband if L['n'] == -1))
print('non-first in-band lines with n!=-1: vmod values (sorted):')
print(' ', sorted(round(L['vmod'], 4) for L in inband if L['n'] != -1))
print('non-first in-band dropped lines: bold?', Counter(L['bold'] for L in inband if L['n'] == -1),
      ' pitch?', Counter(round(L['pitch'], 3) for L in inband if L['n'] == -1))
print('non-first in-band NON-dropped lines with vmod<0.0325 (would-be FP at 0.0325):')
for L in inband:
    if L['n'] != -1 and L['vmod'] < 0.0325:
        print(f'   blk{L["block"]} p{L["page"]} k={L["k"]} dec={L["dec"]:+d} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} n={L["n"]} bold={L["bold"]} pitch={L["pitch"]:.3f} '
              f'la={L["lines_above"]} tab={L["table_above"]} allow_drop={L["allow_drop"]}')

print('\n=== same threshold scan on FIRST lines in bands (consistency) ===')
inband0 = [L for L in FIRST if bands(L)]
for t in (0.0325, 0.04, 0.05, 0.06):
    tp = sum(1 for L in inband0 if L['vmod'] < t and L['n'] == -1)
    fn = sum(1 for L in inband0 if L['vmod'] >= t and L['n'] == -1)
    fp = sum(1 for L in inband0 if L['vmod'] < t and L['n'] != -1)
    tn = sum(1 for L in inband0 if L['vmod'] >= t and L['n'] != -1)
    print(f'  vmod<{t:.4f}: TP={tp:2d} FN={fn:2d} FP={fp:2d} TN={tn:2d} err={fn+fp}')
print('first-line in-band dropped vmods:', sorted(round(L['vmod'], 4) for L in inband0 if L['n'] == -1))
print('first-line in-band non-dropped vmods <0.06:',
      sorted((round(L['vmod'], 4), L['block']) for L in inband0 if L['n'] != -1 and L['vmod'] < 0.06))

# --- CEILING rule per line: R1 analog on non-first lines ---
print('\n=== CEILING on non-first lines: bold & vmod & phi ===')
print('non-first lines with n=+1: vmod/phi/bold:')
for L in NONFIRST:
    if L['n'] == 1:
        print(f'   blk{L["block"]} p{L["page"]} k={L["k"]} dec={L["dec"]:+d} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} bold={L["bold"]} pitch={L["pitch"]:.3f} '
              f'pitch_mod={L["pitch_mod"]:.3f} asc_mod={L["asc_mod"]:.3f} desc_mod={L["desc_mod"]:.3f}')
print('non-first lines with n=+2 or -2:')
for L in NONFIRST:
    if L['n'] in (2, -2):
        print(f'   blk{L["block"]} p{L["page"]} k={L["k"]} dec={L["dec"]:+d} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} bold={L["bold"]} pitch={L["pitch"]:.3f} n={L["n"]}')
print('non-first lines with n=-1 (dropped) that are BOLD:')
for L in NONFIRST:
    if L['n'] == -1 and L['bold']:
        print(f'   blk{L["block"]} p{L["page"]} k={L["k"]} dec={L["dec"]:+d} vmod={L["vmod"]:.4f} '
              f'phi={L["phi"]:.2f} pitch={L["pitch"]:.3f}')
print('\nR1-analog test on non-first BOLD lines: ceiling iff vmod>0.0325 & phi>0.035')
nb = [L for L in NONFIRST if L['bold']]
for cond_name, cond in [
    ('vmod>0.0325 & phi>0.035', lambda L: L['vmod'] > 0.0325 and L['phi'] > 0.035),
    ('vmod>0.0325', lambda L: L['vmod'] > 0.0325),
    ('vmod>0.0325 & phi>0.035 & pitch_mod>0.06', lambda L: L['vmod'] > 0.0325 and L['phi'] > 0.035 and L['pitch_mod'] > 0.06),
]:
    tp = sum(1 for L in nb if cond(L) and L['n'] == 1)
    fn = sum(1 for L in nb if not cond(L) and L['n'] == 1)
    fp = sum(1 for L in nb if cond(L) and L['n'] != 1)
    tn = sum(1 for L in nb if not cond(L) and L['n'] != 1)
    print(f'  {cond_name}: TP={tp} FN={fn} FP={fp} TN={tn} err={fn+fp} (n_bold_nonfirst={len(nb)})')

# --- how many lines differ from their chunk's first-line decision? ---
print('\n=== impact: lines whose decision differs from the chunk first line ===')
by_chunk = defaultdict(list)
for L in LINES:
    by_chunk[(L['page'], L['block'])].append(L)
diff_lines = 0; diff_chunks = 0; tot_nonfirst = 0
for key, ls in by_chunk.items():
    ls.sort(key=lambda x: x['k'])
    first_n = ls[0]['n']
    for L in ls[1:]:
        tot_nonfirst += 1
        if L['n'] != first_n:
            diff_lines += 1
    if any(L['n'] != first_n for L in ls[1:]):
        diff_chunks += 1
print(f'non-first lines: {tot_nonfirst}; differing from chunk first-line decision: {diff_lines} '
      f'({100.0*diff_lines/max(tot_nonfirst,1):.1f}%) in {diff_chunks} chunks')
print('pages with the most differing lines:')
pc = Counter()
for key, ls in by_chunk.items():
    ls.sort(key=lambda x: x['k'])
    first_n = ls[0]['n']
    d = sum(1 for L in ls[1:] if L['n'] != first_n)
    if d: pc[key[0]] += d
print(' ', pc.most_common(12))
print('chunks with differing later lines (block, page, first_n, later ns):')
shown = 0
for key, ls in sorted(by_chunk.items()):
    ls.sort(key=lambda x: x['k'])
    first_n = ls[0]['n']
    later = [L['n'] for L in ls[1:]]
    if any(n != first_n for n in later):
        print(f'  blk{key[1]} p{key[0]} dec={ls[0]["dec"]:+d} first_n={first_n} later={later}')
        shown += 1
        if shown >= 40: break
print(f'  ... total {diff_chunks} such chunks')

# --- blk191 / blk272 under the per-line model ---
print('\n=== targets under the per-line model ===')
for b in (191, 192, 272, 260, 187, 194):
    ls = sorted([L for L in LINES if L['block'] == b], key=lambda x: x['k'])
    r = BY[b]
    print(f'blk{b} p{r["page"]} dec={r["dec"]:+d} bold={r["bold_ex"]} pitch={r["pitch_ex"]:.3f} '
          f'pitch_mod={r["pitch_mod64"]:.3f} asc_mod={r["asc_mod64"]:.3f} desc_mod={r["desc_mod64"]:.3f}:')
    for L in ls:
        print(f'   line{L["k"]}: vmod={L["vmod"]:.4f} phi={L["phi"]:.2f} n={L["n"]:+d} '
              f'bands={bands(L)} drop_pred(vmod<0.0325)={bands(L) and L["vmod"] < 0.0325}')

json.dump(LINES, open('/home/hatch/workspace/r45-scratch/lines45.json', 'w'),
          ensure_ascii=False, indent=1)
print('\nwrote lines45.json')
