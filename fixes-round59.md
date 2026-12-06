# Round 59: POM LTR cells vs the R49 gap/2 rule; (n_lines==3 AND vp<0.055) conjunction cross-document test; R51 phase-fit disagreement re-check — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no fix shipped, no
release build run.** All three steps end without a shippable fix:

1. **POM LTR cells vs R49 gap/2 — in-table→0 REFUTED as a general rule;
   no variant is Tm-exact on either population, let alone both.** Best
   cell variant (gap/2 with bold→0) is 425/560 = 75.9% Tm-exact on cells
   but collapses the body bold rule (229/313 = 73.2% vs 259/313 = 82.7%).
   Refined candidate banked (regular→gap/2 everywhere; bold body→gap/2−33u;
   bold table→0): 684/873 = 78.4% combined — far from the 0-error ship
   gate. **Do NOT implement.**
2. **Conjunction cross-document test — VACUOUS on doc2 and POM, neither
   confirmed nor refuted.** All 12 doc2 3-line center cells FLOOR
   (g1 = 30.48/30.50); minimum vp1 0.0692 > 0.055, so the conjunction fires
   on zero cells (TP 0 / FP 0 / FN 0 / TN 12). POM has 0 center 3-line
   cells. A 2-line vp<0.055 control FLOORs, so the n_lines==3 clause is
   load-bearing. The conjunction stays banked, not shipped.
3. **Phase-fit disagreement re-check — lists IDENTICAL between the 0.15
   and 0.30 point sets (69 at center, 70 at origin, diff 0 in both
   directions).** The 9 recovered TOC rows appear in NO disagreement list
   (0/4). doc2's 62 are all chart text (53 percent-labels + 9 Arabic
   category-axis labels). POM's 7 are all first-on-page; 6/7 are LTR with
   a tight Word−WC cluster (−0.26..−0.40) that is NOT gap/2 (wrong sign),
   so the standing R51 "natural position" explanation stands, now with the
   LTR correlation and the measured offset cluster recorded.

Host incident this round: a VM replacement mid-round wiped
/usr/share/fonts (all four families) and pip packages (PyMuPDF vanished
between the r59b7 and r59c runs). Fonts reinstalled from
~/workspace/fonts/ (md5s verified) + `fc-cache`; PyMuPDF reinstalled.
No measurement in this round used a fresh render — all three steps ran on
pre-existing PDFs/JSONs — so no number is contaminated; the re-render
check below was run AFTER the font reinstall. VM confirmed DOWN
(`pgrep qemu` empty) and never booted; no release build was run.
**Correction to the round brief:** `8a88b649…` is the r62 *render* md5,
not the binary md5 — the on-disk release binary is `wordcraft-cli`
(md5 `22e09194e299a690d8d68c42524689e8`), verified as the true r62 binary
by a byte-identical re-render (see §4). Reference md5s unchanged
(SM docx 99c2d9b9…, SM Word PDF bc2d013b…, r62 render 8a88b649…).

## 1. POM LTR cells vs the R49 gap/2 LTR first-baseline rule (`r59a_ltr_cells.py` → `r59a.out`, `pom_ltr59.json`; `r59a2_body_v2b.py` → `r59a2.out`; `r59a3_rowtop.py` → `r59a3.out`; `r59a4_dropgate.py` → `r59a4.out`)

Method: the R58-reconstructed POM dump (571 cells, 19 tables). Font/size/
bold resolved through the style hierarchy (direct rPr → rStyle → pStyle →
Normal → docDefaults; Normal font is Times New Roman, docDefaults sz 11.0).
LTR classification per UAX #9: LTR unless the first strong character is
R/AL — digit/percent cells (315 of them) have no strong character and ARE
LTR (v1 of the script wrongly excluded them; v2 fixed this). All 560 LTR
cells have a Word Tm (485 clean 0.30-matched + 75 recovered at 0.50
tolerance, 0 ambiguous). Sizes TNR 9/10/11/14 pt; 78 bold; 0 option cells.
R49 FULL RULE (body, 313 first lines, 259/313 = 82.7% Tm-exact): offset =
0 if in-table; (1912−1854)/2048×size if first char ○/☐; gap/2 − 33/2048×size
if bold (corrected incl. style-bold); gap/2 otherwise (TNR gap 87/2048;
gap/2 = 0.297 @14 pt, 0.234 @11 pt). Pred = nearest phased-grid point to
(v−offset), origin 83.5; Tm-exact iff |pred − Word| ≤ 0.005.

### 1.1 Population and grid-snapped Tm-exact rates (560 LTR cells)

571 POM cells → **560 LTR** scored (1 RTL Basmala cell, tbl0 r1 c1, Arabic
Typesetting; 10 empty). Grid-snapped Tm-exact rates:

| variant | all 560 | clean 485 | recovered 75 |
|---|---|---|---|
| V0 in-table→0 (literal R49 FULL RULE) | 69 (12.3%) | 69 (14.2%) | 0 (0.0%) |
| V1 gap/2 | 356 (63.6%) | 348 (71.8%) | 8 (10.7%) |
| V2 gap/2 − 33u bold-corr | 400 (71.4%) | 392 (80.8%) | 8 (10.7%) |
| V2b gap/2 with bold→0 | **425 (75.9%)** | **417 (86.0%)** | 8 (10.7%) |
| V3 (V2 + option branch) | 400 (71.4%) | = V2 (0 option cells) | |

**V0 — in-table→0 — is REFUTED as a general rule: 12.3%.** Regular
in-table cells need gap/2, not 0. The R49 sub-rule was weak (n=17, all
bold) and does not survive the 571-cell test: on cells, the bold
correction is not −33u but ≈0 (bold cells need offset ≈ 0), while regular
cells need the full gap/2.

### 1.2 Raw residuals and implied Word ascent

V2: median −0.003, std 0.051, within 0.03: 253/560. V2b: median −0.011,
std 0.047, within 0.03: 254/560. dy0 (Word − v, no snap): regular median
+0.234 (exactly gap/2 @11 pt), std 0.056, range +0.126..+0.379; bold
median +0.014, std 0.044, range −0.045..+0.108. Implied Word_asc: regular
1866–1869 (matches R49 body 1867); bold 11 pt median 1908–1909 (matches
R49 TOC bold in-table 1909–1912, NOT body bold 1904–1905); 9 pt bold: all
8 cells exactly 1922 (tbl292 r1 header row, dy0 −0.045 — an unexplained
sub-cluster, recorded).

### 1.3 V2b does NOT transfer to the body — the two populations disagree on bold

V2b on the BODY (`r59a2_body_v2b.py`): **229/313 = 73.2% vs V2's 259/313 =
82.7%; bold-other collapses 90.2% → 53.7% exact (8 → 38 errors).** So
bold in BODY needs the 33-unit correction (offset ≈ 0.05–0.07), bold in
CELLS needs offset ≈ 0. The populations genuinely differ on the bold leg;
no single bold offset serves both.

**Refined candidate rule (banked, not shipped):** regular → gap/2
everywhere; bold in body → gap/2 − 33u; bold in table → 0; option branch
as before. Scores 259/313 body + 425/560 cells = **684/873 = 78.4%
combined — far from the 0-error ship gate.** Do NOT implement: the task's
ship condition (Tm-exact on BOTH populations simultaneously, 0 errors on
both) is not met by any variant, and the best combined score leaves 189
errors.

### 1.4 Row-top floor hypothesis REFUTED (`r59a3_rowtop.py`)

S5/S6 (pred = v − off − (row_top − floor(row_top))) score 44/482 = 9.1%
on regular cells vs S1 nearest-phase 73.9%; corr(dy0−gap/2, row-top phase
offset) only +0.209, slope 0.276 (not 1.0). Best snap is nearest
phase-grid (S1: 73.9% regular / 75.9% all with bold→0); S3 floor-phase
56.2%, S2 nearest-02 15.1%, S4 floor-02 21.4%. Row tops do not explain the
residual.

### 1.5 High-dy0 tail and the cell DROP-gate explanation REFUTED (`r59a4_dropgate.py`)

75 cells with dy0 > 0.30 (all regular, ~26 rows): NOT first rows of tables
(0/75 row==1), rarely first-on-page (5/75); vmod02 median 0.096 vs 0.052
rest. Step = round((word − pred_S1)/0.12) distribution: {−1: 101, 0: 427,
+1: 32}. DROP-gate (pitch_mod>0.06 AND phase-vmod<0.044) confusion:
**TP=4 FP=16 FN=97 TN=443**. Step −1 rows span vmod_ph 0.019–0.119 and
pitch_mod 0.019/0.049/0.099. Failure mode is precisely: **133/560 ±1-step
boundary flips (101 down, 32 up), row-level clustering (all cells in a
row share the step), no separator among pitch_mod/vmod_ph/bold/size/
table.** The pitch-11.499 family (mod 0.099) carries 34 of the 101
down-steps in 78 cells; the gate fires 20 times there and catches 4.

### 1.6 Step 1 verdict

DO NOT IMPLEMENT. No variant is Tm-exact on either population, let alone
both. Bank the refined candidate rule (§1.3) and the failure-mode record
(§1.5): the residual is a ±1-step boundary-flip population with row-level
clustering, not a gate failure.

## 2. (n_lines==3 AND vp<0.055) line-2 drop conjunction, cross-document test (`r59b6_conjunction.py` → `r59b6.out`, `r59b7_conjunction.py` → `r59b7.out`, `doc2_lines59.json`)

Method: doc2 3-line center cells from the R51 dump (498 cells, 12
qualifying: tbl315 r4/r5/r6, tbl318 r2, tbl321 r2/r3/r4/r5, tbl324
r2/r3/r4/r6; all pitch 31.335, valign center). vp1 from WC anchors (r58a
method). DROP must be tested on **Word-side gaps, not phase steps**:
doc2 pagination diverges (WC 108 pp vs Word 107 pp), so Word/WC y
alignment breaks and the n_k framework is meaningless across pages (v2/v3
produced nonsense n values like −1030, 2963). Word pitch here P≈30.48
(R58: hhea 30.50); DROP ⟺ g1 = Word_1 − Word_0 ≈ 30.36 (P−0.12);
FLOOR ⟺ g1 ≈ 30.48. Every first gap measured was 30.48–30.50 — never
30.36.

### 2.1 Matching pitfalls established (do not repeat)

Tm-multiset overlap page mapping FAILS (R58's `doc2_pagemap58.json` is
wrong: it mapped WC p86→Word p93 etc.; true pages per R58 r58d3 are
tbl315→84, tbl318→87, tbl321→90, tbl324→93). Word-word-overlap mapping is
also weak. 12-char span keys collide across tables/rows ('تستخدم المؤس'
shared by tbl318/321/324; 'ساهم التسويق' shared by tbl324 rows).
25-char per-span keys fail (spans are font-run fragments; the key exceeds
fragment length). Spaceless-normalized per-LINE matching failed (v5:
near-zero hits — PyMuPDF splits each visual line into several fragment
"lines" in the dict, and the fragments carry a hamza/lam transposition:
PDF 'اإللكتروني' norm 'االلكتروني' vs docx 'الإلكتروني' norm
'الالكتروني'). v3's table-majority resolution misassigned tbl318→p91
(tie-break by page number) and tbl324 r3/r4/r6 to the same span
(93, 280.85). Line collection must use a wide-span filter (w>20) —
narrow spans like '7' are centered 1-line numeric cells sitting 15.24
below line 1.

### 2.2 v6/v7: longest-common-prefix + skeleton verification

v6 (LCP ≥ 18 chars, aggressive Arabic normalization) resolved 6/12 rows
cleanly (tm_check 0.0 everywhere). The other 6 failed only because their
first lines split into short fragments (<18 chars each) — their y0 come
from the v2 12-char span hits, each uniquely identified on its table page
(body/appendix hits excluded by page), and v7 verifies each independently:
(a) tm_check = 0.0 against word-tm2.json; (b) skeleton check — the line's
fragments (|y−y0|<0.3, x-descending = RTL reading order, c1 column
x0≥330), concatenated and skeletonised (norm_ar + drop ا/ل, which absorbs
the hamza/lam transposition), start with the skeleton of the row's docx
key (11/12 full, tbl321 r5 partial 12-char prefix only — the continuation
fragment's x0 dips below 330; tm_check + y-order + unique v2 hit still
identify it); (c) y-order strictly increasing within each table.

### 2.3 Final per-row table (all 12 resolved, g1 with wide-span filter)

| cell | Word p | vp1 | g1 | verdict | conj. fires? |
|---|---|---|---|---|---|
| tbl315 r4 | 84 | 0.0952 | 30.48 | FLOOR | — |
| tbl315 r5 | 84 | 0.0896 | 30.48 | FLOOR | — |
| tbl315 r6 | 84 | 0.0852 | 30.48 | FLOOR | — |
| tbl318 r2 | 87 | 0.0736 | 30.48 | FLOOR | — |
| tbl321 r2 | 90 | 0.0736 | 30.48 | FLOOR | — |
| tbl321 r3 | 90 | 0.0692 | 30.48 | FLOOR | — |
| tbl321 r4 | 90 | 0.1848 | 30.50 | FLOOR | — |
| tbl321 r5 | 90 | 0.1804 | 30.48 | FLOOR | — |
| tbl324 r2 | 93 | 0.1287 | 30.48 | FLOOR | — |
| tbl324 r3 | 93 | 0.0896 | 30.48 | FLOOR | — |
| tbl324 r4 | 93 | 0.0852 | 30.50 | FLOOR | — |
| tbl324 r6 | 93 | 0.0917 | 30.48 | FLOOR | — |

vp1 values: [0.0692, 0.0736, 0.0736, 0.0852, 0.0852, 0.0896, 0.0896,
0.0917, 0.0952, 0.1287, 0.1804, 0.1848]; minimum **0.0692 > 0.055**.
g1 = 30.48 (×10) / 30.50 (×2). **DROP = 0, FLOOR = 12.** Three rows
(tbl315 r5/r6, tbl324 r6) show only 2 lines in the wide-span window (the
3rd line is a narrow span; tbl315 r5's window instead catches the next
row's first line, g2 = 47.31 — a window artifact, not a drop); their g1
values are clean. **Conjunction: TP=0 FP=0 FN=0 TN=12** (9 clean + 3
with g1-only measurement).

2-line center controls (vp<0.055): tbl324 r3 c5 ('أوافق بشدة', vp 0.0372)
resolved — Word p93 y0 = 296.09 (pred 296.57; the +15.24 offset from the
c1 first line 280.85 is the centering of a 2-line cell in a 3-line row),
g1 = 30.48 FLOOR. So a 2-line cell at vp 0.0372 does NOT drop — the
**n_lines==3 clause is load-bearing**. tbl315 r5 c5 unresolved (no
'أوافق' span near the predicted y on p84); tbl345 r1 c1/c2 ('معامل
الارتباط (r)', 'مستوى الدلالة', vp 0.0212) unresolved — the correlation
table's header is not found by skeleton matching on pp<106 (its
occurrences on pp94–99 are body text, not the table header).

**POM: 0 center 3-line cells** (all 571 cells vAlign top; 11 3-line
cells, all top) — contributes nothing.

### 2.4 Step 2 verdict

VACUOUS on doc2 (0 fires, 0 drops, 12/12 FLOOR at vp ≥ 0.0692) and
vacuous on POM (0 qualifying cells) — the conjunction is **neither
confirmed nor refuted** cross-document, the same pattern as POM and the
R58 carve-out. Combined with the thesis (TP 6 / FP 1 on n=19), it stays
banked, not shipped. The doc2 vp1 floor (0.0692) sits just above the
0.055 gate, so doc2 cannot discriminate the conjunction at all — a
discriminating document would need 3-line center cells with vp < 0.055.

## 3. R51 phase-fit disagreement list re-check (`r59c_disagree.py` → `r59c.out`, `disagree_*.json`; `r59c2_check.py` → `r59c2.out`)

Method: mirrors `r58c_phase30.py` exactly for the point sets (cells
re-matched at 0.30 and 0.15; probes from cells-tm.csv; doc2/POM raw Tm,
70 < y < 640), but keeps FULL identities (source + page + y + obs/model
phase + table/rowseq/col + text) for every disagreement at the center
(83.83, 167.41) and at (83.5, 167.5), for BOTH the 0.30 set (3204 pts)
and the 0.15 set (3195 pts), and diffs them. (Note: `load_tm` in r51e
drops page info; this script keeps it.)

### 3.1 Counts and diff — identical

| set | center (83.83, 167.41) | origin (83.5, 167.5) |
|---|---|---|
| 0.30 (3204 pts: cells 546, doc2 1394, POM 1264) | **69** (doc2 62, POM 7) | **70** (cell 1, doc2 62, POM 7) |
| 0.15 (3195 pts: cells 537) | **69** (doc2 62, POM 7) | **70** (cell 1, doc2 62, POM 7) |

**Diff 0 in both directions at both centers** (0.30 ∖ 0.15 = 0,
0.15 ∖ 0.30 = 0). The 9 recovered TOC rows (tbl25 r8/r12/r16/r20/r33/
r37/r41 c1 pp7–8, tbl27 r8/r12 c1 p9; d15 None → d30 0.15–0.20) appear in
**0 of the 4 disagreement lists** — they all score correctly, as R58
reported. The single cell disagreement at origin is still **tbl25 r36 c1
p8 'الخاتمة' v=418.59** (obs 0.05 vs model 0.07 — just across the 0.0051
boundary; it agrees at the center). There are NO cell disagreements at
the center in either set.

### 3.2 doc2 62 — all chart text, confirmed by span text

All 62 are on pp70–80. Span-text classification of all 62: **53
percent-labels** ('80%', '60%', '54.9%', '43.1%', '2.0%', '0%' …) and
**9 Arabic category-axis labels** ('ذكر أنثى لم يجب', 'أقل من25سنة من25
إلى أقل من35', 'ثانوي أو أقل دبلوم بكالوريوس', 'مدير موظف إداري موظف
تسويق أو مبيعات', 'أقل من5سنوات من5 إلى أقل من10' … — at y = 261.72 /
278.28, below the percent labels). 0 pure-number, 0 other. All 62/62 are
Excel chart (drawing) elements — out of scope, as R51 concluded. No
doc2 disagreement exists outside pp70–80.

### 3.3 POM 7 — all first-on-page; 6/7 LTR with a tight offset cluster that is NOT gap/2

| POM p | y | obs / model | rank on page | span text | first strong |
|---|---|---|---|---|---|
| 1 | 81.84 | 0.00 / 0.02 | 1/23 | Basmala (presentation forms) | RTL |
| 5 | 82.80 | 0.00 / 0.02 | 1/17 | 'Table of Contents:' | LTR |
| 26 | 82.44 | 0.00 / 0.02 | 1/48 | '6–10 years 9 8.9' | LTR |
| 27 | 81.48 | 0.00 / 0.02 | 1/49 | 'controlled postoperative' | LTR |
| 29 | 81.48 | 0.00 / 0.02 | 1/35 | 'fundamentally a patient' | LTR |
| 35 | 80.64 | 0.00 / 0.02 | 1/62 | 'diploma' | LTR |
| 36 | 80.64 | 0.00 / 0.02 | 1/21 | '(n = 35)' | LTR |

Quantitative check (`r59c2_check.py`): nearest WC Tm on the same page
(wc-tm3.json) gives **Word−WC = −0.40, −0.33, −0.36, −0.36, −0.26,
−0.26** for the 6 LTR lines — a tight cluster (std ~0.06), systematic,
not noise. But it is **NOT the R49 gap/2 value**: gap/2 for TNR at these
sizes (9.0–14.04 pt) is +0.38..+0.60 with the OPPOSITE sign (Word BELOW
WC); the observed offset is Word ABOVE WC by 0.26–0.40. It is also not
−(gap/2 + 0.12) within better than 0.05 on every line, and that form has
no mechanism — it is not claimed. So the 6 LTR lines are NOT
quantitatively explained by the LTR offset feature. The standing R51
explanation stands: first lines on a page sit at their natural position,
not on the grid — the phase model was fitted on body/cell lines and
first-on-page lines are outside its population. Newly recorded: the LTR
correlation (6/7) and the measured offset cluster (−0.26..−0.40), which
any future first-line rule must reproduce. The 7th (p1 Basmala) is the
document's first line, decorative, in Arabic Typesetting — also outside
the model's population. **No disagreement in either list is explained by
a feature already in hand in the quantitative sense; all 69 are accounted
for by out-of-scope / out-of-population categories already recorded
(chart text 62, first-on-page 7).**

## 4. Verification and references

- No QEMU running (`pgrep qemu` empty) at every check; VM never touched.
- Fonts: found WIPED by the mid-round host replacement (fc-list empty
  for all four families); reinstalled from ~/workspace/fonts/ with md5s
  verified (SA dd1e2ecd…/55f991fd…, TNR 01d51f02…/a0ca394c…/4e082879…/
  325b7ab3…, Carlito 4 faces, Arial 4 faces) + `fc-cache`; verified SA 2,
  Carlito 4, Times New Roman 4, Arial 4.
- PyMuPDF: wiped with the replacement; reinstalled
  (`pip install --break-system-packages PyMuPDF`).
- **Binary verification:** the on-disk release binary
  `target/release/wordcraft-cli` (md5 `22e09194e299a690d8d68c42524689e8`,
  78,784,304 B) re-renders the thesis **byte-identical to the r62
  reference render** (`8a88b64936fab55df1294d2c7207666b`, 100 pp) — it IS
  the true r62 binary. Correction: `8a88b649…` is the r62 *render* md5
  (R53), not a binary md5; the round brief's "r62 release binary md5
  8a88b649" conflated the two. Future rounds should cite the binary as
  `wordcraft-cli` 22e09194… and the render as 8a88b649….
- Reference md5s unchanged at round end: SM thesis docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb` (282,659 B); Word 2013 PDF
  `bc2d013b38c5b3504a7010d0cf948103` (100 pp); r62 re-render
  `8a88b64936fab55df1294d2c7207666b` (100 pp, re-verified this round).
- `git status -- crates/` empty; no engine file touched; scratch in
  `~/workspace/r59-scratch/` (NOT committed per §35).

## 5. Root causes per page (unchanged from Round 58)

- p91 (0.9632): item-cell first lines (Tables 11/12 heading area) +
  paren-font residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32
  pt — no layout fix exists). Step 1 moves 0 lines here (first-line
  offsets are a different mechanism from the cell DROP-gate).
- p87 (0.9735) / p88 (0.9740) / p89 (0.9756): the 6 dropped line-2s live
  here; the conjunction that would fix them (step 2) is vacuous
  cross-document and stays banked. Residual is center-cell placement at
  vmod ~0.09–0.12 + number pitch.
- p12 (0.9723): dec=+1 CEILs; blk35 unreachable by every tested gate.
  Unchanged.
- p78 (0.9848): blk191 inseparable R1 FP. Unchanged.
- p95 (0.9809): blk272 lost true DROP. Unchanged.

## 6. SSIM (unchanged by construction)

Mean **0.9822 @150 dpi / 0.9829 @300 dpi**, min 0.9632 (p91), 100 pp,
0 pages regressing, 0 new overall SSIM/drift. No SSIM re-measurement was
run (no engine file touched, no variant built); the re-render in §4 is
byte-identical to the r62 reference render, which is itself the SSIM
baseline.

## 7. What remains / next step

- The conjunction (n_lines==3 AND vp<0.055) needs a discriminating
  document: doc2's 3-line center cells bottom out at vp 0.0692 and POM
  has none. A probe Word run (separate coordinator + user's fresh
  confirmation) with 3-line center cells spanning vp < 0.055 is the only
  way to confirm or refute it — the thesis alone cannot, and no other
  document in hand can.
- The POM LTR first-on-page cluster (Word−WC −0.26..−0.40, 6/6 LTR) is
  the sharpest open first-line fact: a future first-line rule must
  reproduce that cluster, and gap/2 with the wrong sign is refuted for
  it. The ±1-step boundary-flip population in POM cells (133/560, row-
  clustered, no separator) is the sharpest open cell fact.
- The phase-fit disagreement list is now fully classified (62 chart +
  6 LTR first-on-page + 1 decorative first line at center; + tbl25 r36
  'الخاتمة' at origin only). Nothing in it points at a shippable engine
  change.
- Standing: the [0.037,0.038] carve-out, the R54 30.592 lead, and the
  R59 refined LTR candidate all remain banked for a parent judgment call;
  none ships on this evidence.
