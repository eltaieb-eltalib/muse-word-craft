#!/usr/bin/env python3
"""Round 15 — full-document line-count census (Task 1, H1 validation).

Question: does Word EVER use more lines than WordCraft's greedy breaker
for the same paragraph? Greedy fits the maximum words per line (up to the
shrink cap), so it achieves the minimum possible line count. If Word's
line count equals greedy's for every matchable body paragraph, then
Word's breaker is "minimum line count, then balance" — the lexicographic
objective (H1 + H4) — and the round-13 DP failed precisely because it
added lines to reduce per-line cost.

Method: for every docx paragraph with >= 10 words, extract Word's and
WC r26's line partitions with the round-15 stream matcher (shared with
break_objective.py) and compare line counts and sum 100|r|^3 (last line
free). Paragraphs that do not match in either PDF (headings, table
cells, footnotes, captions) are reported as unmatched, not counted.
"""
import sys

sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round15/scripts')
sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/scripts')
from break_objective import (  # noqa: E402
    R14, build_stream, docx_paras, metrics, partition_from_stream)
from para275 import load  # noqa: E402


def main():
    paras = docx_paras()
    wstream = build_stream(load(R14 + 'word-bbox.xml'))
    cstream = build_stream(load(R14 + 'wordcraft-bbox.xml'))
    print(f'paragraphs: {len(paras)}; Word stream {len(wstream)} words, '
          f'WC stream {len(cstream)} words')
    eq = fewer = more = 0
    cost_word_wins = cost_wc_wins = cost_tie = 0
    divergent = []
    unmatched = 0
    for idx, pw in enumerate(paras):
        if len(pw) < 10:
            continue
        wp = partition_from_stream(wstream, pw)
        cp = partition_from_stream(cstream, pw)
        if not wp or not cp:
            unmatched += 1
            continue
        mw, mc = metrics(wp), metrics(cp)
        if mw['lines'] == mc['lines']:
            eq += 1
        elif mw['lines'] < mc['lines']:
            fewer += 1
            divergent.append((idx, len(pw), mw['lines'], mc['lines'], 'Word FEWER'))
        else:
            more += 1
            divergent.append((idx, len(pw), mw['lines'], mc['lines'], 'Word MORE'))
        # Cost comparison is meaningful only where the break sequences
        # actually differ; identical partitions tie by construction.
        same_breaks = [l['n'] for l in wp] == [l['n'] for l in cp]
        if mw['lines'] == mc['lines'] and not same_breaks:
            if mw['sum100r3'] < mc['sum100r3'] - 0.5:
                cost_word_wins += 1
            elif mc['sum100r3'] < mw['sum100r3'] - 0.5:
                cost_wc_wins += 1
                divergent.append((idx, len(pw), mw['lines'], mc['lines'],
                                  f'breaks differ, cost: WC wins {mc["sum100r3"]:.1f} < Word {mw["sum100r3"]:.1f}'))
            else:
                cost_tie += 1
    print(f'matched paragraphs (>=10 words): {eq + fewer + more} '
          f'(unmatched: {unmatched})')
    print(f'line count: EQUAL {eq}, Word FEWER {fewer}, Word MORE {more}')
    print(f'where line counts tie AND breaks differ, sum100|r|^3 (full lines, '
          f'last line free): Word wins {cost_word_wins}, WC wins {cost_wc_wins}, '
          f'tie {cost_tie}')
    print('--- divergent paragraphs ---')
    for d in divergent:
        print(f'  para {d[0]} ({d[1]} words): Word {d[2]} lines vs WC {d[3]} lines — {d[4]}')


if __name__ == '__main__':
    main()
