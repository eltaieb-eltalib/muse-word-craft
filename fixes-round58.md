# Round 58: Word line-2 drop in 3-line item cells vs v3.1; [0.037,0.038] carve-out cross-document test; 0.30-tolerance re-runs — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no fix shipped, no
release build run (debug builds only, for the temporary anchor dump).**
All three steps end without a shippable fix:

1. **Line-2 drop — exactly 6 dropped 2nd lines, not 15+.** All are 3-line
   col-1 item-text cells in tbl234/237/240 r2/r3 (pp87–89), dy2 = −0.120
   exactly. v3.1 catches 6/6 but adds 109 false drops on k=1 lines (116 on
   all 149 non-first lines); full-rule exact on 11/149. The per-line layer
   would MOVE 138/149 lines, fix 6, and create **132 new regressions** —
   all four Likert pages would regress. **Do NOT implement.** A minimal
   pair (tbl231 r2 FLOOR vs tbl234/237/240 r2 DROP at identical
   vp/dvp/v_k/vmod02/phi/dec/bands) refutes any pure-vp rule; the only
   separator is the fitted conjunction (n_lines==3 AND vp<0.055), banked
   not shipped. **Correction to Round 57 §2.4:** the "20.88 first step in
   17/19 classes" is the phase-grid floor step, not a drop.
2. **Carve-out cross-document test — holds vacuously/weakly, NOT refuted,
   NOT shippable.** Thesis 0/14 drops in-window (all in-gate); doc2 0/3
   (all OUTSIDE the gate population, border-geometry verdict); POM **0
   cells in the window at all** (genuine vmod02 gap 0.035 → 0.039). The
   carve-out stays banked and incoherent (thesis drops at 0.034 and 0.039
   bracket the window); recorded as a candidate for a parent judgment call
   with the full counts, not adopted. **POM dump reconstructed** (571
   cells): the R46 dump's RTL gate was the reason the POM dump had 1 line;
   relaxing the *emission* gate (shift application stays RTL-gated)
   recovers all POM cells plus the SM LTR col-0 cells the old dump missed
   (tbl25 r6 'Abstract' now present, v=247.797119 = R57's WC Tm).
   **POM LTR cells do NOT follow the phase grid** (median Word−WC
   −0.217; 343/485 near −0.24) — the R49 LTR gap/2 mechanism, confirmed on
   a new document; phase-scale dec is invalid for POM cells.
3. **0.30-tolerance re-runs — (a) R50 cells-tm.csv: counts UNCHANGED, all
   370 rows byte-identical** (the wider matcher picks the same line
   everywhere). **(b) R51 phase fit: +9 cells recovered** (exactly the R57
   TOC rows), 3204 points, fine best 3135/3204 = 97.82%, cells 546/546;
   center, perfect region, boundaries and disagreement counts IDENTICAL.
   The phase fit is strengthened; no downstream conclusion changes.

No host incident this round: fonts verified present before measuring
(Simplified Arabic 2, Carlito 4, Times New Roman 4, Arial 4); PyMuPDF +
scikit-image present; VM confirmed DOWN (`pgrep qemu` empty) before every
build and never booted; no release build was run (debug builds only — the
on-disk release binary is untouched and still the true r62 binary);
`git status -- crates/` empty at round end (dump code reverted);
reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, r62
render 8a88b649…).

## 1. Word line-2 drop in 3-line item-text cells (`r58a_line2drop.py` → `r58a.out`, `cell_lines58.json`)

Method: per-line Word + WC baselines from raw Tm at 0.30 tolerance
(prediction wc_first + k·21.00; WC Tm residual max 0.030, 1/279 lines
>0.02; Word residual max 0.150); phase-scale step
n_k = round((Word_k − floor_phase(v_k))/0.12), origin 83.6 (0 differences
vs 83.5 on non-first lines); v_k = v + lines[k][0] (dump offsets,
top-based — see §2.4); features vmod/vp/phi/dvp/vmod02/bands/dec=n_0/la
(la = table-local lines above the cell within its table on the same page,
informational only — the 20.970 branch does not use la).

### 1.0 Enumeration — exactly 6 dropped 2nd lines

All 3-line col-1 item cells in tbl234 r2/r3 (p87), tbl237 r2/r3 (p88),
tbl240 r2/r3 (p89); dy2 = −0.120 exactly (dy_step +0.120); first lines
dec 0. Features: r2 cells vp 0.0387, dvp −0.0299, vmod 0.019, phi 0.02,
vmod02 0.019, la 2; r3 cells vp 0.0490, dvp −0.0299, vmod 0.029, phi 0.02,
vmod02 0.029, la 5; bands True, pitch 20.970, valign center.
Phase-step distribution over 149 non-first cell lines: {0: 121, +1: 22,
−1: 6}; engine steps {−1: 1, 0: 128, +1: 20}; k=1 lines 130 (n: 0:114,
+1:10, −1:6); k=2 lines 19 (n: 0:7, +1:12); 19 three-line cells total,
all col-1.

**Correction to Round 57 §2.4:** the "20.88 first step in 17/19 classes"
(R57b `number_pitch.json` stepsW) is the phase-grid floor step
(floor_ph(v_1)−floor_ph(v_0) ∈ {20.88, 21.00}), NOT a drop — R57
conflated raw step size with the grid decision. Only 6 have
n_1 = n_0 − 1. Verified on the trickiest case tbl234 r3 (steps [20.88,
21.15]): phase-boundary straddle (floor 242.30 → 263.21, diff 20.91) +
drop recovery (n −1 → +1) gives 20.91 + 0.24 = 21.15 exactly.

### 1.1 v3.1 on cells — catches 6/6, drowns in false drops

In-table 20.970 branch (vp<0.13) catches 6/6 dropped line-2s but adds
**109 false drops on k=1 lines (116 on all 149 non-first)**; non-tab
variant (dec=−1 vp<0.061, dec=0 vp<0.072): TP 6, FN 0, FP 12 on k=1.
Full-rule exact on non-first cell lines: **11/149**. Dropped-line vp
values {0.0387×3, 0.0490×3}; floored k=1 vp values <0.13 start at 0.0387
(the tbl231 r2 cells) — see minimal pair below.

**Minimal pair (refutes any pure-vp rule):** tbl231 r2 c1–c6 (p86,
2-line, vp 0.0387, dvp −0.0299, v_k 176.919, vmod02 0.019, dec 0) all
FLOOR, while tbl234/237/240 r2 c1 (identical vp/dvp/v_k/vmod02/phi/dec/
bands, 3-line) all DROP. Only table/page/n_lines differ. Within 3-line
col-1 alone, vp<0.055 separates 6/6 (floors start at vp 0.0593) — but the
conjunction (n_lines==3 AND vp<0.055) has FP 1 on k=2 lines (tbl231 r3
k=2, vp 0.0490, n=0), so TP 6 / FP 1 on all non-first lines (TP 6 / FP 0
on k=1 only). It is a fitted 2-feature conjunction on n=19 with no
mechanism — **banked, not shipped**, same class as the R54 lead and R57
carve-out.

### 1.2 Projection — NOT clean, do NOT implement

Per-line layer would MOVE 138/149 lines; only 6 land exactly (fixed),
**132 NEW regressions**; current engine already exact on 134/149. Per
page: p86 moved 26 / fixed 0 / newreg 26; p87 37/2/35; p88 37/2/35; p89
37/2/35; p93 1/0/1. All four Likert pages would regress; the ship rule
would certainly trigger if built. No build was run (none warranted).

Note: `r58a.out` mislabels one column — printed "n0_85" is actually the
k=1 line's n under origin 83.5, not line 0's; underlying
`cell_lines58.json` fields (n, n85 per line) are correct.

## 2. [0.037,0.038] no-drop carve-out cross-document test

### 2.0 Per-document confusion matrices (predicted no-drop = in-window cells; true drop = phase-dec −1, thesis/doc2 scale)

| document | cells | in-gate (pitch_mod>0.06) | in-window | drops in window | verdict |
|---|---|---|---|---|---|
| thesis (SM) | 488 | 488 | 14 (dec86 {0: 10, +1: 4}) | **0** | holds, incoherent |
| doc2 | 498 | 0 | 3 (vmod02 0.038, pitch 31.335, pitch_mod 0.015) | **0** (border geometry) | holds weakly, outside gate |
| POM | 571 | 79 | **0** | **0** (vacuous) | untested |

Thesis neighbourhood (pitch_mod>0.06): drops at vmod02 0.034 (5/5 cells
dec −1) and 0.039 (9/9 dec −1) bracket the window; floors at
0.032/0.033/0.035/0.042/0.045 (0 drops) — drop pattern is spiky, not
monotone; the carve-out stays incoherent on the thesis. Doc2: all 498
cells have pitch_mod ≤ 0.026 (pitches 31.335×401, 27.248×80, 18.733×12,
14.546×5), so ZERO doc2 cells are in the DROP-gate population; the 3
in-window cells are the col-1 item-text cells (4-line) of Tables 9/10/11
(tbl315 r2 c1 WC p86, tbl318 r2 c1 WC p88, tbl321 r2 c1 WC p90), Word
pp84/87/90. DROP EXCLUDED for all three via border geometry: item
first-line span baseline Word_first = 172.58; row-2 top border rect
[149.90, 150.62]; v_word = border + top margin 3.0 + SA hhea asc @16pt
(2416/2048×16 = 18.875) ∈ [171.775, 172.495]; a drop needs v_word ≥
172.70 (0.205 short — the row boundary would have to sit 0.2 pt below
the drawn border rect). Supporting: Word's own line pitch in these cells
is 30.48, matching hhea (18.875+7.648)×1.15 = 30.50, NOT the engine's
31.335 — Word uses hhea asc 18.875. Grid-consistent dec is +1 under the
boundary-at-rect-bottom reading; the floor-vs-ceil distinction is NOT
resolved, but it does not affect the verdict (both are non-drops).
Doc2 matching pitfalls established: the dump came from the R51 render
`doc2-r51-dump.pdf` (108 pp), NOT the R46 `wc2.pdf` (99 pp) —
`wc-tm2.json` does not align with dump pages; Tm-multiset overlap for
page identification fails (overlaps 1–3 lines, meaningless); the R46
WC→Word page mapping (+8 in appendix) applies to the 99-pp render only.
Correct route used: content matching via PyMuPDF spans.

POM: vmod02 has a genuine gap at the window (0.035 → 0.039; 3 cells at
0.035, 12 at 0.039, none at 0.037/0.038), so the window is empty by the
dump's v alone — not a matching artifact. Window-adjacent cells show the
systematic LTR offset, not drops: 0.035 cells tm_diff −0.225; 0.039 cells
tm_diff −0.199…−0.279 (see §2.2).

**Verdict:** the carve-out is NOT refuted cross-document (0 drops in the
window on all three documents, as the task's condition requires), but it
is NOT confirmed either: doc2's 3 cells are outside the gate population
and POM contributes 0 cells. It stays banked as a candidate for a parent
judgment call — and the thesis incoherence (drops bracketing the window
on both sides) is itself the argument against adopting it. **No engine
change.**

### 2.1 POM dump reconstruction — the R46 dump's RTL gate

`pom-dump.log` had 1 ANCHOR-CELL line because the dump emission sat
inside the RTL-gated shift block (`para.rp.bidi || para.bidi_rtl`) in
`table_flow.rs` `place`. POM is LTR English, so nothing emitted. Fix
(temporary, reverted before commit): move the bidi condition from the
outer emission gate into the inner shift-*application* if; the emission
runs for every Lines item whose first line carries no inline object.
Validation on SM (debug build): render md5 byte-identical to r62
(`8a88b649…`, 100 pp); new dump is a superset of the old — **0 of 976 old
lines missing**, 120 extra lines, all LTR col-0 cells in the TOC tables
(25/27/29) the old dump missed. tbl25 r6 (Latin 'Abstract') is now
present (v=247.797119 — exactly R57's WC Tm 247.797, unquantized).
POM render: 48 pp, md5 `1b424195…` (differs from R51's `61caba25…` only
because the R51 render embedded Liberation Serif where this render
embeds real Times New Roman — content streams byte-identical on all 48
pages, 70,502 chars; see host notes). POM dump: **571 lines, 19 tables**
(blocks 0, 28, 31, 224, 230, 233, 236, 242, 245, 248, 254, 257, 260,
266, 272, 278, 282, 286, 292), pages 1, 5, 6, 25–36; dedupe is a no-op
(571 raw → 571, unlike SM's exact 2× duplication — the SM doubling is
an artifact of the original dump, unexplained, and does not affect any
analysis).

POM pipeline (`r58e_pomcarve.py` → `r58e.out`, `pom_carve58.json`):
WC first baseline from the WC render Tm at 0.30 (NOT v+shift — for LTR
cells the dump's shift is hypothetical, never applied); Word first from
the Word PDF Tm re-extracted at 3 decimals at 0.30 (cross-checked 0/1414
mismatches vs R47 `word-tm3.json` within 0.015); phase dec via
step_of(Word_first − floor_phase(v)), origins 83.6/83.5 (identical
results). WC Tm matched 561/571 (max |wc−v| 0.099); Word Tm matched
485/571.

### 2.2 POM LTR cells do NOT follow the phase grid

Matched tm_diff (Word−WC): median −0.217, mean −0.189; 343/485 near
−0.24, 69 near 0.00; 76 non-empty cells unmatched at 0.30 because the
systematic offset reaches −0.36 (e.g. tbl28 r2 'Dedication': WC 138.739,
Word 138.38, diff −0.359). Phase dec: {0: 44, −1: 254, +1: 34,
None: 239} — the 239 None are 86 unmatched + 153 matched-but-off-grid.
The 254 "dec −1" are the LTR offset misread through the phase grid, NOT
Word drop decisions. This is the R49 LTR mechanism (Word LTR first
baseline = hhea_asc + gap/2, below WC's) confirmed on a new document:
TNR gap 87/2048 predicts ≈0.25–0.30 pt at these sizes, matching the
observed −0.20…−0.36. **Durable rule: phase-scale dec is valid only for
RTL (Arabic) cells; do not apply it to LTR cells.** (R51's "phase
CONFIRMED on POM 99.41%" was body lines, not cells.) All POM cells are
vAlign top; pitches 12.649×324, 11.499×78, 10.349×130, 16.099×38,
21.543×1; n_lines 1×501, 2×33, 3×11, 4×12, 5×6, 6×8.

### 2.3 Dump-format findings (from the SM validation diff)

Three discrepancies between the reconstructed dump and the R46 dump,
all understood, two fixed, one documented:

- **page:** the old dump's page is the PHYSICAL 1-based PDF page;
  `pb.number` is the PRINTED number, which trails the physical page
  across section restarts (SM: 13 pages by Chapter 4 — tbl231 old p86
  vs printed 72). Fixed: emit `pb.pages.len()`.
- **row_top:** the old dump's row_top is the FIRST LINE's top
  (v − asc), proven 976/976 — NOT the true row top (this is also why
  R54 withdrew the space-before placement difference). Fixed: emit the
  Lines item's y.
- **lines offsets:** the old dump's offsets are TOP-based (line top −
  first line top = k×pitch: [0, 20.97, 41.94] for 3-line cells), NOT
  baseline-based ([0, 21.00, 42.00]). For cell paragraphs the baseline
  step (21.00) exceeds the pitch (20.97) by 0.03, because the second
  line's (baseline−top) is 0.03 larger than the first's. Fixed: emit
  top-based offsets, matching every prior round's per-line data
  (lines45.json, v3.1). Consequence: all R44–R58 per-line features
  inherit the top-based convention; under the baseline convention the
  §1 vp numbers would all shift +0.03 with separations preserved, and
  the carve-out (first-line only) is unaffected. The WC render's Tm
  baselines are 21.00 apart (r58a residual ≤0.030) — the render, not the
  dump, is the truth for per-line WC baselines.
- **left/right (documented, NOT fixed):** the old dump emitted [0,
  width−10.8] (the cell's text-area width; 10.8 = 2×108 twips default
  cell margins), constant per (table, col); the reconstruction emits the
  Cell rect [cell_x, cell_x+width]. No analysis consumes left/right
  (carve-out, phase fit, line-2 all use v/pitch/page/path/lines), so the
  honest current geometry is kept and the difference recorded here.

## 3. 0.30-tolerance re-runs

### 3a. R50 cells-tm.csv at 0.30 (`r58b_rawtm30.py` → `r58b.out`, `cells-r62-tm30.json`)

**Counts UNCHANGED, all 370 rows byte-identical in tm_diff/tm_dec:**
thesis FLOOR 151 / DROP 0 / CEIL 0 / OTHER 153; probes FLOOR 46 /
DROP 2 / CEIL 13 / OTHER 5. Reason: every row's nearest Tm was already
within 0.15, so the wider matcher picks the same line. The R57
tolerance lesson applies to the full 488-cell dump (TOC rows), NOT to
cells-tm.csv. No downstream R50 conclusion changes. (Pre-existing: max
|wc_tm_diff| 0.360, 8 thesis rows >0.02 — same in the 0.15 run. An
initial sed also widened the CEIL classify band to 0.30 by accident and
was reverted before the final run.)

### 3b. R51 phase fit at 0.30 (`r58c_phase30.py` → `r58c.out`, `phase30.json`)

Baseline reproduced first via `r51e_finefit.py` → `r51e-baseline.out`
(3195 points, fine best 3126/3195 = 97.81%, cells 537/537, doc2
1332/1394, POM 1257/1264, center (83.83, 167.41), perfect region 270
pts, 83.44–84.10 / 167.30–167.56, boundaries 251.24/418.68/586.11,
disagreements 69 at center / 70 at (83.5,167.5)). Re-run: **9 cells
recovered at 0.30** (exactly the R57 TOC rows: tbl25 r8/r12/r16/r20/r33/
r37/r41, tbl27 r8/r12, all col 1, tm_diff +0.15/+0.17/+0.20 = 0.12+δ);
points 3195 → 3204; fine best **3135/3204 (97.82%)** — all 9 new points
score correctly; cells **546/546**; doc2/POM unchanged; perfect region,
center, boundaries, and disagreement counts (69/70) IDENTICAL. The phase
fit is strengthened; no downstream conclusion changes. (phase_obs is
invariant under ±0.12 shifts, so 0.12+δ rows carry the same phase as δ
rows — expected.)

## 4. Root causes per page (measured evidence)

- **p91 (0.9632 @150, 0.9712 @300) — item-cell first lines (Tables 11/12
  heading area) + paren-font residual.** The paren residual is a
  font-substitution residual with NO layout fix (Word Arial `(` 12.31 pt
  vs Liberation Sans 10.32 pt; digits match exactly). R58 adds: p91 has
  no dropped line-2s and is untouched by the per-line projection (no p91
  lines in §1.2); the rule moves 0 lines there — the gap is likely the
  number-cell pitch effect (Word 18.00 vs WC 15.44), untouched by this
  rule. Worst page, unchanged.
- **p87 (0.9735) / p88 (0.9740) / p89 (0.9756) — Likert table pages; the
  6 dropped line-2s live here (2 per page), and the per-line layer would
  fix 2 per page at the cost of 35 new regressions per page.** r62's
  cell baselines are already exact on the moved lines — residual is
  center-cell placement at vmod ~0.09–0.12 (Word floors where the probe
  rule ceils) + number pitch. The minimal pair (§1.1) shows no pure-vp
  rule can separate the drops.
- **p12 (0.9723) — dec=+1 CEILs; blk35 unreachable by every tested gate
  (bold 39.902, vmod 0.037).** Unchanged by R58.
- **p78 (0.9848) — blk191 inseparable R1 FP** (also in R1's FP list;
  the blk191/192 pair defeats any threshold CEIL branch). Unchanged.
- **p95 (0.9809) — blk272 lost true DROP.** Unchanged.

## 5. Before / after SSIM (unchanged by construction — measurement-only, engine untouched)

| | 150 dpi | 300 dpi | pages | min |
|---|---|---|---|---|
| r62 before (Round 48 baseline) | 0.9822 | 0.9829 | 100 | 0.9632 (p91) |
| r62 after Round 58 | 0.9822 | 0.9829 | 100 | 0.9632 (p91) |
| pages regressing >0.002 @150 | — | — | **0** | — |

No SSIM re-measurement was run (no engine file touched, no variant
built); the numbers are the r48 r62 baselines by construction. Page
count stays 100 pp; 0 pages regressed; no new overall SSIM / drift.

## 6. What remains / next step

- The line-2 drop has no clean rule: the only separator is the fitted
  (n_lines==3 AND vp<0.055) conjunction on n=19 (TP 6 / FP 1) with no
  mechanism. A probe Word run could test whether the drop is a property
  of 3-line center cells as such (probe51ceil-style: 3-line vs 2-line
  item cells at matched vp) — needs a separate coordinator + the user's
  fresh plain-words confirmation; NOT run in this round.
- The carve-out stays banked: thesis-incoherent, doc2-out-of-gate,
  POM-empty. A parent judgment call is the only path to adopting it, and
  the evidence argues against.
- The POM LTR-cell offset (median −0.217) is now measured on 571 cells:
  the R49 gap/2 LTR mechanism is the live lead for LTR first baselines.
  A clean LTR first-baseline rule (gap/2 − bold correction, R49's
  259/313 Tm-exact full rule) remains banked, not 0-error.
- The dump reconstruction is validated and reverted; the next round
  needing cell features re-adds it the same way (temporary, validate
  byte-identical on SM, revert before commit). Durable findings for that
  re-add: page = `pb.pages.len()`, row_top = item y, lines offsets
  top-based, emission NOT RTL-gated (shift application stays gated),
  left/right = Cell rect (old dump's [0, width−10.8] not reproduced).

## 7. Host notes

- Debug builds only this round (3× `cargo build -p wordcraft-cli`,
  ~35–42 s each; the killed release-build attempt failed at compile
  before linking, so the on-disk release binary is untouched). One
  compile error hit twice (E0502): the dump's `&mut it` borrow conflicts
  with `&it` borrows used after it — fixed by copying every needed value
  into owned locals before the `&mut` (same pattern R51's probe dump
  needed for `pb.number`, which is also why `page_no` is hoisted before
  `pb.page()`).
- POM render md5 differs from R51's (`1b424195…` vs `61caba25…`) because
  the R51 render embedded Liberation Serif where this render embeds real
  Times New Roman — the R51 render predates the current font install
  state. Content streams byte-identical on all 48 pages; the R51 render
  is the stale-font one, this round's is the faithful one.
- Scratch: `~/workspace/r58-scratch/` (NOT committed per §35):
  `r58a_line2drop.py`, `r58a.out`, `cell_lines58.json`, `r58b_rawtm30.py`,
  `r58b.out`, `cells-r62-tm30.json`, `r58c_phase30.py`, `r58c.out`,
  `phase30.json`, `r51e-baseline.out`, `r58d_carveout.py`, `r58d.out`,
  `thesis_carve58.json`, `doc2_carve58.json`, `r58d2_doc2match.py`,
  `r58d2.out`, `doc2_pagemap58.json`, `r58d3_doc2dec.py`, `r58d3.out`,
  `r58e_pomcarve.py`, `r58e.out`, `pom_carve58.json`, `sm-dump58.log`,
  `sm-r58-dump.pdf`, `pom-dump58.log`, `pom-r58-dump.pdf`.
