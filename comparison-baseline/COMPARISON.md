# Phase 11 — First real Word-vs-WordCraft comparison (baseline)

Word 2013 SP1 32-bit (reference PDF, 100 pp, Letter) vs WordCraft 0.18.1 output (109 pp). Diagnosis only: no WordCraft source, thesis docx or reference PDF was modified.

## Inputs

| File | Size | Pages | md5 |
|---|---|---|---|
| Word 2013 reference `thesis-final-v3-gridfix.pdf` | 1,133,597 B | 100 | `bc2d013b38c5b3504a7010d0cf948103` |
| WordCraft output `sm-thesis-wordcraft.pdf` | 1,034,883 B | 109 | `5b484c0f69e6b4ef81f39c87b2bc60bb` |
| Thesis docx (unmodified) | 282,659 B | — | — |

Renders: `pdftoppm -gray -r 150 -png` → `word/p-*.png` (100) and `wordcraft/p-*.png` (109), 1275×1650 px. Viewer images are 110 dpi JPEGs resized from the same renders (`viewer/`).

## Overall summary (content-aligned pairs, primary WordCraft page each)

- **Pages: Word 100, WordCraft 109 (+9, +9%).**
- **SSIM (scikit-image 0.26.0): mean 0.8124, median 0.7971, min 0.6519 (Word p6), max 0.9994.**
- **Mean absolute pixel difference (0–255): mean 11.67, median 13.19.**
- **Pixels differing by >30 (threshold 30/255): mean 6.57%, median 7.08%.**
- Same-page-number pairs (no alignment, for reference only): SSIM mean 0.7992, median 0.7829; pixel diff mean 12.95, median 13.91. Alignment improves mean SSIM by 0.0132.
- **Word positions** (`pdftotext -bbox`, unique-word matches only, n=5,767 matched words): median |dx| 99.58 pt, median |dy| 54.60 pt; signed medians dx −18.62 pt, dy +8.69 pt. Only 3.0% of words sit within 2 pt horizontally and 7.6% within 2 pt vertically — the offsets are dominated by line-break reflow (different words per line), not a rigid page shift: on the near-identical divider pages the same measure gives median |dx| 2.6–7.0 pt and |dy| 0.2–0.8 pt, i.e. no systematic offset.

## Worst 5 pages (by SSIM, content-aligned)

| Word p | WC p | SSIM | Pixel diff | % px >30 | Reason (verified visually) |
|---|---|---|---|---|---|
| 6 | 7 (of 7–8) | 0.6519 | 24.28 | 13.07% | Abstract split: Word fits the Arabic-abstract tail + the whole English abstract on one page; WordCraft splits the English abstract across pp7–8, so the primary-page comparison misses the last ~3 lines and every line is offset by reflow (overlay shows red/green line pairs drifting apart down the page). |
| 87 | 96 | 0.6965 | 15.68 | 10.78% | Table 7 (جدول 7): identical numbers, but WordCraft table columns are narrower — header "لا أوافق بشدة" wraps to 3 lines instead of 2 — and rows are taller, so every row below the header is vertically displaced, growing down the page. |
| 92 | 101 | 0.7007 | 15.63 | 10.33% | Correlation table (جدول 12) placement: Word splits it across the p91/p92 boundary (note at the top of p92); WordCraft puts the whole table at the top of p101, so the top half of the paired pages holds different blocks entirely. |
| 89 | 98 | 0.7110 | 15.07 | 10.39% | Table 9 (جدول 9): same table-geometry cause as p87 — narrower columns, taller rows, vertical drift down the page. |
| 88 | 97 | 0.7156 | 14.77 | 10.23% | Table 8 (جدول 8): same table-geometry cause as p87. |

Best pages (for contrast): dividers p94 and p98 (SSIM 0.9994), p80 (0.9966), p2 الآية (0.9935), p76 (0.9837) — pages with little text match almost exactly; the substitute font barely matters there.

## Content-alignment method

Pages were aligned by CONTENT, never by page number, in three steps (`scripts/align_seq.py`, `scripts/dispute.py`, `scripts/finalize_alignment.py`):

1. **Sequence DP.** Monotonic dynamic program partitioning the 109 WordCraft pages into 100 contiguous blocks (1–3 pages each), one per Word page, maximising the total difflib `SequenceMatcher` ratio between each Word page's normalised word sequence and its block's concatenated sequence. Normalisation (matching only): strip tatweel/diacritics, alef variants → bare alef, ة→ه, ى→ي, drop punctuation. Mean block ratio 0.6689. A bag-of-words DP and a first/last-phrase anchor check (`scripts/align_check.py`) were run as cross-checks and agreed on all section boundaries.
2. **Boundary adjudication.** 11 WordCraft pages straddle two Word pages (a spill token/line at the top, bulk content from the next page). Each was adjudicated by bulk contiguous-word match against both neighbour Word pages (`scripts/dispute.py`); the DP agreed on 9 of 11.
3. **Two overrides** (recorded in `alignment.json`): WC p2 — the cover year line "م2026" alone on a page, moved from Word 2's block to Word 1's (Word p1 ends with the same year); WC p78 — bulk-matches Word 70 (87 words) over Word 69 (67 words), moved to Word 70's block. Final mapping: 9 Word pages map to 2 WordCraft pages each (Word pp1, 6, 21, 30, 38, 46, 55, 63, 70); all other Word pages map 1:1. The mapping is a verified contiguous partition of WC pp1–109 (asserted in code).

Per-page image metrics use each Word page's **primary** WordCraft page (the block page with the highest single-page word overlap). For the 9 split pages the SSIM/pixel-diff therefore cover only the primary page's share of the content — noted in the per-page table. Same-number metrics are also recorded in `metrics.csv` for reference.

Text positions: `pdftotext -bbox` word boxes. The first attempt (difflib over the full word sequence) paired repeated function words at wrong positions and was discarded; the reported numbers use words occurring exactly once on each page (`scripts/bbox_stats.py`).

SSIM implementation: **scikit-image 0.26.0** (`skimage.metrics.structural_similarity`, 11×11 Gaussian window, K1=0.01, K2=0.03, data_range=255), installed user-site with `pip install --user --break-system-packages scikit-image` and imported via `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages` (root python does not put the user site dir on `sys.path`). No hand-rolled SSIM was needed. Pixel diff threshold: |diff| > 30 on the 0–255 grayscale scale.

## Where the +9 pages come from (per-section drift)

| Section | Word pp | WordCraft pp | Drift | Mean SSIM | Median SSIM |
|---|---|---|---|---|---|
| Front matter | 10 | 12 | +2 | 0.8651 | 0.8569 |
| Ch1 — المقدمة + الفصل الأول | 13 | 14 | +1 | 0.8351 | 0.8311 |
| Ch2 — الفصل الثاني | 52 | 58 | +6 | 0.7850 | 0.7823 |
| Ch3 — الفصل الثالث | 4 | 4 | +0 | 0.8649 | 0.8431 |
| Ch4 — الفصل الرابع | 14 | 14 | +0 | 0.8053 | 0.8276 |
| Conclusion — الخاتمة | 3 | 3 | +0 | 0.8992 | 0.9489 |
| References — قائمة المراجع | 1 | 1 | +0 | 0.8543 | 0.8543 |
| Appendix — الملاحق | 3 | 3 | +0 | 0.8760 | 0.8343 |
| **Total** | **100** | **109** | **+9** | **0.8124** | **0.7971** |

The extra pages are **not spread evenly**: Ch2 alone contributes +6 of the +9, front matter +2, Ch1 +1, and Ch3, Ch4, conclusion, references and appendix contribute **zero** — WordCraft paginates those sections exactly. Evidence for the mechanism, all measured:

- **Front matter +2 is two one-page spills, not gradual drift:** the cover's year line "2026م" spills onto a second page (WC p2 holds that one line only), and the English abstract spills onto a second page (WC p8 holds its last 12 words only). The TOC and both indexes then each take exactly one page in both engines.
- **Ch2 +6 is gradual accumulation in dense justified body text:** Word Ch2 averages 187 words/page; WordCraft fits fewer words per line (wider substitute- font glyphs — e.g. on Word p30 vs WC p33 the same line holds ~10–11 words in Word vs ~7–8 in WordCraft) and the deficit accumulates one extra page roughly every 8–9 pages (split pages at Word pp21, 30, 38, 46, 55, 63, 70).
- **Ch4 +0 despite the same 187 words/page** shows the drift is text-driven, not table-driven: Ch4's pages are dominated by tables and charts, whose fixed-height blocks paginate identically in both engines (though their internal geometry differs — see worst pages).
- **Section restarts mask the drift in the footers:** every chapter section restarts page numbering (Ch2 restarts at 13, Ch3 at 64, Ch4 at 67, conclusion at 80, references at 82, appendix at 83), so WordCraft's printed footer numbers re-sync at each chapter start even though its pagination has drifted — footers cannot be used as content anchors past the first pages of a chapter.

## Other observations (seen while inspecting the samples)

- **Cover logo duplicated in WordCraft:** the university logo appears once (top-left) on Word p1 but twice (top-left and top-right) on WC p1 — a floating-picture anchoring/mirroring difference, visible in `side-by-side/word001-vs-wc001-cover.jpg`.
- **Footnotes render correctly:** e.g. Word p27 vs WC p30 — the footnote text and separator line match, including the "1" marker placement. Footnotes are frequent: the docx carries 83 footnotes, and a bbox scan finds a footnote citation line in the y 660–735 pt band on 33 Word pages (mostly Ch1/Ch2); they follow the reflow like body text.
- **Tables keep their values but not their geometry:** all inspected tables (7, 8, 9, 11, 12) carry identical numbers; WordCraft columns are narrower and rows taller, which is the single biggest SSIM cost on table pages.
- **No content is missing or invented:** every Word page's words are found in WordCraft (mean block sequence ratio 0.6689; the residue is extraction noise — Word's PDF renders some Arabic words in presentation forms, e.g. "هللا" for "الله" — plus reflow), and no WordCraft page holds content absent from Word.

## Per-page table

WC = WordCraft page(s) for that Word page; primary = the WC page the image metrics were computed against. med|dx|, med|dy| are the median absolute word-box offsets (pt) over unique-word matches on that page pair; "—" means no unique-word match (divider p98: single word "الملاحق", extracted differently in the two PDFs).

| Word p | WC pp | Primary | SSIM | PixDiff | %px>30 | med|dx| | med|dy| | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | 1;2 | 1 | 0.8645 | 13.11 | 6.09% | 11.42 | 20.79 | split across 2 WC pages (metrics vs primary only); Front matter |
| 2 | 3 | 3 | 0.9935 | 0.37 | 0.24% | 7.47 | 0.71 | best-5 SSIM; Front matter |
| 3 | 4 | 4 | 0.9744 | 1.47 | 0.92% | 10.77 | 1.72 | Front matter |
| 4 | 5 | 5 | 0.9455 | 3.14 | 1.96% | 98.74 | 1.92 | Front matter |
| 5 | 6 | 6 | 0.8492 | 8.45 | 5.12% | 158.24 | 24.27 | Front matter |
| 6 | 7;8 | 7 | 0.6519 | 24.27 | 13.07% | 204.57 | 12.91 | split across 2 WC pages (metrics vs primary only); worst-5 SSIM; Front matter |
| 7 | 9 | 9 | 0.8042 | 9.18 | 4.35% | 17.08 | 3.58 | Front matter |
| 8 | 10 | 10 | 0.8309 | 7.50 | 3.49% | 6.68 | 5.79 | Front matter |
| 9 | 11 | 11 | 0.8141 | 8.91 | 4.71% | 8.91 | 26.79 | Front matter |
| 10 | 12 | 12 | 0.9227 | 3.89 | 2.06% | 4.65 | 3.58 | Front matter |
| 11 | 13 | 13 | 0.9790 | 2.19 | 1.03% | 9.50 | 0.66 | divider: المقدمة; Ch1 |
| 12 | 14 | 14 | 0.7581 | 15.88 | 8.43% | 164.43 | 34.88 | Ch1 |
| 13 | 15 | 15 | 0.7748 | 13.64 | 7.13% | 123.22 | 81.72 | Ch1 |
| 14 | 16 | 16 | 0.8552 | 8.85 | 4.63% | 26.48 | 147.05 | Ch1 |
| 15 | 17 | 17 | 0.8731 | 8.36 | 4.43% | 62.01 | 6.29 | Ch1 |
| 16 | 18 | 18 | 0.8811 | 7.78 | 4.12% | 10.68 | 96.24 | Ch1 |
| 17 | 19 | 19 | 0.8570 | 9.28 | 4.88% | 60.13 | 141.07 | Ch1 |
| 18 | 20 | 20 | 0.8542 | 9.31 | 4.86% | 49.45 | 93.81 | Ch1 |
| 19 | 21 | 21 | 0.8008 | 12.36 | 6.53% | 137.66 | 210.64 | Ch1 |
| 20 | 22 | 22 | 0.7865 | 13.06 | 7.01% | 124.66 | 177.84 | Ch1 |
| 21 | 23;24 | 23 | 0.8128 | 12.18 | 6.56% | 121.41 | 256.36 | split across 2 WC pages (metrics vs primary only); Ch1 |
| 22 | 25 | 25 | 0.7923 | 13.52 | 7.30% | 68.06 | 39.08 | Ch1 |
| 23 | 26 | 26 | 0.8311 | 11.42 | 6.23% | 133.09 | 39.75 | Ch1 |
| 24 | 27 | 27 | 0.9289 | 6.69 | 3.14% | 11.88 | 12.11 | divider: الفصل الثاني; Ch2 |
| 25 | 28 | 28 | 0.8043 | 12.62 | 6.66% | 115.93 | 47.05 | Ch2 |
| 26 | 29 | 29 | 0.8110 | 12.11 | 6.44% | 47.67 | 86.20 | Ch2 |
| 27 | 30 | 30 | 0.7847 | 13.76 | 7.26% | 65.06 | 166.80 | Ch2 |
| 28 | 31 | 31 | 0.8049 | 12.72 | 6.77% | 75.57 | 207.15 | Ch2 |
| 29 | 32 | 32 | 0.7635 | 14.11 | 7.37% | 156.71 | 299.41 | Ch2 |
| 30 | 33;34 | 33 | 0.7579 | 14.81 | 7.74% | 121.24 | 258.46 | split across 2 WC pages (metrics vs primary only); Ch2 |
| 31 | 35 | 35 | 0.7496 | 15.51 | 8.13% | 200.62 | 215.74 | Ch2 |
| 32 | 36 | 36 | 0.7715 | 14.03 | 7.33% | 81.78 | 232.84 | Ch2 |
| 33 | 37 | 37 | 0.7821 | 14.28 | 7.56% | 98.49 | 154.69 | Ch2 |
| 34 | 38 | 38 | 0.7817 | 14.96 | 7.94% | 158.98 | 82.01 | Ch2 |
| 35 | 39 | 39 | 0.7984 | 12.89 | 6.85% | 117.65 | 36.41 | Ch2 |
| 36 | 40 | 40 | 0.7984 | 13.02 | 6.90% | 126.84 | 85.05 | Ch2 |
| 37 | 41 | 41 | 0.7481 | 15.07 | 7.84% | 97.45 | 136.97 | Ch2 |
| 38 | 42;43 | 43 | 0.7948 | 13.38 | 7.10% | 108.48 | 164.87 | split across 2 WC pages (metrics vs primary only); Ch2 |
| 39 | 44 | 44 | 0.7969 | 13.24 | 7.06% | 131.27 | 152.53 | Ch2 |
| 40 | 45 | 45 | 0.7804 | 14.87 | 7.91% | 131.37 | 82.01 | Ch2 |
| 41 | 46 | 46 | 0.7972 | 13.29 | 7.04% | 149.72 | 11.32 | Ch2 |
| 42 | 47 | 47 | 0.7550 | 15.83 | 8.33% | 120.06 | 48.52 | Ch2 |
| 43 | 48 | 48 | 0.8004 | 12.56 | 6.65% | 154.25 | 126.85 | Ch2 |
| 44 | 49 | 49 | 0.7896 | 13.21 | 6.99% | 133.63 | 206.64 | Ch2 |
| 45 | 50 | 50 | 0.7915 | 13.80 | 7.33% | 170.69 | 250.69 | Ch2 |
| 46 | 51;52 | 52 | 0.7790 | 14.24 | 7.55% | 144.29 | 234.85 | split across 2 WC pages (metrics vs primary only); Ch2 |
| 47 | 53 | 53 | 0.8007 | 13.43 | 7.15% | 99.28 | 85.29 | Ch2 |
| 48 | 54 | 54 | 0.8097 | 12.56 | 6.68% | 152.15 | 74.10 | Ch2 |
| 49 | 55 | 55 | 0.7783 | 14.99 | 8.00% | 198.28 | 83.17 | Ch2 |
| 50 | 56 | 56 | 0.7979 | 13.08 | 6.94% | 116.79 | 32.07 | Ch2 |
| 51 | 57 | 57 | 0.7637 | 15.29 | 8.08% | 119.93 | 44.18 | Ch2 |
| 52 | 58 | 58 | 0.7948 | 13.26 | 7.03% | 106.31 | 40.96 | Ch2 |
| 53 | 59 | 59 | 0.8009 | 13.08 | 6.97% | 165.23 | 87.21 | Ch2 |
| 54 | 60 | 60 | 0.7232 | 16.64 | 8.66% | 198.37 | 177.95 | Ch2 |
| 55 | 61;62 | 62 | 0.7685 | 14.05 | 7.39% | 122.25 | 273.15 | split across 2 WC pages (metrics vs primary only); Ch2 |
| 56 | 63 | 63 | 0.7652 | 15.02 | 7.95% | 134.42 | 195.56 | Ch2 |
| 57 | 64 | 64 | 0.7769 | 13.91 | 7.27% | 134.11 | 73.13 | Ch2 |
| 58 | 65 | 65 | 0.7562 | 15.55 | 8.22% | 152.29 | 31.06 | Ch2 |
| 59 | 66 | 66 | 0.7999 | 12.96 | 6.88% | 61.10 | 7.41 | Ch2 |
| 60 | 67 | 67 | 0.7840 | 14.08 | 7.44% | 150.19 | 85.63 | Ch2 |
| 61 | 68 | 68 | 0.7638 | 15.18 | 8.05% | 165.22 | 168.95 | Ch2 |
| 62 | 69 | 69 | 0.7409 | 15.53 | 8.13% | 125.93 | 178.87 | Ch2 |
| 63 | 70;71 | 70 | 0.7861 | 14.00 | 7.46% | 203.40 | 327.07 | split across 2 WC pages (metrics vs primary only); Ch2 |
| 64 | 72 | 72 | 0.7742 | 14.56 | 7.72% | 140.77 | 193.40 | Ch2 |
| 65 | 73 | 73 | 0.8010 | 13.38 | 7.13% | 120.17 | 42.25 | Ch2 |
| 66 | 74 | 74 | 0.8117 | 12.24 | 6.55% | 156.36 | 33.23 | Ch2 |
| 67 | 75 | 75 | 0.7683 | 15.00 | 7.91% | 184.36 | 47.29 | Ch2 |
| 68 | 76 | 76 | 0.8151 | 11.99 | 6.39% | 106.19 | 129.23 | Ch2 |
| 69 | 77 | 77 | 0.7400 | 15.63 | 8.15% | 164.80 | 298.38 | Ch2 |
| 70 | 78;79 | 79 | 0.7464 | 15.59 | 8.17% | 150.02 | 254.43 | split across 2 WC pages (metrics vs primary only); Ch2 |
| 71 | 80 | 80 | 0.7824 | 13.89 | 7.32% | 138.25 | 273.16 | Ch2 |
| 72 | 81 | 81 | 0.7546 | 15.72 | 8.32% | 154.17 | 233.24 | Ch2 |
| 73 | 82 | 82 | 0.7789 | 13.91 | 7.30% | 161.08 | 111.81 | Ch2 |
| 74 | 83 | 83 | 0.7556 | 15.69 | 8.29% | 134.92 | 33.23 | Ch2 |
| 75 | 84 | 84 | 0.9112 | 5.89 | 3.19% | 104.62 | 4.46 | Ch2 |
| 76 | 85 | 85 | 0.9837 | 1.87 | 0.86% | 7.02 | 0.82 | divider: الفصل الثالث; best-5 SSIM; Ch3 |
| 77 | 86 | 86 | 0.7943 | 13.55 | 7.14% | 148.19 | 8.69 | Ch3 |
| 78 | 87 | 87 | 0.7898 | 13.50 | 7.05% | 156.78 | 140.13 | Ch3 |
| 79 | 88 | 88 | 0.8918 | 6.77 | 3.57% | 37.23 | 188.28 | Ch3 |
| 80 | 89 | 89 | 0.9966 | 0.23 | 0.14% | 3.60 | 0.18 | divider: الفصل الرابع; best-5 SSIM; Ch4 |
| 81 | 90 | 90 | 0.8333 | 9.72 | 7.62% | 28.40 | 3.04 | Ch4 |
| 82 | 91 | 91 | 0.8367 | 11.79 | 11.71% | 29.31 | 21.53 | Ch4 |
| 83 | 92 | 92 | 0.9033 | 4.88 | 3.25% | 46.86 | 1.18 | Ch4 |
| 84 | 93 | 93 | 0.8833 | 6.64 | 5.43% | 38.38 | 1.18 | Ch4 |
| 85 | 94 | 94 | 0.8684 | 9.37 | 10.09% | 79.80 | 24.70 | Ch4 |
| 86 | 95 | 95 | 0.7501 | 13.47 | 9.73% | 18.78 | 27.43 | Ch4 |
| 87 | 96 | 96 | 0.6965 | 15.68 | 10.78% | 51.51 | 31.97 | worst-5 SSIM; Ch4 |
| 88 | 97 | 97 | 0.7156 | 14.77 | 10.23% | 38.05 | 52.79 | worst-5 SSIM; Ch4 |
| 89 | 98 | 98 | 0.7110 | 15.07 | 10.39% | 47.04 | 31.97 | worst-5 SSIM; Ch4 |
| 90 | 99 | 99 | 0.8300 | 8.90 | 5.35% | 25.21 | 5.76 | Ch4 |
| 91 | 100 | 100 | 0.7228 | 15.57 | 11.93% | 94.62 | 27.95 | Ch4 |
| 92 | 101 | 101 | 0.7007 | 15.63 | 10.33% | 152.26 | 216.33 | worst-5 SSIM; Ch4 |
| 93 | 102 | 102 | 0.8252 | 11.67 | 12.50% | 14.50 | 96.34 | Ch4 |
| 94 | 103 | 103 | 0.9994 | 0.04 | 0.03% | 2.58 | 0.19 | divider: الخاتمة; best-5 SSIM; Conclusion |
| 95 | 104 | 104 | 0.7492 | 13.17 | 7.90% | 35.04 | 7.60 | Conclusion |
| 96 | 105 | 105 | 0.9489 | 2.64 | 1.58% | 35.82 | 71.34 | Conclusion |
| 97 | 106 | 106 | 0.8543 | 7.88 | 4.77% | 26.97 | 3.00 | References |
| 98 | 107 | 107 | 0.9994 | 0.05 | 0.03% | — | — | divider: الملاحق; best-5 SSIM; Appendix |
| 99 | 108 | 108 | 0.7943 | 10.60 | 6.37% | 9.62 | 26.69 | Appendix |
| 100 | 109 | 109 | 0.8343 | 8.26 | 4.91% | 8.73 | 55.26 | Appendix |

## Files in this directory

- `COMPARISON.md` — this report.
- `index.html` — interactive viewer (open from this folder; no server, no CDN).
- `metrics.csv` / `metrics.json` — raw per-page numbers (incl. same-number pairs).
- `alignment.json` — Word page → WordCraft page(s) mapping + method + overrides.
- `word/` (100× 150 dpi PNG), `wordcraft/` (109× 150 dpi PNG) — metric renders.
- `word-layout.txt`, `wordcraft-layout.txt` — `pdftotext -layout` page text.
- `word-bbox.xml`, `wordcraft-bbox.xml` — `pdftotext -bbox` word boxes.
- `viewer/word/`, `viewer/wordcraft/` — 110 dpi JPEGs used by the viewer.
- `side-by-side/` — 5 sample pairs (cover, TOC, body, table, footnote).
- `overlay/` — 100 aligned-pair overlays (Word ink red, WordCraft ink green, both yellow).
- `heatmap/` — 100 |diff| heatmaps (inferno).
- `scripts/` — `compute_metrics.py`, `align_seq.py`, `align_check.py`, `dispute.py`, `finalize_alignment.py`, `bbox_stats.py`, `make_visuals.py`, `explore_pages.py`, `check_footers.py`, `gen_report.py` (this file's generator).

## Note on method

The interactive viewer is plain HTML/JS diagnostic tooling in this comparison directory, not WordCraft app UI — a deliberate, narrow departure from the repo AGENTS.md "apps SHOULD be Rust only" rule (a SHOULD, stated here with its reason, as that file requires). No WordCraft source was touched; no result in this report is estimated — every number comes from a command run on the two real PDFs (see `scripts/`).
