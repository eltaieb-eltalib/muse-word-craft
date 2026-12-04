# Round 16 — Line-count-constrained DP breaker: implemented, measured, REVERTED

## Verdict

**The line-count-constrained DP breaker was implemented exactly as round 15
specified it, and it was measured against the Word 2013 reference twice
(two cost variants). Both variants regress the document, so the breaker was
REVERTED. The engine is unchanged from round 15.**

- **r28 — symmetric cost (round 15's objective as written):** p56 FIXED
  (0.8432 → 0.9072), but **63 of 100 pages regressed**, SSIM mean
  0.9691 → 0.9229, pages ≥0.90 fell 99 → 60, median |dx| 0.13 → 0.58 pt.
- **r29 — shrink-only cost (recalibration):** WORSE. **101 pages** (an extra
  page appears; Word 100 maps to WC 101), SSIM aligned mean 0.8981,
  same-number 0.8662, pages ≥0.90 fell to 49, bbox median |dx| 3.40 pt.
- **r30 — reverted engine:** 100 pp, **byte-identical to the round-15
  render r27** (md5 `405c415705cbc0f62e862a2528bfe316`), so SSIM 0.9691 is
  restored by construction. Layout suite back to baseline (919 passed,
  3 pre-existing failed).

The round-15 objective (minimise line count, then minimise sum 100|r|³)
**does not reproduce Word's breaks as a global objective.** It fixes the
one paragraph it was calibrated on and breaks the paragraphs it was not.
Word is not a global minimiser of that cost. p56 remains the only page
below 0.90 (0.8432), p28 0.9212, p57 0.9230 — unchanged from round 15.

## What was done

### 1. The breaker (implemented, then reverted)

`crates/layout/src/para/lines.rs` (+163 lines, all now removed):

- `Breaker.dp_breaks: Option<Vec<usize>>`, computed in `break_lines` by
  `total_fit_breaks(&bk, pl)`; `Scan::cluster` ends a line with
  `LineEnd::Wrap` when `self.j` reaches a DP break start (binary search).
- `total_fit_breaks`: forward DP over break-opportunity nodes (paragraph
  start, every cluster after a `break_after` cluster, paragraph end; cap
  1000 nodes else greedy). Prefix sums of cluster advances and space
  advances. Line widths: first line `base_right - first_left`, the rest
  `base_right - rp.indent_left`. DP state `(lines, cost, prev)`; minimise
  lexicographically (fewer lines, then lower cost); tie-break `<=` so the
  later break wins (greedy-like). Last line cost 0. Break starts
  reconstructed by walking back from the paragraph end.
- `total_fit_line_cost(pl, adv, spaces, i, j, width) -> Option<f32>`:
  last Text cluster = content end; content width = adv sum −
  `auto_space_after(last)` − `line_end_kern(pl, last)`; inner spaces `S`
  = spaces in `[i, last)`; slack = width − content. Stretch: r = slack/S,
  cost 100|r|³. Shrink: overrun = −slack; word arg = preceding space +
  last word width − auto_space_after; feasible iff overrun ≤
  `space_room(S, word)` + 0.01 (`space_room` = min(0.25·S, 0.355·word));
  r = −overrun/(0.25·S), cost 100|r|³. Single-word line always feasible.
- Eligibility (`total_fit_eligible`): `shrink_spaces` (Justify + compat ≥
  15) + no exclusions + not joined + no label/drop-cap/displays +
  `hyph_after` empty + no grid + no Tab/LineBreak/PageBreak/ColumnBreak/
  Object clusters. Later scoped to bidi paragraphs only (see below).

### 2. Scoping (measured, kept in the reverted code's history)

The unscoped DP broke two Latin/CJK layout tests (exactly as the hand
cost analysis predicted):

- `justified_spaces_shrink_a_quarter_at_most_and_by_the_word`:
  `'nn': overrun 5.41 of 5.51 allowed, left: 12, right: 13` — DP picked
  [12,12,12] (cost 11.26) over Word's greedy [13,13,10] (cost 84.9).
  This proves the round-15 lexicographic objective does **not** reproduce
  Word's Latin shrink-test behaviour.
- `autospace::the_space_takes_no_room_at_the_end_of_a_justified_line`:
  `the 1 ends the first line, left: 6, right: 7` — DP broke a CJK
  auto-space paragraph a word early.

So `total_fit_eligible` was also required to have `bk.bidi` (RTL paragraph
or contains RTL characters; `bidi_levels` is empty for pure-Latin
paragraphs). Justification: the objective was measured on Arabic RTL body
paragraphs (Word wins on cost 2–0 there), while Latin/CJK tests measure
Word breaking greedily. Thesis body paragraphs carry `w:bidi` (669
occurrences in the docx, 0 with val=0). After scoping: 919 passed, 3
failed — back to baseline (only the 3 pre-existing hyphenation/proofing
failures: `auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language` — missing
craft-i18n data).

### 3. Single-word loophole (found and fixed, in the reverted code)

A line with no inner spaces got stretch cost 0, so the DP manufactured
1-word lines in narrow columns (probe: indent_right=150 → `[7, 1, 8, 8]`;
340 → `[1, 3, 3, …]`; 400 → many 1-word lines). Fix:
`TOTAL_FIT_SINGLE_WORD_COST = 1e9` for a no-spaces stretch line (priced
above any stretch a line with spaces can take; a forced one-word line
costs every partition alike). After the fix, right=150/160 divergences
disappeared; right=340 became `[2, 3, 3, 3, 3, 3, 3, 3, 1]` (a genuine
multi-word tradeoff, no gratuitous 1-word line).

### 4. §29 test (added, then removed with the feature)

`crates/layout/src/tests.rs` (+41 lines, now removed):
`justified_rtl_paragraph_breaks_by_total_fit_not_greedily` — Simplified
Arabic 16pt, rtl, compat 15, indent_right=130, text = «المستهلك التواصل
التسويق المنتج القرار الشرائي» ×4. Asserts justified line word counts
`[8, 8, 8]` (DP) and that the line count equals the left-aligned render.
Verified: passes with the DP; FAILS without it (`left: [8, 9, 7], right:
[8, 8, 8]` — greedy packs a 9th word onto line 2 by shrinking). The probe
(temporary, removed before landing) had established the DP-vs-greedy
divergences: right=130 DP `[8,8,8]` vs greedy `[8,9,7]`; right=160 DP
`[7,7,7,3]` vs greedy `[7,7,8,2]`. Note: the probe first compared
justified vs left-aligned, which conflates shrink with the DP — the valid
comparison is justified-DP vs justified-greedy (obtained by temporarily
disabling the DP call).

**Removed test (AGENTS.md §32):** this one test only —
`justified_rtl_paragraph_breaks_by_total_fit_not_greedily`. It guards the
reverted DP behaviour; it fails against the reverted (greedy) code by
design, because the feature it guards no longer exists. It is removed
with the feature, not to hide a failure — the revert and the removal are
documented here and the test's expectation (`[8,8,8]`) is the DP's
behaviour, which this round proves wrong as a global rule.

## Measurements

Method: Phase 11 (150 dpi, `pdftoppm -png -gray -r 150`,
`pdftotext -layout`/`-bbox`, `align_seq.py` + `compute_metrics.py`).
Reference md5s unchanged after every render (docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, PDF
`bc2d013b38c5b3504a7010d0cf948103`). Fonts verified present before each
render (Simplified Arabic 1, Carlito 4) — a host VM replacement wiped
`/usr/share/fonts` mid-round and the first r29 render came out 110 pp
on the fallback fonts; the fonts were reinstalled from
`~/workspace/fonts/` (Simplified Arabic md5
`dd1e2ecd17620c6c80cdc79f20aa1bde`) and the render redone.

### r28 — symmetric cost (100|r|³ for stretch and shrink)

| metric | r27 (baseline) | r28 |
|---|---|---|
| pages | 100 | 100 |
| SSIM mean / median / min | 0.9691 / 0.9708 / 0.8432 | **0.9229 / 0.9207 / 0.8214** |
| pages ≥0.90 | 99 | **60** |
| median \|dx\| / \|dy\| | 0.13 pt / 0.09 pt | **0.58 pt / 0.15 pt** (mean \|dx\| 17.27 pt) |
| pages improved | — | **1** |
| pages regressed | — | **63** |
| pages with different text vs r27 | — | 64 |

Target pages: **p56 0.8432 → 0.9072 (+0.064) — FIXED**, exactly matching
round 13's DP result (0.9072). p56 layout text confirms: r27 line ends
«…وتأتي» (greedy, shrink), r28 ends «…منتج معين.» (DP breaks before
«وتأتي», matching Word). But **p28 REGRESSED 0.9212 → 0.9075** and **p57
REGRESSED 0.9230 → 0.8594**; p70 0.9369 → 0.9129; p1 unchanged 0.9241.
Worst now: 54 (0.8214), 58 (0.8221), 64 (0.8237), 61 (0.8291), 51
(0.8347). Example p54: r27 line ends «…التي تدفع المستهلك للبحث»,
r28 ends «…التي تدفع المستهلك» (DP broke before «للبحث» where Word
keeps it).

**Diagnosis (measured): the regressions are NOT a pagination cascade**
(page count stays 100, alignment 1:1) — they are changed breaks WITHIN
the same line count, in BODY paragraphs where greedy already matched
Word. The round-15 census only proved Word wins on cost in the 2
paragraphs where breaks differ (275, 236); it did NOT prove the DP's
cost-minimising partition equals Word's on the other 88 paragraphs — and
it does not: the DP finds lower-cost partitions Word does not use.

### r29 — shrink-only cost (recalibration)

Hypothesis: stretch is free, only shrink is priced. Rationale: the
census has greedy == Word on every stretch-dominated paragraph, so a
stretch line's badness must not buy a different break; pricing stretch
re-balanced stretch lines Word leaves alone and regressed 63 of 100
pages (r28). Change: in `total_fit_line_cost`, stretch cost became
`Some(0.0)`; `TOTAL_FIT_SINGLE_WORD_COST` removed (unreachable for
stretch lines, all stretch costs 0).

| metric | r27 | r29 |
|---|---|---|
| pages | 100 | **101** |
| SSIM aligned mean / median / min | 0.9691 / 0.9708 / 0.8432 | **0.8981 / 0.8966 / 0.7354** |
| SSIM same-number mean | 0.9691 | **0.8662** |
| pages ≥0.90 (aligned) | 99 | **49** |
| bbox median \|dx\| / \|dy\| | 0.13 / 0.09 pt | **3.40 / 0.12 pt** (mean \|dx\| 34.40, mean \|dy\| 50.30 pt) |

Worst (aligned): 54 (0.7354), 56 (0.7426), 70→71 (0.7456), 65→66
(0.7466), 67→68 (0.7528). p28 0.8901, p57 0.8062. The extra page is at
the end (Word 100 maps to WC 101, Word 99 → WC 100, Word 98 → WC 99);
first differing page is 12.

**Why shrink-only is worse:** with stretch free, the DP has NO signal
for stretch lines — it only cares about minimising shrink and line
count, so it is indifferent among stretch partitions and the tie-break
does not reliably reproduce greedy. It creates very loose lines and
shifts pagination by a page. The §29 test still passed under shrink-only
cost (its `[8,8,8]` partition avoids a shrink), and the layout suite was
920 passed / 3 pre-existing failed — the tests do not catch this, because
they do not measure the thesis.

### r30 — reverted engine

`git checkout HEAD -- crates/layout/src/para/lines.rs
crates/layout/src/tests.rs`: both files **identical to round-15 HEAD**
(`29270f7`); no DP code remains (`grep total_fit|dp_breaks` = 0).
Layout suite: **919 passed, 3 failed** (the 3 pre-existing
hyphenation/proofing failures — back to baseline). Release rebuilt,
re-rendered as r30: **100 pp, byte-identical to r27** (md5
`405c415705cbc0f62e862a2528bfe316` for both), so SSIM 0.9691 is restored
by construction; no re-measurement needed.

## Conclusion

**The round-15 lexicographic objective does NOT reproduce Word's breaks
as a global objective.** Word penalises shrink (para 275: it avoids a
shrink line, r=−0.679 cost 31.3, for a stretch r=+0.476 cost 10.8) but
does not re-balance stretch lines the way the symmetric cost does, and
a shrink-only cost gives the DP no reason to keep lines full. The
evidence now says Word's breaker is **not a global cost minimiser**:
the DP fixes p56 (both cost variants, 0.9072) and regresses 63 pages
(symmetric) or adds a page (shrink-only). The p56 divergence likely
needs a different mechanism — a local rule, not a global optimisation.
Candidates for the next investigation:

- **A local shrink-avoidance rule in the greedy scanner:** Word may
  break early only when the greedy line's shrink is severe (e.g.
  r below some threshold), rather than re-optimising the whole
  paragraph. Para 275's shrink (r=−0.679) is severe; p54's kept shrink
  is presumably mild. Measure the shrink r on every greedy line Word
  keeps vs every greedy line Word breaks early from, and see whether a
  threshold separates them.
- **A fit-test difference:** para 275's «وتأتي» overrun 11.2 pt vs room
  ~11.36 pt is a 0.16 pt margin — Word's fit test may differ from
  WordCraft's by a fraction of a point (e.g. a different tolerance, or
  the word term measured differently), which would flip that one line
  without touching any other paragraph. Measure Word's fit-test boundary
  precisely on the p54 vs p56 lines.
- **The PDF text-layer transposition** (round 15 finding: adjacent
  alef/reh transposed in the embedded text, `القرار` → `القارر`) — still
  open, worth its own fix round; rendered glyphs are correct, only the
  text layer is wrong.

## Checks

- `cargo fmt --all --check` clean (after one fmt pass, during the DP
  work). `cargo clippy -p wordcraft-layout --all-targets -- -D warnings`
  passed with the DP code (only pre-existing workspace manifest
  warnings); after the revert the files are identical to HEAD, so no new
  lint surface.
- Layout suite: with DP (scoped, symmetric) 920 passed / 3 failed (919
  baseline + 1 new §29 test); with DP (shrink-only) 920 passed / 3
  failed; **after revert 919 passed / 3 failed (baseline)**. The 3
  failures are the pre-existing hyphenation/proofing ones (missing
  craft-i18n data).
- Release builds: r28 build 14m 50s; r29 build 15m 12s (interrupted
  once by a runtime restart at ~2 min in, resumed by cargo — the
  binary timestamp proved it had not finished, re-run converged);
  r30 (revert) build 15m 44s.
- Reference md5s unchanged after every render. Win7 VM was NOT booted
  in this round (host-side only, per the task).

## Files

- `fixes-round16.md` (this report).
- `fixes-round16/sm-thesis-wordcraft-r28.pdf` (100 pp, symmetric DP),
  `sm-thesis-wordcraft-r29.pdf` (101 pp, shrink-only DP),
  `sm-thesis-wordcraft-r30.pdf` (100 pp, reverted — byte-identical to
  r27).
- `fixes-round16/metrics-r28.csv/.json`, `alignment-r28.json`,
  `metrics-r29.csv/.json`, `alignment-r29.json`,
  `wordcraft-layout.txt`, `wordcraft-bbox.xml` (r29 inputs),
  `word/` (Word reference renders), `wordcraft/` (r29 PNGs),
  `scripts/` (`align_seq.py`, `compute_metrics.py`, `diff_pages.py`,
  `pdf_lines.py` — copied from round 15).
- Engine: **no net change** (`crates/layout/src/para/lines.rs` and
  `crates/layout/src/tests.rs` identical to round-15 HEAD `29270f7`).
