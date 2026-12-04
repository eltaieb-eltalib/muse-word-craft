# Round 6 — table-page vertical offset + keepNext heading pagination

Date: 2026-12-04. Render: `fixes-round6/sm-thesis-wordcraft-r10.pdf` (100 pp, 1,318,981 B, Letter).
Reference: Word 2013 SP1 32-bit, SM thesis docx (md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`) +
Word 2013 PDF (md5 `bc2d013b38c5b3504a7010d0cf948103`, 100 pp). Both md5s verified unchanged.
Measurement: Phase 11 method (`fixes-round6/scripts/`, `pdftoppm -gray -r 150`,
`pdftotext -layout` / `-bbox`, `align_seq.py` + `compute_metrics.py`).

## Result

| | r8 (round 5) | r10 (round 6) |
|---|---|---|
| Pages | 100 | **100** (still exactly Word's 100) |
| SSIM mean | 0.9227 | **0.9318** (+0.0091) |
| SSIM median | 0.9421 | **0.9422** |
| SSIM min | 0.6855 (Word 92) | 0.6855 (Word 92, unchanged) |
| SSIM max | 0.9999 | 0.9999 |
| pixdiff mean | 5.16 | **4.50** |
| pct>30 mean | 3.52% | **2.88%** |
| median \|dx\| | 0.22 pt | 0.22 pt |
| median \|dy\| | 0.10 pt | **0.09 pt** |
| Alignment | 1:1 on all 100 | **1:1 on all 100** |

12 pages improved by >0.005 SSIM; 2 regressed by >0.005 (pp 78, 79 — see below).

### Worst 5 pages, before → after

| Word page | r8 | r10 | Δ | Verdict |
|---|---|---|---|---|
| 49 (keepNext heading) | 0.7347 | **0.9238** | +0.189 | **FIXED** — heading now at top of p49 in both |
| 86 (table) | 0.7404 | **0.8402** | +0.100 | improved |
| 87 (table) | 0.7263 | **0.8338** | +0.108 | improved |
| 91 (Cronbach table) | 0.6873 | **0.8140** | +0.127 | improved |
| 92 (correlation note) | 0.6855 | 0.6855 | 0.000 | **NOT fixed** — still the worst page |
| 78 (new) | 0.9499 | 0.7835 | −0.166 | **REGRESSED** (side effect, see below) |
| 90 | 0.8088 | 0.9197 | +0.111 | improved |

New worst 5 (r10): 92 (0.6855), 78 (0.7835), 91 (0.8140), 89 (0.8284), 87 (0.8338).

## Fix A — a table whose rows all can't split is kept whole (table_start_need)

**Root cause (measured).** The −24.9 pt offset on p91 was a caption/table pagination
difference, not a spacing value. Word p90 ends with the intro paragraph; the caption +
Cronbach table are entirely on Word p91. WC p90 held the caption + the table header, the
data rows spilling to p91. The caption's `keepNext` asked the table (via `table_start_need`)
only for its header + the start of its first row (~47 pt), which fit on p90 — so the
caption stayed and the table split. Word requires more: **when every row of a table has
`cantSplit` and the whole table fits on one page, Word keeps the table whole** — the
caption goes over with the whole table. Evidence: all 16 tables in this thesis have
`cantSplit` on every row and are whole on one page in Word (including the 41-row TOC on
p7); the existing caption test's table, whose first row *can* split, is split by Word
(header + 2 lines of the first row on the caption's page).

**Change** (`crates/layout/src/table_flow.rs`, `table_start_need`): if every row has
`cant_split` and the laid-out table's total height fits in the containing section's
`text_height()`, return the whole table height; otherwise keep the old header +
first-row-start behaviour. The existing caption test
(`a_caption_kept_with_a_table_goes_over_with_the_start_of_its_first_row`, splittable
first row) still passes unchanged.

**Effect.** Captions 208/230/233/236/239/242/249 now move with their tables (verified in
the keepNext trace); the correlation caption 254 correctly stays mid-page (fits: 476 +
211 < 720). p91 caption now at y=72.0 in both Word and WC (was −24.9 pt); first 8
Cronbach/correlation row y-values match to ≤0.1 pt.

## Fix B — keepNext counts the kept paragraph's space after (keep_together)

**Root cause (measured, ground truth from a temporary debug trace).** Heading block 145
("سلوك المستهلك في البيئة الرقمية", `keepNext`, 16 pt, line 1.5×): `pb.y=559.4`,
`need=119.4` (heading 39.8 + next paragraph's first 2 lines 79.6), `pb.bottom=682.8`
(720 − 37.2 pt footnote). `pb.y + need = 678.8` fits by **4.0 pt**, so WC kept it at
the bottom of p48; Word moves it to the top of p49. The `need` omitted the heading's
`space_after` (10 pt, Normal style): for a following *table* the gap was `space_after`,
for a following *paragraph* it was 0. `next_first_line` already counts the next
paragraph's `space_before`, so the gap must add only the part of `space_after` that
exceeds it (the gap between two paragraphs is `max(after, before)`, per `merge_gap`).

**Change** (`crates/layout/src/flow.rs`, `keep_together`): `gap` is now
`space_after` before a table, `max(0, space_after − next space_before)` before a
paragraph, 0 otherwise. With it, block 145's need is 129.4 and `pb.y + need = 688.8 >
682.8`, so it moves. Verified: the heading is at y=72.0 on p49 in both Word and WC,
body starts at y=121.8 in both, last lines match at y=678.8.

## Regression: pp 78–79 (heading "أداة البحث", block 186)

The gap fix also moves block 186 ("أداة البحث", `keepNext`, 16 pt, line 1.15×), which
Word keeps at the bottom of p77 (y=620.6). Its numbers (pre-fix trace): `pb.y=620.0`,
`need=91.5`, `pb.bottom=720.0` — fits by 8.5 pt; with the 10 pt gap it exceeds by only
**1.5 pt** (721.5 > 720), while block 145 exceeds by 6.0 pt. So Word's added amount is
between 4 and 8.5 pt, not the full 10 pt space_after — the keepNext threshold needs
refinement (a borderline-precision issue, not a wrong rule). Net effect is still
positive (mean +0.009, 12 pages improved vs 2 regressed), but pp 78 (0.9499 → 0.7835)
and 79 (0.983 → 0.925) are worse. **Next step: refine the keepNext gap/threshold so
block 186 stays while block 145 moves.**

Attempted and **reverted**: using the fit height (`own`) instead of `height` in `need`
fixed 186 (its `own` 26.5 < `height` 30.5, because its leading runs into the margin
with no footnote on the page) but broke 3 caption tests
(`a_caption_kept_with_a_table_counts_its_space_after`,
`a_caption_kept_with_an_unsplittable_row_counts_the_border_below_it`,
`before_word_2013_layout_a_kept_caption_goes_with_the_header_row_only`). `need` must
keep using `height`.

## What remains (worst pages)

- **Word 92 (0.6855, unchanged).** The note after the correlation table sits on p91 in
  WC (y=687.0) but on p92 in Word (y=71.8). The correlation table's rows also drift:
  WC rows sit ~6–19 pt high by the last row (Word 572.9/619.8/666.8 vs WC
  566.4/607.0/647.5) — WC rows are slightly shorter (the 2-line p-value cells). Next:
  correlation-table row heights, then the note's pagination (it follows a table that
  ends near the foot of p91).
- **Word 91 (0.8140).** Same correlation-table row-height drift as above (first 8 row
  y-values match to ≤0.1 pt; the drift accumulates in the correlation table's later
  rows).
- **Word 78/79 (regression).** Refine the keepNext gap/threshold (see above).
- **Word 89 (0.8284), 87 (0.8338), 88 (0.8364).** Table pages with smaller remaining
  offsets.

## Environment incident (not a code regression)

A host runtime restart mid-build wiped `/usr/share/fonts` — Simplified Arabic was gone
(`fc-list` 0 hits) — and the first r9 render came out at **109 pages** (the round-1
baseline, Noto Naskh fallback). Reinstalled from `~/workspace/fonts/Simplified-Arabic.ttf`
(md5 `dd1e2ecd17620c6c80cdc79f20aa1bde`) + `fc-cache`; the re-render is 100 pp. This is
the recurring wipe documented in AGENTS.md: after any host replacement, verify
`fc-list | grep -i simpl` before measuring, or results silently regress.

## Checks

- New regression tests (both verified to **fail without** their fix and **pass with** it,
  via `git stash` of the fix files):
  - `a_caption_kept_with_an_unsplittable_table_goes_over_with_the_whole_table`
    (3-row all-`cantSplit` table; caption must stay on the last row's page).
  - `a_kept_heading_counts_its_space_after` (2-D sweep over filler lines × 1 pt
    space-before steps; heading must stay on its paragraph's page).
- Full layout suite: **910 passed** (908 + 2 new), **3 failed** (pre-existing
  hyphenation/proofing: `auto_hyphenation_breaks_long_words`,
  `fragmented_hidden_text_lays_out_like_the_visible_text`,
  `hyphenation_and_proofing_follow_each_runs_language` — "no hyphenated lines",
  missing craft-i18n data, same 3 as round 5), 2 ignored.
- `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout --all-targets
  -- -D warnings` clean; `cargo xtask layers` clean (19 crates, no violations).
- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli
  --release`, 14m 25s, binary 78,773,640 B.
- Commits: code + tests + this report + measurement (r10 PDF, PNGs, metrics).

## Files

- `crates/layout/src/table_flow.rs` — Fix A (`table_start_need`).
- `crates/layout/src/flow.rs` — Fix B (`keep_together` gap).
- `crates/layout/src/tests.rs` — 2 new regression tests.
- `fixes-round6/` — `sm-thesis-wordcraft-r10.pdf`, `wordcraft/` (100 PNGs),
  `wordcraft-layout.txt`, `wordcraft-bbox.xml`, `metrics.json`, `metrics.csv`,
  `alignment.json`, `word/` (symlink to the shared Word reference renders),
  `word-bbox.xml`, `word-layout.txt`, `scripts/` (Phase 11 scripts).
