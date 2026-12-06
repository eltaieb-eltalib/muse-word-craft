#!/usr/bin/env python3
"""Round 49 step 5b: which thesis lines moved under r63 (vAlign cell rule),
and toward or away from Word? Diff Tm baselines per page 86-89 (and 91)
between sm-r48.pdf (r62), sm-r49.pdf (r63) and the Word PDF."""
import json, subprocess

def tm(pdf):
    out = subprocess.run(['python3', '/home/hatch/workspace/r34-scratch/tm_extract.py', pdf],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)

W = tm('/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf')
R62 = tm('/home/hatch/workspace/r48-scratch/sm-r48.pdf')
R63 = tm('/home/hatch/workspace/r49-scratch/sm-r49.pdf')

for pg in (86, 87, 88, 89, 91):
    w, a, b = W[str(pg)], R62[str(pg)], R63[str(pg)]
    print(f'--- p{pg}: Word {len(w)} lines, r62 {len(a)}, r63 {len(b)}')
    # align r62/r63 lines by order; report lines whose baseline changed
    n = min(len(a), len(b))
    moved = [(i, a[i], b[i]) for i in range(n) if abs(a[i] - b[i]) > 0.01]
    print(f'  moved lines r62->r63: {len(moved)}')
    for i, va, vb in moved:
        # nearest Word baseline
        wn = min(w, key=lambda v: abs(v - va)) if w else None
        print(f'    line {i}: r62={va} r63={vb} (delta {vb-va:+.2f}) nearest Word={wn} '
              f'(r62 err {va-wn:+.2f} -> r63 err {vb-wn:+.2f})')
