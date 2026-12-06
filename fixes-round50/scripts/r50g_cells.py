#!/usr/bin/env python3
"""Round 50 step 1: cell-feature dump + separator hunt (preliminary run on the
OLD r61 anchor.log; final run uses the r62 dump build when it lands).

Joins, per cell first line:
  - dump: page, table(block), rowseq, col, para, row_top, row_h, v, shift,
    pitch, asc, desc, lines[] (per-line offset/pitch/asc), align_dy (new only)
  - docx: declared vAlign, cell margins, trHeight, #paras/cell, first-run
    font, first-char class
  - Word PDF Tm: nearest baseline to WC rendered first (v+shift), classified
    DROP/FLOOR/CEIL vs floor02(v)
  - WC r62 decision: DROP iff cell_first_baseline_drops(pitch, vmod)
  - probe vAlign rule (r49): top DROP iff vmod<0.044; center never DROP,
    CEIL iff vmod>0.087
Then confusion matrices per candidate separator feature.
"""
import json, re, subprocess, sys, zipfile
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET

NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
GRID, PHASE = 0.12, 0.02

def floor02(v):
    import math
    return PHASE + GRID * math.floor((v - PHASE) / GRID + 1e-9)

def classify(word_first, v):
    if word_first is None: return 'UNMATCHED'
    f = floor02(v)
    if abs(word_first - f) <= 0.06: return 'FLOOR'
    if abs(word_first - (f - GRID)) <= 0.06: return 'DROP'
    if abs(word_first - (f + GRID)) <= 0.06: return 'CEIL'
    return 'OTHER'

def tm(pdf):
    out = subprocess.run([sys.executable, '/home/hatch/workspace/r34-scratch/tm_extract.py', pdf],
                         capture_output=True, text=True, check=True).stdout
    return {int(k): v for k, v in json.loads(out).items()}

KV = re.compile(r'(\w+)=("(?:[^"\\]|\\.)*"|\[[^\]]*\]|\S+)')
def parse_dump(path):
    cells = []
    for line in open(path, encoding='utf-8', errors='replace'):
        if not line.startswith('ANCHOR-CELL'):
            continue
        d = {}
        for m in KV.finditer(line):
            v = m.group(2)
            d[m.group(1)] = v[1:-1] if v.startswith('"') else v
        pm = re.search(r'Path\(\[([\d, ]+)\]\)', line)
        path_v = [int(x) for x in pm.group(1).split(',')] if pm else []
        lines = []
        lm = re.search(r'lines=\[(.*?)\]', line)
        if lm and lm.group(1).strip():
            for part in lm.group(1).split(','):
                lines.append([float(x) for x in part.split('/')])
        cells.append({'page': int(d['page']), 'table': int(d['table']),
                      'rowseq': int(d['rowseq']), 'row_top': float(d['row_top']),
                      'row_h': float(d['row_h']), 'v': float(d['v']),
                      'shift': float(d['shift']), 'pitch': float(d['pitch']),
                      'x': float(d.get('x', 0)), 'left': float(d.get('left', 0)),
                      'right': float(d.get('right', 0)), 'path': path_v, 'lines': lines,
                      'l0': int(d.get('l0', 0)), 'l1': int(d.get('l1', len(lines))),
                      'asc': float(d.get('asc', lines[0][2] if lines else 0)),
                      'desc': float(d.get('desc', 0)),
                      'valign_engine': d.get('valign', '-'),
                      'align_dy': float(d.get('align_dy', 0)),
                      'align_h': float(d.get('align_h', 0)),
                      'cell_top': float(d.get('cell_top', 0)),
                      'cell_end': float(d.get('cell_end', -1))})
    seen, ded = set(), []
    for c in cells:
        key = (c['page'], c['table'], c['rowseq'], c['path'][2] if len(c['path']) > 2 else -1,
               c['path'][3] if len(c['path']) > 3 else -1)
        if key in seen:
            continue
        seen.add(key)
        ded.append(c)
    print(f'dump {path}: {len(cells)} raw ANCHOR-CELL lines -> {len(ded)} after dedupe')
    return ded

def docx_tables(path):
    """Per (table_idx, row_idx, col_idx): declared vAlign, margins, paras."""
    z = zipfile.ZipFile(path)
    root = ET.fromstring(z.read('word/document.xml'))
    body = root.find('w:body', NS)
    # WC block index = index among the body's direct children (paras and
    # tables in document order); the dump's table= is that block index.
    tbls = []
    for ci, ch in enumerate(list(body)):
        if ch.tag == W + 'tbl':
            tbls.append((ci, ch))
    print(f'docx body children: {len(list(body))}; tables at block idx: {[c for c, _ in tbls]}')
    out = {}
    for ti, (blk, t) in enumerate(tbls):
        # table cell margins default
        tblPr = t.find('w:tblPr', NS)
        def_marg = {'top': 0.0, 'bottom': 0.0, 'left': 5.4, 'right': 5.4}  # twips->pt default L/R 108
        if tblPr is not None:
            cm = tblPr.find('w:tblCellMar', NS)
            if cm is not None:
                for side in ('top', 'bottom', 'left', 'right'):
                    el = cm.find('w:' + side, NS)
                    if el is not None:
                        def_marg[side] = float(el.get(W + 'w')) / 20.0
        rows = t.findall('w:tr', NS)
        for ri, r in enumerate(rows):
            trPr = r.find('w:trPr', NS)
            tr_h = None
            if trPr is not None:
                h = trPr.find('w:trHeight', NS)
                if h is not None:
                    tr_h = float(h.get(W + 'val')) / 20.0
            for ci, c in enumerate(r.findall('w:tc', NS)):
                tcPr = c.find('w:tcPr', NS)
                va = 'top'  # Word default
                marg = dict(def_marg)
                if tcPr is not None:
                    v = tcPr.find('w:vAlign', NS)
                    if v is not None:
                        va = v.get(W + 'val')
                    cm = tcPr.find('w:tcMar', NS)
                    if cm is not None:
                        for side in ('top', 'bottom', 'left', 'right'):
                            el = cm.find('w:' + side, NS)
                            if el is not None:
                                marg[side] = float(el.get(W + 'w')) / 20.0
                paras = c.findall('w:p', NS)
                first_text = ''.join(paras[0].itertext()) if paras else ''
                # first para's spacing (pt) + justification, for the separator hunt
                psb = psa = pjc = None
                if paras:
                    pPr = paras[0].find('w:pPr', NS)
                    if pPr is not None:
                        sp = pPr.find('w:spacing', NS)
                        if sp is not None:
                            if sp.get(W + 'before') is not None:
                                psb = float(sp.get(W + 'before')) / 20.0
                            if sp.get(W + 'after') is not None:
                                psa = float(sp.get(W + 'after')) / 20.0
                        jc = pPr.find('w:jc', NS)
                        if jc is not None:
                            pjc = jc.get(W + 'val')
                first_font = None
                if paras:
                    r0 = paras[0].find('w:r', NS)
                    if r0 is not None:
                        rpr = r0.find('w:rPr', NS)
                        if rpr is not None:
                            rf = rpr.find('w:rFonts', NS)
                            if rf is not None:
                                first_font = rf.get(W + 'ascii') or rf.get(W + 'hAnsi')
                out[(blk, ri, ci)] = {'valign': va, 'marg': marg, 'tr_h': tr_h,
                                      'n_paras': len(paras), 'first_text': first_text,
                                      'first_font': first_font, 'sb': psb, 'sa': psa,
                                      'jc': pjc}
    return out, len(tbls)

def nearest(lines, y, tol=0.8):
    best, bd = None, 1e9
    for w in lines:
        dd = abs(w - y)
        if dd < bd: bd, best = dd, w
    return (best, bd) if bd <= tol else (None, bd)

def build(dump_path, docx_path, word_pdf, pages=None):
    cells = parse_dump(dump_path)
    dt, ntbl = docx_tables(docx_path)
    word = tm(word_pdf)
    rows = []
    for c in cells:
        if pages is not None and c['page'] not in pages:
            continue
        ti, ri, ci = c['table'], c['rowseq'] - 1, c['path'][2] if len(c['path']) > 2 else None
        d = dt.get((ti, ri, ci), {}) if ci is not None else {}
        v, shift = c['v'], c['shift']
        f = floor02(v)
        vmod = round(v - f, 3)
        wc_first = round(v + shift, 3)
        dropped_wc = (v + shift) < f - 0.06
        wfirst, wdist = nearest(word.get(c['page'], []), wc_first)
        wcls = classify(wfirst, v) if wfirst is not None else 'UNMATCHED'
        # probe vAlign rule (r49), using DECLARED vAlign
        va = d.get('valign', 'top')
        if va == 'center':
            probe_pred = 'CEIL' if vmod > 0.087 else 'FLOOR'
        else:
            probe_pred = 'DROP' if vmod < 0.044 else 'FLOOR'
        # r62 engine rule (no ceil branch)
        eng_pred = 'DROP' if ((c['pitch'] % GRID) > 0.06 and vmod < 0.044) else 'FLOOR'
        nlines = c['l1'] - c['l0'] if c['l1'] > c['l0'] else len(c['lines'])
        # centering dy, computed: first-baseline top minus row top minus cell top margin
        dy_calc = round((v - c['asc']) - c['row_top'] - c['cell_top'], 3)
        ft = (d.get('first_text') or '').strip()
        rows.append({**c, 'col': ci, 'valign_decl': va, 'marg': d.get('marg'),
                     'tr_h': d.get('tr_h'), 'n_paras': d.get('n_paras'),
                     'first_text': ft[:30], 'first_font': d.get('first_font'),
                     'first_ch': ft[:1], 'vmod': vmod, 'floor': round(f, 3),
                     'wc_first': wc_first, 'wc_dec': 'DROP' if dropped_wc else 'FLOOR',
                     'word_first': wfirst, 'word_dec': wcls,
                     'probe_pred': probe_pred, 'eng_pred': eng_pred,
                     'n_lines': nlines, 'dy_calc': dy_calc,
                     'pitch_mod': round(c['pitch'] % GRID, 3),
                     'asc_mod': round(c['asc'] % GRID, 3),
                     'desc_mod': round(c['desc'] % GRID, 3) if c['desc'] else None})
    return rows, ntbl

if __name__ == '__main__':
    # preliminary: old r61 log, thesis pp86-91
    rows, ntbl = build('/home/hatch/workspace/r34-scratch/anchor.log',
                       '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.docx',
                       '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf',
                       pages=set(range(86, 92)))
    print(f'thesis tables in docx: {ntbl}; dump cells on pp86-91: {len(rows)}')
    print('tables on pp86-91:', sorted(set(r['table'] for r in rows)))
    print('valign_decl:', Counter(r['valign_decl'] for r in rows))
    print('word_dec:', Counter(r['word_dec'] for r in rows))
    print('wc_dec:', Counter(r['wc_dec'] for r in rows))
    print('probe_pred vs word_dec (center only):')
    cen = [r for r in rows if r['valign_decl'] == 'center']
    print('  center cells:', len(cen), 'probe errors:', sum(1 for r in cen if r['probe_pred'] != r['word_dec']),
          ' eng errors:', sum(1 for r in cen if r['eng_pred'] != r['word_dec']))
    print('  center n_lines:', Counter(r['n_lines'] for r in cen))
    print('  center word_dec by n_lines:')
    for nl in sorted(set(r['n_lines'] for r in cen)):
        sub = [r for r in cen if r['n_lines'] == nl]
        print(f'    n_lines={nl}: n={len(sub)} word={dict(Counter(r["word_dec"] for r in sub))} '
              f'probe_err={sum(1 for r in sub if r["probe_pred"] != r["word_dec"])} '
              f'eng_err={sum(1 for r in sub if r["eng_pred"] != r["word_dec"])} '
              f'vmod_range={min(r["vmod"] for r in sub):.3f}..{max(r["vmod"] for r in sub):.3f}')
    print('  center dy_calc by n_lines:')
    for nl in sorted(set(r['n_lines'] for r in cen)):
        sub = [r for r in cen if r['n_lines'] == nl]
        print(f'    n_lines={nl}: dy_calc min={min(r["dy_calc"] for r in sub):.2f} max={max(r["dy_calc"] for r in sub):.2f} '
              f'median={sorted(r["dy_calc"] for r in sub)[len(sub)//2]:.2f}')
    json.dump(rows, open('/home/hatch/workspace/r50-scratch/thesis-cells-prelim.json', 'w'), ensure_ascii=False, indent=1)
    print('wrote thesis-cells-prelim.json')
