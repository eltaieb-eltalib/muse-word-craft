# Round 65 — jc=both probe still awaiting its Word run + H-cell-gated whole-table keepNext rule (shipped as r66)

Engine r65 → r66. One engine change: a table whose cell paragraphs carry
keepNext in a chain through every row but the last starts on a fresh page
when the WHOLE table does not fit in the room left — even when the table
exceeds one page — leaving the heading where it is (`table_flow.rs`
`place()`). SM-neutral by measurement (render md5 byte-identical). On doc2
it fires on all 4 Likert tables and adds 3 pages (100 → 103, Word 107);
1 of the 4 Likert titles is now alone on its page, the other 3 share their
page with the previous table's tail — the title-alone mechanism itself is
now measured (§6) and banked for Round 66.

## 1. (a) jc=both probe readout — SKIPPED: no Word run has been done

No `probe64both-word.pdf` exists anywhere in the workspace (searched
`~/workspace` for `*probe64both*` and `*probe*word*.pdf` — only
`probe64both-wc.pdf` in `~/workspace/r64-scratch/`). The readout script
confirms it cleanly:

```
$ python3 r64b_readout.py
Word PDF not found: /home/hatch/workspace/r64-scratch/probe64both-word.pdf
No Word run has been done yet — the probe needs a separate coordinator with
the user's fresh plain-words confirmation.
exit=2
```

So part (a) is skipped, exactly as the task specifies: the probe is still
awaiting its Word run. No matrix verdict (M1–M8) can be read, no per-space
stretch measured. The probe artefacts are unchanged from Round 64
(`probe64both.docx` md5 `d55863dc…`, predictions
`probe64both-wc-predictions.json`, readout `r64b_readout.py`, matrix
`r64c_matrix.json`).

## 2. (b)(i) H-cell discriminator — verified on all three documents, with a correction to the Round 64 framing

Script `~/workspace/r65-scratch/r65a_discriminator.py` (→ `r65a_pairs.json`,
`r65a.out`): every keepNext paragraph immediately followed by a table, on
SM (16 pairs), doc2 (20 pairs) and POM (0 pairs), with per-table cell
keepNext counts and per-row patterns.

### 2a. The counts

| table | Word verdict | cell keepNext | fraction | row pattern |
|---|---|---|---|---|
| SM tbl25 | together | 0/82 | 0.000 | all `0/2` |
| SM tbl27 | together | 0/28 | 0.000 | all `0/2` |
| SM tbl29 | together | 0/14 | 0.000 | all `0/2` |
| SM tbl204/209/214 | together | 9/12 | 0.750 | `3/3 ×3, 0/3` |
| SM tbl219/250 | together | 15/18 | 0.833 | `3/3 ×5, 0/3` |
| SM tbl224 | together | 20/24 | 0.833 | `4/4 ×5, 0/4` |
| SM tbl231/234/237/240 | together | 45/54 | 0.833 | `9/9 ×5, 0/9` |
| SM tbl243 | together | 20/25 | 0.800 | `5/5 ×4, 0/5` |
| SM tbl255 | together | 40/45 | 0.889 | `5/5 ×8, 0/5` |
| SM tbl264 | together | 32/40 | 0.800 | `8/8 ×4, 0/8` |
| doc2 tbl42 | ISOLATED | 40/42 | 0.952 | `2/2 ×20, 0/2` |
| doc2 tbl44 | ISOLATED | 34/36 | 0.944 | `2/2 ×17, 0/2` |
| doc2 tbl46 | together | 12/14 | 0.857 | `2/2 ×6, 0/2` |
| doc2 tbl275 | together | 12/15 | 0.800 | `3/3 ×4, 0/3` |
| doc2 tbl280/285/295 | together | 18/21 | 0.857 | `3/3 ×6, 0/3` |
| doc2 tbl290/300 | together | 21/24 | 0.875 | `3/3 ×7, 0/3` |
| doc2 tbl307 | together | 20/24 | 0.833 | `4/4 ×5, 0/4` |
| doc2 tbl312 | together | 10/12 | 0.833 | `2/2 ×5, 0/2` |
| doc2 tbl315/318/321/324 | ISOLATED | 36/42 | 0.857 | `6/6 ×6, 0/6` |
| doc2 tbl330/334/338/342 | together | 4/8 | 0.500 | `4/4, 0/4` |
| doc2 tbl345 | together | 16/20 | 0.800 | `4/4 ×4, 0/4` |
| POM (all 19 tables) | — (0 pairs) | 0 everywhere | 0.000 | all `0/N` |

Two structural facts, both exact on the whole 36-pair population:

1. **Every table with any cell keepNext has the same row pattern: every
   row carries keepNext on all its cell paragraphs except the LAST row,
   which carries none.** There is no table with a partial chain (some
   non-last row without keepNext) and no table with keepNext on the last
   row. The chain runs from the first row through the last-but-one row and
   stops there.
2. **The cell-paragraph fraction does NOT separate isolated from together
   tables — the Round 64 framing ("cell-paragraph keepNext separates all
   19 observed pairs") needs this correction.** SM tbl255 is together at
   40/45 = 0.889, ABOVE the isolated Likert tables at 36/42 = 0.857; doc2
   tbl46 is together at 12/14 = 0.857, EXACTLY the Likert fraction. Any
   fraction threshold admits together-tables (or excludes isolated ones).
   What separates the cases is the CONJUNCTION of the chain with the fit:
   every together-table with a chain FITS after its heading, and every
   isolated table HAS a chain AND does NOT fit. The only SM table whose
   whole total exceeds its remaining room is tbl25 (1065.744 pt vs 615.030
   remaining — formulation (B) from Round 64), and it carries keepNext on
   0 of 82 cell paragraphs, so the gate blocks exactly the refuted case.
   The closest SM call is tbl255 (total 211.731 vs remaining 218.915 —
   fits by 7.18 pt).

POM contributes nothing to the gate: 0 keepNext→table pairs, 0 cell
keepNext on any of its 19 tables, and 0 cantSplit rows anywhere — the rule
cannot fire on POM by any of its conditions. (Word behaviour for POM is
moot for this rule.)

Word verdicts for the Likert titles were confirmed directly from the Word
PDF text layer this round (not just Round 62): Word pp 83/86/89/92 are
title-only pages (4 lines each; p89 has 5), with the tables on pp 84–85,
87–88, 90–91, 93–94 — exactly 2 pages per table.

**Verdict on (b)(i): the discriminator separates cleanly as a conjunction
(chain + whole-table fit), NOT as a fraction. Implement with the gate
defined as the row chain.**

## 3. (b)(ii) Implementation — H-cell-gated whole-table rule

Site: `crates/layout/src/table_flow.rs`, `place_table()`, inside the
existing keepNext block (preceding block is a keepNext paragraph, not
floating, not web, not already at the top of the page).

```rust
let total: f32 = tl.rows.iter().map(|r| r.height).sum();
let h_chain = tl.rows.len() >= 2
    && t.rows.iter().all(|r| r.props.cant_split)
    && tl.rows[..tl.rows.len() - 1].iter().all(row_keeps_next);
if need > remaining + 0.01 || (h_chain && total > remaining + 0.01) {
    pb.advance(block, body_top);
}
```

Gate definition (as implemented, recorded here): a table is H-chained iff
it has at least 2 rows, ALL its rows are cantSplit, and EVERY row but the
last keeps with the next row — read through the engine's existing
`row_keeps_next` (first paragraph of the row's first cell), which is the
same notion the `kept`-chain loop in `place_table` already uses. The
all-cantSplit clause costs nothing on the corpus (every SM/doc2 table in
the survey is all-cantSplit) and keeps the rule off splittable tables,
where a whole-table height is not a fit test and Word's behaviour is
unobserved. The two conditions are combined into ONE `if` with a single
`pb.advance`: two separate advances (Round 64's rule plus this one) would
advance twice and insert a blank page wherever both fire (e.g. tbl42,
where need == total == 595.219 > remaining 590.098).

Note the rule deliberately does NOT move the heading: it advances only the
table, leaving the heading where it is — the same posture as Round 64's
rule. Whether the heading should also move is the Round 66 question (§6).

## 4. (b)(iii) §29 test

`keep_next_table_with_cell_chain_starts_fresh_when_the_whole_table_does_not_fit`
(`crates/layout/src/tests.rs`, next to the Round 64 test). Twenty-five
can't-split rows of at least 30 pt (~762 pt total, more than one page), so
its start need is only the room its first row can start in (~30.5 pt) and
the Round 64 rule does not fire; the cell paragraphs carry keepNext on
every row but the last when `chain` is set. A filler-count search finds the
configuration where the control (no chain) starts the table below the
heading on page 1 and the chained version starts it on page 2 with the
heading staying on page 1. **Verified FAILS with the rule stubbed
(`h_chain && false`, restored afterwards — restoration verified by
identical diff stat, no stash used) and PASSES with it.**

Checks: `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout
--all-targets -- -D warnings` clean (one doc-comment rewording needed: a
`(36/42)` line start tripped `clippy::doc-lazy-continuation`); `cargo test
-p wordcraft-doc` 358 passed, 0 failed; `cargo test -p wordcraft-layout`
936 passed, 3 failed — the same 3 pre-existing failures (missing craft-i18n
language data: `auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`).

## 5. Fire count (debug build, temporary env-gated print, reverted)

Debug build (`cargo build -p wordcraft-cli`, 37.67 s) with a temporary
`WORDCRAFT_KEEPNEXT_DEBUG` print in `place()` (Round 62/64 pattern: added,
measured, fully reverted before the release build — the final diff contains
only the rule + comment, 22 lines, and the test, 60 lines; `grep` confirms
no `KEEPNEXT_DEBUG`/`eprintln` remains in `table_flow.rs`):

- **SM: 0 fires in 32 evaluations** (16 pairs × 2 layout passes). Exact
  engine numbers: tbl25 total 1065.744 vs remaining 615.030, h_chain=false
  → no fire (the gate blocks the refuted case); tbl255 total 211.731 vs
  remaining 218.915, h_chain=true → no fire (fits by 7.18 pt); all other
  SM body tables h_chain=true but total < remaining → no fire. Debug SM
  render: 100 pp, md5 `8a88b649…` — byte-identical to r65.
- **doc2: 6 distinct fires** (×2 passes): tbl42 (need 595.219, total
  595.219, remaining 590.098), tbl44 (need 646.219, total 646.219,
  remaining −5.121) — both already fired under Round 64's rule — and all
  4 Likert tables, where ONLY the H-rule fires: tbl315 (need 217.441,
  total 667.395, remaining 563.195), tbl318 (need 186.939, total 728.309,
  remaining 376.437), tbl321 (need 186.939, total 728.398, remaining
  298.772), tbl324 (need 186.939, total 667.395, remaining 237.679). The
  needs are header+first-row only (the tables exceed one page, so
  `table_start_need` falls through) — formulation (A) could never fire on
  them. Every other doc2 table: h_chain=true but total < remaining → no
  fire (tbl46 total 216.344 vs remaining 590.098; freq tables 237–379 vs
  421–603; tbl312 284.352 vs 603.098; tbl330–342 126–156 vs 193–553;
  tbl345 267.691 vs 281.812). Debug doc2 render: **103 pp** (was 100),
  md5 `f4ccb71c005e9794c9f2efae8e0dd8fa`.

## 6. Release build and measurement

Release build: `pgrep` confirmed the VM down immediately before; `cargo
build --release -p wordcraft-cli` finished in 14m 34s; new binary md5
`61e12548760992e0fd9704891387962e` (r65 binary `f974017b…`).

**SM-neutrality: PASS.** SM render `sm-r66.pdf`: 100 pp, md5
`8a88b64936fab55df1294d2c7207666b` — BYTE-IDENTICAL to the r65 render.

**SSIM before → after (r65 → r66): 150 dpi mean 0.9822 → 0.9822 (delta
0.0), min 0.9632 → 0.9632; 300 dpi mean 0.9829 → 0.9829 (delta 0.0), min
0.9659 → 0.9659. Every page delta exactly 0.0. Pages regressing >0.002: 0.
Pages improving >0.002: 0. Ship decision: SHIP — engine is now r66.**

**Doc2 re-measurement (r65 → r66):** pages (Word 107) 100 → **103**; render
md5 `f4ccb71c005e9794c9f2efae8e0dd8fa` — identical to the debug build's
render; Simplified Arabic + Bold embedded, no Noto. Front matter pp 7–14
identical to r65 (first lines match); tbl42 unchanged (heading alone p8,
table p9); tbl44 fire again a no-op in effect ('فهرس الجداول' still at the
bottom of p9, y=667.2, tbl44 still starts p10).

### Likert title-only pages: 1 of 4 materialised as a title-alone page

Measured on the release render (identical md5 to the debug render, and
p80 confirmed 4 lines on the release PDF itself):

| table | title page (WC r66) | table pages (WC r66) | title alone? | Word |
|---|---|---|---|---|
| tbl315 | p80 (title only, 4 lines incl. footer) | p81–83 | YES | title alone p83, table pp 84–85 |
| tbl318 | p83 (shares with tbl315's tail: header repeat + summary row) | p84–85 | NO | title alone p86, table pp 87–88 |
| tbl321 | p85 (shares with tbl318's tail) | p86–87 | NO | title alone p89, table pp 90–91 |
| tbl324 | p87 (shares with tbl321's tail) | p88–90 | NO | title alone p92, table pp 93–94 |

All 4 tables now start on a fresh page (the H-rule fired 4/4), but only
the first title is ALONE on its page. The other three titles follow the
previous table's tail on the same page.

**Why +3 and not +4:** the first-line diff r65 → r66 shows shift 0 through
p83 — tbl315's fire was absorbed by reflow (in r65 the table + following
body occupied pp 80–83; in r66 the same stretch occupies pp 80–83 with the
table starting a page later) — while the tbl318/321/324 fires each added
one page (shift +3 by p91, sustained to the end at p103).

**Why the other three titles are not alone — measured, not guessed:**
Word's table-last pages are NOT full. Word p85 (tbl315's last page) ends
at y=211.0, p88 (tbl318's last) at y=288.7, p91 (tbl321's last) at
y=349.8 — 300–400 pt of free room below the table, yet the next title is
alone on the following page. So the title does NOT move because the
previous page is full; Word moves it although it fits. The coherent
mechanism (banked for Round 66, NOT implemented here): the title moves
with the keepNext chain when the chain (title + whole table) cannot fit —
i.e. `keep_together` evaluated against the whole-table total for H-chained
tables. It fits every observed case: Likert titles move (title + total
667/728 > remaining ~370–510 on the previous table's last page); SM tbl25
does not move (no H-chain — the gate blocks exactly the refuted case);
SM tbl255 does not move (total 211.731 < remaining 218.915); doc2 tbl42's
heading does not move (it is already at the top of p8 — the at_top guard);
tbl44's heading WOULD move under it (mid-page, total 646 > remaining −5),
which matches Word (heading alone on p11, table pp 12–13) up to the
tbl42-spill page offset. This needs a Round 66 design pass (interaction
with `keep_together`, the at_top guard, the H-gate) before implementation.

**New banked lead (pre-existing, NOT caused by this rule — present in
r65 too): header-only first page on tbl315 and tbl324.** Both tables total
exactly 667.395 pt and carry ONLY their header row on their first page
(p81 / p88: header repeat, no data rows), then their rows on the next two
pages — 3 pages vs Word's 2. tbl318/321 (totals 728.309/728.398) DO carry
data rows on their first page and span 2 pages like Word. Unexplained
(likely the kept-chain row grouping in `place_table`); it costs +1 page
per table and is the other half of the remaining Likert gap.

### Pagination accounting — CLOSED EXACTLY (WC 103 vs Word 107 = −4)

- Front matter −3 (WC pp 8–11 vs Word pp 8–14): tbl42 spill +1 (Word's
  table spans pp 9–10, WC's fits on p9 — needs the jc=both wrap mechanism;
  probe still awaiting its Word run, §1), tbl44 second page +1 (Word pp
  12–13, WC p10 only), 'فهرس الجداول' alone on Word p11 +1 (WC: bottom of
  p9).
- Likert section −1 (WC pp 80–90 vs Word pp 83–94): title-only pages −3
  (WC 1 vs Word 4) + table spans +2 (WC 10 pp vs Word 8 pp — tbl315 and
  tbl324 span 3 pp each vs Word's 2, header-only first pages).
- Everything else 0: pre-Likert body WC pp 12–79 = Word pp 15–82 (68 pp
  each); post-Likert body WC pp 91–103 = Word pp 95–107 (13 pp each).

## 7. Root causes per SM page (unchanged)

p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font residual
(Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no layout fix). p87
(0.9735) / p88 (0.9740) / p89 (0.9756) — the 6 dropped line-2s;
conjunction stays banked. p12 (0.9723) — dec=+1 CEILs; blk35 unreachable.
p78 (0.9848) — blk191 inseparable R1 FP. p95 (0.9809) — blk272 lost true
DROP. (Render byte-identical, so these are unchanged by construction;
confirmed by the SSIM deltas, all exactly 0.0.)

## 8. What remains / next step

- doc2: WC 103 pp (Word 107) — the −4 is now fully accounted for (§6).
  Remaining: tbl42 spill +1 (jc=both wrap — probe awaits its Word run),
  tbl44 second page +1 (same wrap side), 'فهرس الجداول' alone +1
  (heading-moves-with-chain, §6), Likert title-only −3 offset by table
  spans +2 (header-only first pages on tbl315/324).
- Next round (66): (a) run the jc=both probe in Word (separate coordinator
  + user's fresh confirmation) and read it with `r64b_readout.py` against
  `r64c_matrix.json`; (b) design + implement the heading-moves-with-chain
  rule (title + whole-table total vs remaining, H-gated, at_top guard) and
  investigate the header-only first page on tbl315/324.
- Banked, unchanged: R59 refined LTR candidate (684/869 = 78.7%),
  line-2-drop conjunction, [0.037,0.038] carve-out, R54 30.592 lead, R59
  V2b, and now the heading-moves-with-chain rule and the header-only
  first-page lead. Correction recorded: the H-cell fraction does NOT
  separate isolated from together tables (SM tbl255 0.889 together vs
  Likert 0.857 isolated) — the gate is the row chain, not a fraction.

## 9. Host incident

A host replacement before this round wiped the pip packages (PyMuPDF and
scikit-image were both missing at round start) — reinstalled
(PyMuPDF; scikit-image 0.26.0, import verified). The fonts survived this
time (SA 2, Carlito 4, TNR 4, Arial 4 verified present at round start and
end; no reinstall needed). No measurement used a contaminated render. VM
never touched (`pgrep` empty; VM confirmed down immediately before the
release build). Reference md5s unchanged at round end (SM docx 99c2d9b9…,
SM Word PDF bc2d013b…, doc2 docx 50d2bb09…, doc2 Word PDF fad9e569…, POM
docx e7a5bbfa…, POM Word PDF 9b034af0…).

## Scratch

`~/workspace/r65-scratch/` (NOT committed, per §35): discriminator
`r65a_discriminator.py` (+ `r65a_pairs.json`, `r65a.out`), doc2 pagination
`r65h_doc2_pagination.py` (+ `r65h.out`), Likert titles
`r65i_likert_titles.py` (+ `r65i.out`), measure script `r65y_measure.py`
(+ `r65y.out`), renders `sm-r66.pdf`, `doc2-r66.pdf`,
`sm-r66debug.pdf`, `doc2-r66debug.pdf`, `ssim150-r66.json`,
`ssim300-r66.json`, debug logs `sm-debug.log`, `doc2-debug.log`,
`dpi150/r66/`, `dpi300/r66/`.
