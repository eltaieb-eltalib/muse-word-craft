# Round 64 — jc=both space-widening probe (designed, not run) + keepNext table-fresh rule (shipped as r65)

Engine r64 → r65. One engine change: a table following a keepNext paragraph
starts on a fresh page when its start need does not fit in the room left on
the page, leaving the heading where it is (`table_flow.rs` `place()`).
SM-neutral by measurement (render md5 byte-identical). On doc2 it materialises
exactly one of the six isolation pages (tbl42); the other five need a
refinement this round refutes in its ungated form and banks in its gated form
(§2e).

## 1. (a) Word probe for the jc=both space-widening — DESIGN ONLY, not run in Word

### 1a. Design

Builder: `~/workspace/r64-scratch/r64a_probe.py` → `probe64both.docx`
(md5 `d55863dc58b19a0d32e8343d559d6ed1`, 43 pages, one case per page, Latin
label paragraph above each case). Letter 612×792, margins 72 pt (avail 468),
Simplified Arabic 16 (sz=32, szCs=32, rFonts cs=Simplified Arabic,
ascii/hAnsi=Calibri) — exactly tbl42's runs. Cell paras: keepNext, bidi,
spacing before/after 40 twips, line 360 auto (tbl42's (40,40) spacing).
Tables: tblLayout fixed, tblW auto, bidiVisual, jc=center (tbl42's structure).

- **Cell cases (30):** jc ∈ {both, center, left} × n_spaces ∈ {0,1,2,3,5} ×
  cell width ∈ {400, 150} pt. Strings are fixed word prefixes so the space
  count is exact and words repeat across cases:
  `المبحث`, `المبحث الأول`, `المبحث الأول نبذة`, `… تعريفية`, `… عن مصرف`
  (0–5 spaces).
- **Anchor cases (2):** the verbatim tbl42 row-14 and row-16 col-0 texts,
  jc=both, width 400 — direct replication of the motivating observation.
- **Structure variants (2):** 2 spaces, jc=both, width 400 — structA =
  tbl42-like (fixed + bidiVisual + keepNext), structB = autofit + no
  bidiVisual + no keepNext.
- **Body cases (9):** jc ∈ {both, center, left} × n_spaces ∈ {1,3,5}, full
  width 468 pt, single-line short paragraphs — does the widening happen in
  body paragraphs too, or only table cells? (A short justified body line is
  a last line, which Word normally does NOT stretch.)

### 1b. WC predictions (recorded)

Rendered with the r64 binary: `probe64both-wc.pdf`
(md5 `a2dbf739ca36b33a2af9f069a0e0ef35`, 43 pp, SA embedded).
Extractor `r64d_wc_predict.py` → `probe64both-wc-predictions.json`: all 43
cases are 1 line in WC; inks 36.72 (0sp) / 66.24 (1sp) / 87.58 (2sp) /
124.55 (3sp) / 186.2 (5sp); anchors 326.63 (r14) / 308.29 (r16).

**Measured WC behaviour (not a design choice), recorded in the predictions
file:** every probe table renders 468.4 pt wide in WC (border drawings x
71.8–540.2 on all pages), whatever its gridCol (150/400) — a 1-column
tblW-auto table stretches to the available width in WC. Word is expected to
render the grid widths (400/150, centred); the readout therefore compares
per-line INK (width-independent for an unstretched line) and flags wrap
differences separately, never attributing a Word wrap on a w150 page to the
widening alone. (Whether WC should respect the grid here is a separate
question; it does not affect the stretch measurement.)

### 1c. Readout and decision matrix (both written BEFORE any Word run)

- Readout: `r64b_readout.py [probe64both-word.pdf]` — same extraction as the
  WC predictions (per-line ink width from fitz span bboxes, Arabic spans
  grouped by origin/baseline y); per case it reports line counts (Word vs
  WC), per-line ink deltas, per-space stretch (max delta / n_spaces on
  single-line cases), and a class per case: WIDENED (max delta ≥ 10 pt),
  NONE (all |deltas| < 2 pt), MIXED, WRAP-DIFF. Verified to fail cleanly
  with no Word PDF present (exit 2, "No Word run has been done yet").
- Decision matrix: `r64c_matrix.json` — 10 outcomes (M1–M8 incl. M3b, M6b),
  written before the run, verdicts as lookups:
  - M1 widening in jc=both cells only (~15–25 pt/space, all lines incl.
    last) → confirmed as a cell-justification measurement; next step is the
    engine site, NOT a fitted constant.
  - M2 widening in jc=both body paras too → general jc=both measurement;
    re-examine the SM-body match (SM body lines fill to width, so a to-fill
    stretch there is indistinguishable from normal justification).
  - M3 constant pt/space across 1/2/3/5 → per-space stretch; M3b constant
    per line or ink-scaled → NOT per-space (R63's per-space model refuted;
    re-fit with the 0-space baseline).
  - M4 NONE everywhere → tbl42 effect is NOT generic jc=both; next probe
    varies structure / strings / width.
  - M5 widening on non-last lines only → normal justification; R63's
    last-line reading was wrong, tbl42 wrap needs another mechanism.
  - M6 WRAP-DIFF + widened ink → spill mechanism confirmed in kind;
    M6b WRAP-DIFF + NO widened ink → Word MEASURES wider than it DRAWS
    (break-time measurement, not the justification renderer).
  - M7 structB ≠ structA → structure-gated; M8 0-space delta > 2 pt →
    glyph-advance confound, subtract before dividing by n_spaces.
- **Not run in Word here.** The Word run needs a separate coordinator with
  the user's fresh plain-words confirmation.

## 2. (b) keepNext table-fresh rule — SM check, implementation, r65

### 2a. SM keepNext-before-table check (static, before any implementation)

Script `r64e_sm_keepnext.py` (docx enumeration + r62 anchor dump for row
geometry — its render is byte-identical to r64 — + `r64e_pairs.json`):
**16 keepNext paragraphs immediately followed by a table in SM** (body[24]
'فهرس المحتويات' → tbl25; body[26] 'فهرس الجداول' → tbl27; body[28] 'فهرس
الأشكال' → tbl29; body[203]/[208]/[213]/[218]/[223]/[230]/[233]/[236]/[239]/
[242]/[249]/[254]/[263] table titles → tbl204/209/214/219/224/231/234/237/
240/243/250/255/264). All pStyle=None, jc=center, all rows cantSplit, all
with a header row. Evaluated under both formulations:

- **(A) table_start_need vs remaining room: fires NOWHERE (0/16).**
  Closest call: tbl255, need 211.73 vs remaining 218.92 (fits by 7.18 pt);
  tbl214 need 94.38 vs remaining 193.36. This is expected, not a surprise:
  `keep_together` measures the same need from the heading's position, so in
  the ordinary case the need already fits by the time `place()` runs.
- **(B) whole-table total vs remaining room: fires on exactly ONE pair,
  body[24] → tbl25** (41-row TOC table, total 1065.74 pt vs remaining
  612.53). All other 15 pairs fit (tbl27 357.08, tbl29 178.79, body tables
  94–382 pt, all < remaining).

Word-side cross-check (`r64f_word_side.py`, Word PDF line dump): on Word p7
the heading 'فهرس المحتويات' sits at y=71.8 with the table header
('رقم الصفحه الموضوع') at y=107.4 and data rows below — **Word keeps the
heading and tbl25 TOGETHER**. So formulation (B), ungated, is not just
SM-risky: it is **refuted by Word on SM** — Word does NOT move an over-page
table to a fresh page when its keepNext heading is at the top of the page.
The task's stop condition therefore fires for (B): it was NOT implemented
in that form.

### 2b. The discriminator hunt — H-cell (banked, not implemented)

Script `r64g_discriminator.py` (docx facts for the doc2 isolated/together
tables + the SM tables): header rows (all 1) and cantSplit (all rows) do
NOT separate anything. **Cell-paragraph keepNext does: it separates all 19
observed pairs.** doc2 isolated tables carry keepNext on nearly every cell
para (tbl42 40/42, tbl44 34/36, Likert 36/42); SM tbl25/27/29 carry keepNext
on ZERO cell paras (0/82, 0/28, 0/14); every together-table that HAS a cell
keepNext chain also FITS after its heading (doc2 tbl46 12/14, tbl312 10/12,
freq tables; SM body tables 9–45 per table, totals < remaining). Coherent
mechanism: the keepNext chain runs heading → table rows → …; when the whole
chain cannot fit on one page Word breaks it BEFORE the table (heading
alone) rather than mid-table (rows are cantSplit and keep-bound); with no
cell keepNext the chain is just heading + first row, which fits, so the
table starts below the heading and splits. Caveat: the "no chain →
together" side rests on a single over-page case (SM tbl25); the H-cell
refinement — whole-table comparison gated on the table's cell paragraphs
carrying keepNext — is **banked for the next round**, not implemented here.

### 2c. Implementation — formulation (A) as specified, in `place()`

Site: `crates/layout/src/table_flow.rs`, `place_table()`, after the
floating-table early return and `below_floats`, before the header-row rule.
When the immediately preceding body block is a paragraph whose resolved
`keep_next` is true, and the table is not floating, not in the web view, and
not already at the top of the page, compute `table_start_need` (whole table
when all rows cantSplit and total ≤ body_h, else header + first-row room)
and compare it with the room left (`pb.bottom − pb.y`); if the need exceeds
the room by more than 0.01 pt, `pb.advance(block, body_top)` — the table
starts on a fresh page, the heading stays. `keep_together` is untouched:
it moves the paragraph, while Word moves the table. The rule fires only in
the residual case `keep_together` cannot cover: heading + need exceeds one
page (`need > pb.next_room`), so the heading cannot move with the table
either. (That is why it is a near-no-op in the ordinary case — §2a — and
why its two doc2 fires below are both residual cases.)

§29 test: `keep_next_table_starts_fresh_when_its_need_does_not_fit`
(`crates/layout/src/tests.rs`, next to the other keepNext tests). Twenty-one
can't-split rows of at least 30 pt (~641 pt total, each row measuring
~30.5 pt with its cell margins — the 32-pt first attempt measured 32.992
pt/row, totalling 660 > 648, so `table_start_need` fell through to
header+first-row room and the test found no filler count; the 30-pt rows
land at 610.5 for 20 rows, which `keep_together` moves, so 21 rows are
needed for heading + table to exceed one page) under a 2-line keepNext
heading; a filler-count search finds the configuration where the control
(no keepNext) starts the table below the heading on page 1 and the kept
version starts it on page 2 with the heading staying on page 1. Verified
FAILS with the rule stubbed (`if false && …`, restored afterwards —
restoration verified by identical diff stat, no stash used) and PASSES with
it. Checks: `cargo fmt --all --check` clean; `cargo clippy -p
wordcraft-layout --all-targets -- -D warnings` clean; `cargo test -p
wordcraft-doc` 358 passed, 0 failed; `cargo test -p wordcraft-layout` 935
passed, 3 failed — the same 3 pre-existing failures (missing craft-i18n
language data: `auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`).

### 2d. Fire count (debug build, temporary env-gated print, reverted)

Debug build (`cargo build -p wordcraft-cli`, 2m 02s) with a temporary
`WORDCRAFT_KEEPNEXT_DEBUG` print in `place()` (Round 62 dump pattern:
added, measured, fully reverted before the release build — the final diff
contains only the rule + comment):

- **SM: 0 fires in 32 evaluations** (16 pairs × 2 layout passes). Exact
  engine needs match the static estimates (tbl25 need 51.43 vs remaining
  615.03; tbl255 need 211.73 vs remaining 218.92; tbl214 need 94.38 vs
  remaining 193.36). Debug SM render: 100 pp, md5 `8a88b649…` —
  byte-identical to r64 (debug == release renders, as in Round 62).
- **doc2: 2 distinct fires** (×2 passes): tbl42 need 595.219 vs remaining
  590.098 (fires by 5.12 pt — heading + gap measures 57.9 pt, so heading +
  need = 653.1 > next_room 648, and `keep_together` cannot move the
  heading); tbl44 need 646.219 vs remaining −5.121 (the heading 'فهرس
  الجداول' sits at the bottom of p9, the table would start below the page
  bottom). Likert tables do NOT fire (need is header+first-row only:
  tbl315 217.44 vs remaining 563.20, tbl318 186.94 vs 376.44, tbl321 186.94
  vs 563.20, tbl324 186.94 vs 237.68) — formulation (A) cannot isolate them.
  Debug doc2 render: 100 pp, md5 `beecf22392239cc099b6010c7b10baff`.

### 2e. Release build and measurement

**Host incidents:** (1) a runtime restart mid-round killed the first
release build with no confirmed result (binary on disk still the r64 one,
md5 `917704ff…`); the build was re-run from the intact working tree.
(2) A VM replacement during the 14-minute rebuild wiped /usr/share/fonts
(all four families 0) and PyMuPDF — the first release render was
contaminated (109 pp, Noto/Liberation substitution) and was DISCARDED, not
measured (Round 62 pattern). Fonts reinstalled from `~/workspace/fonts/`
(md5s verified) + `fc-cache` (SA 2, Carlito 4, TNR 4, Arial 4); PyMuPDF and
scikit-image 0.26.0 reinstalled.

Release build: `pgrep` confirmed the VM down immediately before; `cargo
build --release -p wordcraft-cli` finished in 14m 05s; new binary md5
`f974017b04d98bd43fea971afa6726e9` (r64 binary `917704ff…`).

**SM-neutrality: PASS.** SM render `sm-r65.pdf`: 100 pp, md5
`8a88b64936fab55df1294d2c7207666b` — BYTE-IDENTICAL to the r64 render.

**SSIM before → after (r64 → r65): 150 dpi mean 0.9822 → 0.9822 (delta
0.0), min 0.9632 → 0.9632; 300 dpi mean 0.9829 → 0.9829 (delta 0.0), min
0.9659 → 0.9659. Every page delta exactly 0.0. Pages regressing >0.002: 0.
Pages improving >0.002: 0. Ship decision: SHIP — engine is now r65.**

**Doc2 re-measurement (r64 → r65):** pages (Word 107) 100 → 100; render
md5 `beecf22392239cc099b6010c7b10baff` — identical to the debug build's
render; SA + Bold embedded, no Noto. Pagination (`r64h_doc2_pagination.py`
+ md5 identity with the debug render):
- **tbl42 isolation MATERIALISED (1 of 6):** 'الفهرس' is now ALONE on p8
  (y=72.0, no further content on the page) and tbl42 starts on p9 — exactly
  Word's p8. The table still fits whole on p9 (595 pt from y=72.3), vs
  Word's p9–p10 split (Word's table is 676 pt; the spill needs the wrap
  mechanism too).
- tbl44: the fire was a no-op in effect — 'فهرس الجداول' is still at the
  bottom of p9 (y=667.2) and tbl44 still starts on p10 (it already did via
  the row loop). Front matter still ends on p11; body pagination unchanged
  (pp 12–14 identical to r64).
- **The 4 Likert title-only pages did NOT materialise** (titles still on
  the same pages as their tables, as in r63/r64) — formulation (A) cannot
  produce them; they need the H-cell refinement (§2b).
- Account: WC 100 vs Word 107 = −7, unchanged in count: isolation +1
  materialised (tbl42), tbl42 spill +1, tbl44 second page +1, 4 Likert
  title-only pages +4 — of which 1 is now closed and 6 remain open in
  effect (the tbl42 spill and tbl44 second page are wrap/pagination
  consequences, not isolation).

## 3. Root causes per SM page (unchanged)

p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font residual
(Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no layout fix). p87
(0.9735) / p88 (0.9740) / p89 (0.9756) — the 6 dropped line-2s;
conjunction stays banked. p12 (0.9723) — dec=+1 CEILs; blk35 unreachable.
p78 (0.9848) — blk191 inseparable R1 FP. p95 (0.9809) — blk272 lost true
DROP. (Render byte-identical, so these are unchanged by construction;
confirmed by the SSIM deltas below.)

## 4. What remains / next step

- doc2: WC 100 pp (Word 107) — the −7 is unchanged in count, but its
  composition changed: 1 isolation page (tbl42) is now closed. Remaining:
  tbl42 spill +1 (needs the jc=both wrap mechanism — the probe in §1
  awaits its Word run), tbl44 second page +1, 4 Likert title-only pages +4
  (need the H-cell refinement: whole-table comparison gated on the table's
  cell paragraphs carrying keepNext — next round: implement it as r66 with
  its own §29 test, SM-neutrality check and SSIM measurement; it must NOT
  fire on SM tbl25/27/29, which have zero cell keepNext).
- Next round: (a) run the jc=both probe in Word (separate coordinator +
  user's fresh confirmation) and read it with `r64b_readout.py` against
  `r64c_matrix.json`; (b) implement the H-cell-gated whole-table rule.
- Banked, unchanged: R59 refined LTR candidate (684/869 = 78.7%),
  line-2-drop conjunction, [0.037,0.038] carve-out, R54 30.592 lead, R59
  V2b, and now the H-cell discriminator (fits all 19 observed keepNext
  pairs) and the ungated whole-table rule (refuted by SM tbl25).

## Scratch

`~/workspace/r64-scratch/` (NOT committed, per §35): probe builder
`r64a_probe.py`, probe `probe64both.docx` (md5 d55863dc…), WC render
`probe64both-wc.pdf` (md5 a2dbf739…), predictions
`probe64both-wc-predictions.json`, readout `r64b_readout.py`, decision
matrix `r64c_matrix.json`, SM-check scripts `r64e_sm_keepnext.py`
(+ `r64e_pairs.json`), `r64f_word_side.py`, `r64g_discriminator.py`,
doc2 pagination `r64h_doc2_pagination.py`, measure script
`r64y_measure.py`, renders `sm-r65.pdf`, `doc2-r65.pdf`,
`sm-r65debug.pdf`, `doc2-r65debug.pdf`, `ssim150-r65.json`,
`ssim300-r65.json`, debug logs `sm-debug.log`, `doc2-debug.log`.
