#!/usr/bin/env python3
"""Round 46 (a): per-line content + neighbourhood features for the 4 missed
ceilings (blk5 k2, blk174 k1, blk192 k1, blk279 k1).

Inputs (all on disk, no VM):
  r45-scratch/lines45.json, features45.json (canonical decision data, 1088 lines)
  r34-scratch/tm_table.json (per-chunk tm_dys), anchor_table.json (asc, kind)
  comparison-baseline/word-bbox.xml (Word PDF words)
  fixes-round33/wordcraft-bbox.xml (r61 WC PDF words)

Per decision line (page, blk, k) builds:
  * Word-side line content: words on the Word baseline matched to WC line k
    (pred ink top = (v+shift+k*pitch - dy_k) - asc, |yMin-pred|<2.5, same
    RTL logic as Round 43 r43a.py).
  * WC-side line content: same, on the WC baseline (v+shift+k*pitch).
  * Next-line content + decision (same chunk k+1, else next body chunk's
    first line on the same page).
  * Keep behaviour (chunk-level, from features45): keepNext/keepLines/
    widowControl, is_last_line_of_para, next chunk type/style.
  * Neighbourhood (lines): lines to page end, to next table/cell chunk,
    to next section transition, to next heading chunk.

Output: ~/workspace/r46-scratch/lines46.json
"""
import json, re
from collections import defaultdict

SCR46 = '/home/hatch/workspace/r46-scratch/'
R45 = '/home/hatch/workspace/r45-scratch/'
R34 = '/home/hatch/workspace/r34-scratch/'
REPO = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/'

LINES = json.load(open(R45 + 'lines45.json'))
EX = json.load(open(R45 + 'features45.json'))
EXK = {(r['page'], r['block']): r for r in EX}
TM = json.load(open(R34 + 'tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
ANCH = json.load(open(R34 + 'anchor_table.json'))
ANCHK = {(int(r['page']), int(r['block'])): r for r in ANCH if 'block' in r}

def parse_bbox(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    pages = re.split(r'<page ', txt)[1:]
    out = {}
    for i, pg in enumerate(pages, start=1):
        words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pg)
        out[i] = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in words]
    return out

WB = parse_bbox(REPO + 'comparison-baseline/word-bbox.xml')
WCB = parse_bbox(REPO + 'fixes-round33/wordcraft-bbox.xml')
print(f'Word bbox pages: {len(WB)}, WC bbox pages: {len(WCB)}')

AR = set(range(0x0600, 0x0700)) | set(range(0xFB50, 0xFE00)) | set(range(0xFE70, 0xFF00))
def cls(ch):
    o = ord(ch)
    if o in AR: return 'arabic'
    if ch.isdigit() or o in range(0x0660, 0x066A) or o in range(0x06F0, 0x06FA): return 'digit'
    if ch.isalpha(): return 'latin'
    return 'other'

def line_content(bbox_words, page, pred_ink):
    """Words near predicted ink top; returns dict of content features (RTL logic
    verbatim from Round 43 r43a.py). None if no words found."""
    if page not in bbox_words:
        return None
    near = [w for w in bbox_words[page] if abs(w[1] - pred_ink) < 2.5]
    if not near:
        return None
    near.sort(key=lambda w: -w[0])  # rightmost first (logical first for RTL)
    rtl = any(ord(c) in AR for c in near[0][4])
    if rtl:
        first_w, last_w = near[0][4], near[-1][4]
        first_ch = first_w[::-1][0] if first_w else ''
        last_ch = last_w[::-1][-1] if last_w else ''
    else:
        first_w, last_w = near[-1][4], near[0][4]
        first_ch = first_w[0] if first_w else ''
        last_ch = last_w[-1] if last_w else ''
    txt = ' '.join(w[4] for w in near)
    return {
        'nwords': len(near),
        'first_word': first_w, 'last_word': last_w,
        'first_ch': first_ch, 'last_ch': last_ch,
        'first_cls': cls(first_ch) if first_ch else None,
        'last_cls': cls(last_ch) if last_ch else None,
        'has_digit': any(any(c.isdigit() for c in w[4]) for w in near),
        'has_latin': any(any(c.isalpha() and ord(c) < 0x0600 for c in w[4]) for w in near),
        'starts_bullet': (first_ch == '•'),
        'text': txt,
    }

# ---- chunk order on each page (body chunks, (page, block) sorted) ----
body_chunks = sorted([r for r in EX], key=lambda r: (r['page'], r['block']))
page_chunks = defaultdict(list)
for r in body_chunks:
    page_chunks[r['page']].append(r)
# all anchor rows in order (body + cell) for neighbourhood distances
anch_rows = sorted([r for r in ANCH if 'block' in r],
                   key=lambda r: (int(r['page']), int(r['block'])))
anch_by_page = defaultdict(list)
for r in anch_rows:
    anch_by_page[int(r['page'])].append(r)

def next_body_line(page, blk, k):
    """(content-source, n_next) for the line after (page, blk, k):
    same chunk k+1, else first line of the next body chunk on the same page."""
    ch = EXK[(page, blk)]
    if k + 1 < ch['n_lines_chunk']:
        return ('same', k + 1)
    lst = page_chunks[page]
    idx = next(i for i, r in enumerate(lst) if r['block'] == blk)
    if idx + 1 < len(lst):
        return ('next', lst[idx + 1]['block'])
    return (None, None)

out = []
fails_w = fails_wc = 0
for L in LINES:
    pg, blk, k = L['page'], L['block'], L['k']
    t = TMK[(pg, blk)]
    a = ANCHK[(pg, blk)]
    v = float(t['v']); sh = float(t['shift']); p = float(t['pitch'])
    asc = float(a['asc'])
    dys = t.get('tm_dys') or []
    dy = dys[k] if k < len(dys) else None
    rec = dict(L)
    rec['vp'] = L['vmod'] + L['phi']
    # --- content ---
    y_wc = v + sh + k * p
    if dy is not None:
        wc = line_content(WB, pg, (y_wc - dy) - asc)
    else:
        wc = None
    wcc = line_content(WCB, pg, y_wc - asc)
    if wc is None: fails_w += 1
    if wcc is None: fails_wc += 1
    for prefix, c in (('w', wc), ('wc', wcc)):
        if c is None:
            for f in ('nwords', 'first_word', 'last_word', 'first_ch', 'last_ch',
                      'first_cls', 'last_cls', 'has_digit', 'has_latin',
                      'starts_bullet', 'text'):
                rec[f'{prefix}_{f}'] = None
        else:
            for f, val in c.items():
                rec[f'{prefix}_{f}'] = val
    # --- next line ---
    kind, ref = next_body_line(pg, blk, k)
    if kind == 'same':
        # content of line k+1 (Word side), decision n of line k+1
        dy2 = dys[ref] if ref < len(dys) else None
        nxt = line_content(WB, pg, (v + sh + ref * p - dy2) - asc) if dy2 is not None else None
        if nxt is None:
            for f in ('nwords', 'first_word', 'first_ch', 'first_cls', 'has_digit', 'has_latin'):
                rec[f'nx_{f}'] = None
        else:
            for f in ('nwords', 'first_word', 'first_ch', 'first_cls', 'has_digit', 'has_latin'):
                rec[f'nx_{f}'] = nxt[f]
        same = [x for x in LINES if x['page'] == pg and x['block'] == blk and x['k'] == ref]
        rec['n_next'] = same[0]['n'] if same else None
        rec['next_kind'] = 'same'
    elif kind == 'next':
        nch = EXK[(pg, ref)]
        rec['nx_nwords'] = nch['line1_nwords']
        rec['nx_first_word'] = nch['line1_first_word']
        rec['nx_first_ch'] = nch['line1_first_ch']
        rec['nx_first_cls'] = nch['line1_first_cls']
        rec['nx_has_digit'] = nch['line1_has_digit']
        rec['nx_has_latin'] = None
        rec['n_next'] = nch['dec']
        rec['next_kind'] = 'next'
    else:
        for f in ('nwords', 'first_word', 'first_ch', 'first_cls', 'has_digit', 'has_latin'):
            rec[f'nx_{f}'] = None
        rec['n_next'] = None
        rec['next_kind'] = None
    # --- keep behaviour (chunk-level) ---
    ch = EXK[(pg, blk)]
    rec['keepNext'] = ch['keepNext']; rec['keepLines'] = ch['keepLines']
    rec['widowControl'] = ch['widowControl']
    rec['is_last_chunk_of_para'] = ch['is_last_chunk_of_para']
    rec['is_last_line_of_para'] = (k == ch['n_lines_chunk'] - 1) and ch['is_last_chunk_of_para']
    rec['prev_keepNext'] = ch['prev_keepNext']
    rec['next_type'] = ch['next_type']; rec['next_pstyle'] = ch['next_pstyle']
    rec['next_jc'] = ch['next_jc']
    rec['is_heading'] = ch['is_heading']
    rec['pstyle'] = ch['pstyle']
    rec['is_cont'] = 1 if ch['is_continuation'] else 0
    # keepNext chain: this para keepNext AND next chunk is a heading or table
    rec['keepNext_to_heading'] = bool(ch['keepNext']) and (ch['next_pstyle'] or '').lower().startswith('heading')
    rec['keepNext_to_table'] = bool(ch['keepNext']) and (ch['next_type'] in ('table', 'cell'))
    # --- neighbourhood (lines) ---
    # lines after this line on the page (body lines only)
    lst = page_chunks[pg]
    idx = next(i for i, r in enumerate(lst) if r['block'] == blk)
    after = (ch['n_lines_chunk'] - k - 1) + sum(r['n_lines_chunk'] for r in lst[idx + 1:])
    rec['lines_to_page_end'] = after
    # lines to next table/cell chunk / transition / heading chunk (anchor order)
    arows = anch_by_page[pg]
    aidx = next(i for i, r in enumerate(arows) if int(r['block']) == blk)
    def lines_to(pred):
        n = ch['n_lines_chunk'] - k - 1
        for r in arows[aidx + 1:]:
            if pred(r):
                return n
            if r['kind'] == 'body':
                n += int(r['l1']) - int(r['l0'])
        return None
    rec['lines_to_next_table'] = lines_to(lambda r: r['kind'] != 'body')
    rec['lines_to_next_heading'] = lines_to(
        lambda r: r['kind'] == 'body' and (r.get('pstyle') or '').lower().startswith('heading'))
    rec['lines_to_next_transition'] = lines_to(lambda r: r.get('at_transition') == 'true' or r.get('at_transition') is True)
    out.append(rec)

print(f'lines: {len(out)}; Word-side content failures: {fails_w}; WC-side: {fails_wc}')
json.dump(out, open(SCR46 + 'lines46.json', 'w'), ensure_ascii=False, indent=1)
print('wrote lines46.json')

# spot check: the 4 missed ceilings + confusables
for (pg, blk, k) in [(1, 5, 2), (71, 174, 1), (78, 192, 1), (78, 192, 2), (95, 279, 1), (12, 39, 1), (18, 76, 1), (18, 76, 2)]:
    r = next(x for x in out if (x['page'], x['block'], x['k']) == (pg, blk, k))
    print(f"p{pg} blk{blk} k{k} n={r['n']:+d} dec={r['dec']:+d} bold={r['bold']} pitch={r['pitch']} vp={r['vp']:.4f} "
          f"w_text={str(r['w_text'])[:60]!r} w_first={r['w_first_word']!r} w_last={r['w_last_word']!r} "
          f"w_first_cls={r['w_first_cls']} w_last_cls={r['w_last_cls']} w_nwords={r['w_nwords']} "
          f"nx_first={r['nx_first_word']!r} nx_cls={r['nx_first_cls']} n_next={r['n_next']}")
