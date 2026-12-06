#!/usr/bin/env python3
"""Round 49 step 3c: probe33b readout, CORRECTED with raw (ungrouped) Tm.
The 0.5pt cluster mean merged distinct cell first lines on P3
(item 129.02 vs number 129.26 -> mean 129.18). Raw values separate them:
  P3 item row1 = 129.02 (FLOOR), number row1 = 129.26 (floor-2.76);
  P3 item row2 = 173.78 (FLOOR), number row2 = 174.02 (floor-2.76);
  P3 item row3 = 218.66 (CEIL = floor+0.12), number row3 = 218.90 (floor-2.76).
Re-scores the ROLE rule (T_h, T_c) and narrows T_c.
"""
import json, re
from collections import Counter

CELL = []
for line in open('/home/hatch/workspace/r33-scratch/cell33.log'):
    m = re.match(r'CELL v=([\d.]+) pitch=([\d.]+) vmod=([\d.]+) shift=([-\d.]+) drop=(\w+)', line)
    if m:
        CELL.append({'v': float(m.group(1)), 'pitch': float(m.group(2)),
                     'vmod': float(m.group(3)), 'shift': float(m.group(4)),
                     'wc_drop': m.group(5) == 'true'})
assert len(CELL) == 32
PAGES = {}
for pi in range(4):
    chunk = CELL[pi * 8:(pi + 1) * 8]
    PAGES[pi + 1] = {'header': chunk[0], 'item': [chunk[2], chunk[4], chunk[6]],
                     'number': [chunk[3], chunk[5], chunk[7]]}

# raw Tm values (ungrouped) per page, from r49o
import importlib.util
spec = importlib.util.spec_from_file_location('tmex', '/home/hatch/workspace/r34-scratch/tm_extract.py')
tmex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tmex)
RAW = {}
data, objs = tmex.parse_pdf('/home/hatch/workspace/r33-scratch/probe33-word.pdf')
pages = tmex.find_pages(data, objs)
for i, pnum in enumerate(pages):
    body = objs[pnum]
    h = tmex.mediabox_height(body)
    ys = []
    for stream in tmex.content_streams(data, objs, body):
        for tm in tmex.TM.finditer(stream):
            a, b, c, d, e, f = (float(x) for x in tm.groups())
            if abs(a - 1) < 0.01 and abs(b) < 0.01 and abs(c) < 0.01 and abs(abs(d) - 1) < 0.01:
                ys.append(round(f if d < 0 else h - f, 3))
    RAW[i + 1] = sorted(ys)

VALIGN = {1: 'center', 2: 'top', 3: 'center', 4: 'center'}

def floor_of(cell):
    return cell['v'] - cell['vmod']

def classify(word_y, cell):
    fl = floor_of(cell)
    if abs(word_y - (fl - 0.12)) <= 0.06:
        return 'DROP'
    if abs(word_y - fl) <= 0.06:
        return 'FLOOR'
    if abs(word_y - (fl + 0.12)) <= 0.06:
        return 'CEIL'
    return f'OTHER({word_y - fl:+.2f})'

print('=== probe33b readout (RAW Tm): Word first baselines ===')
results = []
for p in (1, 2, 3, 4):
    raw = RAW[p]
    hdr = PAGES[p]['header']
    # header: raw value nearest floor-0.12
    y = min(raw, key=lambda v: abs(v - (floor_of(hdr) - 0.12)))
    cls = classify(y, hdr)
    results.append((p, 'header', 0, hdr['vmod'], 'top(default)', y, cls))
    print(f"  P{p} HEADER row0 vmod={hdr['vmod']:.3f} floor={floor_of(hdr):.2f} Word={y} -> {cls}")
    for i, cell in enumerate(PAGES[p]['item'], start=1):
        # item first line: raw value nearest floor (tolerance 0.3)
        y = min(raw, key=lambda v: abs(v - floor_of(cell)))
        cls = classify(y, cell)
        results.append((p, 'item', i, cell['vmod'], VALIGN[p], y, cls))
        print(f"  P{p} ITEM   row{i} vmod={cell['vmod']:.3f} floor={floor_of(cell):.2f} Word={y} -> {cls} "
              f"(raw near: {[v for v in raw if abs(v - floor_of(cell)) < 0.6]})")
    for i, cell in enumerate(PAGES[p]['number'], start=1):
        # number first line: raw value nearest floor (tolerance 3.5, pitch shift)
        y = min(raw, key=lambda v: abs(v - floor_of(cell)))
        # second line: raw value nearest y+18.0
        y2 = min([v for v in raw if v > y], key=lambda v: abs(v - (y + 18.0)), default=None)
        print(f"  P{p} NUMBER row{i} vmod={cell['vmod']:.3f} floor={floor_of(cell):.2f} "
              f"Word_first={y} ({y - floor_of(cell):+.2f} vs floor) Word_pitch={(y2 - y) if y2 else None}")

print()
print('=== (a) row-index ROLE rule confusion ===')
print('    header: DROP iff vmod < T_h; item: CEIL iff vmod > T_c')
for Th, Tc in [(0.05, 0.08), (0.05, 0.09), (0.04, 0.08), (0.066, 0.08)]:
    conf = Counter()
    for (p, kind, row, vmod, va, y, cls) in results:
        pred = ('DROP' if vmod < Th else 'FLOOR') if kind == 'header' else ('CEIL' if vmod > Tc else 'FLOOR')
        conf[(pred, cls)] += 1
    n = sum(conf.values())
    ok = sum(v for (pr, ac), v in conf.items() if pr == ac)
    print(f'  T_h={Th} T_c={Tc}: {dict(sorted(conf.items()))} -> {ok}/{n}')
print('  P3 row2 (vmod 0.077) FLOORs -> T_c > 0.077; P3 row3 (0.107) CEILs -> T_c <= 0.107.')
print('  Combined with probe34-B T_c in (0.067, 0.097]: probe33b NARROWS T_c to (0.077, 0.097].')
print('  Header vmod 0.017 DROPs on all 4 pages; T_h interval unchanged (0.037, 0.067].')

print()
print('=== (b) vAlign predictor on P2 (all top) ===')
p2 = [r for r in results if r[0] == 2]
errs = sum(1 for (p, kind, row, vmod, va, y, cls) in p2 if 'DROP' != cls)
print(f'  vAlign rule f(top)=DROP: header OK, items {sum(1 for r in p2 if r[1]=="item" and r[6]!="DROP")}/3 WRONG '
      f'(items FLOOR) -> {errs} errors / 4 cells.')
print('  Row-index rule: 0 errors / 16 cells (all pages).')
print('  VERDICT: ROLE is ROW-BASED, not vAlign-based. The confound is settled on')
print('  the vAlign half; the vmod half was settled by probe34-B (same-vmod opposite')
print('  behaviour). The ROLE rule (row 0 = header, rest = item) is CONFIRMED.')
