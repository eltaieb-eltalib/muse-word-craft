# fixes-round75.md — Round 75: first-glyph ink alignment decision table — NOT CLEAN — STOP, do not implement — ENGINE STAYS r69

## 0. Verdict up front

1. **Decision table NOT CLEAN. The global first-glyph ink-alignment hypothesis (M1) is REFUTED.** Word does NOT shift RTL lines so the first glyph's ink touches the line edge. On SM body, the slope of Δright on WC's shortfall is **−0.038** (M1 predicts 1.0), n=33 truly-full justified lines, Δright mean −0.21 pt vs M1's predicted +5.09 pt. On the doc2 residual lines Δleft ≈ 0, which a whole-line shift would violate. **Do NOT implement a global shift.**
2. **The R74 residuals are re-explained — three of the four are NOT first-glyph effects at all.** `يعملون بها` −6.41 and `قائمة الملاحق`/`قائمة المصادر` −5.00/−4.95 are **word-order reversal artifacts**: Word renders those paragraphs LTR (their Arabic runs lack run-level `w:rtl`) while WC renders them RTL, so a different glyph sits at the edge. Only `والمبيعات` −2.24 and the header fragment `ةح` −1.04 are genuine first-glyph effects, and they are narrow (nominal tables only) with **no clean rule** — the shaped/nominal boundary is unexplained. Banked as a lead, not implemented.
3. **MAJOR FINDING (this round): the reversal mechanism is run-level `w:rtl`.** Word 2013 lays out multi-word lines in doc2's front-matter index tables (tbl42/44/46) and certain headings/dividers in LTR word order; WC lays them out RTL. Proven by 300-dpi pixel crops and a tiling census. The trigger is the run-level `w:rtl` flag in rPr — paragraphs whose Arabic runs lack it render LTR even when the paragraph has `w:bidi`. Doc2 has 83 such paras; SM has 0 (explains zero reversal in SM); POM has 1 (the Basmala). R74's "front matter matches exactly" holds for breaks/widths only, NOT positions. **The reversal fix is a SEPARATE mechanism needing its own decision table/round (Round 76 candidate) — do NOT bolt it onto Round 75.**
4. **Engine stays r69: measurement-only round — no engine change, no build, no render change, no SSIM re-measurement.** (No build was run: the Win7 VM was up the whole round, which would have blocked a build in any case; no build was needed.)
5. **Probes: still no Word PDFs** for probe64both.docx or probe51ceil.docx — both still await their Word runs.

## 1. Decision table (step 1, written first)

Full table: `~/workspace/r75-scratch/decision-table.md` (scripts `r75a`–`r75g`,
outputs `r75b_sm/doc2/pom.json`, `r75e_sm/doc2/pom.json`, `r75g_sm.json`).

### 1.1 M1 (global Word line-shift) REFUTED on SM body

Matched Word↔WC lines (same page, |Δy|≤0.6 pt, difflib ≥0.8 on space-stripped
visual strings): SM 1567/1674, doc2 1309/1559, POM 1250/1252. For SM body RTL
lines the text-area right edge is 540 pt; `wc_short = 540 − WC ink_x1` is the
first glyph's shortfall as WC renders it; M1 predicts Δright = wc_short (slope 1)
and Δleft = Δright on last lines.

- Genuine body-para RTL lines: 1286; Δright mean −0.35, median +0.08, 24 with
  |Δright|>0.5.
- Truly-full justified lines with wc_short ∈ [0.5, 7] (first-glyph ink short by
  0.5–5.55 pt in WC): **n=33, wc_short mean 4.90, Δright mean −0.21, median −0.23,
  range −1.20…+0.26, slope Δright ~ wc_short = −0.038** (M1 predicts +4.90 / 1.0).
- Genuine body lines with wc_short ∈ [0.5, 7] (any ink_w): n=137, Δright mean +0.06.
- All full lines (ink_w ≥ 450): n=898, Δright mean −0.07, median −0.07.
- Word's ink falls short of the edge by the SAME amount as WC's (wd_short mean =
  wc_short mean on the informative lines). **M1 is decisively refuted.**
- SM LTR lines (199): Δleft median 0.00. The 66 with |Δleft|>0.5 are footnote
  lines (size 10.56, first char '1'/'2') shifted as a WHOLE by ≈+5.3 pt
  (Δleft ≈ Δright) — a footnote-indent difference, not a first-glyph effect.
- POM control (1250 LTR body lines): Δleft mean +0.01, median +0.02, **0 lines**
  with |Δleft|>0.5. No first-glyph effect.

### 1.2 The R74 residuals, re-explained

| residual (R74, WC−Word) | verdict |
|---|---|
| `يعملون بها` −6.41 | REVERSAL artifact. Word's rightmost word is بها (LTR order) → rightmost glyph ا (alef, RSB≈0) → ink touches the edge (534.54 vs col-0 edge 534.45); WC's rightmost word is يعملون → rightmost glyph ي-initial (RSB≈6.41) → ink short by 6.41. Different glyph at the edge, not an alignment rule. |
| `قائمة الملاحق` −5.00, `قائمة المصادر` −4.95 | REVERSAL artifact. Same pattern: Word rightmost = الملاحق/المصادر (ق-final), WC rightmost = قائمة (ة). |
| `والمبيعات` −2.24 (doc2 p12 y=708.0, tbl44 col-0, single word) | Genuine, narrow, nominal-scope only. Char-level PDF origins (pt): Word و 527.47 / WC 525.17 (+2.30); ا 526.51 / 524.20 (+2.31); ل 523.16 / 516.10 (+7.06); م 510.71 / 510.70 (+0.01); all glyphs left of م agree ≤0.10. Δleft = +0.04 — the line does NOT shift. WC matches the NOMINAL cumulative origins on all 9 glyphs (≤0.03 pt) — r69 re-confirmed. Word matches nominal on و (box-left 527.54 vs 527.47) and on م…ت, but uses SHAPED advances for ا/ل (ا→ل gap 3.35 ≈ shaped 3.31, not nominal 8.10). Net: first glyph's ink +2.28 right (Word ink 534.36 vs edge 534.45, 0.09 short — Word does NOT exactly align ink to the edge; the +2.28 is the waw GPOS xoff −2.34 that HarfBuzz applies and Word's shaper does not). |
| header fragment `ةح` −1.04 (pp 9/12/13 y=144.5, col-1 cell, logical `حة`) | Genuine, same pattern, smaller. First glyph ح +1.04/+1.07 right in Word; last glyph ة identical (93.14 both, Δleft 0.00). hahmedial has xoff 0.00, so this is NOT the waw-xoff mechanism — the same shaped-prefix/nominal-suffix mix with a different boundary. |
| `المقدمة` (p9 y=171.5) | No effect: Δright +0.09, Δleft −0.03 (first glyph alef, RSB≈0). |

**No clean rule for the nominal-scope effect (M3).** The shaped/nominal boundary is
not established: والمبيعات is shaped for و/ا/ل and nominal from م; حة is shaped
for ح only; المقدمة shows nothing. Only the waw has a nonzero GPOS xoff (−2.34);
the ح has xoff 0.00. No implementable rule follows from two lines. **Banked as a
narrow nominal-scope lead for a future round (parent judgment) — NOT implemented.**

### 1.3 MAJOR FINDING — word-order reversal: run-level `w:rtl`

While measuring the residuals, 300-dpi pixel crops (`r75_p9_word_L/R.png` vs
`r75_p9_wc_L/R.png`) proved Word 2013 lays out multi-word lines in doc2's
front-matter index tables and certain headings/dividers in **LTR word order**
(first logical word leftmost); WC lays them out RTL. R74 noted "the joined visual
strings are reversals of each other" but treated it as a text-layer artifact — it
is NOT; it is a real pixel-level word-order difference. R74's "front matter matches
exactly" holds for breaks/widths only, NOT positions. Doc2 front-matter SSIM
ceiling (~0.85–0.88 on dense pp 9/12 vs 0.9951 on sparse p10) is largely this
reversal.

- **Mechanism: run-level `w:rtl` in rPr.** LTR-rendered paras' Arabic runs LACK
  `w:rtl` (tbl42/44/46 cell runs: `['rFonts','b','sz']` only; p15 list paras:
  `['rFonts','sz']`; p26 divider: `['rFonts','sz']`). RTL-rendered paras' runs HAVE
  `<w:rtl/>` (Heading3: `['rFonts','b','sz','szCs','rtl=None']`). Paragraph `w:bidi`
  is present (val=None=TRUE) on BOTH LTR and RTL paras — it does NOT determine
  direction; run-level `w:rtl` does. `keepNext` in direct pPr correlates but is NOT
  the trigger (Heading styles carry keepNext in the style, not direct pPr, and
  render RTL). No text boxes in doc2 (`txbxContent` count 0).
- **Census (Arabic paras):** doc2 in-table+has-rtl 175, in-table+no-rtl 49,
  body+has-rtl 322, body+no-rtl 34 → **83 paras lack `w:rtl`** (tbl42 all 21 rows,
  tbl44 rows, figures-index table, p15/p26 paras). **SM: 0** (305 body + 193 table
  all have it) → explains zero reversal in SM. **POM: 1** (body-idx 0 tbl0r0c1
  `بسم الله الرحمن الرحيم` — single line, order-moot; it is one of the 2 unmatched
  POM lines).
- **Tiling census** (`r75d_tile.py` v2; tile must consume ALL clusters; multiset
  word comparison, immune to lam-alef ligature split noise; ':'/diacritics/tatweel
  stripped): Word=LTR, WC=RTL on every multi-word line of tbl42 (p9), tbl44 (p12),
  figures-index table (p14, `شكل (1)…`), p15 headings, p26 divider/title lines.
  Single-word lines tile BOTH (orientation-ambiguous). Body paras RTL in both
  (p20, p30 body lines; p14 y=91 `فهرس الأشكال` RTL both).
- **Same text, different orientation on different pages** — orientation is a
  property of the paragraph/run, not the text: `الدراسات السابقة` LTR on p15
  (body-idx 56 list para) vs RTL on p20 (body-idx 105 Heading3); `المبحث الثاني:
  أهداف التسويق الإلكتروني` LTR on p26 (body-idx 159 divider para) vs RTL on p30
  (body-idx 171 right-aligned para).
- **Multiset census** (`r75c4`): SM 0 hits, POM 0, doc2 81 hits — pp 9 (15), 10 (1),
  12 (19), 13 (7) front matter = 42; pp 14 (6), 15 (8), 26 (6), 27 (2), 44 (5),
  45 (1), 61 (5), 62 (2), 94 (1), 95 (2), 96 (1) = 39 body-page hits
  (headings/captions/dividers).
- **The reversal fix (run-level `w:rtl` → paragraph/run direction in layout/bidi)
  is a SEPARATE mechanism needing its own decision table/round — Round 76
  candidate.** The engine's current bidi base-level rule ("follows first strong
  character", `crates/layout/src/para/bidi.rs`) vs Word's run-level `w:rtl` rule;
  fix shape to be determined in that round, not this one.

## 2. Geometry (measured, `r75a_docx.py`)

All three docs: Letter 612×792, margins 72 pt → text area [72, 540], width 468 pt.
Doc2 tbl42/44/46: tblStyle=TableGrid, tblLayout=fixed, tblW auto, jc=center,
**bidiVisual**; grid [411.0, 56.7], sum 467.7; table centered → [72.15, 539.85].
RTL table, so col-0 (411) is on the RIGHT [128.85, 539.85], col-1 (56.7) on the
LEFT [72.15, 128.85]. Cell margins 5.4 pt/side (TableNormal style) → col-0 text
area [134.25, 534.45], width 400.2; col-1 text area [77.55, 123.45], width 45.9.
Word ink_x1 on last lines is 534.36–534.54 ≈ col-0 right edge 534.45.

## 3. What did NOT change

- Engine stays r69 (commit 487568f). No engine files changed. No §29 test (no fix).
- No release build (VM up; none needed). No new renders. SM render md5
  `8a88b649…`, doc2 `9f25d350…`, POM `1b424195…` — unchanged (re-verified).
- SSIM unchanged by construction: 0.9822 @150 / 0.9829 @300, min 0.9632 (p91).
  Page counts 100/107/48. 0 regressions, 0 improvements.
- All six reference md5s unchanged (verified at end of round).
- The φ gate stays reverted. Solved-phase floor stays CLOSED (Round 71). No CEIL
  branch. No banked lead adopted except the first-glyph lead itself (this round's
  task), which is now REFUTED as a global change and banked narrow (M3).

## 4. Measurement notes / corrections (for future rounds)

- `r75e_firstglyph.py`'s uharfbuzz RSB prediction had a glyph-order bug: for RTL,
  HarfBuzz returns glyphs in visual order, so `glyph_infos[0]` is the LAST logical
  char (leftmost), not the first glyph — the first glyph is `glyph_infos[-1]`. The
  decisive SM test (`r75g_smtest.py`) does not depend on it: it measures the
  shortfall directly from the PDFs (wc_short = 540 − WC ink_x1). The uharfbuzz
  path is superseded; do not reuse `r75e`'s `pred` column without fixing it.
- `r75c_reversal.py` v1/v2 and `r75c2_order.py` are superseded (wrong reversal
  tests: v1 compared whole strings; v2 reversed the word list without per-word
  reversal; c2 used wrong per-cluster reversal logic). `r75d_tile.py` v2 (tiling
  census) is the correct tool. `r75c2` also produced 6 false-positive SM "REV"
  on pp 86–89 ('%' table cells) — do not reuse.
- PyMuPDF synthesizes space chars at wide inter-glyph gaps (Word nominal spacing
  fragments words); space-stripped comparison handles it. PyMuPDF decomposes
  ligature glyphs into constituent chars with interpolated origins — char-level
  origins inside a ligature are unreliable; line-level ink extents are ground truth.
- Nominal advances (SA @16 pt) cross-checked: و 6.91, ا 3.31, ل 8.10, م 5.41,
  ب 11.41, ي 10.21, ع 8.70, ت 11.41, ح 9.01, ة 4.52. WC's والمبيعات matches the
  nominal cumulative origins on all 9 glyphs (≤0.03 pt) — r69 re-confirmed.
- uharfbuzz shaping notes: only the waw has a nonzero GPOS xoff (−2.34) in
  والمبيعات; the lam-alef ligature forms in SA only when the lam is initial/isolated
  followed by alef (لا → `lamwithalefisolated`; سلام → `lamwithaleffinal`) — it
  does NOT occur in والمبيعات (logical order و-ا-ل-م… has alef-then-lam, not
  lam-then-alef) or in قال (qaf joins to lam). An earlier lam-alef theory for the
  والمبيعات gap pattern was wrong; the gap pattern is the shaped/nominal mix
  described in §1.2.
- `c_by_key` lookup in the tiling census uses exact rounded y, so a few WC lines
  at ±0.5 pt y show as "no-line" (e.g. p9 y=496.5, p12 y=253.0/280.0/307.0) —
  minor, not a verdict.

## 5. Root causes per SM page (unchanged from R74; SM render byte-identical)

- p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font residual (Word
  Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; digits match exactly) — NO layout
  fix exists.
- p87/p88/p89 (0.9735/0.9740/0.9756) — 6 dropped line-2s, CLOSED in R68; residual
  is center-cell placement at vmod ~0.09–0.12 + snap-boundary scatter.
- p12 (0.9723) — dec=+1 CEILs; blk35 unreachable, CLOSED in R68.
- p78 — blk191 inseparable R1 FP; blk192 k=1 step anomaly.
- p95 (0.9809) — blk278 + blk280 over-drops (phase-scale error −1 each) + δ
  scatter; NOT blk272 (engine DOES drop blk272, R69 correction).
- Open: 4 remaining body over-drop FPs (blk228 p85, blk257 p92, blk261 p92,
  blk283 p96) — inseparable as a set.

## 6. Probes

No Word PDFs exist for probe64both.docx or probe51ceil.docx (verified 2026-12-07;
only the .docx, engine -wc.pdf renders, predictions and decision matrix exist in
`~/workspace/r64-scratch/` and `~/workspace/r51-scratch/`). **Both still await
their Word runs.** No probe run in Word (needs a separate coordinator + the user's
fresh plain-words confirmation).

## 7. Next step

**Round 76 candidate: the run-level `w:rtl` reversal fix.** Decision table first:
score the direction rule (paragraph/run direction follows run-level `w:rtl`;
paragraph `w:bidi` does not determine it) on the error target — doc2 front-matter
lines + headings/captions/dividers (81 multiset hits) vs SM (0 paras lacking
`w:rtl` → must not move) and POM (1 para, the Basmala → must move toward Word).
If clean: prototype, verify the moved-line set matches the prediction exactly,
render SM+doc2+POM, SSIM 150+300 dpi, pixel-boundary analysis; the φ gate stays
reverted, solved-phase floor stays closed, ship rule (>0.002 regression ⇒ revert)
applies. The narrow nominal-scope first-glyph lead (M3: والمبيعات +2.28, حة +1.04)
stays banked for a parent judgment call — it has no clean rule and must not be
bolted onto the reversal round.
