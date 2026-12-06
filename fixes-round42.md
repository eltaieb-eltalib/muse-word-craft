# Round 42 — 300-dpi SSIM arbiter test + exact-input discriminator search (blk191 / blk272) + the six dec=+2 headings: measurement-only, NO engine change

**Date:** 2026-12-06. **Scope:** host-side only — NO VM work, NO guest scripts,
NO Win7 VM boot (probe34/probe40 Word runs still blocked, awaiting the user's
plain-words go-ahead via the parent). **No engine code was changed in this
round: steps 2–3 found no clean (0-error + mechanism) discriminator, so per
the task's step-4 rule this round is measurement-only.** The r61 engine
(`de92185`) stands unchanged; r61 numbers stand (150-dpi mean SSIM 0.9821,
median 0.9804, min 0.9626 p91, 100 pp). Scratch: `~/workspace/r42-scratch/`
(`exact42.py`, `exact42b.py`, `exact42c.py`, `exact42d.py`, `exact42d2.py`,
`exact42e.py`, `exact42f.py`, `ssim300.py`, `ssim300.json`, `exact42.json`,
`dpi300/` renders). Evidence committed in `fixes-round42/`:
`ssim300.json`, `ssim300-comparison.csv`, `scripts/` (the eight scripts).
Fonts verified present before measuring (`fc-list`: Simplified Arabic,
Carlito, Times New Roman all present — no host replacement this round).
Reference md5s unchanged throughout (docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
`bc2d013b38c5b3504a7010d0cf948103`); VM confirmed down the whole round
(no `qemu-system` process).

## 0. Headline

Three questions, three answers:

1. **Is 150-dpi SSIM the right arbiter for 0.12 pt moves? Partly not — but
   the Round-41 revert verdict STANDS under either arbiter.** At 300 dpi the
   r41b package still has a page regressing >0.002 — p78, −0.0033 (was
   −0.0051 at 150 dpi). p95's regression, however, evaporates at 300 dpi
   (−0.0023 → −0.0008): it was a 150-dpi rasterization artifact, not a real
   regression. Mean gain holds in direction but shrinks (+0.0007 at 150 dpi
   → +0.0004 at 300 dpi). r63's picture changes more: 4 regressing pages at
   150 dpi → 1 at 300 dpi (p12, −0.0045). A proposed new arbiter rule is in
   §1.4 for a parent judgment call — **NOT adopted**.
2. **blk191 (p78) and blk272 (p95) remain undiscriminated with exact
   inputs.** blk191 sits inside the TP range on every single exact feature;
   the only separators are 46 pair / 2940 triple conjunctions, all without a
   plausible mechanism (several use `prev_dec`, which the engine cannot
   observe). Group-B as a whole has **zero** 0-error pair gates over its 32
   firers. The G1-edge subset (n=8) separates blk272 from blk260 only by a
   0.00056 pt vmod margin — not a real gate — or by `prev_vmod` with no
   mechanism on n=8 with 1 positive.
3. **The six dec=+2 headings do not separate from the 64 ceilings / 146
   floors on any exact feature, and no spacing component differs.** Their
   `pPr` XML is literally identical to their +1 siblings' (182/184/186 vs
   180/188/190; 193 vs 181). The +0.24 pt offset is NOT a spacing
   difference; a Word-gap test (§3) cannot localize it either — gap diffs of
   ±0.3 pt are normal across 144/193 chunks.

## 1. Step 1 — 300-dpi SSIM arbiter test

### 1.1 Method

The existing evidence renders were re-rendered at 300 dpi with
`pdftoppm -gray -r 300` (same Phase-11 method as `compute_metrics.py`:
scikit-image 0.26.0 `structural_similarity`, 11×11 Gaussian window,
K1=0.01, K2=0.03, `data_range=255`; pixdiff mean |a−b| + % pixels
|a−b| > 30): Word reference PDF (100 pp), r61 render
(`fixes-round41/r41b-reverted/`, md5 `c5378ffb…`), r41b render
(`fixes-round41/sm-thesis-wordcraft-r41b.pdf`, md5 `4c1daf50…`), r63 render
(`fixes-round40/sm-thesis-wordcraft-r63.pdf`, md5 `6e532966…`). 400 PNGs
(2550×3300) in `r42-scratch/dpi300/` (113 MB, not committed). Alignment is
1:1 on all 100 pages for all three renders (verified in Rounds 40–41), so
same-number pairs are the aligned pairs. 300 pairs computed in 350 s
(`ssim300.py`, 2 workers). Per-page values: `fixes-round42/ssim300.json`
and `ssim300-comparison.csv` (with the 150-dpi values alongside).

### 1.2 Results — overall

| render | 150-dpi mean | 300-dpi mean | 150-dpi median | 300-dpi median | 150-dpi min | 300-dpi min |
|--------|-------------|-------------|----------------|----------------|-------------|-------------|
| r61    | 0.9821 | **0.9829** | 0.9804 | 0.9813 | 0.9626 (p91) | 0.9643 (p87) |
| r41b   | 0.9828 | **0.9832** | 0.9806 | 0.9815 | 0.9671 (p91) | 0.9707 (p87) |
| r63    | 0.9825 | **0.9831** | 0.9805 | 0.9815 | 0.9658 (p12) | 0.9694 (p12) |

300-dpi absolute levels run ~+0.0005–0.0007 higher on average, but per-page
swings vs 150 dpi reach ±0.01 (r61 p95: 0.9809 → 0.9749, −0.0060; r61 p91:
0.9626 → 0.9707, +0.0081) — **absolute 300-dpi SSIM is not comparable to
150-dpi SSIM; only deltas within one dpi are.** The worst-page ranking
changes: at 300 dpi r61's worst pages are p87 (0.9643), p88 (0.9661), p89
(0.9662), p91 (0.9707), p86 (0.9724) — the table pages p87–89, not p91.
Pages ≥0.95: 100/100 at both dpis for all renders. Pages ≥0.97 at 300 dpi:
r61 97/100, r41b 100/100, r63 100/100 (150 dpi: r61 99/100). p94 and p98
measure SSIM 1.0000 at 300 dpi (identical renders — blank/divider pages).
Pixdiff mean at 300 dpi: r61 1.459, r41b 1.428, r63 1.437.

### 1.3 Results — the verdict questions

| page | r41b Δ 150 dpi | r41b Δ 300 dpi | r63 Δ 150 dpi | r63 Δ 300 dpi |
|------|---------------|---------------|--------------|--------------|
| p12  | +0.0048 | **+0.0034** | −0.0065 | **−0.0045** |
| p78  | −0.0051 | **−0.0033** | −0.0023 | **−0.0010** |
| p92  | +0.0010 | +0.0004 | −0.0060 | **−0.0009** |
| p95  | −0.0023 | **−0.0008** | −0.0033 | **−0.0006** |
| p87  | +0.0090 | +0.0064 | +0.0090 | +0.0064 |
| p88  | +0.0093 | +0.0059 | +0.0093 | +0.0059 |
| p91  | +0.0045 | +0.0021 | +0.0045 | +0.0021 |

- **(a) p78 still regresses at 300 dpi (−0.0033, still >0.002); p95 does
  not (−0.0008).** r41b's full negative-delta list at 300 dpi is only 5
  pages: p78 −0.0033, p18 −0.0013, p95 −0.0008, p81 −0.0006, p71 −0.0001.
  r63's is 10 pages, only p12 below −0.002 (−0.0045; p78 −0.0010, p92
  −0.0009, p95 −0.0006).
- **(b) The mean gain holds in direction but shrinks:** r41b +0.0007 (150
  dpi) → +0.0004 (300 dpi); r63 +0.0004 → +0.0003. Improved >0.002: r41b
  10 pages (150 dpi) → 9 (300 dpi); r63 8 → 7.
- **(c) The 150-dpi revert verdict is CONFIRMED in outcome, refined in
  detail.** Under the current ship rule applied at 300 dpi, r41b still
  reverts (1 page >0.002: p78). What 300 dpi overturns is the *diagnosis*,
  not the verdict: p95's regression was a 150-dpi artifact, and r63's
  p78/p92/p95 regressions were too — only p12's r63 regression is real at
  both resolutions. Per-page 150→300-dpi deltas correlate 0.972 (r41b) and
  0.932 (r63); mean |150−300| delta difference is 0.0004 — the arbiters
  mostly agree, and disagree exactly where it matters: small regressions
  near the 0.002 threshold shrink below it at 300 dpi.

### 1.4 Proposed arbiter rule (FOR PARENT JUDGMENT — NOT adopted)

> Judge 0.12 pt moves by Tm-exact chunk counts + 300-dpi SSIM, keeping
> 150-dpi SSIM as a guard: a package ships only if no page regresses
> >0.002 at 300 dpi AND no page regresses >0.005 at 150 dpi (the 150-dpi
> guard catches gross regressions; the 300-dpi rule decides the
> sub-pixel ones).

Evidence for: p95's −0.0023 at 150 dpi is a rasterization artifact (0.12 pt
≈ 0.25 px at 150 dpi but ≈ 0.5 px at 300 dpi); 300-dpi deltas track
150-dpi deltas at r=0.97 while resolving the near-threshold cases. Evidence
against / caution: 300-dpi deltas are systematically smaller, so a 0.002
threshold at 300 dpi is effectively looser than at 150 dpi (r63 would go
from 4 regressing pages to 1); the threshold may need recalibration rather
than reuse, and the p78 regression (−0.0033 at 300 dpi) shows 300 dpi does
not wave through bad packages. **This rule was NOT applied in this round:**
the current ship rule (any page regressing >0.002 at 150-dpi SSIM ⇒ revert)
still governs, and under it r41b stays reverted. Cost of the 300-dpi
arbiter: ~6 min per render comparison (350 s for 3 renders) + 113 MB of
renders — cheap enough to run routinely.

## 2. Step 2 — blk191 / blk272 discriminator search with EXACT inputs

### 2.1 Exact inputs (method)

`exact42.py` parses `r41-scratch/anchor41b.log` (the Round-41 anchor dump:
f32 values printed `{:.9}` — exact, since 9 decimals resolve every f32 ulp
at these magnitudes) and joins all 275 decision chunks with
`r39-scratch/features39.json` (docx-level features, already exact). All
decision features were recomputed from the exact values (`exact42.json`):
- φ via `grid_phase(v)` (solved phase, origin 83.5 / T 167.5);
- vmod by the engine's f64 floor math with grid = f64(f32 0.12) =
  0.11999999731779099, cast to f32;
- pitch/asc/desc mods BOTH as f32 `rem_euclid` (the DROP rule's arithmetic)
  and f64 mod grid64;
- top_mod = (v−asc) mod grid64 (f64) and the f32 variant.
The anchor dump covers all 275 chunks (plus 13 extra keys — chunks emitted
on a different page during an earlier layout pass; payloads identical across
passes). No new anchor dump was needed: the r41b engine's v/pitch/asc/desc
are layout values, unaffected by the render-time `baseline_shift` gates, so
they equal r61's exact inputs — verified by the 275/275 join and by
agreement with the 3-decimal features to rounding.

### 2.2 The rounding damage, measured exactly (durable lesson)

- **top_mod is near-degenerate.** max |top_mod(3-dec) − top_mod64(exact)| =
  **0.1200** — a full grid step. 15 chunks flip the 0.08 boundary. Cause:
  v−asc lands within ~2e-6 of a grid multiple for 11 chunks (exact top_mod
  = 0.000002 — v−asc is an exact grid multiple: font metrics are dyadic and
  v accumulates grid-ish steps), so 3-decimal rounding flips top_mod by a
  whole 0.12. **Any gate using top_mod must be computed from exact inputs;
  the 3-decimal top_mod values in features39.json are wrong by up to a full
  grid step for ~5% of chunks.**
- Everything else is robust: max |vmod_new − vmod_ex| = 0.0005 (no 0.0325
  flips), max |desc_mod − desc_mod64| = 0.0004, max |pitch_mod −
  pitch_mod64| = 0.0005, no φ flips. (The larger vmod flips in §1 of
  `exact42.py` — max 0.0498 — are phase differences (old constant-phase
  `vmod` vs solved-phase `vmod_ex`), not rounding.)
- **R1 counts are unchanged at exact inputs: TP 51, FP 9, FN 13.** The 9
  FPs are blk1, blk44, blk191, blk247, blk267 (dec=0, true FPs) plus blk4,
  blk10, blk184, blk186 (dec=+2 — R1 ceilings once where Word wants +2).
- **G4 re-verified clean at exact inputs.** With the 1e-4 epsilon it
  excludes FPs blk1, blk44, blk247, blk267 and **0 TPs**; without the
  epsilon it excludes blk1/44/247 (blk267 needs the epsilon: exact top_mod
  0.080002). The feared casualty blk107 (exact top_mod 0.080002, also just
  above 0.08) is SAFE: its desc_mod64 is 0.046563 < 0.058, so G4 does not
  fire on it. G4's design survives the exact-input check exactly as built.

### 2.3 blk191 — confusion matrices

blk191 (p78, "الحدود الزمانية…", 3-line paragraph, pitch 30.592, bold,
vmod 0.042275, φ 0.05, top_mod 0.057274, la 9, size 16.0, sb/sa 0, gap
10.000, prev_dec +1, prev_vmod 0.010011) vs the 51 R1 TPs:

- **No single exact feature separates it.** It sits inside the TP range on
  every one of 30 features (vmod 0.0423 vs TP range 0.0373–0.1173; φ 0.05 vs
  0.02–0.10; top_mod 0.0573 vs 0.0000–0.1184, bracketed by TPs at 0.0318
  below and 0.0606 above; la 9 vs 0–29; size 16 vs 14–16; gap 10.000 vs
  −3.26–18.000; prev_vmod 0.010 vs 0.000–0.118). Its nearest twin blk192
  (p78, same pitch, also 3 lines, dec=+1) differs only in vmod (0.0980),
  top_mod (0.0130), φ (0.07), la (12), gap (9.820), prev_dec (0) — all
  inside TP ranges too.
- **Pair gates: 46 exist with 0 TPs lost; triple gates: 2940.** All are
  conjunctions without a plausible mechanism, e.g. `vmod ≤ 0.0423 AND
  la ≥ 9` (margin 0.0012 to the nearest TP), `pitch_mod ≥ 0.1118 AND
  prev_vmod ≤ 0.0100`, `n_lines_chunk ≥ 3 AND prev_dec = 1`. Several use
  `prev_dec` — Word's decision on the previous chunk — which the engine
  cannot observe at emit time, and which Round 39 already refuted as a
  carry mechanism. A 4th-order interaction fit to isolate 1 point out of
  60 is overfitting, not a discriminator. **Verdict: blk191 remains
  inseparable.** (Confusion matrix for the best pair gate: TP kept 51/51,
  FP excluded 1/5 — but the gate has no mechanism, so it does not ship.)

### 2.4 blk272 vs blk260 — confusion matrices

Group-B definition reconciled first: at exact inputs the solved-phase DROP
rule fires on **32** pitch-20.970 chunks (16 true / 16 false); 5 of the
false are centered paragraphs (`allow_drop=False`, the engine never DROPs
them) — removing those gives Round 41's 27 firers (16 true / 11 false)
exactly. The r61-engine rule (constant-phase vmod02) fires on only 24
(9 true / 15 false) — the 7 true DROPs it misses (blk212/232/235/238/241/
246/253) are chunks the phase jump moved into DROP territory; that is the
already-refuted Round-41 gate (c).

blk272 (p95, true DROP, dec=−1) vs blk260 (p92, false DROP, dec=0) — both
lines_above 8, no table above, identical pitch/asc/desc (20.970/12.977/
5.258), φ 0.05, sb/sa 0/6, line 276 auto, size 16, 1 run. They differ in
exactly: **vmod 0.007311 vs 0.047311** (Δ exactly 0.040 — their v differ by
exactly 14.0 pt), **top_mod 0.040749 vs 0.080748** (same Δ 0.040),
n_lines_chunk/para_lines_all 2 vs 6, chunk_idx 5 vs 4, first_class `other`
(bullet "•") vs `arabic`, prev_dec 0 vs 1, prev_vmod 0.097 vs 0.077.

- **Full Group-B (32 firers): zero 0-error pair gates** (searched over 20
  features × thresholds). Best single-feature errors: 8–16 of 32. Confirms
  Round 41 with exact inputs: no perfect Group-B discriminator exists in
  these features.
- **G1-edge subset** (DROP fires, no table above, lines_above ≥ 8; n=8:
  blk272 true vs blk260/261/274/275/276/278/279 false): two single-feature
  0-error separators exist, neither shippable —
  - `vmod_ex`: blk272 0.007311 vs false range [0.007871, 0.048524] — the
    margin to the nearest false (blk261, 0.007871) is **0.00056 pt**.
    A threshold fit to half a thousandth of a point, with no mechanism, is
    not a Word rule.
  - `prev_vmod`: blk272 0.097 vs false range [0.018, 0.077] — margin 0.020,
    but no mechanism (why would Word drop this chunk because the previous
    chunk sat high in its grid cell?), on n=8 with a single positive, and
    it is a carry-like dependence of exactly the kind Round 39 refuted.
  - 452 pair gates exist on the edge subset — all trivially abundant at
    n=8 with 1 positive, all overfit.
- `first_class` does not separate (true: 14 arabic / 2 other; false: 12
  arabic / 4 other; the bullet is shared by false edge chunks 274/275/279).
- Raising G1's edge to ≤8 keeps 16/16 true but 10/16 false (re-admits only
  blk260 among the non-centered false) — the trade is exactly blk272's
  −0.0023 (150 dpi) against blk260's −0.0060. **Verdict: blk272 remains
  undiscriminated.**

## 3. Step 3 — the six dec=+2 headings with exact inputs

The six (blk4 p1 "بحث بعنوان:", blk10 p1 "د. السماني أحمد", blk182 p77
"منهجية البحث", blk184 p77 "المنهج المستخدم", blk186 p77 "أداة البحث",
blk193 p78 "أخلاقيات البحث"): all bold, size 16, single-line, first chunk,
sb=0, sa=0. Pitch 26.602 (blk4/10 — the ONLY two chunks at that pitch, both
+2) and 30.592 (blk182/184/186/193, among 10 bold chunks: 5× +1, 4× +2,
1× 0).

- **No separation on any exact feature** vs the 64 ceilings and 146 floors:
  vmod +2 range 0.0237–0.1102 (vs +1: 0.0009–0.1173, 0: 0.0000–0.1190); φ
  0.02–0.10 (both groups span the same); top_mod 0.0052–0.1106 (both span
  0.0000–0.1184); la 2–16 (vs 0–29 / 0–33); asc_mod is constant 0.035000
  for all six, but +1s span 0.0166–0.0575. Same-pitch siblings overlap on
  every feature (e.g. blk193 vmod 0.0237 vs +1 blk188 0.0009 / blk190
  0.0105; blk184 vmod 0.1102 vs +1 blk192 0.0980).
- **No spacing component differs.** From `document.xml` directly: the +2
  paragraphs' `pPr` is **literally identical** to their +1 siblings' —
  blk182/184/186 `<keepNext/><bidi/><jc both/><rPr SA,b,bCs,sz32>` identical
  to blk180/188/190; blk193 `<bidi/><jc both/>…` identical to blk181.
  No `w:spacing` before/after on any of them (p1 pair: `line=240 auto`,
  same as each other); no `outlineLvl`, `numPr`, `contextualSpacing`,
  `suppressLineNumbers`, or style (`pstyle None` throughout). keepNext is
  True for 182/184/186 and False for 193/4/10 — mixed in both groups.
  **The +0.24 pt offset is NOT a spacing difference.**
- **Word-gap test** (`exact42f.py`: Word's exact-Tm gap-before/after vs
  WC's, from `word-tm.json` + `tm_table.json`): +2 gap-before diffs are all
  positive (+0.256, +0.093, +0.088, +0.058, +0.178, +0.298) and gap-after
  diffs all ≈ −0.15 — but the controls show the same pattern (blk188 +1:
  +0.134; blk183/187/194 +1: gap-before −0.151), and across all 193
  same-page chunks the gap-before diff ranges [−0.222, +0.298] with 144
  chunks beyond ±0.05 (mean −0.004, median −0.025). Gap diffs of ±0.3 pt
  are normal per-chunk dy variation, not a localized spacing effect. The
  test cannot localize a +0.24 spacing effect specific to the +2s.
- The +2s are all headings/titles by text, but so are their +1 siblings
  ("الفصل الثالث", "الجانب الميداني", "عينة البحث", "حدود البحث") — no
  textual, style, or positional rule separates them. **Verdict: the +2s
  remain unexplained; a double-ceiling rule cannot be gated. The +0.24
  hypothesis as a spacing/leading difference is REFUTED in its measured
  form (no spacing component differs); what remains is a per-chunk grid
  decision Word makes that no measured feature predicts.**

## 4. Root cause per target page (measured evidence)

| page | r61 150 dpi | r61 300 dpi | cause (evidence) |
|------|------------|------------|------------------|
| p91 | 0.9626 | 0.9707 | Worst at 150 dpi; at 300 dpi it is 4th-worst. Cause: item-cell first lines (Tm-exact 0/5 in r61 → 5/5 in r41b). r41b fixes it at both dpis (+0.0045 / +0.0021) but is reverted with the package. |
| p87 | 0.9712 | 0.9643 | Worst at 300 dpi. Table page; same cause as p91 (Tm-exact 2/2 in r41b; r41b +0.0090 / +0.0064). Remains the worst page even after r41b (0.9707 at 300 dpi). |
| p88 | 0.9717 | 0.9661 | Same as p87 (r41b +0.0093 / +0.0059; 0.9720 at 300 dpi after r41b). |
| p12 | 0.9723 | 0.9739 | r63 regresses it at BOTH dpis (−0.0065 / −0.0045): the solved-phase floor sits 0.07/0.04 pt lower than r61's constant-phase floor for blk38/39 (not a DROP firing — `drop_fires=False`, vmod 0.088/0.115). r41b's G5 ceiling fixes it (+0.0048 / +0.0034). |
| p78 | 0.9848 | 0.9837 | r41b regresses it at BOTH dpis (−0.0051 / −0.0033): blk191, the inseparable R1 false positive (§2.3) — sole remaining chunk regression, and fixing blk187/194 made the page *worse* than r63's two-regression −0.0023, confirming SSIM non-monotonicity in chunk exactness. Real at both resolutions. |
| p95 | 0.9809 | 0.9749 | r41b regresses it at 150 dpi only (−0.0023 → −0.0008 at 300 dpi): blk272, the lost true DROP (§2.4). The 150-dpi regression is a rasterization artifact; at 300 dpi it is below threshold. Note r61's own p95 SSIM drops 0.0060 from 150→300 dpi, the largest absolute dpi swing in the set. |

## 5. Ship decision: NO CHANGE (measurement-only round)

- No engine fix was implemented: steps 2–3 yielded no clean discriminator
  with a mechanism, and the task's step-4 rule forbids implementing on a
  weaker basis. No rebuild, no re-render, no re-measurement of a new
  engine was needed. **Page count stays 100 pp; overall SSIM unchanged
  (r61: 0.9821 at 150 dpi, 0.9829 at 300 dpi); zero pages regressed —
  nothing shipped, nothing reverted.**
- The 300-dpi test does not rescue the Round-41 package: p78 still
  regresses >0.002 at 300 dpi, so the revert stands under either arbiter.
  It does change the diagnosis: only p78 (blk191) is a genuine regression;
  p95 (blk272) was a 150-dpi artifact.
- The proposed arbiter rule (§1.4) is recorded for a parent judgment call
  and was NOT adopted.

## 6. What remains / next step (Round 43)

- **probe34/probe40a/probe40b Word runs** still blocked on the user's
  plain-words go-ahead for the guest PowerShell step; the probes' WC
  predictions stand. The G1 chunk_idx/lines_above mechanism and the G4
  top_mod split still need probe confirmation before being trusted beyond
  this document.
- **blk191 and blk272 remain the two open chunk regressions**, now proven
  undiscriminated with exact inputs as well: blk191 needs a feature the
  current set does not contain (or a mechanism beyond first-baseline
  placement — e.g. something about the 3-line paragraph's later lines, or
  a Word rule that is not a function of this chunk's own metrics at all);
  blk272 needs a Group-B discriminator that separates it from blk260 on
  more than a 0.00056 pt vmod margin. The next discriminator search needs
  NEW features, not new thresholds on the old ones — candidates: the
  paragraph's 2nd/3rd-line metrics, the following chunk's decision, the
  page's accumulated phase error, or probe data on what Word does with
  3-line bold paragraphs at small vmod.
- **The six +2 headings remain unexplained.** A double-ceiling rule has no
  gate. The +0.24 offset is not spacing; the next lead is whether Word's
  ideal baseline for these chunks differs from WC's by an accumulated
  per-page amount that the φ model does not capture (the gap test was
  inconclusive because per-chunk dy variation swamps it — a cleaner test
  would compare Word's vs WC's *cumulative* baseline drift along p77/p78
  and p1).
- **Arbiter decision pending (parent):** adopt the §1.4 rule (Tm-exact +
  300-dpi SSIM, 150-dpi as guard) or keep 150-dpi SSIM as the sole arbiter.
  Either way, p78/blk191 blocks the Round-40/41 package — the arbiter
  question and the blk191 question are now separate work items.
- The save round-trip (Phase 15) is still unproven. The 2026-12-04 daily
  Command Center log-confirmation is still outstanding, held per the
  no-report-between-rounds order.
- r61 numbers stand: mean SSIM 0.9821 (150 dpi) / 0.9829 (300 dpi),
  median 0.9804 / 0.9813, min 0.9626 (p91, 150 dpi) / 0.9643 (p87,
  300 dpi), 100 pp, Tm-exact 114/275.
