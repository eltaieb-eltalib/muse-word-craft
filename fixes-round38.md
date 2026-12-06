# Round 38 — Floor-vs-ceiling separator: best partial rule R1 (49/64) + phase-model boundary errors identified; Group-B DROP discriminator refuted; dec=+2 fixes rejected — measurement-only, no engine fix

**Date:** 2026-12-06. **Scope:** host-side only — NO VM work, NO guest scripts, NO
Win7 VM boot (probe34 Word run still blocked, awaiting the user's plain-words
go-ahead via the parent). **No engine code changed; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Scratch: `~/workspace/r38-scratch/` (`features.py`, `enrich.py`,
`separator.py`, `derived.py`, `rules_test.py`, `tasks34.py`, `pipeline.py`,
`features.json`).
Fonts verified present at the start of the round (Simplified Arabic 2 faces,
Carlito 4, Times New Roman 4 in `fc-list`) — no reinstall needed this round.

## 0. Data: a 45-feature table over the 275 decision chunks

`features.py` joins `decisions.json` (round 37: Word's implied first-baseline
decision at the height-model phase — floor 146, ceiling 64, drop 59, +2 steps 6)
with `tm_table.json` and the docx XML (paragraph + style-resolved properties,
first-run bold, first-character class, preceding/following block types and
their spacing, chunk position on the page, lines above on the page, previous
chunk's decision/vmod, paragraph line counts, Word phase-transition proximity).
Two corrections to round 37's data: (a) `at_top` in `decisions.json` is wrong
for every row — `bool("false")` is `True` in Python, so it reads True for all
275 chunks; the real value (76 True / 199 False) is recomputed from the anchor
dump here. (b) `first_bold` is resolved from the first run's `w:b`/`w:bCs`
only; styles carry no bold (verified: Heading1/2/3 and Normal styles have no
`w:b` in their `rPr`), so the run value is reliable.

## 1. Floor-vs-ceiling separator — NO clean separator; best partial is R1

Subset: dec 0 (floor, n=146) vs dec +1 (ceiling, n=64). Exhaustive
single-feature thresholds + categorical splits + two-feature AND/OR combos +
greedy depth-3 tree over ~45 features. `cur_dy` is a LEAK (it is the decision
restated: ceiling chunks have cur_dy ≈ −0.12 by construction) and was excluded
from all searches below.

### 1a. What the single features say

- Best single numeric: `desc_mod ≤ 0.0525`, err 44 (fp 33, fn 11) — but
  `desc_mod ≤ 0.0525` is essentially a proxy for bold: among floor+ceiling
  chunks it occurs ONLY for bold chunks (86 bold, 0 non-bold). Bold descent
  remainder is 0.047 (SA Bold desc 7.727 vs Regular 7.648).
- `bold_first` alone: err 54 (ceiling-rate 55/100 bold chunks; 45/146 floors
  are bold too).
- `at_transition` (chunk's first line is a Word phase transition): 23/64
  ceilings vs 17/146 floors — a signal, not a separator.
- `vmod` alone: no threshold separates (ceilings 0.001–0.117, floors
  0.000–0.119, fully overlapping). `vmod` at phase 0.02 (`vmod02`) is no
  better (best err 63).

### 1b. The mechanism is NOT a missed phase jump

For 60/62 ceiling chunks Word's actual phase at the chunk's first baseline
(`word_phase_first`, from `word-tm.json`) EQUALS the height-model phase φ.
A ceiling is therefore a genuine per-chunk +0.12 decision at the correct
phase, not a jump the model placed one line late. (The 2 exceptions are
table-page captions on p83/p84, where the true phase is 0.05 vs the model's
0.02 — see §3.) Ceiling also does NOT propagate: per-page decision sequences
are isolated single `C`s (e.g. `.C.` on p28/35/38/41/44/45/50/60/63/68),
not runs — each chunk's decision is independent.

### 1c. The clean sub-rules (bold pitch 39.902 — SA16 1.5×, n=67: 35 C / 32 F)

Within this one pitch class the separation IS clean, split by phase:

| phase φ | rule | result |
|---|---|---|
| φ ≥ 0.05 (n=38) | ceiling ⟺ vmod > ~0.033 | **0 errors** (30 C, 8 F) |
| φ = 0.02 (n=29) | ceiling ⟺ vmod > 0.0325 AND lines_above ≤ 1 | **0 errors** (5 C, 24 F) |

At φ=0.02 the five ceilings (p12 blk35, p15 blk52, p18 blk76, p25 blk107/108)
all start on page lines 1–2 (lines_above 0–1, ideal height h ≤ 57.9), while
the nine high-vmod floors (vmod 0.048–0.065: p13 blk40, p21 blk91, p22 blk95,
p31 blk120, p52 blk149, p59 blk157/158, p65 blk166, p70 blk172) start on
lines 3–5 (h ≥ 63.0). The `lines_above ≤ 1` clause and the `h < 60` variant
give identical results on this data. A constant bold-δ model (Word's ideal v
for bold chunks higher by δ ≈ 0.08, so ceiling ⟺ vmod ≥ 0.12 − δ) fits the
φ ≥ 0.05 cells (δ ∈ (0.074, 0.092]) and the φ = 0.02 / lines ≤ 1 cell
(δ ∈ (0.083, 0.105]) but FAILS the φ = 0.02 / lines ≥ 2 cell (there δ < 0.055)
— so δ is not a constant; something switches it on at the top of the page
and after a phase jump. No mechanism for that switch was found.

### 1d. Rule R1 (global) — best partial, NOT shippable

**R1: ceiling ⟺ bold_first AND vmod > 0.0325 AND (φ > 0.035 OR lines_above ≤ 1).**
Confusion matrix on all 275 chunks: **TP 49, FP 9, FN 15, err 24.**

- FN 15 (ceilings missed): 9 non-bold ceilings (§1e) + 6 bold ceilings
  (p77 blk180 vmod 0.015, p78 blk188 vmod 0.001, p78 blk190 vmod 0.010 —
  all pitch 30.592 with tiny vmod; p81 blk203, p83 blk218, p84 blk223 —
  pitch-21.032 table captions whose true phase is 0.05, not the model's 0.02).
- FP 9: 5 floors (p1 blk1, p13 blk44, p78 blk191, p90 blk247, p95 blk267)
  + 4 of the 6 dec=+2 chunks (which R1 moves one step toward Word — see §4).
- R1 does NOT work at phase 0.02 (the engine's current phase): `vmod02`
  for bold 39.902 ceilings vs floors overlaps fully (C min 0.003, F max 0.067).
  It only separates at the height-model phase, so it cannot ship without the
  phase model — and the phase model cannot ship without R1, the Group-B
  discriminator and the boundary fixes (§5).

### 1e. The 9 non-bold ceilings — no separator

All pitch 26.523/30.502/20.970, desc_mod 0.088 (8) or 0.098 (1): p12 blk37/38/39,
p77 blk183/187, p78 blk187/194, p79 blk196, p81 blk206. Within non-bold
desc_mod = 0.088 (n=82: 8 C / 74 F) vmod overlaps fully (C 0.050–0.115,
F 0.008–0.118); pitch splits only partially (26.523/30.502: 8 C / 3 F).
They sit on chapter-start pages (p12, p77–79) and a caption (p81 blk206) —
the same pages where the +2 chaos lives (§4). No per-chunk feature separates
them; they are part of the same unexplained page-level effect.

### 1f. Clean sub-rule outside 39.902: bold 14 pt (pitch 21.032, sz 28)

13/13 ceiling. All satisfy R1 except p83 blk218 / p84 blk223 (true phase 0.05,
see §3) and p81 blk203 (true phase 0.05 — table page, §3).

## 2. Group-B DROP discriminator — "follows a table" REFUTED; no clean discriminator

The DROP rule at the height-model phase fires on 77 chunks: 57 true drops,
20 false drops (round 37's 59 drops: the rule predicts 57, missing blk110/
blk119 with vmod 0.073/0.063 just above the 0.06 gate).

- **"Following body text vs a table" is refuted.** Only 5/59 drops follow a
  table (`prev_type='tbl'`); 54/59 drops follow body text, exactly like all
  20 false drops. Predicting DROP iff prev=tbl: TP 5, FN 54, FP 0 — useless.
  With the deeper `table_within_2` (a table among the 2 preceding blocks,
  which catches the "يتضح" paras whose caption paragraph sits between the
  table and the paragraph): drops 6/57, false 1/20 — no separation.
  `next_table_within_2` (a table follows the paragraph): 9 drops, 0 false —
  one-sided, covers only 9/57.
- **Pitch 39.785 splits nearly cleanly by phase:** drops 31 @ φ 0.02, 9 @ 0.05,
  1 @ 0.07; false drops 9 @ 0.07, 1 @ 0.10. A gate "DROP ⟺ φ ≤ 0.05" keeps
  40/41 drops and 0/10 false drops for this pitch (1 error: p15 blk57, the
  lone true drop at φ 0.07, vmod 0.008 — the smallest vmod of the group).
  But for pitch 20.970 the phase does NOT split at all (drops 6 @ 0.02 /
  3 @ 0.05 / 7 @ 0.07; false 3 @ 0.02 / 2 @ 0.05 / 3 @ 0.07 / 2 @ 0.10; vmod
  fully overlapping: drops 0.007–0.050, false 0.007–0.057).
- Best exhaustive separator among the 77 rule-firers: `vmod02 ≤ 0.068`,
  err 10 (fp 6, fn 4); best pair `vmod02 ≤ 0.068 AND sb ≤ 5`, err 8
  (fp 3, fn 5). No plausible mechanism (it mixes the phase-0.02 remainder
  into a rule derived at the height-model phase), and 8 errors is not clean.
- The 10 pitch-20.970 false drops (p85 blk228, p92 blk257/260/261, p95
  blk274/275/276/278/279, p96 blk283) vs the 11 body-following pitch-20.970
  drops include same-page pairs (p95 has drop-bullets blk270/272 AND
  false-bullets blk274–279) — not a page effect, not a content effect
  (Word cannot decide by content), and no layout feature in the 45-feature
  table separates them. **No Group-B discriminator exists in this data.**

## 3. Height-model boundary errors — the 4 BAD pages are NOT a T mis-estimate

Fine T scan (pages 12–85, first-3-transitions exact): T = 163.0–164.0 all give
68/72 with the SAME 4 BAD pages — **p24, p82, p83, p85**. T = 162.5 gives
67/72 (adds p71); T = 164.5 collapses to 56/72. The plateau is flat: no
single T fixes them. Per-page T: p82 is exact for T ∈ [165, 167.5] only;
p24, p83, p85 are exact for NO T in [155, 175].

- **p24, p83, p85: the page does not start at phase 0.02.** p24's first body
  baseline is at y = 295.61 with phase 0.05 (pred transition [4], obs [3]);
  p83/p85 start at phase 0.05 (first baseline 274.25; pred [7], obs [6]).
  The model assumes the page starts at 0.02 and the first jump fires at
  h > T; these pages have already jumped once before their first body line.
  p84 (same shape) is exact (pred [7], obs [7]).
- **p82: the 2nd transition is one line late** (pred [5,6,13], obs [5,7,13]).
  The page has a table in the middle (Word baselines jump 181.82 → 397.61);
  the transition at line 6/7 sits just after the table.
- **Origin confirmed: first baseline.** Alternative origins at T = 163.5:
  first line top (first baseline − asc) 11/72, page-top margin 72 only 8/72,
  vs first baseline 68/72.
- **Table pages 86–91: the height model does not apply.** Word has 9 phase
  transitions on p86–89 while the model predicts 2–3 (p86 obs [9,10,12,14,15,
  19,20,24,25] vs pred [12,24]). p90 is exact (pred [6,13] = obs). p91 is
  close (pred [7,14,21], obs [7,14,20,21,22,23] — 3 extra transitions
  inside/after Table 12). The phase evidently advances through table rows
  as well as body lines.
- **blk265 (p93, +0.03 under the phase model):** a phase-boundary case —
  its first line sits just above the 163.5 threshold; Word's phase there is
  0.02, the model predicts 0.05 (its word_phase_first is 0.02; it is also
  one of the 3 pitch-20.970 drops at φ 0.05 in §2, and the only drop in the
  18-regression list of §5).
- **Lead for round 39:** accumulate the height model over ALL lines on the
  page (body + table-row baselines), not just body baselines. That would
  explain p24/p83/p85 starting at 0.05 (a jump already fired inside the
  table/figure region above the first body line) and the transition storm
  on p86–89. Table-row first baselines were re-derived in round 36
  (`task3b.py` method); the test needs them per page.

## 4. dec=+2 bold headings — both proposed fixes REJECTED with numbers

The 6 chunks (p1 blk4/10, p77 blk182/184/186, p78 blk193): all bold, sz 32,
pitch 26.602 (single) or 30.592 (1.15×), asc 18.875, desc 7.727,
asc_mod 0.035, desc_mod 0.047, cur_dy −0.15…−0.32. They need +2 steps
(Word is at floor + 0.24); a δ ≈ 0.22–0.25 would explain all six
(intersection of their δ-intervals is [0.216, 0.250)), but no such δ exists
in the font metrics, and no feature separates them from the +1s/0s with the
same metrics.

- **Widening the DROP band's desc lower edge 0.05 → 0.047: REJECTED.**
  It would make the DROP rule fire for 3 of the 6 (blk4, blk186, blk193 —
  vmod < 0.06), moving them DOWN one step: dy −0.27 → −0.39, −0.20 → −0.32,
  −0.32 → −0.44 — AWAY from Word (Word needs −0.03, +0.04, −0.08). The
  other 3 (blk10, blk182, blk184) have vmod ≥ 0.06 so it does not fire.
  Worse: widening newly fires the DROP rule on **42 chunks total: 24 floors
  + 15 ceilings + 3 +2s** — 39 correctly-placed chunks would newly DROP
  (each regressing by 0.12). **0 of 6 fixed, 3 made worse, 39 newly broken.**
- **A bold-heading +2 rule (bold & desc_mod 0.047 & sz 32): REJECTED.**
  It hits 77 chunks — 39 ceilings, 32 floors, 6 +2s. It would move 71
  correctly-placed chunks +0.12 to fix 6. desc_mod 0.047 is not exclusive
  to the +2s: 79 chunks have desc_mod ∈ [0.04, 0.05), all bold, by dec
  40 ceiling / 33 floor / 6 +2.
- The +2s live on p1/p77/p78 — the same pages as the unexplained non-bold
  ceilings (§1e). R1 improves 5/6 of them by one step (see §5); none becomes
  exact. They remain unexplained, pending the same unknown mechanism.

## 5. Combined pipeline test — phase + R1 + DROP φ-gate: 227/275 exact, 18 regressions — NOT shippable

`pipeline.py`: first baselines, n = 275, current engine 114 exact.

| variant | exact | improved | regressed |
|---|---|---|---|
| phase model only (r37 replication) | 114 → 174 | 80 | 47 |
| phase + R1 | 114 → 218 | 116 | 27 |
| **phase + R1 + DROP φ-gate (39.785, φ ≤ 0.05)** | **114 → 227** | **125** | **18** |
| phase + DROP φ-gate only | 114 → 183 | 89 | 38 |

R1 fixes 22 of the 27 ceiling regressions; the φ-gate fixes all 10 of the
regressing 39.785 false DROPs and costs blk57 (the lone true 39.785 drop at
φ 0.07).
The 18 remaining regressions (each exactly one grid step, 0.12, except blk265
at +0.03):

- 5 R1 false-positive floors: p1 blk1 (+0.00 → +0.12), p13 blk44 (−0.08 →
  +0.12), p78 blk191 (−0.03 → +0.12), p90 blk247 (−0.05 → +0.12),
  p95 blk267 (+0.00 → +0.12).
- 5 ceiling misses (all non-bold): p12 blk38/39, p77 blk187, p78 blk194,
  p81 blk206 (all −0.05…−0.08 → −0.12).
- 6 pitch-20.970 false DROPs: p92 blk260, p95 blk274/275/276/278/279
  (all → −0.12).
- 1 gate casualty: p15 blk57, true drop (−0.05 → +0.12).
- 1 phase-boundary: p93 blk265, true drop (+0.00 → +0.03).

Per-page under the pipeline: **p86–89 and p91 go fully exact (0 regressions)**;
p90 4/5 exact; p12 3/6 exact (blk35 fixed by R1, blk37 improved −0.15 → −0.12,
blk38/39 regress); p77 2/8 exact, p78 2/8 exact; p95 7/13 exact (6 regress);
p1 5/8 exact. The combination is the strongest yet (227/275 = 82.5% exact,
vs 114/275 = 41.5% now), but 18 regressions violate the revert-if-regresses
rule, so **nothing ships**. Note R1 as measured uses the Word-derived
`lines_above`; an engine version would need WC's own line index on the page,
and would have to be re-verified (the two coincide on this data except at
page tops, e.g. p1 blk1 has lines_above = 1 but is the first chunk).

## 6. Root cause per worst page (updated evidence)

- **p91 (0.9626):** the Table 12 caption blk254 is a bold-21.032 ceiling —
  the pipeline fixes it exactly (cur −0.05 → 0.00). The post-table para
  blk253 is exact under the phase model (a true drop). What remains is the
  known non-layout residual (round 36): Table 12 "(…)" font substitution
  (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no layout fix
  exists) + para 698 phase/dy + combining-mark Tm structure. No engine
  change shipped, so the measured SSIM is unchanged.
- **p87 (0.9712), p88 (0.9717), p89 (0.9724):** the post-table "يتضح"
  paragraphs (blk235/238/241) are true drops and go exact under the phase
  model (cur +0.07 → 0.00); no regressions on these pages under the pipeline.
  Their root cause is confirmed as the phase input to the DROP rule, not
  table geometry (round 37) — but the fix cannot ship until the 18
  regressions in §5 are resolved.
- **p12 (0.9723):** blk34 exact, blk35 fixed exactly by R1, blk36 exact,
  blk37 improved (−0.15 → −0.12) but not exact, blk38/39 still regress under
  the phase model (non-bold ceilings, §1e). p12 is now isolated to its three
  non-bold ceilings (pitch 26.523, desc_mod 0.088).

## 7. What remains / next step

1. **User go-ahead → probe34 guest run → `probe34_readout.py`.** Still
   blocked (rounds 34–35). It settles the DROP/floor discriminator (§A/B)
   and 10 pt Latin (§C). A ceiling probe (same design, vmod sweep on
   bold 39.902 at fixed phase) and a body-20.970 probe (DROP vs floor on
   the p95-bullet pattern) are now also needed — the thesis data alone
   cannot separate the 20.970 false drops (§2) or the non-bold ceilings
   (§1e).
2. **Phase model, unblocked by:** (a) accumulating height over ALL page
   lines incl. table rows (§3 lead — explains p24/p83/p85 and the p86–89
   transition storm); (b) a Group-B discriminator for pitch 20.970 (the
   φ-gate covers only 39.785); (c) the 5 R1 false positives (blk1, blk44,
   blk191, blk247, blk267) and the 5 non-bold ceiling misses; (d) the +2
   mechanism. The phase+R1+gate combination (227/275 exact, 18 regressed)
   is the current best pipeline and the benchmark for round 39.
3. Then: release build (never while the VM is up), re-render the thesis,
   re-measure with the Phase 11 method, verify 100 pp and no regressions.

## Checks run

- Reference md5s verified unchanged at the end of the round:
  `thesis-final-v3.docx` 99c2d9b97ebc6b7bc10b082fdbb3badb;
  `thesis-final-v3-gridfix.pdf` bc2d013b38c5b3504a7010d0cf948103.
- Fonts verified present at the start of the round (Simplified Arabic 2 faces,
  Carlito 4, Times New Roman 4 in `fc-list`); no reinstall needed.
- No engine code changed, so no rebuild / re-render was run (the r61 render
  in `~/workspace/r34-scratch/sm-thesis-debug.pdf` is the measurement
  baseline; **SSIM mean 0.9821, 100 pp, 0 improved / 0 regressed — unchanged**);
  no repo checks re-run. The Win7 VM stayed down throughout (no QEMU
  process). No GitHub push (parent handles pushes). No scratch files
  committed (§35). No guest script contents re-emitted.
