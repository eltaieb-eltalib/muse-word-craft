#!/usr/bin/env python3
"""Round 50 readout: probe34n — number-cell pitch (candidate A vs B).

Word run input:  Word 2013 PDF of probe34n.docx (2 pages; place it at
                 ~/workspace/r50-scratch/probe34n-word.pdf, or pass its path).
WC predictions:  fixes-round50/probe34-wc-predictions.json (probe34n section):
                 number pitch CONSTANT 15.48 on every row, both vAligns.
Candidates for Word's 18.00 pt pitch (probe33: 18.00-18.12 vs WC 15.44):
  A: (Calibri asc 10.474 + SA desc 5.258) x 1.15 = 18.09 -> pitch CONSTANT
     18.00 across all (before, after) rows.
  B: line height + before + after = 15.442 + b + a -> pitch TRACKS
     before+after (17.79 at (1.0,1.35), 20.14 at (2.0,2.7)).
Rows (before, after) pt: (0,0), (1.0,1.35), (1.0,0), (0,1.35), (2.0,2.7), (0.5,0.5).

Line map (WC Tm, verified against probe34n-wc.pdf, raw values):
  Both pages: anchor, header(merged label+number), then per row
     N1 (number line 1), LABEL, N2 (number line 2).
  P1 vAlign=center: LABEL sits at the midpoint (N1+N2)/2.
  P2 vAlign=top:    LABEL sits 2.52 BELOW N1 (SA asc 12.977 vs Calibri
     asc 10.474), EXCEPT row 5 (2.0, 2.7), where the number para's
     before=2.0 pushes N1 down so N1=257.54 and LABEL=258.02 are only
     0.48 pt apart and MERGE in the 0.5 pt clustered Tm (pitch then reads
     15.10) — ALWAYS use raw (ungrouped) Tm values with a 0.2 pt dedupe.
Matching: Word lines are matched to roles SEQUENTIALLY in y order (not by
nearest WC line), because Word's taller rows shift later rows down
cumulatively. Each page must have exactly 20 raw-deduped lines, else the
script flags the count and the assignment may be off.
Verdict per row: pitch vs A (18.00 +-0.12) vs B (15.442+b+a +-0.12).
Also reports per-row first-baseline dy (Word N1 - WC N1): P1 center rows
should sit ~-2.76 below floor (centering effect), P2 top rows ~0.00.
"""
import json, subprocess, sys, importlib.util
from pathlib import Path

R34 = Path('/home/hatch/workspace/r34-scratch')
REPO = Path('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic')
PRED = json.load(open(REPO / 'fixes-round50' / 'probe34-wc-predictions.json'))['probe34n']
ROWS = [tuple(r) for r in PRED['rows (before,after) pt']]
WC = {1: [84.86, 106.34, 125.3, 132.74, 140.78, 157.7, 165.38, 173.18, 191.42,
          198.38, 206.9, 222.86, 230.9, 238.34, 257.54, 265.34, 273.02, 292.1,
          299.54, 307.58],
      2: [84.86, 106.34, 125.3, 127.82, 140.78, 157.7, 159.14, 173.18, 191.42,
          192.98, 206.9, 222.86, 225.26, 238.34, 257.54, 258.02, 273.02, 292.1,
          294.14, 307.58]}  # raw-deduped (0.2 pt); P2 row5 N1=257.54 LABEL=258.02
# role order per page (raw-Tm order); 'H' = header merged line
ROLES = {1: ['anchor', 'H'] + [r for _ in range(6) for r in ('N1', 'LABEL', 'N2')],
         2: ['anchor', 'H'] + [r for _ in range(6) for r in ('N1', 'LABEL', 'N2')]}

spec = importlib.util.spec_from_file_location('tmex', str(R34 / 'tm_extract.py'))
tmex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tmex)


def tm_clustered(pdf):
    out = subprocess.run([sys.executable, str(R34 / 'tm_extract.py'), str(pdf)],
                         capture_output=True, text=True, check=True).stdout
    return {int(k): v for k, v in json.loads(out).items()}


def tm_raw(pdf):
    data, objs = tmex.parse_pdf(str(pdf))
    pages = tmex.find_pages(data, objs)
    out = {}
    for i, pnum in enumerate(pages):
        body = objs[pnum]
        h = tmex.mediabox_height(body)
        ys = []
        for stream in tmex.content_streams(data, objs, body):
            for m in tmex.TM.finditer(stream):
                a, b, c, d, e, f = (float(x) for x in m.groups())
                if abs(a - 1) < 0.01 and abs(b) < 0.01 and abs(c) < 0.01 and abs(abs(d) - 1) < 0.01:
                    ys.append(round(f if d < 0 else h - f, 3))
        out[i + 1] = sorted(ys)
    return out


def main():
    word_pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/home/hatch/workspace/r50-scratch/probe34n-word.pdf')
    cl = tm_clustered(word_pdf)
    raw = tm_raw(word_pdf)
    out = {'pages': [], 'verdict': {}}
    print('=== probe34n: Word number pitch per (before,after) row ===')
    print(f"{'page':>4} {'row':>3} {'(b,a)':<12} {'N1':>7} {'N2':>7} {'pitch':>6} {'candA 18.00':>11} {'candB':>6} {'verdict':<12} {'N1 dy':>6}")
    a_wins = b_wins = neither = 0
    for pg in (1, 2):
        wl = cl.get(pg, [])
        roles = ROLES[pg]
        rec = {'page': pg, 'valign': 'center' if pg == 1 else 'top', 'rows': []}
        # Always use raw Tm with a 0.2 pt dedupe: on P2 row 5, N1 and LABEL
        # are only 0.48 pt apart and merge in the 0.5 pt clustered Tm.
        lines = raw.get(pg, [])
        ded = []
        for y in lines:
            if not ded or y - ded[-1] > 0.2:
                ded.append(y)
        lines = ded
        if len(lines) != len(roles):
            rec['error'] = f'{len(lines)} raw-deduped lines, expected {len(roles)} roles; sequential assignment may be off'
            print(f'p{pg}: WARNING {rec["error"]}')
        # sequential assignment in y order
        vals = {}
        for role, y in zip(roles, lines):
            vals.setdefault(role, []).append(y)
        for ri, (b, a) in enumerate(ROWS):
            n1 = vals['N1'][ri] if ri < len(vals.get('N1', [])) else None
            n2 = vals['N2'][ri] if ri < len(vals.get('N2', [])) else None
            lab = vals['LABEL'][ri] if ri < len(vals.get('LABEL', [])) else None
            pitch = round(n2 - n1, 3) if n1 is not None and n2 is not None else None
            cand_b = round(15.442 + b + a, 3)
            if pitch is None:
                verdict = 'NO DATA'
            elif abs(pitch - 18.00) <= 0.12 and abs(pitch - cand_b) > 0.12:
                verdict = 'A (constant)'; a_wins += 1
            elif abs(pitch - cand_b) <= 0.12 and abs(pitch - 18.00) > 0.12:
                verdict = 'B (tracks b+a)'; b_wins += 1
            elif abs(pitch - 18.00) <= 0.12 and abs(pitch - cand_b) <= 0.12:
                verdict = 'A=B (overlap)'; a_wins += 1; b_wins += 1
            else:
                verdict = 'NEITHER'; neither += 1
            wc_n1 = WC[pg][2 + ri * 3]
            n1_dy = round(n1 - wc_n1, 3) if n1 is not None else None
            rec['rows'].append({'row': ri + 1, 'before': b, 'after': a, 'N1': n1, 'N2': n2,
                                'label': lab, 'pitch': pitch, 'candA': 18.00, 'candB': cand_b,
                                'verdict': verdict, 'N1_dy_vs_wc': n1_dy})
            print(f'{pg:>4} {ri+1:>3} {str((b, a)):<12} {str(n1):>7} {str(n2):>7} {str(pitch):>6} '
                  f'{"18.00":>11} {cand_b:>6} {verdict:<12} {str(n1_dy):>6}')
        out['pages'].append(rec)
    out['verdict'] = {'A_constant_wins': a_wins, 'B_tracks_wins': b_wins, 'neither': neither,
                      'overall': ('A (pitch constant 18.00)' if a_wins >= 7 else
                                  'B (pitch tracks before+after)' if b_wins >= 7 else 'UNDECIDED')}
    print(f"verdict: A={a_wins} B={b_wins} neither={neither} -> {out['verdict']['overall']} (majority of 12 required)")
    dest = word_pdf.with_name('probe34n-readout.json')
    json.dump(out, open(dest, 'w'), indent=1, ensure_ascii=False)
    print(f'wrote {dest}')


if __name__ == '__main__':
    main()
