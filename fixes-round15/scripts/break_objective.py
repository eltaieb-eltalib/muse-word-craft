#!/usr/bin/env python3
"""Round 15 — break-objective research for p56/p28/p57 (Task 1).

Reverse-engineer Word 2013's line-break objective from the thesis data
(Word reference PDF vs WordCraft r26), plus the layout-suite shrink test.

Method: for each divergent paragraph, extract Word's and WC's full line
partitions (word counts + per-line overrun, via the round-12 bbox
stream-matcher), then test which hypotheses predict Word's choices:

  H1  line-count first: Word minimises the paragraph's line count, and
      only then balances per-line cost (lexicographic).
  H2  last-line penalty: Word avoids a short last line (last-line
      fullness is part of the objective).
  H3  balance only the last few lines: the break choice is decided by
      the last 3 lines' balance, not the whole paragraph.
  H4  per-line cost (already REFUTED by round 13 for 100|r|^3 and by the
      shrink-test/p56 pair for any per-line cost in |slack|): re-checked
      here on the full para-275 partitions.

Data sources (all in the repo, no VM needed for this part):
  Word PDF bbox  : fixes-round14/word-bbox.xml
  WC r26 PDF bbox: fixes-round14/wordcraft-bbox.xml
  docx           : ~/workspace/sm-purchase-analysis/thesis-final-v3.docx
  shrink test    : recorded numbers from fixes-round13.md
                   ("nn", 12 pt Source Sans 3, line width 194.054 pt,
                   38 words; Word 13+13+12, DP/greedy 12+12+12+2).
"""
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/scripts')
from para275 import norm, load, group_lines, merge_words  # noqa: E402

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/'
R14 = BASE + 'fixes-round14/'
DOCX = '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3.docx'
SPACE = 5.078
LINE_W = 468.0


def canon(s):
    """Matching form of a word.

    norm() collapses alef variants (absorbing the hamza-order swap:
    'الإطار' -> 'اإلطار'), then each maximal run of alef/lam/reh letters
    is sorted (lams, then alefs, then rehs): pdftotext emits the
    lam-alef ligature's letters in an order that does not purely reverse,
    so logical 'لا' can come back as 'ال' ('خلاله' -> 'خالله') and 'للآ'
    as 'لآل' ('للآخرين' -> 'لآلخرين'); and WordCraft's own PDF writer
    transposes adjacent alef/reh in the embedded text ('القرار' ->
    'القارر', 'مراحل' -> 'مارحل', 'إدراك' -> 'إدارك' — the rendered
    glyphs are correct, only the text layer is swapped). Sorting the run
    makes all these forms equal. The article 'ال' and the ligature 'لا'
    conflate, which is acceptable for matching because the full word
    sequence is validated in order.
    """
    s = norm(s)
    return re.sub(r'[الر]+', lambda m: 'ل' * m.group(0).count('ل') + 'ا' * m.group(0).count('ا') + 'ر' * m.group(0).count('ر'), s)


def merge_visual(frags):
    """Merge one line's raw bbox fragments into words, for a PDF whose
    text is in visual order (both Word's and WordCraft's PDFs store
    Arabic words character-reversed): fragments are concatenated in
    x-ascending (visual left-to-right) order, then the whole word is
    reversed to logical order; the word list is returned in logical
    order (right-to-left visual = reversed).
    A split word ('الإطار' as 'الإطا' + 'ر') re-joins correctly this way;
    the old merge (x-descending concatenation) put its parts backwards.
    Exception: Word's PDF stores 'الله' as the pre-composed U+FDF2
    ligature, which pdftotext already emits in logical order — reversing
    it would give the non-word 'هللا', so it is flipped back.
    """
    words = []
    for f in sorted(frags, key=lambda w: w[0]):
        x0, x1, t = f[0], f[2], f[4]
        if words and x0 - words[-1][1] < 1.0:
            px0, px1, pt = words[-1]
            words[-1] = (px0, x1, pt + t)
        else:
            words.append((x0, x1, t))
    out = []
    for (x0, x1, t) in words:
        logical = t[::-1]
        if logical == 'هللا':
            logical = 'الله'
        out.append((x0, x1, logical))
    out.reverse()
    return out


def build_stream(pages):
    """Normalised logical word stream: (page, y, canon, raw_logical, x0, x1)."""
    stream = []
    for pi, page in enumerate(pages, start=1):
        for gl in group_lines(page):
            y = gl[0][1]
            for w in merge_visual(gl):
                stream.append((pi, y, canon(w[2]), w[2], w[0], w[1]))
    return stream


def _lev1(a, b):
    """True if Damerau-Levenshtein distance(a, b) <= 1 (early exit).

    One substitution, insertion, deletion, or adjacent transposition.
    The transposition covers WordCraft's PDF text-layer swaps (adjacent
    alef/reh, waw/hamza: 'وإذا' -> 'إوذا') and pdftotext's lam-alef
    orderings that the run-sort in canon() does not already absorb.
    """
    if abs(len(a) - len(b)) > 1:
        return False
    if a == b:
        return True
    # substitution / transposition case (same length)
    if len(a) == len(b):
        diffs = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
        if len(diffs) == 1:
            return True
        if len(diffs) == 2 and diffs[1] == diffs[0] + 1:
            i = diffs[0]
            return a[i] == b[i + 1] and a[i + 1] == b[i]
        return False
    # insertion/deletion case: the longer one minus one char equals the shorter
    if len(a) > len(b):
        a, b = b, a
    # now len(b) == len(a) + 1
    i = j = 0
    skipped = False
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
        elif not skipped:
            skipped = True
            j += 1
        else:
            return False
    return True


def _matches(stream_c, para_c):
    """True if a stream word matches the next paragraph word.

    Exact canon match, or the stream word is the paragraph word minus up
    to 2 trailing letters (pdftotext drops a final letter: 'المنتج' ->
    'المنت'), or vice versa, or the two differ by one edit for words of
    4+ letters (pdftotext misreads a letter: 'كرؤية' -> 'كرثية', ؤ read
    as ث, in Word's PDF). Short words must match exactly, so common
    words like 'من'/'عن' cannot false-match.
    """
    if stream_c == para_c:
        return True
    if len(stream_c) >= 3 and len(para_c) - len(stream_c) in (1, 2) \
            and para_c.startswith(stream_c):
        return True
    if len(para_c) >= 3 and len(stream_c) - len(para_c) in (1, 2) \
            and stream_c.startswith(para_c):
        return True
    if min(len(stream_c), len(para_c)) >= 4:
        return _lev1(stream_c, para_c)
    return False


def find_para_lines2(stream, pw):
    """Partition of one paragraph: list of (page, y, [(x0,x1,text)...]).

    Finds the paragraph's canonical word sequence in the stream (keyed on
    its first 3 words), then walks it line by line. A line contributes its
    words in order (up to 5 foreign words skipped per line, e.g. footnote
    markers); a line contributing nothing is foreign (footnote, header,
    page number) and is skipped whole, up to 20 such lines. A non-last
    line contributing a single short word is retried as foreign (it is
    usually a footnote word colliding with the paragraph's next word).
    Returns [] if the sequence does not match through.
    """
    pn = [canon(w) for w in pw]
    if len(pn) < 3:
        return []
    # Group the flat stream into lines.
    lines = []
    for (pi, y, nw, raw, x0, x1) in stream:
        if lines and lines[-1][0] == pi and abs(lines[-1][1] - y) <= 6:
            lines[-1][2].append((nw, raw, x0, x1))
        else:
            lines.append((pi, y, [(nw, raw, x0, x1)]))
    # Candidate starts: (line_idx, word_idx) where the next 3 stream
    # words equal the paragraph's first 3 words.
    flat = [(li, wi) for li, (_, _, ws) in enumerate(lines)
            for wi in range(len(ws))]
    starts = []
    for li, wi in flat:
        seq = []
        lj, wj = li, wi
        while len(seq) < 3 and lj < len(lines):
            while wj < len(lines[lj][2]) and len(seq) < 3:
                seq.append(lines[lj][2][wj][0])
                wj += 1
            lj += 1
            wj = 0
        if seq == pn[:3]:
            starts.append((li, wi))
    best = None
    for sli, swi in starts:
        # A line that contributes a single short word mid-paragraph is
        # usually a false match: a footnote on the same page can contain
        # the very word the paragraph expects next ('الاجتماعي' in the
        # p59 footnote vs para 280's next word). Such a line is retried
        # as foreign: if the walk then completes, the retried partition
        # (whose next line starts with that same word) is the true one.
        excluded = set()
        for _attempt in range(4):
            out = []
            k = 0
            foreign_lines = 0
            li, wi = sli, swi
            ok = True
            while k < len(pn) and li < len(lines):
                pi, y, ws = lines[li]
                if li in excluded:
                    foreign_lines += 1
                    if foreign_lines > 20:
                        ok = False
                        break
                    li += 1
                    wi = 0
                    continue
                matched = []
                skipped = 0
                j = wi
                while j < len(ws) and k < len(pn):
                    if _matches(ws[j][0], pn[k]):
                        matched.append(ws[j])
                        k += 1
                    else:
                        skipped += 1
                        if skipped > 5:
                            break
                    j += 1
                if matched:
                    out.append((li, pi, y, [(w[2], w[3], w[1]) for w in matched]))
                else:
                    foreign_lines += 1
                    if foreign_lines > 20:
                        ok = False
                        break
                li += 1
                wi = 0
            if not (ok and k == len(pn)):
                break
            # Suspicious: a non-last line with a single word spanning
            # < 100 pt. Retry with those lines forced foreign.
            suspicious = [li for (li, _pi, _y, ws) in out[:-1]
                          if len(ws) == 1
                          and ws[0][1] - ws[0][0] < 100.0]
            if not suspicious:
                if best is None or foreign_lines < best[0]:
                    best = (foreign_lines, [(pi, y, ws) for (_li, pi, y, ws) in out])
                break
            new_excluded = set(suspicious) - excluded
            if not new_excluded:
                break
            excluded |= new_excluded
    return best[1] if best else []


def docx_paras():
    from lxml import etree
    z = zipfile.ZipFile(DOCX)
    x = etree.fromstring(z.read('word/document.xml'))
    W = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    out = []
    for p in x.findall('.//w:p', W):
        t = ''.join(e.text or '' for e in p.findall('.//w:t', W))
        out.append(t.split())
    return out


def partition_from_stream(stream, pw):
    """Word/WC line partition of one paragraph from a cached stream."""
    lines = find_para_lines2(stream, pw)
    out = []
    for pi, y, words in lines:
        widths = [w[1] - w[0] for w in words]
        n = len(words)
        s = sum(widths)
        span = max(w[1] for w in words) - min(w[0] for w in words)
        nsp = max(n - 1, 1)
        ov = s + (n - 1) * SPACE - LINE_W
        gap = (LINE_W - s) / nsp if nsp else 0.0
        if ov <= 0:
            r = -ov / (nsp * SPACE)          # stretch (+)
        else:
            r = -ov / (0.25 * nsp * SPACE)   # shrink (-)
        out.append({'page': pi, 'y': y, 'n': n, 'overrun': ov,
                    'gap': gap, 'r': r, 'span': span,
                    'first': words[0][2], 'last': words[-1][2]})
    return out


def partition(bbox_path, pw):
    """Word/WC line partition of one paragraph: list of dicts."""
    pages = load(bbox_path)
    stream = build_stream(pages)
    return partition_from_stream(stream, pw)


def cost_full_lines(part):
    """sum 100|r|^3 over full justified lines only: excludes the last
    line (free) and any partial line (span < 440 pt — a paragraph
    starting mid-line, or a line shared with another paragraph), whose
    r is meaningless because the line is not justified across the column.
    """
    return sum(100.0 * abs(l['r']) ** 3
               for l in part[:-1] if l.get('span', 468.0) >= 440.0)


def metrics(part):
    # The last line is not justified (it is short by definition), so it
    # carries no cost — the round-13 DP had the last line free. All cost
    # sums below exclude it; its fullness is reported separately (H2).
    n_lines = len(part)
    total_words = sum(l['n'] for l in part)
    rs = [l['r'] for l in part[:-1]] if n_lines > 1 else []
    last = part[-1]
    last_nat = LINE_W + last['overrun']  # overrun = natural - LINE_W
    return {
        'lines': n_lines, 'words': total_words,
        'sum100r3': cost_full_lines(part),
        'sum_abs_r': sum(abs(r) for r in rs),
        'max_abs_r': max(abs(r) for r in rs) if rs else 0.0,
        'last_n': last['n'], 'last_fullness': last_nat / LINE_W,
        'last3_sum_abs_r': sum(abs(r) for r in rs[-3:]) if len(rs) >= 3 else 0.0,
        'rs': [l['r'] for l in part],
    }


def show(label, part):
    m = metrics(part)
    print(f'  {label}: {m["lines"]} lines, {m["words"]} words, '
          f'sum100|r|^3={m["sum100r3"]:.1f}, max|r|={m["max_abs_r"]:.3f}, '
          f'last line {m["last_n"]} words, fullness {m["last_fullness"]:.3f}, '
          f'last-3 sum|r|={m["last3_sum_abs_r"]:.3f}')
    print(f'    r (last line free): {" ".join(f"{r:+.3f}" for r in m["rs"][:-1])} | last {m["rs"][-1]:+.3f} (free)')
    print(f'    n: {" ".join(str(l["n"]) for l in part)}')
    return m


def find_para_with_sequence(paras, seq):
    """First paragraph index whose canonical words contain seq contiguously."""
    nseq = [canon(w) for w in seq]
    for i, pw in enumerate(paras):
        nw = [canon(w) for w in pw]
        for j in range(len(nw) - len(nseq) + 1):
            if nw[j:j + len(nseq)] == nseq:
                return i
    return None


def main():
    paras = docx_paras()
    print(f'docx: {len(paras)} w:p elements')
    pw275 = paras[275]
    print(f'para 275: {len(pw275)} words, first={pw275[0]!r} last={pw275[-1]!r}')

    # --- para 275 ---
    print('=== para 275 (p55-p57) ===')
    w275 = partition(R14 + 'word-bbox.xml', pw275)
    c275 = partition(R14 + 'wordcraft-bbox.xml', pw275)
    mw = show('Word  ', w275)
    mc = show('WC r26', c275)
    print(f'  H1 line count: Word {mw["lines"]} vs WC {mc["lines"]} -> '
          f'{"Word FEWER" if mw["lines"] < mc["lines"] else "Word MORE" if mw["lines"] > mc["lines"] else "EQUAL"}')
    print(f'  H2 last-line fullness: Word {mw["last_fullness"]:.3f} vs WC {mc["last_fullness"]:.3f}')
    print(f'  H3 last-3 sum|r|: Word {mw["last3_sum_abs_r"]:.3f} vs WC {mc["last3_sum_abs_r"]:.3f}')
    print(f'  H4 sum100|r|^3: Word {mw["sum100r3"]:.1f} vs WC {mc["sum100r3"]:.1f}')

    # --- p28 / p57 top paragraphs ---
    for label, seq in [('p28', ['والتفاعل', 'معها']),
                       ('p57', ['الرضا', 'إلى', 'سلوكيات'])]:
        idx = find_para_with_sequence(paras, seq)
        print(f'=== {label}: paragraph {idx} ===')
        if idx is None:
            print('  sequence not found in docx')
            continue
        pw = paras[idx]
        print(f'  {len(pw)} words, first={pw[0]!r} last={pw[-1]!r}')
        wp = partition(R14 + 'word-bbox.xml', pw)
        cp = partition(R14 + 'wordcraft-bbox.xml', pw)
        if not wp or not cp:
            print(f'  partition extraction failed (Word {len(wp)} lines, WC {len(cp)} lines)')
            continue
        mw = show('Word  ', wp)
        mc = show('WC r26', cp)
        print(f'  H1 line count: Word {mw["lines"]} vs WC {mc["lines"]}')
        print(f'  H2 last-line fullness: Word {mw["last_fullness"]:.3f} vs WC {mc["last_fullness"]:.3f}')
        print(f'  H4 sum100|r|^3: Word {mw["sum100r3"]:.1f} vs WC {mc["sum100r3"]:.1f}')

    # --- shrink test (analytic, from fixes-round13.md) ---
    print('=== shrink test ("nn", 12 pt Source Sans 3, 38 words, line 194.054 pt) ===')
    # Word: 13+13+12. DP/greedy: 12+12+12+2. w("nn")=13.128, space=2.400.
    def shrink_part(counts):
        out = []
        for n in counts:
            nat = n * 13.128 + (n - 1) * 2.400
            ov = nat - 194.054
            nsp = max(n - 1, 1)
            # r uses the same convention: stretch slack/(nsp*space),
            # shrink -overrun/(0.25*nsp*space)
            r = -ov / (nsp * 2.400) if ov <= 0 else -ov / (0.25 * nsp * 2.400)
            out.append({'n': n, 'overrun': ov, 'r': r})
        return out
    wsh = shrink_part([13, 13, 12])
    dsh = shrink_part([12, 12, 12, 2])
    for label, part in [('Word  ', wsh), ('DP    ', dsh)]:
        rs = [l['r'] for l in part[:-1]]  # last line free, as in the DP
        last = part[-1]
        print(f'  {label}: {len(part)} lines, sum100|r|^3 (last line free)='
              f'{sum(100.0 * abs(r) ** 3 for r in rs):.1f}, '
              f'last line {last["n"]} words, fullness '
              f'{(194.054 + last["overrun"]) / 194.054:.3f}, '
              f'r: {" ".join(f"{r:+.3f}" for r in [l["r"] for l in part])} (last free)')
    print('  H1 line count: Word 3 vs DP 4 -> Word FEWER')
    print('  H2 last-line fullness: Word 0.948 vs DP 0.148')


if __name__ == '__main__':
    main()
