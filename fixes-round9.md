# Round 9 — Centred fixed auto-width tables floor columns at an equal share

Date: 2026-12-04. Render: `fixes-round9/sm-thesis-wordcraft-r15.pdf` (100 pp, 1,341,756 B, Letter).
Reference: Word 2013 PDF (md5 `bc2d013b38c5b3504a7010d0cf948103`, 100 pp) and SM thesis docx
(md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`). Both md5s verified unchanged.
Measurement: Phase 11 method (`fixes-round9/scripts/`, `pdftoppm -png -gray -r 150`,
`pdftotext -layout` / `-bbox`, `align_seq.py` + `compute_metrics.py`).

## Result

- **Page count stays 100 pp; alignment 1:1 on all 100 pages.**
- **SSIM mean 0.9376 (r14) → 0.9437 (r15), median 0.9424 → 0.9434, min 0.8316 → 0.8398.**
- **Pages ≥0.90 SSIM: 90 → 95. 11 pages improved >0.005, 0 pages regressed.**
- p91: 0.8533 → **0.9161** (+0.0628). p89: 0.8316 → **0.9286** (+0.0970).
  p87: 0.8368 → **0.9346** (+0.0978). p88: 0.8395 → **0.9375** (+0.0980).
  p86: 0.8435 → **0.9349** (+0.0914). p84: 0.9083 → 0.9480. p82: 0.9101 → 0.9413.
  p90: 0.9199 → 0.9480. p93: 0.9353 → 0.9627. p83: 0.9444 → 0.9625.
  p81: 0.9456 → 0.9588. p92 unchanged at 0.9417 (the round-8 fix holds).
- Worst pages now: 56 (0.8398), 23 (0.8399), 7 (0.8922), 22 (0.8977), 100 (0.8997).
  pp 56/23 are unchanged body-text pages — see "What remains".
- Layout suite: **912 passed, 3 failed** — the 3 failures are the same pre-existing
  hyphenation/proofing ones (missing craft-i18n data), unchanged from round 8.
  Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli
  --release`, 14m 09s, binary 78,777,720 B.

## The brief's premise was wrong — and the real cause was bigger

The round-9 brief asked to fix a "5 pt intra-row baseline offset for Latin digits in
RTL table cells" on p91. That offset is **not real in pixels — it is a
`pdftotext -bbox` measurement artifact**, proven before any code was written:

- Pixel ink measurements on p91 (150 dpi renders): correlation row 1 Arabic label ink
  top=529.44/bottom=540.00 and digits ink top=530.88/bottom=538.08 in **both** Word
  and WordCraft r14, identical to the pixel (0.48 pt). Cronbach row 1 identical too.
- Baselines computed from bbox + font metrics coincide exactly: correlation row 1
  baseline 538.91 pt in both; Cronbach row 1 baseline 134.92 pt in both.
- Mechanism: poppler reports a word's bbox as baseline ± the font's declared
  ascent/descent from the PDF FontDescriptor (OS/2 typo metrics for WordCraft's
  Liberation Sans: ascent 8.01 pt; hhea/typo for Simplified Arabic: 12.98 pt) — the
  12.98 − 8.01 = 4.97 pt difference IS the "5 pt offset". Word draws the digits in
  Simplified Arabic (pdftohtml: same font/size/top as the Arabic label); WordCraft
  draws them in Liberation Sans (Arial substitute, per `uses_complex` for Latin
  digits in RTL runs). Same baseline, different declared ascent.
- Digit advances differ (Simplified Arabic digits 5.78 pt vs Liberation Sans 6.12 pt,
  +0.34 pt/digit) — a real but small shape/width difference, not a baseline offset.
- Side finding: pdftotext mis-extracts the Word PDF's digits through a shifted cmap
  (docx "0.227" appears as "2.557", diagonal "1" as "3") — the Word PDF genuinely
  contains the docx values (r=2.557 is impossible for a Pearson correlation); the docx
  correlation table (table 14) verified: row 1 = 1, 0.227, 0.177, 0.168; p-values
  (0.229), (0.350), (0.374).

**The real finding: Word renders auto-width fixed-layout tables WIDER than their grid
— WordCraft rendered them at the grid width. That is what limited pp 87/88/89/91.**

## Root cause: the equal-share column floor

Rule, validated exactly on 5 tables via vertical-border detection on the renders:

**columnWidth[i] = max(gridCol[i], textWidth / nCols)**, where textWidth = 468 pt
(Letter, 1" margins). All fit to within ~0.3 pt (border-detection error):

| table | grid (pt) | Word renders (pt) | total |
|---|---|---|---|
| 3 (gender, p82) | [141.75, 85.05, 113.4] | [156.0, 156.0, 156.0] = 468/3 | 468.0 |
| 13 (Cronbach, p91) | [226.75, 85.05, 113.4] | [226.5, 156.0, 156.0] | 538.5 |
| 12 (means, p90) | [170.1, 85.05, 85.05, 70.85, 70.85] | [169.9, 93.6, 93.6, 93.6, 93.6] | 544.3 |
| 14 (correlation, p91) | [99.2, 85.05×4] | [99.4, 93.6, 93.6, 93.6, 93.6] | 473.8 |
| 8–11 (Likert, p89) | [19.85, 130.4, 42.5×5, 34.0, 53.85] | [51.8, 130.6, 51.8, 52.3, 51.9, 51.8, 52.3, 51.9, 53.7] | 548.1 |

Grey header shading (D9D9D9) is rendered by both — the diff is the table WIDTH, not
missing shading: Word p91 header grey spans x 36.5–575.0, WC r14 only 93.1–518.4.
Tables 0–2 (index/TOC) have EXPLICIT tblW dxa 9355 (= 467.75 pt) and must NOT be
floored; tables 3–15 are tblW auto + tblLayout fixed. Section margins are 1440 twips
= 72 pt all sides; page Letter 612×792.

Pixel confirmation after the fix: p91 grey header extent is now **identical** —
Word 37.0–574.6 pt, WC r15 37.0–574.6 pt (width 537.6 pt); r14 was 93.1–518.4.

## The fix

`crates/layout/src/table.rs`, `table_frame`, after the `target` handling: when
`target.is_none() && t.props.fixed && matches!(t.props.align, Some(Align::Center))
&& avail > 0.0` and no cell carries a percentage width, each grid column is floored
at `avail / ncols` (`grid.iter_mut().for_each(|w| *w = w.max(share))`, then `total`
recomputed). Explicit-width tables keep the `target` branch; non-fixed (autofit)
tables are untouched.

**Scope — why centred only.** The first version floored every fixed auto-width table
and broke 5 existing tests (suite 911 passed / 3 failed → 907 / 8). The blanket floor
contradicts a Word measurement: `percentage_cell_widths_size_the_columns_whichever_rows_ask`
is Word-measured — "a fixed table without a width of its own keeps its grid's
460.3 pt" — and that table is NOT centred. All 16 thesis tables are centred, all 5
failing tests are non-centred, so the floor is scoped to centred tables, and to
tables without percentage cell widths (percentages size the columns exactly, per
that same Word-measured test). The 5 tests pass again with the scoped fix.

Regression test `fixed_auto_width_table_floors_columns_at_an_equal_share`
(`crates/layout/src/tests.rs`, after the round-8 test): a 1×3 centred fixed auto-width
table, grid [100, 100, 200] with matching cell widths, asserts Cell rect widths
[156, 156, 200] (±0.5) — and asserts the same table left-aligned keeps [100, 100,
200]. Verified both ways: passes with the fix; FAILS without it (via
`git stash push crates/layout/src/table.rs`, then stash popped, both changes restored).
`cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout --all-targets
-- -D warnings` clean.

## What remains

- **p56 (0.8398) — horizontal drift in body text.** dy = 0 for all 174 matched words
  (vertical alignment perfect), but dx grows monotonically down the page: line bands
  at Word-y 70/110 dx≈0, then 14, 42, 53, 81, 96, 84, 94, 98, 99, 110, 112, 115 pt
  (peak ~y 550), falling to 104, 84, 81; the page number (y 740) is at dx=0. A long
  justified body paragraph (consumer decision process, "مرحلة تقييم ما بعد الشراء")
  drifts horizontally while staying vertically aligned. The paragraph is plain
  justified body text (`w:jc="both"`, `w:line="240"`, no indent, Simplified Arabic
  16 pt) — not an indent issue. Round-10 lead: find why a justified RTL paragraph's
  words drift right in WordCraft while the lines stay on the same baselines.
- **p23 (0.8399) — body block shifted down ~40 pt.** The body block (Word-y 72–410,
  94 matched words) is uniformly +40 pt in WC; the Latin footnote/reference band at
  the bottom (Word-y 645–736, "Social Media Influencers' Impact on Consumer…") is at
  dy=0. Extra ~40 pt at the top of the page in WC while the footnote stays fixed.
  Round-10 lead: spacing suppressed at a page top in Word but applied in WC, or a
  keep/space issue at the p22→p23 boundary.
- p7 (0.8922), p22 (0.8977), p100 (0.8997) are the next-worst after 56/23.
- The 5 pt "baseline offset" needs no fix — it is a measurement artifact (above).
  The digit-advance difference (Simplified Arabic 5.78 pt vs Liberation Sans 6.12 pt)
  is a real but small shape difference, not a baseline issue.
- Not yet proven: the save round-trip (Phase 15) — display matches Word, but whether
  a WordCraft-saved file reopens in Word with its settings preserved is untested.

## Commits

- Code + regression test + this report + measurement (r15 PDF, PNGs, metrics).
  (Commit hash recorded by the coordinator on push.)
- `fixes-round9/` — `sm-thesis-wordcraft-r15.pdf` (100 pp, the round-9 render),
  `word/` reference renders + `word-layout.txt` + `word-bbox.xml` reused (reference
  PDF unchanged), `wordcraft/` r15 renders, `wordcraft-layout.txt`,
  `wordcraft-bbox.xml`, `metrics.json` / `metrics.csv`, `alignment.json`,
  `scripts/` (copied from round 8), `build.log`.
