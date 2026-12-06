# Round 43 — New-feature discriminator research (blk191 / blk272) + the per-line decision model

**Date:** 2026-12-06. **Scope:** host-side only. **Verdict: measurement-only —
no engine change, no rebuild, no re-render.** Steps 1–2 found no CLEAN
(0-error + plausible mechanism) discriminator for blk191 or blk272, and no
cumulative-drift rule for the six dec=+2 headings. But the round's
per-line analysis is the largest structural discovery since the phase model:
**Word decides every line independently — the engine's per-chunk
`baseline_shift` is wrong on 36.6% of later lines** — and a fitted per-line
tree reaches 91.9% train / 84.9% held-out exactness (vs 63.4% per-chunk).
That tree is a fitted model, not a clean rule, so it does not ship; it is
Round 44's starting point.

**Standing state (unchanged):** r61, commit `de92185`. SSIM mean **0.9821 @150
dpi / 0.9829 @300 dpi**, median 0.9804, min 0.9626 (p91), 100 pp, alignment
1:1 on all 100 pages. Reference md5s verified unchanged at round end
(docx `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
`bc2d013b38c5b3504a7010d0cf948103`). Fonts verified present
(Simplified Arabic, Carlito, Times New Roman). VM stayed down; no guest
work (probe34/probe40 still blocked, approval sought separately).

## 1. Data

- `exact42.json` (275 chunks, exact first-baseline features from
  `anchor41b.log`, f32, 9 decimals) + `tm_table.json` (per-chunk `tm_dys`,
  WC−Word per line, ±0.005 per dy, ±0.01 per dy difference).
- `lines43.json` (new this round): **1089 matched body lines** with per-line
  `n` = (Word baseline − floor_phase(v + k·pitch)) / 0.12, plus vmod, φ,
  pitch_mod, asc/desc_mod, bold, lines_above, table_above, dec (chunk's
  first-line n), ink extents, and per-line content features.
- `features43.json` (new): per-chunk later-line metrics, following-chunk
  features, cumulative drift, paragraph-internal position, first-line
  content (RTL-corrected, see §2.5).
- Scripts: `fixes-round43/scripts/r43a.py`–`r43h.py` (scratch copies in
  `~/workspace/r43-scratch/`).

## 2. New-feature discriminators (task step 1)

All features built at full precision from the Tm-exact baselines + layout
dump + docx. A feature ships only with 0 errors AND a mechanism.

### 2.1 (a) Later-line metrics — headline result CORRECTED by audit

Part A (r43a) reported apparent 0-error separators for blk191 on drift
(−0.036), slope, step12, step23, later_mean−dy0, dy2, cum_dy (+0.09) and
woff0 (−0.042), and for blk272 on woff0 and resid. **The blk191 claim is
false: an effective-n audit (r43b) shows only 6/51 R1-TP ceilings have ≥2
lines, so the separation was blk191 vs n=6, not 51.** Drift by dec over ALL
multi-line chunks: dec=+1 n=13, median +0.032, min −0.117, 3/13 negative;
dec=0 n=93, median −0.030, 52/93 negative; dec=−1 n=53, median −0.055,
step12 ≤ −0.03 in 51/53. **Drift correlates with dec globally — it is not
a blk191-specific signal.** blk191's drift (−0.036) is ordinary
(dec=0 median −0.030; dec=+1 min −0.117).

blk272 near-separators (vs 16 Group-B false drops), all with 1 error:
step12 ≤ −0.03 (all 14 multi-line true drops pass; single false alarm
blk279), later_mean ≤ −0.01 (same single false alarm blk279),
drift ≤ −0.03 (misses true blk232/246/265; false alarm blk279).
Group-B true step12: 13× −0.03, blk265 −0.06; false: 5× +0.09, blk279 −0.03.
woff0 0-error (pos ≤ −0.127, margin 0.07) and resid 0-error (margin
0.000127) are **not gates**: woff0 = Word_first − v restates dec
(true DROP −0.193..−0.120, floor −0.119..0.000, ceiling +0.003..+0.119,
+2 +0.130..+0.216) and is not engine-observable; the resid margin is far
below the ±0.005 Tm noise (a rounding artifact).

Per-line Word pitch vs ink extents: **no content effect.** Over 811 line
pairs, corr(step, ink_desc_k / ink_asc_{k+1} / ink heights / sums) all
≈ −0.005. Word's per-line pitch is NOT driven by ink extents.

### 2.2 (b) Following chunk — null

No separation. blk191's next_dec=1 (3/51 TPs share it); blk272's
next_dec=0 (5/16 true share it); next_dec distributions overlap
everywhere. G1-edge 0-errors on next_phi (≤0.05, margin 0.02),
next_dy0 (≥−0.03, margin 0.02) and cum_abs_intra (≤0.12, margin 0.03) are
n=8 with 1 positive — overfits, no mechanism.

### 2.3 (c) Cumulative drift — no rule (see §3 for the +2 test)

cum_dy, cum_intra, drift_since_jump, lines_since_jump all overlap the
+2/+1/0 cohorts (details in §3). No threshold separates the +2s.

### 2.4 (d) Paragraph-internal position — null

All targets are line_idx_in_para=0, pos_frac=0. No separation.

### 2.5 (e) First-line content — null (after fixing an RTL bug)

r43a tested direction on the first word only, so bullet-led lines (first
word '•', no Arabic letters) were treated as LTR and first/last swapped.
Fixed to line-level majority-Arabic direction (r43b). Corrected results:
blk272's first line starts with bullet '•' (first_cls 'other', last_cls
'arabic'); Group-B true has 2 bullet-led first lines, false has 4 —
**bullet-led does NOT separate blk272.** blk191: first word 'دودحلا'
(الحدود), last 'ىلإ', first_ch 'ا', last_ch 'ى'. TP first_cls now
includes 5 'digit' (digit-led first lines). No content separation.

## 3. Cumulative drift along p77/p78/p1 and the +2 rule test (task step 2)

Per-line dy (Word − WC) along each page's body lines in order, exact Tm
baselines. **The +2 headings do NOT sit at clean cumulative-drift maxima.**

| feature | +2 (n=6) | +1 (n=64) | 0 (n=146) | best_err |
|---|---|---|---|---|
| cum_dy | −0.270..−0.030 | −0.170..+0.070 | −0.170..+0.160 | 3 |
| cum_intra | −0.127..+0.028 | −0.140..+0.368 | −0.150..+0.368 | 7 |
| drift_since_jump | −0.132..0.000 | −0.142..+0.240 | −0.120..+0.240 | 5 |

+2 rank on cum_dy within their page (1 = most negative): blk4 1/8, blk10
2/8, blk182 1/8, blk184 3/8, blk186 2/8, blk193 1/8 — suggestive only
(blk184 ranks 3rd; ranges overlap globally). dy0 for the +2s:
−0.320..−0.150 (blk4 −0.27, blk10 −0.20, blk182 −0.24, blk184 −0.15,
blk186 −0.20, blk193 −0.32); best_err=1 vs the +1s (all ≥ −0.17) — but
**dy0 is circular**: dy0 = (v+shift) − Word_first restates dec, and the
single miss (blk184, −0.15) breaks even that. woff0's 0-error separation
(§2.1) is likewise circular. **No rule of the form "a chunk ceilings
twice when accumulated drift since the last jump exceeds X" exists in
these data.** Drift does NOT explain the +2s. The six +2 headings remain
unexplained; all six are single-line chunks, so later-line features are
undefined for them. Their pPr XML is literally identical to their +1
siblings' (Round 42), and the resid audit below proves the phase grid is
exact — the +0.24 offset is real, unexplained, and not a spacing
difference.

Resid audit (grid exactness): Word_first − floor_phase(v) − dec·0.12 ∈
[−0.0005, +0.0005] for all 275 first lines; 0 lines with |resid| > 0.01.

## 4. The per-line decision model — the round's major discovery

### 4.1 Every line sits exactly on the phase grid

All **1089 matched body lines** sit exactly on floor + n·0.12
(max |resid| **0.000017**; 0 lines with |resid| > 0.002). n
distribution: 0:716, −1:267, +1:97, +2:7, −2:2. **The phase model is
exact for EVERY line, not just first lines.**

### 4.2 The per-chunk model is wrong on over a third of later lines

**298 of 814 non-first lines (36.6%) differ from their chunk's first-line
decision, in 105 chunks.** Pages with most differing lines: p25, p54,
p72 (10 each), p42, p65, p74 (9 each). Per-line exactness now: r61
**630/1089 = 57.9%** (114/275 first lines + 516/814 non-first); r41b's
per-chunk package **771/1089 = 70.8%**. The engine's per-chunk
`baseline_shift` cannot be fixed by any first-line discriminator — the
later lines need their own decisions.

Target chunks under the per-line model:

- **blk191 (p78): offsets [0, 0, 0]** — all three lines exactly on the
  floor (its step12 −0.028 is fully explained by the vmod walk + phase
  jump, not a decision difference). Its desc_mod64 = 0.047 is BELOW the
  DROP band (0.05, 0.10), so DROP bands=False on all its lines; lines
  1–2 have vmod 0.0141/0.0059 < 0.0325, so no R1 ceiling there either.
- **blk272 (p95): offsets [−1, 0]** — Word drops ONLY line 1. A
  per-chunk DROP would wrongly drop line 2 as well.
- **blk260 (p92): offsets [0, −1, 0, 0, 0, −1]** — lines 2 and 6 drop,
  first line floors. v differs from blk272 by exactly 14.0 pt; both
  lines_above 8, no table above, identical pitch/asc/desc, φ 0.05,
  sb/sa 0/6, size 16, 1 run; blk272 first_class 'other' (bullet '•'),
  blk260 'arabic'.
- blk187 p78 appears twice (p77 chunk and p78 continuation chunk) —
  both dec=+1, pitch 30.502.

### 4.3 Transitions

Non-first lines by previous line's n: prev −1 → {−2:1, −1:63, 0:170,
+1:0}; prev 0 → {−2:1, −1:144, 0:386, +1:16}; prev +1 → {−1:1, 0:14,
+1:17, +2:1}. **From a dropped line the next line NEVER ceilings; from a
ceilinged line it almost never drops.** Sequential structure exists, but
the sequential-ideal family (n_k = mode((n_prev·0.12 + Δvmod + c)/0.12),
brute-forced c ∈ [−0.06, 0.06]) is weak on its own: floor 54.9%, ceil
59.7%, round 59.7% (814 pairs). A single mode does not explain the
steps; the step depends on more than Δvmod.

### 4.4 The DROP rule, per line

Best rule found (r43e, fixed scan — r43d's scan was invalid, `t` never
passed, do not cite its threshold rows): **bands AND vmod < 0.07 AND
NOT(φ > 0.05 AND vmod > 0)** — err ALL=149/1089 (TP=214 FN=53 FP=96),
non-first=130, first=19. Errors by pitch (non-first): 39.785: 111
(FN=30 FP=81) of 689 lines; 20.970: 18 (FN=13 FP=5) of 77; 26.523 /
30.502 / 30.592 / 59.854: **0 errors**; 39.902: 1. **The DROP rule is
essentially solved except for pitch 39.785 (and partly 20.970).**

The (vmod, φ) pair does NOT determine the drop — the contradiction
(r43e §E2): at φ=0.07, blk110 floors at vmod 0.038/0.048 while blk117
drops at vmod 0.051; at φ=0.05, blk110's threshold is (0.037, 0.048)
vs blk123's (0.060, 0.105). (vmod+φ) thresholds also fail across
chunks: blk110 (0.087, 0.098) vs blk117/123 (0.121, 0.134) — empty
intersection. Unresolved candidates: chunk/paragraph identity, page,
lines_above (blk110 la=3; blk117 p29 la=0 — continuation at page top),
k, n_prev, paragraph's first-line vmod (blk117/123 para vmod_0=0.029;
blk110 vmod_0=0.002).

### 4.5 vmod_phi — a better single DROP variable (not a ship)

**vmod_phi = vmod + φ** = the ideal's offset from the nearest lower
multiple of 0.12 on the ABSOLUTE grid. It is the tree's top split (§4.6)
and a cleaner DROP variable than (vmod, φ-gate):

- DROP iff bands AND vmod_phi < 0.0932: err **119/1089** (TP=230 FN=37
  FP=82), vs 149 for the (vmod, φ-gate) form. First lines: err **13**
  (TP=56 FN=3 FP=10).
- With the G1 gate (table_above OR lines_above ≤ 7): first-line err
  **10** (TP=56 FN=3 FP=7).
- The G1 table override HURTS under vmod_phi: 3 FNs fixed (blk212,
  blk232, blk253 — all table_above, φ=0.07) but 6 FPs added (blk206,
  blk207, blk211, blk247, blk248, blk251) → err 13 → 16. (The override
  was designed for the old vmod formulation, where the φ-gate killed
  table drops; under vmod_phi the table drops are mostly caught
  already.) A NOT-bold gate also hurts (err 16 → 14, +2 FNs: blk68,
  blk252 are bold true drops).
- Combined first-line projection (vmod_phi DROP + R1|G5v ceilings):
  **246/275** — does NOT beat r41b's 255/275 (with the G1-gated DROP:
  249/275). The ceiling side is unchanged (R1|G5v first lines: TP=59
  FN=5 FP=9; R1|G5: TP=59 FN=5 FP=10) and the +2s contribute 6 errors.
  So vmod_phi improves the DROP decision over the UNGATED old rule
  (28 → 10–13) but does not improve the best first-line package.
  Recorded for Round 44, not shipped.

### 4.6 Decision tree (r43g — corrected; r43f was buggy)

r43f keyed rows by block only, so multi-page paragraphs used the WRONG
chunk's `dys` and 206 rows (all pitch 39.785, k≥7) were dropped; its
83.5%/81.7% numbers are biased and must not be cited. r43g fixes the
keying (by (page, block)), 811 rows, 0 missing content.

**LAYOUT-ONLY tree (depth ≤ 4, min leaf 20): train 92.2%, held-out
(odd→even pages) test 84.9%** (train 88.5%), vs per-chunk baseline
63.4% / 65.6%. **LAYOUT+CONTENT tree is identical — content features
add nothing.** Confusion (train): true −1: 167/208 caught, 41 missed;
true 0: 562/570; true +1: 19/33. The tree fixes 271 lines vs the
per-chunk baseline and breaks 39. Projected per-line exact with the
tree + r41b first lines: **1003/1089 = 92.1%** (vs r61 57.9%,
r41b-per-chunk 70.8%).

Tree structure (the rule shape):
- vmod_phi ≤ 0.0932 → drop-leaning (262 rows: 175 drop, 87 floor).
  - dec = −1 → drop, 98/100 (nearly pure).
  - dec ≥ 0, lines_above = 0: vmod ≤ 0.0188 → drop 23/28; else floor
    63/63.
  - dec ≥ 0, lines_above > 0: pitch > 35.19 → drop 46/46; pitch ≤ 35.19
    → mixed (17 floor, 8 drop).
- vmod_phi > 0.0932 → floor-leaning (549 rows: 483 floor, 33 ceiling,
  33 drop). **pitch_mod ≤ 0.0421 → ceiling 19/20** (the G5 class:
  26.523/30.502). The other 14 ceilings are not caught (bold 30.592
  lines, 39.785 k=12/14 lines, φ=0.02 ceilings).

Ceiling closed form (pitch_mod ≤ 0.0421 AND vmod_phi > 0.0932): TP=40
FN=57 FP=4 (of 97 ceilings). High vmod alone does NOT ceiling:
vmod > 0.10 non-first lines: n=153, {0:140, +1:12, +2:1}. The 12
ceilings at vmod > 0.10: blk127/131/156/161 k=12, blk148/152/154/165
k=14 (39.785, φ 0.07–0.10), blk185 k5/k6 (30.502), blk187 k1,
blk279 k1 (20.970, vmod 0.1087, φ 0.10).

### 4.7 The ±2 lines

- blk39 p12 k1 (n=+2, vmod 0.1181, φ 0.10): **explained by
  sequential-ceiling** — the sequential ideal sits 0.1231 above its
  floor (just past floor+0.12), so Word ceilings it to floor+0.24. The
  tree predicts +1 (under by one step).
- blk76 p18 k2 (n=−2, vmod 0.0020, φ 0.02): **explained by
  sequential-floor** — the sequential ideal sits −0.1777 below its
  floor, so Word floors it to floor−0.24. The tree predicts −1.
- blk83 p18 k3 (n=−2, vmod 0.0127, φ 0.10): **verified REAL, not a
  matching artifact** — Word baseline 750.22 exists in word-tm p18, and
  all four of blk83's lines map to real Word baselines (631.06, 670.90,
  710.62, 750.22). But the sequential model CANNOT explain it
  (n_prev=0, |Δvmod| < 0.12 ⇒ ideal within ±0.12 of the floor). The
  tree predicts 0. Unexplained — Word's pitch for that step is 39.60
  vs the chunk pitch 39.785.
- The six first-line +2s (blk4/10/182/184/186/193) are likewise not
  explained by any rule found (see §3).

## 5. Target verdicts under the per-line model

- **blk191 (p78):** per-line R1 would ceiling only line 0 (the FP
  remains — inseparable at the first line) and floor lines 1–2
  correctly (tree predicts 0 ✓✓). p78's regression would shrink from 3
  wrong lines to 1, but not vanish. **blk191's line 0 is still
  inseparable; its lines 1–2 are solved by going per-line.**
- **blk272 (p95):** line 0 drops (true DROP, still gated out by G1 in
  r41b), line 1 floors (tree predicts 0 ✓). **Even a perfect Group-B
  first-line discriminator cannot make blk272 fully exact under the
  per-chunk model** — the per-chunk DROP would wrongly drop line 1.
  Only the per-line model can.
- **blk260 (p92):** the tree MISSES both its later-line drops (lines 1
  and 5: true −1, predicted 0) — they fall in the pitch ≤ 35.19 floor
  leaf. blk260 remains undiscriminated even per-line.
- **blk192 (p78):** line 1 truly ceilings (+1) but the tree predicts 0
  (missed bold-30.592 ceiling); line 2 floors correctly. The ceiling
  rule needs an R1-analog per line, not only the pitch_mod ≤ 0.0421
  leaf.
- **blk187 (p78 chunk):** line 1 ceilings (tree predicts +1 ✓); line 2
  floors but the tree predicts −1 ✗ (the lines_above=0 & vmod ≤ 0.0188
  leaf misfires — 5 floors sit in that 23-drop leaf).
- **blk37/38 (p12):** all lines predicted +1 ✓✓ — the G5-analog leaf
  nails them.

## 6. Root cause per page (refined from Round 42)

- **p91 (0.9626, worst):** item-cell first lines — Tm-exact 0/5 in r61
  → 5/5 in r41b; r41b +0.0045/+0.0021 at 150/300 dpi, reverted with
  the package. Per-line model: the cell DROP rule is the same problem
  one line at a time.
- **p87/p88 (0.9712/0.9717):** table pages, same item-cell cause
  (r41b +0.0090/+0.0064, +0.0093/+0.0059).
- **p12 (0.9723):** r63's solved-phase floor sits 0.07/0.04 pt lower
  than r61's for blk38/39 — NOT a DROP firing. r41b's G5 fixes it
  (+0.0048/+0.0034). Per-line: blk37/38 all lines ceiling (+1) and
  blk39 k1 ceilings twice (+2, sequential-ceiling, §4.7).
- **p78 (blk191):** 1 line wrong under per-line R1 (3 under per-chunk
  R1); real regression at both dpis (r41b −0.0051 → −0.0033). Also
  blk192 k1 (missed ceiling), blk187 k2 (tree false drop), blk193
  (+2 heading) — p78 packs four distinct phenomena.
- **p95 (blk272):** lost true DROP on line 0; 150-dpi artifact only
  (r41b −0.0023 → −0.0008 at 300 dpi). Per-line: line 1 floors, so the
  per-chunk DROP would introduce a second error there.

## 7. SSIM / page count / regressions

**Unchanged — nothing shipped.** No engine code changed, no rebuild, no
re-render, no re-measurement: r61 numbers stand (mean SSIM 0.9821 @150
dpi / 0.9829 @300 dpi, median 0.9804, min 0.9626 p91, 100 pp, 0 pages
regressed). Decision-level projections only: r61 per-line exact 630/1089
(57.9%), r41b-per-chunk 771/1089 (70.8%), tree + r41b first lines
1003/1089 (92.1%).

## 8. What remains / next step (Round 44)

1. **Fit the per-line rule cleanly.** The tree is 92.2% train / 84.9%
   held-out with 66 train errors concentrated in: 41 missed drops
   (esp. 20.970 later-line drops in dec=0 chunks, e.g. blk260), 14
   missed ceilings (esp. bold 30.592 lines like blk192 k1 and the
   φ=0.02 ceilings blk180/188/190), and the blk110/blk117 φ=0.07
   contradiction (same (vmod, φ), different n). Candidates:
   vmod_phi DROP threshold + dec/la/pitch gates (§4.5–4.6), a second
   per-line ceiling rule for bold lines (R1-analog), sequential ±2
   handling (§4.7). Implement ONLY if a 0-error gated variant emerges;
   then build + measure at both dpis under the CURRENT ship rule (any
   page regressing >0.002 at 150-dpi SSIM ⇒ revert).
2. blk191 line 0 (R1 FP), blk272 line 0 (Group-B), blk260 lines 1/5,
   blk83 k3 (−2), and the six +2 headings remain undiscriminated.
3. Probe34/probe40 Word runs still blocked (need the user's
   plain-words go-ahead naming that step — sought separately).
4. The save round-trip (Phase 15) is still unproven.
5. The 2026-12-04 daily Command Center log-confirmation is still
   outstanding, held per the no-report-between-rounds order.

## 9. Files

- Report: `fixes-round43.md` (this file).
- Scripts: `fixes-round43/scripts/r43a.py` (new-feature construction),
  `r43b.py` (audits + mechanism hunt + RTL fix), `r43c.py` (per-line
  decision model), `r43d.py` (first per-line rule fitting — contains the
  invalid D1 scan, kept for the record), `r43e.py` (fixed DROP scan +
  per-chunk sequences), `r43f.py` (BUGGY tree — block-keyed, 206 rows
  lost — kept for the record, do not cite), `r43g.py` (corrected tree +
  sequential brute force), `r43h.py` (final quantification).
- Measurements: `fixes-round43/features43.json` (275 chunks, new
  features), `fixes-round43/lines43.json` (1089 lines, per-line n and
  features), `fixes-round43/treerows43b.json` (811 tree rows).
