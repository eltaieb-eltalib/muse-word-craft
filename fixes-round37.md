# Round 37 — Post-table gap isolated (NOT a table error); p12 isolated (NOT a section-start error); phase mechanism confirmed, ceiling rule missing — measurement-only, no engine fix

**Date:** 2026-12-06. **Scope:** host-side only — NO VM work, NO guest scripts, NO
Win7 VM boot (probe34 Word run still blocked, awaiting the user's plain-words
go-ahead via the parent). **No engine code changed; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Scratch: `~/workspace/r37-scratch/` (`rules.py`, `gap.py`, `phase_test.py`,
`phase_test2.py`, `decisions.py`, `decisions.json`, `phase_test2.json`,
`word-rules.json`, `wc-rules.json`, `document.xml`).
Fonts were wiped by a host replacement at the start of the round and
reinstalled from `~/workspace/fonts/` (Simplified Arabic 2 faces, Carlito 4,
Times New Roman 4 — all verified in `fc-list`, md5s match the recorded
values) before any measurement.

## 0. Corrections to round 36's description of the post-table paragraphs

Round 36 described the "يتضح من الجدول" paragraphs as centered with
"spacing before/after 20 twips = 1 pt". Both are wrong — read from the docx
this round: they are **justified** (`<w:jc w:val="both"/>`), `before="0"`,
`after="120"` (6 pt), `line="276"` (1.15×). The **centered** paragraph is the
table **caption** ("جدول (6)" etc.: `jc=center`, `after="80"` = 4 pt,
`keepNext`). The tables carry **no** `tblCellMar` and no cell `tcMar`
(Word defaults apply) and single 0.5 pt borders (`sz="4"`, `space="0"`).

## 1. Post-table gap decomposition (p86–89, p91) — the table is NOT the error

Method: exact Tm baselines (`word-tm.json` / `wc-tm.json`), table borders
from the PDF content streams (`rules.py` — sequential scanner tracking the
CTM with a q/Q stack; Word draws borders as 0.48 pt filled `re` rects, WC
as 0.5 pt strokes), WC anchor dump (`anchor_table.json`), docx XML.
All y values top-based pt. "Table bottom edge" = Word's bottom-border rect
bottom / WC's last row bottom.

### p86, Table 6 (caption blk230, para blk232) — rendered values

| component | Word | WC | WC−Word |
|---|---|---|---|
| last cell baseline | 438.55 | 438.50 | −0.05 |
| table bottom edge | 448.03 (rect 447.55–448.03) | 448.05 (row bottom; border stroke 447.80) | +0.02 |
| bottom − last baseline | 9.48 | 9.55 | +0.07 |
| post-table 1st baseline | 460.87 | 460.94 (ideal 461.030, shift −0.090) | **+0.07** |
| bottom → 1st baseline | 12.84 | 12.89 | +0.05 |
| total gap (last bl → 1st bl) | 22.32 | 22.44 | +0.12 |

p87/88/89 (Tables 7/8/9) are **identical**: last baseline −0.05, bottom
+0.02/−0.01 (rect 468.55–469.03 vs row bottom 469.02), total gap +0.12,
first-baseline dy **+0.07** on all four pages.

### p91, Table 11 — the control case (para blk251)

Last baseline 228.74 both (+0.00); bottom Word rect 237.86–238.34 vs WC row
bottom 238.35 (+0.01); bottom − last baseline Word 9.60 / WC 9.61 (+0.01);
bottom → 1st baseline Word 12.87 / WC 12.83 (−0.04); total gap Word 22.47 /
WC 22.44 (−0.03); first-baseline dy **−0.03**. Same geometry, same
paragraph style — nearly exact. **If the ascent, cell descent or cell
padding were wrong by 0.07, Table 11 would show it too. It does not.**

### Row geometry agrees; the "last row 0.5 too tall" reading was an artifact

Word's row-boundary rect tops match WC's row tops within 0.09 on every
internal boundary (p86: 96.98/141.38/185.90/251.33/316.73/382.13 vs WC
97.03/141.47/185.91/251.32/316.73/382.14); the table bottom matches within
0.02 (448.03 vs 448.05). Row heights match within 0.08 under the consistent
box-edge definition (top edge = top border's top, bottom edge = bottom
border's bottom: last row 65.90 vs WC 65.91). Measuring rect-top to
rect-top subtracts one 0.48 pt border and falsely reports the last row
0.49 short — that was the round-36 "−0.50" reading. WC's cell composition
is confirmed against Word: top pad 1.5, bottom pad 1.0 (middle rows) /
1.5 (last row, holding the 0.5 bottom border inside the box — `band_b`),
line descent 7.993 = pitch 20.970 − ascent 12.977. SA11 metrics derived:
ascent 12.977, **font** descent 5.258, pitch 20.970 = 1.15 × (12.977 +
5.258). Word's bottom segment 9.48 = 7.993 + 1.0 + 0.48 (border rect) —
agrees with WC's 9.55 within 0.07, and the +0.07 there is the last-baseline
offset (−0.05), not a pad error. **No table-geometry component is 0.07
wrong. No table fix exists from this data.**

## 2. The phase mechanism reproduces the post-table paragraphs EXACTLY

Word's grid phase at the post-table paragraph (Tm baseline mod 0.12):
p86–89 **0.07**, p91 **0.05**. The round-36 height model (transitions at
ideal accumulated height m·T, T = 163.5 pt, sizes +0.03/+0.02/+0.03 from
the page's first baseline) predicts exactly that: p86 h = 461.030 − 84.86
= 376.17 → 2 jumps → 0.07; p87 h = 397.14 → 2 jumps → 0.07; p91 h =
251.329 − 84.86 = 166.47 → 1 jump → 0.05.

With the corrected phase, WC's **existing** `chunk_baseline_shift`
(floor + DROP rule) reproduces Word's first baseline **exactly on all
five paragraphs** (verified in `phase_test2.py`):

| para | v (ideal) | φ | floor(φ) | vmod | DROP? | WC target | Word |
|---|---|---|---|---|---|---|---|
| p86 blk232 | 461.030 | 0.07 | 460.99 | 0.04 | yes | **460.87** | 460.87 |
| p87 blk235 | 482.000 | 0.07 | 481.99 | 0.01 | yes | **481.87** | 481.87 |
| p88 blk238 | 482.000 | 0.07 | 481.99 | 0.01 | yes | **481.87** | 481.87 |
| p89 blk241 | 482.000 | 0.07 | 481.99 | 0.01 | yes | **481.87** | 481.87 |
| p91 blk251 | 251.329 | 0.05 | 251.33 | 0.00 | yes | **251.21** | 251.21 |

At the constant phase 0.02 the same paragraphs floor (vmod 0.09/0.06/0.03,
no DROP) and land +0.07 above Word. **The DROP rule is correct — its only
wrong input was the constant phase.** The post-table +0.07 is a
grid-phase effect, not a table error.

## 3. p12 section-start anchor — NOT a section-start error

- First chunk blk34 (heading "أولاً: الإطار المنهجي للبحث"): tm_dy
  **0.00 — exact**. Page-top anchor is exact: top margin 72 + space_before
  suppressed at page top + ascent 18.875 = 90.875 (Word 90.86).
- blk35 −0.12, blk36 0.00, blk37 −0.15, blk38 −0.05, blk39 −0.08
  (Tm-exact, constant within each chunk). A section-start anchor error
  would put the first chunk off and propagate; instead the first chunk is
  exact and later chunks err by varying amounts.
- The height model predicts Word's phase exactly on all six p12 chunks
  (0.02, 0.02, 0.02, 0.05, 0.07, 0.10). At the corrected phase Word
  **floors** blk34 (vmod 0.015) and blk36 (0.020) and **ceilings** blk35
  (0.037), blk37 (0.050), blk38 (0.088), blk39 (0.115) — one grid step
  above the floor.
- Ideal inter-paragraph gaps (Word vs WC): blk34→35 48.00 vs 47.902
  (+0.098); blk35→36 43.80 vs 43.903 (−0.103); blk36→37 36.60 vs 36.525
  (+0.075); blk37→38 36.48 vs 36.526 (−0.046); blk38→39 36.48 vs 36.525
  (−0.045). All within one grid step: quantization, not spacing geometry.
  Spacing collapses with max(sa, sb) — verified (blk34→35 uses max(4, 8)
  = 8). Docx facts: blk34/35 are Heading2 (style spacing before 160 =
  8 pt, after 80 = 4 pt, line 360 = 1.5×); blk36–39 are 16 pt (sz 32),
  line 240 (single), pitch 26.523 = asc 18.875 + desc 7.648.
- Same −0.12 pattern appears at non-section pages (p78, p82 first chunks
  −0.12) and other section starts are exact (p81, p95 first chunks 0.00;
  p25/p77 first chunks −0.12). **It is per-chunk phase/decision, not a
  section-start rule.**

## 4. Phase-corrected shift, tested globally — NOT shippable (47 regressions)

`phase_test2.py`: recompute every body chunk's `chunk_baseline_shift`
with the height-model phase (f32-exact replication of the Rust math;
style-resolved `allow_drop`; verified against the anchor dump's shifts:
**275/275 match at phase 0.02** — the 9 apparent mismatches in the first
replication pass were f32-boundary (vmod = 0.060) and centered-caption
`allow_drop` artifacts of the debug script, not engine errors). First baseline only, n = 275:

| scope | median \|dy\| | mean \|dy\| | exact (≤0.005) | improved | regressed |
|---|---|---|---|---|---|
| all body chunks | 0.030 → **0.000** | 0.046 → 0.044 | 114 → **174** | 80 | **47** |
| post-table paras | 0.070 → **0.000** | 0.062 → **0.000** | 0 → **5** | 5 | 0 |
| table pages 86–91 | 0.070 → **0.000** | 0.077 → 0.047 | 0 → **11** | 11 | 1 (blk265 +0.03) |
| body pages 12–85 | 0.030 → **0.000** | 0.043 → 0.042 | 101 → 145 | 60 | 37 |
| p12 | 0.065 → 0.120 (worse) | 0.067 → 0.080 | 2 → 2 | 1 | 2 |

Regression classes (all exactly one grid step, new dy −0.12 unless noted):
- **27 × ceiling-rule missing** (Word ceilings, code floors): e.g. p12
  blk38/39, p19 blk84/85, p27 blk114, p35 blk126 — mostly headings
  (pitch 39.902, pitch_mod 0.062) and body paras, vmod 0.055–0.115.
- **16 × false DROP** (Word floors, corrected DROP fires): 10 × pitch
  39.785 (mod 0.065, SA16 1.5×, φ 0.07/0.10 — plausibly one jump too
  many in the phase model) and 10 × pitch 20.970 (mod 0.090, SA11,
  pp85/92/95/96 — the same metrics as the post-table paras that DO drop).
- **3 × bold-heading dec+2** (p1 blk10, p77 blk184/186; new dy −0.24).
- **1 × blk265** (Table 13 post-table para, p93): cur 0.00 → new +0.03 —
  a phase-boundary case (h just above 163.5; Word's phase there is 0.02,
  the model predicts 0.05).

**Decision: do NOT implement the global phase correction.** 47 regressions
violate the revert-if-regresses rule, and the mean |dy| does not improve
(0.046 → 0.044). A "phase correction only for chunks following a table"
gate would fix the 5 post-table paras but is unprincipled (the phase is a
page-level state, not a table property) and still regresses blk265 (+0.03),
so it is not shipped either.

## 5. Decision analysis — what separates floor / ceiling / drop

Word's implied decision at the height-model phase (`decisions.py`,
`decisions.json`, n = 275): floor 146, ceiling 64, drop 59, +2 steps 6.

- **DROP rule at the corrected phase predicts 57/59 drops.** Its 2
  misses (p26 blk110, p31 blk119; vmod 0.073/0.063, both continuations
  l0 = 12/14, φ = 0.02) sit just above the 0.06 vmod gate.
- **20 false drops** (rule fires, Word floors): the 10 pitch-20.970 cases
  are indistinguishable from the post-table drops on every measured
  feature (pitch/asc/desc mods, vmod, sb) — the only visible difference
  is that the post-table paras follow a table and these follow body text.
  That discriminator is unproven as a mechanism.
- **Ceiling (64):** concentrated where the chunk is NOT DROP-eligible
  (desc_mod outside (0.05, 0.10): 54/64) — but no (vmod, pitch_mod,
  asc_mod, desc_mod) separator was found: vmod histograms overlap fully
  across decisions. The only near-clean cell: non-eligible chunks with
  vmod02 ≥ 0.09 ceiling 25/27. The p12 pattern (floor iff vmod ≤ 0.020,
  ceiling iff vmod ≥ 0.037) does not generalise.
- **dec = +2 (6 chunks):** all bold headings with desc_mod 0.047 — just
  below the DROP band's lower edge 0.05 — cur dy −0.15…−0.32 (front
  matter p1 blk4/10, Ch3 headings p77 blk182/184/186, p78 blk193). The
  round-34 bold family, unresolved.
- **Total-offset model rejected:** first baseline + round(total ideal
  offset / 0.12) × 0.12 + J gives 161 exact but 114 chunks > 0.06 off,
  including +39 pt anchor failures on p1 (the page's first ideal baseline
  is not Word's first baseline there). The per-chunk floor-at-φ model
  (174 exact) is better and anchor-free.

## 6. What remains / next step

1. **User go-ahead → probe34 guest run → `probe34_readout.py`.** Still
   blocked (rounds 34–35). It settles the DROP/floor discriminator (§A/B)
   and 10 pt Latin (§C); a ceiling probe (same design, vmod sweep on
   non-DROP-eligible metrics) is now also needed for the 64 ceiling cases.
2. **Phase fix, unblocked by:** (a) a ceiling rule with a proven
   discriminator; (b) the height model's boundary errors (the 4 BAD pages
   from round 36 + blk265 here — transitions firing one line early/late);
   (c) the Group-B DROP discriminator (same metrics, opposite decision).
   Until then the phase correction stays a measurement result, not an
   engine change — even though it reproduces the four worst pages'
   paragraphs exactly.
3. **p91** stays the worst page by SSIM (0.9626) with no layout fix
   available (round 36: font-substitution residual + para 698 phase/dy +
   mark Tm structure; this round adds: its Table 12 caption blk254 is a
   ceiling case the phase fix would move from −0.05 to −0.12).
4. Then: release build (never while the VM is up), re-render the thesis,
   re-measure with the Phase 11 method, verify 100 pp and no regressions.

## Checks run

- Reference md5s verified unchanged at the end of the round:
  `thesis-final-v3.docx` 99c2d9b97ebc6b7bc10b082fdbb3badb;
  `thesis-final-v3-gridfix.pdf` bc2d013b38c5b3504a7010d0cf948103.
- Fonts verified present at the end of the round (reinstalled after a host
  replacement at the start: Simplified Arabic 2 faces, Carlito 4, Times
  New Roman 4 in `fc-list`).
- No engine code changed, so no rebuild / re-render was run (the r61 render
  in `~/workspace/r34-scratch/sm-thesis-debug.pdf` is the measurement
  baseline); no repo checks re-run. The Win7 VM stayed down throughout
  (no QEMU process). No GitHub push (parent handles pushes). No scratch
  files committed (§35).
