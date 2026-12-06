# Round 62: doc2 anchor dump + render regenerated with Simplified Arabic (drift GONE, pagination closed exactly); szCs fallback fix implemented, §29-tested, SM-neutral, SHIPPED — ENGINE IS NOW r63

**Verdict: SHIP. Engine becomes r63 (commit below).** Two steps, in order.
Step 1 regenerates the doc2 anchor dump + render with real Simplified Arabic
present: the −0.80 pt/row drift is gone (clean pairs mean +0.013, all
per-table means ≤0.04 pt/row) and the pagination accounting closes EXACTLY
(WC 99 vs Word 107 = −8: front matter +4 = heading isolation +2, szCs +2;
body +4 = 4 title-only pages before the Likert tables). Step 2 implements
the `szCs` fallback bug found in Round 61 (381 doc2 Arabic runs rendered at
11 pt in WC vs 16 pt in Word): fallback order run `szCs` > paragraph-style
`szCs` > run `sz` > docDefaults `szCs`, with a §29 test that fails without
the fix. SM-neutrality is proven by byte-identity: the r63 SM render md5 is
`8a88b649…`, identical to the r62 render, and SSIM deltas are exactly 0.0 on
all 100 pages at both dpis — 0 regressions, 0 improvements — so the fix
ships under the ship rule. Doc2 after the fix: 100 pp (was 99; Word 107),
11.0 pt SA spans 379 → 0, tbl44 now spans 2 pp like Word, Likert item wraps
24/24 identical to Word (the R61 k=1 rows are resolved — they were
Noto-width artifacts). Remaining doc2 gap: −7 = heading isolation +2 (front)
+ tbl42 spill +1 + 4 title-only pages (body); tbl42's missing spill is a
new banked lead (WC lays tbl42 wider than Word — item spans overflow the
page edge).

## 1. Step 1 — doc2 anchor dump + render regenerated with Simplified Arabic

### 1.1 Discrepancy found: Round 61 measured the wrong docx

Round 61 measured against `marketing-thesis.docx` (md5
`7861029a6ff70ae8649c9765db330ff9`), not the brief's canonical
`marketing-thesis-final.docx` (md5 `50d2bb09274900857530c5032d95f87f`).
`document.xml` differs only in TOC page-number text runs (+10: x→1,
1→11, 4→14, 8→18, …); styles/settings/fontTable are identical. R61's
pitch analysis therefore transfers, and the final docx matches the Word
PDF's TOC numbers — this also explains R61's unresolved doc2 TOC
mapping (the dump column x-ranges are not page coordinates; observed
page numbers run +10 over the non-final docx values).

### 1.2 Dump reconstruction and validation

The ANCHOR-CELL-capable anchor dump was re-added in
`crates/layout/src/table_flow.rs` `place()` the same way as Round 46 /
Round 58 (temporary, env-gated `WORDCRAFT_ANCHOR_DUMP`, 6-decimal;
saved copy at `~/workspace/r62-scratch/table_flow-dump.rs`). Field
semantics reconstructed and validated, not guessed: `desc` =
`first.text_desc` (font descent; SA 11 pt = 5.258301, Noto 16 pt =
10.144), NOT pitch−asc; `left`/`right` = `Line.left`/`Line.right`;
`rowseq` = `path[1]+1`; `table` = `path[0]`; `row_top` = v−asc; `page`
= `pb.pages.len()` (physical, not printed); shift computed always but
applied only when RTL-gated; `x` = post-translate item x; `valign` =
`CellAlign.valign` Debug or `-`; `align_dy`/`align_h` from
`CellPart.align`; `cell_top` = `CellPart.top`; `cell_end` =
`CellPart.end` or −1. Left/right exact semantics remain cosmetic /
unused downstream (R58 note).

Debug-build validation on SM: render byte-identical to the r62 render
(`8a88b649…`, 100 pp); SM dump 1096 lines, 0/976 old lines missing vs
the original dump reconstructed from
`~/workspace/r58-scratch/sm-dump58.diff`, 60 new keys (120 lines with
the doubling = LTR col-0 cells), all fields agree within 0.0005.

### 1.3 Regenerated doc2 render (r62 binary, SA present)

Render: **99 pp** (was 108 pp Noto), md5
`e3cf5c769d1ce176a963e05668cd8b6c`; embeds SimplifiedArabic + Bold,
NO Noto; debug and release renders byte-identical; 1020 ANCHOR-CELL
lines. Fonts verified present at round start (SA 2, Carlito 4, TNR 4,
Arial 4); VM down (`pgrep` empty) throughout.

### 1.4 Row-pitch drift re-measured — GONE

`r62a_pitch.py` (v6 matcher): rows located 109/141 (R61: 106/141);
clean pairs n=77, **mean +0.013, median +0.018, range
−0.182..+0.168** — the −0.80 pt/row drift is gone. Per-table means all
≤0.04 pt/row: freq tables (275–312, 345) +0.006..+0.038, Likert
(315–324) +0.001..+0.023. tbl42/44 pairs remain matcher-contaminated
by wrap differences. No pitch correction exists to implement — R61's
conclusion is confirmed on a live render: the engine already computes
the SA pitch Word uses.

### 1.5 Pagination accounting — CLOSED EXACTLY (WC 99 vs Word 107 = −8)

Front matter Word +4 = **+2 heading isolation** (Word p8 الفهرس alone,
p11 فهرس الجداول alone — keepNext, engine gap) **+ 2 szCs** (tbl42
spill to p10 +1, tbl44 taller 2 pp vs 1 p +1). Body Word +4 = **4
title-only pages before Likert tables** (Word pp 83/86/89/92, exactly
4 Tm spans each at y 46.32/90.86/130.82 — title at top, table starts
next page). Early body 0 net. Supporting facts: all table titles
carry `keepNext=True`; all docx tables have all rows `cantSplit`;
Likert tables ~700 pt tall vs freq ~330 pt; Word introduction starts
p15 vs WC p11 (the earlier +12 reading was a text-extraction
artifact — Word p15 first line extracts as "ال م قدمة" with spaces).
R61's ~1.7 pp unaccounted gap is resolved: it was built on the Noto
108-pp render.

## 2. Step 2 — the szCs fallback fix (R61 §1.5)

### 2.1 Site and fallback order

Site: `crates/doc/src/resolve.rs` `resolve_char_in` + new helper
`style_sets_size_cs`. Implemented fallback order: **run `szCs` >
paragraph-style `szCs` > run `sz` > docDefaults `szCs`**. The fix
fires only when the direct run has `size_cs=None`, `size=Some(s)`,
and no style in the table / paragraph-style / character-style chain
sets `size_cs` (document defaults explicitly excluded — they always
supply one). Only file changed: `crates/doc/src/resolve.rs` (+49/−1).
The dump code was reverted before the release build (verified: diff
showed only `resolve.rs`).

### 2.2 §29 test

Test `complex_script_size_falls_back_to_the_runs_own_size` added in
`resolve.rs` tests: passes with the fix; verified FAILS without it by
stubbing `style_sets_size_cs` to always return true, then restored
(restoration verified by identical diff stat). `cargo fmt` and `cargo
clippy -p wordcraft-doc --all-targets -- -D warnings` clean.

Full test suites: wordcraft-doc **358 passed, 0 failed**.
wordcraft-layout 934 passed, 3 failed — verified the same 3 fail on
the pristine tree (checked out clean, 0 modified files, no stash used;
backups kept in `~/workspace/r62-scratch/`):
`auto_hyphenation_breaks_long_words` ("no hyphenated lines"),
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language` — pre-existing,
missing craft-i18n language data.

### 2.3 Release build

First attempt killed by SIGTERM at ~896 s (~15 min, 2026-12-06);
retry finished in 12m 40s. New r63 candidate binary md5
`468a3e12d09fb89103786b0a0b0cab27`. `pgrep` confirmed the VM down
immediately before the build.

### 2.4 Host incident 2026-12-06 — contaminated first r63 render, then clean

A VM replacement wiped `/usr/share/fonts` (all four families 0),
PyMuPDF, and scikit-image — likely also the cause of the build
SIGTERM. The first r63 SM render was contaminated (109 pp,
Noto/Liberation substitution; p1 span sizes identical to r62, proving
the reflow was font substitution, not the fix). Diagnosed, then fonts
reinstalled from `~/workspace/fonts/` with md5 verification +
`fc-cache` (SA 2, Carlito 4, TNR 4, Arial 4), PyMuPDF and
scikit-image 0.26.0 reinstalled. Lesson reinforced: Tm cannot detect
an Arial→Liberation fallback — always check the font list AND the
render md5.

### 2.5 SM-neutrality and SSIM — SHIP

Clean re-measurement (`r62h_measure.py`): SM render 100 pp, md5
`8a88b649…` — **BYTE-IDENTICAL to the r62 render (SM-neutrality
confirmed)**. SSIM 150 dpi mean **0.9822 (delta 0.0)**, min 0.9632, 0
regressions >0.002, 0 improvements, every page delta exactly 0.0.
SSIM 300 dpi mean **0.9829 (delta 0.0)**, min 0.9659, 0 regressions.
**Ship decision: SHIP — engine becomes r63.** SM's Normal sets
szCs=22, so the fix should not move SM — and it does not move it at
all, not even by one byte.

### 2.6 Doc2 after the fix

**100 pp** (r62: 99; Word: 107), md5
`a7d3bf1629255c55b5fa8bcaec0a721f`; SA embedded, no Noto; debug
post-fix render byte-identical to release render. SA span sizes:
11.0 pt spans 379 (341 regular + 38 bold) → **0**; 16.0 pt regular
1704→1443, bold 340→342; 20 pt bold 6→7, 22 pt 10→11. Word draws
tbl42 entries at 16.0 pt (Word PDF font name is `Simplified Arabic`
with a space; 235 spans at 16.0 on p9) — the fix matches Word.

Post-fix doc2 dump (1024 lines) + pitch re-measurement
(`r62c_pitch.py`): rows located 118/141 (was 109); same-page pairs 92
(was 83); clean pairs n=81, **mean +0.011, median +0.014, range
−0.182..+0.168** — pitch agreement unchanged. Freq +0.006..+0.038,
Likert +0.001..+0.023. tbl44 mean +2.372 (was +7.044, better); tbl46
newly located (6 pairs) but contaminated (mean +17.709, +53.178
outlier); tbl42 still contaminated (mean +2.953).

Pagination update post-fix (WC 100 vs Word 107 = −7): tbl44 now
spans WC pp 9–10 (was p9), matching Word's 2 pp — one szCs page
materialized. tbl46 now WC p11, Word p14 (located, off +3). tbl42
still WC p8 only (Word pp 9–10) — spill did NOT materialize. Body
offsets shrank by 1 across the board (freq +4→+3, Likert +5..+9 →
+4..+8, end +8→+7). Account now: front matter Word +3 (isolation +2,
tbl42 spill +1, tbl44 0) + body Word +4 (4 title-only pages) = +7 ✓.

### 2.7 tbl42 follow-up — new banked lead: WC lays tbl42 wider than Word

Col-1 cells still 1 line each in r63, pitch still 26.523; v shifted
down ~6–9 pt (heading above grew). Long entries draw at 16.0 pt SA
in WC r63 as single spans x0=92.1, x1=616.5 (524 pt wide, past page
edge 612); Word wraps them within [80.5, 539.5]. WC62 p8 already
overflowed (max x1 615.8) — **new banked lead: WC lays tbl42 wider
than Word (pre-existing table-width difference, not caused by the
fix)**. It explains why tbl42 fits on 1 WC page while Word needs 2.
Next step: investigate tbl42's column widths (gridCol / autofit)
against Word's.

### 2.8 Doc2 before/after (r62 vs r63) — Tm-exact counts

| measure | r62 | r63 |
|---|---|---|
| pages (Word 107) | 99 | 100 |
| rows located / 141 | 109 | 118 |
| same-page pairs | 83 | 92 |
| clean pitch pairs | 77 | 81 |
| clean-pair mean / median | +0.013 / +0.018 | +0.011 / +0.014 |
| clean-pair range | −0.182..+0.168 | −0.182..+0.168 |
| 11.0 pt SA spans | 379 | 0 |
| tbl44 pages (Word 2) | 1 | 2 |

Absolute-y Tm-exact counts, for the record only: r62 36/109 (33.0%)
≤0.06, r63 36/118 (30.5%) ≤0.06; ≤0.12: 38/109 → 38/118. **Not a
valid comparator**: absolute y conflates pagination offsets with
baseline errors — tbl42 r1 sits at −51.96 (r62) / −57.84 (r63) because
Word isolates the heading on its own page, and tbl42 rows flip sign
(+3.7 → −4.65) because WC's tbl42 moved down 6–9 pt under the grown
heading, not because of a baseline error. The pitch-based measures
above are the valid ones (mean diff −6.997 → +0.682, median +0.120 →
+0.050 — both dominated by the same pagination cascade).

## 3. k=1 rows — RESOLVED (SA regeneration, not the fix)

`tm_extract.py` parses Tm operators only (baselines, no x), so the
line counts were done with fitz span bboxes per row band. Method
notes (two counting bugs caught and fixed): (a) row bands must be
grouped by page and sorted by y within the page — sorting by y across
pages mixes p87/p88 rows and inflates counts; (b) the item column is
SA spans with x0>=330 AND x1<=500 — the number columns (x 146–318)
and the row-number digit column (x0≈510, vertically centered
baselines sitting between item lines) poison the count otherwise
(e.g. Word p84 tbl315 r2: the y=218.3 '5' is the row-number digit,
not an item line; tbl315 r5: y=543.1 is the mean/std/weight/direction
cells, not item text).

Result: **24/24 Likert item rows match exactly** — tbl315 4/3/3/2/2,
tbl318 3/4/4/3/3, tbl321 3/3/3/3/4, tbl324 3/3/3/3/2 (WC63 = Word on
every row). The R61 k=1 rows (tbl315 r3/r5, tbl318 r6, tbl324 r5) are
resolved — they were Noto-width artifacts, as R61 suspected. Likert
item-cell line counts are IDENTICAL between WC62 and WC63 dumps (the
fix does not change Likert wraps — those runs already had `szCs`), so
the resolution is due to the SA regeneration in step 1, not the fix.

## 4. Root causes per page (SM — unchanged; render byte-identical, SSIM deltas all 0.0)

| page | SSIM before → after @150 | root cause (unchanged) |
|---|---|---|
| p91 | 0.9632 → 0.9632 | item-cell first lines (Tables 11/12 heading area) + paren-font residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no layout fix); the rule moves 0 lines here |
| p87 | 0.9735 → 0.9735 | 6 dropped line-2s; conjunction stays banked |
| p88 | 0.9740 → 0.9740 | same 6 dropped line-2s |
| p89 | 0.9756 → 0.9756 | same 6 dropped line-2s |
| p12 | 0.9723 → 0.9723 | dec=+1 CEILs; blk35 unreachable |
| p78 | 0.9848 → 0.9848 | blk191 inseparable R1 FP |
| p95 | 0.9809 → 0.9809 | blk272 lost true DROP |

Overall mean 0.9822 @150 dpi / 0.9829 @300 dpi before and after.
SM page count stayed 100 pp. **Pages regressing >0.002: 0. Pages
improving >0.002: 0. Pages with any non-zero delta: 0.** No new
overall SSIM/drift — the SM render is byte-identical to r62.

## 5. What remains / next step

- **tbl42 table-width overflow (new banked lead, §2.7):** WC's tbl42
  item column is ~524 pt wide vs Word's ~459 pt [80.5, 539.5];
  explains the missing tbl42 spill page (+1 of the remaining −7).
- **keepNext heading isolation (engine gap):** +2 front-matter pages
  (Word pp 8, 11) + 4 title-only pages before Likert tables (Word pp
  83/86/89/92) — 6 of the remaining −7 pages. The largest remaining
  doc2 pagination effect.
- Banked, unchanged: R59 refined LTR candidate (684/869 = 78.7%);
  line-2-drop conjunction (n_lines==3 AND vp<0.055); [0.037,0.038]
  no-drop carve-out; R54 30.592 lead; R59 V2b. None ships on current
  evidence.
- Digit text-layer scrambling maps per (document, font-object) are
  forward encoders only; pixels remain the only ground truth.
- The 2026-12-04 daily Command Center log confirmation is STILL
  OUTSTANDING — held per the no-report-between-rounds order; send it
  when 100% is reached or he asks.
- **Next step (Round 63):** investigate the tbl42 table-width
  difference (gridCol widths / autofit vs Word) and/or the keepNext
  heading-isolation gap — together they account for all 7 remaining
  doc2 pages.

## 6. Host, references, and verification

- Host incident 2026-12-06 (§2.4): VM replacement wiped
  `/usr/share/fonts` (all four families), PyMuPDF, scikit-image;
  reinstalled from `~/workspace/fonts/` (md5s verified) + `fc-cache`
  + pip reinstalls. The first r63 SM render was contaminated by the
  wipe and was discarded, not measured.
- VM never touched; `pgrep` empty before every build/render step.
- Reference md5s unchanged at round end: SM docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb`, SM Word PDF
  `bc2d013b38c5b3504a7010d0cf948103`, doc2 docx
  `50d2bb09274900857530c5032d95f87f`, doc2 Word PDF
  `fad9e569e2c6e31bde09d4330a9b6d09`, POM docx
  `e7a5bbfab16f69f42f85b5c1a672509b`, r62 render
  `8a88b64936fab55df1294d2c7207666b` (= r63 render, byte-identical).
- r62 binary md5 `22e09194e299a690d8d68c42524689e8`; r63 binary md5
  `468a3e12d09fb89103786b0a0b0cab27`. r62 doc2 render md5
  `e3cf5c769d1ce176a963e05668cd8b6c` (99 pp); r63 doc2 render md5
  `a7d3bf1629255c55b5fa8bcaec0a721f` (100 pp).
- Fonts present at round end: SA 2, Carlito 4, TNR 4, Arial 4.
- Scratch stays uncommitted in `~/workspace/r62-scratch/` (§35):
  `doc2-dump62.log`, `doc2-r62.pdf`, `doc2-dump63.log`,
  `doc2-r63.pdf`, `sm-r62-debug.pdf`, `sm-r63.pdf`,
  `r62a_pitch.py`/`r62a.out`, `doc2_word_rows62.json`,
  `doc2_pitch_pairs62.json`, `r62c_pitch.py`/`r62c.out`,
  `doc2_word_rows63.json`, `doc2_pitch_pairs63.json`,
  `r62h_measure.py`/`r62h.out`, `ssim150-r63.json`,
  `ssim300-r63.json`, `dpi150/r63/`, `dpi300/r63/`,
  `table_flow-dump.rs`, `resolve-fixed.rs`, `sm-dump62.log`.
- No stray stash; dump code fully reverted (`git status --porcelain
  -- crates/` shows only `M crates/doc/src/resolve.rs`).
