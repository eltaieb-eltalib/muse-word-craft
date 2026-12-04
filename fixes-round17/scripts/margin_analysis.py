#!/usr/bin/env python3
"""Round 17 — Task 1b: fit-test margin analysis (hypothesis b).

For every decision point (Word line and greedy line start at the same
word), compute the greedy line's fit-test margin under TWO room
formulas, using the engine's own fit test from lines.rs:

  fits iff natural - kern <= LINE_W + room + 0.01
  room = min(0.25*S, 0.355*word)
  S    = spaces on the line when the last word is tested
         = (n-1) spaces * SPACE   (includes the space before the last word)
  word = ??? — two candidates:
    (A) space + last-word width  (what the code does: word_from is the
        start of the preceding space)
    (B) last-word width alone    (what the justify.rs doc's measurement
        suggests: 0.355 was stable across space widths 3.3 and 6.7 pt,
        i.e. independent of the space)

  margin = room - overrun   (overrun from the PDF bbox widths;
  kern ignored here — it only makes the margin larger, so a margin
  near zero under (B) is a conservative signal).

If the two EARLY lines have the smallest margins under (B) (near zero
or negative) while every KEPT line has a comfortable margin, then (b)
is supported with the mechanism "Word's word cap excludes the space".
If kept lines also have near-zero margins under (B), then (b) is
refuted too (Word's test would flip those as well).
"""
import sys

sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round15/scripts')
sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/scripts')
from break_objective import (  # noqa: E402
    R14, build_stream, docx_paras, find_para_lines2)
from para275 import load  # noqa: E402

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/'
WC_BBOX = BASE + 'fixes-round15/wordcraft-bbox.xml'
SPACE = 5.078
LINE_W = 468.0


def line_recs(stream, pw):
    """Greedy/Word lines as (n, overrun, span, last_word_width, page)."""
    out = []
    for pi, y, words in find_para_lines2(stream, pw):
        # words are (x0, x1, logical-text) in LOGICAL order (RTL: first
        # word is rightmost). Last word = words[-1] (leftmost).
        ws = [(w[0], w[1]) for w in words]
        n = len(ws)
        s = sum(x1 - x0 for x0, x1 in ws)
        span = max(x1 for _, x1 in ws) - min(x0 for x0, _ in ws)
        ov = s + (n - 1) * SPACE - LINE_W
        last_w = ws[-1][1] - ws[-1][0]
        out.append({'n': n, 'overrun': ov, 'span': span,
                    'last_w': last_w, 'page': pi})
    return out


def main():
    paras = docx_paras()
    wstream = build_stream(load(R14 + 'word-bbox.xml'))
    cstream = build_stream(load(WC_BBOX))
    kept, early, over = [], [], []
    for idx, pw in enumerate(paras):
        if len(pw) < 10:
            continue
        wp = line_recs(wstream, pw)
        cp = line_recs(cstream, pw)
        if not wp or not cp:
            continue
        gstart = {}
        pos = 0
        for li, l in enumerate(cp):
            gstart[pos] = (li, l)
            pos += l['n']
        pos = 0
        for wi, wl in enumerate(wp):
            if pos not in gstart:
                pos += wl['n']
                continue
            gli, gl = gstart[pos]
            if gl['span'] < 440.0 or wi == len(wp) - 1:
                pos += wl['n']
                continue
            n, ov = gl['n'], gl['overrun']
            S = (n - 1) * SPACE
            roomA = min(0.25 * S, 0.355 * (SPACE + gl['last_w']))
            roomB = min(0.25 * S, 0.355 * gl['last_w'])
            rec = {'para': idx, 'line': gli, 'n': n, 'overrun': ov,
                   'last_w': gl['last_w'], 'marginA': roomA - ov,
                   'marginB': roomB - ov, 'word_n': wl['n'],
                   'greedy_n': gl['n']}
            if wl['n'] == gl['n']:
                kept.append(rec)
            elif wl['n'] < gl['n']:
                early.append(rec)
            else:
                over.append(rec)
            pos += wl['n']

    def show(name, pop):
        print(f'--- {name}: {len(pop)} ---')
        for p in sorted(pop, key=lambda p: p['marginB']):
            print(f"  para {p['para']} L{p['line']}: n={p['n']} "
                  f"ov={p['overrun']:+.1f} lastW={p['last_w']:.1f} "
                  f"marginA={p['marginA']:+.2f} marginB={p['marginB']:+.2f}")
    # Kept: show only the smallest margins (the ones a stricter test
    # would flip first) plus the count.
    ks = sorted(kept, key=lambda p: p['marginB'])
    print(f'--- KEPT: {len(kept)} lines; smallest marginB (first 15) ---')
    for p in ks[:15]:
        print(f"  para {p['para']} L{p['line']}: n={p['n']} "
              f"ov={p['overrun']:+.1f} lastW={p['last_w']:.1f} "
              f"marginA={p['marginA']:+.2f} marginB={p['marginB']:+.2f}")
    print(f'  kept marginB: min={min(p["marginB"] for p in kept):+.2f} '
          f'median={sorted(p["marginB"] for p in kept)[len(kept)//2]:+.2f}')
    print(f'  kept marginA: min={min(p["marginA"] for p in kept):+.2f}')
    show('EARLY', early)
    show('OVER', over)
    # How many kept lines would a "roomB" test flip (marginB < 0)?
    flipB = [p for p in kept if p['marginB'] < 0]
    flipA = [p for p in kept if p['marginA'] < 0]
    print(f'kept lines with marginB < 0 (a room-without-space test would '
          f'flip): {len(flipB)}')
    print(f'kept lines with marginA < 0 (the code\'s own test would flip): '
          f'{len(flipA)}')


if __name__ == '__main__':
    main()
