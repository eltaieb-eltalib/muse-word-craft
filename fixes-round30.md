# Round 30 — the cell DROP rule, re-derived (p91, p86, p82 FIXED)

**Engine r53** (commit TBD). r53 vs r51: **mean SSIM 0.9817 → 0.9818 (+0.0001),
median 0.9791 → 0.9798 (+0.0007), min 0.9535 → 0.9565 (p91, +0.0030)**; pixdiff
mean 1.477 → 1.471; bbox median |dx| 0.13 pt, |dy| 0.08 pt (unchanged); pages
≥0.97: 99 → 99; ≥0.95: 100 → 100. **Page count stays 100 pp. 2 pages improved
>0.002, 0 regressed >0.002; 98 neutral.** One engine fix, shipped.

## The problem (from Round 29)

Round 29's place-time snap for table cells (Build D, r52) was measured and
REVERTED — a wash — because the DROP rule it used was fit to SA16 1.5× body
lines and does not fire for 11pt single-spaced cell lines: pitch ≈ 18.23
(pitch_mod 0.11 ✓) but ascent ≈ 12.98 (asc_mod ≈ 0.02 — the band is the OPEN
interval (0.02, 0.08)) and descent ≈ 5.26 (desc_mod ≈ 0.10 — outside
(0.05, 0.09)). Yet Word's p91 cell baselines sit a full grid step below
WordCraft's floor (r51 − Word = +0.14 median) — Word DOES drop the cell lines.
Row-top quantization is NOT the fix (Round 29: p91 row tops already match Word
to ≤0.10 pt). The task of this round: re-derive the DROP rule for 11pt cells
from Word probes, then re-apply the place-time snap with the extended rule.

## Probe evidence (Word 2013, Win7 VM, 2026-12-05)

Two synthetic probe documents, rendered in Word 2013 via COM
`ExportAsFixedFormat(path, 17)`, baselines read with fontmap (Tm).

**probe30 (28 pp)** — same shape as Round 28's probe28c (first line
'اختبار' + break, then sentence ×2; Letter, 1440-twips margins, no
header/footer). Section A page-top paragraphs: Reg11 at multiples 1.0–1.5,
Reg sizes 9–20 at 1.0×, Bold 11/12/13/14. Section B single-cell tables:
Reg11 1.0×, Reg11 1.5×, Reg16 1.5× at page top; Reg11 1.0× mid-page after a
Latin TNR16 paragraph.

Key result: **page-top Reg11 paragraphs match WordCraft EXACTLY (delta 0.000,
FLOOR) at 1.0×, 1.05×, 1.15×, 1.25×, 1.3×, 1.4×, 1.5× — but the SAME
metrics in a cell DROP (delta +0.14).** The DROP is a property of the cell
context, not of the (pitch, asc, desc) metrics alone. Reg11 1.1×/1.2× page-top
are UPPER (Word = floor+0.12); Bold11 1.0×/1.25×/1.5× page-top all UPPER;
Bold14 1.0× page-top DROP. All four cell probes DROP (B1–B4), the whole cell
paragraph shifted uniformly (−0.14, pitches unchanged).

Insight: for page-top paragraphs, vmod<0.06 ⟺ asc_mod ∈ (0.02, 0.08) exactly
(vmod = (71.98+asc) mod 0.12), so the body's asc/desc bands are redundant
given the Round 29 vmod gate — at least on probe28c's 24 points.

**probe30b (14 pp)** — Section C page-top cells (Reg11 1.1×, Bold11 1.0×,
Reg14 1.0×, Reg16 1.0×, Bold14 1.0×); Section D mid-page Reg11 1.0× cells
preceded by a one-line Latin TNR16 1.5× paragraph with space_after =
0,1,2,3,4,5,7,10 twips (shifts vmod in 0.05 steps); Section E 3-row table,
each cell Reg11 1.0×.

- **D-series (same metrics, vmod varied):** DROP at vmod 0.00, 0.01, 0.02,
  0.03, 0.04; FLOOR at 0.06, 0.09, 0.11. So the cell deficit δ ∈ (0.04, 0.06]
  under the model Word = floor_grid(V − δ).
- **C-section:** Reg11 1.1× FLOOR, Bold11 1.0× FLOOR, Reg14 1.0× FLOOR,
  Reg16 1.0× FLOOR, Bold14 1.0× DROP (vmod 0.08).
- **E multi-row:** all three rows DROP by exactly −0.14.

## The cell DROP rule (adopted)

```
DROP ⟺ pitch_mod > 0.06 AND vmod < 0.05
```

Fits **19/20 cell points**. Pitch threshold 0.06 sits in the observed gap
(0.049, 0.065]; vmod threshold 0.05 is the midpoint of the D-series gap
(0.04, 0.06]. Both are fits, not derived laws. **Known miss (1/20):**
Bold14 1.0× cell drops at vmod 0.08 (C5) — recorded, not chased; no Bold14
cells occur in the thesis. An asc-dependent threshold (vmod < asc_mod + 0.03)
would fit all 20 but rests on that single point and contradicts body-para
evidence (Reg12 1.5× para), so it was rejected.

Thesis cell metrics verified (from the docx + r51 PDF): all data-table cells
are Simplified Arabic 11.0 pt, single spacing (no `w:spacing` on cell
paragraphs), regular (no `w:bCs` bold anywhere in tables); digits also in
Simplified Arabic. Tables 3–15: all 422 cell paragraphs have `w:bidi`;
front-matter index tables 0–2 (124 paragraphs) lack it. The thesis cells are
exactly the Reg11 1.0× case the D-series pins tightly.

## Implementation (engine r53)

- `crates/layout/src/flow.rs`: `cell_first_baseline_drops(pitch, vmod)`
  (the rule above, with full probe-evidence doc comment incl. the C5 known
  miss) and `cell_baseline_shift(v, pitch)` (f64 grid math + 1e-9 epsilon,
  same as `chunk_baseline_shift`).
- `crates/layout/src/table_flow.rs`: in `place_table`'s `place` closure,
  after `it.translate(x, y)`, compute the shift at placement from the
  absolute first baseline (`v = y + (first.baseline - first.top)`) and set it
  on each `Placed::Lines` item. Gates: `!web`, `para.rp.bidi ||
  para.bidi_rtl`, no inline object on the first line (`ClKind::Object`).
  `let web = pb.web` hoisted before `pb.page()` (E0503 borrow fix, as in
  Round 29 Build D). Render-time only; flow untouched.
- `crates/layout/src/tests.rs`: §29 test `cell_first_baseline_snaps_to_the_grid`
  (B1 85.48→85.34, D1 113.12→113.06, C1 pitch-gate case, C5 known-miss case
  asserting floor 88.94 with explanatory comment). Verified to FAIL with
  `cell_baseline_shift` stubbed to 0.0 (stub reverted immediately, no stash).

Checks: `cargo fmt --all --check` clean (clippy had flagged 4×
`collapsible_if` on the nested ifs — fixed with let-chains);
`cargo clippy -p wordcraft-layout --all-targets -- -D warnings` clean;
`cargo xtask layers` OK (19 crates). Full layout suite: **932 passed /
3 failed / 2 ignored** — the 3 failures are the pre-existing hyphenation
failures, identical to baseline.

Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p
wordcraft-cli --release`, 15m 07s, binary md5
`888044f2d6c5f31ba038c4437e2d49a8` (78,786,464 B).

## Measurement (r53 vs r51, same Phase 11 method)

Render: `fixes-round30/sm-thesis-wordcraft-r53.pdf`, md5
`1d904d1370b6d013c6f5ca7f38a7537e`, **100 pp** (page count holds).

| page | r51 | r53 | Δ |
|------|------|------|------|
| p82 | 0.9791 | 0.9808 | +0.0017 |
| p83 | — | — | +0.0011 |
| p84 | — | — | +0.0019 |
| p85 | — | — | 0.0000 |
| p86 | 0.9732 | 0.9752 | **+0.0020** |
| p87 | 0.9705 | 0.9712 | +0.0007 |
| p88 | 0.9709 | 0.9717 | +0.0008 |
| p89 | — | — | +0.0009 |
| p90 | — | — | +0.0010 |
| **p91** | **0.9535** | **0.9565** | **+0.0030** |
| p92 | — | — | 0.0000 |
| p93 | — | — | +0.0002 |
| **mean** | **0.9817** | **0.9818** | **+0.0001** |

Front matter p1–20: no deltas >0.001 (index tables unmoved — confirmed by
word-level histogram: p4 all 108 words at dy 0.0 r53−r51). Two tiny
sub-threshold dips, within measurement noise: p7 −0.0005, p10 −0.0002.

## Diagnosis — why p91 only gained +0.0030 and is still worst (0.9565)

Per-line dy (WordCraft − Word, text-matched lines, bbox yMin) on p91:

- **Table 11 (top table) FIXED:** header +0.18 → +0.05, rows
  +0.13/+0.20/+0.15/+0.10/+0.17 → +0.05/+0.05/+0.05/−0.07/+0.05.
  Exact Tm baselines confirm the first lines land at dy 0.00 (header
  r53 98.4 = Word 98.4; Table 12 header r53 502.4 = Word 502.4).
- **Table 12 (bottom table) header/first lines FIXED** the same way
  (+0.14 → 0.00).
- **Body text on p91 UNCHANGED at +0.12…+0.14** (lines at Word y 238–449,
  identical in r51 and r53). These are fresh SA16 1.5× body paragraphs whose
  chunks the body snap floors while Word drops them — a body-flow root cause,
  not a cell one. The body lines are ~40% of p91's lines, so the page median
  dy stayed +0.141 even though the tables fixed.
- **Table 12's "(…)" second lines sit ~+1.9–2.0 off** in both r51 and r53
  (e.g. Word y 552.4 vs WC 554.3) — a separate cause, likely the
  second-line pitch of two-line cells (number + "(…)" on its own line).
  Not touched by this round.

The same split holds on the other table pages: per-line median dy
p82/p86/p87/p88 improved +0.12 → +0.05 in r53, with the residual coming from
the same two sources (unchanged body lines at +0.12, "(…)" lines at ~+2.0).
The r53−r51 word histogram on p91 shows ~98 words moved −0.05…−0.17
(DROP cells −0.12…−0.17, FLOOR cells −0.05…−0.11) — the snap fires on the
cells it should; it does not fire on body text (by design) or on the
front-matter index tables (gate: TOC cell paragraphs lack `w:bidi` and their
page-number column starts with a Latin digit, so `bidi_rtl` is false there).

Side finding: r52 (reverted Build D) improved p4 by +0.0039 although p4 has
NO tables — it is the Acknowledgments body page (iii). The only other change
in Build D was the flow.rs gate widening (`rp.bidi` → `rp.bidi ||
bidi_rtl`), so p4's gain is attributed to that gate change on body
paragraphs. It was reverted with the rest of Build D and was NOT re-tested
in isolation — **follow-up lead for a later round**: test the body-gate
widening alone (p4's body paragraphs may lack `w:bidi`).

## What remains

- p91 (0.9565, still worst): body text at +0.12…+0.14 (body snap floors
  where Word drops — needs the body DROP rule re-derived for these chunks)
  and Table 12's "(…)" second lines at ~+2.0 (two-line cell pitch).
- p87 (0.9712), p88 (0.9717): same two residuals, smaller.
- p25 needs the UPPER grid point (not cleanly separable from FLOOR).
- The 10 pt Latin line-height mechanism (TNR10/Carlito10) is still open.
- The body-gate widening lead (r52's p4 +0.0039) needs an isolated test.

## Files

- Engine: `crates/layout/src/flow.rs`, `crates/layout/src/table_flow.rs`,
  `crates/layout/src/tests.rs` (93 insertions, 1 deletion).
- Measurement: `fixes-round30/` (r53 PDF, metrics.json/csv,
  metrics-r51.json/csv, alignment.json, word/, wordcraft/ PNGs,
  wordcraft-layout.txt, wordcraft-bbox.xml, scripts/compute_metrics.py).
- Scratch (NOT committed): `~/workspace/r30-scratch/` (probe30.py,
  probe30b.py, probe30_first.py, probe30b_first.py, export-probe30.ps1,
  export-probe30b.ps1, upload_recv.py, signed_dy53.py, probe30.docx/wc.pdf/
  word.pdf, probe30b.docx/wc.pdf/word.pdf, VM screenshots, boot.log,
  server.log).

Reference md5s re-verified unchanged at the end of the round:
docx `99c2d9b97ebc6b7bc10b082fdbb3badb`,
Word PDF `bc2d013b38c5b3504a7010d0cf948103`.
