# Round 67 — header-only first page on doc2 tbl315/324: mechanism found, fixed as r68

Engine r67 → r68. One engine change: a kept first data row under a header
that started the page no longer defers to the next page
(`table_flow.rs` `place_table`, `defer_kept` gains `!under_top_headers`).
SM-neutral by measurement (render md5 byte-identical). On doc2 it removes
exactly the two header-only first pages (107 → 105 pp): tbl315 and tbl324
now span 2 pages each like Word, header + all 5 data rows on the first page
and header + summary row on the second. The count goes BELOW Word's 107
because the two front-matter pages (tbl42 spill +1, tbl44 second page +1)
still need the jc=both wrap mechanism — the count match at r67 was
coincidental; the shape match is what this round closes.

## 1. (a) jc=both probe readout — SKIPPED: no Word run has been done

No `probe64both-word.pdf` exists anywhere in the workspace (only
`probe64both.docx`, `probe64both-wc.pdf`, `probe64both-wc-predictions.json`
in `~/workspace/r64-scratch/`). The readout confirms it cleanly:

```
$ python3 r64b_readout.py
Word PDF not found: /home/hatch/workspace/r64-scratch/probe64both-word.pdf
No Word run has been done yet — the probe needs a separate coordinator with
the user's fresh plain-words confirmation.
exit=2
```

So part (a) is skipped, exactly as the task specifies: the probe is still
awaiting its Word run. No matrix verdict (M1–M8) can be read, no per-space
stretch measured. The probe artefacts are unchanged from Round 64.

## 2. (b)(i) Investigation — header-only first page: mechanism

### 2a. What Word does vs what WordCraft did

Span-level page census (origin-y spans, `r67b_likert.py`):

| table | Word | WC r67 |
|---|---|---|
| tbl315 | title p83 alone; p84 header + rows 1–5; p85 header + summary | title p81 alone; p82 header ONLY; p83 header + rows 1–5; p84 header + summary |
| tbl318 | title p86 alone; p87 header + rows 1–4; p88 header + last row + summary | title p85 alone; p86 header + rows 1–4; p87 header + last row + summary |
| tbl321 | title p89 alone; p90 header + rows 1–4; p91 header + last row + summary | title p88 alone; p89 header + rows 1–4; p90 header + last row + summary |
| tbl324 | title p92 alone; p93 header + rows 1–5; p94 header + summary | title p91 alone; p92 header ONLY; p93 header + rows 1–5; p94 header + summary |

Word's first table page carries the header AND all data rows on all four
tables; the summary row alone (with the header repeat) on the second page.
WC r67 differs only on tbl315/324, whose first table page holds nothing but
the repeated header row (10 spans: header + footer page number). Row
distribution verified from item-column first lines (Word p84 first lines at
y=172.6/311.3/419.6/527.8/605.6 = rows 1–5; p85 has no item lines).

### 2b. The mechanism: `defer_kept` in `place_table`

Temporary env-gated debug prints in `place_table` (TABLE-ENTER /
TABLE-ROW per row: heights, y, kept group, defer flag — added, measured,
fully reverted before the release build; the final diff contains only the
rule and the test; `grep` confirms no `TABLE-`/`eprintln` remains). Debug
renders byte-identical to the r67 release renders (SM `8a88b649…`, doc2
`8c5704f2…`, POM `1b424195…`).

All four Likert tables are 7 rows, 1 header row, all cantSplit,
H-chained, entering at y=72.000 (top of a fresh page), bottom=720.000.
Row heights (tbl315): header 77.934, data rows 138.758 / 108.256 /
108.256 / 77.754 / 77.754, summary 78.684; total 667.395. tbl324 is
row-identical (108.256 first row); tbl318/321 total 728.309/728.398.

The decisive evaluations (first pass):

| table | ri=1 kept group | prefix | page_height | defer? |
|---|---|---|---|---|
| tbl315 | (6, 510.777) | 510.777 | 570.066 | **true** → advance after the header |
| tbl324 | (6, 510.777) | 510.777 | 570.066 | **true** → advance after the header |
| tbl318 | (6, 602.283) | 602.283 | 570.066 | false → row placed |
| tbl321 | (6, 571.781) | 571.781 | 570.066 | false → row placed (by 1.715 pt) |

`kept[1] = (end=6, height)` is the kept prefix rows 1–5 (the chain WITHOUT
its last row — `kept[i]` accumulates `row.height` from `kept[i+1]`, whose
base is `(last, 0.0)`), and `page_height = bottom − body_top −
repeated_height = 720 − 72 − 77.934 = 570.066`. The old rule defers when
the prefix alone fits on a fresh page (`height <= page_height`) AND the
follower (row 6, 78.684) cannot start in the room left after the prefix
here (720 − 149.934 − 510.777 = 59.289 < 78.684). So on tbl315/324 the
first data row moves to the next page, where the header repeats — and the
follower STILL does not fit there (149.934 + 510.777 + 78.684 = 739.395 >
720; the log shows ri=6 `fit=false` at y=660.711, advancing to a third
page). The move is futile: it manufactures a header-only page while the
follower flows on anyway. Word never defers; it places rows 1–5 and lets
row 6 flow.

Corpus-wide enumeration (`r67c_defer.py`, `r67d_scan.py`): the ONLY
`defer=true` fires in all three documents are those two (doc2: 2 distinct
fires × 2 passes; SM: 0; POM: 0). No first-data-row `fit=false` case exists
anywhere, so `defer_kept` is the only header-only-page producer in the
corpus. **SM/POM check (task 1(ii)): no table on SM or POM has a
header-only first page** — 0 defer fires on either document, so the fix
cannot change them (verified by byte-identical renders below).

### 2c. The wrong fix, refuted by the corpus's own tests

The first formulation tried was to tighten the fit test to the whole
chain: defer only when `prefix + follower.height + follower.edge <=
page_height` (tbl315/324: 589.461 > 570.066 → no defer). It fixes the
Likert tables — but it breaks two pre-existing upstream tests that pin
Word behaviour the other way:

- `oversized_kept_rows_finish`: prefix 24 pt, follower an AtLeast-400 row
  (laid ~400.5 pt, 24 pt of content, taller than the 288 pt page) — Word
  moves the prefix to a fresh page ([1, 2]), although the follower can
  never fit anywhere and ends up on the page after that.
- `kept_prefix_stays_together`: prefix 104 pt, same oversized follower —
  Word moves the prefix ([1, 1, 2]).

The chain-fit formulation fails both (424/504 pt > 288 pt). A
"follower can start on a fresh page" formulation (`row_can_start` on the
fresh-page room) fails them too: an AtLeast-400 row with 24 pt of content
can neither fit whole below 400.5 pt nor start by splitting (its content
is shorter than any cut, so `split_row_with` returns `None` — `first_moved
== MAX` — and `row_can_start` is false for every room under 400.5 pt).
Both formulations are therefore REFUTED by observed Word behaviour, not
just risky. The separator is not the chain fitting: it is the header
standing alone.

### 2d. The decision table (6 cases; clean — no contradiction)

| case | old rule | new rule (`!under_top_headers`) | Word |
|---|---|---|---|
| doc2 tbl315 ri=1 | defer → header-only p82 | place (header + rows on p82) | place: header + rows on Word p84 |
| doc2 tbl324 ri=1 | defer → header-only p92 | place (header + rows on p91) | place: header + rows on Word p93 |
| doc2 tbl318 ri=1 | no defer (602.283 > 570.066) | no defer (unchanged) | place: rows on Word p87 |
| doc2 tbl321 ri=1 | no defer (571.781 > 570.066) | no defer (unchanged) | place: rows on Word p90 |
| SM (all 16 tables) | 0 fires | 0 fires | n/a — render byte-identical |
| POM (all tables) | 0 fires | 0 fires | n/a — render byte-identical |
| upstream `oversized_kept_rows_finish` | defer | defer (no header, mid-page table) | defer: [1, 2] |
| upstream `kept_prefix_stays_together` | defer | defer (no header, mid-page table) | defer: [1, 1, 2] |

The rule as implemented: a kept row never defers when it is the first data
row under a header that started the page (`under_top_headers`: `ri ==
first && table_at_top`, already computed in `place_table` for the
`first_part` rule) — because moving it would leave the repeated header
alone on the page, as Word never does. It is the mirror of the existing
bottom rule in the same function ("repeated header rows don't stay alone
at the bottom of a page"). The fit test stays the prefix alone, so the
oversized-follower behaviour is preserved exactly. Open question, recorded
not fixed: the `fit=false` advance path could still leave a header alone
if a first data row were taller than the room under it on a fresh page —
it fires nowhere in the corpus (0 cases on all three documents), so it
stays out of this round.

## 3. (b)(ii) Implementation — header-keeps-first-row rule

Site: `crates/layout/src/table_flow.rs` `place_table()`, one conjunct in
`defer_kept` (+ a comment recording the mechanism, the numbers, and why
the chain-fit formulation was rejected):

```rust
let defer_kept = pb.y + cur.height <= pb.bottom + 0.01
    && !pb.web
    && !pb.at_top()
    && !fresh
    && !under_top_headers // Round 67: never leave a repeated header alone
    && rest.is_none()
    && ...
```

## 4. §29 tests

- **New test** `header_at_the_top_of_a_page_keeps_its_first_row`
  (`crates/layout/src/tests.rs`): a table starting at the top of the page
  — 1 header row + 6 can't-split data rows of AtLeast 110 (~110.5 pt
  each), cell keepNext on every data row but the last (the tbl315/324
  shape: prefix ~552.5 pt fits a ~617.5 pt fresh page, chain ~663 pt does
  not). Asserts pages [header, first data, last row] = [0, 0, 1].
  **Verified FAILS with the gate stubbed** (gate removed, restored
  afterwards — restoration verified by identical diff stat, no stash
  used): `[0, 1, 2]`, exactly the header-only shape. Control in the same
  test: a mid-page table whose chain fits whole on a fresh page (AtLeast
  100 rows, prefix ~301.5 + follower ~100.5 ≤ 617.5) still moves its
  prefix — asserts [0, 1, 1], found by filler-count search. The control
  genuinely pins the defer path: with `defer_kept` disabled entirely the
  search finds NO filler count giving [0, 1, 1] (it panics in the
  `expect`) — the pre-loop header check turns that window into [1, 1, 1],
  so [0, 1, 1] can only come from the defer.
- **First formulation rejected by the suite, not shipped.** The chain-fit
  variant (`prefix + follower.height + follower.edge <= page_height`)
  passed the new test but failed the two upstream tests above
  (`oversized_kept_rows_finish`, `kept_prefix_stays_together`); it was
  reverted in favour of the header gate, which passes all three. No test
  was deleted, weakened, ignored or skipped.

Checks: `cargo fmt --all --check` clean; `cargo clippy -p
wordcraft-layout --all-targets -- -D warnings` clean (only pre-existing
workspace-manifest warnings); `cargo test -p wordcraft-doc` 358 passed, 0
failed; `cargo test -p wordcraft-layout` 938 passed, 3 failed — the same 3
pre-existing failures (missing craft-i18n language data:
`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`).

## 5. Fire count (debug build, temporary env-gated print, reverted)

Debug build (`cargo build -p wordcraft-cli`) with the Round 67
`WORDCRAFT_TABLE_DEBUG` print (added, measured, fully reverted before the
release build — the final diff contains only the rule + the test; `grep`
confirms no `TABLE-`/`eprintln` remains):

- **doc2: 0 defer fires** (was 2: tbl315/324 ri=1). Debug doc2 render:
  **105 pp**, md5 `5d03d5086fc90c20c0cb377ca5b1c8e0` — identical to the
  release render.
- **SM: 0 fires.** Debug SM render: 100 pp, md5 `8a88b649…` —
  byte-identical to r67.
- **POM: 0 fires.** Debug POM render: 48 pp, md5 `1b424195…` —
  byte-identical to r67.

## 6. Release build and measurement

Release build: `pgrep` confirmed the VM down immediately before;
`cargo build --release -p wordcraft-cli` finished in 14m 33s; new binary
md5 `a42bdec44c1e0a1a90f9dad537e2a7d8` (r67 binary `c228c719…`).

**SM-neutrality: PASS.** SM render `sm-r68.pdf`: 100 pp, md5
`8a88b64936fab55df1294d2c7207666b` — BYTE-IDENTICAL to the r67 render.

**SSIM before → after (r67 → r68): 150 dpi mean 0.9822 → 0.9822 (delta
0.0), min 0.9632 → 0.9632; 300 dpi mean 0.9829 → 0.9829 (delta 0.0), min
0.9659 → 0.9659. Every page delta exactly 0.0. Pages regressing >0.002: 0.
Pages improving >0.002: 0. Ship decision: SHIP — engine is now r68.**

**Doc2 re-measurement (r67 → r68):** pages (Word 107) 107 → **105**;
render md5 `5d03d5086fc90c20c0cb377ca5b1c8e0` — identical to the debug
render; Simplified Arabic + Bold embedded, no Noto. All four Likert
tables now match Word's shape exactly: titles alone on WC pp 81/84/87/90
(Word pp 83/86/89/92 — the 2-page front-matter offset), each table 2 pp
(tbl315 pp 82–83, tbl318 pp 85–86, tbl321 pp 88–89, tbl324 pp 91–92;
Word 84–85/87–88/90–91/93–94). The header-only pages are gone.

### Pagination accounting — CLOSED EXACTLY (WC 105 vs Word 107 = −2)

- Front matter −2 (unchanged from r67: tbl42 spill +1, tbl44 second page
  +1 — both need the jc=both wrap mechanism; probe still awaiting its
  Word run, §1). Verified: WC pp 1–81 text-identical to r67 pp 1–81.
- Pre-Likert body 0 (WC pp 13–80 = Word pp 15–82, 68 pp each).
- Likert section 0 (WC pp 81–92 = Word pp 83–94, 12 pp each; title-only
  pages 4 vs 4, table spans 8 vs 8). Was +2 under r67.
- Post-Likert body 0 (WC pp 93–105 = Word pp 95–107, 13 pp each;
  page texts identical after the −2 shift except the footer printed
  numbers, which shift by −2 with the pagination).

The count now sits BELOW Word's 107 by exactly the two front-matter
pages. That is the honest state: the r67 count match (107 = 107) was
coincidental — two front-matter pages missing, two Likert pages extra —
and this round removes the Likert excess, exposing the front-matter gap
in the count. The shape match is what matters, and the Likert shape now
matches Word exactly.

## 7. Root causes per SM page (unchanged)

p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font residual
(Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no layout fix). p87
(0.9735) / p88 (0.9740) / p89 (0.9756) — the 6 dropped line-2s;
conjunction stays banked. p12 (0.9723) — dec=+1 CEILs; blk35 unreachable.
p78 (0.9848) — blk191 inseparable R1 FP. p95 (0.9809) — blk272 lost true
DROP. (Render byte-identical, so these are unchanged by construction;
confirmed by the SSIM deltas, all exactly 0.0.)

## 8. What remains / next step

- doc2: WC **105 pp vs Word 107 pp** — the whole remaining gap is the
  front matter: tbl42 spill +1 and tbl44 second page +1, both needing the
  jc=both wrap mechanism (Word wraps tbl42 rows 14/16 to 2 lines; ~20 pt
  stretch per inter-word space in jc=both cells). The probe
  (`probe64both.docx`, md5 `d55863dc…`) still awaits its Word run via a
  separate coordinator with the user's fresh plain-words confirmation.
- The Likert section now matches Word exactly in shape and count
  (12 pp, 4 title-only pages, 4 tables × 2 pp). The keepNext heading
  isolation is fully closed on doc2 (all 6 headings match in shape).
- Banked, unchanged: R59 refined LTR candidate (684/869 = 78.7%),
  line-2-drop conjunction, [0.037,0.038] carve-out, R54 30.592 lead, R59
  V2b, and now the rejected chain-fit formulation for `defer_kept`
  (refuted by the two oversized-follower tests — do NOT re-try it).
- Open question recorded (no occurrence in the corpus): the `fit=false`
  advance path in `place_table` could still leave a header alone if a
  first data row were taller than the room under it on a fresh page.

## 9. Host incident

A host replacement mid-round wiped `/usr/share/fonts` (all four families
gone — the first `fc-list` counts this round were stale-cache phantoms)
and the first debug/release renders were contaminated (SM 109 pp, doc2
114 pp, NotoNaskhArabic substitution) and were DISCARDED, not measured.
Fonts reinstalled from `~/workspace/fonts/` (md5s verified: SA
dd1e2ecd…, SA-Bold 55f991fd…, TNR times/timesbd/timesi/timesbi as
fingerprinted, Carlito 4 faces, Arial 4 faces) + `fc-cache`; PyMuPDF +
scikit-image 0.26.0 were intact (no reinstall needed). After reinstall:
fonts SA 2, Carlito 4, TNR 4, Arial 4 (verified at round end); the r67
release binary re-verified reproducing SM 100 pp `8a88b649…` and doc2 107
pp `8c5704f2…` before the r68 measurement. VM never touched (`pgrep`
empty; VM confirmed down immediately before the release build).
Reference md5s unchanged at round end (SM docx 99c2d9b9…, SM Word PDF
bc2d013b…, doc2 docx 50d2bb09…, doc2 Word PDF fad9e569…, POM docx
e7a5bbfa…, POM Word PDF 9b034af0…).

## Scratch

`~/workspace/r67-scratch/` (NOT committed, per §35): page census
`r67a_pages.py` (+ `r67a_pages.out`), Likert census `r67b_likert.py`,
defer enumeration `r67c_defer.py` (+ `doc2/sm/pom-defer67.json`),
fit=false scan `r67d_scan.py`, Word row census `r67e_wordrows.py`,
doc2 pagination `r67h_doc2.py`, measure script `r67y_measure.py`
(+ `r67y.out`), renders `sm-r68.pdf`, `doc2-r68.pdf`, `pom-r68.pdf`,
`sm/doc2/pom-r68debug.pdf`, `ssim150-r68.json`, `ssim300-r68.json`,
debug logs `sm/doc2/pom-debug67.log`, `doc2-debug68.log`,
`dpi150/r68/`, `dpi300/r68/`.
