#!/usr/bin/env python3
"""Round 43 — new-feature discriminator research for blk191 / blk272 / +2s.

Inputs (all on disk, no VM):
  r42-scratch/exact42.json   (275 chunks, exact first-baseline features)
  r34-scratch/tm_table.json  (per-chunk tm_dys: WC-rendered minus Word Tm
                              baseline per line, 3-decimal; Word Tm itself
                              is 2-decimal in the PDF, so each dy is +/-0.005
                              and dy differences are +/-0.01)
  r34-scratch/word-tm.json, wc-tm.json (per-page baseline lists, 2-dec)
  comparison-baseline/word-bbox.xml (Word PDF per-word ink boxes)

New features per chunk:
  (a) later-line: dy1/dy2/dy_last, drift=dy_last-dy0, slope, step12/step23,
      maxdev, later_mean-dy0
  (b) following chunk (same page, next in block order): next_dec, next_vmod,
      next_phi, next_drop_fires, next_dy0, next_dy0 - this dy_last
  (c) cumulative drift: cum_dy (dy0 minus page-first body line dy0),
      cum_intra (sum of intra-chunk dy steps before this chunk),
      cum_abs_intra, n_lines_before, drift_since_jump (phase jumps at
      y=251.00/418.53/586.05), residual r = word_first - floor_phase(v)
      - dec*0.12 (Word's grid residual after removing its own decision)
  (d) paragraph-internal position: line_idx_in_para (sum of n_lines_chunk
      of earlier chunks of the same paragraph), pos_frac, lines remaining,
      is_last_chunk_of_para
  (e) first-line content (Word side, bbox words near predicted ink top):
      first/last logical glyph class, word count, starts/ends with digit,
      starts with bullet, contains digit

Cohorts (Round 41/42 definitions, reused verbatim):
  R1: bold & vmod_ex>0.0325 & (phi_ex>0.035 | la_ex<=1); TP=51 (dec=+1),
      FP5 = dec 0 (blk1,44,191,247,267), FP+2 = dec+2 (blk4,10,184,186)
  Group-B: pitch~20.970 & solved-phase DROP fires: 32 (16 true dec=-1,
      16 false); G1-edge n=8 (no table above, lines_above>=8)
  +2 headings: 6 chunks dec=+2
"""
import json, math, re, itertools
from collections import Counter, defaultdict

EX = json.load(open('/home/hatch/workspace/r42-scratch/exact42.json'))
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
BY = {r['block']: r for r in EX}
ORDER = {(r['page'], r['block']): i for i, r in enumerate(EX)}
GRID64 = 0.11999999731779099

def r1(r):
    return r['bold_ex'] and r['vmod_ex'] > 0.0325 and (r['phi_ex'] > 0.035 or r['la_ex'] <= 1)

def drop_fires_solved(r):
    return (r['pitch_mod32'] > 0.06 and 0.01 < r['asc_mod32'] < 0.08
            and 0.05 < r['desc_mod32'] < 0.10 and r['vmod_ex'] < 0.06)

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
    return k * GRID64 + phi

# ------------------------------------------------------------ (a) later-line
for r in EX:
    t = TMK[(r['page'], r['block'])]
    dys = [d for d in (t.get('tm_dys') or []) if d is not None]
    r['dys'] = dys
    r['dy0'] = dys[0] if dys else None
    r['dy1'] = dys[1] if len(dys) > 1 else None
    r['dy2'] = dys[2] if len(dys) > 2 else None
    r['dy_last'] = dys[-1] if dys else None
    r['n_dys'] = len(dys)
    if len(dys) >= 2:
        r['drift'] = dys[-1] - dys[0]
        r['slope'] = (dys[-1] - dys[0]) / (len(dys) - 1)
        r['step12'] = dys[1] - dys[0]
        r['maxdev'] = max(abs(d - dys[0]) for d in dys)
        r['later_mean_minus_dy0'] = sum(dys[1:]) / (len(dys) - 1) - dys[0]
    else:
        r['drift'] = r['slope'] = r['step12'] = r['maxdev'] = None
        r['later_mean_minus_dy0'] = None
    r['step23'] = (dys[2] - dys[1]) if len(dys) >= 3 else None
    # Word offset from WC's UNSHIFTED ideal baseline, per line (shift - dy)
    sh = float(t['shift'])
    r['shift'] = sh
    r['woff0'] = sh - dys[0] if dys else None   # Word first baseline minus v
    # grid residual after removing Word's own decision
    r['resid'] = (r['woff0'] + r['v_ex'] - floor_phase(r['v_ex'])
                  - r['dec'] * 0.12) if dys else None

# ------------------------------------------------------------ (b) following chunk
by_page = defaultdict(list)
for r in EX:
    by_page[r['page']].append(r)
for pg, lst in by_page.items():
    lst.sort(key=lambda x: x['block'])
    for i, r in enumerate(lst):
        nxt = lst[i + 1] if i + 1 < len(lst) else None
        if nxt is None:
            r['next_dec'] = r['next_vmod'] = r['next_phi'] = None
            r['next_drop'] = None
            r['next_dy0'] = r['next_dy_jump'] = None
            r['next_nlines'] = None
        else:
            r['next_dec'] = nxt['dec']
            r['next_vmod'] = nxt['vmod_ex']
            r['next_phi'] = nxt['phi_ex']
            r['next_drop'] = drop_fires_solved(nxt)
            r['next_dy0'] = nxt['dy0']
            r['next_nlines'] = nxt['n_lines_chunk']
            r['next_dy_jump'] = (nxt['dy0'] - r['dy_last']
                                 if r['dy_last'] is not None and nxt['dy0'] is not None else None)

# ------------------------------------------------------------ (c) cumulative drift
# Page body-line sequence: all tm_table body rows in (page, block) order,
# each expanded to its matched lines with dy values.
body_rows = [t for t in TM if t['kind'] == 'body']
body_rows.sort(key=lambda t: (int(t['page']), int(t['block'])))
page_lines = defaultdict(list)   # page -> [(block, k, dy, v_line, chunk)]
for t in body_rows:
    pg = int(t['page']); blk = int(t['block'])
    v = float(t['v']); sh = float(t['shift']); p = float(t['pitch'])
    dys = [d for d in (t.get('tm_dys') or []) if d is not None]
    for k, dy in enumerate(dys):
        page_lines[pg].append((blk, k, dy, v + sh + k * p, v + k * p))
for pg, lines in page_lines.items():
    # cumulative intra-chunk drift: sum of (dy[k+1]-dy[k]) over steps strictly
    # before a chunk's first line; cum_dy: dy0(chunk) - dy0(first line on page)
    cum_intra = 0.0; cum_abs = 0.0; n_before = 0
    first_dy0 = None
    seen_chunks = set()
    chunk_first = {}
    for blk, k, dy, vline, videal in lines:
        if blk not in seen_chunks:
            seen_chunks.add(blk)
            chunk_first[blk] = (cum_intra, cum_abs, n_before, first_dy0)
        # intra-chunk step to the next line of the same chunk is added after
        # processing this line (handled by peeking at next line below)
    # second pass: walk lines in order, accumulating steps between consecutive
    # lines of the SAME chunk only
    cum_intra = 0.0; cum_abs = 0.0; n_before = 0
    first_dy0 = lines[0][2] if lines else None
    prev = None
    for blk, k, dy, vline, videal in lines:
        if blk not in chunk_first:
            chunk_first[blk] = (cum_intra, cum_abs, n_before, first_dy0)
        elif prev is not None and prev[0] == blk:
            step = dy - prev[2]
            cum_intra += step; cum_abs += abs(step)
        if prev is not None and prev[0] == blk:
            pass
        n_before += 1
        prev = (blk, k, dy)
    # NOTE: the loop above records chunk_first at first sight, but cum values
    # must be the values BEFORE the chunk's first line; fix by recomputing:
    cum_intra = 0.0; cum_abs = 0.0; n_before = 0
    first_dy0 = lines[0][2] if lines else None
    prev = None
    for blk, k, dy, vline, videal in lines:
        if k == 0:
            chunk_first[blk] = (cum_intra, cum_abs, n_before, first_dy0)
        if prev is not None and prev[0] == blk and prev[1] == k - 1:
            step = dy - prev[2]
            cum_intra += step; cum_abs += abs(step)
        n_before += 1
        prev = (blk, k, dy)
    page_lines[pg] = (lines, chunk_first)

JUMPS = [251.00, 418.53, 586.05]
for r in EX:
    lines, cf = page_lines[r['page']]
    ci, ca, nb, fdy0 = cf.get(r['block'], (None, None, None, None))
    r['cum_dy'] = (r['dy0'] - fdy0) if (r['dy0'] is not None and fdy0 is not None) else None
    r['cum_intra'] = ci; r['cum_abs_intra'] = ca; r['n_lines_before'] = nb
    # drift since last phase jump: dy0(chunk) - dy0(first body line after the
    # last jump at or below the chunk's v). Jump crossings use WC ideal v.
    v = r['v_ex']
    last_jump = max([j for j in JUMPS if j <= v], default=None)
    if last_jump is None:
        r['drift_since_jump'] = r['cum_dy']
        r['lines_since_jump'] = nb
    else:
        # first body line with ideal baseline >= last_jump
        ref = None; ref_n = None
        for i, (blk, k, dy, vline, videal) in enumerate(lines):
            if videal >= last_jump - 1e-9:
                ref = dy; ref_n = i; break
        r['drift_since_jump'] = (r['dy0'] - ref) if (r['dy0'] is not None and ref is not None) else None
        r['lines_since_jump'] = (nb - ref_n) if ref_n is not None else None

# ------------------------------------------------------------ (d) paragraph position
# Paragraph groups: consecutive chunks where later ones have is_continuation.
idx = 0
groups = []
cur = [EX[0]]
for r in EX[1:]:
    if r['is_continuation']:
        cur.append(r)
    else:
        groups.append(cur); cur = [r]
groups.append(cur)
print(f'paragraph groups: {len(groups)}; multi-chunk groups: '
      f'{sum(1 for g in groups if len(g) > 1)}')
for g in groups:
    acc = 0
    for r in g:
        r['line_idx_in_para'] = acc
        acc += r['n_lines_chunk']
    total = g[0]['para_lines_all']
    for r in g:
        r['pos_frac'] = r['line_idx_in_para'] / total if total else 0.0
        r['lines_remaining'] = total - (r['line_idx_in_para'] + r['n_lines_chunk'])
        r['is_last_chunk_of_para'] = (r['line_idx_in_para'] + r['n_lines_chunk'] >= total)

# ------------------------------------------------------------ (e) first-line content (Word bbox)
def parse_bbox(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    pages = re.split(r'<page ', txt)[1:]
    out = {}
    for i, pg in enumerate(pages, start=1):
        words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pg)
        out[i] = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in words]
    return out
WB = parse_bbox('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/comparison-baseline/word-bbox.xml')

AR = set(range(0x0600, 0x0700)) | set(range(0xFB50, 0xFE00)) | set(range(0xFE70, 0xFF00))
def cls(ch):
    o = ord(ch)
    if o in AR: return 'arabic'
    if ch.isdigit() or o in range(0x0660, 0x066A) or o in range(0x06F0, 0x06FA): return 'digit'
    if ch.isalpha(): return 'latin'
    return 'other'

def line_words(r):
    """Words on the chunk's first Word line: nearest bbox words to predicted ink top."""
    t = TMK[(r['page'], r['block'])]
    if r['dy0'] is None: return []
    pred_ink = (float(t['v']) + float(t['shift']) - r['dy0']) - r['asc_ex']
    near = [w for w in WB[r['page']] if abs(w[1] - pred_ink) < 2.5]
    near.sort(key=lambda w: -w[0])  # rightmost first (logical first for RTL)
    return near

fails = 0
for r in EX:
    ws = line_words(r)
    if not ws:
        fails += 1
        r['line1_nwords'] = 0; r['line1_first_cls'] = None; r['line1_last_cls'] = None
        r['line1_first_word'] = None; r['line1_last_word'] = None
        r['line1_has_digit'] = None; r['line1_starts_bullet'] = None
        continue
    # direction: RTL if the rightmost word has Arabic letters
    rtl = any(ord(c) in AR for c in ws[0][4])
    if rtl:
        first_w, last_w = ws[0][4], ws[-1][4]
        first_ch = first_w[::-1][0] if first_w else ''
        last_ch = last_w[::-1][-1] if last_w else ''
    else:
        first_w, last_w = ws[-1][4], ws[0][4]
        first_ch = first_w[0] if first_w else ''
        last_ch = last_w[-1] if last_w else ''
    r['line1_nwords'] = len(ws)
    r['line1_first_cls'] = cls(first_ch) if first_ch else None
    r['line1_last_cls'] = cls(last_ch) if last_ch else None
    r['line1_first_word'] = first_w
    r['line1_last_word'] = last_w
    r['line1_has_digit'] = any(any(c.isdigit() for c in w[4]) for w in ws)
    r['line1_starts_bullet'] = (first_ch == '•')
    r['line1_first_ch'] = first_ch
    r['line1_last_ch'] = last_ch
print(f'first-line mapping failures (no bbox words near predicted ink top): {fails}/275')

json.dump(EX, open('/home/hatch/workspace/r45-scratch/features45.json', 'w'),
          ensure_ascii=False, indent=1)
print('wrote features45.json')

# ============================================================ confusion tests
def best_threshold(pos_vals, neg_vals):
    """Best single threshold either direction; returns (errors, desc, margin)."""
    pv = sorted(v for v in pos_vals if v is not None)
    nv = sorted(v for v in neg_vals if v is not None)
    if not pv or not nv: return (None, None, None)
    cands = sorted(set(pv + nv))
    best = (10**9, None, None)
    for t in cands:
        # pos <= t, neg > t
        e1 = sum(1 for v in pv if v > t) + sum(1 for v in nv if v <= t)
        # pos >= t, neg < t
        e2 = sum(1 for v in pv if v < t) + sum(1 for v in nv if v >= t)
        for e, d in ((e1, f'pos<={t:.4f}'), (e2, f'pos>={t:.4f}')):
            if e < best[0]:
                best = (e, d, None)
    # margin: for the best split, gap between nearest pos/neg across it
    e, d, _ = best
    t = float(d.split('<=')[1]) if '<=' in d else float(d.split('>=')[1])
    if '<=' in d:
        above = [v for v in nv if v > t]; below = [v for v in pv if v <= t]
        margin = (min(above) - max(below)) if above and below else None
    else:
        below = [v for v in nv if v < t]; above = [v for v in pv if v >= t]
        margin = (min(above) - max(below)) if above and below else None
    return (e, d, margin)

def report(title, pos, neg, keys, pos_label='POS', neg_label='NEG'):
    print(f'\n=== {title} ({pos_label} n={len(pos)}, {neg_label} n={len(neg)}) ===')
    for k in keys:
        pv = [r[k] for r in pos]; nv = [r[k] for r in neg]
        e, d, m = best_threshold(pv, nv)
        if e is None:
            print(f'  {k:24s} no data')
            continue
        flag = '  <<<< 0-ERROR' if e == 0 else ''
        print(f'  {k:24s} best_err={e:2d}  {d}  margin={m if m is None else round(m, 6)}{flag}')

TP = [r for r in EX if r1(r) and r['dec'] == 1]
FP5 = [r for r in EX if r1(r) and r['dec'] == 0]
FP2 = [r for r in EX if r1(r) and r['dec'] == 2]
GB = [r for r in EX if abs(r['pitch_ex'] - 20.970) < 0.01 and drop_fires_solved(r)]
GBT = [r for r in GB if r['dec'] == -1]
GBF = [r for r in GB if r['dec'] != -1]
GBF_NC = [r for r in GBF if r['allow_drop']]   # non-centered false drops
EDGE = [r for r in GB if not r['table_above_page'] and r['lines_above'] >= 8]
EDGE_T = [r for r in EDGE if r['dec'] == -1]
EDGE_F = [r for r in EDGE if r['dec'] != -1]
PLUS2 = [r for r in EX if r['dec'] == 2]
CEIL1 = [r for r in EX if r['dec'] == 1]
FLR0 = [r for r in EX if r['dec'] == 0]
print(f'\ncohorts: TP={len(TP)} FP5={[r["block"] for r in FP5]} FP+2={[r["block"] for r in FP2]}')
print(f'Group-B: {len(GB)} true={len(GBT)} false={len(GBF)} false-noncentered={len(GBF_NC)}')
print(f'G1-edge: {len(EDGE)} true={[r["block"] for r in EDGE_T]} false={[r["block"] for r in EDGE_F]}')
print(f'+2: {[r["block"] for r in PLUS2]}')

NEW_NUM = ['dy0', 'dy1', 'dy2', 'dy_last', 'drift', 'slope', 'step12', 'step23',
           'maxdev', 'later_mean_minus_dy0', 'woff0', 'resid',
           'next_vmod', 'next_phi', 'next_dy0', 'next_dy_jump',
           'cum_dy', 'cum_intra', 'cum_abs_intra', 'n_lines_before',
           'drift_since_jump', 'lines_since_jump',
           'line_idx_in_para', 'pos_frac', 'lines_remaining', 'line1_nwords']
B191 = BY[191]; B272 = BY[272]
print(f'\n--- blk191 new-feature values ---')
for k in NEW_NUM:
    print(f'  {k:24s} {B191[k]}')
print(f'--- blk191 next-chunk: dec={B191["next_dec"]} vmod={B191["next_vmod"]} phi={B191["next_phi"]} drop={B191["next_drop"]} dy0={B191["next_dy0"]}')
print(f'--- blk272 new-feature values ---')
for k in NEW_NUM:
    print(f'  {k:24s} {B272[k]}')
print(f'--- blk272 next-chunk: dec={B272["next_dec"]} vmod={B272["next_vmod"]} phi={B272["next_phi"]} drop={B272["next_drop"]} dy0={B272["next_dy0"]}')

report('blk191 (POS) vs 51 R1 TPs (NEG): exclude-191 gates, 0 NEG lost required',
       [B191], TP, NEW_NUM, 'blk191', 'TP')
report('blk272 (POS) vs 16 Group-B false drops (NEG)',
       [B272], GBF, NEW_NUM, 'blk272', 'GB-false')
report('blk272 (POS) vs 11 non-centered Group-B false drops (NEG)',
       [B272], GBF_NC, NEW_NUM, 'blk272', 'GB-false-nc')
report('blk272 (POS) vs 7 G1-edge false drops (NEG)',
       [B272], EDGE_F, NEW_NUM, 'blk272', 'edge-false')
report('Group-B true (POS,16) vs false (NEG,16): does any new feature separate the groups?',
       GBT, GBF, NEW_NUM, 'GB-true', 'GB-false')
report('+2 (POS,6) vs +1 ceilings (NEG,64)',
       PLUS2, CEIL1, NEW_NUM, '+2', '+1')
report('+2 (POS,6) vs 0 floors (NEG,146)',
       PLUS2, FLR0, NEW_NUM, '+2', '0')

# (b) categorical: next_dec distributions
print('\n=== (b) following-chunk decision: distributions ===')
print('TP ceilings: next_dec =', Counter(r['next_dec'] for r in TP))
print('blk191: next_dec =', B191['next_dec'])
print('FP5: next_dec =', Counter(r['next_dec'] for r in FP5))
print('GB true: next_dec =', Counter(r['next_dec'] for r in GBT))
print('GB false: next_dec =', Counter(r['next_dec'] for r in GBF))
print('blk272: next_dec =', B272['next_dec'])
print('+2: next_dec =', Counter(r['next_dec'] for r in PLUS2))
print('+1: next_dec =', Counter(r['next_dec'] for r in CEIL1))
print('0: next_dec =', Counter(r['next_dec'] for r in FLR0))

# (e) categorical: first-line classes
print('\n=== (e) first-line content: class distributions ===')
for name, rs in [('TP', TP), ('FP5', FP5), ('GB-true', GBT), ('GB-false', GBF),
                 ('+2', PLUS2), ('+1', CEIL1), ('0', FLR0)]:
    print(f'{name:9s} first_cls={Counter(r["line1_first_cls"] for r in rs)} '
          f'last_cls={Counter(r["line1_last_cls"] for r in rs)} '
          f'starts_bullet={sum(1 for r in rs if r["line1_starts_bullet"])} '
          f'has_digit={sum(1 for r in rs if r["line1_has_digit"])}')
print('blk191 first/last:', repr(B191.get('line1_first_word')), repr(B191.get('line1_last_word')),
      'nwords', B191['line1_nwords'], 'first_ch', repr(B191.get('line1_first_ch')), 'last_ch', repr(B191.get('line1_last_ch')))
print('blk272 first/last:', repr(B272.get('line1_first_word')), repr(B272.get('line1_last_word')),
      'nwords', B272['line1_nwords'], 'first_ch', repr(B272.get('line1_first_ch')), 'last_ch', repr(B272.get('line1_last_ch')))
print('blk260 first/last:', repr(BY[260].get('line1_first_word')), repr(BY[260].get('line1_last_word')),
      'nwords', BY[260]['line1_nwords'])

# (d) paragraph position values for the targets
print('\n=== (d) paragraph-internal position ===')
for b in (191, 192, 272, 260, 4, 10, 182, 184, 186, 193):
    r = BY[b]
    print(f'blk{b:3d} p{r["page"]:3d} dec={r["dec"]:+d} line_idx_in_para={r["line_idx_in_para"]} '
          f'pos_frac={r["pos_frac"]:.3f} para_lines_all={r["para_lines_all"]} '
          f'n_lines_chunk={r["n_lines_chunk"]} lines_remaining={r["lines_remaining"]} '
          f'is_last={r["is_last_chunk_of_para"]} is_first={r["is_first_chunk"]} cont={r["is_continuation"]}')
