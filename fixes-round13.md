# Round 13 — DP total-fit breaker, re-implemented and REVERTED

## Verdict

**The DP total-fit breaker is REVERTED.** It fixed p56 (0.8432 → 0.9072,
the «وتأتي» break now matches Word) but regressed **64 of 100 pages**,
dropping mean SSIM 0.9657 → 0.9026. Only p56 improved. The cost model
(100|r|³) is proven unable to reproduce Word's breaks: no per-line cost
of that form satisfies both the shrink tests and p56. The engine is back
to the round-12 state (greedy breaker, 100 pp, SSIM 0.9657, p56 0.8432 —
still the only page below 0.90). **Do not re-attempt this DP with a
per-line ratio cost; the next step is to reverse-engineer Word's true
break objective (see "What remains").**

## What was done

Re-implemented round 11's DP total-fit breaker from scratch in
`crates/layout/src/para/lines.rs` (no code remnants existed). Design:

- `total_fit_eligible`: justified text, Word 2013+ mode (`shrink_spaces`),
  no floating object / joined first line / label / drop cap / display /
  hyphenation / tab / explicit break / inline object, no document-grid
  snapping (the DP does not model those).
- `total_fit_breaks`: prefix sums of cluster advances and space advances
  + last-content / last-space indices; nodes = break opportunities +
  paragraph end (max 1000 nodes, else fall back to greedy); forward DP
  over the DAG minimising total cost. Feasibility uses the greedy fit
  test exactly (`space_room(spaces, last_word)`, kern-adjusted, +0.01
  tolerance).
- `total_fit_cost`: `100|r|³`, `r` = slack/spaces (stretch) or
  −overrun/(0.25×spaces) (shrink); **last line free** (cost 0).
- `dp_breaks: Option<Vec<usize>>` on `Breaker`, set in `break_lines`
  before the scan; `Scan::cluster` ends the line with `LineEnd::Wrap`
  when `j+1` is a DP break (checked after `note_break`).
- `total_fit_content`: a cluster holds content unless it is a space, a
  marker, or a break (trailing spaces/markers hang).

`cargo fmt --all --check` clean, `cargo clippy -p wordcraft-layout
--all-targets -- -D warnings` clean.

## The DP broke the shrink guards (layout suite)

With the DP: **914 passed, 5 failed** — the 3 pre-existing
hyphenation/proofing failures (missing craft-i18n data) plus the two
shrink guards:

- `justified_spaces_shrink_a_quarter_at_most_and_by_the_word`:
  `'nn': overrun 5.41 of 5.51 allowed` — expected 13 words on the first
  line, got 12.
- `justified_lines_shrink_spaces_in_word_2013_mode`:
  `mode 15 fits more per line: 35 vs 35 lines` — the DP neutralises the
  shrink-to-fit behaviour Word 2013 mode 15 exhibits.

## Why the cost model cannot work — measured proof

Real numbers for the shrink test ("nn", 12 pt Source Sans 3, from
`assets/fonts/SourceSans3-Regular.ttf`): `w("nn")` = 13.128 pt,
`sw(space)` = 2.400 pt. `room = min(0.25×28.8, 0.355×15.528)` = 5.512
(the WORD cap binds). Overrun for the 13th word: 5.41 pt.

| option | slack | r | cost/line (100\|r\|³) |
|---|---|---|---|
| 13 words/line (shrink, Word's choice) | −5.41 | 0.751 | 42.4 |
| 12 words/line (stretch, DP's choice) | +10.118 | 0.383 | 5.6 |

The DP picks the stretch (2×5.6 = 11.2) over the shrink (2×42.4 =
84.8). Word picks the shrink. The DP's cost prefers stretch over
shrink, but Word (measured) prefers shrink at moderate ratios.

**Proof that no single shrink-capacity factor c works** (cost
100|r|³, shrink ratio = overrun/(c×spaces)):

- Shrink test needs the shrink to win: 5.41/(c×28.8) < 0.383 → **c > 0.49**.
- p56 (round 12 calibration) needs Word's stretch to win over the
  greedy shrink: 0.476 < 11.2/(c×66) → **c < 0.357**.
- Need c > 0.49 AND c < 0.357 — impossible.

The same contradiction holds for linear/quadratic/cubic costs in
|slack|, for minimax, and for gap variance: Word accepts a HIGHER max
|r| in the shrink test (0.751) than it rejects on p56 (0.679), and
picks the larger |slack| on p56 (29 pt) but the smaller one in the
shrink test (5.41 pt). No per-line metric orders both correctly.
Word's break decision is driven by paragraph-level context (the effect
on subsequent lines), not by a per-line ratio. A total-fit DP needs a
different objective — or Word's algorithm is greedy with a specific
lookahead rule that has not been reverse-engineered yet.

Note: kashida was never the confound for the DP's *partitions* (they
depend only on natural widths). Round 11's DP failing to move p56 was
a property of its snap-based implementation, not of kashida; the
prefix-sum DP here does move p56 (see below).

## Document measurement — r24 (DP) vs r23 (greedy)

Render: `wordcraft-cli convert thesis-final-v3.docx
fixes-round13/sm-thesis-wordcraft-r24.pdf` — **100 pp** (same as Word).
Method: Phase 11 (`pdftoppm -png -gray -r 150`, `pdftotext -layout` /
`-bbox`, `align_seq.py` + `compute_metrics.py`; alignment 1:1).

| | r23 (greedy) | r24 (DP) |
|---|---|---|
| SSIM mean | 0.9657 | **0.9026** |
| SSIM median | 0.9681 | **0.9086** |
| SSIM min | 0.8432 (p56) | **0.7342 (p64)** |
| pages ≥ 0.90 | 99 | **52** |
| median \|dx\| | 0.13 pt | **0.38 pt** |
| median \|dy\| | 0.09 pt | 0.11 pt |
| pages regressed > 0.002 | — | **64** |
| pages improved > 0.002 | — | **1 (p56 only)** |

**p56 FIXED: 0.8432 → 0.9072 (+0.0640).** Verified in the text: r24
p56 line 3 ends with «…كرؤية إعلان لمنتج معين.» — exactly like Word —
while r23 (greedy) fit «وتأتي» on that line. The DP's para-275 breaks
now match Word.

**Worst regressions** (all from the DP breaking early in paragraphs
where Word shrinks to fit):

| page | r23 | r24 | Δ |
|---|---|---|---|
| 74 | 0.9701 | 0.7359 | −0.2342 |
| 64 | 0.9682 | 0.7342 | −0.2340 |
| 72 | 0.9712 | 0.7447 | −0.2265 |
| 69 | 0.9722 | 0.7504 | −0.2218 |
| 62 | 0.9777 | 0.7560 | −0.2217 |
| 67 | 0.9743 | 0.7560 | −0.2183 |
| 65 | 0.9666 | 0.8060 | −0.1606 |
| 73 | 0.9596 | 0.8022 | −0.1574 |
| 63 | 0.9687 | 0.8148 | −0.1539 |
| 58 | 0.9746 | 0.8221 | −0.1525 |

**Why it regresses — pagination cascade.** The DP breaks early in
most paragraphs (its cost prefers stretch), so paragraphs take MORE
lines, shifting the flow and moving headings across page boundaries.
Example, p64: Word and r23 start with body text
(«كاالستطالعات واالختبارات…»); r24 starts with the section heading
«أثر المحتوى التفاعلي على القارر الشارئي», which Word/r23 have at the
bottom of p63. One early break per paragraph, compounded over a
chapter, displaces whole sections. Only para 275 genuinely wants the
early break.

## The revert

The DP was removed entirely from `crates/layout/src/para/lines.rs`
(field `dp_breaks`, the four `total_fit_*` functions, the
`break_lines` integration, the `Scan::cluster` forced-break check).
`git diff HEAD -- crates/layout/src/para/lines.rs` is **empty** — the
file is identical to the round-12 HEAD (`6a49c4c`); the DP was never
committed, so the revert is a clean removal, not a new change. No
test was weakened, deleted, or skipped (§31).

After the revert, layout suite: **916 passed, 3 failed** — the same 3
pre-existing hyphenation/proofing failures as round 12; both shrink
guards pass again. `cargo fmt --all --check` clean, `cargo clippy -p
wordcraft-layout --all-targets -- -D warnings` clean.

No §29 regression test was added: there is no surviving fix to guard
(the DP is gone). The shrink guards already encode Word's behaviour
and caught this regression.

## Environment & verification

- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p
  wordcraft-cli --release` (14m 33s).
- Fonts verified present before the r24 render: Simplified Arabic +
  Carlito (`fc-list`).
- Reference md5s unchanged: docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
  `bc2d013b38c5b3504a7010d0cf948103`.
- This commit contains NO code change (the DP was reverted); it records
  the r24 measurement (the DP render + metrics) and this report, so the
  failure is documented and not repeated.

## What remains

- **p56 (0.8432) is still the only page below 0.90** in the current
  (greedy) engine. The DP proved the «وتأتي» break is reachable by a
  total-fit optimiser — but only at the cost of 64 other pages.
- **Next step (research, not another DP round):** reverse-engineer
  Word's true break objective. Build synthetic justified paragraphs
  (varied word lengths, controlled slack), render them in Word 2013,
  and measure which partitions Word chooses; fit the objective to
  those choices. The shrink-test and p56 pair already constrains it:
  whatever the objective is, it must prefer a 0.751 shrink over a
  0.383 stretch in a 3-line repetitive paragraph AND prefer a 0.476
  stretch over a 0.679 shrink in para 275. A per-line ratio cost
  cannot do both (proven above), so the objective must involve
  paragraph-level state (e.g. a penalty on the *next* line's
  tightness, or a cost on the paragraph's line-count distribution).
  Until that objective is identified, do NOT re-implement a total-fit
  breaker.
- **Round 14 (suggested):** pick up the next-worst page after p56
  from the r23 baseline — p91 (0.9166), p7 (0.9172), p28 (0.9212),
  p57 (0.9230) — and root-cause it the way rounds 7–12 did
  (measure first, fix the engine, never the test).

## Files

- `fixes-round13/sm-thesis-wordcraft-r24.pdf` (100 pp, DP render —
  the regressing render, kept as evidence)
- `fixes-round13/metrics.json` / `metrics.csv` / `alignment.json`
  (r24 measurement; p56 0.9072, mean 0.9026)
- `fixes-round13/word/` + `word-layout.txt` + `word-bbox.xml`
  (Word 2013 reference, copied from round 12)
- `fixes-round13/wordcraft/` + `wordcraft-layout.txt` +
  `wordcraft-bbox.xml` (r24 renders)
- `fixes-round13/scripts/align_seq.py`,
  `fixes-round13/scripts/compute_metrics.py` (measurement; the
  round-12 analysis scripts `para275*.py`, `p56_stats.py`,
  `cost_calibration.py`, `measure_shrink.py` are referenced from
  round 12, not duplicated here)
- `fixes-round13.md` — this report
