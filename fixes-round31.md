# Round 31 — the body DROP rule, re-derived for 11 pt lines (p91 body FIXED); gate test REVERTED

**Engine r55. r55 vs r53: mean SSIM 0.9818 → 0.9821 (+0.0003), median 0.9798 → 0.9804,
min 0.9565 → 0.9626 (p91, +0.0061); median |dy| 0.08 → 0.07 pt; pixdiff mean 1.471 → 1.451.
8 pages improved >0.002, 0 regressed >0.002. Page count stays 100 pp. All 100 pages
≥0.95 SSIM, 99 ≥0.97.**

## What this round did

1. **p91 body text — FIXED (rule C).** The body snap's DROP bands were widened to
   include 11 pt lines: ascent band (0.02, 0.08) → (0.01, 0.08), descent band
   (0.05, 0.09) → (0.05, 0.10). p91's body lines move +0.14 → +0.02 (per-line signed dy).
2. **Table 12 "(…)" second lines — root-caused, NO layout fix exists.** The +1.9–2.0
   residual is a glyph-box difference from font substitution (Arial vs Liberation Sans),
   not a baseline error: digits on the same lines match exactly and the baselines match
   within 0.2 pt. Recorded as a font-substitution residual.
3. **Gate-widening test — REVERTED.** Testing `rp.bidi → rp.bidi || bidi_rtl` alone
   (r54) reproduces r52 exactly: p4 +0.0039, p100 −0.0026. One improvement, one
   regression — per the round rule a fix that regresses a page does not ship.

## 1. Correction to Round 30's diagnosis: p91's body text is 11 pt, not 16 pt

Round 30 said p91's body text was "fresh SA16 1.5× chunks where Word drops them".
That was wrong. Paragraph 698 ("يتضح من الجدول (11)…") has `w:sz val="32"` (16 pt
Latin) but **no `w:szCs`**, so for Arabic runs Word falls back to the Normal style's
`szCs val="22"` = **11 pt**; spacing `line="276" lineRule="auto"` = 1.15×. Confirmed
three ways: (a) both Word and WordCraft render the paragraph at 11.04/11.0 pt
(Tm + bbox word height 18.30 pt vs 26.46 pt for true SA16 pages); (b) an isolated
probe docx of para 698 alone rendered by the r53 binary also comes out 11.0 pt with
pitch 21.0; (c) p47/p72 body paragraphs carry `sz=32 szCs=32` (true 16 pt).

The 11 pt metrics: pitch 20.97003125 (= 1.15 × 18.234375), ascent 12.977, descent
5.258. The old DROP bands excluded it on both counts: ascent remainder 0.017 (below
the 0.02 lower edge), descent remainder 0.098 (above the 0.09 upper edge). The vmod
gate (0.029) passed. The bands — not the pitch or the vmod — were the only blockers.

## 2. Rule C: the widened bands, and why the alternatives were rejected

Rule C: `DROP ⟺ pitch_mod > 0.06 AND asc_mod ∈ (0.01, 0.08) AND desc_mod ∈ (0.05, 0.10)
AND vmod < 0.06` (in `first_baseline_drops`, `crates/layout/src/flow.rs`).

Evidence, measured from the r54 snap dump (704 SNAP lines, env-gated debug build —
the dump itself is NOT in r55; the debug code was removed before commit):

- **The asc/desc bands are not load-bearing once the vmod gate exists**, except for
  Bold 16. probe28c re-tabulated with vmod: pitch+vmod-only fits 22/24, the same as
  rule A; the 2 misses are the UPPER cases, missed by both.
- **Rule B (pitch+vmod only) is REJECTED**: it would wrongly drop 103 chunks including
  ~45 Bold 16 ones. A Bold 16 line (descent 7.727, remainder 0.047) sits just below
  the descent lower edge 0.05, and Word takes the FLOOR there — verified on thesis
  pp 12/15 (blocks 34/51: WC 90.875, floor 90.86, Word 90.86). The 0.05 lower edge
  is what keeps Bold 16 floored.
- **The widened edges sit in observed gaps, and are fits, not derived laws.**
  Ascent lower edge 0.01: below the 11 pt 0.017 and above nothing in the data (no
  measured remainder falls in (0, 0.017)). Descent upper edge 0.10: above the 11 pt
  0.098 and below the next value, 0.105. The ascent upper edge stays 0.08: blocks
  5/6 (36 pt/24 pt title text, asc_mod 0.109/0.112) currently match Word and would
  regress if it moved. The vmod threshold stays 0.06 (block 252's vmod 0.050 must DROP;
  a strict <0.05 would miss it).
- **Rule C changes exactly 49 SA11 chunks** (all with vmod < 0.06) vs rule A, all on
  display pages 67–84 (Chapters 3–4, results, references, appendices — including p91
  blocks 251/252). The other 64 SA11 chunks have vmod ≥ 0.06 and correctly stay
  floored. Front-matter/Chapter 1 SA11 chunks are unaffected.
- **probe28c fit is unchanged (22/24).**

Exact values for p91 para 698 (block 251, display p77): `v=251.329 pitch=20.970
asc=12.977 desc=5.258 vmod=0.029 shift=-0.029`. Block 252 (para 699, heading):
`v=391.150 … vmod=0.050`. Word baselines 251.21 / 391.01 vs WC floor 251.30 / 391.10
→ Word drops. After rule C the chunk lands on 251.18 — 0.03 above Word (Word sits on
a 0.05-phase grid; see §6), where the floor alone left it 0.09 below.

§29 test: `chunk_first_baseline_snaps_to_the_grid` gains an SA11 DROP case
(v=251.329 → 251.18) and a Bold 16 FLOOR case (v=90.875 → 90.86, must NOT drop).
Verified the test FAILS with the old bands (reverted the bands temporarily, test
failed, bands restored — stubbed, never stashed).

## 3. Table 12 "(…)" second lines: glyph-box difference, not a baseline error

The "two-line cell pitch" hypothesis is REFUTED. On the same second lines, the digits
match exactly (Word yMin 549.36 = WC 549.36) and the baselines match within 0.2 pt
(Word parens Tm 562.40 vs WC 562.30). Only the paren/minus GLYPH ink boxes differ:
Word's Arial `(` box is 12.31 pt tall (yMin 552.40); WC's Liberation Sans `(` is
10.32 pt tall (yMin 554.33); the bottoms match (564.71 vs 564.65). Word renders the
parens in Arial 11.04, WC in Liberation Sans 11.0 (the Arial substitute). There is no
layout fix for a substitute font's ink box. **Recorded as a font-substitution residual.**
The same mechanism explains p87/p88's "(…)" second lines at +1.95/+1.98, which are
unchanged in r55.

## 4. Gate-widening test alone (r54): REVERTED

Diagnostic build r54: flow.rs `emit` gate widened to `rp.bidi || bidi_rtl`, plus an
env-gated snap dump; binary md5 `24cb614cbb1f24be6210a9b29bd37230`; 100 pp.
r54 vs r53: mean SSIM 0.9818 → 0.9818 (unchanged); **p4 +0.0039** (0.9944 → 0.9983,
exactly reproduces r52's lead — Acknowledgments SA11 paragraphs, blocks 20/21, floor
snaps −0.117/−0.087) but **p100 −0.0026** (0.9915 → 0.9889, exactly reproduces r52's
regression — questionnaire items, blocks 317–329, floor snaps move already-correct
lines off: e.g. y=72.0 line dy +0.05 → −0.07, y=413.6 line −0.06 → −0.12). 1 improved
>0.002, 1 regressed >0.002. No newly-gated chunk DROPs under rule A (all 64
newly-gated chunks are floor-only shifts). A scoped-gate lead was recorded (p4's
paragraphs are fresh page-top/after-heading, p100's are chained list items) but no
clean discriminator was found — both sit at page top y=72.00. **The gate is reverted
in r55** (`emit` is back to `self.pl.rp.bidi`); do not pursue without new evidence.

Dump caveat: `pb.number` is the DISPLAY page number, not physical (dump page 77 =
physical p91, footer "77"); page numbers may be stale for some chunks due to
re-layout — the (v, pitch, asc, desc, vmod, shift) VALUES are reliable, page/y are
approximate. Body has 331 children (314 paras + 16 tables); blocks 0–329; 352 unique
body chunks in the dump.

## 5. Measurements (r55 vs r53)

| page | r53 | r55 | Δ | note |
| --- | --- | --- | --- | --- |
| 91 | 0.9565 | 0.9626 | **+0.0061** | body lines +0.14 → +0.02 |
| 92 | 0.9767 | 0.9831 | **+0.0064** | body lines +0.12 → +0.05 |
| 93 | 0.9867 | 0.9900 | +0.0033 | |
| 85 | 0.9820 | 0.9854 | +0.0034 | |
| 84 | 0.9811 | 0.9844 | +0.0033 | one caption line overshoots, §7 |
| 81 | 0.9838 | 0.9871 | +0.0033 | |
| 83 | 0.9842 | 0.9868 | +0.0026 | one caption line overshoots, §7 |
| 95 | 0.9786 | 0.9809 | +0.0023 | |
| 90 | 0.9782 | 0.9790 | +0.0008 | |
| 96 | 0.9968 | 0.9974 | +0.0006 | |
| 87 | 0.9712 | 0.9712 | 0.0000 | parens +1.95, §3; body chunks at vmod 0.060/0.117, floor correct |
| 88 | 0.9717 | 0.9717 | 0.0000 | same as p87 |
| 12 | 0.9723 | 0.9723 | 0.0000 | Bold 16 floor, correctly excluded |
| **mean** | **0.9818** | **0.9821** | **+0.0003** | median 0.9798 → 0.9804, min 0.9565 → 0.9626 |

Per-page median signed dy (WC − Word): p91 +0.141 → +0.021; p92 +0.121 → +0.051;
p93 +0.141 → +0.051; p95 +0.141 → +0.021; p83/p84 +0.021 → −0.099 (see §7);
p86–p90 unchanged (+0.121/+0.091 — dominated by table/paren words, §8). 8 pages
improved >0.002, **0 regressed >0.002**. 100 pp, 1:1 alignment on all 100 pages.

## 6. Sub-residuals recorded, not fixed this round

- **Pitch-quantization half-point (p91, para 698 line 3):** line 3 sits at +0.14 in r55
  while lines 1, 2, 4, 5, 6 sit at +0.02 — Word puts the 20.88 pt pitch at lines
  2→3, WC at 3→4 (true pitch 20.97003125; 2×pitch/0.12 = 349.5005 rounds up in WC,
  Word's slightly smaller pitch gives 349.49 → 349). Needs a probe to determine
  Word's rounding at exact halves; at the noise floor of the model.
- **Grid phase (0.02 vs 0.05):** p91 body baselines sit at phase +0.03 on the 0.05 grid
  (251.21 = 0.05 + 2093×0.12) while WC's sit on the 0.02 grid. DROP (floor−0.12)
  leaves a −0.03 residual vs Word — still a big improvement over +0.09. Whether Word
  is floor−0.12 or natural−0.12 is unresolved within 0.03 pt; do not chase it.

## 7. Known miss in rule C: centered figure captions over-fire (2 lines)

Rule C drops two centered figure-caption lines that Word floors: p83 block 216
("شكل (3): التوزيع الديموغرافي…", v=291.291, vmod 0.031) and the matching p84
caption — both move +0.02 → −0.10. What distinguishes them from the correctly
dropped block 251 is alignment: **216 is `jc=center`, 251 is `jc=both`** (both SA11,
same metrics, vmod 0.031 vs 0.029, both single- vs multi-line is NOT the
discriminator — block 252, a single-line `jc=both` heading, drops correctly).
Both pages still IMPROVE overall (+0.0026/+0.0033), so rule C ships with this known
miss. **Round 32 lead:** gate the DROP on justification (or on "not centered") —
but only after checking that no centered chunk currently drops correctly, and after
plumbing alignment to the snap site; 2 data points is not enough to ship a gate.

## 8. What remains (p87/p88, still worst after p91)

p87 (0.9712) and p88 (0.9717) are unchanged: their table lines sit at +0.05, headings
at −0.07, "(…)" paren second lines at +1.95/+1.98 (glyph-box, §3), and 2–3 cell first
lines at +0.14 (y≈294.6, 360.0 — cells where WC dropped the first baseline, vmod
0.039 < 0.05, but Word's word-yMin sits 0.14 higher; possibly the paren glyph-box
top bleeding into the line match, or Word not dropping those cells — needs a
dedicated cell first-baseline vmod probe). Their body chunks (blocks 235/238) sit at
vmod 0.060 — exactly on the gate boundary — and Word floors them; the boundary value
itself (0.060 vs 0.0599) is unresolvable from the 3-decimal dump. Next: a cell
first-baseline probe for the +0.14 lines, and the centered-caption gate (§7).

## 9. Host incident during this round

A host VM replacement mid-round wiped `/usr/share/fonts` (Simplified Arabic, Carlito,
Times New Roman — all gone). The first r55 render came out **109 pages** (fallback
fonts), NOT a code regression. Fonts were reinstalled from `~/workspace/fonts/`
(md5s verified: Simplified-Arabic dd1e2ecd…, Bold 55f991fd…, Times ×4, Carlito ×4)
+ `fc-cache`, and the render was redone: **100 pp**. The earlier r55 release build was
also killed by the same restart and had to be re-run (incremental, 14m 50s).
Lesson, again: verify `fc-list` before EVERY measurement, never trust a page count
from a render done after a restart without checking.

## Checks

- `cargo fmt --all --check`: clean. `cargo clippy -p wordcraft-layout --all-targets
  -- -D warnings`: clean. `cargo xtask layers`: OK (19 crates, no violations).
- `cargo test -p wordcraft-layout`: **932 passed / 3 failed / 2 ignored** — the 3
  failures are the pre-existing hyphenation failures, same as the r53 baseline.
- New §29 test fails with the old bands (verified by temporary revert), passes with
  rule C.
- Release binary md5 `4619304fbd5ae9fb35a2017179c05cfb` (78 MB). Render
  `fixes-round31/sm-thesis-wordcraft-r55.pdf`, 100 pp, md5
  `fe9ca54217e7408c5c89cfc15370bcfd`.
- References unchanged: docx `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
  `bc2d013b38c5b3504a7010d0cf948103`.

## Files changed

- `crates/layout/src/flow.rs` — rule C bands + doc comment; gate reverted to
  `self.pl.rp.bidi`; debug eprintlns removed.
- `crates/layout/src/tests.rs` — SA11 DROP + Bold 16 FLOOR cases in
  `chunk_first_baseline_snaps_to_the_grid`.
- `fixes-round31/` — r55 PDF, `wordcraft/` PNGs, `wordcraft-layout.txt`,
  `wordcraft-bbox.xml`, `metrics.json`/`metrics.csv`, `word/` reference renders,
  `word-layout.txt`, `word-bbox.xml`, `alignment.json`, `scripts/compute_metrics.py`.
- Scratch (not committed): `~/workspace/r31-scratch/` — snap dump, r54 PDF/metrics,
  per-line dy scripts, probe698, docx unzip.
