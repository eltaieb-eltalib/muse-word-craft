#!/usr/bin/env python3
"""Round 21 — per-section analysis of the probe21 Word render.

The standard analyser aggregates transitions by test word, which mixes the
ladder blocks (uniform filler) with the replication blocks (thesis lines)
for «وتأتي» and «التسويق». This script groups main blocks by (word, section)
and reports each group's transition on the host basis, plus the ladder
C-interval intersection and the thesis window.
"""
import json, sys
from collections import defaultdict

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round21/'

def main():
    spec = json.load(open(BASE + 'word-probe21-spec.json'))
    res = json.load(open(BASE + 'word-results.json'))
    wa = json.load(open(BASE + 'wa_all.json'))
    by_label = {b['label']: b for b in spec['blocks']}
    groups = defaultdict(list)
    for r in res['blocks']:
        if r.get('kind') != 'main' or r.get('verdict') not in ('fits', 'breaks'):
            continue
        s = by_label[r['label']]
        groups[(r['word'], s.get('section'))].append((r['overrun'], r['verdict']))
    print('== per-section transitions (host basis) ==')
    for (word, section), rows in sorted(groups.items()):
        fits = sorted(o for o, v in rows if v == 'fits')
        brks = sorted(o for o, v in rows if v == 'breaks')
        if fits and brks:
            lo, hi = max(fits), min(brks)
            cap = (lo + hi) / 2
            warg = wa[word]
            print(f'{word:>10} {section:>10} cap={cap:7.3f} fit<={lo:6.2f} break>={hi:6.2f} '
                  f'gap={hi-lo:+.2f} f_host={cap/warg:.4f} '
                  f'C-interval=[{lo/warg:.4f},{hi/warg:.4f}) n={len(fits)}+{len(brks)}')
        else:
            print(f'{word:>10} {section:>10} NO TRANSITION fits={len(fits)} breaks={len(brks)}')
    print()
    print('thesis window: p56 (وتأتي) break needs cap_pt < 11.1541  [f < 0.351224]')
    print('               p61 (التسويق) keep needs cap_pt >= 15.0994 [f >= 0.350385]')
    lo_max, hi_min = 0.0, 10.0
    for (word, section), rows in sorted(groups.items()):
        if section != 'ladder':
            continue
        fits = sorted(o for o, v in rows if v == 'fits')
        brks = sorted(o for o, v in rows if v == 'breaks')
        warg = wa[word]
        lo_max = max(lo_max, max(fits) / warg)
        hi_min = min(hi_min, min(brks) / warg)
    print()
    print(f'ladder C-interval intersection: [{lo_max:.4f}, {hi_min:.4f})  width={hi_min-lo_max:.4f}')
    print(f'thesis window:                  [0.3504, 0.3512)  width=0.0008')
    print(f'overlap: [{max(lo_max, 0.350385):.4f}, {min(hi_min, 0.351224):.4f})')

main()
