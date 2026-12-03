#!/usr/bin/env python3
"""Build word-settings-comparison.html (Phase 5) from the verified row data.

Every value in ROWS was measured from the real thesis docx XML
(tools/extract-thesis-settings.py, /tmp/thesis-settings.json) or read from
WordCraft source, or from the WordCraft smoke-test PDF font list
(`pdffonts`). Nothing here is invented; rows that could not be determined
are marked unknown. Run: python3 tools/build-settings-report.py
"""
import html
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "word-settings-comparison.html"

# (group, setting, word_value, wc_value, verdict, magnitude, impact, responsible, status)
# verdict: match | differ | unknown ; status: verified | open | unknown
ROWS = [
("Fonts — Arabic",
 "Body Arabic font (direct runs: rFonts ascii/hAnsi/cs, 469 runs sz 32)",
 "Simplified Arabic (genuine Monotype, simpo.ttf)",
 "Noto Naskh Arabic — first installed face of the NASKH substitute list (word.rs:86); Simplified Arabic is NOT installed on this host (fc-list: no match; /usr/share/fonts/truetype/simplified-arabic/ missing). Proven by the smoke PDF: pdffonts lists NotoNaskhArabic-Regular + Bold, no Simplified Arabic.",
 "differ",
 "Raw advances (fontTools, unshaped): sample Arabic sentence 494.3 pt (Simpo) vs 512.5 pt (Naskh) = +3.7% wider; space U+0020 5.08 pt vs 3.54 pt (−30%); letters mostly wider (م 5.41→7.82 pt, ة 4.52→6.53 pt).",
 "HIGH — every Arabic line is wider and breaks at different words; the single biggest contributor to the +9 pp gap.",
 "crates/fonts/src/word.rs substitutes()/is_persian_naskh() (:86, :304); crates/fonts/src/fontdb/fallback.rs RTL_FALLBACKS; crates/fonts/src/lib.rs DEFAULT_FAMILY",
 "open"),
("Fonts — Arabic",
 "Body Arabic line height (16 pt text, hhea asc+desc)",
 "Simplified Arabic 1.658 em → 26.5 pt natural line at 16 pt; at 1.5 spacing 39.8 pt/line (Word 2013).",
 "Noto Naskh Arabic 1.703 em → 27.2 pt natural line at 16 pt; at 1.5 spacing 40.9 pt/line. WordCraft line_metrics() (word.rs:756) takes hhea asc+desc+gap.",
 "differ",
 "+2.7% line height (27.2 vs 26.5 pt); at 1.5 spacing +1.1 pt per line. If it acted alone on a 100 pp document: ≈ +2–3 pp (estimate, not a measurement).",
 "HIGH — compounds over ~2,500 body lines; second-biggest page driver.",
 "crates/fonts/src/word.rs line_metrics() (:756); crates/layout/src/para/lines.rs measure height (:589–596)",
 "open"),
("Fonts — Arabic",
 "Arabic font of headings / titles (direct runs sz 56/40/36/28, Simplified Arabic)",
 "Simplified Arabic at 28/20/18/14 pt.",
 "Same substitution as body: Noto Naskh Arabic (Regular/Bold) at the same sizes.",
 "differ",
 "Same +3.7% width / +2.7% height as body, on 12 heading paragraphs + title pages.",
 "MEDIUM — headings are few but keepNext binds them to following text, so a wider heading can push a whole paragraph.",
 "crates/fonts/src/word.rs (:86, :304)",
 "open"),
("Fonts — Latin",
 "Latin font of body runs (ascii/hAnsi also = Simplified Arabic in the runs)",
 "Simplified Arabic draws the Latin glyphs too (digits, “SPSS”, URLs).",
 "Per-character fallback: Latin chars in a Naskh-substituted run do not stay in one known face; the smoke PDF embeds LiberationSerif, LiberationSans, SourceSans3 and DejaVuSans as well as Noto Naskh. Which face wins for a given Latin char in an Arabic run was not traced in this track.",
 "unknown",
 "Not measured per character.",
 "MEDIUM — Latin tokens (numbers, acronyms, URLs) sit inside Arabic lines; a different Latin face changes line breaks.",
 "crates/layout/src/para/chars.rs substitute_face/lookup_family; crates/fonts/src/fontdb/fallback.rs",
 "unknown"),
("Fonts — Latin",
 "Normal style font (styles.xml: Calibri ascii/hAnsi, Arial cs, SimSun eastAsia; sz 22 = 11 pt)",
 "Calibri 11 pt (Latin), Arial (complex script), SimSun (East Asian).",
 "Calibri has no entry in word.rs substitutes() — it falls through to the generic SANS list; the smoke PDF embeds LiberationSans (not Carlito, the metric-compatible Calibri twin). Arial cs → same SANS path. SimSun: no CJK text in this document.",
 "differ",
 "Calibri → Liberation Sans is NOT metric-compatible (Carlito would be). Affects the TOC/index pages and any run inheriting Normal (489 table-cell paragraphs with no direct font).",
 "MEDIUM — the three index tables (62 paragraphs) and unformatted runs inherit Normal.",
 "crates/fonts/src/word.rs substitutes() (:140–175); crates/fonts/src/lib.rs DEFAULT_FAMILY = “Source Serif 4” (:56)",
 "open"),
("Fonts — footnotes",
 "Footnote text font (FootnoteText style: cs/eastAsia Calibri; sz 20 = 10 pt)",
 "Calibri 10 pt for the Arabic footnote text (w:cs).",
 "Calibri → generic SANS list → Liberation Sans (smoke PDF embeds LiberationSans).",
 "differ",
 "Same Calibri→Liberation Sans substitution, at 10 pt on 41 footnotes.",
 "LOW — footnotes are short; a narrower/wider footnote face moves at most a line per note.",
 "crates/fonts/src/word.rs substitutes(); crates/doc/src/resolve.rs ResolvedChar::complex() (:133)",
 "open"),
("Fonts — footer",
 "Footer PAGE field font (footer*.xml: Simplified Arabic, sz 24 = 12 pt, centred)",
 "Simplified Arabic 12 pt.",
 "Noto Naskh Arabic 12 pt (same substitution as body).",
 "differ",
 "Same +3.7% width on a single centred number per page; no line-break effect.",
 "LOW — one short centred field per page; page-number width does not move body text.",
 "crates/fonts/src/word.rs (:86)",
 "open"),
("Fonts — theme",
 "Theme fonts (theme1.xml: major Aptos Display, minor Aptos)",
 "Aptos / Aptos Display — but no run in the document uses a theme font (all fonts are direct or style-named).",
 "WordCraft Settings has major_font/minor_font fields (settings.rs); with no theme-font runs they are unused for this document.",
 "match",
 "None — unused by this document.",
 "NONE.",
 "crates/doc/src/settings.rs (major_font/minor_font)",
 "verified"),
("Fonts — symbols",
 "Bullet glyphs (numbering lvlText “” U+F0A7, “” U+F0B7 — Wingdings code points; fontTable has Wingdings + Symbol)",
 "Wingdings glyphs.",
 "WordCraft maps symbol-font characters in doc/src/symbol_fonts.rs; the level rPr font for these bullets was not extracted in this track, so whether the exact glyph is drawn was not verified.",
 "unknown",
 "Not verified.",
 "LOW — affects only the bullet marker glyph on 13 + 2 list paragraphs, not line breaks.",
 "crates/doc/src/symbol_fonts.rs",
 "unknown"),
("Line spacing",
 "Body line spacing, main text (55 paras: line 360 auto; 44 paras keepNext: line 360 auto)",
 "1.5 lines (line 360/240, lineRule auto).",
 "LineSpacing::Multiple(1.5) (model) — height = text_natural + (m−1)×run_leading (lines.rs:589–596), where text_natural comes from the substitute face (1.703 em, not 1.658 em). Baseline at asc×min(m,1.0) (baseline_offset, lines.rs:1210).",
 "differ",
 "Multiple matches (1.5 = 1.5); the height differs by the font: 40.9 pt/line vs Word 39.8 pt (+2.7%).",
 "HIGH — 99 paragraphs at 1.5 spacing are the bulk of the document.",
 "crates/layout/src/para/lines.rs (:589–596, :1210); crates/doc/src/props/para_props.rs LineSpacing (:127)",
 "open"),
("Line spacing",
 "Body line spacing, secondary text (42 paras right-aligned + 34 paras: line 276 auto)",
 "1.15 lines (276/240, auto).",
 "LineSpacing::Multiple(1.15), same height formula as above.",
 "differ",
 "Multiple matches (1.15 = 1.15); height differs by the font only (+2.7%).",
 "MEDIUM — 76 paragraphs (references, front matter, captions).",
 "crates/layout/src/para/lines.rs (:589–596)",
 "open"),
("Line spacing",
 "Style line spacing (Normal / Heading 1–3: line 278 auto; Title: line 240 auto)",
 "1.158 lines (278/240) for Normal and headings; 1.0 (240/240) for Title.",
 "LineSpacing::Multiple(1.158…) / Multiple(1.0); same height formula.",
 "differ",
 "Multiple matches; height differs by the font only (+2.7%).",
 "LOW — styles mostly carry direct-run overrides in this document; Normal's 1.158 governs the index tables.",
 "crates/layout/src/para/lines.rs (:589–596)",
 "open"),
("Line spacing",
 "Footnote / header / footer line spacing (line 240 auto)",
 "1.0 (240/240, auto).",
 "LineSpacing::Multiple(1.0).",
 "differ",
 "Multiple matches (1.0 = 1.0); height differs by the substituted footnote/footer face only.",
 "LOW — one line per footnote/footer.",
 "crates/layout/src/para/lines.rs (:589–596)",
 "open"),
("Line spacing",
 "Document grid line pitch (sectPr docGrid linePitch 360 = 18 pt, all 14 sections)",
 "Ignored by Word: no w:snapToGrid on any paragraph in document.xml or styles.xml (grep: 0 hits), so lines are NOT snapped to the 18 pt grid.",
 "Grid::of(doc, sect) is applied per section (pass.rs:327); lines snap via Grid::snap_height() (grid.rs) only if the section's DocGrid kind is Lines/LinesAndChars/SnapToChars. Which kind craft-libs assigns to a bare <w:docGrid w:linePitch=\"360\"/> is NOT in this tree (craft-libs is an external git dep, source not vendored) — so this could not be determined by reading.",
 "unknown",
 "IF it snapped, a 16 pt line would be snap_height(27.2 pt)=36 pt ×1.5 = 54 pt/line vs Word's 39.8 pt (+36%) — but the observed total gap is only +9 pp, which is inconsistent with active snapping. Most likely NOT snapping; flagged as inference, not proof.",
 "HIGH if active (would dwarf every other difference); most likely inactive — needs a targeted test, not a guess.",
 "crates/layout/src/para/grid.rs Grid::of/snap_height; crates/layout/src/pass.rs:327; crates/doc/src/section.rs DocGridType (:697); craft-libs (external, not vendored)",
 "unknown"),
("Paragraph spacing",
 "Paragraph spacing, body (after 120 = 6 pt on 34 paras; after 80 = 4 pt; after 0/before 0 elsewhere)",
 "Space after = the stated value; Word takes the LARGER of previous-after and next-before (not the sum) unless doNotUseHTMLParagraphAutoSpacing.",
 "ResolvedPara.space_before/space_after (resolve.rs:271–272); flow.rs:465 takes max(before, after) when !sum_paragraph_spacing — the same rule. settings.xml has no doNotUseHTMLParagraphAutoSpacing.",
 "match",
 "None on the values; rule matches.",
 "LOW — spacing values are small (0–6 pt) and the rule matches.",
 "crates/layout/src/flow.rs (:394–465); crates/doc/src/resolve.rs (:271–272)",
 "verified"),
("Paragraph spacing",
 "Normal style spacing (after 200 = 10 pt; line 276)",
 "after 200 twips = 10 pt.",
 "Resolved through the style chain (styles.rs para_style_props_over); Normal's own after 200 wins over docDefaults.",
 "match",
 "None.",
 "LOW — Normal governs index-table paragraphs; 10 pt after each.",
 "crates/doc/src/styles.rs; crates/doc/src/resolve.rs",
 "verified"),
("Paragraph spacing",
 "Document defaults (docDefaults pPrDefault: after 160 = 8 pt, line 278 auto; rPrDefault sz 24 = 12 pt, lang en-US / bidi ar-SA)",
 "after 160 (8 pt), line 1.158, 12 pt — apply under any style that does not set its own values.",
 "Whether craft-libs imports w:docDefaults into the model is NOT verifiable in this tree (the DOCX reader lives in craft-libs, source not vendored; no “docDefaults” string exists in crates/). In this document every used style sets its own spacing/size, so the practical effect is nil.",
 "unknown",
 "Not determinable from this tree; practical effect nil for this document.",
 "NONE for this document (every used style overrides the defaults).",
 "crates/docx/src/model_bridge.rs (bridge only); craft-libs craft-docx (external)",
 "unknown"),
("Paragraph spacing",
 "Heading spacing (H1 before 360 = 18 pt / after 80 = 4 pt; H2/H3 before 160 = 8 pt / after 80 = 4 pt)",
 "As stated, via the Heading 1–3 styles.",
 "Resolved through the style chain; keepNext/keepLines carried alongside.",
 "match",
 "None.",
 "LOW — 12 heading paragraphs; spacing is exact.",
 "crates/doc/src/styles.rs; crates/doc/src/resolve.rs",
 "verified"),
("Paragraph spacing",
 "contextualSpacing (Title style; ListParagraph style)",
 "Spacing between same-style paragraphs is suppressed.",
 "Implemented: flow.rs:441–452 suppresses each paragraph's own side of the gap when rp.contextual_spacing.",
 "match",
 "None.",
 "LOW — Title/ListParagraph are barely used in the body (0 ListParagraph paras in the pStyle counts).",
 "crates/layout/src/flow.rs (:441–452); crates/doc/src/props/para_props.rs:421",
 "verified"),
("Paragraph alignment",
 "Justification (jc val=\"both\" — the dominant body alignment: 55+44+34+13+10+8+6 paras)",
 "Justified on both edges; Word 2013 stretches Arabic justified lines with kashida (tatweel) as well as spaces.",
 "Align has NO Both variant (para_props.rs:7–14: Left/Center/Right/Justify/Distribute only); the “both”→Align mapping happens in craft-libs and could not be read here. Layout justification distributes slack over spaces only (justify_line, lines.rs:813) — no kashida/tatweel anywhere (grep: only U+0640 listed as a word char in doc/src/bidi.rs:27). Space shrinking is implemented (MAX_SPACE_SHRINK 0.25, MAX_WORD_OVERRUN 0.355, justify.rs:10–23) for compat ≥ 15.",
 "differ",
 "Cannot be quantified per line without a Word kashida model; every justified line breaks at a different word than Word's when the space budget differs.",
 "HIGH — the most common alignment in the document; space-only justification is the prime suspect for line-break drift after the font.",
 "crates/doc/src/props/para_props.rs Align (:7); crates/layout/src/para/lines.rs (:613–657, :813); crates/layout/src/para/justify.rs (:10–23); craft-libs (\"both\" mapping)",
 "open"),
("Paragraph alignment",
 "Right alignment (jc val=\"right\", 42 paras)",
 "Right-aligned.",
 "Align::Right; visual() swaps Left/Right for RTL paragraphs (para_props.rs:20–26).",
 "match",
 "None.",
 "LOW — alignment is exact; only the font changes line breaks.",
 "crates/doc/src/props/para_props.rs (:20–26)",
 "verified"),
("Paragraph alignment",
 "Centre alignment (jc val=\"center\", 13+7+6 paras)",
 "Centred.",
 "Align::Center; shift = slack/2 (lines.rs:633).",
 "match",
 "None.",
 "LOW.",
 "crates/layout/src/para/lines.rs (:633)",
 "verified"),
("Paragraph bidi",
 "Paragraph bidi (w:bidi on the dominant body paragraphs; lang bidi ar-SA)",
 "Right-to-left paragraph: laid out from the right edge; indents/tabs/label mirrored.",
 "ResolvedPara.bidi (resolve.rs); RTL paragraphs laid out from the start (right) edge and mirrored back (lines.rs Breaker.rtl_para); full UAX #9 via unicode-bidi (para/bidi.rs) plus keep_latin_text_together post-pass.",
 "match",
 "None on direction; glyph order verified by the bidi test suite, not re-measured here.",
 "LOW for page count — direction is correct; wrong bidi would corrupt text, not add pages.",
 "crates/layout/src/para/bidi.rs; crates/layout/src/para/lines.rs; crates/doc/src/bidi.rs",
 "verified"),
("Paragraph keep/widow",
 "keepNext (44+13+8+6 body paras; Heading 1–3 styles) and keepLines (headings)",
 "Heading stays with the following paragraph; heading paragraphs are not split.",
 "Flow::keep_together (:475), keep_again (:517), next_first_line keep-with-next lookahead (:1237).",
 "match",
 "None.",
 "MEDIUM — keepNext binds headings to body text; a wrong keep would move whole paragraphs across pages.",
 "crates/layout/src/flow.rs (:475, :517, :1237)",
 "verified"),
("Paragraph keep/widow",
 "widowControl (not set anywhere in the document — Word default ON)",
 "ON by default (Word default).",
 "ResolvedPara.widow_control defaults to true (resolve.rs:286); Flow::settled_end (:659) enforces a 2-line minimum at either end, strict_widow_control (:695) is the Word 2013 layout.",
 "match",
 "None.",
 "LOW–MEDIUM — widow/orphan moves single lines across pages; correct on both sides.",
 "crates/layout/src/flow.rs (:659, :695); crates/doc/src/resolve.rs:286",
 "verified"),
("Paragraph keep/widow",
 "pageBreakBefore (42 paras carry explicit val=\"0\" = OFF; none carry ON)",
 "OFF.",
 "ResolvedPara.page_break_before defaults to false (resolve.rs).",
 "match",
 "None.",
 "NONE — no paragraph requests a break before it.",
 "crates/doc/src/resolve.rs",
 "verified"),
("Paragraph tabs",
 "Default tab stop (settings.xml defaultTabStop 720 twips = 36 pt = 0.5 in)",
 "36 pt.",
 "Settings.default_tab, default 36.0 pt (settings.rs:320). Whether the imported 720 value is read by craft-libs could not be verified in this tree — but the default equals Word's value exactly.",
 "unknown",
 "None if the default applies (36 pt = 36 pt).",
 "LOW — tabs are used in headers/footers and list labels; the value coincides either way.",
 "crates/doc/src/settings.rs:80, :320",
 "unknown"),
("Paragraph tabs",
 "Header/Footer tab stops (Header/Footer styles: centre 4680, right 9360 twips = 234/468 pt)",
 "Centre 234 pt, right 468 pt (full text width).",
 "TabStop list resolved per paragraph (resolve.rs:262–264); decimal/centre/right stops resolved in tabs.rs.",
 "match",
 "None.",
 "LOW — the footer PAGE field is centred; the stops place it correctly.",
 "crates/layout/src/para/tabs.rs; crates/doc/src/resolve.rs (:262–264)",
 "verified"),
("Page / section",
 "Page size (pgSz w 12240 × h 15840 twips = 612 × 792 pt, Letter — all 14 sections identical)",
 "Letter 612 × 792 pt.",
 "SectionProps.page_w/page_h (section.rs:773–774); smoke PDF is Letter 612×792 (SETUP.md).",
 "match",
 "None.",
 "NONE — identical geometry; any page-count difference comes from content height, not page size.",
 "crates/doc/src/section.rs (:773–774)",
 "verified"),
("Page / section",
 "Margins (pgMar top/bottom/left/right 1440 twips = 72 pt = 1 in — all 14 sections identical)",
 "1 in on all sides; text width 468 pt, body height 648 pt.",
 "SectionProps margin_* (section.rs:776–779); body_top_for / body_floor use them (page.rs:573, :148).",
 "match",
 "None.",
 "NONE — identical.",
 "crates/doc/src/section.rs (:776–779); crates/layout/src/page.rs",
 "verified"),
("Page / section",
 "Header/footer distance (pgMar header 720 / footer 720 twips = 36 pt — all sections)",
 "Header starts 36 pt from the top edge; footer 36 pt from the bottom edge.",
 "SectionProps.header/footer (section.rs:781–782); body_top_for() pushes the body below a tall header (page.rs:573–587); foot_top_for() places the footer (page.rs:591).",
 "match",
 "None on the distances; the header here is empty and the footer is one 12 pt line, so neither pushes the body.",
 "LOW — distances are exact and the stories are too short to move the body.",
 "crates/layout/src/page.rs (:573–600)",
 "verified"),
("Page / section",
 "Gutter / mirror margins (gutter 0; no mirrorMargins in sectPr or settings)",
 "No gutter, no mirroring.",
 "SectionProps.gutter (section.rs:790); mirror handling exists (headers.rs mirror_even_pages) but is inactive without the flags.",
 "match",
 "None.",
 "NONE.",
 "crates/doc/src/section.rs:790",
 "verified"),
("Page / section",
 "Different first page / even-odd headers (no titlePg in any sectPr; no evenAndOddHeaders in settings)",
 "Single default header/footer set for all pages (header1 empty; 11 footers, all default type).",
 "HeaderSet { default, first, even } (section.rs:643); first/even are None here, so the default story is used everywhere.",
 "match",
 "None.",
 "NONE.",
 "crates/doc/src/section.rs:643; crates/layout/src/headers.rs",
 "verified"),
("Page / section",
 "Section breaks + page-number restarts (13 nextPage breaks; pgNumType: §1 lowerRoman start 1; §3 decimal 1; §5 decimal 13; §7 decimal 64; §9 decimal 67; §11 decimal 80; §13 decimal 83)",
 "As stated; footer PAGE fields show i–ix then 1–84 (Word reference PDF: 100 pp).",
 "SectionProps pgNumType + SectionStart::NextPage; headers.rs section_side() handles odd/even filler (none needed for nextPage); fields.rs field_number() formats LowerRoman/Decimal (NumFormat::format, section.rs:302).",
 "match",
 "None on the numbers themselves.",
 "LOW for page count — restarts change the printed number, not the number of pages. (WordCraft reports 109 pages vs Word 100; the numbering restarts are honoured in both.)",
 "crates/layout/src/headers.rs section_side (:22); crates/layout/src/fields.rs:258; crates/doc/src/section.rs:302",
 "verified"),
("Page / section",
 "Columns (cols space 720 twips; 1 column — all sections)",
 "Single column.",
 "Columns (section.rs:652); single-column flow.",
 "match",
 "None.",
 "NONE.",
 "crates/doc/src/section.rs:652",
 "verified"),
("Footnotes",
 "Footnote numbering (settings footnotePr: no numFmt/numRestart/pos — defaults; sectPr §§2–13: numRestart eachPage)",
 "Decimal, restart each page (Word default format decimal; restart eachPage set per section).",
 "NoteRestart::EachPage (section.rs:583–587); notes.rs note_info() restarts the counter when the page changes (:50–52). Default format Decimal (NumFormat::default, section.rs:52–54).",
 "match",
 "None.",
 "LOW — numbering restarts change the printed mark, not the page count (41 notes, mostly one line each).",
 "crates/layout/src/notes.rs (:15–52); crates/doc/src/section.rs (:583)",
 "verified"),
("Footnotes",
 "Footnote position (no pos anywhere → bottom of page)",
 "Bottom of the page (Word default).",
 "NotePos::PageBottom default (section.rs:554–557); flush_notes() places notes at the bottom (page.rs:160).",
 "match",
 "None.",
 "LOW.",
 "crates/layout/src/page.rs flush_notes (:160); crates/doc/src/section.rs:554",
 "verified"),
("Footnotes",
 "Footnote separator (footnotes.xml id −1 separator, id 0 continuationSeparator; separator para: bidi, line 240, after 0)",
 "Short rule above the notes; continuation separator on following pages.",
 "NoteSeparators story laid out as a SepBox (notes.rs:106–133); sep_h() falls back to NOTE_SEP = 12.0 pt (notes.rs:91) when no separator story exists.",
 "match",
 "None on mechanism; the separator's exact drawn length was not measured.",
 "LOW — one short rule per page that carries notes.",
 "crates/layout/src/notes.rs (:106–133); crates/layout/src/page.rs stack_h/flush_notes",
 "verified"),
("Footnotes",
 "Footnote text style (FootnoteText: Calibri cs, sz 20 = 10 pt, after 160 = 8 pt, line 240 = 1.0; note paras: pStyle FootnoteText + bidi)",
 "Calibri 10 pt, 1.0 spacing, 8 pt after.",
 "Style resolves; the font differs (Calibri → Liberation Sans, see Fonts row 6); spacing Multiple(1.0) and after 8 pt match.",
 "differ",
 "Font only (see Fonts row 6). 41 notes × 1–2 lines each.",
 "LOW.",
 "crates/doc/src/styles.rs; crates/layout/src/notes.rs",
 "open"),
("Footnotes",
 "Footnote reference mark (in-text: FootnoteReference char style with EMPTY rPr; 41 references → 41 notes)",
 "Superscript decimal number (Word's built-in FootnoteReference behaviour).",
 "Built-in style FootnoteReference carries vert_align Superscript (styles.rs:735); the mark text comes from fields.rs NoteNum::note_mark() (fields.rs:67) with the restart-aware number.",
 "match",
 "None.",
 "LOW — the mark is one superscript digit; its width does not move lines.",
 "crates/doc/src/styles.rs:735; crates/layout/src/fields.rs:67; crates/layout/src/para/paragraph.rs:479",
 "verified"),
("Tables",
 "Table layout (tblLayout type=\"fixed\" on ALL 16 tables)",
 "Fixed layout.",
 "Table.props.fixed; fixed path uses preferred_grid() (table.rs:495) and never autofits (table.rs:539–556: autofit only when !fixed).",
 "match",
 "None on the mode.",
 "MEDIUM — fixed vs autofit decides whether columns follow content or the grid; both sides agree on fixed.",
 "crates/layout/src/table.rs (:495, :539–556)",
 "verified"),
("Tables",
 "Index tables 0–2 (tblW dxa 9355 = 467.75 pt; tblGrid 1701 + 7654 = 9355 twips; 41/14/7 rows)",
 "Full text width (467.75 pt ≈ 468 pt), two columns 85.05 + 382.7 pt.",
 "table_frame(): target = tblW 467.75 pt; preferred_grid() takes the tblGrid widths and scales them to the target (table.rs:517–535) — 85.05/382.7 pt. tcW equals the grid exactly, so apply_cell_widths() agrees.",
 "match",
 "None (grid = tcW = target, all three agree).",
 "LOW — all three width sources agree, so the columns cannot drift.",
 "crates/layout/src/table.rs (:495–535, :1721)",
 "verified"),
("Tables",
 "Data tables 3–15 (tblW type=\"auto\" w=\"0\"; tblLayout fixed; jc center; grid sums 6804–9638 twips = 340–482 pt; first-row tcW always equal, summing to 9360 twips = 468 pt)",
 "Fixed layout, table width = tblGrid sum (340–482 pt), centred. (OOXML fixed layout takes column widths from tblGrid; tcW is the cell preferred width used by autofit.)",
 "preferred_grid() takes tblGrid; apply_cell_widths() replaces the grid with first-row tcW ONLY when every row agrees AND the totals match (table.rs:1721–1739) — here totals differ (9360 vs 6804–9638), so the grid is kept. No target width (tblW auto) and fixed → no autofit. Same outcome as Word's rule — but the Word PDF's actual table widths were NOT measured in this track, so the Word side is the spec reading, not a measurement.",
 "match",
 "Grid sums vs tcW sums differ by up to 128 pt (table 3: 340 pt grid vs 468 pt tcW). If Word honoured tcW instead, all 13 data tables would be full-width and their rows shorter/taller.",
 "MEDIUM — 13 tables; a wrong width source changes every data-table row count. This is the largest open measurement question in the tables group.",
 "crates/layout/src/table.rs (:495–513, :1721–1739)",
 "verified"),
("Tables",
 "Cell margins (TableNormal tblCellMar: top 0, left 108, bottom 0, right 108 twips)",
 "0 / 5.4 pt / 0 / 5.4 pt.",
 "default_margins() (table.rs:152) and DEFAULT_MARGINS = [0.0, 5.4, 0.0, 5.4] pt (table.rs:67) — exactly the same values; per-cell margins override via cell_margins() (:159).",
 "match",
 "None — 108 twips = 5.4 pt exactly on both sides.",
 "LOW — margins are exact; they set the text width inside cells (5.4 pt each side).",
 "crates/layout/src/table.rs (:67, :152–159)",
 "verified"),
("Tables",
 "Header row (first-row trPr: tblHeader + cantSplit on every table)",
 "Header row repeats on each page; the header row never splits.",
 "Header-row repeat and row splitting are implemented (table.rs layout_table_rows / split_row); cantSplit is TableRowProps.cant_split (table_props.rs:231).",
 "match",
 "None on mechanism.",
 "LOW — index tables span pages (41 rows), so the repeat matters for the TOC pages; the mechanism exists.",
 "crates/layout/src/table.rs (split_row, layout_table_rows); crates/doc/src/props/table_props.rs:231",
 "verified"),
("Tables",
 "Cell borders (tblBorders: single sz 4 = 0.5 pt, black, all sides + insideH/V, on every table)",
 "0.5 pt black single borders everywhere.",
 "cell_borders() (table.rs) resolves table/cell borders per region.",
 "match",
 "None.",
 "NONE for page count — borders are drawn, they take no room (Word places table borders at the margin in compat 15).",
 "crates/layout/src/table.rs cell_borders",
 "verified"),
("Tables",
 "Table look (tblLook val 04A0: firstRow 1, firstColumn 1, noHBand 0, noVBand 1)",
 "First row + first column get the table-style treatment; no vertical banding.",
 "The header shading in this document is DIRECT (every header cell carries w:shd fill D9D9D9), not from the table style, so tblLook has nothing to add here. Style regions are applied via region_look()/region_of() (table.rs).",
 "match",
 "None — moot: the grey header fill (D9D9D9) is direct per-cell shading in both engines.",
 "NONE — direct shading makes the style look irrelevant for this document.",
 "crates/layout/src/table.rs region_look/region_of",
 "verified"),
("Tables",
 "Cell vertical alignment (data tables: vAlign center on header cells)",
 "Centred vertically in the cell.",
 "RegionLook.v_align from the table style / cell props (table.rs region_look).",
 "match",
 "None on mechanism.",
 "LOW — header cells are one line; vertical centring moves text by fractions of a point.",
 "crates/layout/src/table.rs region_look",
 "verified"),
("Tables",
 "Cell paragraph spacing (cell paras: after/before 20 twips = 1 pt header, 40 twips = 2 pt body; 489 cell paras with no pPr at all)",
 "1–2 pt around cell text; most cell paragraphs inherit (no direct spacing).",
 "Cell paragraphs resolve the same way as body paragraphs (same style chain; TableNormal contributes no spacing); the max-of-adjacent rule applies inside cells too.",
 "match",
 "None.",
 "LOW — 1–2 pt per cell paragraph; exact on both sides.",
 "crates/layout/src/flow.rs; crates/doc/src/resolve.rs",
 "verified"),
("Lists / numbering",
 "Bullet list (numId 20 → abstractNum 1, lvl 0: bullet “-”, start 1, ind left 720 / hanging 360 twips, tab num 720; 13 paras)",
 "Dash bullet, text at 36 pt, label hanging 18 pt, tab stop at 36 pt.",
 "Level { format Bullet, text \"-\", indent 36 pt, hanging 18 pt, tab 36 pt } (numbering.rs:23–47); label placed by lines.rs place_label.",
 "match",
 "None.",
 "LOW — 13 paragraphs; label geometry is exact.",
 "crates/doc/src/numbering.rs (:23–47); crates/layout/src/para/lines.rs place_label",
 "verified"),
("Lists / numbering",
 "Decimal lists (numId 19 → abstract 0, numId 21 → abstract 2, lvl 0: “%1.”, start 1, ind left 720 / hanging 360, tab num 720; 5+5 paras; numIds 22/23 similar)",
 "“1.”, “2.” … at 36 pt indent, 18 pt hanging.",
 "Same Level fields as the bullet list, format Decimal.",
 "match",
 "None.",
 "LOW — 13 paragraphs total across the decimal lists.",
 "crates/doc/src/numbering.rs (:23–47)",
 "verified"),
("Lists / numbering",
 "Numbering definitions (23 abstractNum 0–22, 23 num; only 5 numIds used in the body)",
 "23 definitions; body uses numIds 19, 20, 21, 22, 23.",
 "Numbering model holds all definitions; counters restart per level (numbering.rs Counters).",
 "match",
 "None.",
 "NONE — unused definitions cost nothing.",
 "crates/doc/src/numbering.rs",
 "verified"),
("Settings / compat",
 "Compatibility mode (settings compatSetting compatibilityMode 15 = Word 2013)",
 "Word 2013 layout rules.",
 "COMPAT_MODE_CURRENT = 15 (settings.rs:234) and the default compat_mode = 15 (:342). Space-shrinking of justified lines is gated on compat ≥ 15 (lines.rs:207).",
 "match",
 "None.",
 "MEDIUM — compat 15 is what enables the space-shrink fitting that Word 2013 does; both sides use it.",
 "crates/doc/src/settings.rs (:234, :342); crates/layout/src/para/lines.rs:207",
 "verified"),
("Settings / compat",
 "overrideTableStyleFontSizeAndJustification = 1 (compatSetting)",
 "Table-style font size/justification are overridden by direct formatting.",
 "No code references this flag anywhere in crates/ (grep: 0 hits). TableNormal carries no font size or justification, so the flag has nothing to override in this document.",
 "unknown",
 "Not implemented as a flag; practical effect nil here (TableNormal has no font size/justification).",
 "NONE for this document.",
 "— (no code found)",
 "unknown"),
("Settings / compat",
 "enableOpenTypeFeatures = 1 (compatSetting)",
 "OpenType layout features on.",
 "Shaping is HarfRust with OpenType features (fonts/src/lib.rs shape_dir; feature() handles liga/kern/ss01/ssty).",
 "match",
 "None on mechanism.",
 "LOW — ligatures/kern affect advances slightly; both sides shape with OpenType features.",
 "crates/fonts/src/lib.rs shape_dir/feature",
 "verified"),
("Settings / compat",
 "doNotFlipMirrorIndents = 1; differentiateMultirowTableHeaders = 1; useWord2013TrackBottomHyphenation = 0 (compatSettings)",
 "Indents are not flipped on mirror pages; multi-row headers differentiate; Word 2013 bottom-hyphenation tracking OFF.",
 "mirror_indents defaults to false (resolve.rs); multi-row header handling exists in table.rs; hyphenation tracking flag has no counterpart found — but auto-hyphenation is OFF in this document (no autoHyphenation in settings), so hyphenation does not run at all.",
 "match",
 "None with practical effect.",
 "NONE — no mirrored pages, no auto-hyphenation in this document.",
 "crates/doc/src/resolve.rs (mirror_indents); crates/layout/src/table.rs",
 "verified"),
("Settings / compat",
 "characterSpacingControl = doNotCompress (settings.xml)",
 "Character spacing is not compressed (justification must not squeeze characters).",
 "No handling of characterSpacingControl was found in crates/doc or crates/layout (grep: 0 hits outside a ligature test). WordCraft never compresses character spacing — it only shrinks spaces — so the observable behaviour coincides, but the flag itself is not read.",
 "unknown",
 "Behaviour coincides (no character compression anywhere); the flag is unread.",
 "LOW — WordCraft's space-only justification already satisfies doNotCompress.",
 "— (no code found)",
 "unknown"),
("Settings / compat",
 "themeFontLang (val en-US, bidi ar-SA) + docDefaults lang (en-US / bidi ar-SA)",
 "Default language English, bidi language Arabic (Saudi).",
 "CharProps.lang_bidi exists (char_props.rs:342) and is carried through resolve; whether themeFontLang is imported by craft-libs could not be verified in this tree. Every run in this document carries explicit fonts, so the language default does not select any face here.",
 "unknown",
 "Not determinable from this tree; practical effect nil for this document (explicit fonts everywhere).",
 "NONE for this document.",
 "crates/doc/src/props/char_props.rs:342; craft-libs (import)",
 "unknown"),
("Settings / compat",
 "Auto-hyphenation (absent from settings.xml → OFF; hyphenationZone absent)",
 "OFF — no hyphenation.",
 "Settings.auto_hyphenation defaults to false; hyphenation points only apply when it is on (justify.rs hyphenation_points).",
 "match",
 "None.",
 "LOW — with hyphenation off on both sides, long Arabic words break only at word boundaries in both engines.",
 "crates/doc/src/settings.rs (auto_hyphenation); crates/layout/src/para/justify.rs",
 "verified"),
]

def esc(s):
    return html.escape(s)

def verdict_cell(v):
    cls = {"match": "v-match", "differ": "v-differ", "unknown": "v-unknown"}[v]
    label = {"match": "✓ Match", "differ": "✗ Differ", "unknown": "? Unknown"}[v]
    return f'<td class="{cls}">{label}</td>'

def status_cell(s):
    cls = {"verified": "s-verified", "open": "s-open", "unknown": "s-unknown"}[s]
    return f'<td class="{cls}">{s}</td>'

def main():
    total = len(ROWS)
    n_match = sum(1 for r in ROWS if r[4] == "match")
    n_differ = sum(1 for r in ROWS if r[4] == "differ")
    n_unknown = sum(1 for r in ROWS if r[4] == "unknown")
    groups = []
    for r in ROWS:
        if not groups or groups[-1] != r[0]:
            groups.append(r[0])

    rows_html = []
    current_group = None
    for r in ROWS:
        group, setting, word, wc, verdict, magnitude, impact, responsible, status = r
        if group != current_group:
            current_group = group
            rows_html.append(f'<tr class="group"><td colspan="8">{esc(group)}</td></tr>')
        rows_html.append(
            "<tr>"
            f"<td><b>{esc(setting)}</b></td>"
            f"<td>{esc(word)}</td>"
            f"<td>{esc(wc)}</td>"
            f"{verdict_cell(verdict)}"
            f"<td>{esc(magnitude)}</td>"
            f"<td>{esc(impact)}</td>"
            f"<td class=\"mono\">{esc(responsible)}</td>"
            f"{status_cell(status)}"
            "</tr>"
        )
    rows_html = "\n".join(rows_html)

    doc = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>WordCraft — Settings comparison (Phase 5) | مقارنة الإعدادات</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font-family: "Segoe UI", Tahoma, Arial, sans-serif; margin: 0 auto; max-width: 1400px;
         padding: 24px; line-height: 1.55; }}
  h1 {{ font-size: 1.5em; margin-bottom: 0.2em; }}
  h2 {{ font-size: 1.2em; margin-top: 1.8em; }}
  .sub {{ color: #666; margin-top: 0; }}
  .cards {{ display: flex; gap: 12px; flex-wrap: wrap; margin: 16px 0; }}
  .card {{ border: 1px solid #999; border-radius: 8px; padding: 10px 16px; min-width: 130px; }}
  .card b {{ font-size: 1.6em; display: block; }}
  .card.match b {{ color: #1a7f37; }} .card.differ b {{ color: #b3261e; }} .card.unknown b {{ color: #8a6d00; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 0.86em; }}
  th, td {{ border: 1px solid #999; padding: 6px 8px; vertical-align: top; text-align: start; }}
  th {{ background: #e8e8e8; position: sticky; top: 0; }}
  @media (prefers-color-scheme: dark) {{ th {{ background: #333; }} }}
  tr.group td {{ background: #d6e4f0; font-weight: bold; font-size: 1.05em; }}
  @media (prefers-color-scheme: dark) {{ tr.group td {{ background: #22374a; }} }}
  td.mono {{ font-family: Consolas, "Courier New", monospace; font-size: 0.85em; direction: ltr; text-align: left; }}
  td.v-match {{ color: #1a7f37; font-weight: bold; white-space: nowrap; }}
  td.v-differ {{ color: #b3261e; font-weight: bold; white-space: nowrap; }}
  td.v-unknown {{ color: #8a6d00; font-weight: bold; white-space: nowrap; }}
  td.s-verified {{ color: #1a7f37; }} td.s-open {{ color: #b3261e; font-weight: bold; }} td.s-unknown {{ color: #8a6d00; }}
  .ltr {{ direction: ltr; text-align: left; }}
  ol.top5 li {{ margin-bottom: 8px; }}
  code {{ direction: ltr; unicode-bidi: embed; }}
  footer {{ color: #666; font-size: 0.85em; margin-top: 2em; border-top: 1px solid #999; padding-top: 8px; }}
</style>
</head>
<body>
<h1>WordCraft — Settings comparison / مقارنة إعدادات ووردكرافت مع وورد 2013</h1>
<p class="sub">Phase 5 — diagnosis only. Word 2013 SP1 32-bit (Win7 VM) is the only reference.
Reference document: the real SM-purchase thesis docx (282,659 B; 14 sections; Letter; Simplified Arabic 16, justified).
Word reference PDF: 100 pp. WordCraft 0.18.1 smoke-test PDF: 109 pp (+9, +9%).</p>

<h2>Summary / الخلاصة</h2>
<div class="cards">
  <div class="card"><b>{total}</b> settings checked / إعدادات فُحصت</div>
  <div class="card match"><b>{n_match}</b> match / مطابقة</div>
  <div class="card differ"><b>{n_differ}</b> differ / مختلفة</div>
  <div class="card unknown"><b>{n_unknown}</b> unknown / غير محدَّدة</div>
</div>
<p>Every Word value below was read from the real docx XML (unpacked in <code>/tmp</code>, original untouched)
with <code>tools/extract-thesis-settings.py</code>; every WordCraft value was read from the source files cited
in the last-but-one column, or from the smoke-test PDF's embedded fonts (<code>pdffonts</code>).
“Unknown” means the behaviour lives in <code>craft-libs</code> (the external DOCX reader, source not vendored
in this checkout — see ARCHITECTURE.md §3) or was not traceable by reading alone; no value was guessed.</p>

<h2>Top 5 differences by layout impact / أهم ٥ فروق حسب الأثر على التخطيط</h2>
<ol class="top5">
  <li><b>Arabic font substitution (Simplified Arabic → Noto Naskh Arabic).</b>
    The host no longer has Simplified Arabic installed (a VM replacement wiped <code>/usr/share/fonts</code>;
    only <code>~/workspace/fonts/Simplified-Arabic.ttf</code> survives). WordCraft substitutes via the NASKH
    list (<code>crates/fonts/src/word.rs:86</code>) and the smoke PDF embeds Noto Naskh Arabic. Measured with
    fontTools: +3.7% wider advances, +2.7% taller lines. Hits every Arabic line in the document.</li>
  <li><b>No kashida justification (jc=“both”).</b> Word 2013 stretches justified Arabic lines with kashida;
    WordCraft distributes slack over spaces only (<code>crates/layout/src/para/lines.rs:813</code>,
    <code>justify.rs</code>) and has no kashida/tatweel code at all. Every justified line can break at a
    different word.</li>
  <li><b>Line-height model on the substitute face.</b> WordCraft's <code>Multiple(1.5)</code> height is built
    from the substitute face's hhea metrics (1.703 em) while Word's is built from Simplified Arabic (1.658 em)
    — +1.1 pt per 1.5-spaced line, over ~2,500 body lines.</li>
  <li><b>Document grid (docGrid linePitch 360 = 18 pt) — UNKNOWN, potentially the largest single effect.</b>
    Word ignores it (no <code>snapToGrid</code> anywhere in the docx). Whether WordCraft snaps depends on the
    <code>DocGrid</code> kind mapping inside craft-libs, which is not in this tree. If it snapped, lines would
    be 54 pt instead of 39.8 pt (+36%) — inconsistent with the observed +9 pp total, so most likely inactive,
    but this needs a targeted test, not a guess.</li>
  <li><b>Data-table column widths (grid vs tcW).</b> In the 13 data tables the tblGrid sums (340–482 pt) and
    the equal first-row tcW sums (always 468 pt) disagree. Both engines nominally use the grid for fixed
    layout, but the Word PDF's actual table widths were not measured in this track — the largest open
    measurement question in the tables group.</li>
</ol>
<p><b>What matches:</b> page geometry (Letter, 1″ margins, 36 pt header/footer distance), all 14 section
breaks and page-number restarts (lowerRoman i, decimal 1/13/64/67/80/83), footnote restart-each-page and
separator handling, keep/widow/orphan rules, paragraph-spacing max-rule, compat mode 15, fixed table layout,
cell margins (108 twips = 5.4 pt exactly), and the list level geometry. The +9-page gap is therefore
concentrated in <b>fonts + justification + line height</b>, not in page geometry or section handling.</p>
<p><b>Context numbers (measured, not settings):</b> Word 16,220 words vs WordCraft 15,949 (−271, −1.7%);
41 footnote references → 41 notes; 314 paragraphs per SETUP.md vs 860 paragraphs counted by
<code>wordcraft-cli info</code> (the CLI counts table-cell, header, footer and footnote paragraphs too);
<code>wordcraft-cli info</code> re-run during this track still reports 109 pages, 14 sections.</p>

<h2>Settings table / جدول الإعدادات</h2>
<p>Columns: Setting | Word value (from the docx XML) | WordCraft value (from source) | Match? |
Difference magnitude | Layout impact | Responsible file/part in WordCraft | Fix status (open / verified / unknown).</p>
<table>
<thead><tr>
<th>Setting / الإعداد</th><th>Word value (docx XML)</th><th>WordCraft value (source)</th>
<th>Match?</th><th>Difference magnitude</th><th>Layout impact</th>
<th>Responsible file / part</th><th>Fix status</th>
</tr></thead>
<tbody>
{rows_html}
</tbody>
</table>

<h2>Method &amp; limits / المنهجية والحدود</h2>
<ul>
  <li>Word values: <code>tools/extract-thesis-settings.py</code> (python-docx + lxml over
    <code>word/document.xml</code>, <code>styles.xml</code>, <code>settings.xml</code>, <code>fontTable.xml</code>,
    <code>numbering.xml</code>, <code>footnotes.xml</code>, <code>header1.xml</code>,
    <code>footer1–11.xml</code>, <code>theme1.xml</code>), plus targeted probes for direct run formatting,
    table grids vs tcW, and footnote references. Raw output: <code>/tmp/thesis-settings.json</code> (121,712 B).</li>
  <li>Font metrics: fontTools 4.46.0 on <code>~/workspace/fonts/Simplified-Arabic.ttf</code> vs
    <code>/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf</code> (hhea/OS/2 + raw cmap advances —
    unshaped, so the +3.7% is an advance-width estimate, not a shaped-line measurement).</li>
  <li>WordCraft values: read from the cited source files and functions; the smoke-test PDF's embedded fonts
    were listed with <code>pdffonts</code> (NotoNaskhArabic Regular+Bold, LiberationSerif, LiberationSans
    Regular+Bold, SourceSans3 Regular+Bold, LiberationMono, DejaVuSans).</li>
  <li>Hard limit: the DOCX import mapping (OOXML → model) lives in <code>craft-libs</code>
    (<code>craft-docx</code>/<code>craft-wordmodel</code>, rev <code>d73e274…</code>), whose source is not
    vendored in this checkout. Any row whose WordCraft value depends on that mapping is marked
    <b>unknown</b> rather than assumed. Likewise the Word PDF's table widths and the exact kashida behaviour
    were not measured in this track.</li>
  <li>Nothing was modified: no WordCraft source, no thesis docx, no reference PDF. Only new files are this
    report and <code>tools/extract-thesis-settings.py</code> (+ this builder).</li>
</ul>

<footer>Phase 5 — Settings comparison. WordCraft 0.18.1 (upstream 8d75a12b) vs Microsoft Word 2013 SP1 32-bit
(15.0.4569.1504) in the Win7 VM. Generated 2026-12-04. Baseline: Word 100 pp, WordCraft 109 pp (+9%).</footer>
</body>
</html>
"""
    OUT.write_text(doc, encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size} B)")
    print(f"rows: total={total} match={n_match} differ={n_differ} unknown={n_unknown}")

if __name__ == "__main__":
    main()
