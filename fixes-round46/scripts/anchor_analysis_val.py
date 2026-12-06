#!/usr/bin/env python3
"""Round 34: per-chunk anchor-error measurement (v2).

Inputs:
  anchor.log          (WORDCRAFT_ANCHOR_DUMP=1 render of the thesis, r61 engine)
  fixes-round33/word-bbox.xml        (Word 2013 reference)
  fixes-round33/wordcraft-bbox.xml   (r61 WordCraft render; byte-identical PDF)

For each dumped chunk:
  * body ANCHOR: match first-line text (bag-of-words overlap, visual/logical
    order agnostic) + y-proximity check |wc_y - (v+shift-asc)| < 2.5 -> dy.
  * cell ANCHOR-CELL: word-level match — WC words on the page with
    |yMin - (v+shift-asc)| <= 2 and x in the cell's [x+left, x+right] range,
    each matched to the Word word with the same normalized text (unique, else
    nearest yMin) -> dy = median.
  * anchor_err = dy - shift - 0.06 (natural anchor vs Word's true anchor;
    Word's first baseline = floor_0.02(v_word - 0.05), so v_word is
    0.05..0.07 above its first baseline; 0.06 is the midpoint).
  * body drift = dy(last line) - dy(first line) over consecutive WC lines.
"""
import re, sys, csv, json, statistics as st
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter
from difflib import SequenceMatcher

REPO = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic'
SCR = '/home/hatch/workspace/r46-scratch/sm-val'
NS = '{http://www.w3.org/1999/xhtml}'
DIACR = re.compile(r'[\u064B-\u0652\u0670\u0640\u200C\u200D]')
ALEF = str.maketrans({'\u0623': '\u0627', '\u0625': '\u0627', '\u0622': '\u0627', '\u0671': '\u0627',
                      '\u0624': '\u0648', '\u0626': '\u064a', '\u0629': '\u0647', '\u0649': '\u064a'})
PUNCT = re.compile(r'[^\w\s\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]', re.UNICODE)

def norm(s):
    return ' '.join(PUNCT.sub(' ', DIACR.sub('', s).translate(ALEF)).split())

def norm_words(s):
    return norm(s).split()

def overlap(a, b):
    ca, cb = Counter(a), Counter(b)
    inter = sum((ca & cb).values())
    m = min(sum(ca.values()), sum(cb.values()))
    return inter / m if m else 0.0

RUST_ESC = re.compile(r'\\u\{([0-9a-fA-F]+)\}|\\(.)')
def rust_unescape(s):
    def rep(m):
        if m.group(1):
            return chr(int(m.group(1), 16))
        c = m.group(2)
        return {'n': '\n', 't': '\t', 'r': '\r', '"': '"', '\\': '\\'}.get(c, c)
    return RUST_ESC.sub(rep, s)

def words_of(path, pageno):
    tree = ET.parse(path)
    pages = list(tree.getroot().iter(NS + 'page'))
    page = pages[pageno - 1]
    return [(float(w.get('xMin')), float(w.get('yMin')), float(w.get('xMax')),
             float(w.get('yMax')), w.text or '') for w in page.iter(NS + 'word')]

def lines_of(words):
    by = defaultdict(list)
    for w in words:
        by[round(w[1], 1)].append(w)
    return [(y, sorted(ws, key=lambda w: w[0])) for y, ws in sorted(by.items())]

def page_line_dys(wpath, cpath, pageno):
    wl = lines_of(words_of(wpath, pageno))
    cl = lines_of(words_of(cpath, pageno))
    used = [False] * len(cl)
    out = [None] * len(cl)
    for wy, ww in wl:
        wtxt = norm(' '.join(w[4] for w in ww))
        best, bs = None, 0.0
        for j, (cy, cw) in enumerate(cl):
            if used[j]:
                continue
            s = SequenceMatcher(None, wtxt, norm(' '.join(w[4] for w in cw))).ratio()
            if s > bs:
                bs, best = s, j
        if best is None or bs < 0.6:
            continue
        used[best] = True
        cy, cw = cl[best]
        dys = []
        for (wx0, wy0, wx1, wy1, wt), (cx0, cy0, cx1, cy1, ct) in zip(ww, cw):
            if norm(wt) == norm(ct):
                dys.append(cy0 - wy0)
        dys.sort()
        dy = dys[len(dys)//2] if dys else None
        out[best] = {'wc_y': cy, 'word_y': wy, 'dy': dy,
                     'word_text': ' '.join(w[4] for w in ww),
                     'wc_text': ' '.join(w[4] for w in cw),
                     'word_words': ww, 'wc_words': cw}
    for j, (cy, cw) in enumerate(cl):
        if out[j] is None:
            out[j] = {'wc_y': cy, 'word_y': None, 'dy': None,
                      'word_text': '', 'wc_text': ' '.join(w[4] for w in cw),
                      'word_words': [], 'wc_words': cw}
    return out

KV = re.compile(r'(\w+)=("(?:[^"\\]|\\.)*"|\[[^\]]*\]|\S+)')
ANCHOR_RE = re.compile(
    r'^ANCHOR page=(\d+) block=(\d+) l0=(\d+) l1=(\d+) v=([\d.\-]+) shift=([\d.\-]+) '
    r'pitch=([\d.\-]+) asc=([\d.\-]+) desc=([\d.\-]+) sb=([\d.\-]+) sa=([\d.\-]+) '
    r'keep_next=(\w+) keep_lines=(\w+) at_top=(\w+) notes=(\d+) carry=(\d+) '
    r'prev_kind=(\w+) prev=(None|Some\(.*?\)) anchor_y=([\d.\-]+) y=([\d.\-]+) '
    r'lead=([\d.\-]+) text="((?:[^"\\]|\\.)*)" lines=\[(.*)\]$')
ANCHOR_KEYS = ['page', 'block', 'l0', 'l1', 'v', 'shift', 'pitch', 'asc', 'desc',
               'sb', 'sa', 'keep_next', 'keep_lines', 'at_top', 'notes', 'carry',
               'prev_kind', 'prev', 'anchor_y', 'y', 'lead', 'text', 'lines']
CELL_RE = re.compile(
    r'^ANCHOR-CELL page=(\d+) table=(\d+) rowseq=(\d+) row_top=([\d.\-]+) '
    r'row_h=([\d.\-]+) v=([\d.\-]+) shift=([\d.\-]+) pitch=([\d.\-]+) '
    r'x=([\d.\-]+) left=([\d.\-]+) right=([\d.\-]+) path=(Path\(\[[^\]]*\]\)) '
    r'lines=\[(.*)\]$')
CELL_KEYS = ['page', 'table', 'rowseq', 'row_top', 'row_h', 'v', 'shift', 'pitch',
             'x', 'left', 'right', 'path', 'lines']
ARABIC = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')

def vis_words(s):
    """Dump text is logical order; pdftotext -bbox words are visual order
    (Arabic words letter-reversed). Reverse each Arabic-containing word so the
    two sides compare equal."""
    out = []
    for w in norm_words(s):
        out.append(w[::-1] if ARABIC.search(w) else w)
    return out

def parse_dump(path):
    body, cells = [], []
    dups = 0
    seen_body, seen_cell = set(), set()
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.rstrip('\n')
        m = ANCHOR_RE.match(line)
        if m:
            d = dict(zip(ANCHOR_KEYS, m.groups()))
            d['text'] = rust_unescape(d['text'])
            key = (int(d['page']), int(d['block']), int(d['l0']))
            if key in seen_body:
                dups += 1
            seen_body.add(key)
            body = [b for b in body if (int(b['page']), int(b['block']), int(b['l0'])) != key]
            body.append(d)
            continue
        m = CELL_RE.match(line)
        if m:
            d = dict(zip(CELL_KEYS, m.groups()))
            key = (int(d['page']), int(d['table']), int(d['rowseq']), d['path'])
            if key in seen_cell:
                dups += 1
            seen_cell.add(key)
            cells = [c for c in cells if (int(c['page']), int(c['table']), int(c['rowseq']), c['path']) != key]
            cells.append(d)
    return body, cells, dups

def main():
    W = f'{REPO}/fixes-round33/word-bbox.xml'
    C = f'{REPO}/fixes-round33/wordcraft-bbox.xml'
    body, cells, dups = parse_dump(f'{SCR}/anchor-sm.log')
    print(f'dump: {len(body)} body chunks, {len(cells)} cell chunks, {dups} duplicate lines (multi-pass)')
    print(f'body pages: {min(int(b["page"]) for b in body)}..{max(int(b["page"]) for b in body)}; '
          f'cell pages: {min(int(c["page"]) for c in cells) if cells else "-"}..{max(int(c["page"]) for c in cells) if cells else "-"}')
    cache = {}
    def line_table(p):
        if p not in cache:
            cache[p] = page_line_dys(W, C, p)
        return cache[p]
    wcache = {}
    def word_words(p):
        if p not in wcache:
            wcache[p] = words_of(W, p)
        return wcache[p]
    ccache = {}
    def wc_words(p):
        if p not in ccache:
            ccache[p] = words_of(C, p)
        return ccache[p]

    rows, unmatched = [], 0
    for d in body:
        p = int(d['page'])
        lt = line_table(p)
        txt = vis_words(d.get('text', ''))
        v, shift, asc = float(d['v']), float(d['shift']), float(d['asc'])
        target_y = (v + shift) - asc
        cands = []
        for j, ln in enumerate(lt):
            if abs(ln['wc_y'] - target_y) > 2.5:
                continue
            ov = overlap(txt, norm_words(ln['wc_text']))
            if ov >= 0.6:
                cands.append((-ov, abs(ln['wc_y'] - target_y), j))
        if not cands:
            unmatched += 1
            rows.append({**d, 'kind': 'body', 'dy': None, 'anchor_err': None, 'drift': None, 'match': None})
            continue
        cands.sort()
        _, _, best = cands[0]
        first = lt[best]
        dy = first['dy']
        nlines = int(d['l1']) - int(d['l0'])
        drift = None
        if dy is not None and best + nlines - 1 < len(lt):
            last = lt[best + nlines - 1]
            # guard: the last line must sit where the pitch chain puts it,
            # else the index arithmetic picked a wrong line (table rows, breaks)
            if (last['dy'] is not None and abs((last['wc_y'] - first['wc_y']) - (nlines - 1) * float(d['pitch'])) < 3.0):
                drift = last['dy'] - dy
        anchor_err = (dy - shift - 0.06) if dy is not None else None
        rows.append({**d, 'kind': 'body', 'dy': dy, 'anchor_err': anchor_err,
                     'drift': drift, 'match': round(-cands[0][0], 2),
                     'word_first_y': first['word_y'], 'wc_first_y': first['wc_y'],
                     'y_check': round(first['wc_y'] - target_y, 2) if first['wc_y'] else None})
    print(f'body chunks matched: {len(rows)-unmatched}/{len(rows)} (unmatched {unmatched})')

    def cell_line_dy(p, target_y, x0, x1):
        """dy for the words of one cell line: WC words at target_y in the cell's
        x-range, each matched to the Word word with the same normalized text
        within 3 pt vertically and 5 pt horizontally on the SAME page (never
        against the whole page unconstrained — repeated digits match wild
        otherwise, and never via the line table — repeated table lines
        mis-pair). Returns (dy, nwords) or (None, 0)."""
        ww = word_words(p)
        cand = [w for w in wc_words(p)
                if abs(w[1] - target_y) <= 2.0 and x0 <= w[0] <= x1]
        if not cand:
            return None, 0
        dys = []
        for (cx0, cy0, cx1, cy1, ct) in cand:
            nt = norm(ct)
            if not nt:
                continue
            cands = [w for w in ww if norm(w[4]) == nt
                     and abs(w[1] - cy0) <= 3.0 and abs(w[0] - cx0) <= 5.0]
            if not cands:
                continue
            w = min(cands, key=lambda w2: abs(w2[1] - cy0) + abs(w2[0] - cx0))
            dys.append(cy0 - w[1])
        if not dys:
            return None, 0
        dys.sort()
        return dys[len(dys)//2], len(dys)

    cell_rows, cell_unmatched = [], 0
    for d in cells:
        p = int(d['page'])
        v, shift = float(d['v']), float(d['shift'])
        triples = d['lines'].strip('[]').split(',') if d['lines'].strip('[]') else []
        try:
            top0, h0, base0 = (float(x) for x in triples[0].split('/'))
        except Exception:
            top0, h0, base0 = 0.0, float(d['pitch']), float(d['pitch']) * 0.75
        asc_est = base0 - top0
        target_y = (v + shift) - asc_est
        x0, x1 = float(d['x']) + float(d['left']) - 2.0, float(d['x']) + float(d['right']) + 2.0
        dy, nwords = cell_line_dy(p, target_y, x0, x1)
        if dy is None:
            cell_unmatched += 1
            cell_rows.append({**d, 'kind': 'cell', 'dy': None, 'anchor_err': None, 'drift': None, 'match': None})
            continue
        anchor_err = dy - shift - 0.06
        # drift from the last line: same x-range, target y of last baseline
        drift = None
        if len(triples) > 1:
            try:
                base_last = float(triples[-1].split('/')[2])
                target_last = (v + shift) + (base_last - base0) - asc_est
                dy_last, _ = cell_line_dy(p, target_last, x0, x1)
                if dy_last is not None:
                    drift = dy_last - dy
            except Exception:
                pass
        cell_rows.append({**d, 'kind': 'cell', 'dy': dy, 'anchor_err': anchor_err,
                          'drift': drift, 'match': nwords,
                          'word_first_y': None, 'wc_first_y': round(target_y, 2)})
    print(f'cell chunks matched: {len(cell_rows)-cell_unmatched}/{len(cell_rows)} (unmatched {cell_unmatched})')

    allrows = rows + cell_rows
    with open(f'{SCR}/anchor_table.csv', 'w', newline='', encoding='utf-8') as f:
        keys = ['kind', 'page', 'block', 'table', 'rowseq', 'l0', 'l1', 'v', 'shift',
                'pitch', 'asc', 'desc', 'sb', 'sa', 'keep_next', 'keep_lines', 'at_top',
                'notes', 'carry', 'prev_kind', 'prev', 'anchor_y', 'y', 'lead', 'text',
                'dy', 'anchor_err', 'drift', 'match', 'word_first_y', 'wc_first_y', 'lines']
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
        w.writeheader()
        for r in allrows:
            w.writerow(r)
    json.dump(allrows, open(f'{SCR}/anchor_table.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    def stats(rs, name):
        errs = sorted(abs(r['anchor_err']) for r in rs if r['anchor_err'] is not None)
        if not errs:
            print(f'{name}: no matches'); return
        print(f'{name}: n={len(rs)} matched={len(errs)} '
              f'|anchor_err| median={st.median(errs):.3f} p90={errs[int(len(errs)*0.9)]:.3f} '
              f'max={errs[-1]:.3f} | >0.05: {sum(1 for e in errs if e>0.05)} '
              f'>0.10: {sum(1 for e in errs if e>0.10)} >0.15: {sum(1 for e in errs if e>0.15)}')
    stats(rows, 'BODY ')
    stats(cell_rows, 'CELLS')
    print('\nWORST 25 body chunks by |anchor_err|:')
    worst = sorted([r for r in rows if r['anchor_err'] is not None],
                   key=lambda r: -abs(r['anchor_err']))[:25]
    for r in worst:
        print(f"  p{r['page']:>3} blk={r['block']:>4} l0={r['l0']} v={r['v']} shift={r['shift']} "
              f"dy={r['dy']:+.2f} anchor_err={r['anchor_err']:+.2f} drift={r['drift']} "
              f"sb={r['sb']} sa={r['sa']} prev={r['prev_kind']} notes={r['notes']} "
              f"at_top={r['at_top']} ychk={r.get('y_check')} | {r.get('text','')[:40]}")
    print('\nWORST 15 cell chunks by |anchor_err|:')
    worstc = sorted([r for r in cell_rows if r['anchor_err'] is not None],
                    key=lambda r: -abs(r['anchor_err']))[:15]
    for r in worstc:
        print(f"  p{r['page']:>3} tbl={r['table']} rowseq={r['rowseq']} v={r['v']} shift={r['shift']} "
              f"dy={r['dy']:+.2f} anchor_err={r['anchor_err']:+.2f} drift={r['drift']} "
              f"pitch={r['pitch']} nwords={r['match']} | path={r['path']}")
    for rs, name in ((rows, 'BODY'), (cell_rows, 'CELL')):
        drifts = [r['drift'] for r in rs if r['drift'] is not None]
        if drifts:
            print(f'{name} within-chunk drift: n={len(drifts)} median={st.median(drifts):+.3f} '
                  f'max|.|={max(abs(d) for d in drifts):.3f} |drift|>=0.06: {sum(1 for d in drifts if abs(d)>=0.06)}')
    # y-check distribution (validates the yMin~baseline-asc assumption)
    ycs = [abs(r['y_check']) for r in rows if r.get('y_check') is not None]
    if ycs:
        print(f'body y-check |wc_y - (v+shift-asc)|: median={st.median(ycs):.2f} p90={sorted(ycs)[int(len(ycs)*0.9)]:.2f} max={max(ycs):.2f}')

if __name__ == '__main__':
    main()
