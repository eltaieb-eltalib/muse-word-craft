# Round 7 — keepNext threshold refined (pp 78/79 recovered); Word 92 row-height fix investigated and reverted

Date: 2026-12-04. Render: `fixes-round7/sm-thesis-wordcraft-r13.pdf` (100 pp, 1,319,046 B, Letter).
Reference: Word 2013 SP1 32-bit, SM thesis docx (md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`) +
Word 2013 PDF (md5 `bc2d013b38c5b3504a7010d0cf948103`, 100 pp). Both md5s verified unchanged.
Measurement: Phase 11 method (`fixes-round7/scripts/`, `pdftoppm -png -gray -r 150`,
`pdftotext -layout` / `-bbox`, `align_seq.py` + `compute_metrics.py`).

## Result

| | r10 (round 6) | r13 (round 7) |
|---|---|---|
| Pages | 100 | **100** (still exactly Word's 100) |
| SSIM mean | 0.9318 | **0.9341** (+0.0023) |
| SSIM median | 0.9422 | **0.9424** |
| SSIM min | 0.6855 (Word 92) | 0.6855 (Word 92, unchanged) |
| SSIM max | 0.9999 | 0.9999 |
| pixdiff mean | 4.50 | **4.36** |
| pct>30 mean | 2.88% | **2.82%** |
| median \|dx\| | 0.22 pt | 0.22 pt |
| median \|dy\| | 0.09 pt | 0.09 pt |
| Alignment | 1:1 on all 100 | **1:1 on all 100** |

Only 3 pages changed by >0.001 SSIM, all improvements; **0 pages regressed**.

### Worst 5 pages, before → after

| Word page | r10 | r13 | Δ | Verdict |
|---|---|---|---|---|
| 78 ("أداة البحث" heading) | 0.7835 | **0.9499** | +0.166 | **FIXED** — heading back at the bottom of p77 in both |
| 79 | 0.9248 | **0.9828** | +0.058 | **FIXED** — back to its pre-round-6 value (0.983) |
| 77 | 0.9300 | 0.9349 | +0.005 | improved |
| 92 (correlation note) | 0.6855 | 0.6855 | 0.000 | **NOT fixed** — still the worst page (see below) |
| 91 (Cronbach table) | 0.8140 | 0.8140 | 0.000 | unchanged |
| 89 | 0.8284 | 0.8284 | 0.000 | unchanged |
| 87 | 0.8338 | 0.8338 | 0.000 | unchanged |

New worst 5 (r13): 92 (0.6855), 91 (0.8140), 89 (0.8284), 87 (0.8338), 88 (0.8364).

## Fix — keepNext measures its fit by the fit height for a following paragraph (keep_together)

**Root cause (measured).** Round 6's Fix B made `need = height + gap + next_first_line`
for a kept paragraph, where `gap` is the full space after (10 pt). Heading block 186
("أداة البحث", `keepNext`, 16 pt, line 1.15×, space_after 10): `pb.y=620.0`,
`need=91.5` (30.5 + 61.0), `pb.bottom=720.0` — fits by 8.5 pt; with the 10 pt gap it
exceeds by only **1.5 pt**, so WC moved it to p78 while Word keeps it at the bottom of
p77 (y=620.6). Heading block 145 (round 6): fits by 4.0 pt without the gap, exceeds by
6.0 pt with it, and Word moves it. The discriminator is the fit height `own`:
block 186's `own` = 26.5 < `height` 30.5 (its last line's leading runs into the bottom
margin — no footnote on the page, so `free=true`); block 145's `own` = `height` 39.8
(footnote present, `free=false`). Round 6 tried using `own` in `need` globally and it
broke 3 caption tests, because a caption kept with a **table** must measure by its full
height (the table starts below it) — the discriminator is what follows the kept
paragraph, not the paragraph itself.

**Change** (`crates/layout/src/flow.rs`, `keep_together`): when `keep_next` and the next
block is a paragraph, `need` is now based on `own` (the fit height, which lets the
last line's leading run into the margin); when the next block is a table (or anything
else / no next block), `need` is still based on `height`. The keep-lines-only path is
unchanged (`need = height`). The gate already used `own`; only the `need` base changed.
No new test was added: the change is a few lines checkable by reading (§29), and the
existing caption tests plus the heading test (`a_kept_heading_counts_its_space_after`)
already guard the keepNext behaviour — all pass.

**Effect.** Block 186 stays at the bottom of p77 (verified: "أداة البحث" is on p77 in
Word and in r13; it was on p78 in r10). Block 145 still moves to the top of p49
(p49 SSIM unchanged at 0.9238; p77 +0.005). pp 78/79 are fully recovered.

## Word 92 — investigated, root cause confirmed, fix REVERTED (page-count regression)

**Root cause (confirmed, ground truth from a temporary engine debug print).**
The correlation table (body block 255) has 9 rows, all `cantSplit`. Rendering the
thesis with the pre-fix CLI and printing row heights from `finish_table_rows` gave
`[23.47, 23.47, 17.05, 23.47, 17.05, 23.47, 17.05, 23.47, 17.55]` — header and
coefficient rows 23.47 pt (correct), p-value rows **17.05 pt (6.45 pt too short)**,
last row 17.55 (+0.5 bottom border band). Word sizes every row 23.5 pt. The p-value
runs carry `w:rFonts w:ascii="Simplified Arabic" w:hAnsi="Simplified Arabic"` with
**no `w:cs`**, plus `<w:rtl/>`. Word picks a character's font by its script, not by
the run's direction: the Latin digits get the run's Latin font (Simplified Arabic,
tall). WordCraft's `ResolvedChar::uses_complex` returns true for Latin digits in an
RTL run (`self.rtl || ...`), so the builder used the complex ResolvedChar whose
`font_cs` resolved to the Normal style's cs font (**Arial**) — `ResolvedChar::from`
only falls back to the run's ascii font when `c.font_cs` is None, but here it is
`Some("Arial")` from the style. So the Latin digits got Arial's line height (short)
while Word sizes them by Simplified Arabic (tall). The docx reader sets `c.font` /
`c.font_cs` correctly; the bug is in the layout engine's per-character complex
determination, not the reader.

**Fix attempted (then reverted).** In `crates/layout/src/para/builder.rs` the segmenter
narrowed the per-character `complex` flag to `rc.cs || is_complex_script(dc)` (excluding
the run's `rtl` direction), so Latin characters in an RTL run used the run's Latin
font. A regression test (`latin_text_in_a_right_to_left_run_uses_the_latin_font_for_its_line_height`,
3-row × 5-col table, Inter as the distinguishable complex-script font) verified it
**failed without the fix** (Arabic row 23.47 pt, Latin p-value row 17.81 pt) and **passed
with it**. The layout suite passed (911 passed, same 3 pre-existing hyphenation failures).

**Why it was reverted.** The fix changes the font — hence the advance widths and line
breaking — for *every* Latin character in an RTL run throughout the document, not just
the correlation table. Re-rendering with it gave **102 pages** (r12, with the font
confirmed installed), a +2-page regression; the drift started at Word p7 (front matter)
and accumulated ~1 extra page every ~8–9 pages. The correlation pages themselves did
not improve in that render (Word 91: 0.8140 → 0.7193, 87: 0.8338 → 0.7069, 89: 0.8284 →
0.7207 — worse, because the pagination shifted). So the fix is too broad: the line
height must come from the run's Latin font, but the drawing font (and therefore the
line breaking) must not change document-wide. The builder change, its regression test,
and the r12 render were all reverted; only the keepNext fix is committed. The r12 PDF
is kept in `fixes-round7/` as evidence of the regression, not as a deliverable.

**Next step (round 8).** A line-height-only fix: keep the Latin characters' drawing face
(the complex-script font, preserving widths and line breaking) but measure the line's
height from the run's Latin font — e.g. via the existing `line_face` mechanism in the
builder's `style()` (which already separates line-height face from drawing face for
`w:cstheme` runs). The reverted regression test documents the expected behaviour
(Arabic row and Latin p-value row within 0.5 pt); it should be re-added with that fix.

## What remains (worst pages)

- **Word 92 (0.6855, unchanged).** The note after the correlation table ("ملاحظة: القيم
  بين الأقواس هي مستوى الدلالة…") sits on p91 in WC but on p92 in Word (y=71.8). The
  correlation table's rows drift ~6–19 pt high by the last row (Word 572.9/619.8/666.8
  vs WC 566.4/607.0/647.5). Next: the line-height-only fix above, then the note's
  pagination (it follows a table that ends near the foot of p91).
- **Word 91 (0.8140), 89 (0.8284), 87 (0.8338), 88 (0.8364).** Same correlation-table
  row-height drift as above.

## Environment incident (not a code regression)

A host replacement wiped `/usr/share/fonts` again — Simplified Arabic was gone
(`fc-list` 0 hits) when the r12 measurement was being set up, and the first r12
render came out at **111 pages** (Noto Naskh fallback + the reverted fix's +2).
Reinstalled from `~/workspace/fonts/Simplified-Arabic.ttf`
(md5 `dd1e2ecd17620c6c80cdc79f20aa1bde`) + `fc-cache`; the re-render with the font
present is 102 pp (fix regression) and the keepNext-only re-render is 100 pp. This
is the recurring wipe documented in AGENTS.md: after any host replacement, verify
`fc-list | grep -i simpl` before measuring, or results silently regress. (The
font had been verified present before the CLI rebuild; the wipe happened during it.)

## Checks

- Full layout suite: **910 passed** (911 in the interim run minus the reverted
  regression test), **3 failed** (pre-existing hyphenation/proofing:
  `auto_hyphenation_breaks_long_words`,
  `fragmented_hidden_text_lays_out_like_the_visible_text`,
  `hyphenation_and_proofing_follow_each_runs_language` — missing craft-i18n
  data, same 3 as rounds 5–6), 2 ignored. The 3 caption tests and the heading
  test pass.
- `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout --all-targets
  -- -D warnings` clean.
- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli
  --release`, 14m 12s, binary 78,773,624 B.
- Commits: code + this report + measurement (r13 PDF, PNGs, metrics).

## Files

- `crates/layout/src/flow.rs` — keepNext `need` base (`own` for a following paragraph,
  `height` for a following table).
- `fixes-round7/` — `sm-thesis-wordcraft-r13.pdf` (100 pp, the round-7 render),
  `sm-thesis-wordcraft-r12.pdf` (102 pp, reverted builder fix — evidence only),
  `sm-thesis-wordcraft-r11.pdf` (pre-fix render with the temporary debug print),
  `debug-rows.log` (pre-fix row heights `[23.47, 23.47, 17.05, …]`),
  `wordcraft/` (100 PNGs from r13), `wordcraft-layout.txt`, `wordcraft-bbox.xml`,
  `metrics.json`, `metrics.csv`, `alignment.json`, `word/` (Word reference renders),
  `word-bbox.xml`, `word-layout.txt`, `scripts/` (Phase 11 scripts).
