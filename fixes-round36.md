# Round 36 — Phase-jump mechanism (height model, 94%), 10 pt Latin, row-top quantization — measurement-only, no engine fix

**Date:** 2026-12-06. **Scope:** host-side only — NO VM work, NO guest scripts, NO
Win7 VM boot (probe34 Word run still blocked, awaiting the user's plain-words
go-ahead via the parent). **No engine code changed; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Scratch: `~/workspace/r36-scratch/` (`phase.py`–`phase11.py`, `phase_proto.py`,
`phase_proto2.py`, `task2.py`, `task2b.py`, `task3.py`, `task3b.py`).

## 1. Phase-jump mechanism — the height-accumulation model fits transition POSITIONS at 94%

Round 34 established: Word baselines sit on a 0.12 grid; the grid phase is a
page-level state, 0.02 → 0.05 → 0.07 → 0.10 (increments +0.03/+0.02/+0.03),
advancing every ~4 lines. This round tested what determines WHERE the jumps land,
using Word's own Tm baselines (`~/workspace/r34-scratch/word-tm.json`, body area
y in (70, 640)) on pages 12–85 (72 pages, tables 86–91 excluded).

### The winning model: transitions at accumulated-height crossings

**Rule:** a transition fires at the first line whose *ideal accumulated height*
from the page's first baseline exceeds m·T, where the ideal height subtracts the
jumps already applied (h_k = (y_k − y_0) − (phase_k − 0.02)), with **T ≈ 163.5 pt**
and the fixed size cycle +0.03 / +0.02 / +0.03. Fit (exact page-transition-set
match, first 3 transitions):

| T (pt) | exact |
|---|---|
| 159.14 (4 × 39.785) | 38/72 |
| 160–161 | 55/72 |
| 162 | 58/72 |
| **163–164** | **68/72 (94%)** |
| 165 | 57/72 |
| 170 | 27/72 |

Origin matters: measured from the **first baseline** (not the top margin — the
top-margin origin scores only 8/72 at T=163). Strict `>` vs `>=` makes no
difference at T=163–164. The 4 remaining BAD pages at T=163.5 are not yet
identified individually in the scan output (the T=160 detail listed 17 BAD,
mostly the 3rd transition predicted at line 12 vs observed 13 on heading-first
pages; T=163.5 resolves most of those). The jump SIZES are exact: cumulative
phase after j jumps is deterministic (C_2 = 0.05 in 43/43, C_3 = 0.08 in 25/25).

Why 163.5 pt has no clean physical meaning yet: it is 4.11 × the body pitch
(39.785), 9.08 × the docGrid linePitch (18 pt), and 163.5 = 654/4 only if the
text height were 654 pt (it is 648 pt; 648/4 = 162, which scores only 58/72).
Treat T ≈ 163.5 as an empirical constant, not a derived law. Equivalently it
is a drift accumulator with ε ≈ 0.00487 pt/line (0.02 × 39.785 / 163.5), but the
drift model alone cannot fit positions AND sizes simultaneously (positions want
ε ≈ 0.005–0.0053; sizes want ε ≈ 0.0058 so drift at jump lines rounds to
0.03/0.05/0.08).

### Hypotheses refuted this round (quantified)

- **Global accumulator (jumps at fixed global line indices):** jump global-line
  index G mod 4 is uniform {0:36, 1:31, 2:43, 3:31} over 141 jumps; best global
  (ε, A0) fit scored −244 (42/141 true positives, 187 false positives). REFUTED.
- **Paragraph-line schedule (jumps at paragraph lines 5/9/13):** continuations
  jump at chunk lines 5/9/13, not paragraph lines (e.g. blk110 p26, l0=12:
  paragraph model predicts chunk lines 1/5/9; observed only [5]). REFUTED.
- **Height from the top margin:** first-transition heights (Word y − 72) span
  188–228 pt across pages with no common value; first-baseline heights also
  spread (169–209 pt). REFUTED.
- **Carry-over across chunks (phase as a function of the preceding chunk's
  end):** phase_first(next) − phase_last(prev) mod 0.12 is {0.0: 35, 0.02: 20,
  0.03: 21, 0.08: 1}; continuous-extension prediction matches only 7/77.
  REFUTED as a simple carry-over — instead the phase is a page-level state that
  chunks inherit (every continuation chunk on a new page starts at 0.02).
- **Phase vs absolute position (hypothesis a as originally framed):** vacuous —
  W0 mod P is deterministic for P a multiple of 0.12. The real test (first
  transition height / first-baseline y predicting L1) failed: L1 does not
  correlate with anchor_err, first-chunk pitch, heading-line count,
  previous-page line count, page number, or chapter-start status.
- **Line-count model in Word's own indexing:** modal schedules [5,9,13]
  (all-body), [4,8,13] (heading-first), [6,9,13] (p27/35/38/44/57/60),
  [5,10,13] (p50/55/63), [5,8,12] (p19) — too many exceptions to be a rule;
  the height model subsumes it (for uniform pitch the two coincide; the height
  model wins on mixed-pitch heading pages).

### The d-offset (grid-rounding phase per chunk) is STILL unknown

The d-model W_k = W_0 + 0.12·round((k·p+d)/0.12) − 0.12·round(d/0.12) + J_k fits
77/78 chunks (pitch 39.785, n≥4) with 0 errors using an oracle best-d per chunk
(1 line error over 732 lines). But no predictor for d was found: d=0 alone gives
80 line errors; best tested single rules — d=phase(W0)−0.02 (110 errors),
d=(W0−v)%0.12 (181), d=shift%0.12 (202), d=anchor_y%0.12 (91), d=0.06 (343).
d clusters at ≈0.00 (48 chunks), 0.03, 0.06, 0.10 but follows none of phase,
(W0−v), shift, or anchor_y. 122/973 lines mismatch the d=0 model by exactly
±0.12 (near-.5 rounding boundaries). **The per-line chain stays blocked on d.**

### Prototype: applying the height-model jumps to WC's baselines — NOT implemented

`phase_proto.py` / `phase_proto2.py`: apply J_k (T=163.5, sizes +0.03/+0.02/+0.03,
computed from WC's own geometry — what the engine would do) to the 1089 matched
body lines in `tm_table.json` and re-measure the Tm dy vs Word:

- Median |dy| 0.045 → **0.030**, mean 0.048 → 0.037, p90 0.110 → 0.085.
- **Improved 461 lines, regressed 212 lines** (T=162/164 give the same picture).
- Gating by shift does not rescue it: `|shift|<0.06` gate → median unchanged
  (0.045→0.045), 52 improved / 8 regressed (nearly a no-op, only 119 lines);
  the regressions are not concentrated in DROPPED chunks.
- **Decisive: the pages with the most regressions are exactly the worst SSIM
  pages — p87 (0 improved / 7 regressed), p89 (0/7), p88 (0/6), p90 (2/6),
  p86 (0/5), p91 (5/5).** The height model is body-page-specific; on table
  pages (86–91) Word's phase behaves differently (frequent transitions,
  including +0.05 jumps at page line 2), so the model fires at the wrong lines
  and shifts body text after tables the wrong way.
- The dy changes are ≤0.08 pt (≈0.17 px at 150 dpi) — sub-pixel, so the SSIM
  gain would be unmeasurable even where the model is right.

**Decision: do NOT implement the phase-jump fix.** It needs, before any engine
change: (a) a d-offset predictor, (b) the 4 BAD pages resolved, (c) a
table-page model (or an explicit body-pages-only scope), (d) the DROP/phase
interaction understood. The height model is the strongest lead yet (94% of
transition positions), but it is not yet an engine rule.

### Side findings (phase work)

- **Anchor-dump line counts overcount headings.** The anchor table says each
  chapter heading chunk has 2 lines (l0=0, l1=1), but both PDFs show 1 line per
  heading (Word p25: 98.9, 156.86, 200.66; WC p25: 98.78, 156.74, 200.66 —
  5 body baselines each, counts match). The dump's l1−l0+1 inflated WC line
  counts on heading pages and confounded the earlier WC-line-index models; the
  height model (which uses Word's own y values) is unaffected. Do not trust
  anchor-dump line counts for headings.
- **WC p30 has one spurious Tm baseline at 182.22 (phase 0.06)** — not one of
  the four phases, no Word counterpart (Word: 180.38; WC: 180.5 and 182.22).
  Unexplained, single occurrence, noted not chased.
- Table pages p83/84/85 start at phase 0.05 (not 0.02) and p24's first
  transition is at line 3 — the page-top phase reset does not hold on
  table/section-start pages; this is task-3 territory (see §3).

## 2. 10 pt Latin line-height — already exact in the thesis; NO fix

Probe32/33 Word PDFs contain **no Latin text at all** (0 Latin runs; probe33
is sz 22 Calibri, probe32 is Arabic sizes) — so the only on-disk 10 pt Latin is
the thesis footnotes (FootnoteText style: Calibri 10 pt, line 240 = 12 pt; the
footnotes are Arabic references with Latin URL runs, plus pure-Latin English
references on p22–23). Measured on **all 38 footnote pages** (`task2b.py`,
pdftotext -bbox matched to Tm baselines, 113 footnote lines):

- |dy| (WC − Word) median **0.08**, p90 0.20. Pure-Latin footnote lines (12):
  dy range −0.16..−0.04, mean −0.073.
- Within-footnote pitch diffs (WC − Word): n=11, mean −0.011, histogram
  {0.0: 8, −0.12: 2, +0.12: 1}. Word's footnote pitch is 12.24 (12 pt + the
  Calibri 10 pt natural line height 12.2, quantized to the 0.12 grid); WC
  matches it.
- The p63 "count mismatch" (Word 3 vs WC 4 footnote lines) is a bbox-grouping
  artifact: the Arabic word "إ" sits 3.5 pt below its line's top and crossed
  the 2.5 pt grouping threshold into its own group — not a real WC error.
  (The one −79.6 dy outlier in the raw table comes from the resulting pairing
  shift; the median is the robust figure.)

This confirms round 28's own caution (`fixes-round28.md` §"10 pt Latin":
"The thesis footnotes do NOT show it the same way (p19 footnote first line
684.94 Word vs 684.9 WC — essentially exact), so do NOT apply a probe-derived
fix blindly"). The probe28d numbers (TNR10/Carlito10 first baseline ~1.15–1.27
pt too low, pitch ~0.4–0.7 pt/line too tall) **do not reproduce on the only
on-disk 10 pt Latin data**. The mechanism, if it exists, lives in pure-Latin
paragraphs (probe34 §C, Calibri 10 pt 1.0×) for which no Word data exists — it
needs the blocked probe34 Word run to confirm. **No engine fix.**

## 3. Table row-top quantization — already exact; NO snap rule needed

`tm_table.json` has no Word first baseline for any of the 488 cell rows
(`word_first_y` is None throughout), so row positions were re-derived from the
Tm baselines directly (`task3b.py`: bucket each page's Word/WC Tm baselines by
WC's row_top intervals, take the first baseline per row). Tables on p81–91 and
p93 (Tables 7, 11, 12 and others):

- **Row first baselines: dy (WC − Word) between −0.17 and +0.07, mostly 0.00
  to −0.05.** Row pitches match exactly (Word 23.52 vs WC 23.52; 44.52 vs
  44.52; 65.40 vs 65.43). Cumulative row offsets from the table's first row are
  already multiples of 0.12 (mod 0.00–0.03) in both Word and WC.
- **There is no row-top quantization error to fix.** A row-top snap rule would
  move nothing (rows are already on the cumulative 0.12 grid) and cannot be the
  cause of the p87/p88/p91 SSIM gap.
- The WC "extra" Tm baselines inside table rows are **combining-mark Tm ops**,
  not extra wrapped lines: p91 table 250 row 6 extras at 294.36 (= 293.18 +
  1.18), 336.24 (= 335.06 + 1.18), 359.39 (= 356.06 + 3.33); p93 table 264 row
  5 extras at 249.84 (+1.18) and 312.72 (+3.33); p86 row 4 extra at 287.88
  (+1.18). Word renders the identical marks via `TD` moves inside the same Tm
  (round 35: mark ink within 0.03 pt of WC's) — a text-layer structure
  difference, not a rendering difference. (The earlier `task3.py` dy values of
  +10.4/+12.5 were a measurement bug: `wc_first_y` in the anchor table is the
  line TOP, not the baseline, and was compared against Word's Tm baselines.)
- The p81 row-4 "wc=4 vs word=5" count mismatch was an open-interval artifact
  (the last row's interval ran to lo+400 and swept in other content); with a
  bounded interval both PDFs have 1 baseline there.

## 4. Root cause per worst page (measured evidence)

- **p87 (0.9712), p88 (0.9717), p89 (0.9724):** table rows exact (≤0.05);
  the one body paragraph on each page — the centered "يتضح من الجدول (7/8/9)"
  paragraph (SA11 1.15×, pitch 20.970, `<w:jc w:val="center"/>`,
  spacing before/after 20 twips = 1 pt, follows the table) — has its first
  baseline **+0.07 too low by Tm** (Word 481.87, WC 481.94 on p87/88/89;
  p86's "يتضح من الجدول (6)" is the same: Word 460.87, WC 460.94). The anchor
  table's dy (+0.1206) overstates it: it is the ideal-v error, and the grid
  quantization partially compensates it in the rendered Tm. The gap from the
  table's last line baseline to the paragraph's first baseline is 0.12 larger
  in WC's ideal geometry (Word 22.32 vs WC 22.44 on p87). Which component is
  0.07–0.12 too large — cell descent (5.258), cell bottom padding, table
  bottom border, or the 1 pt space_before — is **not yet isolated**, so no
  blind −0.12 adjustment is applied. Next step: measure Word's table-bottom
  border y from the PDF graphics and compare the last row's internal geometry.
  (Note: the body DROP rule does NOT fire here — vmod = 0.08, not < 0.06 — so
  this is an anchor/table-bottom error, not a DROP error, and not the Round 32
  centered-caption gate.)
- **p91 (0.9626, worst):** table rows exact (≤0.05); the post-table paragraph
  ("تم اختبار فروض الدراسة…", blk253) is exact by Tm (Word 251.21, WC 251.18,
  dy −0.03). **The p91 SSIM gap is therefore NOT a layout error.** It is the
  known Table 12 "(…)" font-substitution residual (Word Arial `(` 12.31 pt vs
  Liberation Sans 10.32 pt — no layout fix exists) plus the body paragraph 698
  phase/dy (round 34: exact Tm dys −0.03, −0.03, +0.09, −0.03, −0.03, −0.03)
  plus the combining-mark Tm structure. No layout fix is available from this
  data.
- **p12 (0.9723):** body chunks dy −0.12 to −0.19 (WC ABOVE Word): blk35
  (pitch 39.902) dy −0.162, anchor_err −0.185; blk37 (pitch 26.523) dy −0.192,
  anchor_err −0.172; blk39 dy −0.122. A section-start anchor error (Word's
  baselines sit a grid step + phase lower than WC's). The DROP rule cannot
  explain blk37 (pitch_mod = 0.003, not > 0.06). Not isolated to a single
  component — no fix this round.

## 5. What remains / next step

1. **User go-ahead → run the probe34 guest steps → run `probe34_readout.py`.**
   Still blocked (rounds 34–35); it settles §A (bold DROP/floor discriminator),
   §B (number-cell boundary) and §C (10 pt Latin in pure-Latin paragraphs).
2. **Phase jumps:** the height model (T≈163.5, 94% of transition positions,
   sizes exact) is the strongest lead, but an engine change needs the d-offset
   predictor, the 4 BAD pages, and a table-page model (or an explicit
   body-pages-only scope) — the current prototype regresses the worst pages.
3. **Post-table paragraph (+0.07, p86–89):** isolate which component makes the
   post-table gap 0.07–0.12 too large (table-bottom border measurement from the
   PDF graphics; last-row internal geometry). If it isolates to one component,
   that is the single fix for the four worst pages.
4. **p12 section-start anchor** (−0.12 to −0.19) — same isolation work as (3).
5. Then: release build (never while the VM is up), re-render the thesis,
   re-measure with the Phase 11 method, verify 100 pp and no regressions.

## Checks run

- Reference md5s verified unchanged at the end of the round:
  `thesis-final-v3.docx` 99c2d9b97ebc6b7bc10b082fdbb3badb;
  `thesis-final-v3-gridfix.pdf` bc2d013b38c5b3504a7010d0cf948103.
- Fonts verified present at the start of the round (Simplified Arabic 2 faces,
  Carlito 4, Times New Roman 4 in `fc-list`).
- No engine code changed, so no rebuild / re-render was run (the r61 render in
  `~/workspace/r34-scratch/sm-thesis-debug.pdf` is the measurement baseline);
  no repo checks re-run. The Win7 VM stayed down throughout. No GitHub push
  (parent handles pushes). No scratch files committed (§35).
