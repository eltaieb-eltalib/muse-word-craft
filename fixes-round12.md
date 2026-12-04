# Fixes round 12 — p56: Word's shrink measured, kashida found and fixed, breaker cost calibrated — DONE

Date: 2026-12-04. Render: `fixes-round12/sm-thesis-wordcraft-r23.pdf` (100 pp, 843,232 B, Letter).
WordCraft renders the SM thesis at **100 pp — exactly Word's 100 pp**.
**SSIM mean 0.9657** (r23 release; r22: 0.9492), **median 0.9682** (r22: 0.9450),
**min 0.8432** (p56; r22: 0.8398). **99 of 100 pages ≥ 0.90 SSIM** (unchanged
count — p56 is still the only page below 0.90, and the only page below 0.9166).
**ZERO regressions: not one page went down** (0 pages < 0.000, 0 pages < −0.002).
Median |dx| 0.21 → 0.13 pt, |dy| 0.09 → 0.09 pt. Alignment 1:1 on all 100 pages.

## Task 1 — Word's actual shrink behaviour, measured (no probe docx needed)

Measured from the existing Word 2013 reference PDF (fragment-safe: pdftotext
fragments Arabic words, so fragments are merged into words when their gap is
< 1.0 pt — intra-word gaps ≤ 0.4 pt, inter-word gaps ≥ 4.0 pt, verified from
the p56 gap histogram). Script: `fixes-round12/scripts/measure_shrink.py`.

- **748 justified body lines; 218/748 (29%) shrunk** (round 10 found 219/671 ≈ 33%).
- **Overrun max 19.1 pt, median 6.2 pt; rendered gap min 3.86 pt, median 4.61 pt.**
- **spaces_ratio (overrun / natural spaces) max 0.241, median 0.091 — the 0.25
  spaces cap is confirmed.** word_ratio max 1.003 for tiny last words,
  ~0.41 for real words (p43: 0.410, p61: 0.378, p12: 0.342).
- Top overruns: p12 y=528.7: 19.1 pt (gap 3.88); p43 y=420.4: 18.5 pt;
  p61 y=151.5: 16.3 pt.
- First run was garbage (113 lines, median overrun 25.4 pt) because the height
  filter was wrong: pdftotext bbox height is the font's ascent+descent
  (Simplified Arabic 16 pt → 26.5 pt), not ink — fixed the filter to 24–28 pt.

### Round 10's 23.2 pt figure: REFUTED

p13 y=298.3 recomputed fragment-safe: **n=14 words, natural 483.4 pt,
overrun 15.4 pt (NOT 23.2), gap 3.89, last word 53.5 pt, word_ratio 0.263,
spaces_ratio 0.234.** Round 10's 23.2 pt (and "overruns to 33.4 pt") were
inflated by counting each pdftotext fragment as a word (overcounting spaces).
**Round 11's 16.53 pt (WordCraft's internal shrink log) and Word's 19.1 pt
max are now in the same ballpark — the apparent contradiction is resolved:**
round 11 measured WordCraft's own fitted lines, round 10 measured Word's
rendered lines with a buggy counter. Correct figures: Word's max overrun
**19.1 pt**; WordCraft's max fitted overrun **16.53 pt**.

### Para 275 break comparison (p56)

w:p 275 is 2110 chars / 347 words, «وتأتي» at char 599. **Word breaks:
p56 L2 (y=151.5) ends «…لمنتج معين.» (13 words, overrun −29.0, gap 7.49)
and L3 starts «وتأتي بعدها…». WC r22/r23: p56 L2 ends «…معين. وتأتي»
(14 words, overrun +11.2, gap 4.22).** Word's line without «وتأتي» would fit
it with only +2.78 pt overrun (shrink 4%) — yet Word breaks before it.
**This confirms total-fit (paragraph-level), not a per-line cap.**
Word's para-275 lines are mostly STRETCHED (overruns −29.0 to −0.1, gaps
5.4–8.3); WC's are near-natural or SHRUNK (overruns +11.2 to −9.6, gaps
4.0–5.3). Scripts: `para275_layout.py`, `p56_stats.py` (bbox text is
garbled/reversed for Word — match lines by layout text + y, never by bbox text).

## Task 1b — KASHIDA DISCOVERY (the second p56 cause): FIXED

Word-by-word bbox comparison of identical lines shows **WC's words are
systematically wider than Word's on loose lines**: p55 y=151.5 (same 10 words)
Word sum 388.4 pt vs WC 421.5 pt (**+33.1 pt**, +2.4 to +6.6 pt/word);
p55 y=489.9 (same 14 words) +6.3 pt. **The widening ≈ the line's slack
(33 pt slack → 33 pt widening; 13 pt slack → 6.3 pt) — i.e. justification,
not shaping.** Root cause in code: `justify_line` (`crates/layout/src/para/lines.rs:848`)
gives slack to kashida first (each eligible boundary capped at
`MAX_KASHIDA_PER_EM × size` = 16 pt, `kashida.rs`), rendered as a stretched
tatweel glyph (`display/lines.rs` `draw_kashida`, `Draw::Glyphs` with
`x_scale`); **Word stretches the SPACES instead.** Round 2 already proved
Word does NOT use kashida in this thesis (2 tatweels total, both source text;
gaps Word 5.37 vs WC-with-kashida 4.88, WC-without 5.42). **So p56 has TWO
causes: (A) the break divergence («وتأتي») and (B) kashida on loose lines —
fixing (A) alone leaves words too wide; fixing (B) alone leaves the lines
holding different words.** This round fixes (B).

### The fix (`crates/layout/src/para/lines.rs`, `justify_line`)

- `kashida_caps` is now always empty (`Vec::new()`) with a comment citing
  rounds 2 and 12; the distribution code was simplified to give all slack
  to the spaces (dead kashida-width machinery removed); the fn docstring
  rewritten.
- **`kashida.rs` module kept intact** (eligibility logic + unit tests) for
  future use; its module doc corrected (it wrongly claimed Word elongates
  tatweels); the now-unused `MAX_KASHIDA_PER_EM` constant removed (clippy
  `dead_code` — fixed by removal, not by `allow`, per AGENTS.md §13; the
  former 1 em cap is recorded in the module doc). `kashida_after` is still
  computed in `paragraph.rs:797` and the field remains (pub, no dead-code
  warning). `draw_kashida` in `display/lines.rs` remains (called for lines
  that carry kashida — now always empty — kept for future use).

### Regression test (§29)

`justified_arabic_lines_stretch_spaces_not_words` in
`crates/layout/src/tests.rs`: Simplified Arabic 16 pt, RTL, justified vs
left-aligned render of the same Arabic paragraph in a narrowed column
(`indent_right = 200.0`); asserts (1) first lines hold the same words in
both renders, (2) `line.kashida` is empty on every justified line,
(3) the first word («المستهلك») keeps its natural width (justified vs left,
< 0.5 pt), (4) the justified first line is actually stretched (its
`x_spans` width exceeds the left-aligned line's by > 1 pt, so the test is
not vacuous). Skips if Simplified Arabic is absent (same pattern as the
round-5/round-8 tests). **Verified: passes WITH the fix, FAILS without it
(`git stash` on `lines.rs` only).** One debugging note: `x_of` on a line-end
offset returns the line's `end_x()` (0 in local coords) when the offset is
past the last cluster — the stretch assertion uses `x_spans` instead.

### Measurement (r23 vs r22)

- **SSIM mean 0.9492 → 0.9657 (+0.0165), median 0.9450 → 0.9682.**
- **Top improvements:** p49 0.9238 → 0.9751 (+0.0513), p58 0.9293 → 0.9746
  (+0.0453), p54 0.9279 → 0.9723 (+0.0444), p36 0.9242 → 0.9676 (+0.0434),
  p46 0.9298 → 0.9720 (+0.0422), p62 0.9365 → 0.9777 (+0.0412),
  p33 +0.0376, p69 +0.0367, p31 +0.0353, p37 +0.0349, p92 0.9417 → 0.9743
  (+0.0326), p27 +0.0314. (Loose justified lines everywhere now match
  Word's space-stretching.)
- **p56: 0.8398 → 0.8432 (+0.0034) only** — the break divergence (cause A)
  is still there: WC p56 L3 still ends «…وتأتي», Word L3 ends «معين.»
  and L4 starts «وتأتي بعدها». The +0.0034 is the word-width part only.
- **Worst pages now:** 56 (0.8432), 91 (0.9166), 7 (0.9172), 28 (0.9212),
  57 (0.9230). p28 improved 0.9049 → 0.9212, p57 0.9096 → 0.9230.

## Task 2 — Breaker cost calibration (p56-only; the DP was NOT re-implemented)

A per-line shrink cap is **definitively ruled out**: p13's accepted shrink
ratio is 0.936 (15.4 pt overrun), HIGHER than WC's worst p56 shrink (0.823)
— no cap can fix p56 without breaking p13. Only a total-fit cost can.

Calibrated on p56's 15 para-275 lines (attribution solid there: both have
exactly 15 lines, 211 vs 210 words). Per-line signed ratio r: stretch
r = −overrun/((n−1)×5.078); shrink r = −overrun/(0.25×(n−1)×5.078).
Script: `fixes-round12/scripts/cost_calibration.py` (the full-paragraph
version in the same script fails on WC: bbox/layout word-count noise of a
few words breaks the 347-word attribution — the p56-only numbers below are
the reliable ones).

- **(a) sum 100|r|³ (round-11 DP cost): Word 58.3 vs WC 121.5 — Word WINS,
  even at shrink weight 1.** (Sweep: Word wins at every shrink weight
  1–100.) Critical line: Word stretch r=+0.476, cost 10.8; WC shrink
  r=−0.679, cost 31.3.
- **(c) minimax max|r|: Word 0.634 vs WC 0.823 — Word wins.**
- WC has FIVE shrunk lines on p56 (ratios −0.676, −0.192, −0.823, −0.169,
  −0.436); Word has TWO (−0.088, −0.340), both small.

**Why this matters:** round 11's DP was measured WITH kashida distorting
word widths, and it kept WC's breaks (37 regressions). Now that kashida is
gone, the plain 100|r|³ cost already prefers Word's partition on p56 —
**the kashida fix may have unblocked the DP.** But the p56-only result is
not a whole-paragraph proof, and the DP code was fully reverted (no remnants
in the tree or stash — it must be rewritten from the round-11 design).
**Re-implementing the DP and measuring the full document is Round 13's work;
it was not attempted here** — a hasty re-implementation at the end of this
round would risk the clean kashida win, and the calibration needed to be
done first (it now is).

## Checks

- `cargo fmt --all --check`: clean. `cargo clippy -p wordcraft-layout
  --all-targets -- -D warnings`: clean (one dead-code fix, see above).
- Full layout suite: **916 passed, 3 failed** — the same 3 pre-existing
  hyphenation/proofing failures (missing craft-i18n data), unchanged from
  round 11; the new test passes (916 = 915 + 1).
- **Fonts were wiped again by a host replacement mid-round** (`fc-list`
  showed neither Simplified Arabic nor Carlito) — reinstalled from
  `~/workspace/fonts/` + `fc-cache`, both verified present, BEFORE the r23
  render. (Without this the render would have been 109 pp.)
- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p
  wordcraft-cli --release` (14m 58s). Render: `wordcraft-cli convert
  thesis-final-v3.docx fixes-round12/sm-thesis-wordcraft-r23.pdf`.
- Reference md5s unchanged: docx `99c2d9b97ebc6b7bc10b082fdbb3badb`,
  Word PDF `bc2d013b38c5b3504a7010d0cf948103`.
- Measurement: Phase 11 method (`pdftoppm -png -gray -r 150`,
  `pdftotext -layout` / `-bbox`, `align_seq.py` + `compute_metrics.py`
  copied from round 11; skimage needs
  `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages`).

## Files changed (git diff)

- `crates/layout/src/para/lines.rs` — kashida fix in `justify_line`
  (slack to spaces only) + docstring.
- `crates/layout/src/para/kashida.rs` — module doc corrected, dead
  `MAX_KASHIDA_PER_EM` removed.
- `crates/layout/src/tests.rs` — new test
  `justified_arabic_lines_stretch_spaces_not_words` (fails without the fix,
  passes with it).
- `fixes-round12/` — this report, scripts (`measure_shrink.py`,
  `para275_layout.py`, `p56_stats.py`, `cost_calibration.py`,
  `compute_metrics.py`, `align_seq.py`), `sm-thesis-wordcraft-r23.pdf`
  (100 pp), `metrics.json` / `alignment.json` / `metrics.csv`,
  `word/` + `wordcraft/` renders, `word-layout.txt`,
  `wordcraft-layout.txt`, `word-bbox.xml`, `wordcraft-bbox.xml`.
  (`para275.py` is broken — Word's bbox text is garbled; do not reuse as-is.)

## What remains / next step (Round 13)

1. **p56 (0.8432) is still the ONLY page below 0.90** — cause A (the
   «وتأتي» break) remains. Next: re-implement round 11's DP total-fit
   breaker (design in `fixes-round11.md`: `BreakSnap`, `total_fit_breaks`,
   cost 100|r|³, last line free) now that kashida is fixed, measure the
   full document, and check whether it fixes p56 WITHOUT the 37
   regressions round 11 saw. The p56-only calibration (Word wins on both
   sum-cost and minimax) is the evidence it might work this time.
2. If the DP still regresses other paragraphs, the fallback is a
   conservative local repair scoped to paragraphs where greedy's max |r|
   exceeds Word's measured max (0.634) — still unproven.
3. Phase 15 (save round-trip) remains unproven.
