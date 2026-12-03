# Prior-art research — Phase 6

> **Scope.** Research only. Nine external sources on DOCX-editor fidelity
> failures, read and judged against WordCraft's actual architecture
> (`ARCHITECTURE.md`, Phase 2). No WordCraft source was modified.
>
> **Reference point.** Microsoft Word 2013, not LibreOffice. Baseline gap
> already measured (SETUP.md): WordCraft renders the real 100-page
> social-media-marketing thesis as **109 pages (+9%)**.
>
> **How to read the verdicts.** *Applies* means the failure mode maps onto a
> real WordCraft code path named below. *Partially applies* means the
> mechanism is relevant but the evidence is indirect or the failure is in a
> layer WordCraft does not own (craft-libs). *Does not apply* means the
> architecture already rules the failure out — none of the nine got that
> verdict outright; the closest is §8/§9, where the lesson is methodological
> rather than a code defect.
>
> **Access notes (honest).** Sources §1–§4 and §7 were read in full from the
> original pages. Sources §5 and §6 (ONLYOFFICE community threads) could
> **not** be opened directly — the fetch failed on an approval timeout and
> the task forbids retrying it — and search did not return the threads
> themselves; their sections below rest on verified neighbouring material
> (linked ONLYOFFICE threads, the ONLYOFFICE help docs, and OOXML
> semantics) and are marked as such. Sources §8 and §9 (benchmarks.law)
> likewise could not be opened directly for the same reason; their sections
> rest on the site's own indexed text returned by search, which is extensive
> and includes the WordCraft scores, and are marked as such. Nothing in this
> file invents what an unread page says.
>
> **Clean-room note.** Per AGENTS.md rule 23, nothing here copies another
> product's code, assets, or wording. All findings are behaviour
> descriptions and test designs, written from the public issue text and
> from our own source.

---

## 1. RTL paragraph in a narrow block — eigenpal/docx-editor issue #773

- **Source:** https://github.com/eigenpal/docx-editor/issues/773 — "[2.15.1]
  Arabic RTL paragraph renders as a narrow block on the left instead of
  using the authored text area" (reported 2026-09-06, docx-editor 2.15.1).
  Read in full.
- **Failure.** A one-page Arabic DOCX renders as a narrow, much taller text
  block on the **left** in docx-editor, leaving a large unused area to its
  right; the WPS PDF exported from the same file uses the full single-column
  text area with a right-aligned edge. Same page 1 in both outputs, so the
  comparison does not depend on pagination.
- **Root cause (as established in the issue).** Not established — the
  reporter explicitly says so ("this report does not claim a specific
  Unicode/shaping root cause"). The OOXML evidence narrows the suspects:
  `word/styles.xml` default paragraph style (`styleId="a"`, Normal)
  contains `<w:pPr><w:bidi/></w:pPr>`; the body paragraph itself has **no**
  paragraph-style override and no direct indent; its paragraph-mark
  language is `w:lang w:bidi="ar-JO"`; its Arabic runs carry `<w:rtl/>` and
  request Arial in the `ascii`, `hAnsi`, **and `cs`** slots; there are Latin
  runs (`ACI 318-14`, `ETABS2016`). The section is A4 with 1800-twip
  left/right margins, one column, section-level `w:bidi` and `w:rtlGutter`
  — authored text area 8306 twips (415.3 pt). Related issue #714 tracks
  `w:dir`/`w:bdo` run wrappers; a shared root cause with #773 is **not**
  established.
- **Applies to WordCraft — YES, directly.** Three WordCraft code paths
  decide exactly this outcome, and each is a place this failure could
  hide:
  1. **Default-style `w:bidi` inheritance.** The paragraph in #773 gets
     its RTL-ness only from the *default* paragraph style. WordCraft
     resolves styles in `crates/doc/src/resolve.rs` into `ResolvedPara`;
     whether `ParaProps.bidi` survives when the paragraph has no style
     override and no direct `w:bidi` is the precise question. If the
     resolver drops the default style's `bidi`, the paragraph lays out
     LTR at a narrowed width — the #773 symptom.
  2. **RTL line breaking / width.** `crates/layout/src/para/lines.rs`
     `Breaker.rtl_para` — "a right-to-left paragraph is laid out from its
     start edge, as if mirrored" (ARCHITECTURE.md §7.5) — and
     `Align::visual(rtl)` (`crates/doc/src/props/para_props.rs`) decide
     the block's width and edge. A width computed from the wrong edge
     (e.g. section margins applied LTR, or `w:rtlGutter` ignored)
     produces a narrow left block with inflated line count.
  3. **The `cs` font slot.** The runs request Arial in `cs`; WordCraft's
     `cs` resolution is already a known choke point (ARCHITECTURE.md
     §13.4: whether `font_cs` drives face choice for Arabic clusters in
     `crates/layout/src/para/chars.rs` `substitute_face` /
     `lookup_family` is unverified). Wrong-face Arabic measures at the
     wrong width, which changes line breaks — but note the issue itself
     separates font substitution ("investigate separately") from
     direction/width, and so should we.
- **Benchmark test (add).** `rtl-narrow-block`: A4, margins 1800 twips,
  one column, section `w:bidi` + `w:rtlGutter`; Normal style with
  `<w:bidi/>`; one Arabic paragraph, no style override, no direct indent,
  paragraph-mark `w:lang w:bidi="ar-JO"`, runs with `<w:rtl/>` and
  Arial in ascii/hAnsi/cs, plus one Latin run (`ACI 318-14`). Measure:
  (a) paragraph block width in pt vs Word 2013 (expect 415.3 pt);
  (b) line count of the paragraph; (c) x-coordinate of the block's right
  edge vs the right margin. Pass = width within 1 pt and line count
  equal. Run twice: once with Simplified Arabic installed, once without,
  to separate the font-substitution effect from the direction/width
  effect.

## 2. Multiple layers of Arabic settings in OOXML — anthropics/skills discussion #1165

- **Source:** https://github.com/anthropics/skills/discussions/1165 —
  "claude-arabic-docs — make MS Word actually render Arabic RTL documents
  correctly" (repo `muhmoosa/claude-arabic-docs`, MIT). Read in full.
  Corroborated by the skill's own catalogue (search result):
  `w:themeFontLang` is "the single setting MS Word actually checks" to
  decide whether the document gets the RTL rendering pipeline.
- **Failure.** A programmatically generated Arabic `.docx` (docx-js /
  python-docx) with every paragraph RTL, every run `<w:rtl/>`, every
  table `<w:bidiVisual/>` looks perfect in LibreOffice and in PDF
  preview — but in Microsoft Word **every heading and body paragraph is
  left-aligned**; tables are fine, only the body is broken. Discovered by
  ~2 days of bisecting OOXML against a real user's Word-saved file.
- **Root cause (as established).** Word needs **six** XML layers, and the
  critical one is never written by any docx generation library:
  1. `settings.xml` → `<w:themeFontLang w:bidi="ar-SA"/>` — "the master
     switch"; only populated when a live Word session saves, sourced
     from the OS keyboard layout.
  2. `styles.xml` docDefaults → `<w:lang w:bidi="ar-SA"/>` +
     `<w:pPr><w:bidi/><w:jc w:val="start"/></w:pPr>`.
  3. `document.xml` → `<w:bidi/>` in `<w:sectPr>` (schema-correct
     position).
  4. Every `<w:tbl>` → `<w:bidiVisual/>`.
  5. Every RTL paragraph + run → `<w:bidi/>` and `<w:rtl/>`.
  6. All inserted in schema-correct positions so the file still
     validates.
  Plus a second lesson: use **logical** alignment (`start`/`end`), not
  physical (`left`/`right`) — Word for Mac re-interprets `right` as
  logical end (= visually left) in RTL paragraphs. The skill ships an
  idempotent `harden_rtl.py` post-processor and an Arabic-numerals
  converter that protects IBANs/URLs/codes.
- **Applies to WordCraft — YES, on the round-trip/import side; PARTLY on
  the render side.**
  - **Render side (WordCraft reading a file):** WordCraft's model
    already carries the per-paragraph/per-run layers —
    `CharProps.rtl`, `cs`, `font_cs`, `lang_bidi`
    (`crates/doc/src/props/char_props.rs:319-342`), `ParaProps.bidi`
    (`crates/doc/src/props/para_props.rs`), `SectionProps.rtl`
    (`crates/doc/src/section.rs`), and `Align::visual(rtl)` maps
    physical to logical alignment. So a file that *has* the six layers
    should render RTL in WordCraft. The open question is the **master
    switch**: `w:themeFontLang` is **not** a layout input anywhere
    in-tree. Its only in-tree uses are theme-font *slot selection* in
    tests (`crates/docx/tests/it/fixtures.rs:3919-3949`,
    `bidi_theme_slots_follow_the_theme_font_language`) and the measured
    Word rule in `docs/file-format-parity.md:567` (a `majorBidi`/
    `minorBidi` theme font is the theme's font for the script of
    `w:themeFontLang/@w:bidi`). If a thesis file lacks `themeFontLang`
    (e.g. generated by python-docx, or stripped by another editor),
    Word renders it LTR while WordCraft — which never consults the
    switch — may render it RTL. That is a *divergence in the opposite
    direction* from #773 and just as damaging for a fidelity claim:
    matching Word means reproducing Word's behaviour on the *same*
    broken input, not rendering the "correct" layout.
  - **Round-trip side (WordCraft saving a file):** `docs/file-format-parity.md`
    §"Settings preservation" and `crates/docx/tests/it/passthrough.rs`
    show `settings.xml` is preserved in round-trip fixtures, but the
    actual parse/serialise lives in **craft-libs** (`craft-docx` /
    `craft-wordmodel`, rev `d73e274…`), which is **not vendored here**
    (ARCHITECTURE.md §3). Whether `w:themeFontLang/@w:bidi` survives a
    WordCraft save is therefore **unverifiable from this checkout** and
    must be tested by round-trip, not assumed.
- **Benchmark test (add).** Two tests:
  - `rtl-six-layers-render`: the same Arabic document in two variants —
    (a) full six layers as Word 2013 saves it, (b) identical except
    `themeFontLang` removed from `settings.xml`. Render both in
    WordCraft and in Word 2013. Measure paragraph alignment and block
    width in each. Pass = WordCraft matches Word on **both** variants
    (including matching Word's LTR rendering of variant (b), if that is
    what Word 2013 does — record Word's actual behaviour, do not assume
    the skill's claim about Word for Mac transfers to Word 2013).
  - `rtl-six-layers-roundtrip`: open variant (a) in WordCraft, save
    untouched, unzip `word/settings.xml`, `word/styles.xml`,
    `word/document.xml`; assert `w:themeFontLang/@w:bidi`,
    docDefaults `w:lang/@w:bidi`, sectPr `w:bidi`, and per-paragraph
    `w:bidi` all survive byte-for-byte (canonical XML comparison).
    Then open the saved file in Word 2013 and confirm the body is
    still right-aligned.

## 3. Line-spacing differences between engines — ONLYOFFICE DesktopEditors issue #1533

- **Source:** https://github.com/ONLYOFFICE/DesktopEditors/issues/1533 —
  "Discrepancy in Line Spacing Between OnlyOffice and Microsoft Word when
  Converting Docx" (2024-03-20, DesktopEditors 8.0.1.31, Word 365
  v2402). Read in full. Note: the issue text gives **no** root cause and
  no diagnosis from the maintainers in the page as read — it is a
  report with screenshots, not a fixed bug. (A neighbouring ONLYOFFICE
  community thread, found by search, shows the same family of defect
  from a different angle: Word-created documents open in ONLYOFFICE
  with "spaces within a line become excessively long", registered as a
  bug tied to bullet symbols.)
- **Failure.** A `.docx` opened in ONLYOFFICE Desktop and converted to
  PDF has different line spacing from the same document in Word — in
  both the editor view and the PDF export. Observed "consistently across
  different documents and configurations".
- **Root cause.** Unknown from the issue. The plausible mechanisms, in
  order of likelihood for a DOCX engine, are: (i) different
  interpretation of `w:spacing` `w:lineRule` (`auto` vs `exact` vs
  `atLeast`) and of `w:before`/`w:after` paragraph spacing; (ii) line
  height computed from a **substituted font's** ascent/descent rather
  than the document font's; (iii) contextual spacing
  (`w:contextualSpacing`) and "don't add space between paragraphs of
  the same style" handled differently.
- **Applies to WordCraft — YES, and it is a prime suspect for the +9%
  page-count gap.**
  - WordCraft models the three rules explicitly: `LineSpacing`
    (`Multiple`/`AtLeast`/`Exactly`) in
    `crates/doc/src/props/para_props.rs:127`, applied in
    `crates/layout/src/para/lines.rs:1210` `baseline_offset`, whose
    comment records the behaviour was **measured against Word output**
    (multiple spacing ≥ single keeps text at the line top, extra
    leading below the baseline; below single it shrinks the whole box).
    There is **no distinct `Auto` variant** — Word's `lineRule="auto"`
    presumably maps to `Multiple`, which is probably right, but the
    mapping itself lives in craft-libs and is unverified in-tree.
  - The **font-metrics** mechanism is the dangerous one for Arabic:
    line height comes from the shaped font's ascent/descent, and
    Simplified Arabic is name-matched to Naskh substitutes with
    different metrics (ARCHITECTURE.md §7.4, §13.1). Even a perfect
    `baseline_offset` drifts if the font is wrong — and every line in a
    100-page thesis drifts the same way, which is exactly how a +9%
    page count accumulates.
  - **Contextual spacing** is a known open item:
    `docs/layout-parity.md` lists "Contextual paragraph spacing" and
    "Legacy table contextual spacing" as open. If the SM thesis uses
    "don't add space between paragraphs of the same style", WordCraft
    may be adding inter-paragraph space Word does not.
- **Benchmark test (add).** `line-spacing-matrix`: one docx, six
  paragraphs, same Arabic text (Simplified Arabic 14 pt), spacing
  rules: multiple 1.0, 1.15, 1.5, 2.0; exact 24 pt; at-least 18 pt;
  plus a pair of same-style paragraphs with `w:contextualSpacing`.
  Measure per-line pitch (baseline-to-baseline distance, pt) in
  WordCraft PDF vs Word 2013 PDF, and total paragraph height. Pass =
  every line pitch within 0.5 pt. Run with the document font installed
  and with it removed (substitute path) and report the two deltas
  separately — they implicate different code.

## 4. Headers/footers changing after save + reopen — ONLYOFFICE DocumentServer issue #3382

- **Source:** https://github.com/ONLYOFFICE/DocumentServer/issues/3382 —
  "Header and footer layout changes in MS Word after editing complex
  .docx in ONLYOFFICE Document Server" (2025-08-19, DocumentServer
  9.0.3, Docker). Read in full. No root cause in the issue; no
  maintainer diagnosis on the page as read.
- **Failure.** A complex `.docx` created in Word renders **perfectly** in
  ONLYOFFICE. After saving in ONLYOFFICE and reopening in Word, the
  layout is affected, **especially in the header and footer sections**.
  Rendering was correct; the save corrupted it.
- **Root cause.** Unknown from the issue. Candidate mechanisms in any
  DOCX engine: (i) header/footer **part references** rewritten on save
  (wrong `w:headerReference`/`w:footerReference` `r:id`, or
  first/even/default sets swapped); (ii) `sectPr` header/footer
  references re-emitted in the wrong order or against the wrong
  section; (iii) field results (PAGE fields) re-serialised as plain
  text or as simple fields where Word expects complex fields, shifting
  layout; (iv) header/footer paragraph styles renumbered.
- **Applies to WordCraft — YES, as a round-trip risk (not a render
  risk).**
  - **Render side is in good shape:** `HeaderSet` (default/first/even)
    in `crates/doc/src/section.rs`, layout in
    `crates/layout/src/headers.rs` (`headers_footers`, `section_side`
    with odd/even/mirror logic, linked-header inheritance across
    sections), multi-pass field resolution in `crates/layout/src/pass.rs`.
    WordCraft rendering a complex header/footer correctly is plausible.
  - **Save side is the risk, and it is largely unverifiable in-tree:**
    the write path is `crates/docx/src/model_bridge.rs`
    (`to_shared_model`) → `craft-docx` (craft-libs, not vendored).
    The in-tree evidence of coverage is the test suite
    (`crates/docx/tests/it/section_*.rs`,
    `section_metadata_preservation.rs`). Whether a save preserves
    first/even/default header references, `titlePg`, and PAGE-field
    structure is a round-trip question, not a render question.
  - Two already-known open items touch this area:
    `docs/layout-parity.md` lists "Header margin anchors" and "Footer
    page tables" as open.
- **Benchmark test (add).** `headers-footers-roundtrip`: a 3-section
  docx — section 1 with different-first-page header (title + logo
  placeholder text) and a footer with a PAGE field; section 2 with
  different odd/even headers/footers; section 3 continuous. Steps:
  (1) render in WordCraft, record header/footer text and y-position
  per page; (2) save untouched from WordCraft; (3) unzip the saved
  file and diff `word/header*.xml`, `word/footer*.xml`,
  `word/_rels/document.xml.rels`, and each `sectPr`'s
  `headerReference`/`footerReference` against the original
  (canonical XML diff — order-insensitive, content-sensitive);
  (4) open the saved file in Word 2013 and compare header/footer
  content and position against step 1. Pass = zero part/reference
  differences and identical Word 2013 rendering before/after the
  WordCraft save. This test is the direct analogue of #3382 and must
  be run on every save-path change.

## 5. Lists, fonts, spacing drift — ONLYOFFICE community thread on docx formatting vs Word Online

- **Source:** https://community.onlyoffice.com/t/docx-formatting-between-onlyoffice-and-word-online/16583
  — **thread itself NOT directly read** (fetch failed on an approval
  timeout; search did not return the thread). The drift classes named
  in the task brief — numbered/nested lists, paragraph spacing, font
  substitution — are corroborated by verified neighbouring material:
  the ONLYOFFICE help docs on lists (multilevel list levels, bullet/
  number font, alignment, size), the webtech360 ONLYOFFICE-vs-Word-
  Online comparison ("a small font substitution or different line
  wrapping can push a paragraph onto another page even when the text
  and styles remain intact"; "check page flow, fonts, tables, charts"),
  and the tryorbye runbook ("layout shifts usually come from fonts
  and complex styles; install the fonts and round-trip test").
- **Failure (as corroborated).** The same DOCX drifts between
  ONLYOFFICE and Word Online in three areas: numbered/nested list
  numbering and indents, paragraph spacing, and font substitution.
  No single root cause is established in the material read; the
  consistent thread across sources is that **font substitution is the
  first-order cause** and list/spacing handling the second.
- **Applies to WordCraft — YES.**
  - **Lists:** WordCraft has a full numbering model —
    `crates/doc/src/numbering.rs` (912 lines: `Numbering`, `Level`,
    `Counters`), `ParaProps.NumRef`, label placement in
    `crates/layout/src/para/lines.rs::place_label`, number formatting
    in `crates/doc/src/locale_number.rs`. But `docs/layout-parity.md`
    lists **"List-label line spacing"** as an open item, and list
    labels are measured against the *label font* — in Arabic theses
    the label is often a Latin digit in a different font from the
    Arabic text, so label width errors shift every list item's indent.
    Multilevel restart behaviour (`w:lvlRestart`, `w:startOverride`)
    is exactly the kind of state that drifts between engines.
  - **Fonts:** the substitution story is WordCraft's biggest known
    Arabic gap (ARCHITECTURE.md §13.1): no bundled Arabic font, no
    metric-compatible Arabic substitute, Simplified Arabic
    name-matched to Naskh substitutes (`crates/fonts/src/word.rs:86-87,
    272-354`).
  - **Spacing:** see §3 — contextual spacing is an open item.
- **Benchmark test (add).** `nested-lists-arabic`: a 3-level numbered
  list (1., 1.1., 1.1.1.) with Arabic body text and Latin digits,
  mixed with a bulleted list, using both a list style and direct
  `w:numPr` formatting, including a restart (`w:lvlRestart`) mid-list
  and a level override. Measure: label x-position and text-indent
  x-position per level (pt), numbering sequence after the restart,
  and paragraph spacing before/after list items — WordCraft vs Word
  2013. Pass = indent positions within 1 pt and numbering identical.
  (If the original thread 16583 becomes readable later, re-check
  whether it names a fourth drift class this test misses.)

## 6. Table widths — ONLYOFFICE community thread on table-width incompatibilities

- **Source:** https://community.onlyoffice.com/t/table-width-incompatibilities-any-way-to-resolve/5915
  — **thread itself NOT directly read** (same fetch failure as §5).
  Corroborated by verified neighbouring material: ONLYOFFICE community
  thread #9695 ("Can't change cell width in Document Editor") — the
  maintainers' answer is that cell "Preferred width" is a *preference*,
  that **"Automatically resize to fit contents" (autofit) has higher
  priority than a width set through the panel**, and that manual mouse
  resize disables autofit while panel resize does not; plus the OOXML
  semantics that cell widths are preferences under autofit layout and
  only `w:tblLayout w:type="fixed"` makes them binding.
- **Failure (as corroborated).** Table widths differ between editors
  despite the user changing cell widths and units — because the
  *effective* width is decided by the interaction of `tblLayout`
  (fixed vs autofit), `tblW`, `gridCol`, per-cell `tcW`, and the
  autofit setting, and editors disagree on precedence when those
  conflict (e.g. grid says one thing, a cell's preferred width says
  another, content forces a third).
- **Applies to WordCraft — YES, with a specific precedence question to
  test.**
  - WordCraft implements both layouts: `crates/layout/src/table.rs`
    `measure_table_columns`, `autofit_widths` (:321), `autofit`
    (:1862), `preferred_grid`, `apply_cell_widths` /
    `apply_pct_widths`, and `t.props.fixed` is honoured throughout
    (e.g. fixed tables keep a minimum column floor,
    `FIXED_PCT_MIN_COLUMN`; a fixed table's too-narrow cell clips
    text, :1032-1034). The code comments show Word's autofit
    behaviour was studied ("Word's autofit for a table whose widths
    may follow its content (`tblLayout` not fixed)", :1856).
  - The risk is **precedence on conflict**, which is where editors
    diverge: grid vs `tcW` vs `tblW` vs content-minimum, percentage
    widths in a fixed table, and a long unbreakable Arabic word in an
    autofit cell (Arabic has no hyphenation, so the minimum content
    width is the longest word — a wide Arabic word can force a column
    wider than its grid share, cascading into the whole table).
  - `docs/layout-parity.md` also lists "Floating tables across header
    and body" as open, which is adjacent but not this failure.
- **Benchmark test (add).** `table-width-precedence`, three tables in
  one docx (A4, text width fixed):
  (a) **fixed layout** (`tblLayout fixed`, `tblW` = text width) with
  `gridCol` widths 2"/2"/2" but one cell's `tcW` set to 3" — measure
  all three column widths in WordCraft vs Word 2013;
  (b) **autofit** table with a long unbreakable Arabic word in one
  cell and short text elsewhere — measure column widths and whether
  the table exceeds the text width;
  (c) **percentage widths** (`tblW` 100%, cells 30%/30%/40%) with one
  cell containing a nested table. Pass = every column width within
  2 pt of Word 2013. This test discriminates the precedence rules;
  a renderer that only gets the easy cases right will fail (a) or (b).

## 7. Arabic punctuation, diacritics, justification/kashida — LibreOffice Arabic development talk (Motah)

- **Source:** https://conference.libreoffice.org/talks/content/sessions/012/files/Motah-LibreOffice-Project.pdf
  — Motah @ KACST, LibreOffice Localization Project, LibreOffice
  Conference Berlin 2012. Read in full. (The deck is a 2012 project
  overview, not a technical paper; its "Text Rendering" slides are the
  relevant evidence. Corroborated by the 2022 LibreOffice Conference
  talk "Arabic/Persian Text Justification: An Overview" — kashida
  problems and recent fixes — and by LibreOffice bug 150285, the META
  tracker for justified-Arabic/kashida defects: kashida inserted
  incorrectly, gaps in text with diacritics, black lines from bad
  kashida positioning, and a "brittle" justification approach.)
- **Failure (Motah deck, "Text Rendering" slides).** Six concrete
  defects, all still recognisable:
  1. Mixing symbols, Roman, and Arabic letters results in corruption.
  2. Numbering in RTL textboxes is reversed.
  3. Incorrect formatting for Arabic subtending marks (diacritics).
  4. The underline breaks when adding numbers to an RTL sentence.
  5. Mixing RTL text with numbers and signs (`- # @ % …`) doesn't work
     correctly.
  6. **"Justify" misplaces "ـ" (tatweel/kashida) in Arabic words.**
  Plus, from "Functions & Tools": **missing Arabic numerals for page
  numbering**, and Find not working with diacritics.
- **Root cause.** No single root cause — these are six symptoms of one
  architectural fact: Arabic justification, bidi reordering, and
  mark/underline placement interact, and an engine that treats them as
  independent passes gets each of them wrong at the boundary. The
  kashida defect is the sharpest: justification must elongate joining
  letters (kashida/tatweel), not just stretch spaces; an engine that
  only stretches spaces produces the "words become spaced out /
  stretched apart" defect the user's own thesis work checks for.
- **Applies to WordCraft — YES, and this is the most directly
  actionable section in this file.**
  - **Kashida:** WordCraft has **no kashida justification at all**
    (ARCHITECTURE.md §7.1, §7.6, §13.2): `crates/layout/src/para/
    justify.rs` and `lines.rs:813` `justify_line` distribute slack
    over **spaces only** (Justify) or all gaps (Distribute); a grep
    for `kashida|tatweel` finds only U+0640 listed as a word character
    in `crates/doc/src/bidi.rs:27`. Every justified Arabic paragraph
    in the SM thesis is therefore justified the wrong way. This is
    ARCHITECTURE.md's ranked fix #2.
  - **Mixed numbers/symbols (defects 1, 4, 5):** WordCraft has a
    specific defence — the Word-specific post-pass
    `keep_latin_text_together` in `crates/layout/src/para/bidi.rs`
    (:~50, #2150), which keeps Latin runs with their digits/spaces/
    punctuation instead of UAX #9's default reassignment — but it is
    a heuristic over `unicode-bidi 0.3.18` levels, and its behaviour
    on Arabic sentences containing `-`, `#`, `@`, `%` and Eastern
    digits is untested against Word 2013. Underline placement across
    a bidi boundary is a separate draw path
    (`crates/layout/src/display/`) and was not verified in Phase 2.
  - **Diacritics (defect 3):** shaping is HarfRust
    (`harfrust 0.13.3`), which positions marks correctly in
    principle; the risk is line-breaking and justification *around*
    marks — e.g. a kashida inserted next to a diacritic producing the
    "gaps"/"black lines" of bug 150285. No in-tree test was found for
    justification with diacritics.
  - **Page numbering (Functions & Tools):** `LayoutOptions.numeral`
    (`NumeralMode`: Arabic/Hindi/Context/System,
    `crates/layout/src/lib.rs:127-189`) already handles Eastern
    Arabic-Indic digits; the test is whether Word 2013's PAGE field
    in an Arabic document renders Eastern digits and WordCraft matches.
- **Benchmark tests (add — three).**
  - `justify-kashida`: a justified Arabic paragraph (Simplified Arabic
    14 pt, text width ~415 pt) with several long lines. Measure:
    (a) inter-word space width on each justified line in WordCraft vs
    Word 2013 (Word elongates with kashida, so its spaces stay near
    normal; WordCraft's spaces will be measurably wider); (b) count of
    tatweel elongations per line in Word 2013's PDF vs WordCraft's.
    Pass = mean space width within 10% of Word's and no line where
    WordCraft's spaces exceed Word's by > 25%. This test will **fail
    today** — that is the point; it is the regression test for
    ARCHITECTURE.md fix #2.
  - `bidi-numbers-symbols`: one Arabic paragraph containing embedded
    Western digits, a percentage (`25%`), a minus sign, `#`, `@`, an
    email-like token, and a Latin word with digits (`Windows 11`);
    plus an underlined Arabic sentence containing digits. Measure
    visual order of every token (extract glyph x-positions from the
    PDF) and underline continuity across the digit boundary, WordCraft
    vs Word 2013. Pass = identical token order and unbroken underline.
  - `diacritics-justify`: a justified Arabic paragraph with full
    diacritics (tashkeel) on every word. Measure line count and check
    for gaps/black-line artefacts (visual inspection of the rendered
    page) vs Word 2013. Pass = same line count, no visible artefact.

## 8. Rendering fidelity vs round-trip fidelity — benchmarks.law editors-trial round-trip

- **Source:** https://benchmarks.law/editors-trial/round-trip —
  "Open-Source DOCX Editors, Re-verified Against Code and Measured by
  Round-Trip (2026-11-01)", v0.11.2. **Not opened directly** (same
  fetch failure as §5/§6); this section rests on the site's indexed
  text returned by search, which quotes the headline results, the
  WordCraft score, and the pass-through analysis in detail.
- **Failure / finding.** The trial downloads every editor's code, runs
  each editor's own import→export path over a purpose-built
  **adversarial 35-part DOCX**, and scores the result on 99 checks.
  Headline: SuperDoc, Docxodus and eigenpal survive with **zero failed
  checks (100%)**; GenOffice 98.5%, Folio 97.5%; **WordCraft 85.9%**
  (after a v0.11.2 rescore); LibreOffice 86.9%. WordCraft "keeps the
  chart, SmartArt and OLE payload too — as the six editors above also
  do — but **loses the revision model**". The companion pass-through
  report (report-a2) classifies WordCraft's architecture as
  **"manifest-gated"**: it copies payloads only when a manifest and a
  passthrough flag agree — as against Folio's clone-and-override
  (34/35 parts byte-identical), Docxodus's SDK round-trip (25 parts
  byte-identical, 10 re-serialised, 0 changed, 0 dropped), and
  Plate.js's regenerate-everything (0 byte-identical parts, 24 dropped).
  The report's own warning: **"Pass-through is a measure of what the
  editor ignored, not of what it preserved."**
- **Root cause (methodological, not a bug).** Rendering well and saving
  faithfully are different properties, measured on different axes. The
  trial also documents how easy it is to score the wrong thing: its own
  scorer had to be corrected (it counted `mc:Fallback` content as
  visible text, counted text-box paragraphs twice, counted page-number
  results, failed simple fields rewritten as complex fields, and failed
  an imported altChunk — all fixed in arthrod/editors_trial#24, moving
  eigenpal 98.5% → 100% and WordCraft to 85.9%).
- **Applies to WordCraft — YES, methodologically, and it names our exact
  weak spot.**
  - WordCraft's round-trip design is `Document.passthrough`
    (`BTreeMap` of part-name → bytes, `crates/doc/src/document.rs:76,
    155, 177, 198`) plus `model_bridge.rs:433-468` (`EMBEDDED_PARTS`,
    `CUSTOM_XML_ROOTS`) and `fit.rs` — "unmodelled content preserved
    byte-for-byte" (ARCHITECTURE.md §3, §9.1). That is a deliberate
    design, and the trial confirms it works for chart/SmartArt/OLE.
  - But "manifest-gated" means there is a **gate**, and gates have
    false negatives: any part the manifest does not list, or any
    modelled part whose serialisation drops an attribute, is lost or
    altered. The trial's one named WordCraft loss — the **revision
    model** (`w:ins`/`w:del`, revisions) — is exactly that: modelled
    content that the bridge does not carry. For our Arabic theses the
    analogous losses would be `settings.xml` entries (§2),
    `numbering.xml` overrides (§5), and header/footer references (§4).
  - The scorer-correction history is a direct warning for **our**
    benchmark design: do not count fallback text as visible text, do
    not double-count text-box paragraphs, do not fail a field merely
    for being rewritten simple↔complex, and do not count cached PAGE
    results as content.
- **Benchmark test (add).** `roundtrip-adversarial-arabic`: build our
  own adversarial Arabic docx (or reuse the trial's corpus plus an
  Arabic layer): 35-part-style package with tracked revisions,
  comments, a chart, SmartArt, an equation, a text box with
  `mc:Choice`/`mc:Fallback`, footnotes, headers/footers, custom XML,
  an embedded font, and `w:themeFontLang`. Steps: (1) import→export
  untouched through WordCraft CLI; (2) score per-part: byte-identical
  / re-serialised-equivalent / changed / dropped / added, using a
  canonical-XML comparison (attribute-order-insensitive) rather than
  byte comparison for re-serialised XML; (3) open the output in Word
  2013 and confirm it opens and renders. Pass criteria recorded
  separately for **render** (page count, §9) and **round-trip**
  (part survival) — never a single blended score. Also record which
  losses are *modelled-but-dropped* (revision model) vs
  *unmodelled-but-preserved* (passthrough), because the fixes differ.

## 9. Published DOCX-editor comparison — benchmarks.law editors-trial report-c

- **Source:** https://benchmarks.law/editors-trial/report-c —
  "Rendering: What Each Editor Actually Shows, Measured Against Word
  (2026-11-01)", Part C of the series. **Not opened directly** (same
  fetch failure); this section rests on the site's indexed text
  returned by search.
- **Failure / finding.** Method: every editor hosted locally, the corpus
  loaded into the running application, screenshotted, compared with
  Microsoft Word. Headline: **14 of 17 participants render the
  document recognisably**, including WordCraft; LibreOffice and Apryse
  WebViewer reproduce Word's pagination **exactly (6 pages)** and every
  piece of page furniture (header, page number, footer, footnote body,
  landscape section). Docen renders the chart wrong (three coloured
  bars / "Cat A / Cat B / Cat C" legend vs Word's one blue "Series 1");
  GenOffice draws a labelled placeholder where Word leaves the
  SmartArt band blank; Canvas-Editor crashes on a vertical-merge +
  horizontal-span table and renders only header/footer; Fidus Writer
  renders text but its DOM contains **no table, no chart, no SmartArt,
  no OLE object, no equation and no text box**. Docxodus is pixel-
  identical to Word (0 differing pixels, 6 pages) and scores 100% on
  round-trip. Nutrient (viewer only) renders 7 pages; OnlyOffice's
  CryptPad build does not open the corpus at all.
- **What it does and does not prove for us — read carefully.**
  - **It does prove:** WordCraft's renderer handles a feature-dense
    English document (chart, SmartArt, equation, text box, footnote,
    landscape section, headers/footers, comments) recognisably, on par
    with most of the field. That is a real, measured result — but it is
    **not our result**.
  - **It does NOT prove:** anything about Arabic. The corpus is one
    6-page **English** adversarial document: no RTL paragraphs, no
    Arabic shaping, no kashida justification, no Simplified Arabic
    font, no `w:cs` runs, no Eastern digits, no RTL tables or lists.
    Every failure mode in §1–§7 is invisible to it.
  - **It does NOT transfer as a page-count claim:** "renders
    recognisably" is a screenshot judgement, not a pagination
    measurement; only LibreOffice and Apryse are recorded as matching
    Word's 6 pages exactly. WordCraft's page count on the corpus is
    not stated in the material read.
  - **Reference mismatch:** the trial's Word is Word 16.115 (per the
    malformed-parts report); our reference is **Word 2013**. Word
    versions differ in layout details (notably compat-mode behaviour),
    so even the English results need re-measuring against 2013.
  - **Methodology worth adopting:** host the editor locally, load the
    corpus into the running application, screenshot, compare against
    Word — with page count and per-page pixel difference as separate
    numbers. That is a better protocol than eyeballing, and it is what
    our benchmark should copy.
- **Applies to WordCraft — YES, as methodology and as a feature
  checklist; NO, as evidence about Arabic.**
  - The corpus feature list (chart, SmartArt, equation, text box,
    footnote, landscape section, header/footer with PAGE field,
    comment) is a checklist our Arabic benchmark corpus should
    include, because the SM thesis contains charts, footnotes, tables
    and headers/footers with page numbers — the same objects, in an
    Arabic document.
  - WordCraft's in-tree support for each is documented in
    ARCHITECTURE.md §9 (charts re-drawn from `ChartSpec`, SmartArt
    likewise, `layout/src/math/`, text boxes in `layout/src/textbox.rs`
    + `boxes.rs`, footnotes in `layout/src/notes.rs`). The trial shows
    these are the objects other editors get wrong; they deserve their
    own Arabic tests rather than being assumed correct because the
    English corpus rendered.
- **Benchmark test (add).** `arabic-rendering-corpus`: build an Arabic
  adversarial corpus modelled on the trial's, but Arabic: RTL
  paragraphs (justified, with diacritics), an RTL table with merged
  cells, a chart with Arabic labels, a text box with Arabic text,
  an equation, footnotes, a landscape section, headers/footers with
  PAGE fields in Eastern digits, and a comment. Render in WordCraft
  CLI and in Word 2013; record (a) page count each, (b) per-page
  pixel difference after alignment, (c) a per-feature checklist
  (present / absent / wrong) for chart, text box, equation, footnote
  body, landscape section, header, footer, page number. Pass = same
  page count and every feature present and correct. This is the test
  that would let us honestly say "WordCraft renders Arabic documents
  well" — the trial's English result does not let us say that today.

---

## Summary table

| # | Source | Failure | Root cause known? | Applies to WordCraft? | Main code path implicated |
|---|---|---|---|---|---|
| 1 | eigenpal #773 | RTL paragraph renders as narrow left block, inflated line count | No — narrowed to style `w:bidi` / `w:rtl` / `cs` font | **Yes** | `resolve.rs` (default-style `bidi` inheritance); `para/lines.rs` `Breaker.rtl_para`; `para/chars.rs` `cs` face choice |
| 2 | anthropics/skills #1165 | Arabic docx left-aligned in Word despite RTL flags; fine in LibreOffice | Yes — six XML layers, `themeFontLang` master switch never written by generators | **Yes** (round-trip + render divergence) | `settings.xml` preservation via `model_bridge.rs` → craft-docx (unverifiable in-tree); `themeFontLang` is not a layout input |
| 3 | ONLYOFFICE #1533 | Line spacing differs from Word in editor and PDF export | No | **Yes** — prime suspect for +9% pages | `para/lines.rs:1210` `baseline_offset`; `LineSpacing` (`para_props.rs:127`); font ascent/descent of substitute Arabic font; contextual spacing (open item) |
| 4 | DocumentServer #3382 | Headers/footers change after save + reopen in Word; render was fine | No | **Yes** (round-trip, not render) | Save path `model_bridge.rs` → craft-docx (unverifiable in-tree); `headers.rs` `section_side`; "Header margin anchors" / "Footer page tables" open items |
| 5 | ONLYOFFICE community 16583 | Lists, fonts, spacing drift vs Word Online | No (thread unread; corroborated) | **Yes** | `numbering.rs`; `lines.rs::place_label`; `word.rs` substitution; contextual spacing |
| 6 | ONLYOFFICE community 5915 | Table widths differ despite changing cell widths/units | Partially — autofit vs fixed precedence | **Yes** | `table.rs` `autofit_widths` (:321), `autofit` (:1862), `t.props.fixed`, `apply_cell_widths` |
| 7 | Motah / LibreOffice 2012 | Arabic punctuation/diacritics corruption, underline breaks, justify misplaces tatweel, no Arabic page numerals | Yes, in outline — justification/bidi/mark interaction | **Yes** — most actionable | `para/justify.rs` + `lines.rs:813` `justify_line` (space-only, **no kashida**); `para/bidi.rs` `keep_latin_text_together`; `NumeralMode` |
| 8 | benchmarks.law round-trip | Editors render well but lose parts on save; WordCraft 85.9%, loses revision model | Yes — methodological | **Yes** (methodology + our weak spot) | `Document.passthrough` (`doc/src/document.rs:76`); `model_bridge.rs:433-468` (manifest-gated passthrough) |
| 9 | benchmarks.law report-c | Page-count/feature differences; WordCraft renders English corpus recognisably | Yes — methodological | **Yes as method/checklist; No as Arabic evidence** | Whole render path; adopt the screenshot + page-count protocol for an Arabic corpus |

## Benchmark tests added by this research

Ordered by expected value for the +9% page-count gap and for Arabic
correctness (not by source order). Each test names the docx scenario and
what to measure; all compare against **Word 2013** on the reference VM,
and all record the font-installed vs font-substituted variant separately
where a font is involved.

1. **`justify-kashida`** (§7) — justified Arabic paragraph; measure
   inter-word space width per line and tatweel count vs Word 2013.
   *Expected to fail today* (space-only justification); it is the
   regression test for kashida justification. **Highest value.**
2. **`rtl-narrow-block`** (§1) — A4 Arabic paragraph, RTL-ness only
   from the default style's `w:bidi`; measure block width (expect
   415.3 pt), line count, right-edge x vs Word 2013.
3. **`line-spacing-matrix`** (§3) — multiple 1.0/1.15/1.5/2.0, exact,
   at-least, contextual spacing; measure per-line pitch within 0.5 pt.
   Directly attacks the +9% gap.
4. **`rtl-six-layers-roundtrip`** (§2) — save an Arabic docx untouched
   and verify `themeFontLang`, docDefaults `lang/bidi`, sectPr `bidi`
   survive; reopen in Word 2013 and confirm right alignment.
5. **`headers-footers-roundtrip`** (§4) — 3-section docx, first/odd/
   even headers, PAGE fields; diff saved parts and re-render in Word
   2013. Direct analogue of #3382.
6. **`roundtrip-adversarial-arabic`** (§8) — Arabic adversarial package
   (revisions, comments, chart, SmartArt, equation, text box with
   `mc:Fallback`, footnotes, custom XML, embedded font); score
   render and round-trip **separately**, with the scorer corrections
   from the trial applied (no fallback double-counting, no failing a
   field for simple↔complex rewrite).
7. **`arabic-rendering-corpus`** (§9) — Arabic version of the trial
   corpus; page count + per-page pixel diff + per-feature checklist
   vs Word 2013. This is the test that would earn the claim "renders
   Arabic documents well".
8. **`table-width-precedence`** (§6) — fixed vs autofit vs percentage
   tables with conflicting grid/`tcW`/content widths; column widths
   within 2 pt of Word 2013.
9. **`nested-lists-arabic`** (§5) — 3-level numbered list with restart
   and level override; label/text-indent positions within 1 pt.
10. **`bidi-numbers-symbols`** (§7) — Arabic paragraph with digits,
    `%`, `-`, `#`, `@`, email-like token, `Windows 11`; underline
    continuity across digit boundaries.
11. **`diacritics-justify`** (§7) — fully vocalised justified Arabic;
    line count and artefact check vs Word 2013.
12. **`rtl-six-layers-render`** (§2) — same document with and without
    `themeFontLang`; WordCraft must match Word 2013 on **both**
    variants, including matching Word if Word renders the stripped
    variant LTR.

## Open verification items (not claims)

- Whether `w:themeFontLang/@w:bidi` survives a WordCraft save (§2), and
  whether craft-docx preserves `numbering.xml` overrides and
  header/footer references (§4, §5) — all live in craft-libs
  (rev `d73e274…`), not in this checkout; test by round-trip, do not
  assert from this tree.
- Whether Word 2013 (our reference) renders a `themeFontLang`-less
  Arabic document LTR the way the skill reports for Word for Mac (§2)
  — record Word 2013's actual behaviour in the test, do not assume it.
- The original ONLYOFFICE community threads §5 (16583) and §6 (5915)
  could not be opened in this session; re-check them if they become
  readable, in case they name a drift class this file misses.
- The benchmarks.law pages §8/§9 were read via the site's indexed text,
  not by opening the pages; re-open them when the fetch path works to
  confirm the WordCraft per-feature rows (especially report-c's
  WordCraft section and the round-trip check list).
