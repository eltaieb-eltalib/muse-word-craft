# Fixes round 27: the trailing space hangs on left-to-right-base lines — p22/p23 FIXED

**Round 27 (2026-12-05). Engine r47. One engine fix, validated. p22
0.9636 → 0.9763 (+0.0127), p23 0.9677 → 0.9798 (+0.0121). 2 pages improved
>0.002, 0 regressed >0.002. Mean SSIM 0.9787 → 0.9789, median 0.9757 →
0.9759, min 0.9580 (p91, unchanged); ALL 100 pages ≥0.95 SSIM (90 ≥0.97,
was 88). Page count stays 100 pp.**

Reference (unchanged): docx `~/workspace/sm-purchase-analysis/thesis-final-v3.docx`
(282,659 B, md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`); Word 2013 PDF
`thesis-final-v3-gridfix.pdf` (100 pp, md5 `bc2d013b38c5b3504a7010d0cf948103`).
Renders: `fixes-round27/sm-thesis-wordcraft-r45.pdf` (100 pp, unscoped fix —
regressed, not shipped), `sm-thesis-wordcraft-r46.pdf` (100 pp, justified-only
scope — regressed 6 pages, not shipped), `sm-thesis-wordcraft-r47.pdf`
(100 pp, md5 `dbcac619b4302aad1254d90edb9a64dc`, shipped); metrics
`fixes-round27/metrics.json` / `metrics.csv` (script
`fixes-round27/scripts/compute_metrics.py`, copied from round 26; Word renders
in `fixes-round27/word/`; alignment identity 1:1 — both 100 pp).
Intermediate metrics preserved: `metrics-r45.json`, `metrics-r46.json`.

Baseline for this round is r44 (Round 26, commit `da243a2`): mean 0.9787,
median 0.9757, min 0.9580, 88 pages ≥0.97.

## p22/p23 — the trailing space hangs (root cause, PROVEN)

The English footnotes (ids 5, 6, 7, 8) sat ~2.3 pt left of Word's. Measured
exactly (`pdftotext -bbox`, r44): Word marker "1" x=75.5–78.8, "Impact"
x=81.0–109.1; WordCraft marker x=73.2–76.5, "Impact" x=78.7–106.8. Only line 1
(the line containing the marker) is shifted; lines 2+ match, and line 2 starts
at x=129.5 in both. The footnote paragraph carries no indent and the Footnote
Text style carries none, so the shift is not an indent — it is a line-width
difference: Word's line width is the ink width only (464.5 pt), WordCraft's
counted the trailing space too (466.9 pt).

Root cause: in `reorder_line` (`crates/layout/src/para/bidi.rs`) the line's
width `total` summed every cluster including the trailing space. For a
left-to-right-base line in a right-to-left paragraph the trailing space sits
last in visual order, so counting it pushed the whole line a space too far
left. Arithmetic: 540.1 − (464.5 + 2.4) = 73.2 ✓ (WordCraft's marker), versus
Word's 75.5. The space is 2.26 pt at 10 pt Carlito. The footnote paragraph has
no `w:jc`, so alignment is start = right (RTL layout); the line is right
aligned and its trailing space hangs past the margin in Word.

## The fix, and the two regressions that narrowed it

**First version (r45) — unscoped, REGRESSED 40 pages, not shipped.**
`total` excluded the trailing space (last in visual order) on every line.
p22 0.9636 → 0.9765 (+0.0129) and p23 0.9677 → 0.9799 (+0.0122) — the fix
works where intended — but 40 pages regressed >0.002 (mean 0.9787 → 0.9759,
≥0.97: 88 → 64). Mechanism, proven with `r44r45.py` + `shiftline.py`
(`~/workspace/r27-scratch/`): on each affected page one justified line shifted
+4.39 to +5.08 pt right (exactly one space), dy 0.00. Example p27 y=331: r44
13 words x 72.0–534.9, gaps 5.35; r45 the same 13 words x 77.1–540.0. Cause:
`align()` (`lines.rs`) computes `content_end` excluding trailing spaces and
`justify_line` stretches the spaces to fill the slack, so a justified line's
ink already ends at the margin — its `total` must include the trailing space
to reproduce that stretched width. The fix is correct only for lines that were
not stretched by justification. (Same class of error as Round 26's r43:
conflating two different widths.)

**Second version (r46) — justified-only scope, REGRESSED 6 pages, not shipped.**
A `justified` flag was threaded from `align()` (where `justify` /
`stretch_end` is computed) through `para::Line` to `reorder_line`: the
exclusion applies only when the line was not stretched. The 40 justified-line
regressions returned to their r44 values exactly, but 6 pages still regressed
>0.002 vs r44: p1 −0.0123, p13 −0.0024, p15 −0.0022, p16 −0.0027, p17 −0.0021,
p18 −0.0047. Measured (`r27-scratch` bbox comparison r44 vs r46): one line per
page shifted right — p1 y=465.5 by +18.0 pt (the centred cover line "بحث
تكميلي مقدم كجزء من متطلبات الحصول على درجة"), and the section headings
"مشكلة البحث 1-2", "أهمية البحث 1-3", "فروض البحث 1-5", "منهجية البحث 1-6",
"حدود الدراسة 1-7", "هيكل البحث 1-8" by +5.08 or +10.16 pt (one or two spaces
at 16 pt Simplified Arabic). These are centred/right-aligned, non-justified,
**right-to-left-base** lines — and Word includes the trailing space in their
line width. The exclusion is correct only for **left-to-right-base** lines:
the English footnotes are the only ones in the thesis where Word hangs the
trailing space.

**Shipped version (r47) — exclusion gated on base level as well as justification.**
`reorder_line` excludes the trailing space only when `!line.justified &&
base_level == 0` (the paragraph's bidi base level, `pl.bidi_rtl` from Round
26). A justified line keeps its trailing space (it fills the column including
it); a right-to-left-base line keeps its trailing space (Word includes it
there); only an unstretched left-to-right-base line hangs it. Two §29 tests
pin the rule: `a_wrapped_left_to_right_line_in_a_right_to_left_paragraph_ends_at_the_margin`
(the footnote case, fails without the fix) and
`a_justified_right_to_left_line_keeps_its_trailing_space` (the justified case,
guards the scope).

Verified position, r47 (`pdftotext -bbox`): p22 footnote marker "1" x=75.4
(Word 75.5), "Impact" x=81.0 (Word 81.0) — exact.

## p91 (0.9580, worst page) — no fixable element, no fix guessed

Measured with finer tools this round (`~/workspace/r27-scratch/dxdy27.py`,
`paren91.py`, `worddiff.py`, `bands49.py`): per-word dx/dy over 149 matched
words, medDx −0.155 / medDy +0.149; dx-vs-x slope −0.00032/pt, dy-vs-y slope
+0.00004/pt — the offset is a **constant**, not scaling and not accumulating.
All 100 pages show medDx −0.24…+0.10 with no trend; p91 is the largest
magnitude but NOT an outlier. The p91 bottom-band dy +2.01 reported earlier is
a matching artifact (Word's text layer garbles digits: '2.377' vs '0.177'),
not a real offset. Per-word pixel diff: p91 median 8.2%, 170 words >8% —
but the worst are thin glyphs (diacritic 21.3%, "(" 17–20% in table rows,
Word's garbled "SnaA" 18.2%), i.e. thin-glyph amplification of the global
~0.15 pt offset, not a separate bug. Table rows are the hot spots (y=406.9
11.80%, y=573.3 6.93%), body lines 1.5–5.9%. No engine rule identified — no fix
guessed at the noise floor. p91 unchanged 0.9580 in r45, r46 and r47.

## p49 (0.9671) / p67 (0.9678) — noise floor, no fixable element

Pixel-diff bands (r44 PNGs, 150 dpi): p49 total 1.89%, worst band 2 (y 158–238,
body text, no element) 4.66%; p67 total 1.81%, worst band 2 4.90%. Per-line
diff: no spike (p49 max 2.41%, p67 max 2.79%). Per-word diff: p49 median 4.8%,
50 words >8% (worst 12.2%); p67 median 3.5%, 49 >8% (worst 12.9%). Controls:
p50 median 3.1%, 40 >8%; p30 median 3.9%, 56 >8%; p64 median 3.7%, 48 >8%.
p49/p67 distributions are indistinguishable from good pages — they are the
low end of the noise floor, not a fixable element. Body dx ≈ −0.11/−0.12,
dy +0.05/+0.07 across all bands, not outliers. Both unchanged in r47
(0.9671 / 0.9678).

## p23 (0.9677 → 0.9798) — fixed by the same trailing-space rule

p23's worst band was 8 (y 634–713, English footnotes) at 10.14% pixel diff;
the footnote fix moved it +0.0121. Its remaining gap after the fix is the same
~0.15 pt constant offset as p91 (medDx −0.000 / medDy +0.041, meanDx −0.316
before the fix from the footnote shift).

## Results (r47 vs r44, 100 pp, identity alignment)

| page | r44 | r47 | Δ |
|------|-----|-----|---|
| p22 | 0.9636 | 0.9763 | **+0.0127** |
| p23 | 0.9677 | 0.9798 | **+0.0121** |
| p91 | 0.9580 | 0.9580 | +0.0000 |
| p49 | 0.9671 | 0.9671 | +0.0000 |
| p67 | 0.9678 | 0.9678 | +0.0000 |
| p1 | 0.9849 | 0.9849 | +0.0000 |
| p13 | 0.9759 | 0.9759 | +0.0000 |
| p50 | 0.9747 | 0.9747 | +0.0000 |

Mean 0.9787 → **0.9789** (+0.0002), median 0.9757 → 0.9759, min 0.9580
(p91, unchanged), pages ≥0.95: 100, ≥0.97: 88 → **90**. Pixdiff mean 1.714 →
1.699. Bbox median |dx| 0.13 pt, median |dy| 0.07 pt (unchanged). **Improved
>0.002: 2 pages (22, 23). Regressed >0.002: 0.** p22/p23 keep the r45 gains
(r45: 0.9765/0.9799; r47: 0.9763/0.9798, −0.0002/−0.0001, within noise) and
every r45/r46 regression returns to its r44 value exactly.

## Engine changes

- `crates/layout/src/para/model.rs`: `Line.justified: bool` — whether
  justification stretched (or shrank) this line's spaces to fill the column.
- `crates/layout/src/para/lines.rs`: `align()` now returns
  `(Vec<(usize, f32)>, bool)` — kashida elongations plus the `justified` flag
  (`display.is_none() && align == Align::Justify && stretch_end`; a
  distributed line is not a justified line for this purpose — its last
  character reaches the margin and the trailing space hangs); `close_line`
  stores it on the `Line`; `empty_last_line` sets `justified: false`.
- `crates/layout/src/para/bidi.rs`: `reorder_line` computes `total` excluding
  the trailing space (last in visual order) only when `!line.justified &&
  base_level == 0`; otherwise it sums all clusters. Comment records the
  Round 27 evidence (r45/r46 regressions included).
- `crates/layout/src/tests.rs`: two §29 tests (see above). The first version's
  logical-index rule regressed `bidi_display_draws_every_glyph_inside_the_line`
  (it shifted RTL-base lines right by a space — their trailing space is first
  in visual order and must stay inside the sum); the visual-order rule fixed
  that, and that test now passes.

## Checks

- Layout suite: **929 passed / 3 failed** (the 3 pre-existing hyphenation
  failures: `auto_hyphenation_breaks_long_words`,
  `fragmented_hidden_text_lays_out_like_the_visible_text`,
  `hyphenation_and_proofing_follow_each_runs_language` — identical on the
  clean tree). The new justified-line test brings the pass count from 928 to
  929.
- Doc suite: **357 passed, 0 failed**. `cargo fmt --all --check` clean,
  `cargo clippy -p wordcraft-layout --all-targets -- -D warnings` clean,
  `cargo xtask layers` OK (19 crates, no violations).
- Release build 14m 45s; binary 78,780,536 B, 2026-12-05 09:37 UTC.
- Reference md5s re-verified unchanged after the r47 render. Fonts verified
  present before the render (Simplified Arabic Regular + Bold, Carlito,
  Times New Roman).
- AGENTS.md (craft rules) read in full this round. No proprietary font files
  in the repo; no scratch files committed.

## What remains

- p91 (0.9580): constant ~0.15 pt offset (dx −0.155 / dy +0.149),
  non-accumulating, non-scaling, document-wide — p91 is the largest but not an
  outlier; no engine rule identified, no fix guessed at the noise floor.
- p49 (0.9671), p67 (0.9678): no page-specific element — noise floor.
- p23's remaining gap after the footnote fix (same ~0.15 pt offset).
- The save round-trip (Phase 15) is still unproven.
- The 2026-12-04 daily Command Center log-confirmation is still outstanding,
  held per the no-report-between-rounds order.
