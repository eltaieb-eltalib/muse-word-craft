#!/usr/bin/env python3
"""Round 17 — Task 1: local shrink-avoidance rule (hypothesis a) vs
fit-test difference (hypothesis b).

Question: for every line where Word's partition and WordCraft's greedy
partition start at the same word, does Word keep the greedy packing or
break early?  Collect the greedy line's shrink for both populations:

  kept : Word line word count == greedy line word count  -> the shrink
         Word ACCEPTED (r, overrun, spaces_ratio, last-word width).
  early: Word line word count <  greedy line word count -> the shrink
         Word AVOIDED by breaking early (same quantities).
  over : Word line word count >  greedy line word count -> Word packed
         MORE than greedy (a fit-test difference: Word's test is
         looser than WordCraft's here).

For each early case also compute the round-16 "room":
  room = min(0.25*S, 0.355*last_word_width), margin = room - overrun.
If early margins are tiny (<= ~0.5 pt), hypothesis (b) — a
fraction-of-a-point fit-test difference — is plausible.  If they are
large, the avoidance is a genuine rule (a) and the threshold must be
visible as a clean separation between the kept and early populations.

Only full justified lines count (span >= 440 pt, not the paragraph's
last line); partial first lines have a meaningless r against LINE_W.
"""
import sys

sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round15/scripts')
sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/scripts')
from break_objective import (  # noqa: E402
    R14, build_stream, docx_paras, partition_from_stream)
from para275 import load  # noqa: E402

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/'
WC_BBOX = BASE + 'fixes-round15/wordcraft-bbox.xml'
SPACE = 5.078
LINE_W = 468.0


def line_stats(line):
    """(n, overrun, S, spaces_ratio, r, last_word_width, room, margin).

    line is one dict from partition_from_stream (has n, overrun, r, span,
    first, last) — but it lacks the last word's width, so recompute from
    the raw words when possible.  Here we only have the dict; the caller
    passes the raw line words separately for the last-word width.
    """
    n = line['n']
    ov = line['overrun']
    nsp = max(n - 1, 1)
    S = nsp * SPACE
    ratio = ov / S if ov > 0 else 0.0
    return n, ov, S, ratio, line['r']


def main():
    paras = docx_paras()
    wstream = build_stream(load(R14 + 'word-bbox.xml'))
    cstream = build_stream(load(WC_BBOX))
    print(f'paragraphs: {len(paras)}; Word stream {len(wstream)} words, '
          f'WC stream {len(cstream)} words')

    kept, early, over = [], [], []
    kept_para, early_para, over_para = [], [], []
    for idx, pw in enumerate(paras):
        if len(pw) < 10:
            continue
        wp = partition_from_stream(wstream, pw)
        cp = partition_from_stream(cstream, pw)
        if not wp or not cp:
            continue
        # Index greedy lines by their start word index.
        gstart = {}
        pos = 0
        for li, l in enumerate(cp):
            gstart[pos] = (li, l)
            pos += l['n']
        # Walk Word's lines; find the greedy line starting at the same word.
        pos = 0
        total = sum(l['n'] for l in wp)
        for wi, wl in enumerate(wp):
            if pos not in gstart:
                pos += wl['n']
                continue
            gli, gl = gstart[pos]
            is_last_para_line = (wi == len(wp) - 1)
            # Full justified line only (span >= 440, not the para's last line).
            if gl['span'] < 440.0 or is_last_para_line:
                pos += wl['n']
                continue
            n, ov, S, ratio, r = line_stats(gl)
            # Last-word width: recompute from the greedy line's words.
            # partition_from_stream drops the raw words, so approximate
            # the last word width from its bbox via the stream is not
            # available here; use the word's own width from the line dict
            # is impossible — instead store r/overrun only, and compute
            # the word-cap margin in a second pass below.
            rec = {'para': idx, 'line': gli, 'n': n, 'overrun': ov,
                   'S': S, 'ratio': ratio, 'r': r,
                   'word_n': wl['n'], 'greedy_n': gl['n']}
            if wl['n'] == gl['n']:
                kept.append(rec)
            elif wl['n'] < gl['n']:
                early.append(rec)
            else:
                over.append(rec)
            pos += wl['n']

    def show(name, pop):
        print(f'--- {name}: {len(pop)} lines ---')
        if not pop:
            return
        rs = sorted(p['r'] for p in pop)
        ovs = sorted(p['overrun'] for p in pop)
        ratios = sorted(p['ratio'] for p in pop if p['overrun'] > 0)
        shrink = [p for p in pop if p['overrun'] > 0]
        print(f'  shrink lines (overrun>0): {len(shrink)} of {len(pop)}')
        print(f'  r range: {rs[0]:+.3f} .. {rs[-1]:+.3f}; '
              f'shrink r range: '
              f'{min((p["r"] for p in shrink), default=0):+.3f} .. '
              f'{max((p["r"] for p in shrink), default=0):+.3f}')
        print(f'  overrun range: {ovs[0]:+.1f} .. {ovs[-1]:+.1f} pt')
        if ratios:
            print(f'  spaces_ratio range (shrink lines): '
                  f'{ratios[0]:.3f} .. {ratios[-1]:.3f}')
        # Most severe kept / mildest early (shrink only).
        if shrink:
            sev = sorted(shrink, key=lambda p: p['r'])[:5]
            print(f'  most severe (most negative r): '
                  + '; '.join(f"p{p['para']} L{p['line']} r={p['r']:+.3f} "
                              f"ov={p['overrun']:.1f} n={p['n']}"
                              for p in sev))

    show('KEPT (Word accepts greedy packing)', kept)
    show('EARLY (Word breaks before greedy would)', early)
    show('OVER (Word packs MORE than greedy)', over)

    # Separation test on shrink lines only.
    ks = [p['r'] for p in kept if p['overrun'] > 0]
    es = [p['r'] for p in early if p['overrun'] > 0]
    if ks and es:
        print('--- separation (shrink r, negative = shrink) ---')
        print(f'  kept:  n={len(ks)} min={min(ks):+.3f} max={max(ks):+.3f}')
        print(f'  early: n={len(es)} min={min(es):+.3f} max={max(es):+.3f}')
        print(f'  clean threshold exists: {max(ks) < min(es)} '
              f'(kept max {max(ks):+.3f} < early min {min(es):+.3f})'
              if max(ks) < min(es) else
              f'  NO clean threshold: kept max {max(ks):+.3f} vs '
              f'early min {min(es):+.3f} (overlap '
              f'{max(ks) - min(es):+.3f})')
        print('  early cases (all):')
        for p in sorted(early, key=lambda p: p['r']):
            print(f'    para {p["para"]} greedy-line {p["line"]}: '
                  f'r={p["r"]:+.3f} overrun={p["overrun"]:.1f} pt '
                  f'n={p["n"]} (Word {p["word_n"]} vs greedy {p["greedy_n"]})')
    if over:
        print('--- OVER cases (Word packs more than greedy) ---')
        for p in over:
            print(f'    para {p["para"]} greedy-line {p["line"]}: '
                  f'r={p["r"]:+.3f} overrun={p["overrun"]:.1f} pt '
                  f'n={p["n"]} (Word {p["word_n"]} vs greedy {p["greedy_n"]})')


if __name__ == '__main__':
    main()
