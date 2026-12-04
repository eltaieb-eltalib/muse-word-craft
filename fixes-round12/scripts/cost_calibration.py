#!/usr/bin/env python3
"""Round 12 — total-fit cost calibration for para 275 (p55-p57).

Question: is there a line-break cost function under which Word's partition
of para 275 beats WordCraft's greedy partition? If yes, what is it?
If no single cost explains it, the cost model itself is wrong.

Method (bbox only; positions/widths are reliable):
- Para 275 = 347 words (docx w:p 275, 2110 chars). It spans p55-p57.
  Its lines are identified by word count: take p55's last lines, p56's
  first 15, p57's first lines, such that the total is 347 words.
- Per line: natural width = sum(word widths) + (n-1)*5.078 (Simplified
  Arabic 16 pt space). overrun = natural - 468. Ratio r:
    stretch (overrun<=0): r = -overrun / ((n-1)*5.078)   (>=0)
    shrink  (overrun>0):  r = -overrun / (0.25*(n-1)*5.078)  (<=0)
- Costs evaluated:
    (a) sum 100|r|^3  (round-11 DP cost)
    (b) sum with shrink weighted by W: 100|r|^3 stretch, W*100|r|^3 shrink
        -> find the W at which Word's partition first wins
    (c) minimax: max |r| over the paragraph's lines (lower wins)
"""
import sys, xml.etree.ElementTree as ET
sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/scripts')
from p56_stats import load, bbox_lines, merge_words, stats, SPACE, LINE_W

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/'
WORD_BBOX = BASE + 'word-bbox.xml'
WC_BBOX = BASE + 'wordcraft-bbox.xml'
PARA_WORDS = 347


def body_lines(page_words):
    """Body lines of one page: (y, n_words, overrun) for lines that look
    like justified body text (wide, above the footer)."""
    out = []
    for gl in bbox_lines(page_words):
        xs0 = min(f[0] for f in gl)
        xs1 = max(f[2] for f in gl)
        if gl[0][1] >= 640 or xs1 - xs0 < 400:
            continue
        w = merge_words(gl)
        n, ov, gap, lw, wr, sr = stats(w)
        out.append((gl[0][1], n, ov))
    return out


def para275_lines(pages):
    """Identify para 275's lines across p55, p56, p57 by word count.
    p56 contributes its first 15 lines (verified in round 12); p55 the
    last k lines and p57 the first m lines such that the total is 347."""
    p55 = body_lines(pages[54])
    p56 = body_lines(pages[55])
    p57 = body_lines(pages[56])
    # p56: first 15 lines are para 275 (round-12 measurement)
    mid = p56[:15]
    need = PARA_WORDS - sum(n for _, n, _ in mid)
    # p55: last k lines summing to part of `need`; p57: first m lines for the rest.
    # The paragraph starts on p55 and ends on p57; split `need` by trying
    # k from the end of p55.
    for k in range(1, len(p55) + 1):
        tail = p55[-k:]
        s55 = sum(n for _, n, _ in tail)
        if s55 > need:
            break
        m = need - s55
        acc, cnt = 0, 0
        for _, n, _ in p57:
            acc += n
            cnt += 1
            if acc == m:
                return tail + mid + p57[:cnt], (k, 15, cnt)
            if acc > m:
                break
    return None, None


def ratios(lines):
    """Per-line signed ratio r (see docstring)."""
    rs = []
    for y, n, ov in lines:
        nsp = max(n - 1, 1)
        if ov <= 0:
            r = -ov / (nsp * SPACE)
        else:
            r = -ov / (0.25 * nsp * SPACE)
        rs.append(r)
    return rs


def cost_sum(rs, shrink_w=1.0):
    tot = 0.0
    for r in rs:
        w = shrink_w if r < 0 else 1.0
        tot += w * 100.0 * abs(r) ** 3
    return tot


def main():
    word_pages = load(WORD_BBOX)
    wc_pages = load(WC_BBOX)
    wl, wsplit = para275_lines(word_pages)
    cl, csplit = para275_lines(wc_pages)
    print('Word para-275 split (p55,p56,p57 lines):', wsplit,
          'words:', sum(n for _, n, _ in wl), 'lines:', len(wl))
    print('WC   para-275 split (p55,p56,p57 lines):', csplit,
          'words:', sum(n for _, n, _ in cl), 'lines:', len(cl))
    wr, cr = ratios(wl), ratios(cl)
    print('\nWord ratios:', ' '.join(f'{r:+.3f}' for r in wr))
    print('WC   ratios:', ' '.join(f'{r:+.3f}' for r in cr))
    print('\n(a) sum 100|r|^3:  Word=%.1f  WC=%.1f  -> %s wins' % (
        cost_sum(wr), cost_sum(cr),
        'Word' if cost_sum(wr) < cost_sum(cr) else 'WC'))
    # (b) shrink weight sweep
    lo, hi = None, None
    for W in [1, 2, 3, 5, 8, 10, 15, 20, 30, 50, 100, 200, 500, 1000]:
        cw, cc = cost_sum(wr, W), cost_sum(cr, W)
        tag = 'Word wins' if cw < cc else 'WC wins'
        if cw < cc and lo is None:
            lo = W
        print(f'    shrink weight {W:>4}: Word={cw:9.1f} WC={cc:9.1f} {tag}')
    print('(b) smallest shrink weight where Word wins:', lo)
    print('(c) minimax max|r|: Word=%.3f WC=%.3f -> %s wins' % (
        max(abs(r) for r in wr), max(abs(r) for r in cr),
        'Word' if max(abs(r) for r in wr) < max(abs(r) for r in cr) else 'WC'))
    # where do the partitions first diverge (line index)?
    print('\nper-line |r| Word vs WC (first 10 lines):')
    for i in range(min(10, len(wr), len(cr))):
        print(f'  line {i}: Word {wr[i]:+.3f}  WC {cr[i]:+.3f}')


if __name__ == '__main__':
    main()
