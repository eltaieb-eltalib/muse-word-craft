#!/usr/bin/env python3
"""Round 50 readout: probe34d — LTR option-branch separator (glyph vs indent/spacing).

Word run input:  Word 2013 PDF of probe34d.docx (4 content pages + trailing
                 blank from the final page break; place it at
                 ~/workspace/r50-scratch/probe34d-word.pdf, or pass its path).
WC predictions:  fixes-round50/probe34-wc-predictions.json (probe34d section):
                 identical first baseline 100.51 for all 4 variants, pitch 18.51.
Variants (one per page): d1 circle-only (U+25CB first, no indent, sa=0);
d2 indent+sa-only (ind left=454, sa=2.0pt, NO circle); d3 plain control;
d4 full POM-option geometry (circle + indent + sa=2.0).
Decisive fact: the probe paras are LTR (bidi=False), so WC applies NO grid
shift — the WC rendered first baseline 100.51 IS the natural v_ex, and
dy0(variant) = 100.51 - Word_first(variant) directly.
POM reference: regular body dy0 ~+0.30 (Word_asc 1867), option cluster
dy0 ~+0.41 (Word_asc 1852) — the option first line sits ~0.11 pt HIGHER
(one grid step) than the regular prediction.
Verdict (relative to the d3 control):
  d1-d3 ~= -0.11 and d2-d3 ~= 0    -> GLYPH (the U+25CB first character)
  d2-d3 ~= -0.11 and d1-d3 ~= 0    -> INDENT/SPACING (ind 454 + sa 2.0)
  both ~= -0.11                    -> BOTH contribute (or confounded)
  both ~= 0 (and d4-d3 ~= -0.11)   -> NEITHER: the POM option offset comes
                                     from something else entirely
  d4-d3 ~= 0                       -> the POM option cluster does NOT
                                     reproduce in this probe at all
Absolute check per variant: dy0 vs +0.30 (regular) / +0.41 (option).
Also reports per-page pitch (Word lines 2..n) vs WC 18.51 and the anchor
dy (Word anchor - 82.34; must be ~0).
"""
import json, subprocess, sys
from pathlib import Path

R34 = Path('/home/hatch/workspace/r34-scratch')
REPO = Path('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic')
PRED = json.load(open(REPO / 'fixes-round50' / 'probe34-wc-predictions.json'))['probe34d']
V_EX = 100.51  # WC rendered first baseline == natural v (LTR, no grid shift)
ANCHOR_WC = 82.34
LABELS = ['d1 circle-only', 'd2 indent+sa-only', 'd3 plain control', 'd4 full option geom']


def tm(pdf):
    out = subprocess.run([sys.executable, str(R34 / 'tm_extract.py'), str(pdf)],
                         capture_output=True, text=True, check=True).stdout
    return {int(k): v for k, v in json.loads(out).items()}


def main():
    word_pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/home/hatch/workspace/r50-scratch/probe34d-word.pdf')
    word = tm(word_pdf)
    out = {'pages': [], 'verdict': {}}
    print('=== probe34d: Word first baseline per variant (dy0 = 100.51 - Word_first) ===')
    print(f"{'page':>4} {'variant':<20} {'anchor_dy':>9} {'Word_first':>10} {'dy0':>6} {'n_lines':>7} {'pitch_mean':>10}")
    firsts = {}
    for pg in range(1, 5):
        wl = word.get(pg, [])
        rec = {'page': pg, 'label': LABELS[pg - 1]}
        if len(wl) < 2:
            rec['error'] = f'only {len(wl)} Word lines on p{pg}'
            print(f'{pg:>4} {LABELS[pg - 1]:<20} ERROR {rec["error"]}')
            out['pages'].append(rec)
            continue
        anch_dy = round(wl[0] - ANCHOR_WC, 3)
        first = wl[1]
        dy0 = round(V_EX - first, 3)
        pitches = [round(wl[i + 1] - wl[i], 3) for i in range(1, len(wl) - 1)]
        rec.update({'word_lines': wl, 'anchor_dy': anch_dy, 'word_first': first, 'dy0': dy0,
                    'n_lines': len(wl) - 1,
                    'pitch_mean': round(sum(pitches) / len(pitches), 3) if pitches else None})
        firsts[LABELS[pg - 1]] = first
        print(f'{pg:>4} {LABELS[pg - 1]:<20} {anch_dy:>9.3f} {first:>10.2f} {dy0:>6.3f} {len(wl)-1:>7} {str(rec["pitch_mean"]):>10}')
        out['pages'].append(rec)
    if len(firsts) == 4:
        d = {k: round(firsts[k] - firsts['d3 plain control'], 3) for k in firsts}
        dy0 = {r['label']: r['dy0'] for r in out['pages'] if 'dy0' in r}
        out['verdict']['relative_to_d3'] = d
        out['verdict']['dy0'] = dy0
        print(f"relative to d3: d1={d['d1 circle-only']:+.3f} d2={d['d2 indent+sa-only']:+.3f} d4={d['d4 full option geom']:+.3f}")
        print(f"dy0: {dy0} (regular ~+0.30, option ~+0.41)")
        low = lambda x: abs(x + 0.11) <= 0.06
        zero = lambda x: abs(x) <= 0.06
        d1, d2, d4 = d['d1 circle-only'], d['d2 indent+sa-only'], d['d4 full option geom']
        if low(d1) and zero(d2):
            v = 'GLYPH: the U+25CB first character drives the option offset'
        elif low(d2) and zero(d1):
            v = 'INDENT/SPACING: ind 454 + sa 2.0 drives the option offset'
        elif low(d1) and low(d2):
            v = 'BOTH: glyph and indent/spacing each reproduce the offset (confounded)'
        elif zero(d1) and zero(d2) and low(d4):
            v = 'NEITHER alone: the offset needs the FULL option geometry (glyph AND indent/spacing)'
        elif zero(d4):
            v = 'NO REPRODUCTION: the POM option cluster does not reproduce in this probe'
        else:
            v = f'UNCLEAR (d1={d1:+.3f} d2={d2:+.3f} d4={d4:+.3f})'
        out['verdict']['mechanism'] = v
        print(f'verdict: {v}')
    dest = word_pdf.with_name('probe34d-readout.json')
    json.dump(out, open(dest, 'w'), indent=1, ensure_ascii=False)
    print(f'wrote {dest}')


if __name__ == '__main__':
    main()
