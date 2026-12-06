# Round 63 — doc2 TOC-table widths (ship: floor removal) + keepNext isolation (documented, not implemented)

Engine r63 → r64. One engine change: the Round 9 centred-fixed share floor in
`table_frame()` is removed — Word does not floor a column at `avail / ncols`.
SM-neutral by construction (gate scan) and by measurement (render md5
byte-identical). Doc2 TOC tables (body[42]/[44]/[46]) now render at Word's grid
widths [411.0, 56.7] instead of the floored [411, 234].

## 1. tbl42 — table-width difference: mechanism found and fixed

### 1a. docx facts

"tbl42" is body-child index 42 (not the 42nd table; doc2 has 20 top-level
tables): the main TOC table ("الموضوع / رقم الصفحة"), 21 rows, 2 columns.
Letter 612×792 pt; margins 1440 twips = 72 pt; content width (avail) 468 pt.
gridCols [411.0, 56.7] pt (8220 + 1134 twips), total 467.7 pt. tblW w=0
type=auto; tblLayout fixed; bidiVisual (RTL table — first column at the
right); jc=center; tblStyle=TableGrid. No tblCellMar, no tblInd. tcW per row
8220/1134 dxa (matches grid). All 21 rows cantSplit. Cell paragraphs:
keepNext, bidi, jc=both (col 0) / center (col 1); no pStyle anywhere.
tbl44 (body[44], فهرس الجداول, 18 rows) and tbl46 (body[46], فهرس الأشكال,
7 rows) are identical in structure (same grid, tblW auto, fixed, bidiVisual,
jc=center).

### 1b. Word vs WC column widths (measured)

Word (PDF pp 9–10): table spans [72, 539.7]; col 0 (topic) [128.7, 539.7] =
411 pt; col 1 (page number) [72, 128.7] = 56.7 pt. Grid preserved exactly,
NO floor. Evidence: col-1 digits centred at 100.5 (cell centre 100.35);
col-0 header 'الموضوع' centred at 334.25 (text-area centre 334.2); topic text
right edge ink 534.5 (text-area right 534.3 = cell right 539.7 − 5.4 margin);
header 'رقم الصفحة' wraps to 3 lines in col 1 (baselines 72.5/99.1/125.8)
because the col-1 text area is only 45.9 pt. tbl42 rows on Word p9: header
(3 lines) + 19 data rows; p10: 1 row (r21 '87' / 'قائمة الملاحق'). Two data
rows are 2 lines in Word: docx row 14 ('المبحث الأول: نبذة تعريفية عن مصرف
الادخار والتنمية الاجتماعية', digit 44) and docx row 16 ('المبحث الثالث: عرض
وتحليل البيانات واختبار فرضيات الدراسة', digit 50). Row pitch 27.1 pt; header
row height ~79.9 pt; table total ~676 pt > 648-pt content area, so the last
row spills to p10.

WC r63 (render p8): header row 1 line ('رقم الصفحة' unwrapped, x0=70.4–130.6,
centred at 100.5); all 20 data rows 1 line each; whole table + heading
'الفهرس' fit on p8 (last row baseline y=690.1–690.3). Col-1 digits centred at
100.5 (same as Word); col-0 header 'الموضوع' centred at 423.0; topic text
right edge ink 615.9/616.5. Anchor dump confirms: tbl42 col-0 right=400.2
(= 411 − 2×5.4), col-1 right=223.2 (= 234 − 2×5.4); col-0 x=222.9, col-1
x=−11.1. WC's columns are [411, 234], total 645.

### 1c. Engine site and mechanism

`crates/layout/src/table.rs`, `table_frame()`: the "centred fixed-layout table
with no explicit width floors every column at an equal share of the available
width" block. For tbl42: share = 468/2 = 234; grid [411, 56.7] → [411, 234];
total 645; centred x = (468−645)/2 = −88.5 (content coords); RTL mirroring
puts col 0 at page [217.5, 628.5] and col 1 at [−16.5, 217.5]. This predicts
col-1 text centre 100.5 and col-0 text centre 423.0 — both match the render
exactly.

Origin: Round 9, commit 1908a16 ("centred fixed auto-width tables floor
columns at an equal share"), measured on the SM thesis via vertical-border
detection (e.g. grid [141.75, 85.05, 113.4] renders [156, 156, 156]).

**Refutation (gate scan `r63f_gate_scan.py`):** on the SM thesis the floor is
REDUNDANT — all 13 SM tables in the gate have uniform tcW equal to exactly
avail/ncols (156/117/52/93.6/58.5), so the fixed max-cell-width step (Round
11, commit fba50dc, "sizes each column by the widest cell in it") already
produces the measured renders. Verified case by case: fixedStep == floored on
every SM table. The ONLY tables in the whole corpus (SM + doc2 + POM) where
the floor changes anything are doc2 body[42], [44], [46] — and Word renders
those at the grid [411, 56.7], not floored. POM has no tables in the gate. So
the Round 9 rule is a misattribution: its SM evidence is fully explained by
the cells' tcW via the Round 11 widest-cell rule; doc2 proves Word does not
floor.

### 1d. Fix (shipped as r64)

Removed the floor block in `table_frame()` (comment rewritten to record why).
Predicted SM-neutral (floor changes nothing on SM) — verified by render md5
below. Predicted doc2 effect: tbl42/44/46 columns become [411, 56.7]; header
'رقم الصفحة' wraps (60.22 pt advance in a 45.9-pt text area); table grows
~53 pt (header 3 lines vs 1).

§29 test: `fixed_auto_width_table_floors_columns_at_an_equal_share`
(`crates/layout/src/tests.rs:15205`) rewritten as
`fixed_auto_width_table_keeps_its_grid_columns` — it asserts the
Word-measured behaviour (centred fixed auto-width table keeps its grid
[100, 100, 200]; plus a tbl42-shaped case [411, 56.7] stays). The old test
asserted behaviour Word refutes on the exact same input shape (doc2 tbl42);
per AGENTS.md §31 this is a correction to Word-measured behaviour, not a
weakening to make a check pass: the new test is strictly stronger (it adds
the tbl42-shaped case) and the old assertion is contradicted by measurement.
Verification: the new test FAILS with the floor present ("first narrow column
keeps 100 pt, got 156") and PASSES with it removed. Other tests touching
156 — `turned_cell_text_*` (Table::new(1,3,468), grid already [156,156,156],
`fixed` defaults false so the floor never fires) and
`table_with_its_own_width_is_not_squeezed_to_the_margins` (#1721, squeeze
branch for non-fixed tables, not the floor) — unaffected, confirmed by the
full suite below.

Checks: `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout
--all-targets -- -D warnings` clean; `cargo test -p wordcraft-doc` 358
passed, 0 failed; `cargo test -p wordcraft-layout` 934 passed, 3 failed —
the same 3 pre-existing failures (missing craft-i18n language data:
`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`).

### 1e. The wrap difference that the floor fix does NOT address (banked lead)

Even at the grid widths, WC would wrap fewer lines than Word in tbl42:

- Word wraps docx rows 14 and 16 to 2 lines; WC measures them at harfbuzz
  advances 339.14 / 319.34 < 400.2 and keeps them on 1 line. Harfbuzz (real
  SA, 16 pt) vs Word ink: Word ink / harfbuzz = 1.32–1.48 on multi-word
  tbl42 rows (r4: 345.8 vs 245.31 = 1.41; r12: 373.6 vs 257.1 = 1.45; bold
  r3: 232.4 vs 172.0 = 1.35; r8: 165.6 vs 118.6 = 1.40). Short 0-space
  words: 1.14–1.26. Per-space model fits all 8 measured lines within bearing
  noise: Word renders each inter-word space ~25 pt wide (natural 5.08 +
  ~20 stretch), on EVERY line including last lines. With ~25-pt spaces, r14
  measures ~499 > 400.2 and r16 ~459 > 400.2 — both wrap, as Word does.
- Scope: the widening is specific to jc=both (justified) cells. tbl42/44/46
  col-0 cells are jc=both (20 paras each); freq/Likert cells are all
  jc=center (tbl275: 15/15 center; tbl315: 37 center / 5 none) and show NO
  widening — freq header 'النسبة المئوية' ink is IDENTICAL in Word and WC
  (72.6 pt on both). SM TOC cells are center/right; SM body paragraphs are
  jc=both but WC matches SM at 0.9822, so the widening does not occur there
  either (or SM body lines fill to width, making to-fill and fixed-stretch
  indistinguishable — unresolved). Spaces are plain U+0020 everywhere;
  no w:spacing / w:scale in runs (rPr has only rFonts, b, sz=32); 0 kashida
  U+0640 characters on the lines. The mechanism (Word's Arabic justification
  measurement in jc=both table cells) is NOT identified — no clean
  single-site fix exists in this round. Do NOT implement a space-widening
  hack: it would be a fitted constant (~20 pt/space) with SM-wide risk.
- Consequence for the spill: the floor fix adds ~53 pt (header 3 lines);
  the wrap differences add ~81 pt more (header 3rd line vs WC's 2-line wrap
  +27, two 2-line rows +54). WC's table after the floor fix is ~595 pt +
  heading ~36 = ~631 < 648, so it still fits on p8 — the tbl42 spill page
  does NOT materialise from the floor fix alone. The spill needs the wrap
  mechanism (next round's lead, likely a Word probe).
- Also unresolved: Word's header 'رقم الصفحة' wraps to 3 lines ('رقم' /
  'الصف' / 'حة'), i.e. Word's bold 'الصفحة' exceeds the 45.9-pt text area
  while harfbuzz bold measures ~30 pt — the same ~1.5× bold factor as the
  space widening; WC would wrap it to 2 lines.

## 2. keepNext heading isolation: measured, NOT implemented

### 2a. Enumeration — the 6 isolating headings

91 keepNext paragraphs in doc2, ALL with pStyle=None (direct formatting
only, no Heading styles). No keepLines, no pageBreakBefore on any of them.
The 6 isolating headings:

- Front matter: body[41] 'الفهرس' (keepNext, jc=center, spacing after
  360/line 360 = 18 pt) → tbl42; body[43] 'فهرس الجداول' (same props) →
  tbl44; body[45] 'فهرس الأشكال' (same props) → tbl46 — NOTE: 'فهرس
  الأشكال' is NOT isolated (heading + tbl46 together on Word p14 and WC
  p11); the isolation count is 2 front-matter pages (pp 8, 11), not 3.
- Body Likert titles: body[314] 'جدول (9): المتوسطات الحسابية…' → tbl315;
  body[317] 'جدول (10)…' → tbl318; body[320] 'جدول (11)…' → tbl321;
  body[323] 'جدول (12)…' → tbl324. All keepNext, spacing before 200/after
  100/line 360, jc=center, pStyle=None.
- body[311] 'جدول (8)…' → tbl312 (6 rows) is also keepNext but NOT
  title-only in Word (its table fits after it). All freq-table titles
  (body[274], [279], [284], [289], [294], [299], [306], [329], [333],
  [337], [341], [344]) are keepNext too. The discriminating factor is
  table height (Likert tables ~700 pt vs freq ~330 pt).
- All doc2 tables have all rows cantSplit (tbl42: 21/21; tbl44: 18/18;
  tbl46: 7/7; Likert: 7/7).

### 2b. Positions (Word vs WC r63)

- Word: 'الفهرس' on p8 at y=72.0 (top of page), alone; 'فهرس الجداول' on
  p11 at y=72.0, alone. WC r63: 'الفهرس' on p8 y=72.0 (same position),
  'فهرس الجداول' on p9 y=72.0. The heading position matches — the
  difference is Word moves the TABLE to the next page while WC starts it
  right after the heading.
- Word pp 83/86/89/92: Likert titles at y0=72.0 (2 lines: 72.0/112.0),
  alone on the page (only the page number '65'/'68'/'71'/'74' below). WC
  r63: titles at y0=72.0 with the table starting immediately (header row
  at y0=160.4).
- Word tbl44: p12 header (3 lines) + 13 data rows (several 2-line, two
  3-line: gaps 80.1 pt), p13 4 more rows (all 2-line); total ~830 pt.
  Word tbl46: p14, heading at y=72.0, header 3 lines at 130.5/157.0/183.6,
  6 data rows (4×27.1 + 2×54.2); total ~297 pt. Each Likert table spans
  exactly 2 Word pages (p84–85, p87–88, p90–91, p93–94), title alone on
  the preceding page.

### 2c. Engine site — what WC does today

`crates/layout/src/flow.rs`: `keep_together()` (~line 605) — a keepNext
paragraph computes `need` = own height + gap + `next_first_line(...)`; if
`pb.y + need > pb.bottom + 0.01` and need fits in a fresh column, the
paragraph moves to the next page. For a following table,
`next_first_line()` (~line 1440) returns `table_start_need(ctx, t, block+1,
width)`. `table_flow.rs:82` `table_start_need`: if ALL rows are cantSplit
AND the whole table fits on one page (total ≤ body_h = 648), it returns the
WHOLE table height — the kept paragraph goes over with the whole table; if
the table does NOT fit on one page, it falls through to header + first-row
start room (bisection on `row_can_start`). `keep_again()` (~line 666)
re-checks kept paragraphs moved to a column top.

WC's behaviour is consistent with this: for tbl42 (WC total 569 ≤ 648) the
need is heading + gap + 569 ≈ 623, which fits from the top of p8, so the
heading stays and the table starts below it. For the Likert titles, the
table total (~700) exceeds body_h, so `table_start_need` returns only
header + first-row room (~100); need ≈ 163 fits from the top of the page,
so the title stays and the table starts below it.

### 2d. What Word does — the rule that fits all cases

Word leaves the heading where it is and starts the TABLE on a fresh page
when heading + entire table do not fit on one page; it keeps them together
when they do fit:

| case | heading + table | fits one page? | Word |
|---|---|---|---|
| tbl42 | 36 + 676 = 712 | no | table fresh (p9) |
| tbl44 | 36 + 830 = 866 | no | table fresh (p12) |
| tbl46 | 36 + 297 = 333 | yes | together (p14) |
| Likert ×4 | ~53 + ~700 = ~750 | no | table fresh (next page) |
| freq tables | ~380 | yes | together |
| tbl312 (جدول 8) | ~250 | yes | together |

Equivalent formulations that agree on all 6 cases but differ on unobserved
cases: (i) "heading + table fit on one page, else table starts fresh";
(ii) "table total > body_h ⇒ table starts fresh"; (iii) "table doesn't fit
in the remaining space after the heading ⇒ table starts fresh". They are
NOT distinguished by this document (in all 6 cases the heading is at the
top of a fresh page, so remaining ≈ one page). The mid-page case (heading
mid-page, huge table — would Word leave the heading orphaned at the bottom,
or pull it forward?) is unobserved and the three rules answer it
differently.

**Not implemented this round.** The mechanism is not a clean single-site
fix: the decision belongs in table placement (`table_flow.rs` `place()`),
not in `keep_together` (which moves the paragraph, while Word moves the
table); the exact Word rule is underdetermined (three formulations above);
and it carries SM-wide risk — SM's TOC table (body[25], 41 rows, ~860 pt)
exceeds a page, so any rule keyed on "table > body_h" must first be checked
against SM's keepNext paragraphs before its tables. Implementing the wrong
variant could regress SM pagination. Next round: check SM keepNext-before-
table cases, then implement the "heading + table fit on one page, else
table starts fresh" rule as a separate commit (r65) with its own §29 test,
build, SM-neutrality check and SSIM measurement.

### 2e. Open anomaly — 'فهرس الأشكال' moves to a fresh page in Word

Word p13 ends with tbl44's last row (~321); ~399 pt of room remain, and
heading + tbl46 ≈ 342–351 pt fits — yet Word puts 'فهرس الأشكال' + tbl46
on p14 (heading at top, y=72.0). WC also moves them (to p11) but for a
different reason (tbl44 ends at ~620 on WC p10, remaining ~100 < need).
Possible causes (unverified): Word's keepNext need includes the table plus
the following empty paragraph body[47] and the next heading 'المقدمة'
through the cell-keepNext chain (tbl46's last-row cell paras have
keepNext); or Word's need is ~60 pt larger than estimated. This does NOT
affect the page-count accounting (heading + table are together in both
engines; the offset is cascade from the earlier isolations + spill).

## 3. Measurements (r63 → r64)

Release build: `pgrep` confirmed VM down immediately before; `cargo build
--release -p wordcraft-cli` finished in 14m 19s; new binary md5
`917704ff2548ecc529728487ed75d787` (r63 binary
`468a3e12d09fb89103786b0a0b0cab27`).

**SM-neutrality: PASS.** SM render `sm-r64.pdf`: 100 pp, md5
`8a88b64936fab55df1294d2c7207666b` — BYTE-IDENTICAL to the r63 render.

**SSIM before → after (r63 → r64): 150 dpi mean 0.9822 → 0.9822 (delta
0.0), min 0.9632 → 0.9632; 300 dpi mean 0.9829 → 0.9829 (delta 0.0), min
0.9659 → 0.9659. Every page delta exactly 0.0. Pages regressing >0.002: 0.
Pages improving >0.002: 0. Ship decision: SHIP — engine is now r64.**

**Doc2 re-measurement (r63 → r64):** pages (Word 107) 100 → 100; render
md5 `3293bbe233896d839881cdd2e1bf7710`; SA + Bold embedded, no Noto.
- tbl42: columns now [411, 56.7] — col-1 digits centred at 100.5, col-0
  topic ink right edge 534.4 (= 539.7 − 5.4), matching Word exactly.
  Header 'رقم الصفحة' now wraps to 2 lines (Word: 3). Data rows all 1 line
  (Word: rows 14/16 are 2 lines — the jc=both wrap mechanism is
  outstanding, §1e). The table now spans 2 pages like Word: header row on
  p8, all 20 data rows on p9 with the header repeated — vs Word pp 9–10
  (header + 19 rows on p9, 1 row on p10). The split point differs (WC
  splits after 0 data rows, Word after 19): WC's table is ~595 pt tall
  starting at ~124, so it misses fitting on p8 by a hair, and the
  all-cantSplit remainder moves whole to p9. 'فهرس الجداول' is now at the
  bottom of p9 (y=667.2), its table starting on p10.
- tbl44: now entirely on p10 (was p9–10); header wraps to 2 lines.
- tbl46: p11, unchanged. 'فهرس الأشكال' p11 top, unchanged.
- Likert titles: same pages as r63 (p80, p82, p84, p85) — the 4
  title-only pages did NOT materialise; the keepNext gap remains (§2).
- The front matter still ends on p11 and the body pagination is unchanged,
  so the total stays 100 pp: the tbl42 spill materialised as a 2-page
  table but did not add a page to the document (Word's +1 spill page
  needs the wrap mechanism too: Word's table is 676 pt, WC's 595 pt).

## 4. Root causes per SM page (unchanged)

p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font residual
(Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no layout fix). p87
(0.9735) / p88 (0.9740) / p89 (0.9756) — the 6 dropped line-2s;
conjunction stays banked. p12 (0.9723) — dec=+1 CEILs; blk35 unreachable.
p78 (0.9848) — blk191 inseparable R1 FP. p95 (0.9809) — blk272 lost true
DROP. (Render byte-identical, so these are unchanged by construction;
confirmed by the SSIM deltas below.)

## 5. What remains / next step

- doc2: WC 100 pp (Word 107) — the −7 is unchanged in count: heading
  isolation +2, tbl42 spill +1, 4 title-only Likert pages +4. The floor
  fix corrected the column widths and made tbl42 a 2-page table like
  Word's, but the spill page itself needs the jc=both space-widening
  mechanism (Word's table is 676 pt vs WC's 595 pt), and the isolation
  needs the keepNext table-fresh rule.
- Next round: (a) Word probe for the jc=both space-widening (or a
  justification-measurement investigation) — the tbl42 spill depends on
  it; (b) SM keepNext-before-table check, then implement the keepNext
  table-fresh rule as r65.
- Banked, unchanged: R59 refined LTR candidate (684/869 = 78.7%),
  line-2-drop conjunction, [0.037,0.038] carve-out, R54 30.592 lead, R59
  V2b.

## Scratch

`~/workspace/r63-scratch/` (NOT committed, per §35): r63a–r63x measurement
scripts and outputs, `r63y_measure.py` (SM-neutrality + SSIM + doc2
re-measurement), `sm-r64.pdf`, `doc2-r64.pdf`, `ssim150-r64.json`,
`ssim300-r64.json`.
