# NOTE (Round 50, Tm re-classification r50o_rawtm.py): the bbox-based
# DROP/FLOOR/CEIL classification in this script is VOID — it measures ink
# tops, which do not track the baseline for Arabic text (222/359 cells
# disagree with raw Tm). Kept as the record of how the void result was
# produced; the dump parsing + docx feature extraction remain valid and
# are consumed by r50o_rawtm.py. Do NOT use its word_dec for decisions.
#!/usr/bin/env python3
"""Round 50 step 1c: per-cell Word first baseline via POSITION matching
+ Tm snap. Word's p91 text layer garbles digits (ToUnicode scrambled), so
text matching fails for number cells; positions match to ~0.05 pt.
For each dump cell: WC first-line words -> nearest Word word by position
(|dy|<=6, |dx|<=5, any text) -> dy = median(WC_yMin - Word_yMin) ->
Word_first_est = wc_first - dy -> snap to nearest Word Tm baseline
(tol 0.15) -> classify DROP/FLOOR/CEIL vs floor02(v)."""
import json, re, subprocess, sys
from collections import Counter
sys.path.insert(0, '/home/hatch/workspace/r50-scratch')
from r50g_cells import parse_dump, docx_tables, floor02, classify
from r50i_cellmatch import parse_bbox, norm

def tm(pdf):
    out = subprocess.run([sys.executable, '/home/hatch/workspace/r34-scratch/tm_extract.py', pdf],
                         capture_output=True, text=True, check=True).stdout
    return {int(k): v for k, v in json.loads(out).items()}

def match_cells(dump_path, docx_path, wc_bbox, word_bbox, word_pdf, pages):
    cells = parse_dump(dump_path)
    dt, ntbl = docx_tables(docx_path)
    WB = parse_bbox(word_bbox)
    WCB = parse_bbox(wc_bbox)
    WT = tm(word_pdf)
    rows = []
    for c in cells:
        if c['page'] not in pages:
            continue
        ti, ri = c['table'], c['rowseq'] - 1
        ci = c['path'][2] if len(c['path']) > 2 else None
        d = dt.get((ti, ri, ci), {}) if ci is not None else {}
        v, shift = c['v'], c['shift']
        asc = c['lines'][0][2] if c['lines'] else c['pitch'] * 0.75
        target_y = (v + shift) - asc
        x0, x1 = c['x'] + c['left'] - 2.0, c['x'] + c['right'] + 2.0
        wc_first = round(v + shift, 3)
        f = floor02(v)
        vmod = round(v - f, 3)
        cand = [w for w in WCB.get(c['page'], [])
                if abs(w[1] - target_y) <= 2.0 and x0 <= w[0] <= x1]
        dys, nwords, text_agree = [], 0, 0
        for (cx0, cy0, cx1, cy1, ct) in cand:
            cands = [w for w in WB.get(c['page'], [])
                     if abs(w[1] - cy0) <= 6.0 and abs(w[0] - cx0) <= 5.0]
            if not cands:
                continue
            w = min(cands, key=lambda w2: abs(w2[1] - cy0) + abs(w2[0] - cx0))
            dys.append(cy0 - w[1])
            nwords += 1
            if norm(w[4]) == norm(ct):
                text_agree += 1
        dys.sort()
        dy = dys[len(dys) // 2] if dys else None
        word_est = round(wc_first - dy, 3) if dy is not None else None
        word_first, snap_d = None, None
        if word_est is not None:
            cands = [(abs(t - word_est), t) for t in WT.get(c['page'], [])]
            if cands:
                snap_d, word_first = min(cands)
                if snap_d > 0.15:
                    word_first, snap_d = None, None
        wcls = classify(word_first, v) if word_first is not None else 'UNMATCHED'
        va = d.get('valign', 'top')
        # r49 vAlign rule WITH the pitch gate on both branches (r49 section 5a):
        # top: DROP iff pitch_mod > 0.06 AND vmod < 0.044; center: never DROP,
        # CEIL iff pitch_mod > 0.06 AND vmod > 0.087. (An earlier version of this
        # matcher omitted the pitch gate and falsely flagged 3 probe30b cells.)
        _pm = (c['pitch'] % 0.12) > 0.06
        probe_pred = ('CEIL' if (_pm and vmod > 0.087) else 'FLOOR') if va == 'center' else ('DROP' if (_pm and vmod < 0.044) else 'FLOOR')
        eng_pred = 'DROP' if ((c['pitch'] % 0.12) > 0.06 and vmod < 0.044) else 'FLOOR'
        nlines = c['l1'] - c['l0'] if c['l1'] > c['l0'] else len(c['lines'])
        dy_calc = round((v - c['asc']) - c['row_top'] - c['cell_top'], 3)
        rows.append({'page': c['page'], 'table': ti, 'rowseq': c['rowseq'], 'col': ci,
                     'para': c['path'][3] if len(c['path']) > 3 else -1,
                     'valign_decl': va, 'n_lines': nlines, 'n_paras': d.get('n_paras'),
                     'first_text': (d.get('first_text') or '')[:30], 'first_font': d.get('first_font'),
                     'v': round(v, 3), 'vmod': vmod, 'pitch': round(c['pitch'], 3),
                     'pitch_mod': round(c['pitch'] % 0.12, 3),
                     'asc': round(c['asc'], 3), 'asc_mod': round(c['asc'] % 0.12, 3),
                     'desc_mod': round(c['desc'] % 0.12, 3) if c['desc'] else None,
                     'row_h': round(c['row_h'], 3), 'row_top': round(c['row_top'], 3),
                     'dy_calc': dy_calc, 'align_dy': round(c['align_dy'], 3),
                     'cell_top': round(c['cell_top'], 3), 'cell_end': round(c['cell_end'], 3),
                     'wc_first': wc_first, 'wc_dec': 'DROP' if (v + shift) < f - 0.06 else 'FLOOR',
                     'word_first': word_first, 'word_est': word_est, 'word_dec': wcls,
                     'dy': round(dy, 3) if dy is not None else None,
                     'match_words': nwords, 'text_agree': text_agree,
                     'probe_pred': probe_pred, 'eng_pred': eng_pred})
    return rows

if __name__ == '__main__':
    rows = match_cells('/home/hatch/workspace/r34-scratch/anchor.log',
                       '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.docx',
                       '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round33/wordcraft-bbox.xml',
                       '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/comparison-baseline/word-bbox.xml',
                       '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf',
                       set(range(86, 92)))
    json.dump(rows, open('/home/hatch/workspace/r50-scratch/thesis-cells-word2.json', 'w'), ensure_ascii=False, indent=1)
    print(f'cells pp86-91: {len(rows)}; Word-matched: {sum(1 for r in rows if r["word_dec"] != "UNMATCHED")}')
    print('word_dec:', Counter(r['word_dec'] for r in rows))
    m = [r for r in rows if r['word_dec'] != 'UNMATCHED']
    print('matched: probe errors:', sum(1 for r in m if r['probe_pred'] != r['word_dec']),
          ' eng errors:', sum(1 for r in m if r['eng_pred'] != r['word_dec']),
          ' wc==word:', sum(1 for r in m if r['wc_dec'] == r['word_dec']))
    print('matched by n_lines:')
    for nl in sorted(set(r['n_lines'] for r in m)):
        sub = [r for r in m if r['n_lines'] == nl]
        print(f'  n_lines={nl}: n={len(sub)} word={dict(Counter(r["word_dec"] for r in sub))} '
              f'probe_err={sum(1 for r in sub if r["probe_pred"] != r["word_dec"])} '
              f'eng_err={sum(1 for r in sub if r["eng_pred"] != r["word_dec"])} '
              f'wc_agree={sum(1 for r in sub if r["wc_dec"] == r["word_dec"])}')
    print('unmatched by n_lines:', Counter(r['n_lines'] for r in rows if r['word_dec'] == 'UNMATCHED'))
    print('unmatched sample:', [(r['page'], r['table'], r['rowseq'], r['col'], r['first_text']) for r in rows if r['word_dec'] == 'UNMATCHED'][:8])
    print('text agreement on matched words:', sum(r['text_agree'] for r in m), '/', sum(r['match_words'] for r in m))
