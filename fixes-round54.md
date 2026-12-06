# Round 54: joint mechanism hunt for bold headings stepping +1/+2 at low vmod; space-before placement difference round — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no variant built, no
SSIM re-measurement needed (no engine file touched, no build run — all
SSIM numbers are the r48 r62 baselines by construction).** Both steps of
this round end without a shippable fix:

1. **Joint mechanism hunt — NO clean mechanism exists** on any feature
   set tried: content (a), position (b), run-level formatting (c),
   style/outline (d), following paragraph (e) — singles, pairs
   (~1,200 conjunctions over 52 binarised predicates) and threshold
   scans, on the joint SM + doc2 cohort (612 first lines: 16 +2s, 19
   R1-miss +1s, 129 R1-caught +1s, 302 floors, 146 drops). Best
   supplementary candidate: **single-line AND pitch_mod > 0.10**
   (equivalently pitch 30.592, the 1.15× default line-spacing pitch
   for bold SA16 with no explicit line spacing) — catches 23/35 missed
   step-ups (13/16 +2s, 10/19 R1-misses) with **ZERO false positives
   on C+D+E**, i.e. it would fix 10 first lines (0→+1) with 0 new
   decision-data errors. It does NOT ship: 12 misses remain and
   pitch_mod > 0.10 is a fitted threshold on n=25 with no causal
   mechanism for why a 1.15× single-line paragraph ceils at low vmod
   while 1.0×/1.5× ones floor there. Banked as the R54 lead.
2. **Space-before placement — CORRECTION to Round 53 §2.6: no
   placement difference exists at all.** Both engines place
   space-before inside the cell; the probe eps (−0.99) is fully
   explained by the anchor dump's `row_top` being the FIRST-LINE top
   (content top + align_dy + first-paragraph before), not the true
   row top — proven on the thesis (row_top == v − asc on 479/479
   cells) and on probe33 (Word row spans 21.48/65.76/65.76 vs WC true
   spans 21.47/65.76/65.76; first baselines identical, tm_diff 0.0).
   Thesis quantification: TOC tables carry (40,40) twips, body tables
   (20,20); the gap term max(0, before(N) − after(N−1)) is 0 on all
   467 per-column transitions; max |tm_diff| over 479 matched cells
   is 0.120 (one grid step, gate decisions), no 1–2 pt shift
   anywhere; WC true-top spans equal the previous row's height
   exactly on 100/100 adjacent-row pairs. **Zero baselines shift, zero
   SSIM effect, no engine change.** Code sites banked (§2.4).

Instrument bug found and fixed mid-round: the new run-props extractor
(`r54a_joint.py::extra_run_props`) shadowed the loop variable `i`
with the paragraph mark's `w:i` element, collapsing ~176 paragraphs
into a single `None` key — the first draft's §(c) results (all
run-level features absent) were VOID. Fixed (renamed to `i_el`),
re-verified (314/314 SM + 415/415 doc2 int keys), full hunt re-run;
§(c) numbers below are from the fixed run. The pre-fix output is
discarded, not cited.

No host incident this round: fonts verified present before measuring
(Simplified Arabic 2, Carlito 4, Times New Roman 4, Arial 4);
PyMuPDF + scikit-image 0.26.0 present; VM confirmed DOWN
(`pgrep qemu` empty) and never booted; no build was run (none needed).

## 1. Joint mechanism hunt (`r54a_joint.py` → `r54a.out`, `r54a_joint.json`)

Cohorts (first lines, chunk decision `dec` from the canonical
decision data — SM `features45.json`, doc2 `doc2_features.json`;
R1 = (both/either) T=0.066 recomputed per Round 53 §3.1):

| cohort | definition | n |
|---|---|---|
| A | dec == +2 (the +2 headings) | 16 (SM 6, doc2 10) |
| B | dec == +1 AND R1 predicts ≠ +1 (the CEIL misses) | 19 (SM 8, doc2 11) |
| C | dec == +1 AND R1 predicts +1 (caught +1s) | 129 |
| D | dec == 0 (floors — FP population) | 302 |
| E | dec == −1 (drops) | 146 |

A = SM blk 4, 10, 182, 184, 186, 193; doc2 blk 8, 9, 10, 80, 85, 93,
95, 103, 106, 133. B = SM blk 35, 108, 180, 181, 188, 190, 194, 259;
doc2 blk 7, 31, 76, 99, 102, 114, 123, 143, 169, 394, 425. R1 on A:
predicts +1 on 15/16, 0 on 1 (SM blk186 'أداة البحث', v02=0.006,
ph=0.046) — i.e. R1 already under-predicts the +2s as +1; the +2
problem is a +1→+2 problem, not a 0→+1 problem. A joint mechanism is
a predicate firing on ALL of A+B (35) with ZERO fires on C+D+E; a
supplementary OR-branch needs 0 fires on D+E (firing on C is
redundant-correct, firing on A is already-covered).

### 1.1 (a) Content — first-line word count, first word, digit/paren, single-word, colon, ordinal

| candidate | TP_A/16 | TP_B/19 | TP_AB/35 | FP_C | FP_D | FP_E |
|---|---|---|---|---|---|---|
| first line ≤ 2 words | 8 | 6 | 14 | 9 | 19 | 0 |
| ends with colon | 7 | 6 | 13 | 6 | 12 | 2 |
| first line ≤ 3 words | 10 | 9 | 19 | 25 | 39 | 1 |
| starts with ordinal | 3 | 5 | 8 | 15 | 13 | 0 |
| has digit (first line) | 3 | 5 | 8 | 32 | 46 | 28 |
| has parenthesis (first line) | 2 | 3 | 5 | 24 | 30 | 19 |
| single-word first line | 0 | 0 | 0 | 3 | 6 | 0 |
| first line ≤ 12 chars | 3 | 4 | 7 | 5 | 10 | 0 |

Word-count distributions overlap completely (A {2:8, 3:2, 4:5, 7:1};
B {2:6, 3:3, 4:5, 6:2, 7:3}; C {1:3, 2:6, 3:16, 4:5, 5:10, 6:40,
7:36, 8:12, 10:1}). First words of A: بحث، د.، منهجية، المنهج،
أداة، أخلاقيات، معزة، مناسك، هيام، ثانياً:، أهداف، الفرضية،
الفرضيات، الحدود، أولاً:، رابعاً:. No content feature separates;
the closest (≤2 words, ends-colon) still leave 21–22 misses at
6–9 FPs. **Content is refuted as the separator.**

### 1.2 (b) Position — lines since last heading, distance from chapter start, first on page, previous is a table caption

| candidate | TP_AB/35 | FP_C | FP_D | FP_E |
|---|---|---|---|---|
| page == 1 (cover/front matter) | 6 (A 5, B 1) | 1 | 10 | 0 |
| first chunk on its page | 5 | 18 | 82 | 64 |
| previous chunk is a table caption | 0 | 8 | 15 | 5 |
| previous docx para is a table caption | 0 | 0 | 0 | 0 |
| is itself a chapter-start chunk | 1 | 2 | 2 | 0 |
| lines_since_h1 ≤ 0 | 5 | 7 | 5 | 3 |
| lines_since_h1 ≤ 5 | 9 | 13 | 20 | 12 |
| lines_since_h2 ≤ 0 | 16 | 16 | 66 | 26 |
| lines_since_h2 ≤ 5 | 23 | 51 | 119 | 61 |
| lines_since_chapter ≤ 5 | 3 | 3 | 6 | 3 |
| lines_since_h1 is None (no earlier style-heading) | 7 | 16 | 20 | 0 |

H1 = style heading (`pstyle` Heading*); H2 = H1 OR (bold AND
single-line AND dec ∈ {1,2}). A values: lines_since_h1
[0, 0, 1, 2, 5, 10, 40, 733, 739, 747, 765] (5 of 11 with a value
are ≤ 10 — the p1 cover +2s have None, counted separately);
lines_since_chapter [1, 7, 15, 33, 41, 46, 51, 53, 66, 68, 108];
C ranges cover all of these (lines_since_h1 0..879, chapter
0..704). **Position is refuted.** Two negative notes worth
banking: (i) 5/16 +2s sit on page 1 (cover/front matter: SM blk4/10
+ doc2 blk8/9/10) with only 1 FP in C — the cover-page +2s are real
but not separable (the other 11 +2s are mid-document); (ii)
**previous-is-a-table-caption is a clean NEGATIVE separator in the
other direction: 0/35 step-ups follow a caption, vs 28 chunks in
C+D+E that do** — a chunk after a caption never steps up, but that
rules nothing in.

### 1.3 (c) Run-level formatting beyond bold — NEW, now measured correctly

caps / smallCaps / underline / strike / vanish: **0 occurrences in
all 612 first-line chunks of both documents** — these features do
not vary in the cohort at all, so they cannot separate anything
(clean negative: the documents simply never use them on first
lines). Run size spread > 0: 0/35 (every paragraph's runs share one
size). Run colour: 2/35 TP (both B, colour `'auto'` — i.e. the
default, effectively no colour), FP_C 5, FP_D 6 — noise.
Paragraph-mark (pPr/rPr) bold: TP_AB 21/35 (A 10/16, B 11/19),
FP_C 40, FP_D 49 — enriched in step-ups (60% vs 31% of C, 16% of
D) but far from clean; the mark's bold just mirrors the run bold
(Word sets the mark's rPr to match). Mark size set: 31/35 TP at
FP_C 83. Mark caps/colour/underline: 0–2 TP. Single run: 18/35 at
FP_C 78. **Run-level formatting is refuted as the separator.**

### 1.4 (d) Style name and outline level (joint table)

Heading style: 4/35 TP (A 1, B 3) at FP_C 6. outlineLvl == 2:
3/35 at FP_C 4. pstyle == Heading3: 3/35 at FP_C 4. NOT heading
style AND bold: 27/35 at FP_C 94. Style distribution — A: (None,
None) 15, (Heading3, 2) 1; B: (Heading3, 2) 2, (Heading1, 0) 1,
(None, None) 16; C: (None, None) 115, (Heading3, 2) 4, (Heading2,
1) 1, (Heading1, 0) 1, (None, 1) 8. Only 4 of the 35 step-ups
carry a heading style at all; 31 are style-None. **Style/outline
is refuted (again — consistent with Round 47).**

### 1.5 (e) Following paragraph — the "borrow" hypothesis: REFUTED

next_dec distributions — A {0:7, 1:5, 2:2, −1:1, None:1}; B {0:11,
1:2, 2:3, −1:2, None:1}; C {0:62, 1:32, 2:4, −1:22, None:9}; D
{0:120, 1:65, 2:6, −1:61, None:50}. Predicates: next_dec ∈
(+1,+2): TP_AB 12/35, FP_C 36; next_dec == +2: 5/35, FP_C 4;
next_dec == 0: 18/35, FP_C 62; next chunk bold: 20/35, FP_C 50;
next chunk is heading style: 2/35, FP_C 3; next space_before > 0:
3/35, FP_C 20. Prev-chunk dec is no better (prev ∈ (+1,+2):
15/35, FP_C 29). Word does NOT borrow the step from the next
paragraph: a +2's next chunk steps up 7/16 of the time vs 36/129
for caught +1s and 71/302 for floors — a weak enrichment, not a
separator, and 9/16 +2s are followed by dec 0/−1/None chunks.
**Borrow hypothesis dead.**

### 1.6 Layout values (reference — known to overlap)

bold: 31/35 TP at FP_C 100. single-line paragraph: 34/35 (A 16/16,
B 18/19 — the one multi-line B is doc2 blk394, 2 lines) at FP_C 91.
keepNext: 9/35. at_top: 3/35. dy0 ≤ −0.15 (SM only; doc2 has no
dy0): 8/35 at FP_C 15 — SM +2 dy0 values [−0.32, −0.27, −0.24,
−0.20, −0.20, −0.15] vs B [−0.15, −0.15, −0.12×5, −0.08]: the +2s
sit 0.15–0.32 pt below WC, the misses 0.08–0.15 below — a
gradient, not a separator (15 C chunks also reach ≤ −0.15),
consistent with Round 47. A vmod/ph pairs span the full range
(v02 0.006–0.104, ph 0.005–0.11); B vmod/ph are low (0.001–0.107,
mostly < 0.05) — no vmod separator, as established in Rounds
48/53.

### 1.7 Pair search and threshold scans — no clean pair

~1,200 conjunctions over 52 binarised predicates (content,
position, run-level, style, next/prev, layout). Top by TP_AB:
`mark_sz_set AND single_line` 31/35 at FP 140;
`bold AND single_line` 31/35 at FP 182;
`single_line AND line!=360` 30/35 at FP 77;
`bold AND line!=360` 28/35 at FP 66. **539 pairs have ZERO FP on
C+D+E; the best TP_AB among them is 23** — all of them are
`pitch30.592` (or `pitch_mod>0.10`) AND one more condition, i.e.
subsets of §1.8. Threshold scans on continuous features
(lines_since_h1/h2/chapter, chunks_since_*, nwords, nchars,
lines_above): no threshold gives FP=0 with TP_AB > 1 (the only
FP=0 option is lines_since_chapter ≥ 732, TP_AB 1 — trivial).
A-only best pair: `single_line AND line!=360` TP 16/16 at FP_C 28.
B-only best pair: `single_line AND jc=both` TP 16/19 at FP_C 54.
**No single feature, pair, or threshold separates the cohort.**

### 1.8 The closest lead: pitch 30.592 / pitch_mod > 0.10 (BANKED, not shipped)

| predicate | TP_A | TP_B | TP_AB | FP_C | FP_D | FP_E |
|---|---|---|---|---|---|---|
| pitch == 30.592 | 13/16 | 10/19 | 23/35 | 1 | 1 | 0 |
| single_line AND pitch == 30.592 | 13/16 | 10/19 | 23/35 | 0 | 0 | 0 |
| pitch_mod > 0.10 AND single_line | 13/16 | 10/19 | 23/35 | 0 | 0 | 0 |
| line is None AND single_line AND bold | 13/16 | 11/19 | 24/35 | 1 | 10 | 1 |

What pitch 30.592 IS: bold SA16 with NO explicit line spacing
(line_tw None, lineRule None) — asc 18.875, desc 7.727, identical
metrics to pitch 26.602 (line=240/auto), but pitch = 26.602 × 1.15
= 30.5923. It is Word's 1.15× default line-spacing multiple
applied when no spacing is set (regular SA16 likewise: 26.523 ×
1.15 = 30.5015 ≈ pitch 30.502, n=20). WC computes the same pitch,
so the pitch itself is not the discrepancy — the discrepancy is
the DECISION: Word steps these single-line 1.15× paragraphs up at
low vmod where R1 says floor. The two false positives of the bare
pitch predicate are SM blk191 (D, dec=0, 3 lines, 'الحدود
الزمانية…') and blk192 (C, dec=+1, 3 lines, 'الحدود المكانية…') —
the ONLY multi-line chunks at this pitch; single-line removes
both, giving the FP=0 form. As a supplementary OR-branch it would
fix 10 B first lines (0→+1) with 0 new decision-data errors (the
13 A fires are already +1 under R1; the C fire is blk192, already
+1). **Why it does not ship:** 12 misses remain (by family:
(26.602, 240): 4; (39.902, 360): 3; (39.785, 360): 2; (30.502,
None): 1; (20.970, None): 1; (53.047, 480): 1), and no causal
story explains why a 1.15× single-line paragraph ceils at low
vmod while 1.0× and 1.5× single-line paragraphs floor there —
`line is None` alone is much worse (24/35 at FP_D 10), so the
pitch value, not the spacing condition, carries the signal: a
fitted constant on n=25. Within-family scans confirm the other
families are inseparable (26.602: best 4/4 TP at 5 FP(DE); 39.902:
3/3 at 45 FP; 39.785: 2/2 at 162 FP — at pitch 39.785 Word almost
never steps up, 2/266; 30.502: 1/1 at 1 FP; 20.970: 1/1 at 2 FP;
53.047: 1/1 at 0 FP on n=1). The lead is banked for a future round:
either a mechanism is found for the 1.15× ceil, or the probe51ceil
Word run discriminates the low-vmod CEIL region directly.

Minimal pair — SM blk191 vs blk192 (p78, consecutive paragraphs,
both pitch 30.592, bold, jc=both, sb=0, sa=0, line None, keepNext
False, pstyle None, 3 lines, 35 words, first word 'الحدود', no
digit/paren/colon/ordinal, no caps/underline, mark bold absent
(mark size 32 set), n_runs=4, dy0 −0.03 vs −0.05): blk191 floors (dec=0, R1 FP via
v02=0.072) while blk192 ceils (dec=+1, R1-caught via ph=0.098).
They differ only in vmod/ph (0.072/0.042 vs 0.028/0.098),
first-line word count (7 vs 6), next/prev dec, and lines-since
counters. Any vmod-threshold CEIL branch that fires on blk192's
profile also fires on blk191's — this pair alone defeats a
threshold CEIL branch, and it is the same pair that blocks the
30.592 rule from being more than a single-line restriction.

## 2. Space-before placement difference round (`r54b_spacebefore.py` → `r54b.out`)

### 2.1 Thesis quantification — which tables/rows carry space_before

16 body tables, 135 rows, 546 cells, 546 cell paragraphs — ALL
single-paragraph cells, ALL pStyle None. Spacing (before, after)
in twips: **(40, 40) on 124 paragraphs — the three TOC tables
(tbl25: 41 rows/82 cells, tbl27: 14/28, tbl29: 7/14; 2.00 pt)**;
**(20, 20) on 422 paragraphs — all 13 body tables (1.00 pt)**.
Every table is internally uniform. The per-column gap term
max(0, before(N) − after(N−1)) is **0 on all 467 transitions**
(no non-zero gap anywhere). Correction to Round 53 §2.6: the
thesis is NOT "uniform 20/20" — it is (40,40) on TOC tables and
(20,20) on body tables; what is uniform is before == after within
every table, so the gap term is 0 everywhere.

### 2.2 Does WC's placement shift any baseline vs Word? NO

479 thesis cells with a Word Tm match (9 unmatched). tm_diff
(Word first baseline − WC first baseline) by rowseq: row 1: 18/81
with |tm_diff| > 0.01, max 0.050; rows 2–3: 18/76 each, max
0.070–0.080; rows 4–6: 57/76, 48/67, 48/53, max 0.120 — the known
gate-disagreement rows (Likert tables), not spacing. **Max
|tm_diff| over all 479 cells is 0.120 — exactly one grid step.**
A spacing placement difference would appear as a systematic
±1.00 pt (body tables) or ±2.00 pt (TOC tables) offset on rows
2+; none exists. The 39 cells with |tm_diff| > 0.05 are all
≤ 0.120 and are gate/CEIL decisions (e.g. tbl25 r21 c1 +0.080, the
known TOC CEIL; tbl214 r2 −0.070 / r3 +0.080, gate disagreements).
eps (Round 53 row-top data) by rowseq: row 1 all 0.000 (81/81, by
definition); rows 2+ means −0.03..+0.05, ranges within ±0.099 —
phase differences, no 1–2 pt jumps. **Zero baselines shift on the
thesis from space-before placement; zero SSIM effect.**

### 2.3 CORRECTION to Round 53 §2.6: the placement difference does not exist

Round 53 read the probe eps (−0.99 on probe33/34 rows 2–4) as
"WC puts the +1.00 pt spacing change as an inter-row gap, Word
puts it inside the cell". That reading is wrong; the eps is a
measurement artifact of the anchor dump's `row_top` definition:

- **The dump's `row_top` is the FIRST-LINE top, not the true row
  top.** Verified on the thesis: row_top == v − asc on 479/479
  matched cells (0 mismatches). The first-line top = content top
  + align_dy + first-paragraph before. Round 53's "true row top =
  row_top − align_dy" is actually content top + before — it omits
  both the cell top margin/band (0.5 pt) and the before-offset.
- On probe33 tbl1 (row 1: before=0; rows 2–4: before=20 twips =
  1.00 pt): WC's first-line tops are 93.620 / 116.090 / 181.850 /
  247.611; correcting each by (align_dy + cell_top + before) gives
  true tops 93.120 / 114.590 / 180.350 / 246.110. Word's border
  y0s from the Word PDF are 93.14 / 114.62 / 180.38 / 246.14 /
  311.93. **Word row spans: 21.48 / 65.76 / 65.76; WC true spans:
  21.47 / 65.76 / 65.76** — identical within 0.01. First
  baselines: Word 106.46 / 129.02 / 194.78 vs WC 106.46 / 129.02 /
  194.78 (tm_diff 0.0 on rows 1–3).
- **WC inserts no inter-row gap.** On the thesis, true-top span
  minus previous row_h is EXACTLY 0.000 on 100/100 adjacent-row
  pairs (the 9 apparent +25.47 outliers are pairs spanning a
  skipped intermediate row — each spans exactly 2 row heights:
  8 of the skipped rows are cells without a Word Tm match and the
  9th, tbl25 p7 row 6, is absent from the cells data entirely).

The correct statement: **both engines place space-before inside
the cell** (WC: `boxes.rs:321-322`, first paragraph's before
applied to y before the paragraph is placed; Word: first-line
offset +1.00 larger than WC's row-top-relative offset — which is
the same +1.00, measured from different origins). The baselines
coincide; the row tops coincide; only the dump's row_top
definition differed. The probe eps is VOID as evidence of a
placement difference (it remains void as gate evidence, as in
Round 53). Round 53 §2.6's "recorded, not fixed" placement
difference is hereby withdrawn as a WC-vs-Word behaviour
difference — what remains is the (correct) shared behaviour, now
banked with its code sites.

### 2.4 Code sites (banked mechanism)

- `crates/layout/src/boxes.rs:82-127` — `paragraph_spacing`:
  within a cell, paragraph i>0 gets
  `before = (before - previous_after).max(0.0)` (lines 106, 125);
  same-style/contextual collapse above it.
- `crates/layout/src/boxes.rs:321-322` — `layout_box`:
  `let applied = if i == 0 { before } else { before.max(0.0) };
  y += applied;` — the first paragraph's space_before is applied
  INSIDE the cell (its first line sits `before` below the content
  top); later paragraphs' before is net of the previous after.
- `crates/layout/src/table.rs:879` — row height `rh` = max cell
  height (+ insets; the cell height includes the first para's
  before via `layout_box`).
- `crates/layout/src/boxes.rs:130-186` — `layout_table_block`:
  `row_y = ty; … row_y += row.height;` (line 182) — row tops
  accumulate row heights exactly; no inter-row gap term exists
  anywhere in the table path.
- `crates/layout/src/table.rs:1013` — `finish_table_rows`:
  `dy` by valign (Top 0 / Center (span−h)/2 / Bottom span−h) —
  the align_dy term in the dump's row_top.
- The anchor dump's `row_top` (temporary instrumentation, reverted
  in Round 46/47) = first-line top = v − asc. Any future eps work
  must subtract (align_dy + cell_top + first-para before) to get a
  true row top; comparing Word borders directly against dump
  row_top conflates the before-offset with a row-top difference.

No engine change follows: the placement is already correct on
both sides, and the thesis has no row where before changes
between consecutive rows (gap term 0 everywhere), so even a
hypothetical placement change could move nothing on the thesis.

## 3. Root cause per worst page (updated with Round 54 evidence)

- **p91 (0.9632, worst).** Unchanged. Gap = paren-font residual
  (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — NO layout
  fix exists) + CEIL cells + phase-gate over-fire cells. The joint
  hunt found no separator for the CEIL/+2 cohort on any feature
  family this round.
- **p87/88/89 (0.9735/0.9740/0.9756).** First lines land exactly;
  the 481.87–565.75 true-drop block is missed by the fixed gate
  (r63 caught it: +0.005). Row-top/accumulation dead (Round 53);
  this round's hunt was CEIL-side and adds nothing to the DROP
  gate. The gate has no known separator.
- **p12 (0.9723).** dec=+1 CEIL lines blk35/37/38/39. R1 catches
  3/4; blk35 remains unreachable — confirmed again in the joint
  table: pitch 39.902 family has 3 TP vs 83 FP(DE) and 68 C, best
  within-family predicate 3/3 TP at 45 FP. No clean CEIL branch
  exists.
- **p78 (0.9848).** blk191 inseparable R1 FP — now characterised
  as a minimal pair with blk192 (§1.8): identical formatting, one
  floors, one ceils; any vmod-threshold CEIL branch fires on both.
  Within pitch 30.592, single-line ⟺ step-up is clean on n=25
  (23 step-ups single-line; blk191 the only floor, 3-line) — but
  blk192 (3-line, +1, R1-caught) breaks the biconditional, and the
  rule still misses 12/35 step-ups elsewhere.
- **p95 (0.9809).** blk272 lost true DROP. Unchanged.
- **p7 (0.9782).** TOC cells; the 1 true phase-scale CEIL (tbl25
  r21) has no separating feature (Round 53 §3.3). New this round:
  the TOC tables carry (40,40) spacing (2.00 pt) vs (20,20) on
  body tables — quantified, thesis-unaffecting (§2.1).

## 4. SSIM / page count — unchanged by construction

No engine change was made, no variant was built, no build was run
and no re-render was produced: the on-disk release binary is the
Round 53 r62 binary, untouched (`git status -- crates/` empty),
and the r62 reference render stands (md5
`8a88b64936fab55df1294d2c7207666b`, 100 pp). Overall mean **0.9822
@150 dpi / 0.9829 @300 dpi**, min 0.9632 (p91), median 0.9804;
page count **100 pp**; **0 pages regressed** (no change); drift
0.0000.

## 5. What remains / next step

1. **probe51ceil Word run** (separate coordinator + user's fresh
   plain-words confirmation — NOT this round's scope). Its low-zone
   cells directly test the over-fire region (vmod_ph 0.01–0.02) and
   are now MORE decision-relevant: the joint hunt's best lead
   (single-line + pitch_mod > 0.10) is a low-vmod CEIL claim, and
   the probe's structure × vmod-zone design is the remaining
   discriminator for whether low-vmod CEILs are structural or
   pitch-family artefacts. Readout `r51k_ceil_readout.py` is
   smoke-tested.
2. **R54 lead banked: single-line AND pitch_mod > 0.10** (≡ pitch
   30.592, 1.15× default pitch) — 23/35 TP, 0 FP on C+D+E; would
   fix 10 B first lines with 0 new decision-data errors. Ships
   only if a causal mechanism is found for the 1.15× ceil, or if a
   future round shows the 12 misses are a separate (also clean)
   family — a fitted pitch threshold alone must not ship.
3. **blk191/blk192 minimal pair** (p78) — the sharpest single
   obstacle to any threshold CEIL branch; any future CEIL proposal
   must state what it does with this pair.
4. Standing open items unchanged: number-cell pitch (Word EXACTLY
   18.00 pt vs WC 15.48); probe34c/n/d and probe34e Word runs
   (separate coordinator); probe34n verdict needs majority ≥7/12;
   LTR FULL RULE banked (259/313, 82.7% Tm-exact, not 0-error);
   v3.1b banked; the 2026-12-04 Command Center log-confirmation
   still outstanding (held per the no-report-between-rounds order).
5. **Durable corrections recorded this round:** (i) Round 53 §2.6's
   "WC-vs-Word space-before placement difference" is WITHDRAWN —
   no placement difference exists; the probe eps artifact is the
   anchor dump's row_top definition (first-line top, includes
   before), and WC inserts no inter-row gap (true-top spans ==
   prev row_h exactly, 100/100). (ii) The thesis spacing is NOT
   uniform (20,20) — TOC tables are (40,40), body tables (20,20);
   the gap term is 0 everywhere because before == after within
   every table. (iii) Instrument lesson: a shadowed loop variable
   in a docx extractor silently collapsed ~176 paragraphs into one
   dict key — always verify extractor key counts against the
   paragraph count before trusting a "feature absent everywhere"
   result.

## Appendix: files

- Report: `fixes-round54.md` (this file). Log entry prepended to
  `FIDELITY-LOG.md`.
- Scratch (not committed): `~/workspace/r54-scratch/` —
  `r54a_joint.py` / `r54a.out` (joint hunt: cohorts, confusion
  matrices (a)–(f), pair search, threshold scans, A-only/B-only) /
  `r54a_joint.json` (612-chunk joint table with all new features);
  `r54b_spacebefore.py` / `r54b.out` (thesis spacing extraction,
  Tm-by-rowseq evidence, dump row_top proof, row-span check,
  probe33 border re-extraction).
- No engine files changed; no tests added (measurement-only round —
  nothing to §29-test; the §29 rule needs a fix to test); no
  scratch files committed (§35 — Round 53 convention: only the
  report + log entry are committed); no push to GitHub (parent
  handles pushes); this round booted nothing and attempted no guest
  work.
- Reference md5s verified unchanged at round end: SM docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb` (282,659 B); SM Word PDF
  `bc2d013b38c5b3504a7010d0cf948103` (100 pp); doc2 docx
  `50d2bb09274900857530c5032d95f87f`; r62 reference render
  `8a88b64936fab55df1294d2c7207666b` (100 pp).
