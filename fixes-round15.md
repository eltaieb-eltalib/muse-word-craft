# Round 15 — Break-objective research (p56/p28/p57) + duplicate top border fixed

## Verdict

**Two results, one measured and one identified-but-not-implemented.**

1. **Duplicate top border — FOUND and FIXED.** The "second, unshifted top
   border line" from round 14 is not a border at all: it is the **top edge
   of the grey header shading fill**, which started on the row's edge while
   Word starts its shading below the top border rect. The fix insets the
   fill's top by the visible top border's width. Verified in the r27 PDF
   stream (the unshifted line is gone) and by a §29 regression test (fails
   without the fix, passes with it). **SSIM-neutral at 150 dpi: r27 mean
   0.9691, identical to r26 (max |Δ| = 0.0 per page), 0 improved,
   0 regressed, 100 pp, 1:1 alignment.** The fix is correct at the
   sub-pixel level (fill top moved 0.48 pt to match Word's 105.51) but
   below the SSIM measurement resolution — reported honestly as neutral,
   not as an improvement.
2. **Word's break objective — IDENTIFIED from the thesis data, not yet
   implemented.** The objective is **lexicographic: (1) minimise the
   paragraph's line count, then (2) minimise sum 100|r|³ over full lines
   with the last line free.** It predicts Word's choices on every measured
   case (para 275, para 236, the shrink test, and a 90-paragraph census).
   **No breaker was implemented in this round** (the task forbids
   re-implementing a total-fit breaker without synthetic-paragraph
   validation, and the synthetic route was blocked by host memory — see
   "What remains"). The engine change in this round is the shading fix
   only; the breaker is untouched (greedy, as in round 14).

## What was done

### Task 2 — duplicate top border (fixed)

Root cause (traced in the PDF streams, not guessed): round 14 shifted the
horizontal table rules down by half the rule width so the ink spans
`[edge, edge+width]` like Word's filled rects — but the **cell shading
fill** still started on the row's edge (`Rect::new(c.x, 0.0, c.w, span_h)`
in `crates/layout/src/table.rs`, `finish_table_rows`). Its top edge at the
row edge read as a second, unshifted top border line beside the shifted
rule (r26 p7: fill edge y=104.97, shifted rule y=105.22).

Word's ground truth (from its own PDF, two tables):
- p7: top border filled rect `[105.02, 105.50]`; shading rect starts at
  **105.51** = rowTop + 0.48 (the border width).
- p91 (correlation table): border `[96.98, 97.46]`; shading from **97.46**
  = rowTop + 0.48. The second row's shading likewise starts at its top
  border rect's bottom (120.98). Word's vertical border rects span
  `[rowTop+0.48, rowBottom]`.

Fix (`table.rs`, `finish_table_rows`): inset ONLY the fill's top by the
visible top border's width (`crate::display::rule_width(&b)`); left/right/
bottom unchanged (left/right follow the known vertical-border convention
issue, measured separately in round 14; bottom already matches Word).

Verification:
- r27 PDF stream, p7: the unshifted line at y=104.97 is **gone**; only
  the shifted rule (y=105.22) and the fill top (y=105.47, Word 105.51 —
  the 0.04 pt gap is the pre-existing row-top offset 104.97 vs 105.02,
  not the fix) remain. Each top border is now drawn exactly once.
- Regression test `cell_shading_starts_below_the_top_border` (§29):
  shaded 2×2 table, 2 pt top border → every fill starts exactly 2.0 pt
  below its row top; control (table-level borders cleared to nil) →
  fill starts on the row edge. Passes with the fix; **fails without it**
  (verified via `git stash` on `table.rs` only). Note: the control case
  first failed because `Table::new` carries a 0.5 pt table-level top
  border that the cells fall back to — the test now clears it explicitly.
- `cargo fmt --all --check` clean, `cargo clippy -p wordcraft-layout
  --all-targets -- -D warnings` clean, `cargo test -p wordcraft-layout`
  **919 passed, 3 failed** (the pre-existing hyphenation/proofing
  failures, missing craft-i18n data — same 3 as rounds 6–14),
  `cargo xtask layers` OK (19 crates, no violations).

### Task 1 — break-objective research (identified, not implemented)

**New tool:** `fixes-round15/scripts/break_objective.py` (+ `census.py`).
It extracts a paragraph's full line partition (word counts + per-line
overrun/r) from the Word and WC reference PDFs by matching the docx
paragraph's word sequence in the PDF word stream. Building it required
fixing four pdftotext/WordCraft text-layer quirks, each measured, not
assumed (see "Measurement notes" below):
- pdftotext emits Arabic words character-reversed (visual order);
  fragments are concatenated in x-ascending order, then reversed.
- The lam-alef ligature does not purely reverse (`خلاله` → `خالله`,
  `للآخرين` → `لآلخرين`); canonicalisation sorts maximal alef/lam/reh
  runs.
- pdftotext drops a final letter sometimes (`المنتج` → `المنت`) and
  misreads a letter (`كرؤية` → `كرثية`, ؤ read as ث); the matcher allows
  a 1-edit (Damerau ≤ 1) match for words ≥ 4 letters.
- **WordCraft's own PDF writer transposes adjacent alef/reh in the
  embedded text** (`القرار` → `القارر`, `مراحل` → `مارحل`,
  `إدراك` → `إدارك`, `وإذا` → `إوذا` — waw/hamza too). Confirmed in the
  raw PDF content stream, not a matcher artefact. The rendered glyphs
  are correct (SSIM unaffected); only the text layer is wrong. This is a
  real WordCraft bug worth a future round (text extraction / search in
  WC's PDFs returns swapped letters); it is out of scope here.
- A footnote word can collide with the paragraph's next expected word
  (the p59 footnote contains `الاجتماعي`, para 280's next word); the
  matcher retries a suspicious 1-word non-last line as foreign.

**Measured partitions (Word vs WC r26, full lines only, last line free):**

| paragraph | words | Word lines | WC lines | Word sum 100\|r\|³ | WC sum 100\|r\|³ | Word last-line fullness | WC last-line fullness |
|---|---|---|---|---|---|---|---|
| 275 (p55–p57) | 347 | 25 | 25 | 73.8 | 132.4 | 0.517 (6 words) | 0.442 (5 words) |
| 236 (p28) | 191 | 16 | 16 | 42.0 | 69.1 | 0.116 (1 word) | 0.116 (1 word) |
| shrink test ("nn", 38 words) | 38 | 3 | 4 (DP) | 84.8 | 16.9 (DP) | 0.948 (12 words) | 0.148 (2 words) |

**Hypothesis verdicts:**
- **H1 — line-count first: SUPPORTED.** Census over all 90 matchable
  body paragraphs (≥ 10 words): line counts **EQUAL 90, Word FEWER 0,
  Word MORE 0** — Word never uses more lines than greedy. Shrink test:
  Word 3 lines vs DP 4. This is the term the round-13 DP lacked: it
  added lines to reduce per-line cost, which caused the 64 regressions.
- **H2 — last-line penalty: NOT the objective (at most a contributor).**
  It fits the shrink test (Word 0.948 vs DP 0.148) and para 275 weakly
  (0.517 vs 0.442), but p28's last lines are **identical** (1 word,
  fullness 0.116 in both) while its breaks still diverge — a last-line
  term cannot explain p28. Word also tolerates a 1-word last line there.
- **H3 — balance only the last few lines: REFUTED.** p28: WC's last-3
  sum|r| (0.712) beats Word's (0.908), yet Word chose its own
  partition. (Para 275 is consistent with H3 — Word 0.190 vs WC 0.254 —
  but p28 is the counterexample.)
- **H4 — per-line cost 100|r|³ (last line free): SUPPORTED where
  testable, REFUTED alone.** Word beats WC on cost in both divergent
  paragraphs (73.8 < 132.4; 42.0 < 69.1), and in the census, where line
  counts tie AND breaks differ, Word wins on cost **2–0** (those two
  paragraphs are the only ones in the document where the breaks differ
  at all). But cost ALONE picks the DP's partition in the shrink test
  (16.9 < 84.8) while Word picks the shrink — so cost is the tie-break
  after line count, not the objective alone.
- **Combined objective (H1+H4): lexicographic — (1) minimise line count,
  (2) minimise sum 100|r|³ over full lines with the last line free —
  predicts Word's choices on ALL measured cases.** This is the concrete
  objective for the next round: a DP that minimises cost SUBJECT TO
  using the minimum line count (equivalently, a per-line penalty λ large
  enough that adding a line is never worth it). Note p57's top paragraph
  IS para 275 (it spans p55–p57); the p57 divergence is para 275's
  later lines, not a separate paragraph.

**Census caveat (fixed during the round):** the first census run reported
"WC wins on cost 34 vs Word 27" — entirely measurement noise from
partial first lines (a paragraph starting mid-line has a huge meaningless
|r|; one line produced a cost of 74,064,544). Costs are now computed over
**full lines only** (span ≥ 440 pt, last line free) and compared only
where the break sequences actually differ. The para-280 "Word MORE"
(16 vs 15 lines) was likewise a matcher artefact (the footnote
collision above); after the fix it is 15 = 15.

### Synthetic-paragraph route (attempted, blocked)

- VM booted from `office-spss-ready` (Word 2013 + SPSS ready, screenshot
  verified); control 8900 / transfer 8897 / receiver 8899 restarted.
- Shaped widths for 32 Arabic words measured via a WordCraft probe
  render (e.g. `التواصل` 27.54 pt, `المستهلك` 30.64 pt, space 5.078 pt
  at 16 pt — the space matches round 12 exactly).
- An adversarial-paragraph search (random word sequences; greedy cost vs
  best +1-line DP cost) was designed, but **blocked by host memory**:
  with the Win7 VM running (QEMU ~2 GB of the 6 GB shared cell), the
  search process was OOM-killed three times (exit 137), even for a
  single trivial DP computation; the first run (before the VM booted)
  completed, but its best candidate was invalid — the DP had a bug
  (1-word lines scored cost 0, so it "won" with a degenerate partition).
  The VM itself later died unexpectedly (QEMU process gone); the disk
  and `office-spss-ready` snapshot were verified intact
  (`qemu-img check` clean, snapshot 835 MiB present) and the host
  servers were left running.
- **No synthetic Word render was completed.** The thesis-data evidence
  above (90-paragraph census + 2 divergent paragraphs + shrink test) is
  stronger than 1–2 synthetic paragraphs would be, so the round does not
  depend on it — but the synthetic validation the task asks for before
  implementing a breaker is still outstanding. See "What remains".

## Measurement (r27 vs Word 2013 reference, Phase 11 way)

- Renders: `fixes-round15/sm-thesis-wordcraft-r27.pdf` (**100 pp**),
  `wordcraft-bbox.xml`, `wordcraft-layout.txt`, `wordcraft/p-*.png`
  (150 dpi); Word renders/bbox/layout reused from round 14 (same PDF).
- `metrics.json` / `metrics.csv` / `alignment.json` in `fixes-round15/`.
- **SSIM mean 0.9691, median 0.9708, min 0.8432, max 0.9999 — identical
  to r26 (max |ΔSSIM| = 0.0 per page). 0 pages improved, 0 regressed.
  Alignment 1:1 on all 100 pages. Median |dx| 0.13 pt, |dy| 0.09 pt.**
- Target pages, r26 → r27: p91 0.9607 → 0.9607; p7 0.9783 → 0.9783;
  p56 0.8432 → 0.8432; p28 0.9212 → 0.9212; p57 0.9230 → 0.9230.
  Worst 5 unchanged: 56 (0.8432), 28 (0.9212), 57 (0.9230), 1 (0.9241),
  70 (0.9369). **p56 is still the only page below 0.90.**
- Reference md5s unchanged (docx `99c2d9b9…`, PDF `bc2d013b…`).

## Measurement notes (for the next round)

- The round-12 `para275.py` stream matcher could never have worked: it
  compared logical docx words against pdftotext's character-reversed
  visual words with no reversal step. The round-15 matcher
  (`break_objective.py`: `merge_visual`, `canon`, `_matches` with
  Damerau ≤ 1, line-based walk with foreign-line skipping and a
  1-word-line retry) is the first working thesis-data partition
  extractor; reuse it, and reuse `census.py` for whole-document checks.
- `merge_visual` vs `merge_words`: fragments must be concatenated in
  x-ascending (visual) order and then reversed; the old x-descending
  concatenation puts split words' parts backwards (`الإطار` as
  `رالإطا`). Word's PDF stores `الله` as the pre-composed U+FDF2
  ligature (already logical in raw text) — `merge_visual` flips the
  reversed `هللا` back to `الله`.
- Costs must exclude partial lines (span < 440 pt) as well as the last
  line; otherwise a paragraph starting mid-line dominates the sum with
  a meaningless |r|.

## What remains

1. **Implement the line-count-constrained DP breaker (Round 16):** DP
   minimising sum 100|r|³ subject to the minimum line count (or an
   equivalent large per-line penalty), with the last line free. Validate
   against the full document: 100 pp, no page regresses, p56/p28/p57
   improve. The objective is identified; the implementation and its
   validation are the next round's work.
2. **Synthetic-paragraph validation (still outstanding):** retry the
   adversarial-paragraph search and Word render with the VM's memory
   footprint managed (e.g. run the search before booting the VM, or
   with a smaller guest RAM allocation for the render-only step). The
   probe widths in `synth-probe.docx` / `synth-probe.pdf` and the DP
   search design are in this round's files; the DP must forbid 1-word
   non-last lines (cost 0 degenerate cheat found in the first search).
3. **WordCraft PDF text-layer bug (new finding):** adjacent alef/reh
   (and waw/hamza) are transposed in the embedded text
   (`القرار` → `القارر`, `وإذا` → `إوذا`); rendered glyphs are correct.
   Worth its own fix round — text extraction/search in WC's PDFs
   currently returns swapped letters.
4. **p56 (0.8432) is still the only page below 0.90**; p28/p57 share its
   total-fit cause. The constrained DP in (1) is the direct attack.
5. **Not yet proven:** the save round-trip (Phase 15).
