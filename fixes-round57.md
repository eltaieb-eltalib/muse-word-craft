# Round 57: TOC CEIL deep-dive; number-cell pitch from the thesis's own cells; blk39 pitch-anomaly family check — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no variant built, no
build run, no SSIM re-measurement needed (no engine file touched — all SSIM
numbers are the r48 r62 baselines by construction).** All three steps end
without a shippable fix:

1. **TOC CEILs — the full 124-para table is now built, and the "5 CEILs"
   dissolve into two different phenomena, neither of which yields a rule.**
   R51's 5 r62-relative CEILs are all phase-scale FLOORs — WC DROP
   over-fires (Word floors, WC drops by 0.12) — and 9 more identical rows
   were hidden as UNMATCHED by the 0.15-pt Tm-matcher tolerance. The TRUE
   phase-scale CEILs in the TOC tables are 5 rows (tbl25 r16/r20/r21/r37/
   r41), and no separator exists for them on any axis (non-monotonicity
   proven on vmod02, vmod_ph and the phase gap). Spacing (40,40) is
   constant over all 124 paras and as a rule adds 51 net errors. The
   before-spacing δ-shift is refuted.
2. **Number-cell pitch — the thesis decides AGAINST both candidates.**
   All 129 multi-line number cells in Tables 7–12 have Word pitch
   21.00 (rendered; 20.970 unquantized), identical to WC's. Candidates A
   (18.09) and B (17.79) miss by ~3 pt on every class; the 18.00
   probe34-B anomaly does not reproduce anywhere in the thesis. The
   15.442 family exists in the thesis only as 8 EMPTY cells (no text,
   unmeasurable). probe34n's Word run remains the deciding test.
3. **Pitch-anomaly scan — blk39 is 1 of 6 scattered steps, no family.**
   813 adjacent steps scanned; 6 flagged (|anomaly| ≥ 0.11) across 5
   pitch families, 6 pages, both signs, all in 2–3-line chunks at steps
   k=0/1. Bold is enriched (4/6) but not clean (12/16 bold steps are
   clean, signs mixed). No rule ships.

No host incident this round: fonts verified present before measuring
(Simplified Arabic 2, Carlito 4, Times New Roman 4, Arial 4); PyMuPDF +
scikit-image present (no re-render was needed); VM confirmed DOWN
(`pgrep qemu` empty) and never booted; no build was run (none needed);
`git status -- crates/` empty at round end.

## 1. TOC CEIL deep-dive (`r57a_toc.py` → `toc124.json`, follow-ups `r57a2`–`r57a7`)

### 1.0 The full 124-para table — and why the dump only had 66 cells

The docx TOC tables (blocks 25/27/29) hold 41+14+7 = 62 rows × 2 cols =
124 paras, all spacing (40,40) twips, all vAlign top, all 1-line. The
r62 anchor dump (`all-cells-r62.json`) contains only 66 of them: all 62
col-1 (title) cells + the 4 header-row col-0 cells (row 1 repeats across
the p7/p8 break). The 58 non-header col-0 (page-number) cells are absent
from the dump — the anchor dump emits ~1 cell per TOC row. Their `v` was
inferred as `row_top + asc` from the col-1 sibling in the same row and
their Word/WC first baselines read from raw Tm (0.30 tolerance);
the inference is validated EXACTLY (diff 0.000) on the 3 header col-0
cells present in the dump. One more gap: **tbl25 row 6 (Latin 'Abstract'
row, col-0 'v' / col-1 'Abstract') is missing from the anchor dump
entirely** — inferred from geometry (row_top interpolated 234.820
between r5 209.350 and r7 260.291, v = 247.797). Side finding on that
row: WC renders it UNQUANTIZED (WC Tm 247.797 = v exactly, predicted
quantized 247.70) while Word floors it (247.70) — a WC quirk on a Latin
row, 0.097 pt on 2 paras, banked.

Font-size sanity (resolves an apparent puzzle): the TOC runs carry
`sz=22` (11 pt) and the Word PDF span size is 11.04 pt — the text IS
11 pt. WC's asc 12.977 is correct for 11 pt because Simplified
Arabic's hhea ascender is 2416 units (fontTools, upm 2048, desc −979,
lineGap 0): asc 12.977, desc 5.258 @11 pt, (18.235)×1.15 = 20.970.
No 14-pt mystery. (Same measurement gives Carlito 11: asc 10.474,
desc 2.954, ×1.15 = 15.442 — the 15.442 family is Carlito-11, and the
"Calibri asc 10.474" in candidate A is Carlito/Calibri-11 asc.)

### 1.1 The 5 R51 "CEILs" are WC over-drops, not Word CEILs

| row | tm_dec (r62-relative) | dec phase-scale (83.6) | reading |
|---|---|---|---|
| tbl25 r4, r25, r29; tbl27 r4; tbl29 r4 (all vmod02 0.037, col 1) | CEIL (+0.12) | **0** | WC drops (pitch_mod 0.09 > 0.06, vmod02 0.037 < 0.044); Word floors on the phase floor |
| tbl25 r21 c0+c1 (vmod_ph 0.109) | OTHER (+0.08) | **+1** | the 1 true phase-scale CEIL R53 found |

The 5 R51 rows are 5 of **14 WC-over-drop rows** (28 paras, all
vmod02 0.037–0.038, pitch_mod 0.09): the other 9 rows (tbl25 r8/r12/
r33, tbl27 r8/r12, + the 4 CEIL rows below) were UNMATCHED in the dump
because the raw-Tm matcher tolerance (0.15 pt) hides Word−WC =
0.12+δ ∈ {0.15, 0.17, 0.20}. Recovered with a 0.30 tolerance
(`r57a3`): 5 of the 9 floor (δ=0.03, d=+0.15) and 4 ceil (δ=0.05/0.08,
d=+0.17/+0.20). **Durable lesson: the 0.15-pt matcher tolerance hides
Word−WC differences of 0.12+δ (up to 0.20); any cell whose Word−WC
exceeds the tolerance reads UNMATCHED and drops out of every confusion
matrix.** Widen to 0.30 when recovering, or classify from the phase
scale directly. (Same class as the Round 50 bbox lesson: a matcher
artifact masquerading as a result — here it hid 4 of the 5 true CEIL
rows, which is why R53 counted "1".)

### 1.2 The true phase-scale CEILs: 5 rows, no separator

Recovered TOC table, phase scale (origin 83.6; 83.5 changes only
tbl25 r36, dec 0 → None): dec distribution {0: 94, −1: 10, +1: 2}
over the 106 measurable dump-scale rows, plus 8 recovered +1 paras
(r16/r20/r37/r41 × 2 cols). **True phase-scale CEILs: 5 rows
(10 paras), all tbl25: r16 ('6-1 منهجية البحث'), r20 ('الفصل الثاني'),
r21 ('المبحث الأول'), r37 ('النتائج'), r41 ('ملحق الاستبيان').**
CEIL rate: 2/124 paras by the dump scale, 10/124 (8.1%) recovered;
by feature: col 0: 5/62, col 1: 5/62; bold=True: 0/6 (the 6 bold TOC
paras are exactly the 3 header rows, all dec 0); vmod_ph=0.108: 6/6
(r16/r37/r41), vmod_ph=0.109: 2/2 (r21), vmod_ph=0.078: 2/8 (r20 + 6
floors); every other vmod_ph value: 0 CEILs.

Separator search (`r57a4`) among the 95 rows with vmod02 < δ (the
only rows where the phase floor and the floor02+δ floor differ):
dec {0: 90, 1: 5}. Best single thresholds: vmod02 (err 4, catches
only r21), vmod_ph (err 5), δ−vmod02 (err 5), vmod02/δ (err 4).
**Non-monotonicity is proven, not just unscanned:** at δ=0.08,
vmod02 0.038 CEILs (r20), 0.062 FLOORs (tbl255 r5, tm_diff −0.04,
Word = floor_phase exactly), 0.069 CEILs (r21); at δ=0.05, floor max
vmod02 is 0.042 (tbl255 r3, vmod_ph 0.112) ABOVE the CEIL value 0.038;
vmod_ph 0.112 floors while 0.108 ceils. `table==25 AND δ≥0.05`
catches 5/5 at FP 4 (tbl25 r15/r19/r23 + one more floor). **No rule
ships.**

### 1.3 Spacing (40,40) — constant, refuted as a rule and as a mechanism

(a) As a discriminator it cannot work: spacing is (40,40) on 124/124
TOC paras, including all 119 non-CEIL paras. (b) As a rule
("spacing (40,40) → CEIL") on the 488 dump cells with recovered
decs: predicts CEIL on 66 cells, 5 true → 61 FP; errors 97 → 148
(+51 vs the never-CEIL baseline). (c) As a mechanism (before-spacing
shifting `v` by 2.00 pt): shifting v by ±2.00 makes all 106
measurable rows off-grid (step None) — Word does NOT include/exclude
a 2-pt before-spacing difference vs WC. The 5 CEIL rows share the
(40,40) spacing with 123 other paras, including tbl25 r21's own
neighbours; tbl25 r21's spacing is (40,40) like everything else in
the TOC tables. (d) The vmod02 < δ predicate ("Word = floor02+δ"):
TP 5, FP 90 over the 95 vmod02<δ rows — REFUTED as a model; Word
follows the phase floor on 90/95. (e) `col==1 AND vmod_ph==0.037`:
errs 23 on recovered decs (the R51 five sit at vmod_ph 0.037 but are
dec 0; 16 paras share vmod_ph 0.037, 0 CEILs).

### 1.4 Banked, not shipped: the [0.037, 0.038] no-drop carve-out

Among all 488 cells, vmod02 ∈ [0.037, 0.038] holds exactly the 14
over-fire rows: dec {0: 10, 1: 4}, 0 drops — a no-drop carve-out
there would be 0-FP on the 488 and would fix 10 over-drops. It does
NOT ship: Word DROPS at vmod02 0.034 (Likert tbl231 r5, 5 cells) and
at 0.039 (tbl234/237/240 r4, 9 cells) — drops bracket the window on
both sides, so a 0.001-wide window with no mechanism is a fit
artifact, same class as the R54 lead (23/35 TP, 0 FP, banked not
shipped for lack of mechanism). It also would not produce the 4 CEILs
inside the window, which still need a CEIL branch with no separator.
Recorded here for a parent judgment call; not adopted. (Related
δ-split inside the slice — CEIL iff δ≥0.05 — holds on the 14 rows
but fails globally: δ≥0.05 floor rows exist at vmod02 0.033–0.062.)

## 2. Number-cell pitch from the thesis's own cells (`r57b_numbers.py` → `number_pitch.json`, `number_cells.csv`)

### 2.1 Measurement

Tables 7–12 = dump tables 231/234/237/240 (Likert, pp 86–89), 243
(p90), 250 (p91), 255 (p91), 264 (p93). **129 multi-line cells in
44 (table, row, first-baseline, n-lines) classes** — grouped because
rows mix 2-line and 3-line cells whose centred first baselines differ
by half a pitch. Every class measured in Word Tm and in WC Tm (r62
render) at 0.30 tolerance, plus the JSON pitch. All 344 cells in
Tables 7–12 are vAlign=center; **0 top-aligned multi-line number
cells exist in the thesis**, so question (c) is untestable here.

### 2.2 Verdict: neither candidate matches anything

| quantity | value |
|---|---|
| Word pitch (44 steps) | 21.000 in 40/44 classes; range 20.88–21.12; mean 20.960 |
| WC Tm pitch (44 steps) | **21.000 in 44/44** |
| WC JSON pitch (unquantized) | 20.970 in 44/44 |
| mean \|Word − 20.970\| | **0.057** |
| mean \|Word − 18.09\| (candidate A) | 2.870 |
| mean \|Word − 17.79\| (candidate B) | 3.170 |
| mean \|Word − 18.00\| (probe34-B value) | 2.960 |

**The thesis's multi-line number cells are the SA11 pitch-20.970
family, and Word's pitch there is 21.00 rendered — identical to WC's.**
Candidates A ((Calibri asc 10.474 + SA desc 5.258) × 1.15 = 18.09)
and B (15.442 + 1.0 + 1.35 = 17.79) miss by ~3 pt on every class.
The 18.00 probe34-B anomaly does not reproduce in any thesis number
cell. **Engine implication: none** — WC's number-cell pitch already
matches Word on the thesis; the probe34-B 18.00 is probe-specific
(Carlito-number cells with (before,after) spacing in probe34-B's
structure). **What is still missing for probe34n to decide: the Word
run itself** (separate coordinator + the user's fresh plain-words
confirmation — not this round's scope). The thesis cannot decide
between A and B because the thesis contains no non-empty cell of the
15.442 family at all (see §2.3).

Deviations from 21.00, all accounted for: 20.88 on the first step of
3-line item-text cells (col 1) — see §2.4; 21.02/21.03 on a few
number classes — phase-boundary straddles (the two lines sit in
different phase bands, pitch = 21.00 + δ-difference); 21.12 on ONE
number class (tbl231 r5, cols 2–6: second line +0.12 above WC) —
n=1, banked as an observation.

### 2.3 The 15.442 family in the thesis is 8 EMPTY cells

All 8 pitch-15.442 cells are the lower triangle of the tbl255
correlation matrix (r3 c0/c1, r5 c0/c2, r7 c0/c3, r9 c0/c4) — empty
cells with no text, no Word Tm, nothing measurable. (fontTools §1.0:
15.442 = Carlito 11 × 1.15, the default empty-paragraph line height.)
So the 15.442 pitch family — the family probe34n is about — has no
measurable Word pitch anywhere in the thesis.

### 2.4 Side observation (banked, not a rule): Word drops the 2nd line of 3-line item cells

On the 3-line item-text cells (col 1, Likert tables, 15+ classes),
Word's first step is 20.88 and its second step 21.00–21.15 (span
preserved at 42.00); WC steps [21.0, 21.0]. I.e. **Word drops the
middle line of a 3-line centred cell by one grid step; WC does not.**
This is a within-cell non-first-line DROP — the first-line DROP/CEIL
machinery does not cover it. Banked as an observation; no separator
analysis was done for it and no rule is proposed (it is a first-vs-
second-line distinction inside cells, and the affected lines are
item text, not number cells).

## 3. blk39 k=1 pitch-anomaly family check (`r57c_pitchscan.py` → `pitch_anomalies.json`)

Scan: all 1088 decision lines (275 chunks, `features45.json` dys
lists); per adjacent step, anomaly = Word pitch − WC pitch =
`dys[k] − dys[k+1]` (dy = WC_rendered − Word). 813 steps scanned.
Background histogram: the bulk is quantization dither — clusters at
−0.07 (254 steps) and +0.06 (298 steps), alternating sign within
long chunks (e.g. blk110 dys oscillates −0.00/+0.035/−0.02/−0.075…),
bounded; near-threshold [0.08, 0.11): 59 steps (0.085: 40, −0.09: 15,
0.098: 3, −0.094: 1). There is a clean gap between 0.098 and 0.112.

**Flagged |anomaly| ≥ 0.11: 6 steps** (≥ 0.12 strictly: 4):

| page | block | step | anomaly | pitch | bold | n_lines | text |
|---|---|---|---|---|---|---|---|
| 1 | blk5 | k=1 | **+0.166** | 59.854 | yes | 3 | cover title 'تأثير التسويق…' |
| 12 | **blk39** | **k=0** | **+0.117** | 26.523 | no | 2 | 'ويأتي هذا البحث…' |
| 17 | blk74 | k=0 | −0.152 | 39.902 | yes | 2 | 'عينة الدراسة:…' |
| 18 | blk76 | k=0 | −0.182 | 39.902 | yes | 3 | 'الاستبانة:…' |
| 78 | blk192 | k=1 | −0.112 | 30.592 | yes | 3 | 'الحدود المكانية:…' |
| 79 | blk197 | k=0 | +0.128 | 30.502 | no | 2 | 'سيتم الحصول على موافقة…' |

Notes on the task's framing: blk39's anomaly is the step from line 1
to line 2 — 0-indexed step k=0 (the task's "k=1" counts lines
1-based); Word pitch 26.640 vs WC 26.523 (+0.117). Its p13
continuation chunk (same paragraph, same block id) is clean
(dys [0.0, 0.003]) — the anomaly belongs to the p12 chunk, not the
paragraph. blk76's chunk shows a 2-step swing inside it (line 0 at
dy −0.12, line 2 at +0.124), consistent with R44's "blk76 k=2 (−2)
REAL sequential-floor". **blk192 gains a new fact: its k=1 step is
anomalous (−0.112) while blk191's steps are clean (+0.028, +0.008)**
— the minimal pair differs in an intra-chunk step as well as in the
first-line legs, but the pair remains inseparable for a first-line
CEIL branch.

**Clustering — no family:** pitch families {39.902: 2, 59.854: 1,
26.523: 1, 30.592: 1, 30.502: 1}; pages {1, 12, 17, 18, 78, 79};
signs {+: 3, −: 3}; step k {0: 4, 1: 2, ≥2: 0 of 541 steps};
heading 0/6; at_top 0/6. Bold is enriched (4/6 flagged vs 16/813
bold steps — and 12/16 bold steps are clean, signs mixed), so it is
suggestive, not a separator. All 6 sit in 2–3-line chunks (0 in
≥4-line chunks despite 733 steps there) and at steps k=0/1 — a
chunk-start effect with no predictor for WHICH short chunk or which
sign. **No candidate rule exists; nothing ships.**

## 4. Root cause per worst page (updated with Round 57 evidence)

- **p91 (0.9632, worst).** Unchanged in substance. Gap = paren-font
  residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — NO
  layout fix exists) + CEIL cells + phase-gate over-fire cells. New:
  the number-cell pitch hypothesis is now EXCLUDED as a cause — Word
  pitch == WC pitch (21.00) on p91's tables (tbl250/255) — and p91's
  tbl255 r5 cells floor on the phase scale (vmod02 0.062 < δ 0.08,
  dec 0), so p91 holds no phase-CEIL row. The 8 empty 15.442 cells
  carry no text and no SSIM effect.
- **p87/88/89 (0.9735/0.9740/0.9756).** First lines land exactly; the
  481.87–565.75 true-drop block is missed by the fixed gate (r63
  caught it: +0.005). New: the Likert number cells on these pages
  have Word pitch == WC pitch, so pitch is not the cause here either
  — but the 3-line item-text cells show Word dropping line 2 (−0.12,
  §2.4), a newly measured within-cell contributor on exactly these
  pages. The drop band stays load-bearing (R56: no narrow unblock).
- **p12 (0.9723).** dec=+1 CEIL lines blk35/37/38/39. New: blk39's
  anomaly is confirmed as the line-1→line-2 step (+0.117, Word
  26.640 vs WC 26.523), but the scan shows it is 1 of 6 scattered
  single-line displacements with no shared family — blk39 is not the
  head of a family, it is one instance. blk35 remains unreachable by
  every tested gate.
- **p78 (0.9848).** blk191/192: the pair remains the sharpest proven
  obstacle to any threshold CEIL branch (R55 §3.5). New: blk192's
  k=1 step is anomalous (−0.112) while blk191's steps are clean —
  the pair now differs in an intra-chunk step too, but that does not
  separate them for a FIRST-line branch (both are multi-line, both
  excluded by the R54 lead, which stays banked).
- **p95 (0.9809).** blk272 lost true DROP. Unchanged — no new
  evidence this round.
- **p7 (0.9782).** TOC cells. New: the full 124-para table is
  measured — 14 WC-over-drop rows (28 paras) + 5 true phase-CEIL
  rows (10 paras), no separator for either group; 9 rows were hidden
  by the 0.15-pt matcher tolerance; tbl25 row 6 (Latin 'Abstract')
  is missing from the anchor dump and WC renders it unquantized.
- **p92 (0.9831 @150 / 0.9782 @300).** SM blk259, one of the 3
  drop-band-blocked misses (R56). Unchanged — no unblock reaches it.

## 5. SSIM / page count — unchanged by construction

No engine change was made, no variant was built, no build was run and
no re-render was produced: the on-disk release binary is the Round 53
r62 binary, untouched (`git status -- crates/` empty), and the r62
reference render stands (md5 `8a88b64936fab55df1294d2c7207666b`, 100
pp). Overall mean **0.9822 @150 dpi / 0.9829 @300 dpi**, min 0.9632
(p91), median 0.9804; page count **100 pp**; **0 pages regressed**
(no change); drift 0.0000.

| page | SSIM @150 (before → after) | SSIM @300 (before → after) | Δ |
|---|---|---|---|
| p91 | 0.9632 → 0.9632 | 0.9712 → 0.9712 | 0 |
| p87 | 0.9735 → 0.9735 | 0.9659 → 0.9659 | 0 |
| p88 | 0.9740 → 0.9740 | 0.9678 → 0.9678 | 0 |
| p12 | 0.9723 → 0.9723 | 0.9739 → 0.9739 | 0 |
| p78 | 0.9848 → 0.9848 | 0.9837 → 0.9837 | 0 |
| p95 | 0.9809 → 0.9809 | 0.9749 → 0.9749 | 0 |
| p7 | 0.9782 → 0.9782 | 0.9827 → 0.9827 | 0 |
| p92 | 0.9831 → 0.9831 | 0.9782 → 0.9782 | 0 |
| **mean (100 pp)** | **0.9822 → 0.9822** | **0.9829 → 0.9829** | **0** |

## 6. What remains / next step

1. **probe51ceil / probe34n / probe34e Word runs** (separate
   coordinator + the user's fresh plain-words confirmation — NOT this
   round's scope). probe51ceil's verdict is a lookup via the R56
   decision matrix; probe34n is now the SOLE deciding test for the
   number-cell pitch (the thesis cannot decide between candidates A
   and B — both miss by ~3 pt there, and the thesis has no non-empty
   15.442 cell); probe34e remains the designed test for the LTR 2.x.1
   rows on their own terms.
2. **R54 lead banked, still unshipped** (single-line AND pitch_mod >
   0.10): this round adds that its family never enters the TOC
   over-fire slice either, and that the [0.037, 0.038] carve-out is a
   second banked-not-shipped candidate of the same class (0-FP on the
   488, incoherent, no mechanism). Both ship only on a mechanism, a
   probe verdict, or a parent judgment call — not silently.
3. **TOC CEILs: CLOSED as "no separator" on the thesis data.** The 5
   true phase-CEIL rows (tbl25 r16/r20/r21/r37/r41) are non-monotonic
   on every tested axis; the 14 over-fire rows are a DROP-gate
   phenomenon, not CEILs. Any future CEIL branch needs probe evidence
   (probe51ceil) or a new feature, not another threshold scan of
   these 124 paras.
4. **Number-cell pitch: CLOSED on the thesis.** WC matches Word
   (21.00 rendered) on all 129 multi-line number cells; the 18.00
   anomaly is probe-only. The within-cell line-2 drop (§2.4) is a new
   banked observation for a future round.
5. Standing open items unchanged: the 2026-12-04 Command Center
   log-confirmation still outstanding (held per the
   no-report-between-rounds order); LTR FULL RULE banked (259/313,
   82.7% Tm-exact, not 0-error); v3.1b banked; the drop band stays
   load-bearing.

## Appendix: files

- Report: `fixes-round57.md` (this file). Log entry prepended to
  `FIDELITY-LOG.md`.
- Scratch (not committed): `~/workspace/r57-scratch/` —
  `r57a_toc.py` / `r57a.out` (full 124-para TOC table, spacing-rule
  matrices, δ-shift test) / `r57a2_toc_followup.py` / `r57a2.out`
  (None-dec diagnosis, vmod02<δ predicate, run structure, the 6 bold
  paras) / `r57a3_toc_recover.py` / `r57a3.out` (0.30-tolerance
  recovery of the 9 UNMATCHED rows, TOC vmod02 separation, r21
  neighbours, font-size sanity) / `r57a4_toc_sep.py` / `r57a4.out`
  (raw verification, separator search, fontTools SA/Carlito/Arial
  metrics) / `r57a5.out` (final TOC decs, spacing matrix with
  recovered decs) / `r57a6.out` (closest floor comparators, per-cell
  number list) / `r57a7.out` (vmod02-bin dec distribution,
  carve-out coherence check) / `r57b_numbers.py` / `r57b.out`
  (number-cell pitch per class) / `r57c_pitchscan.py` / `r57c.out`
  (813-step anomaly scan) / `r57c2.out` (dys sequences, bold steps,
  sign patterns) / `toc124.json` / `toc124_wide.json` (full TOC
  table) / `number_pitch.json` / `number_cells.csv` (129 cells) /
  `pitch_anomalies.json` (6 flagged steps + histogram).
- No engine files changed; no tests added (measurement-only round —
  nothing to §29-test; the §29 rule needs a fix to test); no scratch
  files committed (§35); no push to GitHub (parent handles pushes);
  this round booted nothing and attempted no guest work.
- Reference md5s verified unchanged at round end: SM docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb` (282,659 B); SM Word PDF
  `bc2d013b38c5b3504a7010d0cf948103` (100 pp); r62 reference render
  `8a88b64936fab55df1294d2c7207666b` (100 pp).
