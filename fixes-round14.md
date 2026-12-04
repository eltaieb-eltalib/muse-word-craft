# Round 14 — Latin digits draw in the Latin font (p91); table borders start on the row edge (p7)

Date: 2026-12-04. Renders: `fixes-round14/sm-thesis-wordcraft-r25.pdf` (digit fix only,
100 pp), `sm-thesis-wordcraft-r26.pdf` (digit + border fix, 100 pp).
Reference: Word 2013 SP1 32-bit, SM thesis docx (md5
`99c2d9b97ebc6b7bc10b082fdbb3badb`) + Word 2013 PDF (md5
`bc2d013b38c5b3504a7010d0cf948103`, 100 pp). Both md5s verified unchanged.
Measurement: Phase 11 method (`pdftoppm -png -gray -r 150`, `pdftotext -layout` /
`-bbox`, `align_seq.py` + `compute_metrics.py`; skimage needs
`PYTHONPATH=$HOME/.local/lib/python3.12/site-packages`).

## Result

| | r23 (round 12) | r25 (digit fix) | r26 (digit + border fix) |
|---|---|---|---|
| Pages | 100 | **100** | **100** |
| SSIM mean | 0.9657 | 0.9660 (+0.0003) | **0.9691** (+0.0034) |
| SSIM median | 0.9681 | 0.9684 | **0.9708** |
| SSIM min | 0.8432 (p56) | 0.8432 (p56) | 0.8432 (p56) |
| Pages ≥0.90 | 99 | 99 | 99 |
| Pages improved >0.001 | — | 9 | **15** |
| Pages regressed >0.001 | — | 0 | **0** |
| median \|dx\| | 0.13 pt | 0.13 pt | 0.13 pt |
| median \|dy\| | 0.09 pt | 0.09 pt | 0.09 pt |
| Alignment | 1:1 on all 100 | **1:1 on all 100** | **1:1 on all 100** |

### Target pages, before → after (r25 digit fix, r26 digit + border fix)

| Word page | r23 | r25 | r26 | Δ r23→r26 | Verdict |
|---|---|---|---|---|---|
| 7 (TOC) | 0.9172 | 0.9172 | **0.9783** | **+0.0611** | **FIXED** — border fix (see below) |
| 91 (correlation table) | 0.9166 | 0.9220 | **0.9607** | **+0.0441** | **FIXED** — digit + border fix |
| 8 | 0.9425 | 0.9425 | **0.9789** | +0.0364 | improved (border fix) |
| 9 | 0.9597 | 0.9597 | **0.9819** | +0.0222 | improved |
| 10 | 0.9696 | 0.9696 | **0.9918** | +0.0222 | improved |
| 82 | 0.9452 | 0.9463 | **0.9667** | +0.0215 | improved |
| 84 | 0.9500 | 0.9512 | **0.9729** | +0.0229 | improved |
| 86 | 0.9413 | 0.9454 | **0.9596** | +0.0183 | improved |
| 87 | 0.9387 | 0.9424 | **0.9536** | +0.0149 | improved |
| 88 | 0.9397 | 0.9435 | **0.9547** | +0.0150 | improved |
| 89 | 0.9407 | 0.9444 | **0.9556** | +0.0149 | improved |
| 90 | 0.9543 | 0.9569 | **0.9712** | +0.0169 | improved |
| 93 | 0.9676 | 0.9732 | **0.9817** | +0.0141 | improved |
| 81 | 0.9660 | 0.9660 | **0.9691** | +0.0031 | improved |
| 83 | 0.9703 | 0.9703 | **0.9795** | +0.0092 | improved |
| 28 | 0.9212 | 0.9212 | 0.9212 | 0.000 | unchanged — break divergence (see below) |
| 57 | 0.9230 | 0.9230 | 0.9230 | 0.000 | unchanged — break divergence (see below) |
| 56 | 0.8432 | 0.8432 | 0.8432 | 0.000 | unchanged — total-fit, see round 13 |
| 92 | 0.9743 | 0.9743 | 0.9743 | 0.000 | unchanged (already high) |

Worst 5 in r26: 56 (0.8432), 28 (0.9212), 57 (0.9230), 1 (0.9241), 70 (0.9369).
p7 and p91 are out of the worst 5.

## Fix 1 — Latin text in an RTL run draws in the Latin font (p91)

**Root cause (measured, three independent ways).** WordCraft drew the Latin digits in
the correlation / Cronbach tables in Liberation Sans while Word draws them in
Simplified Arabic:

1. `pdftohtml -xml` per-word fonts: Word p91 digit values are
   "ABCDEE+Simplified Arabic" size 17; WC r23 p91 table digits ("0.356", "0.227")
   are font 2 = "DQVIMI+LiberationSans" size 17. WC's BODY-text "0.356" (in a
   paragraph) IS in Simplified Arabic — the bug is specific to the table-cell
   digit runs.
2. bbox heights: Word's table digit values 18.30 pt (Simplified Arabic metrics at
   11 pt); WC r23 14.28 pt for "0.356" (Latin font metrics). Widths: Word "0.356"
   26.56 pt vs WC r23 27.09 pt.
3. WC r23 p91 content stream: 144 text runs in f0 (SimplifiedArabic) 11 pt, 38 in
   f1 (LiberationSans) 11 pt — the ~38 f1 runs match the ~39 digit runs.

The docx runs: digit runs ('0.356', '5', '20') carry `rFonts
ascii="Simplified Arabic" hAnsi="Simplified Arabic"`, **no `w:cs`**, `rtl=True`,
sz=22. The Normal style's `rFonts` has `cs="Arial"`. The engine chain:
`ResolvedChar::uses_complex` returns true for every character in an RTL run
(`self.rtl || ...`), so the builder used the complex ResolvedChar whose `font_cs`
resolved to the Normal style's Arial (round 7: `ResolvedChar::from` only falls
back to the run's ascii font when `c.font_cs` is None, but here it is
`Some("Arial")` from the style). Arial substitutes to Liberation Sans. Word picks
a character's font by its SCRIPT: Latin digits get the run's ascii font
(Simplified Arabic); only complex-script characters get the cs font.

Font advances (fontTools, 11 pt): Simplified Arabic digits 5.78 pt vs Liberation
Sans 6.12 pt (−0.33 pt/digit); Simplified Arabic Latin letters are also NARROWER
than Liberation Sans by ~10% ("Pearson" 36.9 vs 41.0 pt). So switching the drawing
face to the Latin font makes the text narrower, not wider — it cannot add pages
the way round 7's fix did (round 7 changed `key.complex`, hence the line height
and size as well as the face).

**Change** (`crates/layout/src/para/builder.rs`, `segment_keys`): when a character
is not a complex-script character and its segment is complex and the cs face
differs from the Latin face, the segment's face is set explicitly to the Latin
face. The segment stays marked complex, so its line height (`line_face_for`),
size and kerning are unchanged — only the drawing face moves. Whitespace keeps
the complex face: its advance is a layout quantity the justification absorbs, and
changing it would re-break every justified line.

**Effect.** r25 "0.356" bbox height 18.23 pt (Word 18.30), width 26.65 pt (Word
26.56); `pdftohtml` font is now "ATCYML+SimplifiedArabic". p91 diff px
77,267 → 73,027 (−4,240). Nine table pages improve, zero regress.

**Regression test** (`latin_text_in_a_right_to_left_run_draws_in_the_latin_font`,
§29): a p-value run (font Simplified Arabic, font_cs Inter, rtl) — every
cluster's style face must be the Simplified Arabic face. Fails without the fix,
passes with it (verified via `git stash`).

## Fix 2 — horizontal table borders start on the row edge (p7)

**Root cause (measured).** p7's diff is 78% table borders (37,000 of 47,400 diff
px). Vector check (content streams): Word's header border rect spans top-down y
105.02–105.5 pt (a 0.48 pt filled rect); WC's stroked line is at y=104.97 pt.
Row heights are essentially identical (Word 25.44 pt vs WC 25.47 pt), row
bottoms identical (130.46 vs 130.44), heading and all table text at identical y
(bbox dy +0.1 pt). So the table layout is correct — only the border ink is
misplaced: Word draws each horizontal border as ONE filled rect whose top sits
on the row boundary and which extends DOWN 0.48 pt (verified on p7: 24 rects,
one per boundary, pitch 25.44 pt; and on p91/p87: same 0.48 pt rects, pitch
23.52 pt). WC drew a stroke CENTRED on the boundary (ink [edge − 0.25,
edge + 0.25]), putting half the ink above the edge and flipping a pixel row at
150 dpi (0.29 pt vector difference, 0.48 pt/px).

**Change** (`crates/layout/src/table.rs`, `finish_table_rows`): both the top and
the bottom horizontal rule of a cell shift down by half the rule width, so the
ink spans [edge, edge + width]. Inside borders stay coincident: the row above's
bottom rule and the row below's top rule shift down by the same amount. Vertical
rules are unchanged (their union with the horizontal ink already matches Word).

**Effect.** r26: **p7 0.9172 → 0.9783 (+0.0611)**, p91 0.9220 → 0.9607 (border
fix adds +0.0387 on top of the digit fix), p8 +0.0364, p9/p10 +0.0222 each;
15 pages improve >0.001, **0 regress**. p7 diff px 47,400 → 18,262 (−61%);
p91 diff px 77,267 → 54,995 (−29%). Vector check (WC PDF content stream, which
uses top-down y): every horizontal table border line moved exactly +0.25 pt
(half the 0.5 pt width) — e.g. p7 lines 104.97, 130.44, 155.91… → 105.22,
130.69, 156.16…, matching Word's rect tops (105.02, 130.46, 155.90…) to
~0.2 pt; the ink overlap with Word's rects goes from 0.18 pt to 0.43 pt per
border (rect [665.38, 665.86] vs WC line 665.31 → 665.56).

**Known imperfection — top border drawn twice.** At each table's TOP border only,
WC emits a second, unshifted line inset by ~0.2 pt from the cell edges (p7:
y=104.97, x=[72.2, 249.7] beside the shifted y=105.22, x=[72.0, 250.0]; p91:
y=96.97 beside y=97.22). It was already present in r25, coincident with the
outer line and invisible; the shift separates it by 0.25 pt. Its source was not
identified (not a paragraph `pBdr` — the first-row paragraphs carry none; not
`finish_table_rows`, which emits only the shifted rules; not a cell-border copy
onto `rp.borders`). Inside borders are single lines. The net effect is still
strongly positive, but the top border should be a single line — follow-up: find
the second top-border emission path and shift it too (or remove the duplicate).

**Regression test** (`table_horizontal_borders_start_on_the_row_edge`, §29): a
2×2 table with 3 pt borders — the topmost horizontal rule sits 1.5 pt below the
first row's top edge. Fails without the fix, passes with it (verified via
`git stash`).

## p28 / p57 — break divergence, root-caused, NOT fixable this round

**Measured.** Both pages' divergence starts in the top (continuation) paragraph
and cascades through the page:

- Layout diff: p28 Word L0 ends «…والتفاعل», WC L0 ends «…والتفاعل معها» (WC
  fits one more word); p57 Word L0 ends «…وقد يؤدي عدم الرضا», WC ends «…وقد
  يؤدي عدم الرضا إلى سلوكيات».
- Line widths (fragment-based): p28 L0 Word natural 446.5 pt (slack +21.5,
  STRETCH) vs WC natural 479.6 pt (overrun +11.6, SHRINK — within the 0.25
  spaces cap of ~15.2 pt); p57 L0 Word natural 471.3 pt (overrun +3.3, slight
  shrink) vs WC natural 455.5 pt (slack +12.5, stretch) — opposite directions,
  confirming total-fit behaviour, not a per-line cap.
- dy ≈ 0.0–0.1 pt everywhere (lines align vertically); dx outliers up to ±90 pt
  from the different breaks.
- Diff share (r23, |Word−WC|>30): p28 top paragraph (y 48–288 pt) 65% of the
  diff, the rest of the page 35%; p57 top 60%, rest 40%. Line-by-line layout
  text: p28 15 of 17 lines differ in word sequence, p57 17 of 17 — the
  divergence cascades through the whole page, not just the top paragraph.
- p57: Word 16 lines vs WC 17 lines (WC takes one extra line); the footnote
  marker «1» also wraps differently (Word «…مصادرها.1» on one line, WC splits
  «1» onto its own line).

This is the SAME root cause as p56 (greedy vs total-fit line breaking, round
13): Word optimises the whole paragraph; WordCraft's greedy breaker cannot
reproduce it with any per-line gate. Per the brief, no total-fit breaker was
re-implemented in this round. **Honest outcome: root cause identified with
measured numbers, not fixable this round.**

## p56 — unchanged (0.8432)

Still the ONLY page below 0.90. Same cause as p28/p57 (total-fit). Round 13
proved no per-line cost can work and the DP breaker regresses 64 pages; the true
break objective must be reverse-engineered with synthetic justified paragraphs
before another attempt.

## Checks

- Full layout suite: **918 passed, 3 failed** (pre-existing hyphenation/proofing:
  `auto_hyphenation_breaks_long_words`,
  `fragmented_hidden_text_lays_out_like_the_visible_text`,
  `hyphenation_and_proofing_follow_each_runs_language` — missing craft-i18n
  data, same 3 as rounds 5–13); new tests pass (918 = 916 + 2).
- `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout
  --all-targets -- -D warnings` clean.
- Release builds: r25 (digit fix) 14m 36s; r26 (digit + border fix) 14m 46s.
- Reference md5s unchanged (verified after r25 and r26): docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
  `bc2d013b38c5b3504a7010d0cf948103`.

## Files changed (git diff)

- `crates/layout/src/para/builder.rs` — script-based drawing face in
  `segment_keys` (Latin chars in a complex segment draw in the Latin face).
- `crates/layout/src/table.rs` — horizontal table borders shift down by half
  the rule width in `finish_table_rows`.
- `crates/layout/src/tests.rs` — two new tests (both fail without their fix,
  pass with it).
- `fixes-round14/` — this report, scripts (`diff_pages.py`, `diffmap.py`,
  `pdf_lines.py`, `align_seq.py`, `compute_metrics.py`),
  `sm-thesis-wordcraft-r25.pdf` (100 pp, digit fix only),
  `sm-thesis-wordcraft-r26.pdf` (100 pp, digit + border fix),
  `metrics.json` / `alignment.json` (r26),
  `metrics-r25.json` / `alignment-r25.json` (r25, regenerated from the r25 PDF),
  `metrics.csv`, `word/` + `wordcraft/` renders (r26),
  `word-layout.txt`, `wordcraft-layout.txt`, `word-bbox.xml`,
  `wordcraft-bbox.xml`, `p007-diff.png`, `p028-diff.png`,
  `p057-diff.png`, `p091-diff.png` (r26 diffs).

## What remains / next step (Round 15)

1. **p56 (0.8432) is still the ONLY page below 0.90**, with p28/p57 next
   (0.9212/0.9230). p28/p57/p56 share the total-fit cause: reverse-engineer
   Word's true break objective with synthetic justified paragraphs; until that
   objective is identified, do NOT re-implement a total-fit breaker.
2. The table top border is drawn twice (see Fix 2 imperfection): find the
   second top-border emission path (inset, unshifted) and shift it too, or
   remove the duplicate.
3. The vertical table borders use the centred stroke while Word's vertical rects
   sit in the gap between columns — measured but not changed; assess separately.
