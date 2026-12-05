# Round 32 — centered-caption gate for the DROP rule (r57)

## Summary

Round 32 fixes the rule-C over-fire on centered figure captions (p83/p84, +0.02 → −0.10
in round 31): a centered paragraph does not DROP unless it follows a table or has a
large space before it. Two further fixes built on probe32/probe32b evidence — a
narrowed cell-DROP threshold (0.05 → 0.044) and an UPPER rule for high-grid-phase
baselines — were measured on the full thesis, found to regress more lines than they
fixed, and **reverted**; the reverted build (r56) is kept as evidence in
`fixes-round32/r56-reverted/`. The shipped engine (r57) is the centered gate only.

**Measurement (r57 vs r55, same Phase-11 method): page count stays 100 pp; SSIM mean
0.9821 → 0.9821 (Δ 0.000000 to 6 dp — a 0.12 pt shift is 0.25 px at 150 dpi, below
SSIM resolution); median 0.9804; min 0.9626 (p91); no page regresses.** The real
movement is in baselines: 58 words on 6 pages (p11, p81, p83, p84, p85, p90), all
centered captions or divider headings, move +0.12 pt onto Word's positions
(dy +0.10…+0.25 → −0.02…+0.05 by exact Tm/bbox).

## 1. The centered-caption gate (SHIPPED, r57)

### The problem

Rule C (round 31) drops a chunk's first baseline one grid step when its metric bands
and `vmod < 0.06` agree. Recomputed from the r54 snap dump (704 chunks, pages 1–84),
204 chunks DROP, of which **16 chunks / 8 distinct blocks are centered**
(`jc=center`): blocks 32, 33 (28 pt divider headings), 199 (divider title), 206, 216,
221, 226, 245 (figure captions "شكل (1)/(3)/(4)/(5)/(6)..."). Per-line dy (r55 vs
Word): the captions OVER-FIRE — block 206 (p81, dy −0.12), 216 (p83, −0.10), 221
(p84, −0.10), 226 (p85, −0.10), 245 (p90, −0.12); r54→r55 confirms they were +0.02
(floor, correct) in r54 and −0.10 (drop, wrong) in r55.

### Why not a blanket `jc=center` gate

Block 199 (centered divider title "عرض وتحليل نتائج الدراسة", p80) DROPS CORRECTLY
in Word: dy +0.13 (floor) in r54 → +0.01 (drop) in r55. A blanket gate would move it
back to +0.13 and regress p80 (currently 0.9966). Blocks 32/33 (p11 divider headings)
also over-fire in the drop direction (dy −0.18/−0.23/−0.25) but the residual exceeds
−0.12 and grows down the page, so a second mechanism (accumulating pitch error on
28 pt lines) also contributes there.

### Probe evidence (probe32, probe32b — Word 2013)

All probes are SA11 1.15× centered targets whose natural vmod sits in the DROP zone
(0.017–0.047), so WC drops them; Word's outcome decides the gate:

| probe | setup | Word | WC |
|---|---|---|---|
| A1 | page-top pair (title + target, before=1) | FLOOR | DROP |
| A2 | mid-page after 3-line body para | FLOOR | DROP |
| A3 | after a chart image | FLOOR | DROP |
| A4 | after a 1×1 table (before=0) | DROP | DROP |
| P1 (32b) | 3-line 'تمهيد' + target before=358 | DROP | DROP |
| P2 (32b) | new section + target before=1 | FLOOR | DROP |
| P3 (32b) | 1×1 table + target before=2 | DROP | DROP |
| P4 (32b) | chart + target before=1 after=200 | FLOOR | DROP |

Chart adjacency is NOT the discriminator (A3 floors); page-top vs mid-page is NOT it
(A1 and A2 both floor); section break is NOT it (P2 floors). What separates the
dropping centered paras from the flooring ones: **table adjacency** (A4, P3) and
**large space before** (199: before=360; P1: before=358). The thesis's centered
paras by before-spacing (860 paras): before=0: 50, before=20: 422 (table cells),
before=40: 62, before=80: 6 (all empty paras), before=360: 2 only (paras 198/199).
The gate threshold (10 pt = 200 twips) sits in the observed gap (80, 360] twips — a
fit, not a derived law.

### Implementation (`crates/layout/src/flow.rs`, `chunk_baseline_shift`)

`chunk_baseline_shift` takes a new `allow_drop: bool`. At the emit site, a centered
paragraph may drop only when it is the first chunk (`l0 == 0`) after a table (the
previous body block is `Block::Table`) or its declared `space_before >= 10.0` pt;
every other paragraph always may drop. §29 test
`centered_paragraph_does_not_drop` (an 11 pt drop-zone line floors at 105.98 with
the gate off, drops to 105.86 with it on); verified it FAILS when the gate is stubbed
out.

### Measured effect (r57 vs r55, exact Tm/bbox vs Word)

| page | line | dy r55 | dy r57 |
|---|---|---|---|
| p11 | divider heading "اولاً: الإطار المنهجي" | +0.23 | +0.11 |
| p11 | divider heading "ثانياً: الدراسات السابقة" | +0.25 | +0.13 |
| p81 | caption "شكل (1)..." | +0.12 | 0.00 |
| p83 | caption "شكل (3)..." | +0.10 | −0.02 |
| p84 | caption "شكل (4)..." | +0.10 | −0.02 |
| p85 | caption "شكل (5)..." | +0.10 | −0.02 |
| p90 | caption "شكل (6)..." | +0.17 | +0.05 |

p11 improves but keeps a +0.11/+0.13 residual — the second mechanism on 28 pt
divider lines is still open (see §4). p80 (block 199) is unchanged (still drops,
dy +0.01): the gate's exceptions work as designed.

## 2. Cell-DROP threshold 0.05 → 0.044 (TESTED in r56, REVERTED)

### The evidence for narrowing

Two cells floor in Word at vmod just below 0.05 while the rule drops them:
probe32 B5's mini-table row-1 item cell (natural 107.947, vmod 0.047, Word 107.90
vs WC 107.78) and the thesis Table 7 row-1 item cell (v=155.949, vmod 0.049,
WC 155.78 vs Word 155.90, dy −0.12; same cell on p88). Probe30 said cells drop at
vmod 0.00–0.04, so the threshold looked like it sat in (0.04, 0.047].

### Why it was reverted

The r56 full-thesis measurement (mean SSIM +0.000003, 237 words moved on 17 pages)
showed the narrowing fixes ~7 cell first lines (p86–p89, p93: dy +0.07 → −0.05) but
regresses ~10 others that DROP at the same vmod (thesis p16/p17/p18 table lines:
dy 0.00/−0.12 → −0.10/−0.24; p86–p89 item-cell third lines: dy −0.05 → −0.17).
The improvements are ~0.02 each; the regressions are ~0.10–0.12 each. **vmod alone
does not separate the flooring cells from the dropping ones** — the discriminator
(row position? pitch? preceding row height?) is unknown. The threshold is back at
0.05 and the miss is recorded in the `cell_first_baseline_drops` doc comment; the
§29 test for the narrowed threshold was removed with the change.

## 3. UPPER rule for high-grid-phase baselines (TESTED in r56, REVERTED)

### The evidence for UPPER

Probe32 C6 (SA11 1.1×, pitch 20.058, vmod 0.117, page-top) stays at its natural
baseline in Word (84.98) while WC floors it to 84.86; the probe32 B anchors at
vmod 0.117 stay natural when their space after is 1 or 3 twips (advance remainder
0.020 / 0.000) and floor when it is 0, 2 or 4 twips (0.090 / 0.070 / 0.050). The
thesis Table 7 title (block 233, pitch 21.032, vmod 0.117) also stays natural in
Word (84.98 vs WC 84.86). The r56 rule was: UPPER ⟺ `vmod > 0.10` AND
`(pitch + space_after) mod 0.12 < 0.04`.

### Why it was reverted

1. **It misses its design target.** Block 233's space after is 4.0 pt (80 twips),
   not 6.0 pt as assumed, so its advance remainder is 0.072, not 0.032 — the rule
   floors it and it never moves (still dy −0.12 in r56).
2. **It fires falsely.** It UPPERs 13 thesis chunks; Word floors at least four of
   them: the abstract heading (block 22, p5, vmod 0.117, Word 84.86 vs r56 84.98),
   body lines at vmod 0.102–0.108 (blocks 61, 69, 286 — Word floors, r56 leaves
   natural, dy 0.00 → −0.10/−0.11).
3. **No (vmod, advance) rule fits.** The Table 7 title and the abstract heading
   share vmod 0.117, pitch 21.032 and center alignment, yet Word treats them
   oppositely (natural vs floor). Their advance remainders (0.072 vs 0.032) point
   the WRONG way: the larger remainder UPPERS, the smaller floors — the opposite
   of the probe32 B-series pattern. UPPER is recorded as an open residual, not
   guessed. The §29 test for it was removed with the rule; the reverted code and
   its rationale are in the `chunk_baseline_shift` doc comment.

## 4. What remains (open residuals)

- **p91 (0.9626, worst page).** Table 12 "(…)" second lines at +1.9–2.0 are a
  font-substitution residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt;
  digits match exactly) — no layout fix exists. Body first baselines on p86–p93
  at vmod 0.117 stay natural in Word (the UPPER cases of §3) — no clean rule yet.
- **p87/p88 (0.9712/0.9717).** Table 7 row-1 item cell (vmod 0.049) floors in
  Word while the rule drops it; other cells at the same vmod drop — the cell
  discriminator is unknown (§2). The "(…)" paren glyph boxes at +1.93–1.98 are
  the same substitution residual as p91.
- **p11 divider headings** keep +0.11/+0.13 after the gate — a second mechanism
  on 28 pt lines (accumulating pitch error or divider vertical placement).
- **Pitch half-point rounding (B-chain).** Probe32 B1–B5 (30/30 lines) prove Word's
  cumulative rounding is an absolute-floor model — `baseline(k) =
  floor_0.02(v + k·p − 0.05)` — which WC's relative round-half-up does not reproduce
  (Word takes 174 steps where WC takes 175, and vice versa, on the same pitch).
  It cannot be implemented at the quantize site (absolute positions are not known
  at break time) nor at the emit site (`Placed::Lines` carries one shift per
  chunk); it needs per-line baseline shifts through placement into render — a
  refactor for a later round, not a silent tweak.
- **Grid phase 0.02 vs 0.05** (0.03 pt open question) and **p25's +0.12 first
  baseline** (vmod 0.015 — contradicts every UPPER form) are unchanged.
- **Save round-trip (Phase 15)** is still not proven.

## 5. Measurement (r57)

Same Phase-11 method as round 31 (`fixes-round32/scripts/compute_metrics.py`;
Word inputs reused from round 31 — same reference PDF).

| metric | r55 | r57 | Δ |
|---|---|---|---|
| pages | 100 | 100 | 0 |
| SSIM mean | 0.982109 | 0.982109 | 0.000000 |
| SSIM median | 0.9804 | 0.9804 | 0 |
| SSIM min (p91) | 0.9626 | 0.9626 | 0 |
| pages ≥0.95 / ≥0.97 | 100 / 99 | 100 / 99 | 0 |
| bbox median \|dx\| / \|dy\| | 0.13 / 0.07 pt | 0.13 / 0.07 pt | 0 |
| words moved vs r55 | — | 58 (6 pages) | — |
| pages regressed (SSIM) | — | 0 | — |

SSIM does not move because a 0.12 pt shift is 0.25 px at 150 dpi; the baseline
table in §1 is the measurement that matters. Worst pages unchanged: 91 (0.9626),
87 (0.9712), 88 (0.9717), 12 (0.9723), 89 (0.9733).

Checks: `cargo fmt --all --check`, `cargo clippy -p wordcraft-layout
--all-targets -- -D warnings`, `cargo xtask layers` all clean. Layout suite:
933 passed / 3 failed / 2 ignored — the 3 failures are the pre-existing
hyphenation failures (`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`), identical to the
round-31 baseline; the timing test `a_megabyte_long_word_lays_out_quickly`
passes in this run.
Release binary md5 `2c095205c29f39d4aadb23006b1dcae9` (r56 reverted binary:
`ac0543bfa19016d2a36cae6829d19514`).

Reference files verified unchanged: thesis docx md5
`99c2d9b97ebc6b7bc10b082fdbb3badb`; Word 2013 reference PDF md5
`bc2d013b38c5b3504a7010d0cf948103`. Win7 VM shut down cleanly (QMP quit after
`system_powerdown` was ignored); disk `qemu-img check` clean, snapshot
`office-spss-ready` (835 MiB) intact. No temporary probe code remains in the tree
(`WORDCRAFT_SNAP` / `WORDCRAFT_CELL_SNAP` both removed; `git status crates/`
clean of them).

## 6. Next step

The biggest remaining lever is the B-chain absolute-floor rounding (§4): it would
fix the subsequent-line residuals on p87/p88/p91 that no first-line rule can touch,
but it needs per-line shifts through `Placed::Lines` — design that refactor, or
probe the cell-DROP discriminator (first-row vs later-row cells at vmod 0.047–0.049
in a Word probe) before touching the threshold again.
