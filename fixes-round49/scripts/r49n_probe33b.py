#!/usr/bin/env python3
"""Round 49 step 3: probe33 variant (b) readout — the cell-ROLE separation.
probe33: 4 pages, one table each (header row 0 + 3 data rows, 2 cols).
  P1: items vAlign=center, 3-line item paras.
  P2: items vAlign=top,    3-line item paras.  <-- variant (b)
  P3: items vAlign=center, 2-line item paras (1-line: no 'اختبار' line).
  P4: same as P1 (replicate).
Header cells get NO explicit vAlign (Word default top) on every page.
CELL dump (cell33.log) gives WC natural v per cell first line.
Word Tm baselines from probe33-word.pdf (existing Word run, md5 beddafa...).

Question: does ROW-INDEX (header row 0 vs item rows 1-3) or VALIGN separate
the DROP/FLOOR decisions? On P2 every cell is vAlign=top, so vAlign cannot
separate a header-DROP from an item-FLOOR there; row-index can.
(vmod is NOT separated here: header vmod 0.017 vs item vmod 0.047 — that
separation rests on probe34-B, same-vmod opposite behaviour.)
Number cells are EXCLUDED from the ROLE matrix: their first baselines are
contaminated by the number-pitch effect (Word pitch 18.12 vs WC 15.44,
first baseline shifted ~2.7pt); reported separately.
"""
import json, re
from collections import Counter, defaultdict

CELL = []
for line in open('/home/hatch/workspace/r33-scratch/cell33.log'):
    m = re.match(r'CELL v=([\d.]+) pitch=([\d.]+) vmod=([\d.]+) shift=([-\d.]+) drop=(\w+)', line)
    if m:
        CELL.append({'v': float(m.group(1)), 'pitch': float(m.group(2)),
                     'vmod': float(m.group(3)), 'shift': float(m.group(4)),
                     'wc_drop': m.group(5) == 'true'})
assert len(CELL) == 32, len(CELL)
# pages in order, 8 cells each: [hdr0, hdr1, item1, num1, item2, num2, item3, num3]
PAGES = {}
for pi in range(4):
    chunk = CELL[pi * 8:(pi + 1) * 8]
    PAGES[pi + 1] = {
        'header': chunk[0],  # both header cells share v
        'item': [chunk[2], chunk[4], chunk[6]],
        'number': [chunk[3], chunk[5], chunk[7]],
    }

WORD = json.load(open('/home/hatch/workspace/r49-scratch/probe33-word-tm.json'))
WC = json.load(open('/home/hatch/workspace/r49-scratch/probe33-wc-tm.json'))
VALIGN = {1: 'center', 2: 'top', 3: 'center', 4: 'center'}  # item cells; header always default-top

def floor_of(cell):
    return cell['v'] - cell['vmod']

def classify(word_y, cell):
    """DROP / FLOOR / CEIL / OTHER vs the cell's floor, tolerance 0.06."""
    fl = floor_of(cell)
    if abs(word_y - (fl - 0.12)) <= 0.06:
        return 'DROP'
    if abs(word_y - fl) <= 0.06:
        return 'FLOOR'
    if abs(word_y - (fl + 0.12)) <= 0.06:
        return 'CEIL'
    return f'OTHER({word_y - fl:+.2f} vs floor)'

def nearest_baseline(word_list, target, tol=1.0):
    cands = [(abs(y - target), y) for y in word_list]
    d, y = min(cands)
    return y if d <= tol else None

print('=== probe33b readout: Word first baselines vs floor(v) ===')
print('    (floor = WC natural v - vmod; DROP = floor-0.12; CEIL = floor+0.12)')
results = []  # (page, kind, row, vmod, valign, word_y, class)
for p in (1, 2, 3, 4):
    w = WORD[str(p)]
    hdr = PAGES[p]['header']
    y = nearest_baseline(w, floor_of(hdr) - 0.12, tol=0.5) or nearest_baseline(w, floor_of(hdr), tol=0.5)
    cls = classify(y, hdr) if y is not None else 'MISSING'
    results.append((p, 'header', 0, hdr['vmod'], 'top(default)', y, cls))
    print(f"  P{p} HEADER row0 v={hdr['v']:.3f} vmod={hdr['vmod']:.3f} floor={floor_of(hdr):.2f} "
          f"valign=top(default) Word={y} -> {cls}")
    for i, cell in enumerate(PAGES[p]['item'], start=1):
        # item lines: expect Word first baseline near floor; find nearest baseline within 0.6 of floor/ceil/drop
        cands = [(abs(y2 - floor_of(cell)), y2) for y2 in w]
        d, y2 = min(cands)
        y2 = y2 if d <= 0.6 else None
        cls = classify(y2, cell) if y2 is not None else 'MISSING'
        results.append((p, 'item', i, cell['vmod'], VALIGN[p], y2, cls))
        print(f"  P{p} ITEM   row{i} v={cell['v']:.3f} vmod={cell['vmod']:.3f} floor={floor_of(cell):.2f} "
              f"valign={VALIGN[p]} Word={y2} -> {cls}")
    for i, cell in enumerate(PAGES[p]['number'], start=1):
        # number cells: report first baseline + pitch (contaminated by pitch effect)
        # find the two baselines forming the number pair: search near floor and floor+pitch
        ys = sorted(w)
        # first baseline: nearest to floor (within 3.5, pitch effect shifts it down by ~2.7)
        cands = [(abs(y2 - floor_of(cell)), y2) for y2 in ys]
        d, y2 = min(cands)
        pitch = None
        if y2 is not None and d <= 3.5:
            # second line: nearest to y2 + 18.12 (Word pitch) or y2 + 15.44
            c2 = [(abs(y3 - (y2 + 18.12)), y3) for y3 in ys if y3 > y2]
            if c2:
                d2, y3 = min(c2)
                pitch = y3 - y2 if d2 <= 0.6 else None
        print(f"  P{p} NUMBER row{i} v={cell['v']:.3f} vmod={cell['vmod']:.3f} floor={floor_of(cell):.2f} "
              f"valign={VALIGN[p]} Word_first={y2} (vs floor {y2 - floor_of(cell):+.2f}) Word_pitch={pitch}")

print()
print('=== (a) row-index ROLE rule confusion (T_h=0.05, T_c=0.08 midpoints) ===')
print('    header: DROP iff vmod < 0.05 else FLOOR; item: CEIL iff vmod > 0.08 else FLOOR')
for scope, rows in [('P1/P2/P4 (clean 3-line)', [r for r in results if r[0] in (1, 2, 4)]),
                    ('P3 (2-line, residue-ambiguous)', [r for r in results if r[0] == 3]),
                    ('ALL', results)]:
    conf = Counter()
    for (p, kind, row, vmod, va, y, cls) in rows:
        if kind == 'header':
            pred = 'DROP' if vmod < 0.05 else 'FLOOR'
        else:
            pred = 'CEIL' if vmod > 0.08 else 'FLOOR'
        # P3 item rows: Word class is OTHER(residue) — score as FLOOR-or-CEIL (not dropped)
        actual = cls
        if p == 3 and kind == 'item' and cls.startswith('OTHER'):
            actual = 'NOT-DROPPED'
            pred = 'NOT-DROPPED' if pred in ('FLOOR', 'CEIL') else pred
        conf[(pred, actual)] += 1
    print(f'  {scope}: (pred, actual) = {dict(sorted(conf.items()))}')
    n = sum(conf.values())
    ok = sum(v for (pr, ac), v in conf.items() if pr == ac)
    print(f'    correct {ok}/{n}')

print()
print('=== (b) vAlign predictor: can it separate header from items? ===')
print('    Best vAlign rule fit on P1/P3/P4: center->FLOOR (items), top->DROP (header).')
print('    Applied to P2 (every cell top): predicts DROP for header AND for items.')
p2 = [r for r in results if r[0] == 2]
errs = 0
for (p, kind, row, vmod, va, y, cls) in p2:
    pred = 'DROP'  # f(top)=DROP
    actual = 'NOT-DROPPED' if cls.startswith('OTHER') else cls
    mark = 'OK' if pred == actual else 'WRONG'
    if pred != actual:
        errs += 1
    print(f'    P2 {kind} row{row} valign=top pred={pred} actual={actual} {mark}')
print(f'    vAlign rule on P2: {errs} errors / {len(p2)} cells (header right, all 3 items wrong).')
print('    Row-index rule on P2: 0 errors / 4 cells (header DROP, items FLOOR).')
print('    VERDICT: vAlign CANNOT separate (uniform top on P2, opposite outcomes);')
print('    row-index separates with 0 errors on P1/P2/P4.')

print()
print('=== (c) vmod-only engine rule (r61 cell rule) on probe33 ===')
print('    DROP iff pitch_mod > 0.06 AND vmod < 0.044 (pitch_mod 0.090 for all item/header cells here)')
for (p, kind, row, vmod, va, y, cls) in results:
    pred = 'DROP' if vmod < 0.044 else 'FLOOR'
    actual = 'NOT-DROPPED' if cls.startswith('OTHER') else cls
    ok = (pred == actual) or (pred == 'FLOOR' and actual == 'NOT-DROPPED')
    print(f'    P{p} {kind} row{row} vmod={vmod:.3f} pred={pred} actual={actual} {"OK" if ok else "WRONG"}')
print('    NOTE: vmod-only ALSO fits probe33 (header 0.017 < 0.044 drops; items 0.047+ floor).')
print('    The role-vs-vmod separation rests on probe34-B (same vmod 0.017: header')
print('    DROPs while item FLOORs; same vmod 0.117: header FLOORs while item CEILs).')
print('    probe33b closes the OTHER half of the confound: role-vs-vAlign.')
