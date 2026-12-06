# Round 60: POM LTR first-on-page cluster decomposition; ±1-step boundary-flip population in POM cells vs row position/vAlign/row-top phase; R59 refined LTR candidate bold-table→0 branch on SM/doc2 LTR table cells — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no fix shipped, no
release build run.** The step-4 gate (implement ONLY if step 1 yields a
clean decomposition AND step 3 holds the bold-table→0 branch
cross-document with 0 errors) is NOT met on either leg:

1. **First-on-page cluster — NOT explained as LTR offset + phase step.**
   (i) D+0.24 vs multiples of 0.12 (tol 0.02): 4/6 at 2-dp precision
   (p35/p36 exactly at the 0.020 boundary), **2/6 at full 3-dp
   precision**; p5 fails by 0.04 and p26 by 0.03 at both precisions.
   Per-size gap/2: 0/6. Median −0.217: 1/6.
2. **Boundary flips — no mechanism; snap-boundary scatter.** Row
   position refuted (later rows flip MORE, 25.7% vs 11.5%); vAlign
   degenerate (all top); row-top phase correlates (U-shape, 38%/33% at
   the edges vs 9%/13% in the middle) but does not separate; the
   boundary-distance rule's best threshold leaves 128 errors vs 133
   for predicting no flips at all.
3. **Bold-table→0 branch — UNTESTABLE on SM/doc2, neither holds nor
   fails.** SM has 0 bold LTR table cells in the full 546-cell R58
   population (vacuous). doc2 has 26 bold digit cells, but they are
   RTL-base (all doc2 cell paragraphs carry explicit `w:bidi`) in
   Simplified Arabic (gap 0), and their exact-prediction test is
   BLOCKED by pagination divergence plus a ~0.75 pt/row Word-vs-WC
   row-pitch difference in exactly those tables.

Two corrections to prior rounds are recorded in §5: the R59 §3.3 sign
claim is backwards (R47's dy0 is WC−Word, so the cluster IS the R47
anchor offset, same sign, bracketing its median), and the R59 "LTR"
classification overcounts on SM/doc2 (digit cells in RTL documents are
RTL-base, not LTR — strict LTR-base table cells are 9 in SM and 1 in
doc2, bold 0 on both). A population correction: the R58/R59 POM dump
has 571 rows but only 567 unique cells — 4 page-split continuation
fragments are double-counted, and they are exactly the p27/p29/p35/p36
disagreement lines.

## 1. POM LTR first-on-page cluster decomposition (`r60a_firstpage.py` → `r60a.out`)

### 1.1 Enumeration: 1 body line, 1 genuine cell first line, 4 continuation lines

| POM p | Word y | WC y | D = Word−WC | paragraph | font/size/bold (first run) |
|---|---|---|---|---|---|
| 5 | 82.80 | 83.20 | −0.40 | body para, body child 27, 'Table of Contents:' | TNR 12 pt, regular (direct sz 12.0; font/bold via Normal → TNR, no `w:b`) |
| 26 | 82.44 | 82.77 | −0.33 | tbl224 r7 c1 '6–10 years' (c2 '9', c3 '8.9' share the baseline) | TNR 11 pt, regular — GENUINE first line, n_lines=1 |
| 27 | 81.48 | 81.84 | −0.36 (−0.356 @3dp) | tbl230 r3 c0 'Q6. Type of pain…' — CONTINUATION line 2, text 'controlled postoperative ' | TNR 10 pt, regular |
| 29 | 81.48 | 81.84 | −0.36 (−0.356 @3dp) | tbl242 r6 c0 'Q16. “Effective…’ — CONTINUATION line 2, text 'fundamentally a patient ' | TNR 10 pt, regular |
| 35 | 80.64 | 80.90 | −0.26 (−0.262 @3dp) | tbl292 r4 c1 'Degree holders (n = 35) vs diploma holders…' — CONTINUATION, text 'diploma ' | TNR 9 pt, regular |
| 36 | 80.64 | 80.90 | −0.26 (−0.262 @3dp) | tbl292 r16 c1 'Surgical ward (n = 66) vs other departments (n = 35)' — CONTINUATION, text '(n = 35)' | TNR 9 pt, regular |

All 6 are rank 1 on their page (Word baselines per page: p5 1/17,
p26 1/48, p27 1/49, p29 1/35, p35 1/62, p36 1/21; the p1 Basmala is
also rank 1/23). Word PDF spans confirm the sizes (12.00 / 11.04 /
9.96 / 9.96 / 9.00 / 9.00) and flags=4 (serifed, not bold) on every
line. WC Tm verified against the r62 POM render (`pom-r58-dump.pdf`):
83.203 / 82.77 / 81.836 / 81.836 / 80.902 / 80.902 — identical to
`wc-tm3.json` at the precision used, so R59's offsets are stable
against the current binary's render.

**Population correction.** `pom_rows59.json` has 571 rows but only 567
unique (table, row, col) cells. The 4 duplicates are page-split cells
whose second fragment was scored as a separate "cell":

| cell | first fragment | second fragment (continuation) |
|---|---|---|
| tbl230 r3 c0 | p26 v=704.077, word=703.896 | p27 v=81.836, word=81.48 |
| tbl242 r6 c0 | p28 v=704.556, word=704.376 | p29 v=81.836, word=81.48 |
| tbl292 r4 c1 | p34 v=695.263, word=695.136 | p35 v=80.902, word=80.64 |
| tbl292 r16 c1 | p35 v=676.802, word=676.66 | p36 v=80.902, word=80.64 |

The 4 second fragments are exactly the p27/p29/p35/p36 disagreement
lines. R59's 560 scored rows are 556 unique cells + 4 continuation
fragments. The fragments' Word spans confirm they are continuations:
p35's line is 'diploma ' (line 2 of 'Degree holders (n = 35) vs
diploma holders (n = 66)', whose line 3 is 'holders (n = ' and line 4
'66)'); p36's line is '(n = 35)' (last wrapped line of 'Surgical ward
(n = 66) vs other departments (n = 35)').

### 1.2 Test (i): LTR offset (−0.24) + phase step — NOT clean

Residual = D + 0.24, verdict = nearest multiple of 0.12 within 0.02
(decimal-exact verdicts; float noise removed by rounding to 3 dp):

| line | D (2dp) | D+0.24 | nearest mult | \|diff\| | verdict (2dp) | D (3dp) | verdict (3dp) |
|---|---|---|---|---|---|---|---|
| p5 | −0.40 | −0.160 | −0.12 | 0.040 | FAIL | — | — |
| p26 | −0.33 | −0.090 | −0.12 | 0.030 | FAIL | −0.330 | FAIL |
| p27 | −0.36 | −0.120 | −0.12 | 0.000 | PASS | −0.356 | PASS (0.004) |
| p29 | −0.36 | −0.120 | −0.12 | 0.000 | PASS | −0.356 | PASS (0.004) |
| p35 | −0.26 | −0.020 | 0.00 | 0.020 | PASS (boundary) | −0.262 | FAIL (0.022) |
| p36 | −0.26 | −0.020 | 0.00 | 0.020 | PASS (boundary) | −0.262 | FAIL (0.022) |

**4/6 at 2-dp precision, 2/6 at full 3-dp precision — not a clean
decomposition on all 6 at either precision.** p5 fails by 0.04 and p26
by 0.03 in both. Sensitivity tests: (i') median offset −0.217 →
D+0.217 residuals −0.183/−0.113/−0.143/−0.143/−0.043/−0.043, **1/6
pass** (p26 only); (i'') per-size gap/2 (12 pt 0.255, 11 pt 0.234,
10 pt 0.212, 9 pt 0.191) → residuals −0.145/−0.096/−0.148/−0.148/
−0.069/−0.069, **0/6 pass** (all 0.024–0.051 from a multiple).
Notable but not clean: the per-size residuals all sit in
(−0.15, −0.07), clustered near −0.12 with ±0.04 scatter — the shape
of a −0.12 step plus noise, not a rule at 0.02 tolerance.

### 1.3 Test (ii): R47 anchor offset — SIGN CORRECTION, same sign, cluster IS the anchor offset

**The round brief's "(opposite sign, so not that)" is wrong, and so is
R59 §3.3's "gap/2 would be +0.38..+0.60, Word below WC".** Both read
R47's dy0 as Word−WC. Verified from primary sources:

- `tm_match.py` line 38–40: `dys.append(round(y − w, 3))` where `y` is
  the WC baseline and `w` the nearest Word Tm — **dy0 = WC − Word**.
- `r47l_pom.py:190`: comment "dy0 = tm_dys[0] for each chunk (WC
  rendered first baseline minus Word's)"; the printed offset
  population (r47l_pom.out:128) is "median 0.315, range 0.061..0.504".
- The R47 report's parenthetical agrees: "(WC's first baseline sits
  below Word's)" — WC y > Word y, i.e. WC − Word > 0.

So R47's anchor offset in Word−WC terms is **−0.315** (range
−0.504..−0.061). The R59 cluster is Word−WC −0.26..−0.40 — the
**same sign**, bracketing the R47 median. In dy0 (WC−Word) terms the
cluster is +0.26..+0.40, median **+0.345** vs R47's +0.315, and all 6
lines fall inside R47's offset range [0.061, 0.504]. The cluster's
Word−WC offset IS the ordinary R47 LTR anchor offset, not a new
anomaly — and R59's §3.3 gap/2 sign is backwards against the code's
own convention (`pred = nearest_grid(v − gap/2)` predicts Word ABOVE
WC by gap/2, i.e. D ≈ −gap/2, which is the direction the cluster
points).

What remains unexplained is the *phase-grid* disagreement itself
(Word's first-on-page baselines sitting off the grid, obs 0.00 vs
model 0.02) — the Word−WC offset is ordinary, but it does not by
itself place Word on the grid. R51's "natural position, not on the
grid" stands for that part.

### 1.4 Test (iii): first-line-on-page

All 7 disagreement lines (including the p1 Basmala) are rank 1 on
their page. No further decomposition is available from rank alone.

### 1.5 Step 1 verdict

DO NOT IMPLEMENT. No decomposition is clean on all 6 lines at either
precision, and the one quantitative fact that looked anomalous (the
−0.26..−0.40 offset) dissolves into the known R47 anchor offset.
Recorded: the per-line table above, the 4/6 vs 2/6 precision
sensitivity, the 0/6 per-size gap/2 result, and the sign correction.

## 2. ±1-step boundary-flip population in POM cells (`r60b_flips.py` → `r60b.out`; `r60b2_boundary.py` → `r60b2.out`)

Recomputed from `pom_ltr59.json` exactly as R59 r59a4 (V2b offsets,
nearest phase grid, origin 83.5): step {−1: 101, 0: 427, +1: 32},
**133 flips**. Row tops joined 560/560 from `pom-dump58.log`.

### 2.1 (a) Flips × row position — first-row effect REFUTED

| row position | n | flips | rate | down | up |
|---|---|---|---|---|---|
| first row (row==1) | 78 | 9 | 11.5% | 9 | 0 |
| later row (row≥2) | 482 | 124 | 25.7% | 92 | 32 |

Flips are NOT concentrated on first rows — later rows flip at more
than twice the rate. (Deduped 556: first 9/78 = 11.5%, later 122/478
= 25.5% — unchanged.)

### 2.2 (b) Flips × vAlign — degenerate, no test possible

All 560 scored cells are `valign=top` (POM has no center cells).
vAlign cannot separate anything here.

### 2.3 (c) Flips × row-top phase — correlates, does NOT separate

Row-top phase offset = row_top − floor_ph(row_top) ∈ [0, 0.12):

| phase bucket | n | flips | rate | down | up |
|---|---|---|---|---|---|
| [0.00, 0.03) | 161 | 62 | 38.5% | 35 | 27 |
| [0.03, 0.06) | 129 | 12 | 9.3% | 12 | 0 |
| [0.06, 0.09) | 152 | 20 | 13.2% | 20 | 0 |
| [0.09, 0.12) | 118 | 39 | 33.1% | 34 | 5 |

Distance of row_top from the nearest phase-grid point: near
(<0.02) 77/203 = 37.9% flip; mid (0.02–0.04) 44/142 = 31.0%; far
(≥0.04) 12/215 = 5.6%. corr(flip, phase offset) = −0.104. The
U-shape is real (edges flip ~4× the middle), but it is NOT a
mechanism: the middle buckets still flip at 9–13%, and the edge
buckets mostly do NOT flip (62% of near-grid row tops do not flip).
It is the shadow of the snap-boundary effect below (v = row_top +
asc, so row-top phase is a proxy for the phase of v − off).

### 2.4 Boundary follow-up: flips are snap-boundary artifacts of ~±0.02 scatter

Let x = v − off, bdist = |phase(x) − 0.06| (0 = exactly on the snap
boundary, 0.06 = on a grid point):

| bdist | n | flips | rate | down | up |
|---|---|---|---|---|---|
| on boundary (<0.01) | 104 | 54 | 51.9% | 22 | 32 |
| near (0.01–0.02) | 81 | 32 | 39.5% | 32 | 0 |
| mid (0.02–0.04) | 175 | 22 | 12.6% | 22 | 0 |
| far (≥0.04) | 200 | 25 | 12.5% | 25 | 0 |

Phase of x in 0.02 buckets: [0.00,0.02) 6/83 = 7.2% (all down);
**[0.02,0.04) 0/82 = 0.0% — the only clean-zero zone**;
[0.04,0.06) 32/98 = 32.7% (ALL UP — all 32 up-flips live here);
[0.06,0.08) 54/87 = 62.1% (all down); [0.08,0.10) 22/102 = 21.6%
(all down); [0.10,0.12) 19/108 = 17.6% (all down). Flips carry
bdist median 0.013 (non-flips 0.035); 86/133 flips sit within 0.02
of the boundary, but so do 99 non-flips. Best threshold rule
("flip iff bdist < T"): T=0.005 → 128 errors; T=0.01 → 129;
T=0.015 → 130; T=0.02 → 146 — against 133 for predicting no flips
at all. **No threshold separates; the rule does not ship.** The
direction pattern (up-flips only just below the boundary, down-flips
dominant just above it) is exactly what ±0.02 residual scatter
crossing a nearest-grid snap produces: the flip is a near-tie
artifact, not a row-top or gate effect.

### 2.5 Row clustering quantified

138 rows have ≥2 scored cells; **135/138 (97.8%) have all cells
sharing the same step**; 34 rows all-flip, 101 no-flip, 3 mixed.
The flip is a ROW-level property (all cells in a row share row_top
phase → same boundary proximity → same flip). Table-level rates
(deduped, n≥10): tbl230 62.5%, tbl254 60.0%, tbl224 44.0%, tbl31
41.2%, tbl28 21.4%, tbl248 22.2%, tbl278 20.0%, tbl282 20.0%,
tbl292 18.8%, tbl266/tbl272 25.0%, tbl236/tbl278 10–20% (up-flips
only), tbl233/tbl242/tbl245/tbl257/tbl260/tbl286 0.0%.

### 2.6 Step 2 verdict

NULL with structure. No separator among row position, vAlign, or
row-top phase ships a rule. Banked: the flip is a row-level
snap-boundary artifact; the [0.02,0.04) x-phase clean-zero zone; the
up-flip confinement to [0.04,0.06).

## 3. R59 refined LTR candidate bold-table→0 branch on SM/doc2 LTR table cells (`r60c_boldtable.py` → `r60c.out`; `r60c2_sm58.py` → `r60c2.out`; `r60c3_doc2word.py` → `r60c3.out`)

### 3.1 SM — VACUOUS: 0 bold LTR table cells in the full R58 population

First run on the R51 488-cell dump, then redone on the R58 dump
(`sm-dump58.log`, 548 records = 546 unique cells + 2 repeated-header
fragments of tbl25 r1 on pp7–8) — the population the task names, which
adds the 60 TOC col-0 cells the R51 dump missed (tbl25 41, tbl27 13,
tbl29 6). Join to the SM docx (`thesis-final-v3.docx`, md5-verified)
is 548/548; font/size/bold resolved through the style hierarchy as
in R59.

- LTR cells (loose R59 convention): **341** (9 with first strong 'L'
  + 332 digit/percent cells with no strong char). **BOLD LTR: 0.**
- All 341 are Simplified Arabic 11 pt (gap 0) — so bold→0, gap/2 and
  gap/2−33u make IDENTICAL predictions (off = 0): all three score
  **109/341 = 32.0%** Tm-exact. The 232 misses are the same ±1-step
  boundary flips (TOC LTR: 29/60 exact at off=0, every miss +0.120,
  i.e. step −1).
- Strict-LTR cells (first strong 'L'): 9 — tbl25 r2–r9 c0 Roman
  numerals i–vi, viii, ix + r6 c1 'Abstract', all regular, all SA
  11 pt, all p7. Exact at off=0: 3/9; the other 6 are +0.120
  (step −1). **Bold strict-LTR: 0.**
- The 8 join-mismatch cells in the R51 run are the empty tbl255
  correlation-matrix cells (both texts empty) — not LTR, no effect.

**The bold-table→0 branch cannot be tested on SM at all: there is no
bold LTR table cell in the document.**

### 3.2 doc2 — 26 bold digit cells, but RTL-base and SA, and the exact test is BLOCKED

doc2 dump (`doc2-dump.log`, 498 cells after parse_dump dedupe) joined
498/498 to `marketing-thesis.docx`; the join is verified against the
WC render (`doc2-r51-dump.pdf`): tbl275 r5 shows 'المجموع51' /
'100'+'%' bold 16 pt at the dump's v, tbl321 r7 'جميع العبارات4.32' /
'—' / '86.4'+'%', tbl307 r6 'الاستبيان ككل20' / '0.936'.

- LTR cells (loose R59 convention): **241** (1 with first strong 'L'
  + 240 digit/percent). **BOLD "LTR": 26** — all Simplified Arabic
  16 pt digit/percent cells in the bold total/summary rows of tables
  275–324 (6× ['51', '100%'] + 2× ['20', '0.936'] + 4× mean/'—'/
  weight rows). **Strict-LTR cells: 1** ('x', tbl42 r2 c1, regular,
  SA 16 pt). **Bold strict-LTR: 0.**
- **Classification correction (applies to SM too): the loose R59
  "no strong char → LTR" rule is valid only for an LTR document
  (POM).** UAX #9 P2/P3: with no strong character the base level
  follows the paragraph direction — and doc2's table cell paragraphs
  are ALL explicitly RTL (474/474 carry `w:bidi`; 20/20 tables).
  SM's are 422 bidi + 124 no-bidi, the no-bidi ones all in the TOC
  tables 25/27/29. So the 26 doc2 bold digit cells are **RTL-base**,
  and SM's 332 digit "LTR" cells are RTL-base too. Strict LTR-base
  table cells: **SM 9, doc2 1, bold 0 on both.** The R59 counts
  (SM 341, doc2 241 "LTR") overcount by the digit cells.
- The 26 cells' exact-prediction test is **BLOCKED, not failed**, on
  three independent grounds:
  1. **Pagination diverges** (WC 108 pp vs Word 107 pp) with
     non-monotone table page offsets. Bold rows located in the Word
     PDF by their labels (see §3.3): tbl275 WC72→Word69, tbl280
     74→71, tbl285 76→73, tbl290 78→75, tbl295 80→77, tbl300 82→79
     (offset −3 throughout for the frequency tables), but tbl315
     WC87→Word85, tbl318 89→88, tbl321 91→91, tbl324 92→94
     (offsets −2/−1/0/+2 for the Likert tables). Same-page Tm-exact
     comparison is impossible.
  2. **Word-vs-WC computed row pitch differs ~0.75 pt/row in exactly
     these tables** (no explicit `trHeight` in the docx — heights are
     computed). tbl275: Word row pitch 47.28–47.40 vs WC 48.085;
     (word−v) drifts +37.59 → +34.39 across its 5 rows. Any
     adjacent-row relative test is confounded by the ~0.8 pt/row
     drift against the 0.258 branch signal.
  3. **The tbl315/318/321/324 summary rows are page-break orphans**
     — each sits alone on its Word page with a repeated header
     (p85/p88/p91/p94), so there is no same-page regular row to
     anchor a relative test at all.
  4. Even the discrimination itself is weak at this size: the V2
     correction at 16 pt is 33/2048×16 = 0.258 pt = 2.15 grid steps,
     i.e. 0.018 mod 0.12 — nearly invisible after grid snapping.

### 3.3 Byproducts (banked)

- **doc2 Word PDF digit text layer is scrambled by a consistent
  glyph mapping** — the same phenomenon R59 noted for SM p91
  (ToUnicode scrambled; pixels are ground truth). Verified mapping:
  0→2, 1→0, 2→9, 5→1, 6→2, 8→2; 3, 4, 7, 9 fixed. Total rows:
  '51'→'10', '100'→'022'. Summary rows: 87.2%→27.9%,
  83.4%→23.4%, 86.4%→22.4%, 85.3%→21.3%; 4.36→4.32, 4.17→4.07,
  4.32→4.39, 4.27→4.97. **Durable lesson: never match SM/doc2 Word
  baselines by digit text — match by labels/structure.** (This is why
  the first bold-span grouping attempt found only 4/11 rows: '%' is
  a separate span from its number, and '100%'/'86.4%' do not exist
  as extracted text.)
- **Bold-row Word baselines located** (label spans, all bold SA
  15.96): tbl275 r5 Word p69 y=510.07; tbl280 r7 p71 y=423.31;
  tbl285 r7 p73 y=423.31; tbl290 r8 p75 y=470.59; tbl295 r7 p77
  y=423.31; tbl300 r8 p79 y=470.59; tbl315 r7 p85 y=187.94; tbl318
  r7 p88 y=280.97; tbl321 r7 p91 y=326.69; tbl324 r7 p94 y=187.94.
  (tbl307 r6 'الاستبيان ككل' not located — the label is not found by
  substring search, likely fragmented across spans; not claimed
  absent.)
- **Row-pitch difference banked as a future lead:** Word's computed
  row pitch for SA16 tables is ~47.3 vs WC's 48.085 (~1.6% smaller)
  with no explicit `trHeight` — a computed-row-height difference,
  not a first-baseline offset. Not a fix now.

### 3.4 Step 3 verdict

The refined candidate's table branch is **UNTESTABLE on SM/doc2 in
its distinctive form** — vacuous on SM (0 bold LTR cells) and, on
doc2, confined to RTL-base SA cells (gap 0, where bold→0 ≡ gap/2)
whose exact test is blocked three ways. It neither holds nor fails;
it stays banked, exactly as the R59 refined candidate does. The
branch needs a TNR/Arial/Carlito document with bold LTR table cells
to be tested at all — no document in hand has one (POM has them, but
that is where the branch came from).

## 4. Implementation gate — NOT met; measurement-only

Step 1 is not a clean decomposition (4/6 at 2 dp, 2/6 at 3 dp) and
step 3 does not hold the branch with 0 errors (it is vacuous on SM
and blocked on doc2). **No engine file was touched, no variant was
built, no release build was run.** The ship rule was not invoked
because nothing was implemented. `git status -- crates/` is empty.

## 5. Corrections to prior rounds (recorded this round)

1. **R59 §3.3 sign error (and the R60 brief's "opposite sign").**
   R47's dy0 is WC−Word (proven from `tm_match.py` dys = y−w and the
   `r47l_pom.py:190` comment), median +0.315 → Word−WC = −0.315.
   The first-on-page cluster (Word−WC −0.26..−0.40) is the SAME sign
   and brackets the R47 median (cluster dy0 median +0.345). The
   cluster IS the ordinary R47 LTR anchor offset. R59 §3.3's gap/2
   sign ("+0.38..+0.60, Word below WC") is likewise backwards against
   the code convention (`pred = nearest_grid(v − gap/2)`).
2. **R59 step-1 population.** 560 scored rows = 556 unique cells + 4
   page-split continuation fragments (tbl230 r3, tbl242 r6, tbl292
   r4, tbl292 r16). The 4 fragments are exactly the p27/p29/p35/p36
   disagreement lines. Step-2 flip counts on the deduped 556: 131
   flips (99 down, 32 up) vs 133/560 — no conclusion changes.
3. **R59 "LTR" classification on SM/doc2.** The no-strong-char →
   LTR rule holds only for an LTR document. Under strict UAX #9 +
   paragraph direction, SM has 9 LTR-base table cells and doc2 has 1
   (bold 0 on both); the digit cells are RTL-base. All R59-derived
   "LTR" counts for SM/doc2 should be read with this correction.

## 6. Verification and references

- No QEMU running (`pgrep qemu` empty) at every check; VM never
  touched. No release build was run.
- Fonts verified present at round start (no reinstall needed, no host
  replacement this round): Simplified Arabic 2, Carlito 4, Times New
  Roman 4, Arial 4.
- Reference md5s unchanged at round end: SM thesis docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb` (282,659 B); Word 2013 PDF
  `bc2d013b38c5b3504a7010d0cf948103` (100 pp); POM docx
  `e7a5bbfab16f69f42f85b5c1a672509b`; r62 render
  `8a88b64936fab55df1294d2c7207666b` (100 pp).
- `git status -- crates/` empty; no engine file touched; scratch in
  `~/workspace/r60-scratch/` (NOT committed per §35): `r60a_firstpage.py`
  + `r60a.out`, `r60b_flips.py` + `r60b.out`, `r60b2_boundary.py` +
  `r60b2.out`, `r60c_boldtable.py` + `r60c.out`, `r60common.py`,
  `r60c2_sm58.py` + `r60c2.out`, `r60c3_doc2word.py` + `r60c3.out`,
  `sm_ltr60.json`, `sm_ltr60_r58.json`, `sm_cells60_r58.json`,
  `doc2_ltr60.json`, `doc2_boldltr60.json`.

## 7. Root causes per page (unchanged, with R60 annotations)

- p91 (0.9632): item-cell first lines (Tables 11/12 heading area) +
  paren-font residual (Word Arial `(` 12.31 pt vs Liberation Sans
  10.32 pt — no layout fix exists). Step 1 moves 0 lines here.
- p87 (0.9735) / p88 (0.9740) / p89 (0.9756): the 6 dropped line-2s
  live here; the conjunction that would fix them is vacuous
  cross-document and stays banked. R60 adds: the Likert-page
  residual is snap-boundary scatter (step-2 boundary analysis), not
  a row-top effect — row-top phase does not separate the flips.
- p12 (0.9723): dec=+1 CEILs; blk35 unreachable by every tested gate.
  Unchanged.
- p78 (0.9848): blk191 inseparable R1 FP. Unchanged.
- p95 (0.9809): blk272 lost true DROP. Unchanged.

## 8. SSIM (unchanged by construction)

Mean **0.9822 @150 dpi / 0.9829 @300 dpi**, min 0.9632 (p91), 100 pp,
0 pages regressing, 0 new overall SSIM/drift. No SSIM re-measurement
was run (no engine file touched, no variant built).

## 9. What remains / next step

- The bold-table→0 branch needs a discriminating document: a
  TNR/Arial/Carlito document with bold LTR table cells. None in hand
  qualifies (POM is its source; SM/doc2 have 0 bold LTR-base table
  cells). A probe Word run (separate coordinator + user's fresh
  confirmation) with bold TNR table cells is the only way to confirm
  or refute it cross-document.
- The conjunction (n_lines==3 AND vp<0.055) still needs a
  discriminating document (doc2's 3-line center cells bottom out at
  vp 0.0692; POM has none) — unchanged.
- The boundary-flip population (POM 133/560, SM LTR 232/341
  non-exact) is snap-boundary scatter of ~±0.02 with no shippable
  separator; the [0.02,0.04) x-phase clean-zero zone is the only
  clean sub-population, and it is a negative (no flips there), not a
  positive rule.
- The doc2 computed-row-pitch difference (~0.75 pt/row, no explicit
  `trHeight`) is a new banked lead for row-height computation.
- Standing: the [0.037,0.038] carve-out, the R54 30.592 lead, the R59
  refined LTR candidate (including its bold-table→0 branch) and the
  line-2-drop conjunction all remain banked for a parent judgment
  call; none ships on this evidence.
