# Fixes round 25: footnote Arabic in the theme font, punctuation stays in the cs font, table bottom border — p19/p21/p91 FIXED

**Round 25 (2026-12-05). Engine r40. Three root causes, all measured. p19
0.9540 → 0.9719, p21 0.9566 → 0.9714, p91 0.9475 → 0.9580. 50 pages improved
>0.002, 0 regressed >0.002. Mean SSIM 0.9756 → 0.9782; min 0.9475 → 0.9580;
ALL 100 pages now ≥0.95 SSIM (99 ≥0.95, 84 ≥0.97). Page count stays 100 pp.**

Reference (unchanged): docx `~/workspace/sm-purchase-analysis/thesis-final-v3.docx`
(282,659 B, md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`); Word 2013 PDF
`thesis-final-v3-gridfix.pdf` (100 pp, md5 `bc2d013b38c5b3504a7010d0cf948103`).
Renders: `fixes-round25/sm-thesis-wordcraft-r40.pdf` (100 pp); metrics
`fixes-round25/metrics.json` / `metrics.csv` (script
`fixes-round25/scripts/compute_metrics.py`, Word renders in `fixes-round22/word/`,
alignment identity 1:1 — both 100 pp, per-page word-match rates confirm it).

## Fix B — footnote Arabic draws in the theme's major font (p19/p21, +36 pages)

**Ground truth (measured with `~/workspace/r25-scratch/fontuse.py`, which
tabulates font use per page from each PDF's font ops):** Word's reference PDF
draws **2,913 Arabic characters in Times New Roman 9.96 pt** — the footnotes —
while WordCraft r39 drew the same 2,913 characters in **Simplified Arabic
10.0 pt**. The footnote Latin in the same runs is Calibri 9.96 in Word
(1,115 chars) and Carlito 10.0 in WordCraft (1,801 chars) — the Latin was
already right (Round 10); only the Arabic face was wrong. Word's TNR+Arabic
appears on exactly 38 pages: 1, 19, 20, 21, 24, 26, 27, 28, 29, 31, 32, 33,
35, 36, 38, 39, 41, 43, 44, 45, 47, 48, 50, 52, 53, 55, 57, 59, 60, 61, 63,
65, 66, 68, 70, 71, 73, 75.

**Root cause:** a footnote run carries `font=Calibri`, `font_cs=Calibri` (no
Arabic in Calibri) and no `w:cs`. Word falls back per script through the
theme: Arabic takes the theme's major font for the script (Times New Roman).
WordCraft fell back through the generic fallback order, whose first Arabic
face is Simplified Arabic. The line height already came from the theme font
(Round 11, `fallback_line_face`); only the drawing face was wrong.

**Fix (`crates/layout/src/para/builder.rs`, `segment_keys`):** new
`SegmentInput.fallback_glyph_face` carrying Round 11's `fallback_line_face`,
and a new arm AFTER the `primary.covers(dc)` arm: a complex-script character
the run's cs font lacks draws in the theme's major font for the script, when
that face covers the character — otherwise the generic fallback below still
runs. The arm fires for complex-script characters only: ASCII punctuation
and digits of the same run stay in the cs font (Word: `.` `(` `)` and digits
in Calibri).

**Measured effect (r40):** footnote Arabic in TNR 10.0: **94 → 2,834 chars**;
Simplified Arabic 10.0 Arabic: **2,913 → 0**. The TNR+Arabic page set in r40
is Word's 38 pages exactly. (Word counts 2,913 footnote TNR chars vs
WordCraft's 2,740 at 10.0 — the 173 difference is a fontmap run-attribution
artifact: Word's garbled ToUnicode and WordCraft's clean text layer split
runs differently around digits/punctuation, so the same characters land in
different run buckets; total Arabic chars are unchanged, 99,068 → 99,208,
and no page lost content — alignment 1:1, match rate 0.887 → 0.888.)
**36 of the 38 pages improved >0.002** — exactly the footnote pages; p1 and
p24 (cstheme, already fixed in Round 24) did not move. p19 +0.0179, p21
+0.0148, p20 +0.0068. Test (§29):
`arabic_in_a_run_whose_complex_font_lacks_it_draws_in_the_themes_major_font`
— fails without the fix, passes with it (verified via `git stash` on
`builder.rs`).

## Fix A — punctuation in an RTL run stays in the complex-script font (p87/p91)

**Ground truth:** Word draws the `%` of a `0.0%` cell and the parentheses of
a `(0.229)` cell in **Arial**, the table run's cs font, while its digits and
the `.` between them draw in **Simplified Arabic**, the run's ascii font.
The Round 14 Latin arm moved every non-complex character to the Latin face,
punctuation included — so WordCraft drew `%`, `(`, `)` in Simplified Arabic.

**Fix (`crates/layout/src/para/builder.rs`, new `latin_face_char`):** the
Round 14 arm now moves a character to the Latin face by its bidi class
(UAX #9): Latin letters (L, non-complex-script) and European numbers (EN)
move; a common separator (`.`, `,`, `:`) moves only between two European
numbers, per rule W4 — it is part of the number there. Every other neutral —
European terminators (`%`, `$`), European separators (`+`, `-`), other
neutrals (parentheses, quotes) — stays in the cs font. Arabic numbers (AN,
U+0660–0669) do NOT move: they are Arabic script, so Word draws them in the
cs font, as the Round 14 arm did. (AN digits do not occur in this thesis, so
this is the script-faithful rule, not a measured case; the previous
attempt's `EN | AN => true` was unmeasured.)

**Measured effect (r40):** p91 +0.0105 together with the bottom-border fix
(the intermediate render with only the face fixes: p91 0.9490, so Fix A
alone contributed +0.0015 there); p87/p88/p89 +0.0035/+0.0037/+0.0037 with
the bottom fix. Test (§29):
`punctuation_in_a_right_to_left_run_stays_in_the_complex_font` ("0.0%" in a
run with font SA / font_cs Inter / rtl) — fails without the fix, passes with
it (verified via `git stash` on `builder.rs`).

## Bottom border — the table's last row draws its bottom rule inside the edge (p91, +14 table pages)

**Ground truth (measured with `~/workspace/r25-scratch/rules40.py`, which
reads rule positions from the raw PDF content streams):** Word's bottom rule
is a filled rect with its **bottom edge on the table's bottom edge** — table
1: [237.62, 238.10], centre 237.86; table 2: [712.06, 712.54], centre 712.30.
WordCraft drew the bottom rule as a centred stroke half a width BELOW the
edge — table 1 centre 238.60 (+0.74), table 2 centre 713.07 (+0.77). The
+0.74 decomposes as +0.5 (rule placed outside instead of inside) + ~0.18
(table height excess, see below) + 0.06 (top-rule offset). All inside rules
matched to +0.00–0.11, and the row pitch matched (Word alternates 23.52/23.40,
WC steady 23.47) — only the bottom rule was off. The flow height is correct
(the body line after table 1 sits only +0.12, not +0.62), so the defect is in
the drawn rule position, not the laid-out height.

**Fix (`crates/layout/src/table.rs`, `finish_table_rows`):** the bottom rule
of the table's **last row only** is drawn at `y1 - half(width)` instead of
`y1 + half(width)` — its ink now spans [bottom − width, bottom]. Inside
borders are unchanged: the row above's bottom rule still coincides with the
row below's top rule (Round 14), so only the last row moves. The condition
is `ri + 1 == nrows`; it is correct in the single-row probe path too
(`only`), where the rows vector still holds all rows.

**Measured effect (r40):** table 1 bottom centre **238.60 → 238.10** (Word
237.86; residual +0.24); table 2 bottom centre **713.07 → 712.57** (Word
712.30; residual +0.27). All inside rules byte-identical to r39. The fix
improved **14 table pages >0.002** (8, 9, 10, 81, 82, 83, 84, 86, 87, 88, 89,
90, 91, 93) on top of the face fixes: p91 0.9490 → 0.9580 (+0.0090 over the
intermediate render), p87 0.9585 → 0.9633 (+0.0048). Test (§29):
`table_bottom_border_ends_on_the_table_bottom_edge` — fails without the fix,
passes with it (verified via `git stash` on `table.rs`).

## The p91 baseline offset: still open

Per-line dy on p91 is a near-constant **+0.08–0.17 pt** (WC below Word) from
the second line on, NOT accumulating; body line pitch is 21.0 pt in both; the
second table's first line resets to ~0, which rules out both a pure per-line
baseline offset and pure top-of-page accumulation. SA's typo line gap is 0
(measured with fontTools: hhea asc 2416 / desc −979 / gap 0; OS/2 typo
2416/−979/0) — the line-gap hypothesis is DEAD for SA body lines. The
table-height excess (~+0.18 pt on table 1: WC 141.32 vs Word 141.14, from the
bottom-border band counted in the last row's height) is real but too small
to explain the body offset, and the body offset appears on table-subsequent
lines too. No font-metric, line-height, or pitch explanation found; the
offset sits at the fontmap measurement noise floor (±0.1 pt). No fix guessed.

## p22: unchanged — root cause still open

p22 SSIM is **0.9595 in both r39 and r40** (0.0000). The fontuse page list
explains why Fix B cannot move it: **p22 has no TNR+Arabic footnotes in
Word** (it is absent from the 38-page list) — so its difference is not the
footnote face. Its root cause has not been measured yet.

## Checks

- `cargo test -p wordcraft-layout --lib`: **925 passed, 3 failed, 2 ignored**
  (the 3 are the pre-existing hyphenation tests — verified identical on the
  clean tree in Round 24; the 1 MB-word timing test, which failed twice under
  parallel-build load, passes alone in 2.26 s and in the final run).
- `cargo test -p wordcraft-doc --lib`: **357 passed, 0 failed**.
- `cargo fmt --all --check`: clean.
- `cargo clippy -p wordcraft-layout --all-targets -- -D warnings`: clean
  (no warnings).
- `cargo xtask layers`: OK, 19 crates, no layering violations.
- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli
  --release` — 17m 25s, binary newer than the last source edit; render 100 pp.
- Reference md5s unchanged after the round (docx `99c2d9b9…`, Word PDF
  `bc2d013b…`); all fonts verified present before the render (SA Regular +
  Bold, Carlito 4 faces, TNR 4 faces).

## Test pollution — the v1 tests broke the suite, the rewrite fixed it

The first version of the two face tests (theme font Times New Roman, run
font Calibri, both added to the process-wide test font database) broke **5
tests suite-wide**: 3 combining-marks tests, the multiple-spacing pagination
test, and the Arabic test itself (which also carried a literal `\t` escaping
bug in its theme passthrough string and a leftover DBG eprintln). Mechanism
(per `crates/layout/src/lib.rs`, the test font db is process-wide and
immutable): `add_font` does not bump the database generation, so faces
another test resolved earlier stay cached as substitutes, and a newly added
face changes fallback resolution for every other test in the process —
Times New Roman covers both U+01F9 and U+0336, so the marks tests' "no face
has both" premise stopped holding. The rewrite (a concurrent worker's fix,
adopted here): theme face **Noto Naskh Arabic** (covers Arabic but neither
U+01F9 nor U+0336, so it is invisible to those tests), run font **Inter**
(bundled, no Arabic). With it the suite is back to the pre-existing 3
failures. Lesson: **no test may add a system font to the global test db
unless the full suite stays at the pre-existing failure count** — the suite,
not the single test, is the guard. A test that needs a script no bundled font
covers (Arabic here) must pick a face that is invisible to the other tests'
premises.

## Incidents

- **Runtime restart killed the first pipeline build mid-way** (after the
  suite, during the release build). The pipeline was re-run; the rebuild took
  17m 25s. The restart also wiped `/usr/share/fonts` again — Simplified
  Arabic, Carlito and Times New Roman were all reinstalled from
  `~/workspace/fonts/` (md5s verified: SA `dd1e2ecd…`, SA Bold `55f991fd…`,
  TNR `01d51f02…` / `a0ca394c…` / `4e082879…` / `325b7ab3…`) + `fc-cache`
  before the re-render. The first r40 render (before the restart) used a
  binary built before the table fix landed — its metrics (mean 0.9775, min
  0.9490, p91 0.9490, p87 0.9585) are superseded by the re-render with the
  full tree; the split is recorded here so the two numbers are not confused.
- **Concurrent work on the same tree:** a second worker rewrote the face
  tests (Noto Naskh version, adopted), ran `cargo fmt`, started its own
  release build, and developed a fourth fix in the same round — a bidi-level
  rule for European terminators (`%`, `$`) in RTL paragraphs
  (`european_terminators_to_paragraph_level` in `crates/layout/src/para/
  bidi.rs`: a bare "0.0%" cell reads "%0.0" in Word, p86-89 Table 7), with its
  own §29 test (`percent_sign_in_a_right_to_left_paragraph_stays_with_its_
  number`). That fix is **NOT in this commit and NOT in the r40 render** —
  it landed in the tree after the r40 binary was built, so it awaits its own
  rebuild + render + measurement. It is preserved verbatim in
  `~/workspace/r25-scratch/sibling-bidi-fix.patch` (the bidi.rs diff) and
  `~/workspace/r25-scratch/sibling-percent-test.txt` (the test), plus the
  full pre-split diff in
  `~/workspace/r25-scratch/round25-full-diff-before-split.patch`; the working
  tree was restored to this round's three fixes before committing. The two
  builds and the test suite contended for ~1.5 CPUs, which is what made the
  1 MB-word timing test fail twice and the builds take 17–20 minutes.
- **The table fix was reverted mid-round by the concurrent worker** (table.rs
  rewritten to HEAD at 05:54:46, during the re-render chain — most likely
  their own stash-based verification sweeping it up). The revert was found
  because the bottom-border test failed in the full suite (rule at
  table_bottom + 1.5 instead of − 1.5); the fix was re-applied byte-identically
  (diff verified) and the test passes again. The r40 render is unaffected —
  it was produced by the 05:50 binary, built while the fix was in the tree
  (bottom rule 238.10 in the PDF proves it).
- The `a_megabyte_long_word_lays_out_quickly` suite failure (15 s threshold)
  is load flakiness, not a code regression: it passes alone in 2.26 s and in
  the final suite run with no parallel build.

## What remains

- **p91 (0.9580, still the worst page):** the +0.08–0.17 pt body baseline
  offset (unexplained, at the measurement noise floor) and the ~+0.18 pt
  table-height excess (last row's bottom-border band counted in its height).
  Next: measure whether the height excess comes from `band_b` in
  `layout_table_rows` and whether Word's last-row height excludes it.
- **p22 (0.9595):** root cause unmeasured — no footnote Arabic there; measure
  what differs element by element.
- **p87 (0.9633), p88 (0.9644), p89 (0.9655):** table pages; the bottom fix
  moved them, the remaining diff is the same body-offset/table-height
  residue as p91.
- **Round-trip (Phase 15)** still unproven. The rayaleflam ligature under
  `ligatures="none"` not separately verified.

## Addendum — Fix C: percent sign at the paragraph level (p86–89) — follow-up, not in commit 26cd10a

This fix landed in the tree after the r40 binary was built (the concurrent
worker's report above preserved it verbatim in
`~/workspace/r25-scratch/sibling-bidi-fix.patch` and
`~/workspace/r25-scratch/sibling-percent-test.txt` and excluded it from
commit 26cd10a to keep that commit to the three fixes). It is implemented,
tested and measured here as the follow-up to Round 25.

**Ground truth:** Word renders a bare "0.0%" cell as "%0.0" (sign left of
digits); WordCraft rendered "0.0%" (sign right). In body text "(53.3%)"
Word and WordCraft agree ('%' left of digits) — the sign embedded in Arabic
text already resolves to the paragraph level (rule N1). Only a paragraph
with no strong text around the number differs: unicode-bidi's W5 makes the
sign a European number (level 2) there. Measured with the crate directly:
"0.0%" RTL → levels [2,2,2,2]; "بعدد (53.3%) من" RTL → the `%` is level 1.
The Table 7 cells carry `<w:bidi w:val="1"/>` (explicit RTL); the reader
parses it, so the paragraph base is RTL in WordCraft too — the divergence
is purely the sign's level, not the paragraph direction. This is also why
Fix A (punctuation in the cs font) regressed p86–89 slightly in the
face-fixes-only render: the wider correct `%` (Liberation Sans 9.82 pt at
11.04, matching Word's Arial 9.81, vs SA 8.84) sat in the wrong place, so
its larger ink over Word's digits read worse. Fix C moves it to the right
place.

**Fix (`crates/layout/src/para/bidi.rs`, new
`european_terminators_to_paragraph_level`, called from `bidi_levels` after
`keep_latin_text_together`):** in a right-to-left paragraph, a level-2 run
with no Latin letter has its European terminators reset to the paragraph
level (1). LTR paragraphs are untouched; a sign inside a Latin run
("50% off") keeps its letters' level. Test (§29):
`percent_sign_in_a_right_to_left_paragraph_stays_with_its_number` (bare
"0.0%" RTL reads "%0.0"; LTR reads "0.0%") — fails without the fix, passes
with it.

**Measured effect, isolated (r41 render `fixes-round25/sm-thesis-wordcraft-r41.pdf`,
fixes 1+2+3, no border fix — measured in `fixes-round25-r41/` so the
committed r40 metrics are untouched; vs the face-fixes-only r40, mean
0.9775):** p86 0.9610 → 0.9712 (+0.0102), p87 0.9585 → 0.9690 (+0.0105),
p88 0.9595 → 0.9695 (+0.0100), p89 0.9607 → 0.9710 (+0.0103); p91, p19,
p21, p22 all +0.0000 (no bare percentages there). **4 pages improved,
0 regressed.** r41 mean SSIM 0.9779, min 0.9490 (p91 — no border fix in
that binary), pages ≥0.97: 86. Against the committed full-tree r40 (mean
0.9782, with the border fix), r41 is +0.0051…+0.0057 on p86–89 and lower
on the 10 table pages the border fix moved (p91 −0.0090, p82 −0.0083, …) —
those are the absent border fix, not a regression from Fix C.

**Combined measurement (all four fixes) — render
`fixes-round25/sm-thesis-wordcraft-r42.pdf`, metrics in
`fixes-round25-r42/` (vs the committed r40, mean 0.9782):** mean SSIM
**0.9786** (+0.0004), median 0.9757, min 0.9580 (p91, unchanged — no bare
percentages there), pixdiff 1.742 → 1.718, pages ≥0.97: 84 → 88, all 100
pages ≥0.95. p86 0.9658 → 0.9760 (+0.0102), p87 0.9633 → 0.9738 (+0.0105),
p88 0.9644 → 0.9743 (+0.0099), p89 0.9655 → 0.9759 (+0.0104); p19, p21,
p22, p91 unchanged. **4 pages improved >0.0005, 0 regressed.** The
face-fixes-only regressions on p86–89 from the intermediate render are
fully reversed: the four pages are now +0.010 above even the committed
full-tree r40. Median |dx| 0.13 pt, |dy| 0.08 pt (unchanged). Page count
stays 100 pp.
