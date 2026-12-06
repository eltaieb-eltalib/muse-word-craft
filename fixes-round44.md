# Round 44: fit the per-line rule cleanly — measurement-only, NO engine change

**Date:** 2026-12-06. **Engine state:** r61 (commit `de92185`) stands unchanged.
**Report:** `fixes-round44.md`. **Scripts:** `fixes-round44/scripts/r44a.py`–`r44i.py`
(scratch copies + outputs in `~/workspace/r44-scratch/`).
**No engine code changed, no re-render, no new SSIM:** no 0-error gated variant
emerged (see §7), so per the round rule this is measurement-only. r61 numbers
stand: SSIM mean **0.9821 @150 dpi / 0.9829 @300 dpi**, median 0.9804,
min 0.9626 (p91), 100 pp, alignment 1:1 on all 100 pages.

## 0. What this round did

Round 43 discovered the per-line decision model (all 1089 matched body lines
sit exactly on the solved phase grid, but 298/814 non-first lines differ
from their chunk's first-line decision) and a fitted tree (91.9% train /
84.9% held-out). This round replaced the tree's fitted splits with clean,
mechanistic, per-cell rules, each validated on held-out pages (odd↔even
split), and tested the per-line R1-analog, sequential ±2 handling, and the
blk110/blk117 contradiction. Result: **rule v3.1** — 806/813 non-first
lines exact (99.14%) on the clean scope, projected total **1061/1088
(97.5%)** with r41b's first lines, vs the tree's 1003/1089 (92.1%) and
r61's 630/1089 (57.9%). But v3.1 still has 7 errors and regresses 2 lines
vs r61, so it does not ship.

Definitions (unchanged from Round 43): `vmod` = ideal offset from the
phase-grid floor ∈ [0, 0.12); `φ` = grid phase ∈ {0.02, 0.05, 0.07, 0.10};
`vp = vmod + φ` (ideal's offset from the nearest lower multiple of 0.12 on
the absolute grid; can exceed 0.12, does NOT wrap); `dvp = vp − vp_0`
(drift from the chunk's first line); `dec` = chunk first-line n;
`bands` = pitch_mod > 0.06 AND 0.01 < asc_mod < 0.08 AND 0.05 < desc_mod < 0.10;
`la` = lines_above; `n` = round((Word_k − floor)/0.12).

**Data correction (this round):** the decision table has 1088 lines, not
1089. `blk83 p18 k3` (n=−2) is a **phantom line** — see §6. All counts
below are on the clean 1088-line scope unless stated otherwise
(275 first lines + 813 non-first; n distribution 0:716, −1:267, +1:97,
+2:7, −2:1).

## 1. vmod_phi DROP threshold — NOT a real boundary globally

- Best T = **0.093 on odd pages and on even pages independently**;
  cross-split: odd→even best train T=0.093 (err 54) → test err 62;
  even→odd 62 → 54. Error curve flat 0.093–0.096 (116–119 errors at
  T=0.093/0.0932 on all 1089 lines).
- **No gap at the edge:** drops and floors interleave at identical vp
  values (0.0795, 0.0898, 0.0931, 0.1002, 0.1034, 0.1105, 0.1137…);
  max drop vp = 0.1311, min floor vp = 0.0267. The 0.0932 threshold is a
  fitted compromise, not a physical boundary.
- Per-pitch optima differ: 20.970 best T=0.084 (err 22), 39.785 best
  0.093 (err 88). Per-φ optima all ≈0.09–0.094 (φ=0.10: zero drops in
  bands, n=129).
- At T=0.0932: 82 FPs (80 dec=0, 2 dec=−1; 66 pitch 39.785, 16 pitch
  20.970; 10 first lines) and 37 FNs (35 dec=−1, 1 dec=+1, 1 dec=0).
  The missed drops are overwhelmingly dec=−1 chunks at HIGH vp
  (0.10–0.13); the FPs are overwhelmingly dec=0 floors at LOW vp.
  **The threshold is real only within (dec, la, pitch) cells — see §2.**
  (`r44a.py`)

## 2. dec/la/pitch gates — per-cell 0-error DROP rules (the tree's splits, cleaned)

Within EVERY chunk, DROP is cleanly separated by vp (all ~100 chunks
with both drops and floors show max-drop-vp < min-floor-vp), but the
per-chunk threshold varies widely (max-drop vp 0.0312–0.1311) and resets
at page breaks (same paragraph, consecutive pages, different thresholds:
blk113 p26 vs p27; blk125 p34 vs p35). The per-cell rules:

### 2a. Pitch 39.785, dec=−1 — the la-split rule (0 errors on 158 lines)

**DROP iff bands AND ((la == 0 AND dvp < 0.058) OR (la > 0 AND vp < 0.095)).**
TP=158, FN=0, FP=0 on all lines; odd pages 87/87, even pages 71/71;
non-first only 115/115. Threshold gaps are real and wide:
dvp gap (0.0516, 0.0652), midpoint 0.058; vp gap (0.0928, 0.0975),
midpoint 0.095. (The old dvp<0.052 rule had 14 errors — all 12 FPs were
la=4 chunks blk121/150/167/173 k=6/8/10, both FNs were la=1/3 k=1 lines
blk46/blk110 p25; the la-split fixes all 14.)

**Gate ambiguity — la vs is_cont:** an `is_cont`-gated variant
((is_cont AND dvp<0.058) OR (not is_cont AND vp<0.095)) also gives
0 errors, and the two gates disagree on **zero** lines in the cell.
There are 30 fresh-top chunks (la=0, is_cont=0) in the document,
3 of them dec=−1 39.785, and the gates still agree on all their lines.
So "chunk starts at the page top" (la=0) and "chunk is a continuation"
(is_cont=1) are **empirically indistinguishable as the gate on this
document**; a second document is needed to separate them. The stated
rule uses la (simpler; also matches §2b). Mechanism unknown — the
plausible story is that a page-top chunk's lines are anchored to the
chunk's first line (relative drift, dvp) while a mid-page chunk's lines
are placed on the absolute grid (vp), but that is a hypothesis, not a
proof. (`r44b.py`, `r44c.py`, `r44g.py`, `r44i.py`)

### 2b. Pitch 39.785, dec=0 — the parity-split rule (0 errors on 68 drops)

**DROP iff bands AND ((k even AND vp < 0.0676) OR
(k odd AND la ≥ 1 AND dvp < −0.04 AND vp < 0.095)).**
TP=68, FN=0, FP=0; odd pages 32/32, even pages 36/36; non-first 68/68.
- Even-k drops (31): ALL vp < 0.06; even-k vp gap (0.0589, 0.0763),
  midpoint 0.0676. Even-k drops occur at la=0 (23, continuations) and
  la≥1 (8, fresh) alike.
- Odd-k drops (37): ALL k∈{1,3}, ALL la≥1, dvp ∈ (−0.0548, −0.0445),
  vp ∈ (0.0556, 0.0928). Odd-k floors satisfying (dvp<−0.04 AND
  vp<0.095) are ALL la=0 (45 lines, all continuations) — the la≥1 gate
  is what separates them. The is_cont==0 gate is again equivalent
  (0 disagreements).
- The same paragraph drops its k=1 line on one page and floors it on
  the next (blk115 p27 vs p28, blk125 p34 vs p35, blk127 p35 vs p36) —
  the difference is purely page position (la). (`r44d.py`, `r44e.py`,
  `r44g.py`, `r44i.py`)

### 2c. Pitch 20.970 — tab and non-tab cells (0 errors on non-first lines)

- dec=−1, table_above: **vp < 0.13** — 22/22 drops, 0 FP (gap
  (0.1292, 0.1402)); non-first 13/13.
- dec=−1, non-tab: **vp < 0.061** — 9/9 drops, 0 FP (gap
  (0.0608, 0.1210)); non-first 2/2.
- dec=0, non-tab: **vp < 0.072** — 7/7 drops, 0 FP on non-first lines
  (gap (0.0713, 0.0768)); the 5 FPs at this threshold are ALL first
  lines (k=0), which use r41b's first-line package, not this rule.
- dec=0, table_above: **vp < 0.13** — 2/2 drops, 0 FP on non-first
  lines; the 2 FPs are both first lines (blk211 p82 k0 vp 0.1030,
  blk245 p90 k0 vp 0.0731). (`r44c.py`, `r44g.py`)

### 2d. blk110/blk117 contradiction — RESOLVED

The φ=0.07 contradiction (blk110 floors at vmod 0.038/0.048 while
blk117 drops at vmod 0.051) **dissolves on dvp**: blk110 p25 k7 floors
at vp 0.1181 (dvp 0.0961); blk117 p29 k10 drops at vp 0.1208 (dvp
0.0516). The separator is drift from the chunk's first line, not
absolute vp — which is exactly the la-split rule of §2a (blk110 p25 is
la=3, blk117 p29 is la=0). (`r44c.py`, `r44d.py`)

### 2e. Other pitches

dec=+1 in-band lines: only 2, both ceilings, no drops — DROP never
fires for dec=+1. All other pitches (26.523, 30.502, 30.592, 39.902,
59.854): DROP iff bands AND vp < 0.095 (the global threshold; no
drops observed outside the 39.785/20.97 cells except blk279 k1, which
is a ceiling miss — see §5).

## 3. Per-line R1-analog ceiling rule — does NOT transfer

R1 adapted to per-line inputs (bold AND vmod > 0.0325 AND (φ > 0.035 OR
la ≤ 1)): all lines TP=54 FN=43 FP=17; **non-first lines only TP=3/33,
FP=8 — R1 is a first-line rule, it does not transfer per-line.**
Its non-first FPs include blk191 (the known inseparable FP),
blk4/blk10/blk184/blk186 (+2 headings), blk1, blk44, blk247, blk267.
**The R1-analog is removed from the per-line rule.** (`r44c.py`, `r44d.py`)

What works for ceilings (non-first lines, 33 total):
- **G5-analog** (pitch_mod ≤ 0.0421 AND vp > 0.095): TP=19, FP=0.
  Threshold gap (0.0939, 0.0966), midpoint 0.0953; the only FP at
  T=0.0932 was blk185 k1 (vp 0.0939, floor). G5 ceilings: 11 at
  pitch 30.502, 8 at 26.523.
- **Late-ceiling rule** (k ≥ 12 AND k even AND vp > 0.17 AND la = 0):
  TP=10, FP=0 — the 10 ceilings are blk127/131/156/161 k=12 and
  blk148/152/154/165 k=14 (vp 0.1756–0.2169, vmod 0.0859–0.1169,
  φ 0.07/0.10, dec 0 except blk152 dec=−1, n_prev=0; only 2/10 are
  last lines). Without the k≥12 gate the rule has 3 FPs, all k=10
  (blk148 p51, blk154 p56, blk165 p64; vp 0.1859, vmod 0.1159,
  φ 0.07). Fitted 0-error component on 10 lines — mechanism unclear,
  recorded as fitted, not proven.
- G5 | late: TP=29, FN=4, FP=0 on non-first lines. The 4 missed
  ceilings are blk5 k2, blk174 k1, blk192 k1, blk279 k1 (see §5).
  (G5 | late | R1-analog would be TP=32 FN=1 FP=10 — worse.)
  (`r44c.py`, `r44d.py`, `r44f.py`, `r44g.py`, `r44h.py`)

## 4. Sequential ±2 handling — blk39 and blk76 real, blk83 is a phantom

- **blk39 p12 k1 (+2): REAL, sequential-ceiling.** Recomputed from raw
  numbers: ideal_k = 663.578, Word_k = 663.700, off = +0.2400 exactly,
  n = +2. Word step k0→k1 = 26.640 = pitch + 0.117 (≈ pitch + 0.12).
  Sequential-ceiling (d = +0.1234, ceil gives +2) ✓. Note the
  n-mapping subtlety: the ideal sits at vmod 0.1181, so a single
  ceiling of the STEP lands at floor + 0.24 = n +2 — a per-line
  "ceiling → +1" mapping cannot produce this; only the sequential
  walk can. (`r44c.py`, `r44d.py`, `r44h.py`)
- **blk76 p18 k2 (−2): REAL, sequential-floor.** ideal_k = 220.582,
  Word_k = 220.340, off = −0.2400 exactly, n = −2. d = −0.1777,
  floor gives −2 ✓. The chunk drifts down (Word steps 39.720,
  39.840 vs pitch 39.902; n = [+1, −1, −2]).
- **blk83 p18 k3 (−2): PHANTOM — not a real line, excluded from the
  model.** `tm_match.py` line 32 computes `n = l1 − l0 + 1`, but the
  anchor's l1 is exclusive: the anchor `lines` field (the true WC
  line list) has 3 entries for blk83 p18 while tm_dys has 4. The
  4th "line" is a phantom WC position (750.34) that coincidentally
  matched a real Word baseline (750.22, within the 0.8 pt tolerance),
  so features43 kept it as a 4th line with n=−2. Audit of all 288
  anchor chunks: blk83 p18 is the ONLY chunk where features43
  n_lines ≠ anchor `lines` count (every other chunk: nfeat == nlines,
  tm_dys has exactly one trailing None that was correctly dropped).
  The real phenomenon: Word fits 4 lines of blk83 on p18, WC fits 3
  (the 4th flows to p19) — a 0.12 pt page-break threshold effect from
  accumulated drift, not a per-line decision. **Tooling fix owed:
  tm_match.py's off-by-one (n = l1 − l0) and a rebuild of the
  decision data** — a tooling fix, not an engine fix; harmless for
  the model except this one line.
- **First-line +2 headings (blk4/10/182/184/186/193): still
  unexplained** (Round 42/43: pPr XML literally identical to +1
  siblings; cumulative drift does not explain them).
- Sequential-ideal family alone is weak (best 59.7% on non-first
  lines); Model A anchor-stepping (δ=+0.005) reaches 86.9% but no
  single global δ exists (common intersection of per-chunk δ
  intervals is empty; all 27 failing chunks have la≥1). The
  sequential view explains only the ±2 lines, not the general case.
  (`r44c.py`, `r44d.py`, `r44e.py`, `r44f.py`, `r44h.py`)

## 5. Rule v3.1 — assembly and held-out evaluation

**DROP** (bands-gated): 20.97 tab vp<0.13; dec=−1 non-tab vp<0.061;
dec=0 non-tab vp<0.072; 39.785 dec=−1 (la==0 & dvp<0.058) | (la>0 &
vp<0.095); 39.785 dec=0 (k even & vp<0.0676) | (k odd & la≥1 &
dvp<−0.04 & vp<0.095); other pitches vp<0.095; dec=+1 never drops.
**CEILING**: G5 (pitch_mod ≤ 0.0421 & vp > 0.095) OR late (k≥12 &
k even & vp>0.17 & la=0). Drop takes precedence. First lines use
r41b's package (255/275); the per-line rules applied naively to first
lines give only ~217/275 (informational).

| scope | exact |
|---|---|
| non-first, all (clean, 813) | **806/813 = 99.14%** |
| non-first, odd pages (407) | 404/407 = 99.26% |
| non-first, even pages (406) | 402/406 = 99.01% |
| **projected total with r41b first lines** | **1061/1088 = 97.5%** |

vs r61 per-line 630/1089 (57.9%), r41b-per-chunk 771/1089 (70.8%),
Round-43 tree projection 1003/1089 (92.1%), v2 1019/1089 (93.6%).
Confusion (non-first): missed drops 1, false drops 0, missed ceilings
4, false ceilings 0, ±2 errors 2 (both predicted +1/0 vs true ±2).

**Remaining 7 errors (clean scope):**
1. blk5 p1 k2 — true +1, pred 0. Bold 59.854 ceiling, bands=False,
   dec=0, n_prev=0. (r61 also wrong: dec=0 → 0.)
2. blk39 p12 k1 — true +2, pred +1. Sequential-ceiling (see §4);
   the ceiling decision is right, the amount is wrong by one grid step.
   (r61 also wrong: dec=+1 → +1.)
3. blk76 p18 k1 — true −1, pred 0. Out-of-band 39.902 drop, dec=+1,
   bands=False. Sequential drift (chunk n=[+1,−1,−2]).
   (r61 also wrong: dec=+1 → +1.)
4. blk76 p18 k2 — true −2, pred 0. Sequential-floor (see §4).
   (r61 also wrong.)
5. blk174 p71 k1 — true +1, pred 0. Bold 39.902 ceiling, dec=+1,
   n_prev=+1. **v3.1 REGRESSES this vs r61** (r61's per-chunk +1 was
   accidentally right).
6. blk192 p78 k1 — true +1, pred 0. Bold 30.592 ceiling, dec=+1,
   n_prev=+1. **v3.1 REGRESSES this vs r61.**
7. blk279 p95 k1 — true +1, pred 0. Non-bold 20.970 ceiling, vp
   0.2087 (highest-vp 20.97 ceiling), bands=True, dec=0, n_prev=0.
   (k≤2 & vp>0.20) gives TP=1 FP=2 (blk39 k1, blk74 k1) — no clean
   high-vp ceiling rule exists. (r61 also wrong.)

**The 4 missed ceilings are inseparable on layout features.** The
R1-analog catches 3 of them (blk5 k2, blk174 k1, blk192 k1) at the
cost of 7 FPs; no restriction fixes the trade (dec=+1 & n_prev=+1:
TP=2 FP=3; pitch≠39.902: TP=2 FP=5; k≤2 & vmod>0.06 & vp>0.13:
TP=4 FP=4). Sharpest case: blk192 k1 (ceiling) vs blk192 k2 (floor)
share bold, dec=+1, n_prev=+1, la=12, pitch 30.592, size 16; their
vp (0.1598 vs 0.1516) and vmod (0.0898 vs 0.0816) gaps do not
separate the other FPs (blk74 k1 is a floor at vp 0.2056,
vmod 0.1056). (`r44f.py`, `r44g.py`, `r44h.py`, `r44i.py`)

## 6. Root cause per page (decision-level; no re-render this round)

No engine change ⇒ no re-render ⇒ **no before/after SSIM this round;
r61 SSIM stands** (mean 0.9821 @150 / 0.9829 @300, min 0.9626 p91,
100 pp). What v3.1 would change per page, at the decision level:

- **p91 (0.9626, worst):** item-cell first lines — r41b gained
  +0.0045/+0.0021 here but was reverted with the package. Unchanged
  by this round; the per-line rule does not touch table cells
  (cell DROP rule unchanged). Still the worst page.
- **p87 (0.9712) / p88 (0.9717):** table pages, same item-cell cause
  (r41b +0.0090/+0.0064, +0.0093/+0.0059, reverted). Unchanged.
- **p12 (0.9723):** blk37/38 all ceiling (+1, G5 class — v3.1 gets
  them right); blk39 k1 +2 sequential-ceiling (v3.1 predicts +1,
  still wrong by one grid step). 1 v3.1 error on the page.
- **p78:** blk191 (per-line R1 FP remains, inseparable — all three
  lines floor [0,0,0], R1 would ceiling only line 0); blk192 k1
  missed bold ceiling (**v3.1 regresses it vs r61**); blk187 k2 tree
  false drop — v3.1 gets it right (G5 does not fire at its vp);
  blk193 (+2 heading, unexplained). p78 is the page r41b regressed
  at both dpis (−0.0051 @150 / −0.0033 @300) — it stays the
  highest-risk page for any per-line change. 1 v3.1 error.
- **p95:** blk272 lost true DROP on line 0 (Round 42: 150-dpi
  artifact only; r61 p95 0.9809 @150 / 0.9749 @300); blk279 k1
  missed ceiling (v3.1 still misses it; r61 also misses it — no
  change). 1 v3.1 error.
- **p1:** blk5 k2 missed bold ceiling (59.854) — v3.1 still misses;
  r61 also misses (dec=0). 1 v3.1 error.
- **p18:** blk76 k1/k2 sequential drop/−2 (out-of-band 39.902 chunk,
  dec=+1 — the per-line DROP rule is bands-gated and cannot see
  them); blk83 k3 is the phantom line (§4), not a real error — the
  real p18 effect is the page-break threshold (Word 4 lines of
  blk83 on p18 vs WC 3). 2 v3.1 errors (both blk76).
- **p71:** blk174 k1 missed bold ceiling (**v3.1 regresses it vs
  r61**). 1 v3.1 error.
- Pages with v3.1 errors: p1, p12, p18, p71, p78, p95 (7 errors).
  All other 94 pages would be decision-exact under v3.1.

## 7. Ship decision — MEASUREMENT-ONLY

**v3.1 does NOT meet the ship gate.** The gate requires a per-line
rule whose decision-level projection shows **0 regressions on
previously-clean pages AND first-line exactness ≥ r41b's 255/275**.
v3.1 fixes 292 lines vs r61 but **regresses 2** (blk174 k1 p71,
blk192 k1 p78 — both bold ceilings where r61's per-chunk dec=+1 was
accidentally right), and has 5 further errors (4 ceiling misses
total, 2 sequential ±2, 1 sequential drop). First-line exactness is
preserved only by keeping r41b's first-line package (the per-line
rules alone give ~217/275 on first lines). The per-line shift is also
a bigger refactor than the per-chunk shift (`Placed::Lines` carries
one shift per chunk today) — it is not attempted without a clean rule.
**No engine code was touched, no build, no re-render.** Page count
stays 100 pp; no page regressed (nothing changed).

## 8. What remains / next step

1. **The 4 missed ceilings (blk5 k2, blk174 k1, blk192 k1, blk279 k1)**
   are inseparable on per-line layout features. Next idea: a
   **step-quantization model** — Word's STEPS (not lines) are
   quantized to pitch + m·0.12 and n is cumulative (this already
   explains blk39 k1 and blk76 k2); test whether a step-based rule
   also predicts the bold k=1 ceilings (their steps from a +1
   previous line may carry the signal the per-line features lack).
2. **Sequential ±2 lines** (blk39 k1, blk76 k2) need the same
   step-quantization model; the per-line rule cannot express them
   (its "ceiling → +1" mapping is wrong when vmod ≈ 0.12).
3. **la-vs-is_cont gate ambiguity** (§2a/§2b): indistinguishable on
   this document; needs a second document to separate.
4. **Tooling fix owed: tm_match.py off-by-one** (`n = l1 − l0 + 1`
   should be `l1 − l0`; the anchor `lines` field is the true WC line
   count) and a rebuild of the decision data (only blk83 k3 affected,
   but the phantom entry exists in every chunk's tm_dys).
5. **Six first-line +2 headings** still unexplained.
6. Save round-trip (Phase 15) still unproven. Probe34/probe40 Word
   runs still blocked (need the user's plain-words go-ahead naming
   that step — sought separately). 2026-12-04 daily Command Center
   log-confirmation still outstanding, held per the no-report order.

## 9. Verification at round end

- Reference docx md5 `99c2d9b97ebc6b7bc10b082fdbb3badb` — unchanged.
- Word 2013 PDF (`thesis-final-v3-gridfix.pdf`) md5
  `bc2d013b38c5b3504a7010d0cf948103` — unchanged.
- Fonts verified present: Simplified Arabic (2 faces), Carlito
  (4 faces), Times New Roman (4 faces).
- VM confirmed down (no qemu process) throughout; host-side only,
  no guest work attempted.
- No push to GitHub (parent handles pushes). No scratch files
  committed (§35). No test changes (no engine change, §29 n/a).
