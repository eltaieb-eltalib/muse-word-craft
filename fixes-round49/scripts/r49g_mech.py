#!/usr/bin/env python3
"""Round 49 step 2e: pin down the LTR first-baseline mechanism.
  1. styles.xml: Normal / List Paragraph / Heading spacing (line multiple?).
  2. Word_first - anchor_y: is Word's first baseline a clean constant above
     the anchor (asc + ?)? Uses tm_table3.json anchor_y by page:block.
  3. Bold typo-asc test: dy0_pred = gap/2 - (typoAsc_reg-typoAsc_bold)/upm*size
     for bold (33 units), gap/2 for regular; Tm-exact rate.
  4. In-table rows: vAlign. Questionnaire (sa=2.0) rows: numPr / ind.
"""
import json, math, zipfile, statistics
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET

POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
MATCH = json.load(open('/home/hatch/workspace/r49-scratch/r49d_match.json'))
TM = json.load(open('/home/hatch/workspace/r47-scratch/pom/tm_table3.json'))
DOCX = '/home/hatch/workspace/pom-analysis/Knowledge and Attitudes of Nurses Regarding Postoperative Pain Management at Omdurman Teaching Hospital, Sudan, 2026.docx'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
GRID = 0.12
GAP, UPM = 87, 2048

def dy0(r):
    return (r.get('dys') or [0.0])[0]

def size_of(r):
    s = r.get('size_ex')
    if s:
        return float(s)
    fz = r.get('first_sz')
    if fz:
        return float(fz) / 2.0
    return 14.0

# 1. styles
z = zipfile.ZipFile(DOCX)
styles = ET.fromstring(z.read('word/styles.xml'))
print('=== 1. styles.xml spacing / rPr ===')
for s in styles.findall(f'{W}style'):
    sid = s.get(f'{W}styleId')
    nm = s.find(f'{W}name')
    name = nm.get(f'{W}val') if nm is not None else sid
    pPr = s.find(f'{W}pPr')
    rPr = s.find(f'{W}rPr')
    bits = []
    if pPr is not None:
        sp = pPr.find(f'{W}spacing')
        if sp is not None:
            bits.append('spacing=' + ','.join(f'{a}={sp.get(W + a)}' for a in ('before', 'after', 'line', 'lineRule') if sp.get(W + a) is not None))
        jc = pPr.find(f'{W}jc')
        if jc is not None:
            bits.append('jc=' + str(jc.get(W + 'val')))
        ind = pPr.find(f'{W}ind')
        if ind is not None:
            bits.append('ind=' + ','.join(f'{a}={ind.get(W + a)}' for a in ('firstLine', 'left', 'right', 'hanging') if ind.get(W + a) is not None))
        ks = pPr.find(f'{W}keepNext')
        if ks is not None:
            bits.append('keepNext')
    if rPr is not None:
        sz = rPr.find(f'{W}sz')
        if sz is not None:
            bits.append('sz=' + str(sz.get(W + 'val')))
        rf = rPr.find(f'{W}rFonts')
        if rf is not None:
            bits.append('ascii=' + str(rf.get(W + 'ascii')))
        b = rPr.find(f'{W}b')
        if b is not None:
            bits.append('b')
    if bits:
        print(f'  {name} ({sid}): {"; ".join(bits)}')
print('  (styles with no spacing/rPr bits omitted)')

# 2. anchor analysis
anchor = {}
for t in TM:
    anchor[f"{t['page']}:{t['block']}"] = t
print('\n=== 2. Word_first - anchor_y ===')
vals = defaultdict(list)
for r in POM:
    t = anchor.get(f"{r['page']}:{r['block']}")
    if not t or t.get('anchor_y') is None:
        continue
    wf = r['v_ex'] - dy0(r)
    ay = float(t['anchor_y'])
    vals['bold' if r.get('bold_ex') else 'regular'].append(wf - ay)
    vals['all'].append(wf - ay)
    # also WC v - anchor_y
    vals[('wc', 'bold' if r.get('bold_ex') else 'regular')].append(r['v_ex'] - ay)
for k in sorted(vals, key=str):
    v = vals[k]
    print(f'  {str(k):>16}: n={len(v)} median={statistics.median(v):+.3f} mean={sum(v)/len(v):+.3f} std={statistics.pstdev(v):.3f} range {min(v):+.3f}..{max(v):+.3f}')
print('  WC asc_ex (14pt TNR) should be 13.070; pitch_ex 18.513.')
print('  asc_ex dist:', dict(sorted(Counter(round(r.get("asc_ex", 0), 3) for r in POM).items(), key=lambda kv: str(kv[0]))))
print('  pitch_ex dist:', dict(sorted(Counter(round(r.get("pitch_ex", 0), 3) for r in POM).items(), key=lambda kv: str(kv[0]))))

# 3. bold typo-asc test
def grid_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0

def nearest_grid(v):
    phi = grid_phase(v)
    return math.floor((v - phi) / GRID + 0.5) * GRID + phi

def word_first(r):
    return r['v_ex'] - dy0(r)

def gap2(sz):
    return GAP / UPM * sz / 2.0

TYPO_DIFF = 33  # regular 1420 - bold 1387
def pred_gap_boldtypo(r):
    g = gap2(size_of(r))
    if r.get('bold_ex'):
        g -= TYPO_DIFF / UPM * size_of(r)
    return r['v_ex'] - g

def rate(fn, label):
    ok = sum(1 for r in POM if abs(nearest_grid(fn(r)) - word_first(r)) <= 0.005)
    print(f'  {label}: {ok}/313 ({100.0*ok/313:.1f}%)')
    return ok

print('\n=== 3. Tm-exact with refined gap rules ===')
rate(lambda r: r['v_ex'] - gap2(size_of(r)), 'gap/2 all')
rate(lambda r: r['v_ex'] - (0.0 if r.get('bold_ex') else gap2(size_of(r))), 'gap/2 regular only')
rate(pred_gap_boldtypo, 'gap/2 - typoDiff(bold)')
rate(lambda r: r['v_ex'] - (gap2(size_of(r)) - (0.25 if r.get('bold_ex') else 0.0)), 'gap/2 - 0.25(bold)')
# residual after gap/2-typoDiff rule, by group
print('  residual dy0 - pred_offset, by group:')
groups = defaultdict(list)
for r in POM:
    off = gap2(size_of(r)) - (TYPO_DIFF / UPM * size_of(r) if r.get('bold_ex') else 0.0)
    groups['bold' if r.get('bold_ex') else 'regular'].append(dy0(r) - off)
    m = MATCH.get(f"{r['page']}:{r['block']}")
    if m and m['in_table']:
        groups['table'].append(dy0(r) - off)
    if r.get('sa') == 2.0 and not r.get('bold_ex'):
        groups['regular sa=2'].append(dy0(r) - off)
for k in sorted(groups):
    v = groups[k]
    print(f'    {k}: n={len(v)} median={statistics.median(v):+.3f} mean={sum(v)/len(v):+.3f} std={statistics.pstdev(v):.3f}')

# 4. table vAlign + questionnaire numPr/ind
print('\n=== 4. in-table rows: vAlign; sa=2 rows: numPr/ind ===')
tab = [(r, MATCH.get(f"{r['page']}:{r['block']}")) for r in POM if MATCH.get(f"{r['page']}:{r['block']}", {}).get('in_table')]
print(f'  in-table matched: {len(tab)}; vAlign={dict(Counter(m["vAlign"] for r, m in tab))}; '
      f'section={dict(Counter(m["section"] for r, m in tab))}; bold={dict(Counter(r.get("bold_ex") for r, m in tab))}')
for r, m in tab[:8]:
    print(f'    p{r["page"]} blk{r["block"]} dy0={dy0(r):+.3f} vAlign={m["vAlign"]} text={r.get("text","")[:40]!r}')
q = [(r, MATCH.get(f"{r['page']}:{r['block']}")) for r in POM if r.get('sa') == 2.0 and not r.get('bold_ex')]
print(f'  sa=2.0 regular: {len(q)}; numPr={dict(Counter(m["numPr"] if m else None for r, m in q))}; '
      f'ind_left={dict(Counter(m["ind_left"] if m else None for r, m in q))}; '
      f'ind_firstLine={dict(Counter(m["ind_firstLine"] if m else None for r, m in q))}; '
      f'section={dict(Counter(m["section"] if m else None for r, m in q))}')
for r, m in q[:5]:
    print(f'    p{r["page"]} blk{r["block"]} dy0={dy0(r):+.3f} text={r.get("text","")[:50]!r}')
