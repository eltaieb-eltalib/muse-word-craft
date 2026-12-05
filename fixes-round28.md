# Fixes round 28: the 0.12 pt grid — mechanism PROVEN, fix REVERTED (it regressed)

**Round 28 (2026-12-05). Engine r48. The mechanism behind the ~0.15 pt constant offset was
FOUND and PROVEN in synthetic probes, implemented, measured on the thesis — and REVERTED,
because it regressed the thesis overall. r48 vs r47: mean SSIM 0.9789 → 0.9779 (−0.0010),
12 pages improved >0.002, 32 pages regressed >0.002, 56 neutral; pages ≥0.97 fell 90 → 80;
min 0.9580 → 0.9546; pixdiff mean 1.699 → 1.777; bbox median |dy| 0.07 → 0.08 pt. Page count
stays 100 pp. p91 0.9580 → 0.9546 (−0.0034), p49 0.9671 → 0.9612 (−0.0059), p67 0.9678 →
0.9616 (−0.0062) — all three targets REGRESSED. Per the round rule a regressing fix is not
kept: the engine changes were reverted, and the tree is back at the Round 27 engine (r47).
This report records the mechanism, the proof that it works where it fires, why it regressed,
and the next step.**

Reference (unchanged): docx `~/workspace/sm-purchase-analysis/thesis-final-v3.docx`
(282,659 B, md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`); Word 2013 PDF
`thesis-final-v3-gridfix.pdf` (100 pp, md5 `bc2d013b38c5b3504a7010d0cf948103`).
Renders: `fixes-round28/sm-thesis-wordcraft-r48.pdf` (100 pp, md5
`e12cf0cc3627931fc173f0431e28aa84`, the reverted engine — kept as evidence); metrics
`fixes-round28/metrics.json` / `metrics.csv` (script `fixes-round28/scripts/compute_metrics.py`,
copied from round 27; alignment identity 1:1 — both 100 pp).

Baseline for this round is r47 (Round 27, commit `85e8297`): mean 0.9789, median 0.9759,
min 0.9580, 90 pages ≥0.97, 100 ≥0.95.

## The mechanism (PROVEN in synthetic probes — probe28/28b/28c/28d)

Word 2013 lays a paragraph's lines on a **1/600-inch (0.12 pt) grid**: consecutive baselines
differ by multiples of 0.12 pt, cumulatively from the paragraph's first baseline. Measured
exactly (fontmap Tm) on synthetic probe documents rendered in Word 2013 in the Win7 VM
(`~/workspace/r28-scratch/probe28*.docx` / `probe28*-word.pdf`):

- p1 (SA16, 1.5×): Word pitches 39.84, 39.72, 39.84, 39.72 (alternating, mean 39.78);
  WordCraft uniform 39.78/39.79. dy per line (WC−Word): [+0.14, +0.08, +0.15, +0.09, +0.16].
- The pitch quantization is cumulative from the first baseline, NOT absolute to the page:
  `baseline(n) = first + round(n×pitch/0.12)×0.12` fits p1–p4. All body baselines are
  ≡ +0.02 (mod 0.12); header/footer Tm values are NOT on that grid — the grid applies to
  flow-layout text lines only.
- The first baseline itself is snapped to the grid (0.02 + k×0.12), and for some
  (pitch, ascent, descent) combinations it sits **one grid step lower still (DROP)**:
  Reg16 1.5×–1.9× DROP (Word 90.74, one step below the floor 90.86, delta 0.135);
  Reg16 1.0×–1.45× and 2.0× FLOOR (delta 0.015); Reg11 1.5× FLOOR (delta 0.117);
  Reg11 1.7× and Bold11 1.5× UPPER (Word = ceiling, delta −0.003); Bold20 1.5× DROP
  (delta 0.174). TNR10/Carlito10 Latin show a separate, accumulating mechanism
  (WC first baseline ~1.15–1.27 pt too low, pitch ~0.4–0.7 pt/line too tall) — NOT the grid.
- DROP rule, re-derived from the 24 probe28c points (7 DROP, 15 FLOOR, 2 UPPER, 0 mismatches):
  `pitch_mod > 0.06 AND 0.02 < asc_mod < 0.08 AND 0.05 < desc_mod < 0.09`, where the mods are
  the pitch / ascent / descent modulo 0.12 pt (SA asc 2416, desc Reg 979 / Bold 989, upm 2048).
  It is a FIT to 24 points, not a derived law. The earlier summary's version of the rule
  (without the asc/desc bounds) fails on Reg11 1.5× (predicts DROP, actual FLOOR).
- The offset splits by font/size (992 matched words, `dxdy_font28.py`): SA 16 Regular
  medDx +0.06 / medDy +0.05…+0.07; SA 11 (tables) medDx −0.163 / medDy +0.149; SA Bold 16
  medDx −0.13…−0.22 / medDy −0.03…−0.09. Footer Tm matches nearly exactly (dx −0.0005,
  dy +0.048) — the offset is in flow layout, not a global page translation.
- First-word content does NOT determine the deficit (probe28b P10 deep-descender 'يجيب' and
  P11 no-descender 'الله' are identical to control P1). space_before at page top is ignored
  by Word too (probe28 p5 identical to p1 in both). The thesis's 1.15× lines are NOT affected
  by the DROP (probe28d P1: FLOOR, delta ~0.02). Thesis p50 body starts at 90.74, the DROP
  value, exactly like probe p1.

## The proof that the mechanism works where it fires — p72

p72 (improved +0.0093, the largest gain): Word first baseline 90.74, r47 90.88 (dy +0.14),
r48 **90.74 (dy 0.00)**; subsequent baselines Word [130.58, 170.30, 210.14, 249.86],
r48 [130.58, 170.30, 210.14, 249.86] — **EXACT MATCH on every line**. The pitch quantization
+ DROP snap, firing together on a fresh page-top paragraph, erase the offset completely.
That is the mechanism working, not a coincidence.

## What was implemented (r48 — REVERTED, kept here as evidence)

Two changes, both baselines-only (the line boxes, the paragraph height and the flow were
deliberately untouched, so pagination cannot change):

1. **Pitch quantization** (`crates/layout/src/para/lines.rs`, `Breaker::quantize_line_grid`,
   called at the start of `finish`): each line's baseline is snapped to the 0.12 pt grid,
   cumulatively from the paragraph's first baseline —
   `baseline_q(n) = anchor + round((baseline(n) − anchor)/0.12)×0.12`. Scoped to
   right-to-left paragraphs only (`self.rtl_para`): the grid was measured on Arabic text, and
   the Latin probes show a different mechanism. An earlier version that also quantized the
   line TOPS (and the paragraph height) broke 4 tests — joined paragraphs, split-row cell
   continuations, a paragraph continued onto the next page, and a split-footnote widow — so
   tops were left alone. A version that quantized all paragraphs broke the
   `multiple_line_spacing_adds_its_leading_below_the_text` test (baseline−top must stay
   constant for Latin multiple spacing), which is why the RTL scope exists.
2. **DROP anchor snap** (`crates/layout/src/flow.rs`, `drop_anchor_delta` /
   `first_baseline_drops`, called in `emit`): for a paragraph's first chunk (`l0 == 0`)
   starting at the top of a page (`pb.at_page_top()`), when the DROP rule fires for its first
   line's (pitch, ascent, descent), all the paragraph's line baselines shift down by
   `(first_baseline − floor) + 0.12` via `Arc::make_mut` (the shared layout is cloned, never
   mutated in place). Skipped when the first line carries an inline object: a picture sets
   `text_asc` to the picture's height, which is not a font metric — the DROP rule misfired
   on picture lines (a 100 pt picture's line shifted −0.14) and broke two picture tests
   before the gate was added. Only multiple line spacing is covered (the probe measured
   only that).
3. Two §29 tests (`crates/layout/src/tests.rs`): `line_baselines_sit_on_the_0_12pt_grid`
   (consecutive baselines differ by multiples of 0.12 pt; verified to fail without the
   quantization) and `page_top_first_baseline_drops_in_the_measured_band` (the DROP predicate
   on the four probe values; verified to fail when the pitch threshold is moved 0.06 → 0.07).
   Both were reverted with the engine changes, so the suite stays green.

Checks on the reverted engine (before the revert, with the fix in): `cargo check`,
`cargo fmt --all --check`, `cargo clippy -p wordcraft-layout --all-targets -- -D warnings`
clean, `cargo xtask layers` OK (19 crates). Full layout suite with the fix: 931 passed /
3 failed (the pre-existing hyphenation failures) — the fix itself introduced no test
failures after the tops→baselines-only change and the picture gate. After the revert the
suite is back to 929 passed / 3 failed (Round 27 baseline).

## The measured regression (r48 vs r47, 100 pp both)

- Mean SSIM 0.9789 → **0.9779** (−0.0010); median 0.9759 → 0.9767 (+0.0008);
  min 0.9580 → **0.9546** (−0.0034); pixdiff mean 1.699 → 1.777; bbox median |dx| 0.13 pt
  (unchanged), median |dy| 0.07 → **0.08 pt**.
- Pages ≥0.97: 90 → **80**; pages ≥0.95: 100 → 100.
- Improved >0.002: **12 pages** — p28 (+0.0028), p36 (+0.0060), p39 (+0.0061), p43 (+0.0029),
  p45 (+0.0029), p48 (+0.0024), p58 (+0.0061), p61 (+0.0062), p72 (+0.0093), p75 (+0.0030),
  p78 (+0.0032), p85 (+0.0033).
- Regressed >0.002: **32 pages** — p19 (−0.0027), p20 (−0.0059), p22 (−0.0028), p25 (−0.0028),
  p26 (−0.0031), p27 (−0.0025), p30 (−0.0057), p32 (−0.0030), p34 (−0.0064), p35 (−0.0062),
  p37 (−0.0063), p38 (−0.0063), p40 (−0.0063), p41 (−0.0030), p47 (−0.0028), p49 (−0.0059),
  p50 (−0.0059), p51 (−0.0064), p53 (−0.0032), p54 (−0.0061), p55 (−0.0028), p56 (−0.0055),
  p57 (−0.0031), p60 (−0.0031), p62 (−0.0059), p63 (−0.0064), p64 (−0.0058), p66 (−0.0031),
  p67 (−0.0062), p68 (−0.0031), p71 (−0.0034), p91 (−0.0034). 56 pages neutral.
- Targets: p91 0.9580 → 0.9546, p49 0.9671 → 0.9612, p67 0.9678 → 0.9616 — all worse.
  p91's first line already matched (84.98 both); its single-line table rows are not moved by a
  paragraph-level pitch quantization (each row's first line is n=0 in its own cell paragraph),
  so p91 needed the table row-top quantization, which was not implemented.

## Why it regressed (diagnosis, measured)

The mechanism is right (p72: exact), but the **anchor snap does not fire on most pages**.
The DROP snap is gated on `l0 == 0` — the paragraph's first chunk. Most thesis pages do NOT
start with a fresh paragraph: they start with a **continuation line** of a paragraph that
began on the previous page (l0 > 0), so no snap is applied there, and the first baseline stays
at the true position (+0.12…+0.14 above Word's grid). The pitch quantization then quantizes
the continuation's lines relative to the paragraph's first baseline (on the previous page),
which is itself unsnapped — so the whole paragraph sits a constant ~+0.12 above Word, with the
oscillation removed but the constant kept. A constant +0.12 offset on every line measures
worse in SSIM than r47's oscillating +0.08…+0.16 (some r47 lines land near Word's grid by
chance; the constant offset aligns none of them). The 12 improved pages are the ones where
the page starts with a fresh paragraph and the DROP fired (p72 exactly; the others partially,
first baseline 90.88 → ~90.83). The DROP rule itself is a fit, and its firing on thesis
paragraphs (mixed fonts, headings, footnotes) was not verified per paragraph — it may also
fire where Word does not, or fail where Word drops.

Two more things the probes established that this round did NOT fix (left for later rounds):
- **Table row tops (p91):** the row-to-row pitches in Word are multiples of 0.12 pt
  (26.40, 23.52, 23.40, 21.00, 20.88…), while WordCraft's are true values (26.53, 23.47…).
  Fixing them needs the row tops quantized cumulatively in the table layout
  (`layout_table_rows`), a separate site from paragraph layout. A paragraph-level fix cannot
  move a single-line cell's first line.
- **10 pt Latin line height (separate mechanism):** TNR10/Carlito10 Latin lines — WC's first
  baseline ~1.15–1.27 pt too low AND the pitch ~0.4–0.7 pt/line too tall, accumulating
  (probe28d P2/P3). The thesis footnotes do NOT show it the same way (p19 footnote first line
  684.94 Word vs 684.9 WC — essentially exact), so do NOT apply a probe-derived fix blindly.

## Revert (done)

`git checkout -- crates/layout/src/para/lines.rs crates/layout/src/flow.rs
crates/layout/src/tests.rs`. The tree is back at the Round 27 engine (r47, commit `85e8297`);
layout suite 929 passed / 3 failed (pre-existing hyphenation), fmt/clippy/layers clean.
Reference md5s re-verified unchanged after the r48 render. Fonts verified present before the
render (Simplified Arabic Regular + Bold, Carlito, Times New Roman). Release build r48
(`CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli --release`, 16m 29s,
binary 78,767,744 B, md5 `9c18601f040e9c3fafd628e3f8a5e26e`) — superseded by the revert; the
next build from this tree reproduces r47.

## Next step (Round 29)

1. **Per-chunk page-top anchor snap (the gating fault):** the snap must apply to the first line
   on a page even when it is a continuation chunk (`l0 > 0`). That cannot shift the shared
   `ParaLayout`'s baselines (it would move the lines already placed on the previous page), and
   shifting the chunk's origin `y` in `emit` would move the line boxes and cascade through the
   flow. The likely shape is a per-placement baseline shift carried in `Placed::Lines` (or an
   equivalent), applied at render time only. Prototype it on p50/p72 first, before rebuilding
   the whole thesis.
2. **Then re-test the pitch quantization alone** (without the DROP snap) on the thesis: if it
   still regresses, the relative quantization is anchored wrong for continuations too, and the
   anchor problem must be solved first.
3. **Then the table row-top quantization** for p91 (`layout_table_rows`, cumulative 0.12 grid
   from the table top), measured on p91 alone before a full render.
4. Do NOT re-implement a total-fit DP breaker. Do NOT remove `band_b`. Do NOT change the
   horizontal-rules overshoot without a parent judgment call. The 10 pt Latin mechanism stays
   open and unapplied to the thesis.
