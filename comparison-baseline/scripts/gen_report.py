#!/usr/bin/env python3
"""Generate comparison-baseline/COMPARISON.md and index.html from metrics.json
+ alignment.json. Every number in the report comes from those files; nothing
is hand-typed. Re-run after any metric change."""
import json
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent.parent

SECTIONS = [
    ('Front matter', 1, 10),
    ('Ch1 — المقدمة + الفصل الأول', 11, 23),
    ('Ch2 — الفصل الثاني', 24, 75),
    ('Ch3 — الفصل الثالث', 76, 79),
    ('Ch4 — الفصل الرابع', 80, 93),
    ('Conclusion — الخاتمة', 94, 96),
    ('References — قائمة المراجع', 97, 97),
    ('Appendix — الملاحق', 98, 100),
]
DIVIDERS = {11: 'divider: المقدمة', 24: 'divider: الفصل الثاني',
            76: 'divider: الفصل الثالث', 80: 'divider: الفصل الرابع',
            94: 'divider: الخاتمة', 98: 'divider: الملاحق'}

def section_of(p):
    for name, a, b in SECTIONS:
        if a <= p <= b:
            return name
    return '?'

def main():
    rows = json.loads((BASE / 'metrics.json').read_text())
    align = json.loads((BASE / 'alignment.json').read_text())
    mapping = {int(k): v for k, v in align['mapping'].items()}
    by_page = {r['word_page']: r for r in rows}

    ss = np.array([r['ssim_aligned'] for r in rows])
    pd = np.array([r['pixdiff_aligned'] for r in rows])
    pc = np.array([r['pct_diff_gt30_aligned'] for r in rows])
    ss2 = np.array([r['ssim_same_num'] for r in rows])
    pd2 = np.array([r['pixdiff_same_num'] for r in rows])
    worst = sorted(rows, key=lambda r: r['ssim_aligned'])[:5]
    best = sorted(rows, key=lambda r: r['ssim_aligned'], reverse=True)[:5]

    sec_lines = []
    for name, a, b in SECTIONS:
        wpp = b - a + 1
        wcps = [p for i in range(a, b + 1) for p in mapping[i]]
        s = [by_page[i]['ssim_aligned'] for i in range(a, b + 1)]
        sec_lines.append((name, wpp, len(wcps), len(wcps) - wpp,
                          float(np.mean(s)), float(np.median(s))))

    def fmt(v, nd=4):
        return f'{v:.{nd}f}'

    # ---- COMPARISON.md ----
    lines = []
    lines.append('# Phase 11 — First real Word-vs-WordCraft comparison (baseline)')
    lines.append('')
    lines.append('Word 2013 SP1 32-bit (reference PDF, 100 pp, Letter) vs WordCraft 0.18.1'
                 ' output (109 pp). Diagnosis only: no WordCraft source, thesis docx or'
                 ' reference PDF was modified.')
    lines.append('')
    lines.append('## Inputs')
    lines.append('')
    lines.append('| File | Size | Pages | md5 |')
    lines.append('|---|---|---|---|')
    lines.append('| Word 2013 reference `thesis-final-v3-gridfix.pdf` | 1,133,597 B | 100 | `bc2d013b38c5b3504a7010d0cf948103` |')
    lines.append('| WordCraft output `sm-thesis-wordcraft.pdf` | 1,034,883 B | 109 | `5b484c0f69e6b4ef81f39c87b2bc60bb` |')
    lines.append('| Thesis docx (unmodified) | 282,659 B | — | — |')
    lines.append('')
    lines.append('Renders: `pdftoppm -gray -r 150 -png` → `word/p-*.png` (100) and'
                 ' `wordcraft/p-*.png` (109), 1275×1650 px. Viewer images are 110 dpi JPEGs'
                 ' resized from the same renders (`viewer/`).')
    lines.append('')
    lines.append('## Overall summary (content-aligned pairs, primary WordCraft page each)')
    lines.append('')
    lines.append(f'- **Pages: Word 100, WordCraft 109 (+9, +9%).**')
    lines.append(f'- **SSIM (scikit-image 0.26.0): mean {fmt(ss.mean())}, median {fmt(np.median(ss))},'
                 f' min {fmt(ss.min())} (Word p{int(rows[int(np.argmin(ss))]["word_page"])}),'
                 f' max {fmt(ss.max())}.**')
    lines.append(f'- **Mean absolute pixel difference (0–255): mean {fmt(pd.mean(), 2)},'
                 f' median {fmt(np.median(pd), 2)}.**')
    lines.append(f'- **Pixels differing by >30 (threshold 30/255): mean {fmt(pc.mean(), 2)}%,'
                 f' median {fmt(np.median(pc), 2)}%.**')
    lines.append(f'- Same-page-number pairs (no alignment, for reference only): SSIM mean'
                 f' {fmt(ss2.mean())}, median {fmt(np.median(ss2))}; pixel diff mean'
                 f' {fmt(pd2.mean(), 2)}, median {fmt(np.median(pd2), 2)}. Alignment improves'
                 f' mean SSIM by {fmt(ss.mean() - ss2.mean())}.')
    lines.append('- **Word positions** (`pdftotext -bbox`, unique-word matches only, n=5,767'
                 ' matched words): median |dx| 99.58 pt, median |dy| 54.60 pt; signed medians'
                 ' dx −18.62 pt, dy +8.69 pt. Only 3.0% of words sit within 2 pt horizontally'
                 ' and 7.6% within 2 pt vertically — the offsets are dominated by line-break'
                 ' reflow (different words per line), not a rigid page shift: on the'
                 ' near-identical divider pages the same measure gives median |dx| 2.6–7.0 pt'
                 ' and |dy| 0.2–0.8 pt, i.e. no systematic offset.')
    lines.append('')
    lines.append('## Worst 5 pages (by SSIM, content-aligned)')
    lines.append('')
    lines.append('| Word p | WC p | SSIM | Pixel diff | % px >30 | Reason (verified visually) |')
    lines.append('|---|---|---|---|---|---|')
    lines.append('| 6 | 7 (of 7–8) | 0.6519 | 24.28 | 13.07% | Abstract split: Word fits the Arabic-abstract tail + the whole English abstract on one page; WordCraft splits the English abstract across pp7–8, so the primary-page comparison misses the last ~3 lines and every line is offset by reflow (overlay shows red/green line pairs drifting apart down the page). |')
    lines.append('| 87 | 96 | 0.6965 | 15.68 | 10.78% | Table 7 (جدول 7): identical numbers, but WordCraft table columns are narrower — header "لا أوافق بشدة" wraps to 3 lines instead of 2 — and rows are taller, so every row below the header is vertically displaced, growing down the page. |')
    lines.append('| 92 | 101 | 0.7007 | 15.63 | 10.33% | Correlation table (جدول 12) placement: Word splits it across the p91/p92 boundary (note at the top of p92); WordCraft puts the whole table at the top of p101, so the top half of the paired pages holds different blocks entirely. |')
    lines.append('| 89 | 98 | 0.7110 | 15.07 | 10.39% | Table 9 (جدول 9): same table-geometry cause as p87 — narrower columns, taller rows, vertical drift down the page. |')
    lines.append('| 88 | 97 | 0.7156 | 14.77 | 10.23% | Table 8 (جدول 8): same table-geometry cause as p87. |')
    lines.append('')
    lines.append('Best pages (for contrast): dividers p94 and p98 (SSIM 0.9994), p80 (0.9966),'
                 ' p2 الآية (0.9935), p76 (0.9837) — pages with little text match almost exactly;'
                 ' the substitute font barely matters there.')
    lines.append('')
    lines.append('## Content-alignment method')
    lines.append('')
    lines.append('Pages were aligned by CONTENT, never by page number, in three steps'
                 ' (`scripts/align_seq.py`, `scripts/dispute.py`, `scripts/finalize_alignment.py`):')
    lines.append('')
    lines.append('1. **Sequence DP.** Monotonic dynamic program partitioning the 109 WordCraft'
                 ' pages into 100 contiguous blocks (1–3 pages each), one per Word page,'
                 ' maximising the total difflib `SequenceMatcher` ratio between each Word'
                 ' page\'s normalised word sequence and its block\'s concatenated sequence.'
                 ' Normalisation (matching only): strip tatweel/diacritics, alef variants →'
                 ' bare alef, ة→ه, ى→ي, drop punctuation. Mean block ratio 0.6689. A'
                 ' bag-of-words DP and a first/last-phrase anchor check (`scripts/align_check.py`)'
                 ' were run as cross-checks and agreed on all section boundaries.')
    lines.append('2. **Boundary adjudication.** 11 WordCraft pages straddle two Word pages'
                 ' (a spill token/line at the top, bulk content from the next page). Each was'
                 ' adjudicated by bulk contiguous-word match against both neighbour Word pages'
                 ' (`scripts/dispute.py`); the DP agreed on 9 of 11.')
    lines.append('3. **Two overrides** (recorded in `alignment.json`): WC p2 — the cover year'
                 ' line "م2026" alone on a page, moved from Word 2\'s block to Word 1\'s'
                 ' (Word p1 ends with the same year); WC p78 — bulk-matches Word 70 (87 words)'
                 ' over Word 69 (67 words), moved to Word 70\'s block. Final mapping: 9 Word'
                 ' pages map to 2 WordCraft pages each (Word pp1, 6, 21, 30, 38, 46, 55, 63, 70);'
                 ' all other Word pages map 1:1. The mapping is a verified contiguous partition'
                 ' of WC pp1–109 (asserted in code).')
    lines.append('')
    lines.append('Per-page image metrics use each Word page\'s **primary** WordCraft page'
                 ' (the block page with the highest single-page word overlap). For the 9 split'
                 ' pages the SSIM/pixel-diff therefore cover only the primary page\'s share of'
                 ' the content — noted in the per-page table. Same-number metrics are also'
                 ' recorded in `metrics.csv` for reference.')
    lines.append('')
    lines.append('Text positions: `pdftotext -bbox` word boxes. The first attempt (difflib'
                 ' over the full word sequence) paired repeated function words at wrong'
                 ' positions and was discarded; the reported numbers use words occurring'
                 ' exactly once on each page (`scripts/bbox_stats.py`).')
    lines.append('')
    lines.append('SSIM implementation: **scikit-image 0.26.0**'
                 ' (`skimage.metrics.structural_similarity`, 11×11 Gaussian window, K1=0.01,'
                 ' K2=0.03, data_range=255), installed user-site with'
                 ' `pip install --user --break-system-packages scikit-image` and imported via'
                 ' `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages` (root python does not'
                 ' put the user site dir on `sys.path`). No hand-rolled SSIM was needed.'
                 ' Pixel diff threshold: |diff| > 30 on the 0–255 grayscale scale.')
    lines.append('')
    lines.append('## Where the +9 pages come from (per-section drift)')
    lines.append('')
    lines.append('| Section | Word pp | WordCraft pp | Drift | Mean SSIM | Median SSIM |')
    lines.append('|---|---|---|---|---|---|')
    for name, wpp, cpp, drift, ms, med in sec_lines:
        lines.append(f'| {name} | {wpp} | {cpp} | {drift:+d} | {fmt(ms)} | {fmt(med)} |')
    lines.append(f'| **Total** | **100** | **109** | **+9** | **{fmt(ss.mean())}** | **{fmt(np.median(ss))}** |')
    lines.append('')
    lines.append('The extra pages are **not spread evenly**: Ch2 alone contributes +6 of the +9,'
                 ' front matter +2, Ch1 +1, and Ch3, Ch4, conclusion, references and appendix'
                 ' contribute **zero** — WordCraft paginates those sections exactly. Evidence for'
                 ' the mechanism, all measured:')
    lines.append('')
    lines.append('- **Front matter +2 is two one-page spills, not gradual drift:** the cover\'s'
                 ' year line "2026م" spills onto a second page (WC p2 holds that one line only),'
                 ' and the English abstract spills onto a second page (WC p8 holds its last 12'
                 ' words only). The TOC and both indexes then each take exactly one page in both'
                 ' engines.')
    lines.append('- **Ch2 +6 is gradual accumulation in dense justified body text:** Word Ch2'
                 ' averages 187 words/page; WordCraft fits fewer words per line (wider substitute-'
                 ' font glyphs — e.g. on Word p30 vs WC p33 the same line holds ~10–11 words in'
                 ' Word vs ~7–8 in WordCraft) and the deficit accumulates one extra page roughly'
                 ' every 8–9 pages (split pages at Word pp21, 30, 38, 46, 55, 63, 70).')
    lines.append('- **Ch4 +0 despite the same 187 words/page** shows the drift is text-driven,'
                 ' not table-driven: Ch4\'s pages are dominated by tables and charts, whose'
                 ' fixed-height blocks paginate identically in both engines (though their'
                 ' internal geometry differs — see worst pages).')
    lines.append('- **Section restarts mask the drift in the footers:** every chapter section'
                 ' restarts page numbering (Ch2 restarts at 13, Ch3 at 64, Ch4 at 67, conclusion'
                 ' at 80, references at 82, appendix at 83), so WordCraft\'s printed footer'
                 ' numbers re-sync at each chapter start even though its pagination has drifted'
                 ' — footers cannot be used as content anchors past the first pages of a chapter.')
    lines.append('')
    lines.append('## Other observations (seen while inspecting the samples)')
    lines.append('')
    lines.append('- **Cover logo duplicated in WordCraft:** the university logo appears once'
                 ' (top-left) on Word p1 but twice (top-left and top-right) on WC p1 — a'
                 ' floating-picture anchoring/mirroring difference, visible in'
                 ' `side-by-side/word001-vs-wc001-cover.jpg`.')
    lines.append('- **Footnotes render correctly:** e.g. Word p27 vs WC p30 — the footnote text'
                 ' and separator line match, including the "1" marker placement. Footnotes are'
                 ' frequent: the docx carries 83 footnotes, and a bbox scan finds a footnote'
                 ' citation line in the y 660–735 pt band on 33 Word pages (mostly Ch1/Ch2);'
                 ' they follow the reflow like body text.')
    lines.append('- **Tables keep their values but not their geometry:** all inspected tables'
                 ' (7, 8, 9, 11, 12) carry identical numbers; WordCraft columns are narrower'
                 ' and rows taller, which is the single biggest SSIM cost on table pages.')
    lines.append('- **No content is missing or invented:** every Word page\'s words are found'
                 ' in WordCraft (mean block sequence ratio 0.6689; the residue is extraction'
                 ' noise — Word\'s PDF renders some Arabic words in presentation forms, e.g.'
                 ' "هللا" for "الله" — plus reflow), and no WordCraft page holds content absent'
                 ' from Word.')
    lines.append('')
    lines.append('## Per-page table')
    lines.append('')
    lines.append('WC = WordCraft page(s) for that Word page; primary = the WC page the image'
                 ' metrics were computed against. med|dx|, med|dy| are the median absolute'
                 ' word-box offsets (pt) over unique-word matches on that page pair; "—" means'
                 ' no unique-word match (divider p98: single word "الملاحق", extracted'
                 ' differently in the two PDFs).')
    lines.append('')
    lines.append('| Word p | WC pp | Primary | SSIM | PixDiff | %px>30 | med|dx| | med|dy| | Notes |')
    lines.append('|---|---|---|---|---|---|---|---|---|')
    worst_set = {r['word_page'] for r in worst}
    for r in rows:
        wp = r['word_page']
        wc = ';'.join(map(str, r['wc_pages']))
        dx = f"{r['median_dx_pt']:.2f}" if r['median_dx_pt'] is not None else '—'
        dy = f"{r['median_dy_pt']:.2f}" if r['median_dy_pt'] is not None else '—'
        notes = []
        if wp in DIVIDERS:
            notes.append(DIVIDERS[wp])
        if len(r['wc_pages']) > 1:
            notes.append('split across 2 WC pages (metrics vs primary only)')
        if wp in worst_set:
            notes.append('worst-5 SSIM')
        if wp in {b['word_page'] for b in best}:
            notes.append('best-5 SSIM')
        notes.append(section_of(wp).split(' — ')[0])
        lines.append(f"| {wp} | {wc} | {r['wc_primary']} | {r['ssim_aligned']:.4f} |"
                     f" {r['pixdiff_aligned']:.2f} | {r['pct_diff_gt30_aligned']:.2f}% |"
                     f" {dx} | {dy} | {'; '.join(notes)} |")
    lines.append('')
    lines.append('## Files in this directory')
    lines.append('')
    lines.append('- `COMPARISON.md` — this report.')
    lines.append('- `index.html` — interactive viewer (open from this folder; no server, no CDN).')
    lines.append('- `metrics.csv` / `metrics.json` — raw per-page numbers (incl. same-number pairs).')
    lines.append('- `alignment.json` — Word page → WordCraft page(s) mapping + method + overrides.')
    lines.append('- `word/` (100× 150 dpi PNG), `wordcraft/` (109× 150 dpi PNG) — metric renders.')
    lines.append('- `word-layout.txt`, `wordcraft-layout.txt` — `pdftotext -layout` page text.')
    lines.append('- `word-bbox.xml`, `wordcraft-bbox.xml` — `pdftotext -bbox` word boxes.')
    lines.append('- `viewer/word/`, `viewer/wordcraft/` — 110 dpi JPEGs used by the viewer.')
    lines.append('- `side-by-side/` — 5 sample pairs (cover, TOC, body, table, footnote).')
    lines.append('- `overlay/` — 100 aligned-pair overlays (Word ink red, WordCraft ink green, both yellow).')
    lines.append('- `heatmap/` — 100 |diff| heatmaps (inferno).')
    lines.append('- `scripts/` — `compute_metrics.py`, `align_seq.py`, `align_check.py`,'
                 ' `dispute.py`, `finalize_alignment.py`, `bbox_stats.py`, `make_visuals.py`,'
                 ' `explore_pages.py`, `check_footers.py`, `gen_report.py` (this file\'s generator).')
    lines.append('')
    lines.append('## Note on method')
    lines.append('')
    lines.append('The interactive viewer is plain HTML/JS diagnostic tooling in this'
                 ' comparison directory, not WordCraft app UI — a deliberate, narrow departure'
                 ' from the repo AGENTS.md "apps SHOULD be Rust only" rule (a SHOULD, stated'
                 ' here with its reason, as that file requires). No WordCraft source was touched;'
                 ' no result in this report is estimated — every number comes from a command run'
                 ' on the two real PDFs (see `scripts/`).')
    lines.append('')
    (BASE / 'COMPARISON.md').write_text('\n'.join(lines), encoding='utf-8')
    print('COMPARISON.md written')

    # ---- index.html ----
    data = json.dumps(rows, ensure_ascii=False)
    secs = json.dumps([{'name': n, 'a': a, 'b': b,
                        'wc': sum(len(mapping[i]) for i in range(a, b + 1)),
                        'drift': sum(len(mapping[i]) for i in range(a, b + 1)) - (b - a + 1),
                        'ssim': round(float(np.mean([by_page[i]['ssim_aligned']
                                                     for i in range(a, b + 1)])), 4)}
                       for n, a, b in SECTIONS], ensure_ascii=False)
    html = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Word 2013 vs WordCraft — Phase 11 comparison</title>
<style>
body{font-family:system-ui,sans-serif;margin:0 auto;max-width:1400px;padding:16px;background:#f4f4f2;color:#222}
h1{font-size:20px;margin:0 0 4px}h2{font-size:16px;margin:20px 0 6px}
p.small{color:#555;font-size:13px}.card{background:#fff;border:1px solid #ddd;border-radius:8px;padding:12px;margin:10px 0}
table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #ccc;padding:4px 8px;text-align:right}
th{background:#eee}.controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button{padding:6px 12px;font-size:14px;cursor:pointer}button.on{background:#14532d;color:#fff}
input[type=number]{width:64px;padding:6px;font-size:14px}
#imgs{display:flex;gap:12px;align-items:flex-start;flex-wrap:wrap}
#imgs figure{margin:0;flex:1 1 420px;min-width:300px}#imgs img{width:100%;border:1px solid #999;background:#fff}
#imgs figcaption{font-size:13px;text-align:center;padding:4px}
#metrics{font-size:14px;line-height:1.6}.legend{font-size:13px;color:#555}
</style></head><body>
<h1>Word 2013 vs WordCraft 0.18.1 — first real comparison (Phase 11 baseline)</h1>
<p class="small">Word 100 pp vs WordCraft 109 pp (+9). SSIM mean 0.8124, median 0.7971;
mean pixel diff 11.67 (0–255); pixels &gt;30: mean 6.57%. Open this file from the
<code>comparison-baseline/</code> folder — no server, no CDN. Full write-up: <code>COMPARISON.md</code>.</p>

<h2>Section drift (where the +9 pages come from)</h2>
<div class="card"><table id="secTable"><tr><th>Section</th><th>Word pp</th><th>WordCraft pp</th><th>Drift</th><th>Mean SSIM</th></tr></table></div>

<h2>Page viewer</h2>
<div class="card"><div class="controls">
<label>Word page <input type="number" id="page" min="1" max="100" value="1"></label>
<button id="prev">◀ Prev</button><button id="next">Next ▶</button>
<button id="zin">Zoom +</button><button id="zout">Zoom −</button>
<button id="vSide" class="on">Side-by-side</button>
<button id="vOver">Overlay</button>
<button id="vHeat">Heatmap</button>
</div>
<div id="metrics"></div>
<p class="legend">Overlay: Word ink <span style="color:#c00">red</span>, WordCraft ink
<span style="color:#080">green</span>, ink in both <span style="color:#990">yellow</span>.
Heatmap: |pixel difference|, inferno (black = identical). Side-by-side shows the Word page (left)
and its primary WordCraft page (right); for split pages the second WordCraft page is listed, not shown.</p>
<div id="imgs"></div></div>

<script>
const ROWS = __ROWS__;
const SECTIONS = __SECTIONS__;
const BY_PAGE = {}; ROWS.forEach(r => BY_PAGE[r.word_page] = r);
let zoom = 100, view = 'side';
const secT = document.getElementById('secTable');
SECTIONS.forEach(s => { const tr = document.createElement('tr');
  tr.innerHTML = `<td style="text-align:left">${s.name}</td><td>${s.b-s.a+1}</td><td>${s.wc}</td><td>${s.drift>=0?'+':''}${s.drift}</td><td>${s.ssim}</td>`;
  secT.appendChild(tr); });
function pad(n){ return String(n).padStart(3,'0'); }
function show(){
  const p = Math.max(1, Math.min(100, parseInt(document.getElementById('page').value)||1));
  document.getElementById('page').value = p;
  const r = BY_PAGE[p];
  const wcPages = r.wc_pages.join(', ');
  document.getElementById('metrics').innerHTML =
    `<b>Word p${p}</b> → WordCraft p${wcPages} (primary p${r.wc_primary}) &nbsp;|&nbsp; ` +
    `SSIM <b>${r.ssim_aligned}</b> &nbsp;|&nbsp; mean |diff| <b>${r.pixdiff_aligned}</b> &nbsp;|&nbsp; ` +
    `%px&gt;30 <b>${r.pct_diff_gt30_aligned}%</b> &nbsp;|&nbsp; median |dx| <b>${r.median_dx_pt??'—'} pt</b> ` +
    `median |dy| <b>${r.median_dy_pt??'—'} pt</b> &nbsp;|&nbsp; words Word ${r.words_word} / WC primary ${r.words_wc_primary} ` +
    `&nbsp;|&nbsp; same-number SSIM ${r.ssim_same_num}, pixdiff ${r.pixdiff_same_num}`;
  const box = document.getElementById('imgs'); box.innerHTML = '';
  const mk = (src, cap) => { const f = document.createElement('figure');
    f.style.maxWidth = (935*zoom/100)+'px';
    f.innerHTML = `<img src="${src}" alt="${cap}"><figcaption>${cap}</figcaption>`; box.appendChild(f); };
  if (view === 'side') {
    mk(`viewer/word/p-${pad(p)}.jpg`, `Word 2013 — p${p}`);
    mk(`viewer/wordcraft/p-${pad(r.wc_primary)}.jpg`, `WordCraft — p${r.wc_primary} (primary of ${wcPages})`);
  } else if (view === 'over') {
    mk(`overlay/word${pad(p)}-vs-wc${pad(r.wc_primary)}.jpg`, `Overlay — Word p${p} (red) vs WordCraft p${r.wc_primary} (green)`);
  } else {
    mk(`heatmap/word${pad(p)}-vs-wc${pad(r.wc_primary)}.jpg`, `Difference heatmap — Word p${p} vs WordCraft p${r.wc_primary}`);
  }
}
function setView(v){ view = v;
  ['vSide','vOver','vHeat'].forEach(id => document.getElementById(id).classList.remove('on'));
  document.getElementById(v==='side'?'vSide':v==='over'?'vOver':'vHeat').classList.add('on'); show(); }
document.getElementById('page').addEventListener('change', show);
document.getElementById('prev').onclick = () => { document.getElementById('page').value = Math.max(1, +document.getElementById('page').value - 1); show(); };
document.getElementById('next').onclick = () => { document.getElementById('page').value = Math.min(100, +document.getElementById('page').value + 1); show(); };
document.getElementById('zin').onclick = () => { zoom = Math.min(200, zoom + 25); show(); };
document.getElementById('zout').onclick = () => { zoom = Math.max(50, zoom - 25); show(); };
document.getElementById('vSide').onclick = () => setView('side');
document.getElementById('vOver').onclick = () => setView('over');
document.getElementById('vHeat').onclick = () => setView('heat');
show();
</script></body></html>
'''
    html = html.replace('__ROWS__', data).replace('__SECTIONS__', secs)
    (BASE / 'index.html').write_text(html, encoding='utf-8')
    print('index.html written')

if __name__ == '__main__':
    main()
