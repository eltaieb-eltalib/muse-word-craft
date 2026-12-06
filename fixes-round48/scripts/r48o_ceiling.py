#!/usr/bin/env python3
"""Round 48 step 2a/2b: exact counts for the report.
2a: corrected DROP band per pitch class from probe34-A (per-cell drop/floor table).
2b: high-vmod ceiling rule (both/either, T=0.066) catch/FP on SM/doc2/POM first lines.
"""
import json, math

RO = json.load(open('/home/hatch/workspace/r35-scratch/probe34-readout.json'))
A = RO['A']
print('=== 2a: probe34-A per-cell DROP/FLOOR/CEIL table ===')
# group by pitch class (pitch, bold?) - label encodes it
from collections import defaultdict
by = defaultdict(list)
for r in A:
    # label like 'A16-150-reg after=0' -> class key = pitch + reg/bold
    key = (r['pitch'], r['label'].split()[0])
    by[key].append(r)
for key in sorted(by):
    print(f'--- pitch {key[0]} {key[1]}: pitch_mod {key[0] % 0.12:.3f} ---')
    for r in sorted(by[key], key=lambda x: x['vmod']):
        print(f"  {r['label']:<22} vmod={r['vmod']:.3f} phased={(r['v'] - 0.02) % 0.12:.3f} "
              f"asc_mod={r['asc_mod']:.3f} desc_mod={r['desc_mod']:.3f} class={r['class']}")
print()
print('DROP band edges (from the table):')
print('  39.785 reg: DROP at vmod 0.045,0.065 ; FLOOR at 0.085,0.105 -> edge in (0.065,0.085] on vmod02;')
print('    on phased vmod the same rows read 0.045/0.065 DROP vs 0.085/0.105 FLOOR (probe34 v==phased here).')
print('  39.902 bold: FLOOR at 0.045,0.065 ; CEIL at 0.085,0.105 (desc_mod 0.047 blocks DROP).')
print('  20.970 reg: DROP at 0.027,0.047 ; FLOOR at 0.067,0.087 -> edge in (0.047,0.067].')
print('  Single edge T=0.066 on phased vmod separates ALL §A DROP rows from FLOOR rows')
print('  EXCEPT the bold rows, which are blocked by the desc gate (0.047 < 0.05).')

# ---- 2b: ceiling rule counts ----
GRID = 0.12


def grid_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0


def phased(v):
    phi = grid_phase(v)
    return (v - phi) % GRID


def bands(r):
    return (r['pitch_mod'] > 0.06 and 0.01 < r['asc_mod'] < 0.08
            and 0.05 < r['desc_mod'] < 0.10)


def predict(r, T=0.066):
    v02 = (r['v_ex'] - 0.02) % GRID
    ph = phased(r['v_ex'])
    if bands(r) and r['allow_drop']:
        if v02 < T and ph < T:
            return -1
        return 0
    # non-bands: ceiling branch
    if v02 > T or ph > T:
        return +1
    return 0


for name, path in (('SM', '/home/hatch/workspace/r45-scratch/features45.json'),
                   ('doc2', '/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'),
                   ('POM', '/home/hatch/workspace/r47-scratch/pom/pom2_features.json')):
    FE = json.load(open(path))
    # r61 prediction: step-correct baseline + ceiling counts
    n = len(FE)
    dec1 = [r for r in FE if r['dec'] == 1]
    decm1 = [r for r in FE if r['dec'] == -1]
    dec0 = [r for r in FE if r['dec'] == 0]
    dec2 = [r for r in FE if r['dec'] == 2]
    # ceiling branch: predicted +1 among dec==+1 (catch), predicted +1 among dec!=+1 (FP)
    catch = sum(1 for r in dec1 if predict(r) == 1)
    fp = sum(1 for r in FE if r['dec'] != 1 and predict(r) == 1)
    # of the FP, how many are dec==0 (false ceilings on floors) vs dec==-1 (false ceilings on drops)
    fp0 = sum(1 for r in FE if r['dec'] == 0 and predict(r) == 1)
    fpm1 = sum(1 for r in FE if r['dec'] == -1 and predict(r) == 1)
    fp2 = sum(1 for r in FE if r['dec'] == 2 and predict(r) == 1)
    miss = sum(1 for r in dec1 if predict(r) != 1)
    # r61 first-line step-correct for comparison
    r61_ok = 0
    for r in FE:
        # r61 predicted step: SM/doc2 from the anchor shift (drop_fires); use stored 'shift' if present
        # features45 has no explicit r61 step; reconstruct: r61 drops iff bands & allow & vmod02<0.06 (SM/doc2);
        # POM r61 has no phase jumps in the engine, so its r61 step is 0 unless drop fires (it never does for POM body?).
        # Use the summary's known totals instead of recomputing here.
        pass
    print(f'{name}: first lines n={n} dec +1:{len(dec1)} 0:{len(dec0)} -1:{len(decm1)} +2:{len(dec2)}')
    print(f'   ceiling branch (both/either T=0.066): catch {catch}/{len(dec1)} (+1s), '
          f'miss {miss}, FP {fp} (on dec=0:{fp0} dec=-1:{fpm1} dec=+2:{fp2})')
    # the 4 missed SM ceilings: which are they?
    if name == 'SM':
        print('   missed +1 first lines (SM):')
        for r in dec1:
            if predict(r) != 1:
                print(f"     blk{r['block']} p{r['page']} vmod02={(r['v_ex']-0.02)%GRID:.3f} "
                      f"phased={phased(r['v_ex']):.3f} bands={bands(r)} allow={r['allow_drop']} "
                      f"pitch={r['pitch_ex']:.3f} bold={r['bold_ex']} jc={r.get('jc')} pred={predict(r)}")
