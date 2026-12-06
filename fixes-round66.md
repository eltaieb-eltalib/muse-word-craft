# Round 66 — heading-moves-with-chain: design pass (36/36) + implementation (shipped as r67)

Engine r66 → r67. One engine change: a keepNext heading before an
H-chained table moves to a fresh page when the table's whole total does not
fit in the room left once the heading is placed (`flow.rs`
`keep_together`). The table is then placed again from the fresh page by the
Round 65/66 table-side rule, which may advance it once more and leave the
heading alone — exactly Word's shape for the isolated headings. SM-neutral
by measurement (render md5 byte-identical). On doc2 it adds 4 pages
(103 → 107, **exactly Word's 107**): the 3 remaining Likert title-only
pages plus tbl44's heading-alone page. All 4 Likert titles are now alone
on their pages, as in Word.

## 1. (a) jc=both probe readout — SKIPPED: no Word run has been done

No `probe64both-word.pdf` exists anywhere in the workspace (searched
`~/workspace` for `*probe64both*` — only `probe64both.docx`,
`probe64both-wc.pdf`, `probe64both-wc-predictions.json`). The readout
script confirms it cleanly:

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

## 2. (b)(i) Design pass — heading-moves-with-chain

Script `~/workspace/r66-scratch/r66a_design.py` (→ `r66a_decision.json`,
`r66a.out`): every keepNext paragraph immediately followed by a table, on
SM (16 pairs), doc2 (20 pairs) and POM (0 pairs), with exact engine
quantities from temporary env-gated debug prints in `keep_together`
(heading-side: y, bottom, height, gap, need, fresh) and in `place_table`
(table-side: need, total, remaining, h_chain) — added, measured, fully
reverted before the release build (the final diff contains only the rule,
the helper and the tests; `grep` confirms no `KEEPNEXT_DEBUG`/`eprintln`
remains). Debug renders byte-identical to the r66 release renders
(SM `8a88b649…`, doc2 `f4ccb71c…`, POM `1b424195…`).

Word shape verdicts were spot-checked from the Word PDFs this round (not
just cited): doc2 p11 holds only 'فهرس الجداول' (alone), p14 holds
'فهرس الأشكال' + tbl46 together, p83 holds the Likert tbl315 title alone
(4 lines) with the table on p84; SM p7 holds 'فهرس المحتويات' + tbl25
together. The remaining verdicts are R63/R65's (Likert titles alone on
Word pp 83/86/89/92, tables 2 pp each; tbl42 heading alone p8).

### 2a. Three corrections the enumeration forced

1. **The table-side `remaining` is post-advance, not the decision-point
   room.** `place_table` runs after `keep_together` has (maybe) already
   moved the heading, so its `remaining` is measured at the heading's
   *final* position. The decision-point room after the heading is
   `bottom − (y_head + height + gap)` from the `keep_together` log. The
   cross-check `xcheck = KT-derived − PT remaining` is ~0 exactly when
   the heading stayed and large exactly when it left the page — it holds
   on all 36 pairs, which also validates the simulation of the old rule
   end to end (including its next-room guard at 648 pt).
2. **One heading never reaches `keep_together`'s advance logic.**
   Doc2 body[45] 'فهرس الأشكال' sits at y=718.219 with only 1.781 pt
   left on its page, so the early return (the heading does not fit by
   itself) fires before any keep decision; the heading overflows to a
   fresh page by the ordinary flow. Its H-condition holds (total 216 >
   room −56), but the outcome is the same with or without the rule:
   heading + table together on the fresh page. A second temporary print
   inside the early return was needed to capture it.
3. **The old rule already moves most of the headings the new rule
   would move.** Of the 21 pairs where the H-condition holds, 17 are
   redundant — the existing `keep_together` (table-start-need version)
   already advances the heading, and the new rule changes nothing there.
   Only 4 are decisive, where the old rule is blocked: doc2 tbl44 and
   Likert tbl318/321/324 (tbl315's H-fire is redundant — the old rule
   already moves it; its alone-shape in r66 came from the old rule +
   Rule T).

### 2b. The decision table (36 pairs; full table in `r66a_decision.json`)

Per pair: heading height, table total, remaining room before the heading
and after it (at the decision point), the H-chain gate, the fresh guard,
the old rule's prediction, the new rule's prediction, and Word's shape
(`together` = heading + table start on one page; `alone` = heading alone
on its page, table on the next). Two formulations were scored:

- **Option A (sequential):** the heading advances when the H-chained
  total does not fit after it; Rule T then re-evaluates from the fresh
  page and may advance the table once more. **36/36 match Word.**
- **Option B (single combined advance, as sketched in the task):** the
  heading moves WITH the table to one fresh page and Rule T is suppressed
  afterwards. **31/36 — refuted on 5 pairs** (tbl44, tbl315/318/321/324:
  Word puts the heading alone and the table on the next page; B predicts
  heading + table together on the fresh page). B would also REGRESS
  tbl315, which r66 already renders title-alone via the old rule + Rule T.

The decisive rows (Option A):

| pair | total | rem_after | old rule | H | after move: Rule T | shape A | Word |
|---|---|---|---|---|---|---|---|
| doc2 tbl44 'فهرس الجداول' | 646.219 | −5.121 | blocked (need 704.121 > 648 room) | fires | fires (646 > 590.098) | alone | alone (Word p11) |
| doc2 tbl318 | 728.309 | 376.436 | no (need 271.744 fits) | fires | fires (728 > 563.195) | alone | alone (Word p86) |
| doc2 tbl321 | 728.398 | 298.772 | no | fires | fires | alone | alone (Word p89) |
| doc2 tbl324 | 667.395 | 237.678 | no | fires | fires | alone | alone (Word p92) |
| doc2 tbl315 | 667.395 | 203.799 | fires (redundant) | fires | fires | alone | alone (Word p83) |
| doc2 tbl42 'الفهرس' | 595.219 | 590.098 | blocked (fresh) | blocked (fresh) | Rule T at origin fires | alone-via-T | alone (Word p8) |
| SM tbl255 (closest together) | 211.731 | 218.915 | no | no (fits by 7.18) | — | together | together |
| doc2 tbl345 (closest together) | 267.691 | 281.812 | no | no (fits by 14.12) | — | together | together |
| SM tbl25 | 1065.744 | 615.030 | no (fresh) | no (no chain: 0/82) | — | together | together |

Formulation decisions from the table:

- **F1 vs F2 — indistinguishable on the corpus.** F1 (table total vs
  room *after* the heading) and F2 (heading + table total vs room
  *before* the heading) predict the same shape on all 36 pairs; the
  only pair where the raw predicates differ is tbl42, which is
  fresh-blocked either way. Implemented F1: it is the same comparison
  Rule T makes from the table's position, i.e. the heading moves exactly
  when the table would have to advance from the heading's position. F2
  would move a heading even where the table itself fits after it.
- **The next-room bypass is required.** The ordinary keep refuses a
  need larger than one page's room — tbl44's need is 704.121 pt against
  a 648 pt room, Likert need_H is ~813 pt — so the H-branch must advance
  without that check. That is safe only with the fresh guard below.
- **The fresh guard must be strict (no strict-widow escape).** On a
  fresh page the whole-table total still does not fit, so `keep_again`
  (which re-asks while fresh + strict-widow) would advance forever if
  the H-branch could fire there. With `!fresh` the branch never fires
  from `keep_again`. A heading already at the top stays (doc2 tbl42)
  and its table is left to the table-side rule.
- **No blank page is possible.** The second advance leaves the heading
  on its page (title-alone pages are exactly Word's shape); the existing
  guards (fresh in `keep_together`, at_top in `place_table`) prevent an
  advance from an empty page. The task's "combine into one advance"
  sketch is refined by this table: one advance cannot produce Word's
  title-alone pages, and the sequential form is clean 36/36 while the
  single-advance form is refuted 5/36. This is recorded here as a design
  finding for a parent judgment call, with the decision table as the
  evidence — the implementation follows the table, not the sketch.

Closest non-firing H margins on H-chained, non-fresh pairs: −67.24,
−14.12 (tbl345), −7.18 (SM tbl255) — no knife-edge calls.

## 3. (b)(ii) Implementation — heading-moves-with-chain rule

Site: `crates/layout/src/flow.rs` `keep_together()`, before the existing
final advance check; helper in `crates/layout/src/table_flow.rs`.

```rust
// table_flow.rs
fn h_chained(t: &Table, tl: &table::TableLayout) -> bool { /* ≥2 rows, all
    cantSplit, every row but the last keeps next (via row_keeps_next) */ }
pub(crate) fn table_total_and_chain(ctx, t, block, width) -> (f32, bool) {
    // look-ahead layout restoring counters afterwards, as table_start_need does
    let tl = table::layout_table(ctx, StoryRef::Body, t, &[block as u32], width, 1);
    (total, h_chained(t, &tl))
}
// flow.rs keep_together(), new branch before the existing advance:
if rp.keep_next && !closes_page && !self.fresh(pb) && !pb.web
    && let Some(Block::Table(t)) = ctx.doc.body.get(self.block + 1).map(|b| &**b)
    && t.props.float.is_none()
{
    let (total, h_chain) = table_total_and_chain(ctx, t, self.block + 1, self.laid_width);
    if h_chain && total > pb.bottom - (pb.y + height + gap) + 0.01 {
        pb.advance(self.block, self.body_top);
        unjoin(ctx, self.p);
        pb.y += rp.space_before.min(0.0);
        return rp.space_before.min(0.0);
    }
}
```

`place_table`'s inline gate now calls `h_chained(t, &tl)` (same
predicate, no behaviour change). The look-ahead layout costs one extra
table layout per keepNext→table heading (the existing `need`
computation already does one via `table_start_need`); `laid_width` is
`pb.col_w()`, the same width `place_table` uses, so the totals agree
exactly.

## 4. §29 tests

- **New test**
  `keep_next_heading_moves_with_chained_table_when_the_whole_table_does_not_fit`
  (`crates/layout/src/tests.rs`): the tbl44 shape — a 21-row can't-split
  table totalling ~641 pt (its start need is the whole table, so heading
  + table exceeds one page and the ordinary keep is blocked by the
  next-room check), cell keepNext on every row but the last. Control (no
  chain): heading stays p0, table starts fresh p1 (Round 64). Chained:
  heading p1, table p2. **Verified FAILS with the rule stubbed
  (`h_chain && false`, restored afterwards — restoration verified by
  identical diff stat, no stash used) and PASSES with it.**
- **Round 65 test updated (supersession, not a weakening).**
  `keep_next_table_with_cell_chain_starts_fresh_when_the_whole_table_does_not_fit`
  now expects `[1, 2]` instead of `[0, 1]`: its 25-row chained-table
  scenario is now governed by r67 — the heading moves to the fresh page
  and the table starts on the page after it, because the whole table
  still does not fit after the heading there. The table-side rule it pins
  still fires, now from the heading's new page. The test also FAILS with
  the rule stubbed. The Round 64 test is unaffected (its cells carry no
  keepNext, so the gate is false).

Checks: `cargo fmt --all --check` clean (one reformat of a line a
no-op edit had joined); `cargo clippy -p wordcraft-layout --all-targets
-- -D warnings` clean (only pre-existing workspace-manifest warnings);
`cargo test -p wordcraft-doc` 358 passed, 0 failed; `cargo test -p
wordcraft-layout` 937 passed, 3 failed — the same 3 pre-existing
failures (missing craft-i18n language data:
`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`).

## 5. Fire count (debug build, temporary env-gated print, reverted)

Debug build (`cargo build -p wordcraft-cli`, 41.59 s) with a temporary
`WORDCRAFT_KEEPNEXT_DEBUG` print in the H-branch (added, measured,
fully reverted before the release build — the final diff contains only
the rule + helper + tests; `grep` confirms no `KEEPNEXT_DEBUG`/`eprintln`
remains):

- **SM: 8 distinct fires** (×2 passes): tbl209, tbl231, tbl234, tbl237,
  tbl240, tbl243, tbl250, tbl264 — exactly the 8 the decision table
  predicted, all redundant with the old rule (same advance, same
  outcome). Debug SM render: 100 pp, md5 `8a88b649…` — byte-identical
  to r66.
- **doc2: 12 distinct fires** (×2 passes): tbl44, tbl315/318/321/324,
  and the redundant freq fires tbl280/285/290/295/300/307/312. The
  decision table predicted 13 — tbl46 is absent, as analysed: its
  heading hits the early return (it does not fit by itself at the bottom
  of its page) so the H-branch is never evaluated, and it overflows to
  a fresh page anyway. Debug doc2 render: **107 pp** (was 103), md5
  `8c5704f2b057fe00bb12779b1e27444b` — identical to the release render.
- **POM: 0 fires.** Debug POM render: 48 pp, md5 `1b424195…`,
  unchanged.

## 6. Release build and measurement

Release build: `pgrep` confirmed the VM down immediately before;
`cargo build --release -p wordcraft-cli` finished in 14m 59s; new binary
md5 `c228c719342d6f4427608b0b460faeed` (r66 binary `61e12548…`).

**SM-neutrality: PASS.** SM render `sm-r67.pdf`: 100 pp, md5
`8a88b64936fab55df1294d2c7207666b` — BYTE-IDENTICAL to the r66 render.

**SSIM before → after (r66 → r67): 150 dpi mean 0.9822 → 0.9822 (delta
0.0), min 0.9632 → 0.9632; 300 dpi mean 0.9829 → 0.9829 (delta 0.0), min
0.9659 → 0.9659. Every page delta exactly 0.0. Pages regressing >0.002: 0.
Pages improving >0.002: 0. Ship decision: SHIP — engine is now r67.**

**Doc2 re-measurement (r66 → r67):** pages (Word 107) 103 → **107**;
render md5 `8c5704f2b057fe00bb12779b1e27444b` — identical to the debug
render; Simplified Arabic + Bold embedded, no Noto. The task predicted
106 (3 Likert pages); the measured +4th page is tbl44's heading-alone
page — the decision table predicted it (tbl44 is a decisive H-fire, and
Rule T then advances its table), so 107, not 106, is the correct
expectation. All 4 Likert titles are now alone on their pages
(WC pp 81/85/88/91 vs Word pp 83/86/89/92 — the 2-page offset is the
front-matter gap, see below), and 'فهرس الجداول' is alone on WC p10
(Word p11).

### Pagination accounting — CLOSED EXACTLY (WC 107 vs Word 107 = 0)

- Front matter −2 (WC pp 8–12 vs Word pp 8–14): tbl42 spill +1 (Word's
  table spans pp 9–10, WC's fits on p9 — needs the jc=both wrap
  mechanism; probe still awaiting its Word run, §1), tbl44 second page
  +1 (Word pp 12–13, WC p11 only — same wrap mechanism). The
  'فهرس الجداول' alone page is now closed (WC p10 alone, Word p11 alone).
- Pre-Likert body 0 (WC pp 13–80 = Word pp 15–82, 68 pp each).
- Likert section +2 (WC pp 81–94 vs Word pp 83–94): title-only pages 0
  (WC 4 vs Word 4) + table spans +2 (WC 10 pp vs Word 8 pp — see below).
- Post-Likert body 0 (WC pp 95–107 = Word pp 95–107, 13 pp each).

**Header-only first page — PERSISTS under r67 (lead, not caused by this
rule).** tbl315 and tbl324 (both total exactly 667.395) still carry ONLY
their header row on their first table page (WC p82 / p92: header repeat,
no data rows — verified line by line), then their rows on the next two
pages — 3 pages vs Word's 2. tbl318/321 (totals 728.309/728.398) DO carry
data rows on their first page and span 2 pages like Word. Unexplained
(likely the kept-chain row grouping in `place_table`); it costs +1 page
per table and is now the whole remaining Likert gap — offset exactly by
the two front-matter pages above, so the counts coincide at 107.

## 7. Root causes per SM page (unchanged)

p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font residual
(Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no layout fix). p87
(0.9735) / p88 (0.9740) / p89 (0.9756) — the 6 dropped line-2s;
conjunction stays banked. p12 (0.9723) — dec=+1 CEILs; blk35 unreachable.
p78 (0.9848) — blk191 inseparable R1 FP. p95 (0.9809) — blk272 lost true
DROP. (Render byte-identical, so these are unchanged by construction;
confirmed by the SSIM deltas, all exactly 0.0.)

## 8. What remains / next step

- doc2: WC **107 pp = Word 107 pp in count**, with the shape now
  matching on all 6 isolated headings (4/4 Likert titles alone,
  'الفهرس' alone, 'فهرس الجداول' alone, 'فهرس الأشكال' + table
  together). Remaining shape differences, offsetting exactly: tbl42
  spill +1 and tbl44 second page +1 (both need the jc=both wrap
  mechanism — probe still awaiting its Word run) vs header-only first
  pages on tbl315/324 +2 (new lead: kept-chain row grouping in
  `place_table` — investigate next round).
- Next round (67): (a) run the jc=both probe in Word (separate
  coordinator + user's fresh confirmation) and read it with
  `r64b_readout.py` against `r64c_matrix.json`; (b) investigate the
  header-only first page on tbl315/324.
- Banked, unchanged: R59 refined LTR candidate (684/869 = 78.7%),
  line-2-drop conjunction, [0.037,0.038] carve-out, R54 30.592 lead, R59
  V2b, and now the header-only first-page lead. Correction recorded: the
  single-advance ("heading with the table to one fresh page") variant is
  refuted 5/36 — the sequential form is the rule.

## 9. Host incident

None this round. Fonts verified present at round start and end (SA 2,
Carlito 4, TNR 4, Arial 4); no pip reinstalls needed (PyMuPDF +
scikit-image 0.26.0 intact). VM never touched (`pgrep` empty; VM
confirmed down immediately before the release build). Reference md5s
unchanged at round end (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2
docx 50d2bb09…, doc2 Word PDF fad9e569…, POM docx e7a5bbfa…, POM Word
PDF 9b034af0…).

## Scratch

`~/workspace/r66-scratch/` (NOT committed, per §35): design pass
`r66a_design.py` (+ `r66a_decision.json`, `r66a.out`), doc2 pagination
`r66h_doc2.py` (+ `r66h.out`), measure script `r66y_measure.py`
(+ `r66y.out`), renders `sm-r67.pdf`, `doc2-r67.pdf`, `pom-r67.pdf`,
`sm-r67debug.pdf`, `doc2-r67debug.pdf`, `pom-r67debug.pdf`,
`ssim150-r67.json`, `ssim300-r67.json`, debug logs `sm-debug67.log`,
`doc2-debug67.log`, `pom-debug67.log`, `dpi150/r67/`, `dpi300/r67/`.
