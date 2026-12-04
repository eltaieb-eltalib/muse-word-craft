# Round 3 — Line/page breaking at the two remaining boundaries + table geometry

**Verdict: the +2 gap did NOT close in this round. No engine code was changed.**
WordCraft still renders the SM thesis at **102 pp vs Word's 100 pp (SSIM mean 0.8450, r5)**.
The two spills were root-caused precisely by measurement, and both need work that is
*not* a small layout fix: the cover needs **Phase 10 theme-font plumbing**
(`w:cstheme` → Times New Roman for line height), and Ch2/tables need
**Arabic shaping-width fidelity** (WC's Arabic measures ~2.6% wider than Word's
Uniscribe for the same font). This report documents every measurement so the
Phase 10 / shaping work can proceed directly. No metric is invented; every
number below was measured from the Word 2013 reference PDF and the r5 render.

Reference files verified unchanged at the end of this round:
- docx md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF md5
  `bc2d013b38c5b3504a7010d0cf948103` (both match the recorded values).
- Simplified Arabic installed (`/usr/share/fonts/truetype/simplified-arabic/simpo.ttf`,
  124,628 B, v5.92 — same size as the VM copy) and `fc-list` confirms it.

## 1. Cover spill — the year "2026م" (root cause: theme font for line height)

### Measured (three independent methods agree: layout txt, bbox word lists, pdftotext on r5)

Word p1 is complete **including** the year (15 lines, 56 words; year line
y0=701.83, y1=717.37 — only 2.63 pt of room left in the 72–720 pt text area).
WC p1 ends at the supervisor (14 lines, 51 words); the year "2026م" is alone
on WC p2 (1 word, y≈113). WC is ~27 pt too tall by the supervisor line.

Per-line box heights (Word vs WC, pt) and pitches:

| line | Word box | WC box | Word pitch→next | WC pitch→next | diff |
|---|---|---|---|---|---|
| L0 Basmala (24pt) | 26.57 | 39.79 | 36.62 | 49.79 | **+13.17** |
| L1 University (20pt) | 33.33 | 33.15 | 43.32 | 43.15 | −0.17 |
| L2 College (20pt) | 33.33 | 33.15 | 43.20 | 43.15 | −0.05 |
| L3 Dept (20pt) | 33.33 | 33.15 | 43.60 | 43.15 | −0.45 |
| L4 بحث بعنوان: (16pt) | 26.5 | 26.5 | 36.35 | 36.52 | +0.17 |
| L5–L7 Title (36pt, 3 lines) | 59.9 | 59.7 | 59.76/60.02 | 59.68 | ~0 |
| L8–L9 من متطلبات (24pt) | 39.8 | 39.8 | 39.84 | 39.79 | −0.05 |
| L10 إعداد الطالبة: (16pt) | 17.7 | 26.5 | 27.70 | 36.52 | **+8.82** |
| L11 student (16pt) | 26.5 | 26.5 | 37.25 | 36.52 | −0.73 |
| L12 إشراف: (16pt) | 17.7 | 26.5 | 27.79 | 36.52 | **+8.73** |
| L13 supervisor (16pt) | 26.5 | 26.5 | 53.12 (→year) | — (year on p2) | — |
| L14 year (14pt) | 15.5 | 23.2 (on p2) | — | — | — |

Only three lines differ, and all three differ by the **same ratio**:
Word uses **Times New Roman metrics (1.107×)** where WC uses
**Simplified Arabic metrics (1.658×)**.

- Basmala 24pt: Word 26.57 = TNR (1825+443)/2048×24 = **26.578 (exact, diff 0.008)**;
  WC 39.79 = SimpArab (2416+979)/2048×24 = 39.785.
- إعداد الطالبة: / إشراف: 16pt: Word 17.7 = TNR 1.107×16 = 17.72;
  WC 26.5 = SimpArab 1.658×16 = 26.52.
- All other cover lines match (both use Simplified Arabic metrics).

Excess: Basmala +13.17 + p7 +8.82 + p9 +8.73 = **+30.7 pt** (cover excess ≈27 pt).
Fixing these three line heights would pull the year back onto p1 and close the
cover spill (1 page).

### Why Word uses Times New Roman for exactly these three paragraphs

The theme's `majorBidi` font for script `Arab` is **Times New Roman**
(`word/theme/theme1.xml`: `<a:font script="Arab" typeface="Times New Roman"/>`).
The three differing paragraphs are exactly the ones whose **runs carry
`w:cstheme="majorBidi"`**; the matching paragraphs' runs carry only an explicit
`w:cs="Simplified Arabic"` (no `cstheme`).

| para | runs' rFonts | Word line-height font |
|---|---|---|
| p0 Basmala | runs 0–3 `cstheme` only; run 4 `cs`=SimpArab **+** `cstheme` | TNR |
| p7 إعداد الطالبة: | run 0,1 `cs`=SimpArab **+** `cstheme`; run 2 `cstheme` only | TNR |
| p9 إشراف: | run 0 `cs`=SimpArab **+** `cstheme` | TNR |
| p1 University | run 0 `cs`=SimpArab, **no** `cstheme` | SimpArab |
| p6 من متطلبات | runs `cs`=SimpArab, **no** `cstheme` | SimpArab |
| p10 supervisor | runs `cs`=SimpArab, **no** `cstheme` (mark alone has `cstheme`) | SimpArab |
| p4/p5/p8 | runs `cs`=SimpArab, **no** `cstheme` | SimpArab |

Rule (measured): **when a text run carries `cstheme`, Word resolves the
line-height font through the theme (majorBidi → Times New Roman for Arabic),
overriding the explicit `cs` font. When a run carries only an explicit `cs`,
Word uses that font.** The paragraph *mark's* `cstheme` alone does not change
it (p10's mark has `cstheme` but its runs do not, and Word uses SimpArab).
Only **8 of 314 paragraphs** carry `cstheme` (p0, p7, p9, p10, p11, p98, p99,
p100) — a small, targeted fix surface.

craft-libs already parses `cstheme` into `font_cs_theme` (`crates/docx/src/read/props.rs:284`)
and its comment states the fact explicitly: *"Word resolves them (over the named
fonts) when it lays the text out."* It also already has the resolver
(`bidi_theme_font`: theme per-script font, else theme `a:cs`, else Times New
Roman). **But** the resolved name is not exposed: `font_cs` is set from the
explicit `w:cs` only ("A `w:cstheme` font is left to inherit: the theme's
per-script fonts aren't read"), and the theme itself is not in
craft-wordmodel's `Document` (no theme field; `settings` only). wordcraft-doc's
`CharProps` has `font_cs` but **no `font_cs_theme` field**, and
`crates/docx/src/model_bridge.rs` carries no theme. So the fix needs Phase 10
plumbing: carry `font_cs_theme` through the bridge, resolve it through the
theme (majorBidi → per-script font), and use the resolved font for **line
height only** (glyphs stay in the explicit `cs` font — Times New Roman has no
Arabic glyphs). Do **not** hardcode "Times New Roman": the theme could name a
different font for Arabic.

### Ruled out for the cover (all tested, all negative)

- **Mixed-size runs are NOT the cause.** A cover-only docx built from the exact
  thesis paragraphs (`/tmp/cover-exact.docx`) and one with the Basmala
  normalised to a single 24pt run (`/tmp/cover-cleanbasmala.docx`) give
  **identical** results in WC: Basmala box 39.79, pitch 49.79, year spills
  (3 pages for the cover-only doc). The mixed runs change nothing.
- **Minimal clean docx does NOT reproduce it.** A python-docx Basmala (24pt)
  renders with box 18.23 / pitch 30.97 in WC — different document defaults
  (`line=276` default vs the thesis's explicit `line=240`), so minimal-doc
  tests are not a valid isolation for this. The cover-exact docx (same styles,
  defaults, exact paragraph XML) is the valid isolation, and it reproduces
  the 39.79 exactly.
- **The ":" is NOT a separate line.** Early in this round the bbox grouping made
  it look as if WC split "إعداد الطالبة:" into two lines ("إعداد الطالبة" +
  ":" alone). WC's own layout dump (`fixes-round2/wordcraft-layout.txt:15`)
  shows it as **one line** ("إعداد الطالبة:"). The ":" glyph is short
  (ink 15.0 pt vs 26.5 pt for the Arabic), so its bbox top sits 7.23 pt lower
  and pdftotext groups it separately — a grouping artefact, not a line break.
  The real p7 excess is the line height (26.5 vs 17.7, +8.8), same theme cause.
- **Font file is not the cause.** The Linux `simpo.ttf` is 124,628 B, v5.92 —
  the same size as the VM copy. All Simplified Arabic metrics (hhea, OS/2
  typo, win) agree at 2416/−979, lineGap 0 → 39.79 pt at 24pt in every metric
  set. Word cannot be using Simplified Arabic metrics for the Basmala (26.57).

## 2. Chapter 2 split — Word p42 → WC [43, 44] (root cause: shaping width)

- Word p42: 16 content lines, mean **13.44 words/line**; WC p43: 16 content
  lines, mean **12.19 words/line**. WC fits ~9% fewer words per line, so it
  needs more lines for the same text — the Ch2 drift. Pitches match
  (39.79 both; Ch2 body uses `line=360`, i.e. 1.5×, and 1.5×26.52 = 39.78).
- One anomaly: WC p43's first pitch (L0→L1) is **49.79** vs 39.79 for every
  other pitch on the page and 39.84 in Word — a single extra **10.0 pt** at the
  top of WC p43. The surrounding paragraphs carry no `before`/`after` spacing
  (`line=360` only), so this 10 pt is unexplained; it is documented as an open
  anomaly, not a root cause. It alone does not explain the split.
- The words/line gap is the same shaping-width cause as §3 (below): WC's
  Arabic measures wider than Word's for the same font, so lines break earlier.
  This is gradual drift that happens to manifest as a single split at p42,
  not a single-boundary pagination bug — there is no one paragraph or
  keep-together rule at the boundary that explains it.

## 3. Table geometry — worst pages are shaping width, NOT column widths

Worst pages by SSIM (r5): Word p91 0.6844 (WC [93], median dx 58.0),
p87 0.7253, p64 0.7346, p86 0.7356, p74 0.7364. The worst, p91, is the
Cronbach's-alpha table (Table 13).

- **Columns are correct.** Tbl 13: `tblLayout=fixed`, `tblW=auto/0`,
  `tblGrid=[227, 85, 113] pt` (sum 425), data-row `tcW=[4535, 1701, 2268]`
  twips = `[226.75, 85.05, 113.4] pt` — the grid **matches** the data rows.
  Only the header row's `tcW=[156, 156, 156]` (equal thirds, sum 468) differs;
  it is stale. All 13 data tables show the same pattern (grid sums 340–482 pt
  vs first-row tcW sum 468 pt; `all_rows_agree=False` everywhere because the
  header differs from the data rows).
- **`apply_cell_widths` (layout/src/table.rs:1721) is CORRECT as-is.**
  It applies the first row's tcW only when its sum equals the grid sum; here
  468 ≠ 425 so it returns early and keeps the grid `[227, 85, 113]` — which is
  the right answer for the data rows. Applying the header's equal-thirds tcW
  would make the columns *wrong*. Do not "fix" this function for this thesis.
  (`table_frame` then scales to `tblW` only when one is set; here `tblW` is
  auto/0, and fixed layout skips autofit, so the grid is used as-is.)
- **The wrap is text width.** Tbl 13's label column is 227 pt; cell margins
  are the default 108 twips/side (5.4 pt), so available text width is
  216.2 pt. The first data-row label
  ("استخدام وسائل التواصل الاجتماعي في التسويق :المحور الأول") measures
  **215.4 pt in Word** (0.8 pt spare — it barely fits) but **220.4 pt in WC**
  (4.2 pt over — so the last word "التسويق" wraps to a second line).
  Word-by-word (11pt table font), Word vs WC: التسويق 26.0/26.9 (+0.9),
  في 9.4/9.4 (0), الاجتماعي 35.8/35.9 (+0.1), التواصل 27.5/29.1 (**+1.6**),
  وسائل 20.6/21.4 (+0.8), استخدام 26.4/26.3 (−0.1), الأول: 21.3/22.1 (+0.8),
  المحور 23.9/24.8 (+0.9). Inter-word gaps match (~3.5 pt both). Total
  +5.0 pt over 8 words (**~2.6% wider**). In WC each data row therefore takes
  2–3 lines (label line + number line + wrapped fragment) instead of Word's 1,
  which is why the table pages have the lowest SSIM and the large dx.
- So the table pages and the Ch2 split share one root cause: **WC's Arabic
  advances are ~2.6% wider than Word's Uniscribe for the same font file**
  (harfrust vs Uniscribe). The largest single contributor measured is
  "التواصل" (+5.8%). This needs a shaping-fidelity investigation (which
  GSUB/GPOS features or ligature/kerning behaviour differ), not a table-layout
  change.

## 4. What was NOT changed, and why

- **`line_metrics()` lineGap (fonts/src/word.rs:756).** WC returns
  (ascent + max(0,lineGap), |descent|); Word's Basmala line (26.58) equals
  TNR (ascent+descent) *without* the 87-unit gap (27.60 with it). But the
  existing test `the_line_gap_goes_above_the_ascent` asserts the gap *is*
  included, citing Word on macOS ("Word puts the first baseline that far
  below the line top"). Whether Windows Word 2013 includes the gap for
  line height is unresolved from this thesis alone, and Simplified Arabic has
  lineGap 0 so the change would not move this thesis at all. Left unchanged.
- **`apply_cell_widths` sum check.** Correct as-is for this thesis (§3).
- **No test-docx change.** The thesis docx was never modified (md5s verified).
- **No rebuild / re-render.** No engine code changed, so r5 (102 pp, SSIM
  0.8450) remains the current render; re-running the render would reproduce
  the same numbers. A rebuild is pointless until a fix lands.

## 5. Measurements (r5, unchanged by this round)

| metric | Word 2013 | WordCraft r5 | note |
|---|---|---|---|
| pages | 100 | 102 | +2: cover year spill (+1), Ch2 p42 split (+1) |
| SSIM mean | — | 0.8450 | r3 0.8458; kashida r5 0.8450 |
| worst pages | — | p91 0.6844, p87 0.7253, p64 0.7346, p86 0.7356, p74 0.7364 | all table-geometry pages |
| words/line, Ch2 body | 13.44 | 12.19 | ~9% fewer (shaping width) |
| cover excess by supervisor | — | ~+27 pt | theme line height +30.7 pt (p0+p7+p9) |

## 6. Next steps (in order)

1. **Phase 10 theme plumbing (closes the cover spill, +1 page).** Carry
   `font_cs_theme` through the bridge, resolve it through the theme
   (majorBidi → per-script font; `bidi_theme_font` already exists in
   craft-libs), and use the resolved font for **line height only** on runs
   that carry `cstheme`. Verify the Basmala goes 39.79 → 26.58, p7/p9
   26.5 → 17.7, and the year returns to p1. Only 8 paragraphs carry
   `cstheme`, so the blast radius is small — but confirm body paragraphs
   (no `cstheme`) are unaffected.
2. **Shaping-width investigation (closes the Ch2 split and the table pages).**
   Compare harfrust vs Uniscribe advances word-by-word for Arabic (start with
   "التواصل", +1.6 pt) with the same font file; find which feature/ligature
   accounts for the ~2.6%. This is the one fix that helps both remaining
   areas at once.
3. **The 10 pt anomaly at the top of WC p43** — identify the paragraph and
   the spacing rule that adds it (candidate: docDefaults `after=200` applied
   where Word suppresses it at a page break). Only after (1) and (2), since
   it is a single 10 pt on one page.
4. Re-render and re-measure the full thesis the Phase 11 way after each fix.

## Files

- This report: `fixes-round3.md` (this file).
- Probe docx/PDFs (in `/tmp`, ephemeral — recreate if needed):
  `/tmp/cover-exact.docx` (exact thesis cover paragraphs p0–p11),
  `/tmp/cover-cleanbasmala.docx` (Basmala as a single 24pt run),
  `/tmp/testA-clean.docx`, `/tmp/testB-mixed.docx` (minimal Basmala tests —
  not valid isolations, see §1), `/tmp/word-gridfix.bbox`,
  `/tmp/wc-r5.bbox`, `/tmp/word-ref.bbox`, `/tmp/cover-exact.bbox`.
- Reference render unchanged: `fixes-round2/sm-thesis-wordcraft-r5.pdf`
  (102 pp), `fixes-round2/metrics.json`, `fixes-round2/alignment.json`.
