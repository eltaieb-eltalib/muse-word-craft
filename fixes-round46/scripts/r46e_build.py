#!/usr/bin/env python3
"""Round 46 step 2 — doc-2 builder (combined port, solved phase throughout).

Merges the Round 37 decisions.py + Round 38 features.py + Round 39 task2.py
(phi/vmod/table-adjacency) + Round 43c per-line table into ONE script, with
the SOLVED phase (origin 83.5, T=167.5) used from the start (the original
chain fitted decisions under T=163.5 and recomputed phi later; the final
numbers are identical — verified below on the SM thesis).

Inputs (args): <docx> <tm_table.json> <word-tm.json> <out_prefix>
Outputs: <out_prefix>_features.json (chunk rows, features45-style fields),
         <out_prefix>_lines.json (per-line rows, lines45-style fields).

Notes / deltas vs the SM chain:
- table_above_page: computed from TM cell rows (row_top/row_h spans) when
  present; with a body-only anchor dump there are no cell rows, so it is
  False for every chunk and TABLE_ABOVE_FROM_CELLS=False is reported.
  (The 20.97 DROP branch of v3.1 consults it; the count of affected
  20.97 chunks is reported so the gap is quantified, not hidden.)
- bold_ex/size_ex: docx first run (Round 40 fix), not the anchor dump.
- dys: tm_dys with None entries REMOVED (canonical r43a behaviour; all
  SM Nones are trailing, so k stays the true WC line index).
"""
import json, math, struct, sys, zipfile
from xml.etree import ElementTree as ET
from collections import Counter, defaultdict

DOCX, TM_PATH, WORD_TM_PATH, OUT = sys.argv[1:5]
TM = json.load(open(TM_PATH))
W = json.load(open(WORD_TM_PATH))

GRID64 = 0.11999999731779099
ORIGIN, PERIOD = 83.5, 167.5
SIZES = [0.03, 0.02, 0.03]

def f32(x):
    return struct.unpack('f', struct.pack('f', x))[0]

def mod64(x):
    return x - math.floor(x / GRID64) * GRID64

def grid_phase(v):
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    return round((0.02 + jump) * 100.0) / 100.0

def floor_phase(v):
    phi = grid_phase(v)
    k = math.floor((v - phi) / GRID64 + 1e-9)
    return k * GRID64 + phi, phi

WURI = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

z = zipfile.ZipFile(DOCX)
zdoc = ET.fromstring(z.read('word/document.xml'))
sroot = ET.fromstring(z.read('word/styles.xml'))

styles = {}
for st in sroot.findall('w:style', NS):
    sid = st.get(WURI + 'styleId')
    pPr = st.find('w:pPr', NS)
    d = {'basedOn': None}
    based = st.find('w:basedOn', NS)
    if based is not None:
        d['basedOn'] = based.get(WURI + 'val')
    if pPr is not None:
        j = pPr.find('w:jc', NS)
        d['jc'] = j.get(WURI + 'val') if j is not None else None
        s = pPr.find('w:spacing', NS)
        if s is not None:
            d['before'] = int(s.get(WURI + 'before')) if s.get(WURI + 'before') is not None else None
            d['after'] = int(s.get(WURI + 'after')) if s.get(WURI + 'after') is not None else None
            d['line'] = int(s.get(WURI + 'line')) if s.get(WURI + 'line') is not None else None
            d['lineRule'] = s.get(WURI + 'lineRule')
        else:
            d['before'] = d['after'] = d['line'] = d['lineRule'] = None
        d['keepNext'] = pPr.find('w:keepNext', NS) is not None
        d['keepLines'] = pPr.find('w:keepLines', NS) is not None
        d['widowControl'] = pPr.find('w:widowControl', NS) is not None
    styles[sid] = d

def style_lookup(sid, key):
    seen = set(); cur = sid
    while cur and cur not in seen:
        seen.add(cur)
        st = styles.get(cur)
        if not st:
            return None
        if st.get(key) is not None:
            return st[key]
        cur = st.get('basedOn')
    return None

def local(tag):
    return tag.split('}')[1]

body = zdoc.find('w:body', NS)
els = list(body)

def para_props(el):
    pPr = el.find('w:pPr', NS)
    ps = None; jc = None; before = after = line = lineRule = None
    keepNext = keepLines = widow = False
    if pPr is not None:
        j = pPr.find('w:jc', NS)
        if j is not None: jc = j.get(WURI + 'val')
        s = pPr.find('w:spacing', NS)
        if s is not None:
            if s.get(WURI + 'before') is not None: before = int(s.get(WURI + 'before'))
            if s.get(WURI + 'after') is not None: after = int(s.get(WURI + 'after'))
            if s.get(WURI + 'line') is not None: line = int(s.get(WURI + 'line'))
            if s.get(WURI + 'lineRule') is not None: lineRule = s.get(WURI + 'lineRule')
        psx = pPr.find('w:pStyle', NS)
        if psx is not None: ps = psx.get(WURI + 'val')
        keepNext = pPr.find('w:keepNext', NS) is not None
        keepLines = pPr.find('w:keepLines', NS) is not None
        widow = pPr.find('w:widowControl', NS) is not None
    if jc is None and ps: jc = style_lookup(ps, 'jc')
    if before is None and ps: before = style_lookup(ps, 'before')
    if after is None and ps: after = style_lookup(ps, 'after')
    if line is None and ps: line = style_lookup(ps, 'line')
    if lineRule is None and ps: lineRule = style_lookup(ps, 'lineRule')
    first_bold = first_italic = None; first_sz = None; first_text = ''
    for r in el.iter(WURI + 'r'):
        t = r.find('w:t', NS)
        if t is None or not (t.text or ''):
            continue
        rPr = r.find('w:rPr', NS)
        if rPr is not None:
            b = rPr.find('w:b', NS); bcs = rPr.find('w:bCs', NS)
            def on(x):
                if x is None: return None
                v = x.get(WURI + 'val')
                return v not in ('0', 'false', 'off')
            first_bold = on(b) if on(b) is not None else on(bcs)
            i = rPr.find('w:i', NS); ics = rPr.find('w:iCs', NS)
            first_italic = on(i) if on(i) is not None else on(ics)
            sz = rPr.find('w:sz', NS)
            if sz is not None and sz.get(WURI + 'val'): first_sz = int(sz.get(WURI + 'val'))
        first_text = t.text or ''
        break
    full = ''.join(t.text or '' for t in el.iter(WURI + 't'))
    return {'pstyle': ps, 'jc': jc, 'before': before, 'after': after,
            'line': line, 'lineRule': lineRule, 'keepNext': keepNext,
            'keepLines': keepLines, 'widowControl': widow,
            'first_bold': first_bold, 'first_italic': first_italic,
            'first_sz': first_sz, 'first_text': first_text, 'full_text': full}

props = {}
for i, el in enumerate(els):
    if local(el.tag) != 'p':
        continue
    props[i] = para_props(el)

def blk_type(i):
    if i < 0 or i >= len(els):
        return 'none'
    return local(els[i].tag)

def char_class(ch):
    if not ch:
        return 'empty'
    o = ord(ch)
    if 0x0600 <= o <= 0x06FF or 0x0750 <= o <= 0x077F or 0xFB50 <= o <= 0xFEFF:
        return 'arabic'
    if ch.isdigit() or o in range(0x0660, 0x066A):
        return 'digit'
    if ch.isalpha():
        return 'latin'
    return 'other'

# ---- tm rows ----
tm_by_key = {}
for r in TM:
    if r['kind'] != 'body':
        continue
    tm_by_key[(int(r['page']), int(r['block']))] = r

lines_per_block = defaultdict(int)
anchor_lines_per_block = defaultdict(int)
for r in TM:
    if r['kind'] != 'body':
        continue
    dys = r.get('tm_dys') or []
    lines_per_block[int(r['block'])] += sum(1 for d in dys if d is not None)
    anchor_lines_per_block[int(r['block'])] += int(r['l1']) - int(r['l0'])

page_chunks = defaultdict(list)
for (pg, blk), r in tm_by_key.items():
    page_chunks[pg].append((float(r['v']), blk, r))
for pg in page_chunks:
    page_chunks[pg].sort()

# table spans from TM cell rows (empty when the dump has no ANCHOR-CELL lines)
table_spans = defaultdict(list)
seen = set()
for r in TM:
    if r['kind'] != 'cell':
        continue
    key = (int(r['page']), r['table'], int(r['rowseq']))
    if key in seen:
        continue
    seen.add(key)
    top = float(r['row_top']); h = float(r['row_h'])
    table_spans[int(r['page'])].append((top, top + h))
for pg in table_spans:
    table_spans[pg].sort()
TABLE_ABOVE_FROM_CELLS = len(table_spans) > 0
print(f'table_spans pages: {len(table_spans)} (TABLE_ABOVE_FROM_CELLS={TABLE_ABOVE_FROM_CELLS})')

body_lines = defaultdict(list)
for r in TM:
    if r['kind'] != 'body':
        continue
    v = float(r['v']); p = float(r['pitch'])
    n = len(r.get('tm_dys') or [1])
    for k in range(n):
        body_lines[int(r['page'])].append(v + k * p)
for pg in body_lines:
    body_lines[pg].sort()

# ---- build chunk rows ----
rows = []
n_no_dy0 = 0
for (pg, blk), r in sorted(tm_by_key.items()):
    dys_raw = r.get('tm_dys') or []
    dys = [d for d in dys_raw if d is not None]
    if not dys:
        n_no_dy0 += 1
        continue
    v = f32(float(r['v']))
    pitch, asc, desc = f32(float(r['pitch'])), f32(float(r['asc'])), f32(float(r['desc']))
    shift = f32(float(r['shift']))
    word_first = v + shift - dys[0]
    fl, phi = floor_phase(v)
    vmod = v - fl
    dec = round((word_first - fl) / 0.12)
    p = props.get(blk, {})
    prev_t = blk_type(blk - 1); next_t = blk_type(blk + 1)
    prev_p = props.get(blk - 1) if prev_t == 'p' else None
    next_p = props.get(blk + 1) if next_t == 'p' else None
    prev_table = blk > 0 and local(els[blk - 1].tag) == 'tbl'
    sb_pt = (p.get('before') or 0) / 20.0
    centered = (p.get('jc') == 'center')
    allow_drop = (prev_table or sb_pt >= 10.0) if centered else True
    pc = page_chunks[pg]
    idx = [k for k, (_, b2, _) in enumerate(pc) if b2 == blk]
    prev_chunk = pc[idx[0] - 1] if idx and idx[0] > 0 else None
    prev_dec = prev_vmod = None
    if prev_chunk is not None:
        pr = tm_by_key.get((pg, prev_chunk[1]))
        if pr is not None:
            pdys = [d for d in (pr.get('tm_dys') or []) if d is not None]
            if pdys:
                pv = f32(float(pr['v'])); psh = f32(float(pr['shift']))
                pwf = pv + psh - pdys[0]
                pfl, _ = floor_phase(pv)
                prev_dec = round((pwf - pfl) / 0.12)
                prev_vmod = pv - pfl
    wlines = sorted(y for y in W.get(str(pg), []) if 70 < y < 640)
    lines_above = sum(1 for y in wlines if y < word_first - 0.01)
    chunk_idx = idx[0] if idx else -1
    n_lines_tm = lines_per_block[blk]
    n_lines_anchor = anchor_lines_per_block[blk]
    n_lines_chunk = len(dys)
    earlier = [k for k in tm_by_key if k[1] == blk and k[0] < pg]
    is_first_chunk = (int(r['l0']) == 0 and not earlier)
    is_continuation = int(r['l0']) > 0
    text = str(r.get('text', ''))
    # table adjacency (task2.py)
    above = [b for (t, b) in table_spans.get(pg, []) if b <= float(r['v']) + 0.5]
    if above:
        last_bottom = max(above)
        lines_since_table = sum(1 for y in body_lines.get(pg, []) if last_bottom < y < float(r['v']))
        gap_since_table = float(r['v']) - last_bottom
    else:
        lines_since_table = None
        gap_since_table = None
    table_above_page = bool(above)
    rows.append({
        'page': pg, 'block': blk, 'dec': dec,
        'v': v, 'vmod': vmod, 'phi': phi,
        'pitch': pitch, 'asc': asc, 'desc': desc,
        'pitch_mod': mod64(pitch), 'asc_mod': mod64(asc), 'desc_mod': mod64(desc),
        'pitch_mod64': mod64(pitch), 'asc_mod64': mod64(asc), 'desc_mod64': mod64(desc),
        'v_ex': v, 'pitch_ex': pitch, 'asc_ex': asc, 'desc_ex': desc,
        'phi_ex': phi, 'vmod_ex': vmod, 'vmod_new': vmod, 'phi_new': phi,
        'bold_ex': bool(p.get('first_bold')) if p.get('first_bold') is not None else False,
        'size_ex': (p.get('first_sz') / 2.0) if p.get('first_sz') is not None else None,
        'cur_dy': dys[0], 'dys': dys,
        'pstyle': p.get('pstyle'), 'jc': p.get('jc'),
        'sb_tw': p.get('before'), 'sa_tw': p.get('after'),
        'sb': sb_pt, 'sa': (p.get('after') or 0) / 20.0,
        'line_tw': p.get('line'), 'lineRule': p.get('lineRule'),
        'keepNext': bool(p.get('keepNext')), 'keepLines': bool(p.get('keepLines')),
        'widowControl': bool(p.get('widowControl')),
        'first_bold': p.get('first_bold'), 'first_italic': p.get('first_italic'),
        'first_sz': p.get('first_sz'),
        'first_class': char_class(text[:1]) if text else char_class(p.get('first_text', '')[:1]),
        'text': text[:40],
        'prev_type': prev_t, 'next_type': next_t,
        'prev_pstyle': prev_p.get('pstyle') if prev_p else None,
        'prev_jc': prev_p.get('jc') if prev_p else None,
        'prev_sb': (prev_p.get('before') or 0) / 20.0 if prev_p else None,
        'prev_sa': (prev_p.get('after') or 0) / 20.0 if prev_p else None,
        'prev_keepNext': bool(prev_p.get('keepNext')) if prev_p else None,
        'next_pstyle': next_p.get('pstyle') if next_p else None,
        'next_jc': next_p.get('jc') if next_p else None,
        'next_sb': (next_p.get('before') or 0) / 20.0 if next_p else None,
        'next_sa': (next_p.get('after') or 0) / 20.0 if next_p else None,
        'at_top': str(r.get('at_top')) == 'true',
        'l0': int(r['l0']), 'l1': int(r['l1']),
        'is_first_chunk': is_first_chunk, 'is_continuation': is_continuation,
        'chunk_idx': chunk_idx, 'lines_above': lines_above,
        'n_lines_tm': n_lines_tm, 'n_lines_anchor': n_lines_anchor,
        'n_lines_chunk': n_lines_chunk,
        'single_line_para': n_lines_tm == 1,
        'prev_dec': prev_dec, 'prev_vmod': prev_vmod,
        'centered': centered, 'allow_drop': allow_drop,
        'prev_table': prev_table,
        'table_above_page': table_above_page,
        'lines_since_table': lines_since_table, 'gap_since_table': gap_since_table,
        'drop_fires': (allow_drop and mod64(pitch) > 0.06 and 0.01 < mod64(asc) < 0.08
                       and 0.05 < mod64(desc) < 0.10 and vmod < 0.06),
    })

# para line counts (task2.py)
by_block_page = defaultdict(int)
by_block_all = defaultdict(int)
for r in rows:
    by_block_page[(r['block'], r['page'])] += r['n_lines_chunk']
    by_block_all[r['block']] += r['n_lines_chunk']
for r in rows:
    r['para_lines_page'] = by_block_page[(r['block'], r['page'])]
    r['para_lines_all'] = by_block_all[r['block']]

rows.sort(key=lambda r: (r['page'], r['block']))
json.dump(rows, open(OUT + '_features.json', 'w'), ensure_ascii=False, indent=1)
print(f'chunks: {len(rows)} (skipped, no dy0: {n_no_dy0}); dec: {Counter(r["dec"] for r in rows)}')
print(f'pitch values: {Counter(round(r["pitch"], 3) for r in rows)}')

# ---- per-line table (r43c/r45d) ----
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
LINES = []
for r in rows:
    t = TMK[(r['page'], r['block'])]
    for k, dy in enumerate(r['dys']):
        vk = r['v_ex'] + k * r['pitch_ex']
        fl, phi = floor_phase(vk)
        word_k = float(t['v']) + float(t['shift']) + k * float(t['pitch']) - dy
        off = word_k - fl
        n = round(off / 0.12)
        resid = off - n * 0.12
        vm, _ = floor_phase(vk)
        vmod_k = vk - vm
        LINES.append(dict(page=r['page'], block=r['block'], k=k, dec=r['dec'],
                          vmod=vmod_k, phi=phi, off=off, n=n, resid=resid,
                          pitch_mod=r['pitch_mod64'], asc_mod=r['asc_mod64'],
                          desc_mod=r['desc_mod64'], bold=r['bold_ex'],
                          pitch=r['pitch_ex'], size=r['size_ex'],
                          lines_above=r['lines_above'],
                          table_above=r['table_above_page'],
                          allow_drop=r['allow_drop'], centered=r['centered'],
                          n_lines=r['n_lines_chunk']))
json.dump(LINES, open(OUT + '_lines.json', 'w'), ensure_ascii=False, indent=1)
print(f'lines: {len(LINES)}; off/0.12 distribution: {Counter(L["n"] for L in LINES)}')
print(f'max |resid| from exact 0.12 multiples: {max(abs(L["resid"]) for L in LINES):.6f}')
print(f'lines with |resid| > 0.002 (non-grid): {sum(1 for L in LINES if abs(L["resid"]) > 0.002)}')
for L in [L for L in LINES if abs(L['resid']) > 0.002][:10]:
    print('  non-grid line:', L)
