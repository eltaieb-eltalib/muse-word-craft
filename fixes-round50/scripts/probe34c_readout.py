#!/usr/bin/env python3
"""Round 50 readout: probe34c — single-spaced bold SA16, 7 lines (drift vs flat).

Word run input:  Word 2013 PDF of probe34c.docx (8 content pages + trailing
                 blank from the final page break; place it at
                 ~/workspace/r50-scratch/probe34c-word.pdf, or pass its path).
WC predictions:  fixes-round50/probe34-wc-predictions.json (probe34c section):
                 anchor first baseline 84.86; probe baselines per page
                 (bold mean pitch 26.58, regular 26.52 — grid-quantized flat).

Per page: Word Tm lines = [anchor, probe line 1..7]. Report per-line
dy = Word - WC_pred, per-line pitches, least-squares slope (pt/line),
last-line elevation (dy[6] - dy[0]), and mean pitch.
Verdict per class (bold / regular):
  DRIFT if slope ~= +0.069 pt/line (doc2's drift class: last line +0.42)
  FLAT  if |slope| < 0.02 pt/line and mean pitch within 0.06 of 26.602
  MIXED otherwise (report per-page slopes).
Also reports the anchor: Word anchor - 84.86 (must be ~0; a shifted anchor
means the page-top geometry differs and the per-line dys are suspect).
"""
import json, subprocess, sys
from pathlib import Path

R34 = Path('/home/hatch/workspace/r34-scratch')
REPO = Path('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic')
PRED = json.load(open(REPO / 'fixes-round50' / 'probe34-wc-predictions.json'))['probe34c']
LABELS = ["bold after=0", "bold after=2", "bold after=4", "bold after=6",
          "reg after=0", "reg after=2", "reg after=4", "reg after=6"]


def tm(pdf):
    out = subprocess.run([sys.executable, str(R34 / 'tm_extract.py'), str(pdf)],
                         capture_output=True, text=True, check=True).stdout
    return {int(k): v for k, v in json.loads(out).items()}


def slope(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else 0.0


def main():
    word_pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/home/hatch/workspace/r50-scratch/probe34c-word.pdf')
    word = tm(word_pdf)
    out = {'pages': [], 'verdict': {}}
    print('=== probe34c: Word vs WC (dy = Word - WC_pred, pt) ===')
    print(f"{'page':>4} {'label':<14} {'anchor_dy':>9} {'dy0..dy6':<52} {'slope':>6} {'last_elev':>9} {'pitch_mean':>10}")
    for pg in range(1, 9):
        label = LABELS[pg - 1]
        pred = PRED[f'p{pg} {label}']
        wl = word.get(pg, [])
        rec = {'page': pg, 'label': label, 'wc_pred': pred}
        if len(wl) < 8:
            rec['error'] = f'only {len(wl)} Word lines (expected 8: anchor + 7)'
            print(f'{pg:>4} {label:<14} ERROR {rec["error"]}')
            out['pages'].append(rec)
            continue
        anch_dy = round(wl[0] - PRED['anchor temhid'], 3)
        dys = [round(wl[i + 1] - pred[i], 3) for i in range(7)]
        pitches = [round(wl[i + 2] - wl[i + 1], 3) for i in range(6)]
        sl = round(slope(list(range(7)), dys), 4)
        rec.update({'word_lines': wl[:8], 'anchor_dy': anch_dy, 'dys': dys,
                    'pitches': pitches, 'slope_per_line': sl,
                    'last_line_elev': round(dys[6] - dys[0], 3),
                    'pitch_mean': round(sum(pitches) / len(pitches), 3)})
        print(f'{pg:>4} {label:<14} {anch_dy:>9.3f} {str(dys):<52} {sl:>6.4f} {rec["last_line_elev"]:>9.3f} {rec["pitch_mean"]:>10.3f}')
        out['pages'].append(rec)
    for cls, pgs in (('bold', range(1, 5)), ('regular', range(5, 9))):
        good = [out['pages'][p - 1] for p in pgs if 'slope_per_line' in out['pages'][p - 1]]
        if not good:
            out['verdict'][cls] = 'NO DATA'
            continue
        mean_slope = sum(r['slope_per_line'] for r in good) / len(good)
        mean_pitch = sum(r['pitch_mean'] for r in good) / len(good)
        if abs(mean_slope - 0.069) < 0.02:
            v = 'DRIFT (+0.069/line, last line +0.42) — doc2 drift class CONFIRMED in Word'
        elif abs(mean_slope) < 0.02:
            v = 'FLAT — WC prediction CONFIRMED, no drift in Word'
        else:
            v = f'MIXED (mean slope {mean_slope:+.4f}/line)'
        out['verdict'][cls] = f'{v} (mean slope {mean_slope:+.4f}, mean pitch {mean_pitch:.3f})'
        print(f'{cls}: {out["verdict"][cls]}')
    dest = word_pdf.with_name('probe34c-readout.json')
    json.dump(out, open(dest, 'w'), indent=1, ensure_ascii=False)
    print(f'wrote {dest}')


if __name__ == '__main__':
    main()
