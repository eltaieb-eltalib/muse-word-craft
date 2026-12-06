# Round 45: tm_match off-by-one FIXED, decision data rebuilt (1088 lines) — step-quantization model tested and REFUTED as a general rule — measurement-only, NO engine change

**Date:** 2026-12-06. **Engine state:** r61 (commit `de92185`) stands unchanged.
**Report:** `fixes-round45.md`. **Scripts:** `fixes-round45/scripts/r45a.py`–`r45h.py`
(scratch copies + outputs in `~/workspace/r45-scratch/`).
**No engine code changed, no re-render, no new SSIM:** no step variant meets
the round gate (see §5), so per the round rule this is measurement-only. r61
numbers stand: SSIM mean **0.9821 @150 dpi / 0.9829 @300 dpi**, median 0.9804,
min 0.9626 (p91), 100 pp, alignment 1:1 on all 100 pages.

## 0. What this round did

Two tasks, both host-side only, no VM work:

1. **Fixed the tm_match.py off-by-one** (Round 44 §4/§8 tooling debt) and
   rebuilt the decision data from the corrected matching: the decision table
   is now **1088 lines, built directly** — lines45.json is lines43.json
   minus exactly the phantom `(18,83,3)`, every other line identical.
   v3.1 re-scored on the rebuilt data is **byte-identical** to Round 44
   (806/813 non-first, 1061/1088 projected, same 7 errors, same 2
   regressions), and the Round-39 phase model re-checks identically
   (269/269 chunk phases, 1041/1041 body baselines).
2. **Tested the step-quantization model** (Round 44 §8 lead idea: Word's
   STEPS quantized to pitch + m·0.12 with cumulative n) in all the forms
   the task specified, teacher-forced and free-running, with odd↔even
   held-out splits. **Verdict: refuted as a general rule.** The best
   step-family model (Model A anchor, δ=+0.005) reaches 707/813 (86.9%)
   vs v3.1's 806/813 (99.14%); the honest free-running sequential model
   collapses to 185/813 (22.8%); the literal variant (a) is provably
   identical to r61's per-chunk rule. The step signal fixes 3 of v3.1's
   7 errors but no gate selects those lines without regressions, and the
   two ±2 gates that look 0-error are single-line fits that do not survive
   free-running (blk76) or held-out validation (blk39).

Definitions (unchanged from Rounds 43–44): `vmod` = ideal offset from the
phase-grid floor ∈ [0, 0.12); `φ` = grid phase ∈ {0.02, 0.05, 0.07, 0.10};
`vp = vmod + φ`; `dvp = vp − vp_0`; `dec` = chunk first-line n; `bands` =
pitch_mod > 0.06 AND 0.01 < asc_mod < 0.08 AND 0.05 < desc_mod < 0.10;
`dvmod_step = vmod_k − vmod_{k−1}`; `Δn_k = n_k − n_{k−1}`.

## 1. tm_match.py off-by-one — fixed, decision data rebuilt

**The fix** (`~/workspace/r34-scratch/tm_match.py`, canonical location —
the script lives in the r34 scratch dir, not the repo): line 32 was
`n = int(r['l1']) - int(r['l0']) + 1`; it is now `n = int(r['l1']) - int(r['l0'])`
with a comment recording that l1 is exclusive (the anchor `lines` field
carries one comma-separated entry per WC line). A line-count audit was
added to the script's summary: matched tm lines per decision chunk must
equal the anchor `lines` entry count — it prints `0 mismatches of 275: OK`
on the rebuilt table. (`r45a_audit.py`, `r45b–r45d` rebuild scripts.)

**Re-run diff (old tm_table.pre-r45.json → new tm_table.json, 776 rows):**
every body row lost only its trailing `None` slot, EXCEPT blk83 p18, whose
matched values changed: `tm_dys [-0.08, -0.135, -0.07, 0.115]` →
`[-0.08, -0.135, -0.07]`, `tm_nmatched` 4→3, `tm_dy_last` 0.115→−0.07,
`tm_drift` 0.195→0.01. Sum `tm_nmatched` 1089→**1088**; sum `len(tm_dys)`
1389→**1101** (= the anchor line total, as it must be — one slot per WC
line now). Chunks with |drift| ≥ 0.06: 71→70 (blk83's phantom 0.195 drift
is gone; blk76's 0.24 drift is real and stays).

**Rebuilt data** (`~/workspace/r45-scratch/features45.json`,
`lines45.json`, built by path-substituted copies of the Round-43 builders
r43a/r43b/r43c — the only changes are input/output paths):
- `lines45.json`: **1088 lines**; n distribution {0:716, −1:267, +1:97,
  +2:7, −2:1} — exactly Round 44's clean-scope distribution. Max |resid|
  from exact 0.12 multiples: **0.000016** (was 0.000017); 0 non-grid lines.
  Verified: lines45 = lines43 minus exactly `(18,83,3)`; all other 1088
  lines identical field-for-field.
- `features45.json`: 275 rows; the ONLY differences vs features43 are
  blk83 p18's dys-derived fields (`dys`, `dy_last` 0.115→−0.07, `n_dys`
  4→3, `drift` 0.195→0.01, `slope` 0.065→0.005, `maxdev` 0.195→0.055,
  `later_mean_minus_dy0` 0.05→−0.0225). No downstream chunk changed:
  blk83 is the last body chunk on p18, so no `next_dy_jump`/`cum_intra`
  depended on its `dy_last`.

**Verification (a) — line counts:** on the rebuilt table, all 288 anchor
chunks' matched tm lines equal the anchor `lines` entry count except the
13 known unmatched chunks (p11 blk31–33, p24 blk101–106, p76 blk178–179,
p80 blk198–199 — WC lines with no Word baseline within 0.8 pt, correctly
excluded from the decision data as before). Among the 275 decision chunks:
**0 mismatches**.

**Verification (b) — v3.1 re-score on rebuilt data** (`r45e_v31.py`, a copy
of Round 44's r44i.py pointed at lines45/features45): output is
**IDENTICAL to Round 44** (diff empty modulo paths): non-first **806/813
(99.14%)**, odd 404/407, even 402/406, projected total **1061/1088** with
r41b first lines (255/275); same 7 errors (blk5 k2, blk39 k1, blk76 k1/k2,
blk174 k1, blk192 k1, blk279 k1); **292 fixed vs r61, 2 regressed**
(blk174 k1, blk192 k1); error pages p1, p12, p18, p71, p78, p95. The
39.785 cell rules still hold 0-error (la-rule TP=158, is_cont-rule TP=158,
0 disagreements; odd-k la-rule TP=37, 0 disagreements). The phantom's
removal changed nothing in the model scores — as Round 44 predicted, it
had already been excluded from the clean scope.

**Verification (c) — Round-39 phase model re-check** (`r45a_audit.py`,
replicating task1e.py's by-kind phase accuracy exactly): **unchanged by
the fix, as predicted** — the phantom Word baseline (750.22) sits at
y ≈ 750, outside the 70–640 body-area window, so it could not have
affected the counts:
- Model (83.5, 167.5): body **1041/1041**, cell 134/149, other 242/242 —
  identical before and after.
- Model (85, 166): body 1041/1041, cell 131/149, other 239/242 — identical.
- Chunk-first-line phase accuracy (83.5, 167.5) vs features39
  `word_phase_first`: **269/269** — identical (it does not use tm_table).

## 2. Step-quantization model — formalisation and results

Ground truth per chunk: ideal baselines `I_k = v + k·pitch`; Word baselines
`W_k = I_k − dy_k`; `n_k = (W_k − floor_k)/0.12` exactly. The grid step
`s*_k = floor_k − floor_{k−1} = pitch − dvmod_step`; the Word step
`s_k = W_k − W_{k−1} = s*_k + Δn_k·0.12`. So a "quantized step" claim is a
claim about `Δn_k` given the step's fractional drift `dvmod_step` (and
about how `n` accumulates). All models anchor on the chunk's TRUE first
line `n_0` (Round 44's non-first convention; an engine anchors on r41b's
first-line package, 255/275 — the anchor chunks that matter here, blk39/
blk76/blk174/blk192/blk279/blk5, are all exact under r41b: `new_dy = 0.0`
in `r41-scratch/tm41b.json`).

Variants tested (`r45f_step.py`, all on the rebuilt 1088 lines, 813
non-first; held-out = best δ fitted on odd pages, tested on even, and
vice versa):

| variant | all (813) | odd | even | held-out (odd→even / even→odd) |
|---|---|---|---|---|
| **v3.1 (reference)** | **806 (99.14%)** | 404/407 | 402/406 | — (thresholds are gap midpoints) |
| A-round δ=0 | 554 (68.1%) | 287 | 267 | — |
| **A-round δ=+0.005** | **707 (86.9%)** | 358 | 349 | **349/406 / 358/407** (train best δ=+0.005 both ways) |
| A-floor best δ=+0.015 | 563 | — | — | 283/406 / 272/407 |
| A-ceil best δ=−0.006 | 641 | — | — | 313/406 / 328/407 |
| B-round teacher δ=0 | 447 (55.0%) | 230 | 217 | — |
| B-round teacher best δ=+0.015 | 486 (59.8%) | 247 | 239 | 239/406 / 247/407 |
| B-ceil teacher best δ=−0.030 | 469 | — | — | 230/406 / 239/407 |
| B-floor teacher best δ=+0.030 | 408 | — | — | 207/406 / 201/407 |
| **B-round FREE δ=0** | **185 (22.8%)** | 103 | 82 | — |
| B-round FREE best δ=−0.005 | 194 | — | — | 86/406 / 108/407 |
| B-ceil FREE δ=0 | 115 | 63 | 52 | — |
| B-floor FREE δ=0 | 62 | 29 | 33 | — |
| **Q-round (variant a)** | **516 (63.5%)** | 251 | 265 | — |
| Q-floor (variant a) | 46 | 23 | 23 | — |
| Q-ceil (variant a) | 252 | 134 | 118 | — |
| **D-cum (variant b)** | **374 (46.0%)** | 176 | 198 | — |
| **N-cum (variant c)** | **67 / 135** | 36 / 66 | 31 / 69 | — |

Notes on each variant:

- **(a) nearest-quantized step + snap** (`step_q = pitch +
  round((s*_k − pitch)/0.12)·0.12`, snap to grid): with round-snap it
  scores **516/813 — exactly r61's per-chunk score**. Verified directly
  (`r45g_gates.py` G1): the Q-round prediction equals `dec` on **all 813**
  non-first lines (0 differences). The collapse is algebraic, not
  empirical luck: `m_k = round(−dvmod_step/0.12)` and the snap contributes
  `round(dvmod_step/0.12) = −m_k`, so `Δn = 0` always (up to measure-zero
  ±0.06 ties). **Variant (a) with round-snap IS r61 — it cannot improve
  on r61 by construction.** Q-floor (46) and Q-ceil (252) are the
  snap-down / snap-up versions and are worse.
- **(b) cumulative dec** (`n_k = n_0 + k·dec`): 374/813 (46.0%). The
  decision is not the quantization applied cumulatively — `n` oscillates
  around `dec`, it does not grow with `k`.
- **(c) cumulative-N** (`n_k = n_0 + N(k)`, N counting accumulated
  fractional-pitch-error crossings of 0.06): 67/813 (pitch floored to the
  0.12 grid) and 135/813 (pitch rounded) — both catastrophic. `N(k)` grows
  monotonically while true `n` does not; the per-pitch error (e.g.
  39.785 → +0.065/step) would push `n` up by one every ~2 lines, which
  Word does not do — because `vmod` wraps mod 0.12 and the wrap is
  exactly what the per-line level rules already account for.
- **Model A (anchor)** δ=+0.005 reproduces Round 44's 86.9% exactly on
  the rebuilt data (707/813, held-out stable both directions). It is the
  best step-family model and still **99 lines short of v3.1**. Per-pitch:
  39.785 A δ=+0.005 gives 611/688 (88.8%); 39.902 B-teacher best
  δ=−0.030 gives 6/8 (n=8 — fitted noise, not a rule).
- **Model B (sequential)** teacher-forced is weak (best 486/813) and
  **free-running collapses** (185/813 at δ=0, 194 best): one wrong step
  shifts every later line's prediction, and the model has no level term
  to recover. An engine runs free — so the sequential model as an engine
  rule is not 59.8%, it is ~24%.

## 3. Why the step cannot explain the decisions — the decisive table

`Δn_k` vs the sign of `dvmod_step` at the |0.06| threshold, all 813
non-first lines (`r45f_step.py` F8; `Δn` histogram: −2:1, −1:159, 0:466,
+1:187; |dvmod_step| > 0.06 on 291 lines):

| true Δn | dvmod_step < −0.06 | |dvmod_step| ≤ 0.06 | dvmod_step > +0.06 |
|---|---|---|---|
| −1 | 11 | 148 | 0 |
| 0 | 26 | 311 | 129 |
| +1 | 0 | 62 | 125 |
| −2 | 0 | 1 | 0 |

The step sign is **necessary but not sufficient**: a step with
`dvmod_step > 0.06` is `Δn = +1` in 125 cases and `Δn = 0` in 129 — a
coin flip. A step with `dvmod_step < −0.06` is `Δn = −1` in only 11 of
37 cases (26 stay 0). And with |dvmod_step| ≤ 0.06 (522 lines), `Δn`
is −1 in 148, 0 in 311, +1 in 62. **The same step size produces
different Δn.** The missing variable is the LEVEL (vmod/vp/φ/la/dec) —
exactly what v3.1 uses. A step-only model cannot determine the decision;
the quantization lives in `n` (the grid offset), not in the step size.

Step features of the 7 v3.1 errors (F7) confirm it line by line:
blk174 k1 and blk192 k1 (the two v3.1 regressions) have `Δn = 0`
(`dvmod_step` +0.0323 / −0.0082) — the step rule predicts them right
only by predicting "keep `n_0 = +1`", i.e. by being the per-chunk rule
on those lines. blk192 k2 (true 0, same step features: `dvmod_step`
−0.0082, same bold/dec/la/pitch/size) is predicted +1 by the same rule —
the step cannot separate k1 from k2, exactly as the level features
could not (Round 44 §5). blk39 k1 (+2) needs `Δn = +1` from a step of
only +0.0034; blk76 k1 (−1) needs `Δn = −2` from a step of −0.0577 while
blk76 k2 (−2) needs `Δn = −1` from the identical step −0.0577.

## 4. Gate hunt and honest free-running combinations

**Ceiling-add gate** (`r45g_gates.py` G2): lines where v3.1 says 0 and
B-round-teacher says +1: **124 candidates — 3 true +1, 120 true 0, 1
true −1**. Best gates over 21 tested: `pitch≠39.785` TP=3 FP=9;
`vp>0.15 & k==1` TP=3 FP=11; `vp>0.15 & dec==+1` TP=2 FP=2;
`dec==+1 & k==1` TP=2 FP=3. **No 0-FP gate exists.** Every gate that
catches the 3 missed ceilings also fires on true floors — the step
prediction "keep +1" is right on 3 lines and wrong on 120, and no layout
or step feature separates them (the 120 negatives span vp 0.1124–0.2169,
k ∈ {1,2,4,6,7,8,10,14,15}, dec ∈ {−1,0,+1}, la 0 and ≥1 alike).

**blk39 (+2) gate** (G3): lines where v3.1 says +1 and B-ceil-teacher
says +2: 13 candidates — 12 true +1, 1 true +2 (blk39 k1, vmod 0.1181).
`vmod > 0.115` separates it (gap (0.1130, 0.1181)) — but it is fitted on
**one positive line in the whole document** (blk39 k1 is the only
non-first +2), with no held-out positive to validate against. Recorded
as a lead, not a rule.

**blk76 k2 (−2) gate** (G4): lines where v3.1 says 0 and
B-floor-teacher says −2: **exactly 1 candidate in the document** —
blk76 k2 itself (TP=1 FP=0 teacher-forced). But it does not survive
free-running (see §4, H3): it needs the TRUE `n_prev = −1`, while the
engine's k1 prediction is 0.

**blk5 k2 / blk76 k1** (G5): no step variant predicts either (B-round/
ceil/floor all give 0/+1 for blk5 k2, 0/+1 for blk76 k1). The only
"win" on blk5 k2 is B-round-free, which gets it right by being wrong
twice in a row (predicts +1 at k1 where true is 0, then keeps +1) —
error compensation, not signal.

**Free-running combinations** (`r45h_combo.py` — the actual engine
procedure: anchor k=0 on true `n_0`, then v3.1 per line with step
predictions computed from the combination's OWN previous output):

| combo | non-first exact | fixed vs r61 | regressed vs r61 | blk174 | blk192 | projected total |
|---|---|---|---|---|---|---|
| C0 v3.1 alone | 806/813 | 292 | 2 | ✗ | ✗ | 1061/1088 |
| C1 ceil2, vmod>0.115 | **807/813** | 293 | 2 | ✗ | ✗ | **1062/1088** |
| C1 ceil2, vmod>0.113 | 806/813 | 293 | 3 | ✗ | ✗ | 1061/1088 |
| C1 ceil2, vmod>0.11 | 805/813 | 292 | 3 | ✗ | ✗ | 1060/1088 |
| C2 floor2 | 806/813 | 292 | 2 | ✗ | ✗ | 1061/1088 |
| C3 = C1(0.115) + C2 | **807/813** | 293 | 2 | ✗ | ✗ | **1062/1088** |
| C4 ceil-add, pitch≠39.785 | 797/813 | 290 | **9** | ✓ | ✓ | 1052/1088 |
| C5 = C3 + C4 | 798/813 | 291 | **9** | ✓ | ✓ | 1053/1088 |

- **C1/C3** (the ceil2 gate at vmod>0.115) is the best honest
  combination: it fixes blk39 k1 (+2) with **0 new regressions** and
  reaches 807/813 (projected 1062/1088). The gate survives free-running
  because blk39 k1 needs only the anchor `n_0 = +1` (exact under r41b),
  not a previous prediction. The floor2 gate (C2) **never fires**
  free-running — H3 shows why: at blk76 k2 the engine's `n_pred_prev`
  is 0 (v3.1's k1 prediction), so B-floor-free-step is −1, not −2.
- **C4** is the only combination that fixes blk174 k1 AND blk192 k1 —
  but at the cost of **7 new regressions** (9 total), dropping exactness
  to 797/813, below v3.1. It fails the ship gate.
- No combination fixes blk5 k2 or blk76 k1/k2.

## 5. Ship decision — MEASUREMENT-ONLY

**No engine code was touched, no build, no re-render.** The round gate
(§3 of the task) requires a variant with **0 decision-level regressions
vs r61 AND first-line exactness ≥ r41b's 255/275 AND per-line exactness
≥ v3.1's 1061/1088 — i.e. it must beat v3.1 on the two lines v3.1
regresses (blk174 k1, blk192 k1) without losing anything else.** No
variant does: the only combination fixing both regressed lines (C4)
regresses 9 lines (7 new) and scores 1052/1088, below v3.1. The best
honest combination (C3, 1062/1088, 0 new regressions) improves the total
by one line via a gate fitted on a single positive line, and does not
touch blk174/blk192 — it does not meet the gate's explicit "i.e." clause
and is not shipped on a 1-line fit. **Page count stays 100 pp; overall
SSIM unchanged (r61: 0.9821 @150 / 0.9829 @300); zero pages regressed —
nothing shipped, nothing reverted.**

## 6. Root cause per page (decision-level; no re-render this round)

No engine change ⇒ no re-render ⇒ **no before/after SSIM this round;
r61 SSIM stands** (150/300-dpi values from Round 42 §4). What this round
changes per page, at the decision level:

- **p91 (0.9626 @150 / 0.9707 @300, worst):** item-cell first lines —
  unchanged by this round; the per-line rule does not touch table cells
  (cell DROP rule unchanged). Still the worst page.
- **p87 (0.9712 / 0.9643) / p88 (0.9717 / 0.9661):** table pages, same
  item-cell cause. Unchanged.
- **p12 (0.9723 / 0.9739):** blk37/38 ceilings are G5 class (v3.1 gets
  them right); blk39 k1 +2 is now fixable in principle by the C1/C3
  ceil2 gate (vmod>0.115) — unshipped, 1-line fit. 1 v3.1 error on the
  page; 0 under C3.
- **p78 (0.9848 / 0.9837):** blk191 (R1 false positive, inseparable);
  blk192 k1 missed bold ceiling (**v3.1 regresses it vs r61** — the
  step rule predicts it right, but no gate selects it without ≥2 false
  ceilings); blk193 (+2 heading, unexplained). Highest-risk page for any
  per-line change, unchanged.
- **p95 (0.9809 / 0.9749):** blk272 lost true DROP (150-dpi artifact
  only, Round 42); blk279 k1 missed ceiling (same gate problem as
  blk192). Unchanged.
- **p1 (0.9849 @150 / 0.9853 @300):** blk5 k2 missed bold
  ceiling (59.854) — no step variant predicts it; v3.1 and r61 both miss
  it. Unchanged.
- **p18:** the blk83 k3 phantom is **gone from the data** (this round's
  fix) — the real p18 effect is the page-break threshold (Word fits 4
  lines of blk83 on p18, WC fits 3). blk76 k1/k2 sequential drop/−2:
  the teacher-forced floor2 gate looked 0-error but **does not fire
  free-running** (needs the true k1 = −1; the engine predicts 0). 2 v3.1
  errors (both blk76); 0 under no honest combination.
- **p71:** blk174 k1 missed bold ceiling (**v3.1 regresses it vs r61**);
  fixable only by C4 at +7 regressions. 1 v3.1 error.
- Pages with v3.1 errors: p1, p12, p18, p71, p78, p95 (7 errors). All
  other 94 pages decision-exact under v3.1. Under the best honest
  combination C3: 6 errors (p12 fixed).

## 7. What remains / next step

1. **The 4 missed ceilings (blk5 k2, blk174 k1, blk192 k1, blk279 k1)**
   are now proven inseparable on per-line layout features AND on step
   features (F8 coin flip; G2 no 0-FP gate over 124 candidates). The
   step-quantization idea is exhausted as a general rule. What is left:
   a feature the current set does not contain — candidates: line
   CONTENT (the R43 first-line content features were never extended to
   later lines), or the paragraph's line-count/keep behaviour, or a
   second document to test whether the "keep `n_0`" pattern is really
   gated by something document-specific.
2. **The ceil2 gate (vmod>0.115, C3)** fixes blk39 k1 honestly
   (807/813, 0 new regressions) but rests on one positive line. It needs
   a second document containing another non-first +2 line before it can
   be trusted — same evidence bar as the la-vs-is_cont gate.
3. **blk76 sequential drop (−1, −2):** needs the engine to predict k1 =
   −1 first; no step variant does. The drop must come from a level rule
   (out-of-band 39.902 chunk, dec=+1, bands=False) that does not exist yet.
4. **la-vs-is_cont gate ambiguity** (Round 44 §2a/§2b): still
   indistinguishable on this document; needs a second document.
5. **Six first-line +2 headings** still unexplained.
6. Save round-trip (Phase 15) still unproven. Probe34/probe40 Word runs
   still blocked (need the user's plain-words go-ahead naming that step —
   sought separately). 2026-12-04 daily Command Center log-confirmation
   still outstanding, held per the no-report order.
7. **Tooling debt closed this round:** tm_match.py off-by-one fixed,
   decision data rebuilt (1088 lines), audit added to tm_match.py.
   Remaining tooling note: `tm_table.json` is now the fixed version;
   `tm_table.pre-r45.json` in `~/workspace/r34-scratch/` is the pre-fix
   backup. The 13 unmatched chunks (p11/p24/p76/p80) are WC lines with no
   Word baseline — unchanged, correctly excluded.

## 8. Verification at round end

- Reference docx md5 `99c2d9b97ebc6b7bc10b082fdbb3badb` — unchanged.
- Word 2013 PDF (`thesis-final-v3-gridfix.pdf`) md5
  `bc2d013b38c5b3504a7010d0cf948103` — unchanged.
- Fonts verified present at round start (Simplified Arabic 2 faces,
  Carlito 4, Times New Roman 4). **Host replaced mid-round** (uptime 3 min
  at the pre-commit check): `/usr/share/fonts/` lost all three families
  (fc-list 0/0/0). Reinstalled from `~/workspace/fonts/` + `fc-cache`
  and re-verified (2/4/4; all md5s match the known values) — no result
  is affected, because this round did no rendering or font-dependent
  measurement (all analysis was on decision data already on disk).
- VM confirmed down (no qemu process) throughout; host-side only,
  no guest work attempted, no guest script invoked.
- No push to GitHub (parent handles pushes). No scratch files committed
  (§35). No engine code changed, so no test changes (§29 n/a — the
  tm_match.py fix is a scratch analysis script; its new in-script audit
  print is the regression check, and `r45a_audit.py` re-verifies the
  counts independently on both the old and the new table).
- `git show --stat` verified to list only the report, the 8 round
  scripts, and the FIDELITY-LOG entry — no engine files, no stray stash.
