#!/usr/bin/env python3
"""Phase 11 — Word 2013 vs WordCraft comparison metrics.

Inputs (all real, produced by pdftoppm/pdftotext from the two PDFs):
  word/p-*.png, wordcraft-r21/p-*.png   (150 dpi grayscale renders)
  word-layout.txt, wordcraft-r21-layout.txt (pdftotext -layout, \\f-separated pages)
  word-bbox.xml, wordcraft-r21-bbox.xml (pdftotext -bbox)

Outputs:
  metrics.json, metrics.csv, alignment.json, sections.json

Methods:
  * Pixel diff: mean |a-b| (0-255) + % pixels with |a-b| > 30 (threshold 30/255).
  * SSIM: scikit-image 0.26.0 structural_similarity (11x11 Gaussian window,
    K1=0.01, K2=0.03, data_range=255). Imported via PYTHONPATH because the
    user-site install (~/.local/lib/python3.12/site-packages) is not on
    sys.path when python runs as root.
  * Content alignment: monotonic DP partition of the WordCraft pages into
    100 contiguous blocks (1-3 pages each), one block per Word page, maximising
    total word-multiset overlap on normalised Arabic text. Normalisation (for
    matching only): strip tatweel/diacritics, alef variants -> bare alef,
    ة->ه, ى->ي, drop punctuation. No page-number assumption is used.
  * Text positions: pdftotext -bbox word boxes; for each aligned page pair,
    difflib SequenceMatcher on the word-text sequences, median |dx|, |dy|
    (points) over matched words, plus match rate.
"""
import json, math, re, sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
WORD_DIR = BASE / 'word'
WC_DIR = BASE / 'wordcraft-r21'

# ---------------------------------------------------------------- text utils
DIACR = re.compile(r'[\u064B-\u0652\u0670\u0640\u200C\u200D]')
ALEF = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ؤ': 'و', 'ئ': 'ي',
                      'ة': 'ه', 'ى': 'ي'})
PUNCT = re.compile(r'[^\w\s\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]',
                   re.UNICODE)

def norm_words(text):
    text = DIACR.sub('', text)
    text = text.translate(ALEF)
    text = PUNCT.sub(' ', text)
    return [w for w in text.split() if w]

def load_pages(path):
    txt = Path(path).read_text(encoding='utf-8', errors='replace')
    parts = txt.split('\f')
    # pdftotext ends the file with a trailing empty part; drop empties at the end
    while parts and not parts[-1].strip():
        parts.pop()
    return parts

def overlap(a, b):
    """Counter-intersection overlap coefficient vs the smaller page."""
    ca, cb = Counter(a), Counter(b)
    inter = sum((ca & cb).values())
    m = min(sum(ca.values()), sum(cb.values()))
    return inter / m if m else 0.0

# ---------------------------------------------------------------- alignment
def align(word_pages, wc_pages, max_block=3):
    wn = [norm_words(p) for p in word_pages]
    cn = [norm_words(p) for p in wc_pages]
    n, m = len(wn), len(cn)
    # block similarity: word page i vs concat of wc pages [j-k, j)
    def block_sim(i, j0, j1):
        merged = []
        for j in range(j0, j1):
            merged += cn[j]
        return overlap(wn[i], merged)
    NEG = -1e18
    dp = [[NEG] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            for k in range(1, max_block + 1):
                if j - k < 0 or dp[i - 1][j - k] == NEG:
                    continue
                s = dp[i - 1][j - k] + block_sim(i - 1, j - k, j)
                if s > dp[i][j]:
                    dp[i][j] = s
                    back[i][j] = k
    assert dp[n][m] > NEG, 'DP alignment failed'
    # backtrack
    mapping = []  # per Word page (0-based): list of WC pages (0-based)
    i, j = n, m
    while i > 0:
        k = back[i][j]
        assert k, f'no backtrack at i={i} j={j}'
        mapping.append(list(range(j - k, j)))
        j -= k
        i -= 1
    mapping.reverse()
    return mapping, dp[n][m] / n

# ---------------------------------------------------------------- images
def load_gray(path):
    return np.asarray(Image.open(path).convert('L'), dtype=np.float64)

def pixdiff(a, b, thresh=30):
    d = np.abs(a - b)
    return float(d.mean()), float((d > thresh).mean() * 100.0)

def ssim(a, b):
    from skimage.metrics import structural_similarity
    return float(structural_similarity(a, b, data_range=255))

# ---------------------------------------------------------------- bbox
def load_bbox(path):
    """-> list per page of [(text, xMin, yMin, xMax, yMax)] in points.
    pdftotext -bbox emits XHTML (namespace http://www.w3.org/1999/xhtml)
    with <page> elements under <body>."""
    ns = {'x': 'http://www.w3.org/1999/xhtml'}
    root = ET.parse(path).getroot()
    pages = []
    for pg in root.findall('.//x:page', ns):
        words = []
        for w in pg.findall('x:word', ns):
            words.append((w.text or '', float(w.get('xMin')), float(w.get('yMin')),
                          float(w.get('xMax')), float(w.get('yMax'))))
        pages.append(words)
    return pages

def word_pos_stats(w_words, c_words):
    a = [w[0] for w in w_words]
    b = [w[0] for w in c_words]
    sm = SequenceMatcher(a=a, b=b, autojunk=False)
    dxs, dys = [], []
    matched = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                wa, wb = w_words[i1 + k], c_words[j1 + k]
                dxs.append(abs(wa[1] - wb[1]))
                dys.append(abs(wa[2] - wb[2]))
                matched += 1
    if not dxs:
        return None
    return {'matched': matched,
            'match_rate': matched / max(len(a), 1),
            'median_dx_pt': float(np.median(dxs)),
            'median_dy_pt': float(np.median(dys)),
            'mean_dx_pt': float(np.mean(dxs)),
            'mean_dy_pt': float(np.mean(dys))}

# ---------------------------------------------------------------- main
def main():
    word_pages = load_pages(BASE / 'word-layout.txt')
    wc_pages = load_pages(BASE / 'wordcraft-r21-layout.txt')
    print(f'Word pages: {len(word_pages)}, WordCraft pages: {len(wc_pages)}')
    n_wc = len(wc_pages)
    assert len(word_pages) == 100 and n_wc >= 100

    # Content alignment comes from scripts/align_seq.py (sequence-DP) plus
    # the two adjudicated overrides in scripts/finalize_alignment.py.
    align = json.loads((BASE / 'alignment.json').read_text())
    mapping = [[b - 1 for b in align['mapping'][str(i + 1)]] for i in range(100)]
    flat = [p for blk in mapping for p in blk]
    assert flat == list(range(n_wc)), 'alignment.json is not a partition of 0..n_wc-1'
    print('alignment method:', align['method'])
    print('overrides:', align.get('overrides'))

    word_bbox = load_bbox(BASE / 'word-bbox.xml')
    wc_bbox = load_bbox(BASE / 'wordcraft-r21-bbox.xml')

    rows = []
    for i, blk in enumerate(mapping):
        # primary WC page = the one with the best single-page overlap
        wn = norm_words(word_pages[i])
        best_j, best_s = blk[0], -1.0
        for j in blk:
            s = overlap(wn, norm_words(wc_pages[j]))
            if s > best_s:
                best_j, best_s = j, s
        wa = load_gray(WORD_DIR / f'p-{i+1:03d}.png')
        wb = load_gray(WC_DIR / f'p-{best_j+1:03d}.png')
        assert wa.shape == wb.shape, (wa.shape, wb.shape)
        md, pct = pixdiff(wa, wb)
        ss = ssim(wa, wb)
        pos = word_pos_stats(word_bbox[i], wc_bbox[best_j])
        # same-number pair (only defined for Word pp 1..100 vs WC pp 1..n_wc)
        if i + 1 <= n_wc:
            wc_same = load_gray(WC_DIR / f'p-{i+1:03d}.png')
            md_s, pct_s = pixdiff(wa, wc_same)
            ss_s = ssim(wa, wc_same)
        else:
            md_s = pct_s = ss_s = None
        rows.append({
            'word_page': i + 1,
            'wc_pages': [b + 1 for b in blk],
            'wc_primary': best_j + 1,
            'block_overlap': round(best_s, 3),
            'ssim_aligned': round(ss, 4),
            'pixdiff_aligned': round(md, 3),
            'pct_diff_gt30_aligned': round(pct, 2),
            'ssim_same_num': round(ss_s, 4) if ss_s is not None else None,
            'pixdiff_same_num': round(md_s, 3) if md_s is not None else None,
            'pct_diff_gt30_same_num': round(pct_s, 2) if pct_s is not None else None,
            'words_word': len(word_pages[i].split()),
            'words_wc_primary': len(wc_pages[best_j].split()),
            'bbox_matched': pos['matched'] if pos else 0,
            'bbox_match_rate': round(pos['match_rate'], 3) if pos else 0.0,
            'median_dx_pt': round(pos['median_dx_pt'], 2) if pos else None,
            'median_dy_pt': round(pos['median_dy_pt'], 2) if pos else None,
        })
        print(f"Word {i+1:3d} -> WC {[b+1 for b in blk]} SSIM={ss:.4f} "
              f"pixdiff={md:.2f} pct>30={pct:.1f}% dx={pos['median_dx_pt'] if pos else None} "
              f"dy={pos['median_dy_pt'] if pos else None}")

    (BASE / 'metrics.json').write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
    import csv
    with open(BASE / 'metrics.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            r2 = dict(r)
            r2['wc_pages'] = ';'.join(map(str, r['wc_pages']))
            w.writerow(r2)

    ss = np.array([r['ssim_aligned'] for r in rows])
    pd = np.array([r['pixdiff_aligned'] for r in rows])
    pc = np.array([r['pct_diff_gt30_aligned'] for r in rows])
    dx = np.array([r['median_dx_pt'] for r in rows if r['median_dx_pt'] is not None])
    dy = np.array([r['median_dy_pt'] for r in rows if r['median_dy_pt'] is not None])
    print('\nSUMMARY (content-aligned pairs)')
    print(f"SSIM aligned: mean={ss.mean():.4f} median={np.median(ss):.4f} "
          f"min={ss.min():.4f} max={ss.max():.4f}")
    print(f"pixdiff aligned: mean={pd.mean():.3f} median={np.median(pd):.3f}")
    print(f"pct>30 aligned: mean={pc.mean():.2f}% median={np.median(pc):.2f}%")
    print(f"bbox median|dx|: overall median={np.median(dx):.2f}pt mean={dx.mean():.2f}pt")
    print(f"bbox median|dy|: overall median={np.median(dy):.2f}pt mean={dy.mean():.2f}pt")
    ss2 = np.array([r['ssim_same_num'] for r in rows])
    pd2 = np.array([r['pixdiff_same_num'] for r in rows])
    print(f"SSIM same-number: mean={ss2.mean():.4f} median={np.median(ss2):.4f}")
    print(f"pixdiff same-number: mean={pd2.mean():.3f} median={np.median(pd2):.3f}")
    worst = sorted(rows, key=lambda r: r['ssim_aligned'])[:5]
    print('WORST 5 by SSIM (aligned):',
          [(r['word_page'], r['wc_primary'], r['ssim_aligned']) for r in worst])

if __name__ == '__main__':
    main()
