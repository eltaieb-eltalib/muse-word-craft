#!/usr/bin/env python3
"""Round 18 — analyse the greedy breaker's fit-test log (FITLOG lines).

Questions:
  (i) kern-affected word width: does the word Word breaks early from
      («وتأتي» para 275 L6, «معها،» para 236 L8) measure wider in Word
      than in WordCraft, so it genuinely does not fit even with shrink?
  (ii) sub-point fit-test difference: is the engine's fit-test margin at
      the decision a fraction of a point, so any tiny difference flips it?

Data:
  fit-log.txt : FITLOG PARA / LINE / FIT lines from the instrumented
                wordcraft-cli render (WC_FIT_LOG=1), r32.
  Word bbox   : fixes-round14/word-bbox.xml
  WC r32 bbox : fixes-round18/wordcraft-bbox.xml (same engine as the log)

Method:
  * Identify log paras by matching each PARA event's opening words
    against docx_paras() (max shared leading words, >= 4, strictly
    best); para 275 / 236 are the targets.
  * Reconstruct the greedy lines from LINE events; find L6 (para 275)
    and L8 (para 236) and their FIT decision events (engine-exact
    x / advance / auto_space_after / kern / word_from / space_w /
    shrink / right_edge / margin / overrun).
  * Comparison kept lines: every shrink-fit line Word kept (round-17
    alignment: Word partition vs greedy LINE events), with a similar
    overrun — compare its FIT margin / shrink / kern.
  * Word-side width check (justification-free): the sum of the common
    words' ink widths (x1-x0 per word) in Word's PDF vs WC's PDF.
    Positions are justification-contaminated (13 vs 14 words spread
    over the same column); a word's own ink width is not. A sum that
    agrees means WordCraft's word widths match Word's for the prefix.
    Per-word diffs >= 0.15 pt are listed individually.
  * Early-word ink width: «وتأتي» (Word L7 first word vs WC L6 last
    word) and «معها،» (Word L9 first word vs WC L8 last word) — same
    word, same font, spaces on both sides, so the ink widths are
    directly comparable.
"""
import sys

sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round15/scripts')
sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/scripts')
from break_objective import (  # noqa: E402
    R14, build_stream, docx_paras, find_para_lines2, partition_from_stream)
from para275 import load  # noqa: E402

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/'
R18 = BASE + 'fixes-round18/'
WORD_BBOX = R14 + 'word-bbox.xml'
WC_BBOX = R18 + 'wordcraft-bbox.xml'


def parse_log(path):
    paras, lines, fits = {}, [], []
    with open(path, encoding='utf-8') as f:
        for raw in f:
            if not raw.startswith('FITLOG\t'):
                continue
            p = raw.rstrip('\n').split('\t')
            if p[1] == 'PARA':
                paras[int(p[2])] = {'head': p[3], 'shrink_spaces': p[4] == 'true',
                                    'compat': int(p[5]), 'ind_l': float(p[6]),
                                    'ind_r': float(p[7])}
            elif p[1] == 'LINE':
                lines.append({'para': int(p[2]), 'line': int(p[3]),
                              'c0': int(p[4]), 'c1': int(p[5]),
                              'left': float(p[6]), 'right': float(p[7]),
                              'text': p[8] if len(p) > 8 else ''})
            elif p[1] == 'FIT':
                fits.append({'para': int(p[2]), 'line': int(p[3]),
                             'j': int(p[4]), 'kind': p[5], 'text': p[6],
                             'x': float(p[7]), 'adv': float(p[8]),
                             'asa': float(p[9]), 'kern': float(p[10]),
                             'word_from': float(p[11]), 'space_w': float(p[12]),
                             'shrink': float(p[13]), 'right': float(p[14]),
                             'lhs': float(p[15]), 'rhs': float(p[16]),
                             'margin': float(p[17]), 'word_arg': float(p[18]),
                             'overrun': float(p[19]), 'fits': p[20] == 'true',
                             'would_wrap': p[21] == 'true'})
    return paras, lines, fits


def shared_leading(a, b):
    n = 0
    for x, y in zip(a, b):
        if x == y:
            n += 1
        else:
            break
    return n


def match_paras(paras, docx):
    """log para -> docx idx, by max shared leading words (>= 4, strictly best)."""
    out = {}
    for pi, info in paras.items():
        head_words = info['head'].split()
        scored = sorted(((shared_leading(head_words, pw), idx)
                         for idx, pw in enumerate(docx)), reverse=True)
        if scored and scored[0][0] >= 4 and (len(scored) == 1 or scored[0][0] > scored[1][0]):
            out[pi] = scored[0][1]
    return out


def logical_words(wline):
    """(page, y, words) -> words in logical order: [(x0, x1, text)].
    find_para_lines2 already returns them in paragraph (logical) order."""
    return list(wline[2])


def main():
    paras, lines, fits = parse_log(R18 + 'fit-log.txt')
    print(f'PARA events: {len(paras)}; LINE events: {len(lines)}; '
          f'FIT events: {len(fits)}')
    docx = docx_paras()
    print(f'docx paragraphs: {len(docx)}')
    log2docx = match_paras(paras, docx)
    print(f'log paras matched to a docx para: {len(log2docx)} of {len(paras)}')
    docx2log = {v: k for k, v in log2docx.items()}

    by_para_lines = {}
    for l in lines:
        by_para_lines.setdefault(l['para'], []).append(l)
    by_para_fits = {}
    for ft in fits:
        by_para_fits.setdefault((ft['para'], ft['line']), []).append(ft)

    wstream = build_stream(load(WORD_BBOX))
    cstream = build_stream(load(WC_BBOX))

    # --- target lines ---
    for idx, line_no, last_word in ((275, 6, 'وتأتي'), (236, 8, 'معها،')):
        pi = docx2log.get(idx)
        pw = docx[idx]
        print(f'\n=== docx para {idx} (log para {pi}), greedy line {line_no} '
              f'— Word breaks early before «{last_word}» ===')
        if pi is None:
            print('  !! no log para matched this docx para')
            continue
        print(f'  PARA: shrink_spaces={paras[pi]["shrink_spaces"]} '
              f'compat={paras[pi]["compat"]} indent_l={paras[pi]["ind_l"]:.2f} '
              f'indent_r={paras[pi]["ind_r"]:.2f}')
        glines = sorted(by_para_lines.get(pi, []), key=lambda l: l['line'])
        print(f'  greedy lines in log: {len(glines)}')
        if line_no >= len(glines):
            print(f'  !! line {line_no} not in log')
            continue
        gl = glines[line_no]
        gwords = gl['text'].split()
        print(f'  L{line_no}: clusters {gl["c0"]}..{gl["c1"]} '
              f'left={gl["left"]:.4f} right={gl["right"]:.4f} '
              f'words={len(gwords)} last4={gwords[-4:]}')
        evs = sorted(by_para_fits.get((pi, line_no), []), key=lambda e: e['j'])
        print(f'  FIT events on L{line_no}: {len(evs)}')
        for e in evs:
            print(f'    j={e["j"]} {e["kind"]} «{e["text"]}» x={e["x"]:.4f} '
                  f'adv={e["adv"]:.4f} asa={e["asa"]:.4f} kern={e["kern"]:+.4f} '
                  f'word_from={e["word_from"]:.4f} space_w={e["space_w"]:.4f} '
                  f'shrink={e["shrink"]:.4f} right={e["right"]:.4f} '
                  f'lhs={e["lhs"]:.4f} rhs={e["rhs"]:.4f} '
                  f'margin={e["margin"]:+.4f} (ex-tol {e["margin"] - 0.01:+.4f}) '
                  f'word_arg={e["word_arg"]:.4f} overrun={e["overrun"]:.4f} '
                  f'fits={e["fits"]} wrap={e["would_wrap"]}')
            cap_space = 0.25 * e['space_w']
            cap_word = 0.355 * e['word_arg']
            print(f'      shrink caps: 0.25*S={cap_space:.4f} '
                  f'0.355*word={cap_word:.4f} -> binds '
                  f'{"space" if cap_space < cap_word else "word"}; '
                  f'shrink/space_w={e["shrink"] / e["space_w"] if e["space_w"] else 0:.4f}')
        wp = partition_from_stream(wstream, pw)
        cp = partition_from_stream(cstream, pw)
        if wp and line_no < len(wp):
            print(f'  Word L{line_no}: n={wp[line_no]["n"]} '
                  f'first=«{wp[line_no]["first"]}» last=«{wp[line_no]["last"]}» '
                  f'overrun={wp[line_no]["overrun"]:.1f} r={wp[line_no]["r"]:+.3f}')
        if cp and line_no < len(cp):
            print(f'  WC   L{line_no}: n={cp[line_no]["n"]} '
                  f'first=«{cp[line_no]["first"]}» last=«{cp[line_no]["last"]}» '
                  f'overrun={cp[line_no]["overrun"]:.1f} r={cp[line_no]["r"]:+.3f}')

    # --- Word-side width check: sum of ink widths of the common words ---
    # (Positions are justification-contaminated: 13 vs 14 words spread
    # over the same column. A word's own ink width x1-x0 is not.)
    print('\n=== Word-side width check: sum of ink widths (common words) ===')
    for idx, line_no in ((275, 6), (236, 8)):
        pw = docx[idx]
        wlines = find_para_lines2(wstream, pw)
        clines = find_para_lines2(cstream, pw)
        if line_no >= len(wlines) or line_no >= len(clines):
            print(f'para {idx}: Word {len(wlines)} lines, WC {len(clines)} lines')
            continue
        wl = logical_words(wlines[line_no])
        cl = logical_words(clines[line_no])
        # Word tuples are (x0, x1, text); the common words are the first
        # len(wl) words of WC's line (Word broke early: its line is the
        # prefix of the greedy line).
        n_common = len(wl)
        w_sum = sum(w[1] - w[0] for w in wl)
        c_sum = sum(w[1] - w[0] for w in cl[:n_common])
        print(f'para {idx} L{line_no}: {n_common} common words; '
              f'Word ink-width sum={w_sum:.2f} pt, '
              f'WC ink-width sum={c_sum:.2f} pt, '
              f'diff (Word - WC)={w_sum - c_sum:+.2f} pt')
        for a, b in zip(wl, cl[:n_common]):
            d = (a[1] - a[0]) - (b[1] - b[0])
            if abs(d) >= 0.15:
                print(f'    «{a[2]}»: Word {a[1] - a[0]:.2f} vs '
                      f'WC {b[1] - b[0]:.2f} (diff {d:+.2f})')

    # --- «وتأتي» / «معها،» ink width ---
    print('\n=== early-word ink width (Word next line vs WC early line) ===')
    pw = docx[275]
    wlines = find_para_lines2(wstream, pw)
    clines = find_para_lines2(cstream, pw)
    w7 = logical_words(wlines[7])[0]
    c6 = logical_words(clines[6])[-1]
    print(f'  «وتأتي»: Word L7 first word ink width={w7[1] - w7[0]:.2f} pt; '
          f'WC L6 last word ink width={c6[1] - c6[0]:.2f} pt; '
          f'diff={(w7[1] - w7[0]) - (c6[1] - c6[0]):+.2f} pt')
    pw = docx[236]
    wlines = find_para_lines2(wstream, pw)
    clines = find_para_lines2(cstream, pw)
    w9 = logical_words(wlines[9])[0]
    c8 = logical_words(clines[8])[-1]
    print(f'  «معها،»: Word L9 first word ink width={w9[1] - w9[0]:.2f} pt; '
          f'WC L8 last word ink width={c8[1] - c8[0]:.2f} pt; '
          f'diff={(w9[1] - w9[0]) - (c8[1] - c8[0]):+.2f} pt')

    # --- kept-line comparison ---
    print('\n=== kept shrink lines with a similar overrun (comparison) ===')
    kept = []
    for idx, pw in enumerate(docx):
        if len(pw) < 10 or idx not in docx2log:
            continue
        pi = docx2log[idx]
        wp = partition_from_stream(wstream, pw)
        if not wp:
            continue
        glines = sorted(by_para_lines.get(pi, []), key=lambda l: l['line'])
        pos = 0
        gstart = {}
        for li, l in enumerate(glines):
            gstart[pos] = (li, l)
            pos += len(l['text'].split())
        pos = 0
        for wl in wp:
            if pos not in gstart:
                pos += wl['n']
                continue
            gli, gl = gstart[pos]
            if wl['n'] == len(gl['text'].split()):
                for e in sorted(by_para_fits.get((pi, gli), []),
                                key=lambda e: e['j']):
                    if e['fits'] and 5.0 <= e['overrun'] <= 20.0:
                        kept.append({'para': idx, 'line': gli,
                                     'overrun': e['overrun'],
                                     'margin': e['margin'],
                                     'shrink': e['shrink'],
                                     'kern': e['kern'],
                                     'space_w': e['space_w'],
                                     'word_arg': e['word_arg'],
                                     'text': e['text']})
                        break
            pos += wl['n']
    kept.sort(key=lambda k: abs(k['overrun'] - 11.2))
    print(f'kept shrink lines with engine overrun in [5, 20] pt: {len(kept)}')
    for k in kept[:12]:
        print(f'  para {k["para"]} L{k["line"]} «{k["text"]}» '
              f'overrun={k["overrun"]:.4f} margin={k["margin"]:+.4f} '
              f'shrink={k["shrink"]:.4f} kern={k["kern"]:+.4f} '
              f'space_w={k["space_w"]:.4f} word_arg={k["word_arg"]:.4f}')
    if kept:
        ovs = sorted(k['overrun'] for k in kept)
        mgs = sorted(k['margin'] for k in kept)
        print(f'  kept overrun range: {ovs[0]:.2f}..{ovs[-1]:.2f} pt; '
              f'margin range: {mgs[0]:+.4f}..{mgs[-1]:+.4f} pt')
        print('  tightest kept lines by margin (which cap binds?):')
        for k in sorted(kept, key=lambda k: k['margin'])[:10]:
            cap_space = 0.25 * k['space_w']
            cap_word = 0.355 * k['word_arg']
            print(f'    para {k["para"]} L{k["line"]} «{k["text"]}» '
                  f'margin={k["margin"]:+.4f} overrun={k["overrun"]:.4f} '
                  f'shrink={k["shrink"]:.4f} '
                  f'caps 0.25*S={cap_space:.4f} 0.355*word={cap_word:.4f} '
                  f'-> binds {"space" if cap_space < cap_word else "word"}')

    # --- (A) the «لمنتج» split fragment in Word's bbox ---
    print('\n=== (A) Word bbox fragments on para 275 L6 ===')
    wlines = find_para_lines2(wstream, docx[275])
    pi6, y6, _ = wlines[6]
    pages = load(WORD_BBOX)
    page = pages[pi6 - 1]
    row = sorted([w for w in page if abs(w[1] - y6) <= 6],
                 key=lambda w: w[0])
    print(f'  Word para 275 L6: page {pi6} y={y6:.2f}; '
          f'{len(row)} bbox fragments on that row:')
    for w in row:
        print(f'    x0={w[0]:7.2f} x1={w[2]:7.2f} w={w[2] - w[0]:6.2f} «{w[4]}»')

    # --- (C) per-word x0 agreement, common words ---
    print('\n=== (C) per-word x0 agreement (Word vs WC, common words) ===')
    for idx, line_no in ((275, 6), (236, 8)):
        pw = docx[idx]
        wlines = find_para_lines2(wstream, pw)
        clines = find_para_lines2(cstream, pw)
        wl = logical_words(wlines[line_no])
        cl = logical_words(clines[line_no])
        print(f'para {idx} L{line_no}:')
        for a, b in zip(wl, cl):
            print(f'  «{a[2]}»: Word x0={a[0]:.2f} WC x0={b[0]:.2f} '
                  f'dx0={a[0] - b[0]:+.2f} | Word ink={a[1] - a[0]:.2f} '
                  f'WC ink={b[1] - b[0]:.2f} dink={(a[1] - a[0]) - (b[1] - b[0]):+.2f}')


if __name__ == '__main__':
    main()
