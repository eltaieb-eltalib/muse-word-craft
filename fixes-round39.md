# Round 39 — Phase model SOLVED (269/269 chunk phases, jump positions pinned); Group-B 20.970 discriminator still absent; R1 FPs / +2s inseparable — measurement-only, no engine fix

**Date:** 2026-12-06. **Scope:** host-side only — NO VM work, NO guest scripts, NO
Win7 VM boot (probe34 Word run still blocked, awaiting the user's plain-words
go-ahead via the parent). **No engine code changed; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Scratch: `~/workspace/r39-scratch/` (`all_lines.py`, `all_lines2.py`,
`wobble.py`, `task1d.py`, `task1e.py`, `task1f.py`, `task2.py`, `task2b.py`,
`task2c.py`, `task3.py`, `verify.py`, `features39.json`).
Fonts verified present at the start of the round (Simplified Arabic 2 faces,
Carlito 4, Times New Roman 4 in `fc-list`) — no reinstall needed this round.

## 0. Headline

The phase model — the open problem since round 36 — is **solved**. The bug
was the per-page origin: rounds 36–38 accumulated height from each page's
first baseline, which resets the accumulation on pages whose first line sits
far down the page (divider p24, chart pages p83–85). The jumps fire at
**fixed absolute heights on the page** instead:

- **phase(v) = 0.02 + jump sizes at y = 251.00, 418.53, 586.05** (sizes cycle
  +0.03 / +0.02 / +0.03), i.e. origin **83.5**, **T = 167.5**.
- Chunk-first-line phase: **269/269 correct** (vs 257/269 for the old
  first-baseline origin, T = 163.5). All body baselines on all 100 pages:
  **1041/1041 correct**. Jump positions fall inside tight empirical
  intervals: J1 ∈ (250.70, 251.21], J2 ∈ (418.49, 419.23],
  J3 ∈ (585.91, 586.30].
- Pipeline with the solved phase (phase + R1 + DROP φ-gate):
  **114 → 237/275 first baselines exact, 134 improved, 18 regressed**
  (round 38 benchmark: 227/275, 18 regressed) — **+10 exact, same
  regressions**. p82/83/84/86/87/88/89/91/93 go fully exact on body chunks.
- The phase model is **ready to ship the moment the discriminators resolve**:
  it is a pure input fix (replace the constant phase 0.02 in
  `chunk_baseline_shift` with phase(y) from absolute y). It does NOT ship
  this round: the phase-only variant still regresses 47 chunks, and the full
  pipeline still regresses 18 — the remaining blockers are purely the
  ceiling / DROP discriminators (§2–§3), where **no clean separator exists**.

## 1. Task 1 — height accumulation over ALL page lines: the origin was the bug

### 1a. What was tested

Four accumulation/origin variants, scored two ways: (A) transition-index
fit over all Word baselines on p12–85 (phase11-style); (B) chunk-first-line
phase accuracy on the 269 chunks with a known Word phase (the
engine-relevant score — the engine applies one phase per chunk).

| variant | (A) transition pages exact | (B) chunk phases exact |
|---|---|---|
| first baseline, T = 163.5 (rounds 36–38) | 68/74 | 256–257/269 |
| first line top, best T | 37/74 | 256/269 |
| margin 72, T = 171.5 | 29/74 | 265/269 |
| **fixed origin 83.5, T = 167.5** | — (see §1c) | **269/269** |

The 2-D scan (origin 70–100 × T 160–178) found a ridge:
(84, 167), (85, 166), (86, 165) all give 269/269. The ridge is the
degeneracy origin + T ≈ 251 (the first jump position); the three points
differ only in the 2nd/3rd jump positions, which no chunk first-line
separates. Scoring on **all** Word baselines breaks the tie:
(83.5, 167.5) is best — **1417/1432** clustered baselines (vs 1415 for
(84, 167), 1411 for (85, 166)) — and its jump positions sit inside all
three tight intervals (§0). The remaining 15 misses are all one
measurement artifact (§1d), not model errors.

Why the fixed origin works where the per-page origin failed: on a normal
page the first baseline is ≈ 84.98, so the two models nearly coincide
(origin 83.5 ≈ first baseline − 1.5). On p24 (divider, first line 295.61)
and p83–85 (chart + caption, first body line 291.29) the per-page origin
reset the accumulation to zero and lost the jump that had already fired in
the empty/chart region above. The fixed origin counts that region — the
accumulation runs from the page top, over **everything** on the page
(body lines, table rows, figures, spacing), exactly as the round-38 lead
predicted. A margin-72 origin (T = 171.5) was the stepping stone that
proved the point (265/269, fixing p83–85 and p24) before the 2-D scan
found the exact ridge.

### 1b. The BAD pages — all fixed

- **p24 (divider, vertically centred):** predicted phases
  [0.05, 0.05, 0.05, 0.07, 0.07, 0.07] = observed, all 6 lines. The old
  model predicted [0.02 × 4, 0.05 × 2]. (p24 has no decision chunks — its
  tm_table rows are unmatched, because the rendered baselines sit ~190 pt
  below the ideal v — the vertical-centring offset. The phase check here
  uses Word's own baselines directly.)
- **p82:** predicted transitions [5, 7, 13] = observed [5, 7, 13]. The
  2nd transition (one line late after the table in the old model, which
  predicted [5, 6, 13]) is fixed; chunk phases 4/4 correct. The jump at
  index 5 fires across the 181.82 → 397.61 figure gap (the chart region
  counts, as on p83–85).
- **p83 / p84 / p85:** 0 chunk-phase misses (old model: 3/3, 3/3, 4/4
  wrong). The first body line (caption, 291.29) is already at phase 0.05
  because the chart above it (~190 pt tall) consumed more than one T.
  The Word-only baselines at 274.25 (p83/84/85), 397.61 (p82), 420.91
  (p90) are chart-text lines (identified via `pdftotext -bbox`: they sit
  just above the figure captions, with no WC counterpart) — they are the
  visible trace of the chart region the accumulation counts.
- **p86–89 (table pages):** the staircase jumps ARE predicted —
  [12, 24, 34] vs the observed +0.03/+0.02 jumps at 12, 25, 34 (the 2nd
  jump lands one line late in Word on p87–89: pred 24, obs 25) and
  [12, 24] vs obs +0.03 at 12, +0.04 at 25 on p86. The other 6 apparent
  "transitions" per page are not transitions at all (§1d). p90 is exact
  ([6, 13] = obs). p91's staircase jumps are at 7, 14, 22 (pred) vs obs
  +0.03 at 7, +0.02 at 14, +0.03 at 20, then the §1d artifact cluster.

### 1c. A note on the transition-index score

With the fixed origin, the transition-index fit (A) is NOT the right
score: a jump that fires before the page's first line (p24, p83–85) is
counted as a "transition at index 1" by the phase11 loop, so p24 scores
pred [1, 3] vs obs [3] even though every phase is exactly right. The
chunk-first-line phase accuracy (B) and the all-baselines phase accuracy
are the scores that matter for the engine, and both are exact (modulo §1d).

### 1d. The table-page "wobbles" are a tm_extract clustering artifact — proven

On p86–89 the phase sequence appeared to wobble ±0.02–0.03 on isolated
cell lines (e.g. p87: 307.71 at 0.03 vs neighbours at 0.05). Raw
(unclustered) Tm values show each such line is **two distinct baselines
0.12 pt apart** that `tm_extract` (0.5 pt clustering) averaged into one
phantom baseline — e.g. p87: 307.61 ×1 + 307.73 ×6 → mean 307.71 (phase
0.03), while the true baselines sit at 0.01 and 0.05 (the 0.05 one is the
staircase phase). The pairs are an Arabic column line and a numbers-column
line sharing a row (confirmed via `pdftotext -bbox`: the LOW baselines
carry both Arabic text and Latin digits at the same yMin). The same
artifact explains p91's late-line anomalies: 562.39 + 562.63 → 562.42,
609.34 + 609.58 → 609.37, 656.26 + 656.50, 703.296 + 703.536 — the true
main baselines are at phases 0.07, 0.07, 0.10, 0.10, matching the model
(J3 = 586.05 sits between 585.91 and 609.34, exactly as required).

**Data-quality check (important for §2–§3):** for all 275 decision chunks,
the raw Word Tm values at the chunk's first line are all identical —
**0/275 chunks have an ambiguous first line**. The clustering artifact
affects only multi-column table lines, never body-chunk first baselines,
so every decision in rounds 37–39 stands.

### 1e. Pipeline with the solved phase — 237/275, 18 regressed

Phase + R1 + DROP φ-gate (39.785), first baselines, n = 275:

| variant | exact | improved | regressed |
|---|---|---|---|
| current engine (r61) | 114 | — | — |
| solved phase only | 182 | 89 | 47 |
| solved phase + R1 | 228 | 125 | 27 |
| **solved phase + R1 + φ-gate** | **237** | **134** | **18** |
| round-38 pipeline (old phi) | 227 | 125 | 18 |

The 18 regressions (vs round 38's 18): blk265 is FIXED (correct phase
0.02 now), but **blk229 (p85) newly regresses** — a Group-B false DROP
exposed by the now-correct phase 0.07. The rest are unchanged: 5 R1
false-positive floors (blk1, blk44, blk191, blk247, blk267), 5 non-bold
ceiling misses (blk38, blk39, blk187, blk194, blk206), 6 pitch-20.970
false DROPs (blk260, blk274/275/276/278/279 — now 7 with blk229), 1 gate
casualty (blk57). Per page: fully exact now — p14, p16–23, p25–28, p32,
p35, p38, p41, p43–45, p47, p50, p53, p55, p57, p59, p60, p63, p68, p71,
p73, p82, p83, p84, p86, p87, p88, p89, p91, p93; worst — p95 (7/13,
6 regressed), p77 (2/8), p78 (2/8), p12 (3/6).

## 2. Task 2 — Group-B pitch-20.970 discriminator: NO clean separator

At the solved phase the DROP rule fires on 27 pitch-20.970 chunks: **16
true drops, 11 false drops** (blk229 newly false). All 27 share
**identical** metrics (asc_mod 0.017, desc_mod 0.098), are all first
chunks (l0 = 0), all justified — finer remainders (0.001 resolution)
cannot separate them, because there is nothing to separate: the values
are literally equal.

### 2a. Confusion matrices (firers only, n = 27)

| feature | split | result |
|---|---|---|
| table above on page | True → DROP | **9 true / 0 false** (one-sided); False → 7 true / 11 false |
| prev block is a table | tbl → DROP | 5 true / 0 false |
| lines since table | 0/2/3/7/9 → DROP | 9 true / 0 false |
| chunk_idx (index among page body chunks) | ≤ 3.5 | err 5 (TP 15, FP 4, FN 1) — best single |
| gap (ideal gap to prev chunk) | ≥ 7.0 | err 7 |
| vmod02 | ≤ 0.0655 | err 8 |
| vmod (new phi) | ≤ 0.045 | err 9 |
| n_lines_chunk / para lines | ≥ 2 | err 8 |
| sb / sa / jc / centered / keepNext / prev_type / next_type | — | no split (overlap everywhere) |
| is_first_chunk / is_continuation / l0 | — | all 27 identical (True/False/0) |

Best pair (exhaustive search over ~40 single predicates × AND/OR):
**prev_centered OR prev_vmod ≥ 0.092, err 3.** Best triple: err 1
((chunk_idx ≤ 1.5 OR gap_since_table ≥ 12.977) OR prev_vmod ≥ 0.092).
**None of these ships:** `prev_vmod` (the previous chunk's remainder) and
`chunk_idx` have no plausible mechanism — a chunk's DROP cannot depend on
its predecessor's remainder or its ordinal among the page's paragraphs —
and on 27 points they are overfitting. The only mechanism-plausible
partial is `table_above_page` (9/16 true, 0 false): a table above on the
page is sufficient but not necessary for a DROP.

### 2b. The carry hypothesis — tested and REFUTED

Mechanistic idea: Word lays lines out sequentially, so a chunk's first
baseline inherits the previous chunk's placed shift
(carry = floor_phi(v + prev_shift)). Result on 193 chunks with a previous
chunk on the page: **carry floor exact 68/193 vs independent floor 113/193**.
On the 83 chunks where they disagree, carry is right **1** time,
independent right **46** times. Chunks are floored independently — the
engine's per-chunk model is correct, and the carry cannot explain the
20.970 split (it agrees with the independent floor on all 27 firers
except blk252/253, where it is one step lower and wrong).

### 2c. Near-identical pairs (why this is hard)

- blk252 (true, heading, sb 14, phi 0.05, vmod 0.020, table above) vs
  blk228 (false, heading, sb 14, phi 0.05, vmod 0.001, no table) — only
  the table separates them.
- blk253 (true, v 419.95, 1.42 pt past jump J2) vs blk261 (false,
  v 420.55, 2.02 pt past J2) — same position relative to the jump.
- p95 bullets: blk270/272 (true, chunk_idx 3/5) vs blk274/275/276/278/279
  (false, chunk_idx 7/8/9/10/11) — early-vs-late on the page is the only
  signal, and blk229 (false, idx 3) breaks it.
**Conclusion: no Group-B discriminator exists in this data.** The
discriminator, if any, needs a probe: a body-20.970 document varying the
preceding context (table above vs not, early vs late on the page) with
the probe34 design. The thesis data alone cannot settle it.

## 3. Task 3 — the 5 R1 false positives + the +2 mechanism

### 3a. R1 under the solved phase: TP 51, FP 9, FN 13 (round 38: 49/9/15)

The 5 dec = 0 false positives (blk1, blk44, blk191, blk247, blk267) are
**indistinguishable from the 51 true ceilings on every measured feature**:
phi 0.02–0.10 (TPs 0.02–0.10), vmod 0.042–0.110 (TPs 0.037–0.117), vmod02
0.006–0.091 (TPs 0.001–0.119), lines_above 0–16 (TPs 0–17), chunk_idx
0–7 (TPs 0–8), sb 0/14 (TPs 0–18), first_sz 32/36/40 (TPs ≤ 32),
n_lines 1–3 (TPs 1–3), pitch 20.97–39.785 (TPs 18.4–39.902), gap
−1…78.9 (TPs −3.3…18). The other 4 FPs are the +2 chunks (blk4, blk10,
blk184, blk186) — R1 moves them one step toward Word, a beneficial
error. The 13 FNs are the 9 non-bold ceilings + 4 bold ceilings
(blk180, blk183, blk188, blk190, blk194, blk196, blk203, blk206 and the
p12 trio blk37/38/39). **R1 cannot be repaired by feature tweaks in this
data.**

### 3b. The 6 dec=+2 bold headings — still unexplained, one new characterisation

Under the full pipeline: 4/6 improve by one step (new_dy −0.12: blk4,
blk10, blk184, blk186 — all R1 firers), 2/6 unchanged (blk182 −0.24:
phi 0.02 and lines_above 2, so R1's clause fails; blk193 −0.24: vmod
0.024 < 0.0325, so R1 fails). None becomes exact, none regresses.
Same-metric cohort (bold, desc_mod ∈ [0.04, 0.05), first_sz 32, n = 77):
39 ceiling / 32 floor / 6 +2. The +2s are pitch 26.602 (2/2 — but n = 2)
and 30.592 (4, vs 5 ceilings + 1 floor at the same pitch on the same
pages p77/78: blk180/181/188/190/192 are +1, blk191 is 0). No feature
separates them: sb/sa (all 0), keepNext (3 T / 3 F vs 55 T / 16 F),
at_top (all False), chunk_idx (2–7, overlapping), lines_above (2–16,
overlapping), jc/pstyle/prev/next (all overlapping), vmod (0.024–0.110
vs 0.001–0.098 for the same-page +1s — blk186 +2 at vmod 0.046 vs blk181
+1 at 0.047).

New characterisation: a +2 is exactly consistent with **Word's ideal first
baseline being +0.24 pt (= 2 grid steps) above WC's** for that chunk —
floor(v + 0.24) = floor(v) + 0.24 always, so the +2 is a spacing/leading
difference, not a grid decision. But no feature in the table identifies
which chunks get the +0.24 (the candidates — heading level, space_before,
keepNext chain position, page-top position — all overlap with the +1/0
chunks). The +2 mechanism remains unknown, pending the same probe as §2
(a heading probe varying keepNext/position would separate the candidates).

## 4. Root cause per worst page (updated evidence)

- **p91 (0.9626):** body chunks fully exact under the pipeline (5/5 —
  blk252/253 drops, blk254 caption ceiling, blk251/249 exact). What
  remains is the known non-layout residual (Table 12 "(…)" font
  substitution — Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; para
  698) plus the §1d measurement artifacts (562.42/609.37/656.29/703.33 are
  clustered means, not real baselines). No engine change shipped, so the
  measured SSIM is unchanged.
- **p87 (0.9712), p88 (0.9717), p89 (0.9724):** body chunks fully exact
  under the pipeline (2/2 each); the post-table "يتضح" paragraphs are true
  drops at the solved phase. Their cell-line "wobbles" are §1d artifacts,
  not layout errors.
- **p12 (0.9723):** 3/6 under the pipeline — blk35 fixed exactly by R1,
  blk34/36 exact, blk37 improved (−0.15 → −0.12) but not exact, blk38/39
  still regress (non-bold ceilings, §3a). p12 is now isolated to its three
  non-bold ceilings (pitch 26.523, desc_mod 0.088).
- **p95 (new worst under the pipeline, 7/13):** 6 regressions — five
  Group-B false DROPs (blk274/275/276/278/279) + one R1 FP (blk267). The
  Group-B discriminator is now the single biggest blocker (6 of the 18
  regressions sit on this one page).
- **p77/p78 (2/8 each):** the +2 headings (blk182/184/186/193) and the
  non-bold ceilings (blk183/187/194) — the ceiling/+2 families.

## 5. What remains / next step

1. **User go-ahead → probe34 guest run → `probe34_readout.py`.** Still
   blocked (rounds 34–35). It settles the DROP/floor discriminator (§A/B)
   and 10 pt Latin (§C). Two more probes are now specified and needed —
   the thesis data cannot separate them: (a) a **body-20.970 probe**
   (DROP vs floor on the p95-bullet pattern, varying table-above and
   early/late position); (b) a **ceiling probe** (vmod sweep on bold 39.902
   at fixed phase, plus the +2 heading pattern: keepNext chains vs
   isolated headings on chapter-start pages).
2. **Ship the phase model together with the discriminators:** the phase
   input to `chunk_baseline_shift` becomes phase(y) with origin 83.5,
   T = 167.5, jump sizes +0.03/+0.02/+0.03 at y = 251.00/418.53/586.05
   (repeat the cycle for further jumps). It must ship with R1 (or its
   successor) and the DROP φ-gate, because the phase alone regresses 47
   chunks and the full pipeline still regresses 18 — all in the three
   families of §2–§3 (5 R1 FPs, 5 non-bold ceiling misses, 7× 20.970
   false DROPs, blk57 gate casualty).
3. Then: release build (never while the VM is up), re-render the thesis,
   re-measure with the Phase 11 method, verify 100 pp and no regressions.

## Checks run

- Reference md5s verified unchanged at the end of the round:
  `thesis-final-v3.docx` 99c2d9b97ebc6b7bc10b082fdbb3badb;
  `thesis-final-v3-gridfix.pdf` bc2d013b38c5b3504a7010d0cf948103.
- Fonts verified present at the start of the round (Simplified Arabic 2
  faces, Carlito 4, Times New Roman 4 in `fc-list`); no reinstall needed.
- No engine code changed, so no rebuild / re-render was run (the r61 render
  in `~/workspace/r34-scratch/sm-thesis-debug.pdf` is the measurement
  baseline; **SSIM mean 0.9821, 100 pp, 0 improved / 0 regressed — unchanged**);
  no repo checks re-run (no code touched). The Win7 VM stayed down
  throughout (no QEMU process). No GitHub push (parent handles pushes). No
  scratch files committed (§35). No guest script contents re-emitted.
