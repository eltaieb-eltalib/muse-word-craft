# Round 29 — the 0.12 pt grid, per-chunk snap: the gating fault FIXED, then the table path measured and reverted

**Status: SHIPPED (engine r51).** The per-chunk page-top anchor snap now works: the Round 28
gating fault is fixed, the two faults in the first snap build are found and corrected, and the
result is a clean win — 34 pages improved, **0 regressed**. A fourth build (a place-time snap
for table cells) was measured and **reverted**: it is a near-no-op that regressed p100. The
tree is at the r51 engine; the r49/r50/r52 renders and metrics are kept as evidence.

## Headline numbers (100 pp throughout, alignment 1:1)

| render | engine | mean | median | min | ≥0.97 | ≥0.95 | improved >0.002 | regressed >0.002 |
|---|---|---|---|---|---|---|---|---|
| r47 (round 27) | baseline | 0.9789 | 0.9759 | 0.9580 | 90 | 100 | — | — |
| r49 | pitch quantization alone (Build A) | 0.9778 | 0.9763 | 0.9546 | 79 | 100 | 11 | 33 |
| r50 | + per-chunk snap, first version (Build B) | 0.9796 | 0.9772 | 0.9535 | 95 | 100 | 34 | 20 |
| **r51** | **+ f64 grid math + grid-phase gate (Build C) — SHIPPED** | **0.9817** | **0.9791** | **0.9535** | **99** | **100** | **34** | **0** |
| r52 | + place-time snap for table cells (Build D) | 0.9817 | 0.9797 | 0.9535 | 99 | 100 | 1 | 1 |

r51 vs r47: mean **+0.0028**, median +0.0032, pixdiff mean 1.699 → 1.477, bbox median |dy|
0.07 → 0.08 pt (the median |dy| rises slightly because the snap moves lines that were already
close; the signed dy is what improves — see below), |dx| 0.13 pt unchanged.

## Target pages (r47 → r51)

- **p47: 0.9671 → 0.9790 (+0.0119).** The page that exposed the DROP misfire.
- **p49: 0.9671 → 0.9763 (+0.0092).** No longer a worst page.
- **p50: 0.9747 → 0.9799 (+0.0052).** The page that exposed the float bug.
- **p67: 0.9678 → 0.9769 (+0.0091).**
- **p72: 0.9712 → 0.9805 (+0.0093)** — the Round 28 proof page, still fixed (unchanged r50 → r51).
- **p22: 0.9763 → 0.9781 (+0.0018 vs r47; +0.0062 vs r50)**, p23 +0.0028 vs r50, p45 +0.0079 vs r50,
  p28 +0.0065 vs r50 — all DROP-misfire pages, recovered.
- **p91: 0.9580 → 0.9535 → 0.9535 — UNCHANGED by the snap, still the worst page.** See below.
- p25 unchanged (0.9848): its first chunk needs the UPPER grid point (Word 98.9 = ceil), which
  the probes showed is not cleanly separable from FLOOR — left open.

## Build A — pitch quantization alone: REGRESSES (r49)

`Breaker::quantize_line_grid` (`crates/layout/src/para/lines.rs`, `LINE_GRID = 0.12`,
`baseline_q(n) = anchor + round((baseline(n) − anchor)/0.12)×0.12`, anchor = lines[0].baseline,
RTL-only, baselines only; §29 test `line_baselines_sit_on_the_0_12pt_grid` passes, verified to
FAIL without it). Release build 15m 12s, binary md5 `b28219a98a5a1c25acde3c1ec48884c7`.
Rendered r49: 100 pp, md5 `bdd332a083d499a05606c83eef681595`. Mean 0.9789 → 0.9778, 11 improved,
**33 regressed**, pages ≥0.97 fell 90 → 79. The quantization alone leaves a constant ~+0.12
offset on continuation chunks (their first baseline is not on the grid) that measures worse
than r47's oscillation — the same pattern as r48. The snap is the missing piece.

## Build B — per-chunk anchor snap, first version: MIXED (r50)

Shape: a per-placement baseline shift carried in `Placed::Lines` (`baseline_shift: f32`, new
field in `crates/layout/src/placed.rs`), computed in `flow.rs` `emit`, applied at render time
only in `display/lines.rs` (`base = top + (line.baseline − line.top) + baseline_shift`). Flow,
line boxes and already-placed lines untouched. Helpers in `flow.rs`: `LINE_GRID = 0.12`,
`GRID_PHASE = 0.02`, `first_baseline_drops(pitch, asc, desc)` (Round 28 rule),
`chunk_baseline_shift(v, pitch, asc, desc)` (floor = `(v − 0.02).div_euclid(0.12)*0.12 + 0.02`;
target = floor − 0.12 if drops else floor). `emit` gate: `!pb.web && self.pl.rp.bidi`; skipped
when the chunk's first line carries an inline object. Clippy forced `push_para` to stay at 7
arguments — it creates the Lines item with `baseline_shift: 0.0`, and `emit` then sets the shift
on the one Lines item in its fresh `items` vec. Split sites carry the shift through
(`boxes.rs` `fit_box`, `table.rs` row split, `notes.rs` footnote split, `textbox.rs` `from_y`,
`flow.rs` `strip_mark`/`line_numbers`, `hit.rs` patterns add `..`). `LineRender` gained
`baseline_shift`; `display/page.rs` passes it for upright lines, 0.0 for turned text.
§29 test `chunk_first_baseline_snaps_to_the_grid` (verified to FAIL without the fix by stubbing
`chunk_baseline_shift` to 0.0 — no stash used, per the Round 26 lesson).

Release build 14m 30s, binary md5 `09da9d7e2b6129ff238c02dc9dc13a16`. Rendered r50: 100 pp,
md5 `d74075bec049af075e3abd7835503d4b`. Mean 0.9789 → 0.9796 (+0.0007), median 0.9759 → 0.9772,
min 0.9580 → 0.9535 (−0.0045), pixdiff 1.699 → 1.644, pages ≥0.97: 90 → 95. Improved >0.002:
34 pages. **Regressed >0.002: 20 pages** [22, 23, 24, 28, 31, 41, 45, 47, 50, 52, 63, 68, 70,
75, 77, 86, 87, 88, 89, 91]. p72 FIXED (+0.0093, baselines exact vs Word — see below); p49
+0.0032, p67 +0.0024; p50 −0.0020, p91 −0.0045 (now worst).

### Diagnosis of the 20 regressions — TWO distinct faults

Signed-dy diagnosis (new scripts `~/workspace/r29-scratch/signed_dy29.py`, `lines_dy29.py` —
signed WC−Word dy per matched line, median per page): r50 medDy went NEGATIVE on many pages
where r47 was +0.04…+0.09 — the snap OVERSHOOTS by ~one grid step on those paragraphs.

**Fault 1 — floating-point bug in the floor (p50).** p50's first baseline V = 90.86 is *exactly*
on the grid: (90.86 − 0.02) / 0.12 = 757.0. In f32 the division comes out 756.9999…, so
`div_euclid` returns 756, the floor lands one step low (90.74), and DROP pushes it to 90.62 —
δ = −0.24 where Word wants −0.12. Proof: r50 p50 first baseline 90.62 vs Word 90.74, while the
correct δ from r49's 90.86 is −0.12.

**Fault 2 — the DROP rule over-fires (p47/p45/p22/p28).** p47's chunk: V_q = 90.84, floor = 90.74,
DROP fired → 90.62 (δ = −0.22), but Word is 90.74 (floor only, δ = −0.10). p72's chunk: V_q =
90.88, floor = 90.86, DROP fired → 90.74 (δ = −0.14), and Word IS 90.74. Both chunks are the
same SA16 1.5× paragraph metrics (pitch_mod 0.065, asc_mod 0.035, desc_mod 0.088), and p47's
paragraph anchor (docx para 263, "تتجلى أهمية دراسة سلوك المستهلك…", SA16, line 360 auto) is
a plain SA16 1.5× first line — so evaluating DROP on the anchor line instead of the chunk's
first line would NOT change it. The remaining discriminator is the baseline's **grid phase**:
DROP is correct at vmod = (V − 0.02) mod 0.12 of 0.00–0.05 (p72 0.02, p66 0.02, p50 0.00, probe
drops 0.020 and 0.050) and wrong at 0.09–0.11 (p47 0.10, p45 0.09, p22 0.11, p28 0.09). The
threshold 0.06 is the cell midpoint, inside the observed gap (0.050, 0.090) — a fit to that gap,
not a derived law, recorded as such in the code.

Tm-baseline proof (fontmap `analyze()`, SA16 runs): r50 p72 baselines [90.74, 130.58, 170.30,
210.14, 249.86, 289.70] — EXACT vs Word p72 [90.74, 130.58, 170.30, 210.14, 249.86, 329.45…],
pitches 39.84, 39.72. r50 p47 baselines [90.62, 130.46, 170.18, 220.22, 269.90, 309.74…] vs
Word p47 [90.74, 130.58, 170.30, 220.22, 270.05, 309.77…] — first lines exactly 0.12 pt too high
(too low in top-origin), later lines exact. r49 (quantized, unsnapped) p47 first baseline 90.84,
p72 90.88; r47 p47 and p72 both 90.88 vs Word 90.74. So p47's chunk got δ = −0.22 where the
correct δ is −0.10; p72's got δ = −0.14, correct.

## Build C — f64 grid math + grid-phase gate: CLEAN WIN (r51, SHIPPED)

Fixes, both in `crates/layout/src/flow.rs`:

1. **f64 grid math with a 1e-9 epsilon** in `chunk_baseline_shift`: the floor is computed as
   `k = ((v − 0.02)/0.12 + 1e-9).floor()` in f64, so a baseline exactly on the grid floors to
   itself instead of one step low. p50 now snaps 90.86 → 90.74 (Word's value), not 90.62.
2. **Grid-phase gate on DROP**: `first_baseline_drops(pitch, asc, desc, vmod)` now also requires
   `vmod < 0.06` (vmod = the baseline's distance above its floor grid point). p47 (vmod 0.10)
   now takes the floor (90.74) instead of dropping (90.62); p72 (vmod 0.02) still drops.

The §29 test was extended to cover both: a p50 case (v = 90.86, exactly on the grid, must snap
to 90.74) and a p47 case (v = 90.84, same metrics, vmod 0.10, must snap to the floor 90.74, not
the drop 90.62), plus a `first_baseline_drops(..., vmod = 0.10)` → false assertion. The test's
expected floor is computed in f64 like the implementation — the old f32 `div_euclid` in the
test itself floored an exact-grid baseline one step low. Verified to FAIL without the fix
(stubbed `chunk_baseline_shift` to 0.0, test failed, implementation restored).

Release build 14m 40s, binary md5 `2869a2e16ca1c2b2884a59b968c19bd9`. Rendered r51: 100 pp,
md5 `d94975e5dcb0a798213ddf71dec60e8d`. Mean 0.9789 → **0.9817 (+0.0028 vs r47; +0.0021 vs r50)**,
median 0.9759 → 0.9791, min 0.9535 (p91, unchanged), pixdiff mean 1.699 → 1.477, bbox median
|dx| 0.13 pt, |dy| 0.08 pt. Pages ≥0.97: 90 → **99**. **Improved >0.002: 34 pages** [21, 22, 23,
28, 30, 31, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 47, 48, 49, 50, 51, 52, 56, 58, 60, 61,
62, 63, 64, 67, 68, 70, 75]. **Regressed >0.002: 0.** Signed dy (word-level, r51−Word median):
p47 −0.07 (was +0.04…+0.09), p72 −0.07, p50 −0.07 — the snap now lands within ~0.07 pt of Word
on the fixed pages. p91's signed dy is +0.14, unchanged — the snap does not reach it (below).

Checks: `cargo fmt --all --check` clean, `cargo clippy -p wordcraft-layout --all-targets
-- -D warnings` clean, `cargo xtask layers` OK (19 crates), layout suite **931 passed / 3 failed
/ 2 ignored** — the 3 failures are the pre-existing hyphenation failures
(`auto_hyphenation_breaks_long_words`, `fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`), identical to baseline. Fonts verified
present before the render (2 Simplified Arabic, 4 Carlito, 4 Times New Roman); reference md5s
unchanged (docx `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF `bc2d013b38c5b3504a7010d0cf948103`).

## Build D — place-time snap for table cells: WASH, REVERTED (r52)

**Why it was tried.** p82–p93 (the table pages) were EXACTLY unchanged in r51 (ΔSSIM 0.0000,
median |dy| 0.12–0.14), and p91's word-level dy (r51−r47) is 0.0 median — the snap never
reached the table cells. Root cause: a cell's lines are laid out inside a box (`layout_box`,
`BoxInput::cell`) before the table knows which page they land on, so the body flow's `emit`
snap never runs for them; `boxes.rs::push_para` creates their `Placed::Lines` with
`baseline_shift: 0.0`. (A first hypothesis — that cell paragraphs lack `w:bidi`, so the
`rp.bidi` gate fails — was checked and is WRONG for the data tables: tables 3–15 have all 422
cell paragraphs WITH `w:bidi`; only the front-matter index tables 0–2, 124 paragraphs, lack
it. The gate was widened to `rp.bidi || bidi_rtl` on that wrong premise and reverted with the
rest of Build D.)

**What was implemented.** In `table_flow.rs` `place_table`, the `place` closure (the single
funnel for in-flow rows, including splits and repeated headers) computed the shift at placement
from the absolute first baseline — same rule and gates as the body flow's snap — and set it on
each `Placed::Lines` item after `translate(x, y)`. (An E0503 borrow error on the first attempt:
`pb.web` was read inside the `pb.page()` borrow; fixed by hoisting `let web = pb.web` before
it.)

**Measured (r52, 100 pp, md5 `a7668541f898edfc8a788a3c84654dce`): mean 0.9817 (identical to r51),
median 0.9791 → 0.9797, min 0.9535 unchanged. Improved >0.002: 1 page (p4 +0.0039).
Regressed >0.002: 1 page (p100 −0.0026). Table pages p82–89 moved only +0.0005…+0.0014 and
their median |dy| stayed 0.12–0.14; p90–p93 and p91 exactly 0.0000.**

**Why it is a no-op for the tables.** The place-time snap DID run, but for an 11pt
single-spaced cell line the DROP rule does not fire: pitch ≈ 18.23 (pitch_mod 0.11 ✓), but
ascent ≈ 12.98 (asc_mod ≈ 0.02 — the band is the OPEN interval (0.02, 0.08)) and descent ≈ 5.26
(desc_mod ≈ 0.10 — outside (0.05, 0.09)). So the cells take the floor snap only (δ ≈ −0.02),
while Word's cell baselines sit a full grid step below the floor (r51 − Word = +0.14) — i.e.
Word DOES drop the cell lines, but the Round 28 DROP bands, fit to SA16 1.5× probes, exclude
them. Extending the bands needs a re-derivation from 11pt probes in Word 2013, not a guess.
**Reverted** per the round rule (a fix that regresses a page does not ship): the tree is back
at the r51 engine, verified by rebuilding — the release binary md5 is again
`2869a2e16ca1c2b2884a59b968c19bd9`, byte-identical to r51's. (A runtime restart interrupted the
first revert rebuild; the rebuild was re-run cleanly, 14m 05s.)

## p91 — root cause, still open

p91's text offset (+0.14 median, word-level r51−Word) is a paragraph-grid offset, NOT a
table-pitch drift: Word table 1 row tops 96.98, 120.50, 143.90, 167.42, 190.82, 214.34, 237.86
(pitches 23.52, 23.40, 23.52, 23.40, 23.52, 23.52 — multiples of 0.12) match WC r47's to ≤0.10
pt (measured with `~/workspace/r29-scratch/rowtops91.py`, `rowtops91b.py`; the first version
mixed up WC's top-origin Tm y with Word's bottom-origin — top = 792 − y for Word). The
per-line medDy bounces with no trend (+0.047…+0.230) and matches the body lines on the same
page. **Row-top quantization alone would move p91's text by ≤0.06 pt and is NOT the fix** — the
row tops already match. The fix is the DROP rule firing for the 11pt cell lines (above), which
needs its own probe round. The `band_b` bottom-border hold and the horizontal-rules overshoot
are untouched (Round 26/27 constraints).

## What remains

- **p91 (0.9535, worst page):** re-derive the DROP rule for 11pt single-spaced cell lines with
  synthetic probes in Word 2013 (same method as Round 28's probe28c, at 11pt single spacing),
  then apply the place-time snap (Build D's mechanism, kept as evidence in the r52 render) with
  the extended rule.
- **p25:** its first chunk needs the UPPER grid point (Word 98.9 = ceil of WC 98.88) — the
  probe28c UPPER outcome (2/24 points) is not cleanly separable from FLOOR; needs more probe
  points before a rule can be written.
- **10 pt Latin line-height mechanism** (Round 28, still open): TNR10/Carlito10 first baseline
  ~1.15–1.27 pt too low, pitch ~0.4–0.7 pt/line too tall, accumulating — do not apply a
  probe-derived fix blindly; thesis footnotes don't show it the same way.
- **Worst pages now: 91 (0.9535), 87 (0.9705), 88 (0.9709), 12 (0.9723), 89 (0.9724).** 99 of 100
  pages ≥0.97.
- Phase 15 save round-trip still unproven.

## Files

- Engine (committed): `crates/layout/src/flow.rs` (`chunk_baseline_shift` f64 + vmod gate,
  `first_baseline_drops` takes `vmod`), `crates/layout/src/tests.rs` (extended
  `chunk_first_baseline_snaps_to_the_grid`), plus the Build B infrastructure already in the
  tree (`crates/layout/src/placed.rs` `baseline_shift`, `crates/layout/src/display/lines.rs`,
  `crates/layout/src/display/page.rs`, `crates/layout/src/para/lines.rs` pitch quantization,
  split-site carries in `boxes.rs`, `table.rs`, `notes.rs`, `textbox.rs`, `hit.rs`).
  `git diff --stat`: 11 files, 249 insertions, 23 deletions. `table_flow.rs` is NOT modified
  (Build D reverted).
- Measurements: `fixes-round29/` — `sm-thesis-wordcraft-r49.pdf` (Build A),
  `sm-thesis-wordcraft-r50.pdf` (Build B), `sm-thesis-wordcraft-r51.pdf` (Build C, SHIPPED,
  md5 `d94975e5dcb0a798213ddf71dec60e8d`), `sm-thesis-wordcraft-r52.pdf` (Build D, reverted),
  `metrics.json`/`metrics.csv` (= r51), `metrics-r50.json`/`metrics-r50.csv`,
  `metrics-r51.json`/`metrics-r51.csv`, `metrics-r52.json`/`metrics-r52.csv`, `alignment.json`,
  `word/` + `wordcraft/` (r51 renders), `word-bbox.xml`, `wordcraft-bbox.xml`,
  `word-layout.txt`, `wordcraft-layout.txt`, `scripts/compute_metrics.py`.
- Scratch: `~/workspace/r29-scratch/` — `probe28c_first.py` (DROP/FLOOR/UPPER tabulation with
  anchor phase), `rowtops91.py`, `rowtops91b.py`, `signed_dy29.py`, `signed_dy51.py`,
  `lines_dy29.py`.
