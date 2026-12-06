#!/usr/bin/env python3
"""Round 46 step 2 — doc-2 GLOBAL content alignment (r46g).

Why not tm_match.py: the r61 engine renders the e-marketing thesis at 99 pp
vs Word's 107 pp (front matter compressed 22 -> 10 pp; body+appendix 4 pp
longer), so per-page Tm matching is meaningless. Instead align the two line
sequences GLOBALLY by content + order, then emit a synthetic tm_table2.json
in tm_match.py's row format so r46e_build.py runs UNCHANGED.

Inputs (doc2/ dir): anchor_table2.json (WC chunk geometry from the anchor
dump), word-tm2.json + wc-tm2.json (exact Tm baselines), word2-bbox.xml +
wc2-bbox.xml (line text), marketing-thesis-final.docx (NOT needed here).

Method:
 1. Word lines: Tm baselines per page (exact y) + text from bbox rows.
    Each Tm baseline takes the bbox row with the largest yMin strictly below
    it within 48 pt (ink top is baseline - asc); rows are single-use.
 2. WC lines: from the anchor dump, chunk (v, shift, pitch, asc) ->
    baseline_k = v + shift + k*pitch, ink_top_k = baseline_k - asc; text
    from WC bbox rows with |yMin - ink_top_k| <= 2.5 (merged).
 3. Sequential alignment (two-phase, character ratio): walk WC lines in
    document order; phase 1 anchors LONG lines (chars >= 25, ratio >= 0.75)
    within a forward WINDOW; phase 2 matches the rest only between their
    neighbouring anchors. Match -> dy_k = wc_baseline - word_y, word_page.
    No match -> dy None (line dropped/diverged). Character ratio (spaces
    removed, diacritics stripped) is used because pdftotext splits the same
    Arabic word at different points on the two sides, breaking word-Dice.
 4. Chunking for r46e_build: a WC chunk's matched lines are grouped into
    pieces by (word_page, contiguity). A piece starts at its first matched
    line and ends at its last matched line; interior unmatched lines SPLIT
    the piece (so r46e_build's dys list never has an interior None, which
    would shift k indices). Each piece becomes one synthetic TM row with
    page = word_page of its first line, l0' = l0 + k_start, l1' = l0 + k_end,
    v' = v + k_start*pitch, same shift/pitch/asc/desc, tm_dys = dys.
    Chunks with no matched line at all are dropped (counted).
    word_is_cont: True if an earlier piece of the same block exists.

Output: tm_table2.json (synthetic, tm_match format + extra fields wc_page,
word_is_cont, n_pieces, dropped_lines) and r46g.out (audit).
"""
import json, math, re, sys
from collections import Counter, defaultdict
import xml.etree.ElementTree as ET

D2 = '/home/hatch/workspace/r46-scratch/doc2/'
NS = '{http://www.w3.org/1999/xhtml}'
DIACR = re.compile(r'[\u064B-\u0652\u0670\u0640\u200C\u200D]')
ALEF = str.maketrans({'\u0623': '\u0627', '\u0625': '\u0627', '\u0622': '\u0627', '\u0671': '\u0627',
                      '\u0624': '\u0648', '\u0626': '\u064a', '\u0629': '\u0647', '\u0649': '\u064a'})
PUNCT = re.compile(r'[^\w\s\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]', re.UNICODE)
ARABIC = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')

def norm(s):
    return ' '.join(PUNCT.sub(' ', DIACR.sub('', s).translate(ALEF)).split())
def norm_words(s):
    return norm(s).split()
def chars(s):
    """Normalized character string, spaces removed. Robust to pdftotext
    splitting the same Arabic word at different points on the two sides
    (diacritic/tatweel splits: WC 'انتريسم' vs Word 'انتريس م'), which
    breaks word-level Dice (blk21: 0.21, blk22: 0.75). True pairs score
    ~1.0; random Arabic line pairs score 0.11-0.30."""
    n = ' '.join(PUNCT.sub(' ', DIACR.sub('', s).translate(ALEF)).split())
    return n.replace(' ', '')

def bbox_rows(path):
    """page -> list of (yMin, text) rows. Words are grouped by rounded yMin,
    then rows whose yMin differ by < 5 pt are CLUSTERED into one visual
    line: a lone diacritic (tanwin/shadda) sits ~4 pt below its line's main
    row, and without clustering it steals the Tm->row mapping (Word p4:
    baseline 148.82 took the 1-word 'ً' row at 134.1 instead of the 18-word
    row at 130.0, leaving blk21 unmatchable)."""
    t = ET.parse(path)
    out = {}
    for i, pg in enumerate(t.getroot().iter(NS + 'page'), 1):
        rows = defaultdict(list)
        for w in pg.iter(NS + 'word'):
            rows[round(float(w.get('yMin')), 1)].append(w.text or '')
        ys = sorted(rows)
        clusters = []
        for y in ys:
            if clusters and y - clusters[-1][0][-1] < 5.0:
                clusters[-1][0].append(y)
                clusters[-1][1].append(rows[y])
            else:
                clusters.append(([y], [rows[y]]))
        out[i] = [(c[0][0], ' '.join(w for ws in c[1] for w in ws)) for c in clusters]
    return out

WROWS = bbox_rows(D2 + 'word2-bbox.xml')
CROWS = bbox_rows(D2 + 'wc2-bbox.xml')
WTM = json.load(open(D2 + 'word-tm2.json'))
ANCH = json.load(open(D2 + 'anchor_table2.json'))

from difflib import SequenceMatcher
def char_ratio(a, b):
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()

# ---- 1. Word lines: Tm baseline + text ----
word_lines = []  # (page, y, chars, raw_text)
for pg_s, ys in sorted(WTM.items(), key=lambda kv: int(kv[0])):
    pg = int(pg_s)
    rows = WROWS.get(pg, [])
    used = [False] * len(rows)
    for y in sorted(ys):
        # largest yMin < y within 48 pt, unused
        best = -1
        for ri, (ry, _) in enumerate(rows):
            if used[ri]:
                continue
            if y - 48.0 <= ry < y:
                if best == -1 or ry > rows[best][0]:
                    best = ri
        if best == -1:
            word_lines.append((pg, y, '', ''))
        else:
            used[best] = True
            word_lines.append((pg, y, chars(rows[best][1]), rows[best][1]))
print(f'Word lines: {len(word_lines)}; with text: {sum(1 for _, _, c, _ in word_lines if c)}; '
      f'without text: {sum(1 for _, _, c, _ in word_lines if not c)}')

# ---- 2. WC lines from the anchor dump ----
wc_lines = []  # dict(chunk_key, k, wc_y, words, raw_text, wc_page)
chunks = [r for r in ANCH if r['kind'] == 'body']
chunks.sort(key=lambda r: (int(r['page']), float(r['v'])))
for r in chunks:
    pg, blk = int(r['page']), int(r['block'])
    v, shift, pitch, asc = float(r['v']), float(r['shift']), float(r['pitch']), float(r['asc'])
    l0, l1 = int(r['l0']), int(r['l1'])
    rows = CROWS.get(pg, [])
    for k in range(l1 - l0):
        base = v + shift + k * pitch
        ink = base - asc
        txt = ' '.join(t for ry, t in rows if abs(ry - ink) <= 2.5)
        wc_lines.append({'chunk': (pg, blk, l0), 'k': k, 'wc_y': base,
                         'chars': chars(txt), 'raw': txt, 'wc_page': pg,
                         'v': v, 'shift': shift, 'pitch': pitch, 'asc': asc,
                         'desc': float(r['desc']), 'l0': l0, 'l1': l1,
                         'text0': r.get('text', ''), 'at_top': r.get('at_top'),
                         'sb': r.get('sb'), 'sa': r.get('sa'),
                         'keep_next': r.get('keep_next'), 'keep_lines': r.get('keep_lines'),
                         'prev_kind': r.get('prev_kind'), 'notes': r.get('notes'),
                         'carry': r.get('carry'), 'anchor_y': r.get('anchor_y'),
                         'y': r.get('y'), 'lead': r.get('lead'), 'lines': r.get('lines')})
print(f'WC lines: {len(wc_lines)}; with text: {sum(1 for L in wc_lines if L["chars"])}; '
      f'without text: {sum(1 for L in wc_lines if not L["chars"])}')

# ---- 3. sequential alignment (two-phase, character-ratio) ----
# Phase 1: align only LONG WC lines (chars >= 25) — distinctive; a false
# jump is rare. Metric: character ratio (spaces removed) >= 0.75.
# (The first attempt used word-Dice: pdftotext splits the same Arabic word
# at different points on the two sides, so Dice was 0.21-0.75 on true pairs
# and a 1-word Word line "matched" anything containing it. Character ratio
# is immune: true pairs ~1.0, random pairs 0.11-0.30.)
# Phase 2: remaining WC lines are matched ONLY between their neighbouring
# phase-1 anchors (tight window), so even 1-word lines land correctly.
# Empty WC lines (no chars) stay unmatched: no text to match on.
WINDOW = 60
LONG = 25
FAR = 400  # extended search when the near window fails (see below)
match_pos = [None] * len(wc_lines)
j = 0
n1 = 0
n1_far = 0
for i, L in enumerate(wc_lines):
    if len(L['chars']) < LONG:
        continue
    best, bestr = -1, 0.0
    for m in range(j, min(j + WINDOW, len(word_lines))):
        _, _, wc_, _ = word_lines[m]
        if not wc_:
            continue
        r = char_ratio(L['chars'], wc_)
        if r >= 0.75 and r > bestr:
            bestr, best = r, m
    if best < 0:
        # No match within WINDOW: the pointer is behind by a block of Word
        # lines with no WC body-chunk counterpart — the LTR English
        # abstract (undumped: the anchor gate needs bidi) and the TOC /
        # lists-of-tables/figures TABLES (cells are not dumped). The true
        # line is ~129 Word lines ahead (Word idx 65 -> 194 across the
        # front matter). Accept a FAR match only at ratio >= 0.97 (a
        # 70-char line matching exactly); a stock-phrase lookalike
        # ('يتضح من الجدول (7)...' vs '(6)...') scores ~0.97 too, but the
        # true line scores 1.00 and wins the max when both are in range.
        for m in range(min(j + WINDOW, len(word_lines)), min(j + FAR, len(word_lines))):
            _, _, wc_, _ = word_lines[m]
            if not wc_:
                continue
            r = char_ratio(L['chars'], wc_)
            if r >= 0.97 and r > bestr:
                bestr, best = r, m
        if best >= 0:
            n1_far += 1
    if best >= 0:
        match_pos[i] = best
        j = best + 1
        n1 += 1
print(f'phase 1 (long lines): {n1} anchors ({n1_far} far)')
anchors = [(i, match_pos[i]) for i in range(len(wc_lines)) if match_pos[i] is not None]
# Phase 2
n2 = 0
for i, L in enumerate(wc_lines):
    if match_pos[i] is not None or not L['chars']:
        continue
    prev_a = [a for a in anchors if a[0] < i]
    next_a = [a for a in anchors if a[0] > i]
    lo = prev_a[-1][1] + 1 if prev_a else 0
    hi = next_a[0][1] if next_a else len(word_lines)
    thr = 0.85 if len(L['chars']) < 12 else 0.70
    best, bestr = -1, 0.0
    for m in range(lo, hi):
        _, _, wc_, _ = word_lines[m]
        if not wc_:
            continue
        r = char_ratio(L['chars'], wc_)
        if r >= thr and r > bestr:
            bestr, best = r, m
    if best >= 0:
        match_pos[i] = best
        n2 += 1
n_match = sum(1 for m in match_pos if m is not None)
n_nomatch = len(wc_lines) - n_match
print(f'phase 2 (short lines, between anchors): +{n2}')
print(f'aligned: {n_match}/{len(wc_lines)} = {n_match/len(wc_lines):.4f}; unmatched WC lines: {n_nomatch}')
print(f'Word lines consumed (max anchor idx): {max(m for m in match_pos if m is not None)}/{len(word_lines)}')
um_pitch = Counter()
for i, L in enumerate(wc_lines):
    if match_pos[i] is None:
        um_pitch[round(L['pitch'], 3)] += 1
print('unmatched WC lines by pitch:', dict(um_pitch))
divmap = defaultdict(Counter)
for i, L in enumerate(wc_lines):
    m = match_pos[i]
    if m is not None:
        divmap[L['wc_page']][word_lines[m][0]] += 1
print('WC page -> Word pages (top 2) for pp 1..20:')
for p in range(1, 21):
    c = divmap.get(p)
    if c:
        print(f'  wc p{p}: {c.most_common(2)}')

# ---- 3b. dy-consistency cleaning ----
# A true match has |dy| < ~0.5 pt: WC and Word baselines of the same line
# differ only by grid decisions (<= 2 steps = 0.24 pt) plus the anchor
# offset (~0.06). |dy| > 1.0 is a FALSE text match: the line's true Word
# counterpart has no attachable text (its bbox row was consumed by a
# neighbouring line — e.g. the y=538.1 line whose words sit in the y=532.1
# row), so the matcher took an identical-text line 6 pt away (the
# recommendations' repeated endings: dys +6.03/+5.91/+6.12) or a
# letter-spaced TOC fragment (dy -135/-141 for 'المقدمة'/'تمهيد' headings).
# The pitch chain confirms it: consecutive lines of one paragraph must be
# ~pitch apart (39.785); the false matches sit 33.6 pt apart. Unmatch
# these lines (they become gaps; pieces split at gaps, as in section 4).
n_clean = 0
for i, L in enumerate(wc_lines):
    m = match_pos[i]
    if m is None:
        continue
    dy = L['wc_y'] - word_lines[m][1]
    if abs(dy) > 1.0:
        match_pos[i] = None
        n_clean += 1
kept_dy = [wc_lines[i]['wc_y'] - word_lines[m][1]
           for i, m in enumerate(match_pos) if m is not None]
import statistics as _st
print(f'dy-cleaning: removed {n_clean} false matches (|dy|>1.0); '
      f'kept {len(kept_dy)} dys, median={_st.median(kept_dy):+.3f} '
      f'min={min(kept_dy):+.2f} max={max(kept_dy):+.2f}')

# ---- 4. build synthetic TM rows (pieces) ----
tm_rows = []
n_chunks_dropped = 0
n_pieces_total = 0
dropped_chunks = []
word_is_cont_by_block = {}
wc_by_chunk = defaultdict(list)
for idx, L in enumerate(wc_lines):
    wc_by_chunk[L['chunk']].append(idx)
for r in chunks:
    pg, blk, l0 = int(r['page']), int(r['block']), int(r['l0'])
    idxs = sorted(wc_by_chunk[(pg, blk, l0)], key=lambda ii: wc_lines[ii]['k'])
    # matched runs: consecutive (in k) matched lines on the same Word page
    pieces = []
    cur = []
    cur_page = None
    for ii in idxs:
        L = wc_lines[ii]
        m = match_pos[ii]
        if m is None:
            if cur:
                pieces.append((cur_page, cur))
                cur, cur_page = [], None
            continue
        wpage = word_lines[m][0]
        if cur and wpage != cur_page:
            pieces.append((cur_page, cur))
            cur, cur_page = [], None
        if not cur:
            cur_page = wpage
        cur.append((L, m))
    if cur:
        pieces.append((cur_page, cur))
    if not pieces:
        n_chunks_dropped += 1
        dropped_chunks.append((pg, blk, l0))
        continue
    for wpage, piece in pieces:
        dys = []
        for L, m in piece:
            wy = word_lines[m][1]
            dys.append(round(L['wc_y'] - wy, 4))
        k0 = piece[0][0]['k']
        k1 = piece[-1][0]['k'] + 1
        L0 = piece[0][0]
        v0 = L0['v'] + k0 * L0['pitch']
        is_cont = (blk in word_is_cont_by_block)
        word_is_cont_by_block.setdefault(blk, True)
        tm_rows.append({
            'kind': 'body', 'page': wpage, 'wc_page': pg, 'block': blk,
            'l0': l0 + k0, 'l1': l0 + k1,
            'v': round(v0, 6), 'shift': L0['shift'], 'pitch': L0['pitch'],
            'asc': L0['asc'], 'desc': L0['desc'],
            'tm_dys': dys, 'text': L0['text0'],
            'at_top': str(L0['at_top']),
            'sb': L0['sb'], 'sa': L0['sa'], 'keep_next': L0['keep_next'],
            'keep_lines': L0['keep_lines'], 'prev_kind': L0['prev_kind'],
            'notes': L0['notes'], 'carry': L0['carry'], 'anchor_y': L0['anchor_y'],
            'y': L0['y'], 'lead': L0['lead'], 'lines': L0['lines'],
            'word_is_cont': is_cont, 'n_pieces': len(pieces),
            'dropped_lines': sum(1 for ii in idxs if match_pos[ii] is None),
        })
        n_pieces_total += 1
print(f'synthetic TM rows (pieces): {len(tm_rows)} from {len(chunks)} chunks; '
      f'chunks dropped (no matched line): {n_chunks_dropped}; pieces: {n_pieces_total}')
print(f'dropped chunks (first 20): {dropped_chunks[:20]}')
print(f'pieces per chunk: {Counter(r["n_pieces"] for r in tm_rows)}')
print(f'rows by pitch: {Counter(round(r["pitch"], 3) for r in tm_rows)}')
# collisions on (page, block): two pieces of one block on one Word page,
# split by an unmatched line. r46e_build keys tm_by_key on (page, block)
# and would silently keep only one — keep the LONGER piece, drop the other.
by_key = defaultdict(list)
for r in tm_rows:
    by_key[(r['page'], r['block'])].append(r)
n_coll_drop = 0
final_rows = []
for k, rs in by_key.items():
    if len(rs) == 1:
        final_rows.append(rs[0])
    else:
        rs.sort(key=lambda r: -len(r['tm_dys']))
        final_rows.append(rs[0])
        n_coll_drop += sum(len(r['tm_dys']) for r in rs[1:])
        print(f'  collision p{k[0]} blk{k[1]}: kept {len(rs[0]["tm_dys"])} lines, '
              f'dropped {sum(len(r["tm_dys"]) for r in rs[1:])} lines from {len(rs)-1} piece(s)')
tm_rows = final_rows
print(f'(page, block) collisions resolved: dropped {n_coll_drop} lines; final rows: {len(tm_rows)}')
print(f'(page, block) collisions remaining: '
      f'{sum(1 for k, c in Counter((r["page"], r["block"]) for r in tm_rows).items() if c > 1)}')
json.dump(tm_rows, open(D2 + 'tm_table2.json', 'w'), ensure_ascii=False, indent=1)
print('wrote tm_table2.json')
