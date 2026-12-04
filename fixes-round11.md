# Fixes round 11 — p22 regression recovered, p56 total-fit attempted and reverted, p7/p100 fixed

Date: 2026-12-04. Reference: Word 2013 SP1 32-bit, SM thesis
`thesis-final-v3.docx` (282,659 B, md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`)
+ its Word 2013 PDF (100 pp, md5 `bc2d013b38c5b3504a7010d0cf948103`).
Both md5s verified unchanged at the end of the round.

## Result (release build, r22)

WordCraft renders the thesis at **100 pp — exactly Word's 100 pp**.
**SSIM mean 0.9492** (r22 release; r19 debug: 0.9458; r17 release: 0.9453;
r16: 0.9431), median 0.9445, min 0.8398 (p56), max 0.9999; pixdiff mean
3.631; bbox median |dx| 0.21 pt, |dy| 0.09 pt; alignment 1:1 on all 100
pages; **99 of 100 pages ≥ 0.90 SSIM** (r19: 98; r17: 97; r16: 95).
**Zero pages regressed > 0.002 vs r19.** Worst pages now: **56 (0.8398)**,
28 (0.9049), 57 (0.9096), 70 (0.9146), 91 (0.9161). Only p56 is below 0.90.
The release r22 metrics are identical to the debug r21 metrics (0 pages
differ by > 0.0001).

| page | r16 | r17 | r19 | r22 (release) | change vs r19 |
|------|-----|-----|-----|-------------|---------------|
| 22 | 0.8977 | 0.9265 | 0.9265 | 0.9265 | 0.0000 |
| 23 | 0.8644 | 0.9427 | 0.9427 | 0.9427 | 0.0000 |
| 56 | 0.8398 | 0.8398 | 0.8398 | 0.8398 | 0.0000 |
| 7 | 0.8922 | 0.8922 | 0.9096 | 0.9172 | +0.0076 |
| 8 | 0.9064 | 0.9064 | 0.9425 | 0.9425 | 0.0000 |
| 9 | 0.9597 | 0.9597 | 0.9597 | 0.9597 | 0.0000 |
| 97 | 0.9038 | 0.9038 | 0.9038 | 0.9911 | +0.0873 |
| 99 | 0.9035 | 0.9035 | 0.9035 | 0.9829 | +0.0794 |
| 100 | 0.8997 | 0.8997 | 0.8997 | 0.9915 | +0.0918 |

## Task 1 — p22 regression: FIXED (r17, release)

### Root cause (proven)
Word p21 holds **13 body lines**; WordCraft r16 held **12** — the 13th line
(«أن هذه الخصائص تؤثر بشكل مباشر وغير مباشر…») spilled to WC p22.
It is the 4th line of the "5 - دراسة إماراتية" paragraph (6 lines; Word
breaks after line 4, WC after line 3); kept-space-after tail is 0, so the
fit test is purely line-bottom vs notes_limit.

Word footnote area p21: top 655.91, bottom 711.91. WC r16: top 642.06,
bottom 711.81 — **WC's footnote area ~13.85 pt taller**, bottoms identical
(bottom-anchored). Footnote LINE COUNTS are the same (docx footnote ids 3
and 4, 2 lines each) — the difference is LINE HEIGHT.

Font proof (pdftohtml -xml on both PDFs): **Word renders footnote Arabic in
Times New Roman 10 pt**; WordCraft in **Simplified Arabic 10 pt**.
FootnoteText style: 10 pt, `w:line="240"` (single), `w:after="160"` (8 pt);
rFonts eastAsia/cs = **Calibri**. Theme (theme1.xml): majorFont Arab =
**Times New Roman**; minorFont Arab = Arial. Metrics: Simplified Arabic
hhea ascent 2416 / descent -979, upem 2048 → **16.58 pt at 10 pt**.
Times New Roman (1825/-443) → **11.07 pt at 10 pt**. Carlito hhea
1950/-550 → 12.21 pt at 10 pt (Latin URL lines match Word's Calibri).

The engine fallback (`script_fallbacks` Arabic headed by Simplified Arabic)
fell back Calibri-lacking-Arabic to Simplified Arabic (16.58 pt/line) while
Word uses TNR (11.07 pt/line). That ~5.5 pt/line × Arabic footnote lines
made WC's footnote area taller and pushed the 13th body line off p21.

### FIT diagnostic proof (debug CLI, since removed)
r16, displayed pg=10, "5- دراسة إماراتية" paragraph: line 3/6 bottom
**629.21**, limit **628.63**, over=true by **0.58 pt**; pbnotes 77.94,
sep 13.43, tail 0.00, line height 39.79 pt (16 pt body, line 360 = 1.5×).
The 0.58 pt overrun is the razor-thin threshold Carlito flipped.
After the fix (debug render): same line bottom 629.21, limit **641.74**,
over=false; pbnotes **64.83** (was 77.94, −13.11 pt); line 4/6 bottom
668.99 over=true, so p21 now holds 4 lines like Word. The next paragraph
on displayed pg=11 still fits lines 0–2 (line 2 bottom 629.21, limit
629.54, margin 0.33 pt) and rejects line 3 — the p23 fix is not disturbed.

### Fix (in `crates/layout/src/para/builder.rs` only)
Line-height-only fix via the round-4/round-8 `line_face` mechanism — glyphs
stay Simplified Arabic (widths/line-breaking preserved; the host cannot draw
TNR Arabic), only line height changes.
`line_face_for(key, sub, primary, theme_line_face, fallback_line_face)`:
complex segment with no complex-script chars → Latin `primary` (Round 8
preserved); complex segment → explicit `theme_line_face` first, else if
`key.face.is_some()` (fallback happened) the `fallback_line_face`, else
None; non-complex → None.
New `theme_slot_face(slot, rc_cs, text)`: theme font for the script of the
run's text, with the run's complex-script bold/italic
(`env.doc.theme_font(slot, script)` → `word::resolve(...).face`).
`theme_line_face` refactored to call it with the run's own
`font_cs_theme_direct` slot.
In `shape_around`: `fallback_line_face =
theme_slot_face(ThemeFont::MajorBidi, &rc_cs, text)` — "Times New Roman"
for Arabic here, resolving on this host to Liberation Serif (exact TNR
metrics, 11.07 pt).
Machinery: `ThemeFonts` / `BIDI_THEME_FALLBACK_FONT = "Times New Roman"` in
`crates/doc/src/theme.rs`; test at theme.rs:151 asserts
`theme_font(MajorBidi, Some("Arab"))` = "Times New Roman".
Unit test at end of builder.rs (`mod tests`):
`a_fallback_complex_segment_takes_the_theme_major_line` — bundled test
faces Inter / Source Serif 4 / Source Sans 3; asserts fallback complex
segment → major face, explicit cstheme wins, no fallback → None, Latin
digits in RTL run → Latin primary (Round 8), non-complex → None. **Proven
to fail without the fix** (logic temporarily reverted, test FAILED, then
fix restored, test passes).

### Measurement (r17, release)
p22 **0.8284 → 0.9265 (+0.0981)**, p23 **0.8644 → 0.9427 (+0.0783)**,
p21 0.9298 → 0.9405 (+0.0107); mean 0.9431 → 0.9453; **zero regressions
> 0.002**; pages ≥ 0.90: 95 → 97; 100 pp.

## Task 2 — p56 total-fit breaker: IMPLEMENTED, MEASURED, REVERTED (no fix kept)

Round 10 proved Word optimises the whole paragraph (total-fit /
Knuth-Plass-like): p56 rejects a 10.9 pt overrun while p13 accepts a
23.2 pt one with identical paragraph properties, so NO per-line gate can
reproduce Word; disabling compat-15 shrink for RTL was measured and
reverted (101 pp, SSIM 0.8703). Compat-14 probe breaks before «وتأتي»
like Word; compat-15 fits it like WordCraft. Word shrinks on 219/671
lines (33%), gaps to 3.85 pt.

Para 275 confirmed in docx: docx para 275 of 860, 2110 chars, 3864 bytes,
pPr `<w:bidi/>`, `w:spacing w:line="360" w:lineRule="auto"`, `jc=both`,
rPr Simplified Arabic sz 32 (16 pt); no tabs, no drawings, no breaks;
single long justified paragraph. «وتأتي» at char 599, byte 1093;
context: «… منبهات خارجية كرؤية إعلان لمنتج معين. وتأتي بعدها مرحلة ال…».

Code studied: `break_lines` (lines.rs:163), `Breaker`, `begin_line` (312),
`close_line` (393), `settle_clusters` (445), `measure` (552), `align`
(638), `next_line` (690), `scan`/`step`/`cluster`/`tab`/`note_break`/`wrap`
(942–1242), `justify_line` (lines.rs:848), `content_end` (822),
`word_widths` (paragraph.rs:814), `next_span`/`first_indent`/`row_left`
(240–310), `space_room` / `shrink_line_spaces` (justify.rs:
`MAX_SPACE_SHRINK = 0.25`, `MAX_WORD_OVERRUN = 0.355`), `line_end_kern`
(1257). Greedy fit test in `cluster()`: `x + advance - auto_space_after -
line_end_kern <= right_edge + shrink + 0.01`, where `shrink =
space_room(space_w, x + advance - auto_space_after - word_from)` when
`shrink_spaces` (Justify + compat ≥ 15) and `shrink_tab`.
`space_room(spaces, word) = (spaces*0.25).min(word.max(0)*0.355)`.

DP design implemented then **fully reverted** (`git checkout --
crates/layout/src/para/lines.rs`): `BreakSnap` (b, content_end,
right_edge, spaces), `Scan.collect`/`snaps`/`stop_at`, collection in
`note_break` via `content_end`, `total_fit_eligible` (Justify +
shrink_spaces + no exclusions/joined/label/drop_cap/displays/hyph_after/
ptabs/tabs/breaks/objects), `total_fit_breaks` (DP over break points,
cost 100|r|³, last line free, Dijkstra/BTreeMap relaxation in ascending
node order, fallback to greedy if a stop is missed), `break_lines_with`.
Cost model first used stretch ratio slack/spaces for both sides; then
corrected to shrink capacity 0.25×spaces (ratio = slack/spaces if
slack≥0 else −slack/(0.25×spaces)) — still not enough.

Probe: JetBrains Mono, 40× "a", 200 pt column — greedy and DP both gave
lines [14,14,12]; DP indistinguishable there. Probe file
`crates/layout/src/tests/total_fit_probe.rs` created, then **deleted**;
`mod total_fit_probe` removed from tests.rs.

**r18 measurement (debug build, DP + p7 floor fix): SSIM mean 0.9294
(down from 0.9453), 37 regressions > 0.005**, only 3 improvements > 0.005
(p7, p8, p70). Worst: p51 0.9466 → 0.8322, p54 0.9279 → 0.8207, p58
0.9293 → 0.8212, p9 0.9597 → 0.8676, p25 0.9474 → 0.8623, p26 0.94 →
0.855, p35 0.9551 → 0.8716. **p56 barely moved: 0.8398 → 0.8408** — and
the «وتأتي» line was IDENTICAL in r17/r18 (Word p55 L22 starts «يمر
المستهلك…», Word p56 L6 starts «وتأتي بعدها…»; both WC renders p56 L4
ends «…وتأتي»). The DP changed breaks on many other paragraphs but not
para 275's critical line.

DP also broke 2 existing layout tests:
`justified_lines_shrink_spaces_in_word_2013_mode` and
`justified_spaces_shrink_a_quarter_at_most_and_by_the_word` (full suite
with DP: 912 passed, 5 failed, 2 ignored — the 3 pre-existing + these 2).
That is why it was reverted rather than tuned further in this round.

Shrink diagnostic (temporary `WC_DEBUG_SHRINK=1` eprintln in `cluster()`,
since removed): 4312 events first, 1989 after filtering to `fits &&
Text` clusters. Max overrun in the whole document **16.53 pt**; many
10–11 pt overruns fitted via shrink. **Round 10's 23.2 pt figure was NOT
reproduced in the shrink log (no 23.x overrun found)** — that figure needs
re-verification before being relied on. Simplified Arabic space advance
5.078 pt at 16 pt (650/2048×16, via fontTools on
`~/workspace/fonts/Simplified-Arabic.ttf`); typical line space_w 50–81 pt
= 10–16 spaces.

Para 275 shrink events (text_len=3867 — 3864 bytes + 3, layout text
length): line c0=0: j=90 overrun 1.77 (space_w 76.17, word 8.98, cap 3.19),
j=176 overrun 5.09, j=177 overrun 9.00; c0=260: j=346 overrun 1.22, j=347
4.53, j=348 8.44; c0=431: 1.59; c0=518: j=602 overrun 1.75 (space_w 66.02,
word 22.34, cap 7.93), j=603 overrun **11.16** (space_w 66.02, word 31.76,
cap 11.27 — razor-thin, cap exceeded by 0.11 pt on the next cluster);
c0=773: 0.39, 4.30, 10.30; c0=859: 1.55, 5.23, 9.13; etc. The pattern
(several clusters of one word each fitting with growing overrun) is the
per-cluster shrink test being re-evaluated as each cluster of the next
word arrives.

**p56 remains UNFIXED.** Open hypotheses: (a) Word's shrink cap for
Arabic differs from the Latin-measured `(spaces×0.25).min(word×0.355)` —
e.g. kashida capacity or a different word-share; (b) a total-fit optimiser
with a correct cost (shrink priced at its true 0.25 capacity, stretch at
1.0, plus a penalty for a line that only fits by shrinking) — the reverted
DP priced shrink wrongly at first and still moved too many other
paragraphs; (c) Word breaks para 275 differently for a reason not yet
measured (e.g. it does not shrink at all on that line). Next step is to
measure Word's actual shrink on Arabic justified lines (synthetic probe)
before re-implementing any breaker, and to guard the two shrink tests.

## Task 3a — p7 (0.8922): FIXED (r19, debug build)

### Root cause (proven, corrected during the round)
p7 is the table of contents. Word p7: 116 words, WC 105, matched 84
(round-10 `analyze_pages.py`). dy ≈ 0.0–0.2 pt everywhere — no vertical
shift; loss is horizontal / content.

The TOC is a TABLE (first `<w:tbl>` in document.xml, 16 tables total):
41 rows, 2 columns, `tblGrid` 1701 + 7654 twips (85.05 + 382.7 pt),
`tblW` 9355 dxa = 467.75 pt fixed (`tblW w:type="dxa" w:w="9355"`,
`tblLayout fixed`), borders single sz 4, `tblLook val 04A0`, header row
grey `D9D9D9`, `cantSplit`, `tblHeader`. Cell paragraphs: `jc right`
(topic) / `jc center` (page number), spacing after/before 40 (2 pt),
11 pt Simplified Arabic (sz 22). Only 1 paragraph in the whole doc has
`<w:tabs>` (para 11, cover) — TOC entries have no tabs and no TOC styles
(TOC1/TOC2/TOC3/TOCHeading not found).

Measured (round-10 bbox + 150-dpi renders): Word page-number column x ≈
158–164 pt; WC ≈ 111–118 pt — **~46.5 pt left shift**. Word header grey
runs at y=225 px (108 pt): (72.5–249.6 pt) and (250.6–539.5 pt) —
boundary ≈ 250 pt. WC: (72.5–156.5) and (157.4–539.0) — boundary ≈
157 pt. Table total width 9355 twips = 467.75 pt, x 72.5–540.25 pt in
both. Vertical-border scan (columns dark in >50% of rows 280–1400 px):
Word p7 borders at 72.0, 250.1, 540.0 pt; WC r17 at 72.0, 157.0,
539.5/540.0 pt.

**First hypothesis (WRONG, implemented then reverted):** floor every
column at `avail/ncols` (468/2 = 234) before scaling to tblW → [177.5,
290.3]. It gave the right numbers for the TOC by coincidence, but it also
moved the lists of tables/figures (tables 1 and 2, same grid/tblW, border
at 157 pt in Word p9) to 249.6 pt — r18 p9 regressed 0.9597 → 0.8676 and
p8's border moved too. The floor test was renamed/replaced.

**True cause:** a fixed table sizes each column by the **widest explicit
cell width in that column across all rows**, not by the grid alone. TOC
rows 35–40 have cell widths 4680/4680 twips = **234 pt each** («الخاتمة —»,
«النتائج 80», «التوصيات 80», «قائمة المراجع 82», «الملاحق —»,
«ملحق الاستبيان 83»); rows 0–34 ask 1701/7654 twips (85.05/382.7).
Maxima [234, 382.7] scaled to tblW 467.75 → **[177.5, 290.3]**, matching
Word's 250.1 pt boundary. Tables 1 (14 rows, list of tables) and 2
(7 rows, list of figures) have **no `<w:tcW>` at all** — they keep the
grid [85.05, 382.7], border at 157 pt, matching Word p9. No `gridSpan`/
`gridBefore`/`vMerge` in the TOC table.

Why the engine missed it: `apply_cell_widths` (table.rs:1744) only looks
at the FIRST row, and only when every row's widths agree with it exactly
— so the 234 pt widths in rows 35–40 were ignored.

Other TOC tables: tables 3–15 are all `jc=center`, `tblW` auto, fixed,
grids e.g. [2835,1701,2268], [397,2608,850×4], [3402,1701,1701,1417,1417]
— those are covered by the round-9 centred-table floor
(`columnWidth[i] = max(gridCol[i], 468/nCols)`), unchanged. TOC tables
0–2 have NO `jc` (align None) and explicit tblW — the round-9 floor does
not apply to them.

### Fix (in `crates/layout/src/table.rs`, `table_frame()`)
Before the `target` scaling, for fixed tables only: loop all rows/cells,
`span()==1` only, take `cell.props.width` (finite, >0) max per
`t.grid_col(ri, ci)`. Columns no cell sizes keep the grid; merged cells do
not size a column; tables with no cell widths at all keep the grid.
Unit test added in `crates/layout/src/tests.rs`:
`fixed_table_with_an_explicit_width_takes_the_widest_cell_in_each_column`
— 3-row fixed table, tblW 467.75, grid [85.05, 382.7], last row asks
[234, 234] → expects [177.48, 290.27] and total 467.75; same grid with no
cell widths → expects [85.05, 382.7]. **Passes with the fix; proven to
fail without it** (stash of table.rs only, test FAILED, stash popped, fix
restored).

### Measurement (r19, debug build)
p7 **0.8922 → 0.9096 (+0.0174)**, p8 **0.9064 → 0.9425 (+0.0361)** (p8 is
the TOC continuation; its border moved 157 → 249.6 pt, matching Word p8),
p9 unchanged 0.9597 (border stays 157 pt, matching Word p9). Mean
0.9453 → 0.9458; zero regressions > 0.002; pages ≥ 0.90: 97 → 98.

## Task 3b — p100 (0.8997): FIXED (r21/r22)

### Root cause (proven)
p100 is the appendix questionnaire (last page). Word p100: 349 words, WC
333, matched 211. dy ≈ 0.0–0.2 pt; dx median **+20.8 pt** on
questionnaire-item lines, dx ≈ 0.0 on heading lines.

Appendix item para 847: its pPr is only `<w:pageBreakBefore w:val="0"/>`
`<w:spacing w:after="80" w:before="0" w:line="276" w:lineRule="auto"/>`
`<w:jc w:val="right"/>` — **NO `w:bidi`, NO pStyle, NO numPr**. Text is
literal: «10- أجد أن الإعلانات عبر وسائل التواصل الاجتماعي مضللة في كثير
من الأحيان. () 1 () 2 () 3 () 4 () 5» in one run, Simplified Arabic 14 pt
(sz 28), `<w:rtl/>` on the run. Paras 845/846 are items «8- …» / «9- …»
with the same pPr. (An earlier note that para 847 had numId 23 was wrong;
numbering.xml numId 23 → abstractNumId 14 exists, but no para on p100
references it.)

Word p100 first line (bbox, right-to-left): '32' x 528.6–540.1, '-'
522.8–528.6, Arabic words 507.4 → 244.0, then the scale fragments — the
item number sits at the line's START (right edge). WC r19 first line:
Arabic at right (528.2–540.0 «دجأ»), scale groups in order 1,2,3,4,5
leftwards, «10-» at 92.5–109.8 (left edge) — WC kept «10-» at the line's
END. (The Word fragments read "32"/"33"/"35" in pdftotext -bbox/-layout:
the docx text literally says "10-"/"11-"/"12-"; the digits are
pdftotext's garbling of the RTL line, not a different numbering — the
item TEXT is identical between Word and WC.)

Probe (decisive): `/tmp/probe-p100.docx` built from para 847 twice
(as-is, and with `<w:bidi/>` added to pPr) — the sectPr regex first
failed because sectPr carries attributes (`<w:sectPr w:rsidR=…>`); fixed
by taking the LAST `<w:sectPr[^>]*>` (the body-level one). Rendered:
without `w:bidi`, «10-» at x92 (LEFT end); with `w:bidi`, «10» at x508,
«-» at x502 (RIGHT, the line's start) — matching Word. So Word reads
these items right to left even though the paragraph carries no `w:bidi`.

### Why the first fix was wrong, and what the right one is
The first fix set `rp.bidi = true` for any paragraph with no explicit
direction whose first strong character is RTL (UAX #9 P2/P3), in
`paragraph_props`. It fixed the probe test, but the full-document render
(r20, debug) **regressed badly**: mean 0.9458 → 0.9416, pages ≥ 0.90:
98 → 92; p99 −0.0868, p9 −0.0863, p5 −0.0750, p7 −0.0440, p8 −0.0436,
p4 −0.0323, p97 −0.0297, p100 −0.0187. It flips 128 paragraphs (64 in
tables, 64 not — cover, front matter, TOC and list tables), and `rp.bidi`
also drives the layout direction (visual indents, line mirroring,
alignment), which Word does NOT take from the first strong character:
Word's layout direction comes from `w:bidi` (absent → LTR). Reverted.

The right fix is narrower: **only the bidi algorithm's base level follows
the first strong character; the layout direction (`rp.bidi`) is untouched.**
Word's paragraph has two direction concepts: the bidi base level (UAX #9
P2/P3 when no direction is set — so "10-" lands at the line's start) and
the layout direction (from `w:bidi` only). For pure-Arabic paragraphs the
base level does not change the text (all levels are 1 either way), so the
cover/TOC/front-matter paragraphs are unaffected; for a paragraph starting
with a Latin number followed by Arabic, the base level decides which end
the number sits at.

### Fix (in `crates/layout/src/para/paragraph.rs` and `bidi.rs`)
- `bidi.rs`: new `first_strong_rtl(text)` — true when the first strong
  character (UAX #9 P2/P3) is right to left.
- `paragraph.rs`: new `bidi_is_explicit(p, env)` — true when the direction
  was set explicitly (direct formatting, the paragraph style chain which
  carries the document defaults, or the table style).
- `layout_para`: `let rtl = rp.bidi || (!bidi_is_explicit(p, env) &&
  first_strong_rtl(&p.text)); let levels = bidi_levels(&p.text, rtl);`
  — the inferred direction feeds only the bidi levels, never `rp.bidi`.
- Unit test in `crates/layout/src/tests/bidi.rs`:
  `a_paragraph_starting_with_arabic_reads_right_to_left_without_w_bidi`
  — "10- أجد أن الإعلانات مضللة", no `w:bidi`, `jc=right` (like the real
  item): the caret after "10" is at the right margin, the "10" cluster is
  the rightmost, and the Arabic carets move left. **Proven to fail without
  the fix** (stash of paragraph.rs + bidi.rs, test FAILED; fix restored,
  test passes). Note for the test: the caret *before* the first character
  of a leading Latin run sits at the run's left edge (correct bidi caret
  behaviour for an LTR run inside an RTL paragraph), so the test asserts
  the caret *after* "10" (offset 2) at the right margin; and the test
  paragraph needs `jc=right` — without it the text block sits at the left
  margin and the "10" is at the block's right edge, not the page's.
- The existing test `latin_text_keeps_its_digits_spaces_and_punctuation_
  in_order` failed with the fix: its rtl=false case built a paragraph with
  no direction set starting with Persian, and expected the Latin text on
  the right — but with no direction set, that paragraph now reads right to
  left (the Latin text sits on the left), which is the Word-correct
  behaviour. The test was updated to set an **explicit** LTR direction
  (`bidi = Some(false)`) for its left-to-right case, preserving its intent
  (testing `keep_latin_text_together` in a genuinely LTR paragraph).

### Measurement (r21 debug, r22 release)
p100 **0.8997 → 0.9915 (+0.0918)**, p99 **0.9035 → 0.9829 (+0.0794)**,
p97 **0.9038 → 0.9911 (+0.0873)**; p5 +0.0264, p10 +0.0229, p3 +0.0118,
p4 +0.0084, p7 +0.0076 (r22: 0.9172); p8, p9, p22, p23, p56 unchanged.
**Zero regressions > 0.003.** Mean 0.9458 → 0.9492; pages ≥ 0.90: 98 →
99; pages ≥ 0.95: 30 → 34. p97/p99/p100 are the appendix questionnaire
pages; p3/p4/p5/p10 are front matter whose paragraphs also start with
Arabic and no explicit direction.

## Checks
- `cargo fmt --all --check`: clean (one reflow of the builder.rs test
  applied during the round).
- `cargo clippy -p wordcraft-layout --all-targets -- -D warnings`: clean.
- `cargo test -p wordcraft-layout --lib`: **915 passed, 3 failed,
  2 ignored** — the 3 failures are the pre-existing hyphenation/proofing
  ones (missing craft-i18n data): `auto_hyphenation_breaks_long_words`,
  `fragmented_hidden_text_lays_out_like_the_visible_text`,
  `hyphenation_and_proofing_follow_each_runs_language` (verified
  pre-existing by `git stash` on clean main `b7c2319` earlier in the
  round). The 2 new tests (builder theme-major line, bidi first-strong)
  pass, and the updated `latin_text_keeps_its_digits…` test passes.
- `cargo xtask layers`: OK, 19 crates, no layering violations.
- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p
  wordcraft-cli --release` (~14 min), binary at
  `target/release/wordcraft-cli`.
- Fonts verified before measuring: Simplified Arabic and Carlito present
  (`fc-list`); a host replacement during the round wiped them once and the
  first debug r18 render came out 109 pp — reinstalled from
  `~/workspace/fonts/` + `fc-cache` and re-rendered to 100 pp.

## Files changed (git diff)
- `crates/layout/src/para/builder.rs` — Task 1: theme-major line face for
  fallback complex segments (+ test).
- `crates/layout/src/para/paragraph.rs` — Task 3b: bidi base from first
  strong character when no direction is set (+ `bidi_is_explicit`).
- `crates/layout/src/para/bidi.rs` — `first_strong_rtl` helper.
- `crates/layout/src/table.rs` — Task 3a: fixed-table columns take the
  widest explicit cell width in each column across all rows.
- `crates/layout/src/tests.rs` — Task 3a unit test.
- `crates/layout/src/tests/bidi.rs` — Task 3b unit test + explicit-LTR
  update to the Latin-text test.
- Measurements: `fixes-round11/` (scripts, word/ renders, wordcraft-r17/
  r18/r19/r20/r21/r22 PNGs, metrics/alignment `-r17`…`-r22`,
  `sm-thesis-wordcraft-r17.pdf`, `sm-thesis-wordcraft-r22.pdf`);
  this report `fixes-round11.md`.

## What remains
- **p56 (0.8398) is the only page below 0.90 and the only remaining
  target from this round.** The total-fit DP was implemented, measured
  (mean 0.9294, 37 regressions) and reverted. Next step, before any new
  breaker: measure Word's actual shrink behaviour on synthetic Arabic
  justified paragraphs (probe the shrink cap for Arabic / kashida), and
  re-verify round 10's 23.2 pt figure (not reproduced in the shrink log;
  max overrun found 16.53 pt). Only then design a total-fit breaker that
  does not move other paragraphs, with the two shrink tests as guards.
- **Phase 15 save round-trip is still not proven** (display matches Word;
  whether a WordCraft-saved file reopens in Word with settings preserved
  is untested).
- Remaining phases after fix rounds converge: Phase 12 benchmark suite,
  Phase 13 metrics, Phase 14 iterate, Phase 15 round-trip, Phase 17
  final delivery.
