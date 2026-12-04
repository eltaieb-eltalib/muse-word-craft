# Round 17 — alef/reh text-layer transposition FIXED; local shrink rule REFUTED (both hypotheses)

**Date:** 2026-12-04. **Engine:** r31 (release). **Baseline:** r27/r30 (SSIM mean 0.9691, 100 pp).

## What this round did

Two tasks. **Task 2 is FIXED** (the PDF text-layer alef/reh transposition). **Task 1 is
CLOSED as a negative result** (no local rule fixes p56/p28/p57; both candidate hypotheses
were measured and refuted, and the one code change tried was reverted because it breaks
the pinned shrink test). The layout engine is therefore **unchanged** from r27/r30 — only
the PDF writer changed. The text-layer fix is SSIM-neutral by construction (it reorders
glyph emission, it does not move any glyph).

---

## Task 2 — PDF text-layer alef/reh transposition: FIXED

### Symptom (round 15)
WordCraft's PDF writer transposed adjacent alef/reh in the embedded text: القرار →
القارر, مراحل → مارحل, وإذا → إوذا, إدراك → إدارك. Rendered glyphs were correct; only
the text layer was wrong, so text extraction/search in WordCraft's PDFs returned swapped
letters. Confirmed in the r27 thesis PDF: `pdftotext` returned **القارر 108 times,
القرار 0 times**.

### Reproduction (§29 test)
New regression test `rtl_nonjoining_alef_extracts_in_logical_order`
(`crates/pdf/src/tests.rs`): exports «القرار مراحل وإذا إدراك» with bidi and asserts all
four words extract intact via `viewer_words`. It **failed** before the fix (extracted
`["القارر", "مارحل", "وإذا", "إدارك"]`) and **passes** after it.

### Root cause (measured, not guessed)
A temporary debug print in `Exporter::glyphs` dumped the run for «القرار» (6 chars,
12 bytes). Input glyphs, in logical (reading) order, with origin x:

| logical | char | gid | x (pt) |
|---|---|---|---|
| 0 | ا | 167 | 537.5156 |
| 1 | ل | 389 | 535.03125 |
| 2 | ق | 386 | 531.8789 |
| 3 | ر | 177 | 526.0137 |
| 4 | ا | 167 | 526.459 |
| 5 | ر | 177 | 520.59375 |

The visual (left-to-right) order is the reverse of logical: [5, 4, 3, 2, 1, 0]. But
`visual_order` (`crates/pdf/src/glyphs.rs`) sorted the clusters by their leftmost origin
x, and the reh (logical 3, x 526.01) sorts **before** the alef (logical 4, x 526.46):
order `[5, 3, 4, 2, 1, 0]`. The shaper offsets the alef rightwards (its origin sits
0.45 pt right of the reh's) although the alef belongs to the reh's left, so the origin-x
sort inverts the pair. PDF extractors (poppler) read the run left-to-right and reverse
right-to-left words back into reading order themselves, so the inverted emission order
came back as «القارر».

The origin x is not a reliable sort key for overlapping Arabic glyphs: the reh's and
alef's advance boxes overlap, and the shaper's x-offset dominates the 0.45 pt origin
difference. The logical order is the ground truth for a single-direction run.

### Fix (`crates/pdf/src/glyphs.rs`, `visual_order`)
A run of only right-to-left text (has an RTL char, no ASCII alphanumeric) is now written
with its **clusters in the reverse of their logical order**, instead of sorted by x.
Clusters themselves stay together and keep their within-cluster order (a letter and its
marks, a lam-alef ligature) — the grouping and the within-cluster RTL sort are
unchanged. Mixed-direction runs still sort by x, as before.

The first attempt (reverse the flat glyph list) was **measured and rejected**: it broke
3 pdf tests — it split lam-alef ligatures and misplaced vowel marks
(`right_to_left_clusters_are_written_whole_left_to_right` expected `[5, 4, 2, 3, 0, 1]`,
got `[5, 4, 3, 2, 1, 0]`; `right_to_left_text_extracts_in_logical_order` read
«مَرْحَبًا» as «ًمْرَحًبا»). Reversing the *clusters* (not the flat glyphs) preserves
both and fixes the transposition.

### Validation
- `cargo test -p wordcraft-pdf --lib`: **105 passed, 0 failed** (was 104 tests; the new
  test passes; all pre-existing RTL tests pass, including the lam-alef/mark cases).
- `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-pdf --all-targets` clean.
- Thesis re-render (r31, below): `pdftotext` returns القرار / مراحل / وإذا correctly;
  SSIM unmoved (text-layer only).

---

## Task 1 — local shrink-avoidance rule for p56/p28/p57: REFUTED (no code change)

### Hypothesis (a): a local rule in the greedy scanner — REFUTED, measured
New script `fixes-round17/scripts/shrink_populations.py` (reuses round 15's partition
extractor; Word bbox `fixes-round14/word-bbox.xml`, WC bbox `fixes-round15/wordcraft-bbox.xml`
= current engine r27). Aligned Word vs greedy partitions by word index at every decision
point (both partitions start a line at the same word):

- **KEPT 342 lines** (121 shrink lines, r range −1.444..−0.001, overrun up to 36.0 pt).
- **EARLY 2 lines only** — para 236 L8 (r=−0.762, overrun 11.6 pt, Word 12 vs greedy
  13 words) and para 275 L6 (r=−0.676, overrun 11.2 pt, Word 13 vs greedy 14).
- **OVER 0 lines** (Word never packs more than greedy).

The early r values (−0.762, −0.676) sit well **inside** the kept range (−1.444..−0.001) —
no threshold on shrink ratio separates them. Caveat: after the first divergence in a
paragraph the two partitions never re-sync (Word never packs more), so lines after a
divergence are skipped; the kept sample is lines up to the first divergence plus
divergence-free paragraphs. All six checked paragraphs are 16 pt (sz=32), jc=both, so the
extreme kept lines are genuine body lines. Space width verified from the font with
fontTools: Simplified Arabic U+0020 advance 650/2048 = **5.078 pt at 16 pt** (Carlito
space 3.617 pt). Rendered gaps measured directly from bbox x-positions (visual L-to-R
order): kept p810 L0 gap mean 3.25 pt (36.1% shrink), p806 L2 gap 3.36 pt (33.8%) —
Word AND WC render identical gaps; early p275 L6 gap 4.22 pt (16.9%), p236 L8 gap
4.11 pt (19.1%). **Word keeps lines shrunk to 3.25 pt gaps but breaks early from lines
at 4.11–4.22 pt gaps — shrink magnitude does NOT drive the break.**

### Hypothesis (b): a fit-test difference of a fraction of a point — REFUTED as a room change
New script `fixes-round17/scripts/margin_analysis.py`: margins under the code's room
formula (A: word = space + last word) and the alternative (B: word = last word alone).
Early lines have the smallest positive marginA (+0.02 para 236, +0.11 para 275) vs kept
smallest positive +0.48 — but **11 kept lines have negative marginA (min −25.80)** and 24
have negative marginB, impossible for lines the engine actually packed: the PDF-derived
overrun is inflated by ~0.4 pt/word of bbox bearing overhang, swamping a ~0.16–2 pt
margin effect. PDF data cannot resolve hypothesis (b); it needs the engine's exact
numbers or an empirical A/B test.

The (B) mechanism was identified from the code and **tried, measured, and reverted**:
`crates/layout/src/para/lines.rs` `note_break` set `word_from` to the start of the
preceding space (`self.x - c.adv`), so the room cap `space_room` (`justify.rs`, factor
0.355) applied to space+word. The (B) change (set `word_from = self.x`, the word alone)
was implemented and run against the layout suite: it **breaks the pinned shrink test**
`justified_spaces_shrink_a_quarter_at_most_and_by_the_word` (`'nn': overrun 5.41 of
5.51 allowed` — expected 13 words, got 12). That test is a direct measurement of Word
for Mac (compat 15): "a word with the space before it may overrun the line by at most
0.355 of its own width" — i.e. 0.355 of **space+word**, which is exactly the code's (A)
formula. The (B) change was therefore **reverted** (the code is byte-identical to
round 16; only a comment recording the trial remains). The layout suite is back to its
baseline: **919 passed, 3 pre-existing failures** (hyphenation/proofing, missing
craft-i18n language data).

### Conclusion for Task 1
No local rule fixes p56/p28/p57. Hypothesis (a) has no separating threshold; hypothesis
(b) as a room-formula change contradicts a Word-measured test. The two early lines
(para 275 «وتأتي», para 236 «معها،») remain unexplained by any local rule measurable
from PDF data. The remaining candidates need engine instrumentation, not PDF data: a
kern-affected word-width difference (Arabic GPOS kerning is ~2 pt on some words), or a
sub-point fit-test difference in the engine's exact numbers. The DP (global) fixes
them but regresses elsewhere (rounds 13/16) — the problem is still open, and the next
step is a targeted experiment (see "Next step"), not another DP round.

---

## Document measurement — r31 (Task 2 fix only) vs Word

Render: `wordcraft-cli convert thesis-final-v3.docx fixes-round17/sm-thesis-wordcraft-r31.pdf`.
Method: Phase 11 (`pdftoppm -png -gray -r 150`, `pdftotext -layout` / `-bbox`,
`align_seq.py` + `compute_metrics.py`; `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages`).

| | r27/r30 (baseline) | r31 (this round) |
|---|---|---|
| Pages | 100 | **100** |
| SSIM mean / median / min | 0.9691 / 0.9708 / 0.8432 | **0.9691 / 0.9708 / 0.8432 — identical** |
| pixdiff mean / median | 2.387 / 2.263 | **2.387 / 2.263 — identical** |
| bbox median \|dx\| / \|dy\| | 0.13 / 0.09 pt | **0.13 / 0.09 pt — identical** |
| Pages with \|ΔSSIM\| > 0.0005 | — | **0 of 100** |
| Pages regressed | — | **0** |
| Worst 5 | 56 (0.8432), 28 (0.9212), 57 (0.9230), 1 (0.9241), 70 (0.9369) | **identical** |
| Alignment | 1:1 on all 100 pages | **1:1 on all 100 pages** |

The fix is **SSIM-neutral**: not one page moved (max |ΔSSIM| ≤ 0.0005 on all 100 pages),
as expected — the change reorders glyph emission, it does not move any glyph. p56/p28/p57
are unchanged (Task 1 produced no code change).

Text-layer check on the re-rendered thesis PDF (`pdftotext`):

| word | r27 (before) | r31 (after) |
|---|---|---|
| القرار | 0 | **110** |
| القارر (transposed) | 110 | **0** |
| مراحل | — | **25** |
| مارحل (transposed) | — | **0** |

All 110 occurrences of القرار now extract correctly; zero transposed forms remain.
(The round-15 report's "108" was a rounded count; the measured count is 110 in both
renders.)

---

## Checks

- Reference md5s unchanged: docx `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
  `bc2d013b38c5b3504a7010d0cf948103`.
- Fonts verified present BEFORE the render (Simplified Arabic + Carlito); Win7 VM NOT
  booted in this round (host-side only).
- `cargo test -p wordcraft-pdf --lib`: 105 passed, 0 failed.
- `cargo test -p wordcraft-layout --lib`: 919 passed, 3 pre-existing failures.
- `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-pdf --all-targets` clean.

## Files changed

- `crates/pdf/src/glyphs.rs` — `visual_order`: pure-RTL runs write clusters in reverse
  logical order (the fix).
- `crates/pdf/src/tests.rs` — new §29 regression test
  `rtl_nonjoining_alef_extracts_in_logical_order`.
- `crates/layout/src/para/lines.rs` — comment only (the (B) trial, reverted; code
  identical to round 16).
- `fixes-round17.md` (this report), `fixes-round17/scripts/` (shrink_populations.py,
  margin_analysis.py, align_seq.py, compute_metrics.py, diff_pages.py, pdf_lines.py),
  `fixes-round17/sm-thesis-wordcraft-r31.pdf`, `metrics.json/csv`, `alignment.json`.

## What remains

- p56 (0.8432) is still the ONLY page below 0.90; p28 (0.9212), p57 (0.9230) share its
  cause (total-fit break divergence). No local rule fixes them — see Task 1 conclusion.
- The save round-trip (Phase 15) is still unproven.

## Next step

Round 18: instrument the greedy breaker to log, for para 275 L6 and para 236 L8, the
engine's exact fit-test numbers (x, advance, auto_space_after, word_from, space_w,
shrink, right_edge) at the decision point, and compare them against the same numbers
for a kept line with a similar overrun. That distinguishes a kern-affected word width
from a sub-point fit-test difference — the two remaining candidates for hypothesis (b).
Do NOT re-implement a total-fit DP breaker.
