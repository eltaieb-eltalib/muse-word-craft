# Round 4 — Phase 10 theme plumbing + the paragraph-mark spaces line

**Verdict: the cover spill CLOSED. WordCraft now renders the SM thesis at
101 pp vs Word's 100 pp (SSIM mean 0.8456, r7) — down from 102 pp (r5/r6).**
The year "2026م" is back on p1. The remaining +1 is the Ch2 split at
Word p42 → WC [42, 43], which needs the shaping-width investigation
(round 3 §3), not more theme work.

Two fixes landed in this round, and the second one was not in the plan:
the theme plumbing alone moved the cover by the predicted 30.7 pt but the
year still spilled, because a *second* cause was hiding behind it — the
year paragraph's 36 pt paragraph mark inflating its spaces-only first line.
Both are fixed, both are measured, both are guarded by tests that fail
without them.

Reference files verified unchanged at the end of this round:
- docx md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF md5
  `bc2d013b38c5b3504a7010d0cf948103` (both match the recorded values).
- Pristine upstream clone `~/workspace/.wordcraft-upstream/` untouched
  (`git status` clean).
- Simplified Arabic installed (`/usr/share/fonts/truetype/simplified-arabic/simpo.ttf`,
  124,628 B, v5.92) and `fc-list` confirms it.

## 1. Fix A — Phase 10 theme plumbing (line height from `w:cstheme`)

Round 3 proved the three cover paragraphs whose runs carry
`w:cstheme="majorBidi"` get their line height from the theme font, not the
explicit `cs` font: Word uses Times New Roman metrics (1.107×), WC used
Simplified Arabic (1.658×). The fix plumbs the theme through the engine so
a run's line-height font resolves through the theme when it carries
`cstheme` — **line height only; glyphs stay in the explicit `cs` font**.
Nothing is hardcoded: the theme font is resolved the way Word does it.

### What changed

- **wordcraft-doc** — `crates/doc/src/props/char_props.rs`: new `ThemeFont`
  enum mirroring craft-libs exactly (same 8 variants, same serde
  `camelCase`, `as_str`/`parse`/`is_major`/`is_latin`/`is_bidi`); added
  `font_cs_theme: Option<ThemeFont>` to `CharProps` (right after
  `font_cs`), plus `font_ea_theme` likewise (kept for round trip; layout
  does not resolve it yet). Exported in `crates/doc/src/props.rs`.
- **wordcraft-doc** — `crates/doc/src/resolve.rs`: `ResolvedChar` gained
  `font_cs_theme` and **`font_cs_theme_direct`** (see §2 — only a run's
  OWN `w:cstheme` counts). `complex()` carries both.
- **wordcraft-doc** — NEW `crates/doc/src/theme.rs`: `ThemeFonts` parsed
  from the model passthrough (`wordcraft:theme.fonts`, which craft-libs
  already stores — lines `{major|minor}\t{face|script}\t{which|script}\t{face}`);
  `ThemeFonts::resolve(slot, script, settings)` mirrors craft-libs'
  `bidi_theme_font` (per-script font → theme `a:cs` → Times New Roman for
  Bidi; Latin script → settings major/minor font). `Document::theme_font`
  returns `None` when the document carries no theme fonts. 5 unit tests.
- **wordcraft-fonts** — `crates/fonts/src/script.rs`: new `theme_script(text)`
  (first char with a real script, `short_name()`; skips Common/Inherited/
  Unknown; Hiragana/Katakana/Bopomofo → Han) + test. `crates/fonts/src/word.rs`:
  new `line_metrics_no_gap(face)` — same fallback chain as `line_metrics`
  but **without the lineGap**. The theme line-height path must leave the
  gap out: Word's Basmala box is 26.58 = TNR (1825+443)/2048×24 with no
  gap; with the 87-unit gap it would be 27.60. The general
  `line_metrics()` is unchanged (round 3 left its gap question open).
  Test `a_theme_fonts_line_leaves_the_gap_out` (Liberation Serif no-gap
  (1825,443) → 26.578 pt @24pt; with gap (1912,443) → 27.60).
- **wordcraft-layout** — `crates/layout/src/para/model.rs`, `builder.rs`,
  `paragraph.rs`: `StyleRun` gained `line_face: Option<FaceRef>` (line-height
  face only; glyphs stay in `face`); `style()` gained a 4th parameter;
  when `Some`, `(ascent, descent)` come from `line_metrics_no_gap(line_face)`.
  New `theme_line_face(&rc_cs, text)` helper in `builder.rs`: resolves the
  slot through `doc.theme_font(slot, theme_script(text))`, then
  `word::resolve(name, cs.bold, cs.italic).face`. The style-cache key hash
  includes the line face, and the bucket confirmation checks it.
- **Bridge — no code needed.** `crates/docx/src/model_bridge.rs` converts
  CharProps via `serde_json` between craft-wordmodel and wordcraft-doc; both
  `ThemeFont` enums serialize identically (`"majorBidi"` etc.) and both
  CharProps have `font_cs_theme` / `font_ea_theme` with the same camelCase
  names, so the field flows through unchanged. Verified empirically:
  `wordcraft-cli inspect` shows `fontCsTheme: 'majorBidi'` on the cover runs.

### Documented limitation (craft-libs change needed, not vendored)

`bidi_script` (settings `themeFontLang` bidi — here `ar-SA` → Arab) lives
only in craft-libs' reader `PropCtx` (`read/parts.rs:272`); no `themeFontLang`
field exists in craft-wordmodel or wordcraft-doc Settings. So the script
for bidi resolution is derived from the run's text characters on the
WordCraft side (`theme_script`). The exact craft-libs change needed is to
carry `bidi_script` / `themeFontLang` into Settings, and ideally resolve
`font_cs_theme` at read time. craft-libs is NOT vendored into this repo.

## 2. The inherited-slot trap — only a run's OWN `w:cstheme` counts

The first render with the theme fix came out at **77 pages**. Root cause,
found by direct XML inspection: `w:cstheme` is **inherited**, not only
direct. `word/styles.xml` has 22× `majorBidi` + 4× `minorBidi` in styles
(Heading1–9 + Heading1Char–9Char + Title/TitleChar + Subtitle/SubtitleChar
= majorBidi; Quote, ListParagraph, IntenseQuote = minorBidi) and
`w:docDefaults` has `w:cstheme="minorBidi"` for **every** run. So the
resolved slot was present on essentially every run: minorBidi/Arab → theme
minorFont Arab = **Arial**; headings got majorBidi → Times New Roman.
Word does NOT do this: a heading's pitch measured in Word p13 is 39.79 pt
(SimpArab 1.5×, not TNR), and body text is SimpArab.

**Refined rule (measured in Word): only a run's OWN `w:cstheme` (its own
`w:rPr`) drives the line-height font; an inherited slot (docDefaults or
style) does NOT.** Evidence: Word p13 heading "2-1 مشكلة البحث" (Heading3
style, inherits majorBidi) has pitch 39.79/43.8 pt like body, not TNR;
p10's paragraph-mark `cstheme` alone does not change it (round 3).

Correction: `ResolvedChar::font_cs_theme_direct` is set in
`resolve_char_in` from the run's own `c.font_cs_theme` **before** overlay
(not from the resolved `cp`), and `theme_line_face` reads it. New test
`only_a_runs_own_cstheme_counts_for_the_line_height` (doc): defaults
minorBidi + a "Head" style majorBidi — a run with no own slot has
resolved=MinorBidi/direct=None; in the Head style resolved=MajorBidi/
direct=None; a run naming majorBidi itself has both=MajorBidi; a run
naming minorBidi over Head has both=MinorBidi. **Test-failure check:**
temporarily changing the call to `cp.font_cs_theme` (resolved) made this
test FAIL at resolve.rs:587, then reverted — the test guards the
direct-only behaviour.

Model check after the correction (`wordcraft-cli inspect`): 307 paragraphs;
direct majorBidi runs = **11 runs in 7 paragraphs** (p0 Basmala 3 runs,
p7 2, p9 1, p11 2, plus 3 more); heading paragraphs have
`fontCsTheme=[None]` — correct.

## 3. The theme fix moved the cover — but the year still spilled (r6)

Second render (r6, 102 pp): the three theme lines' *pitches* now match
Word, but the year was still alone on p2.

| | Word | r5 | r6 | r7 |
|---|---|---|---|---|
| Basmala → next baseline | 38.88 | 45.07 | 38.78 | 38.78 |
| Supervisor baseline | 667.54 | 694.82 | 664.00 | 664.00 |
| Supervisor bottom | 675.25 | — | 671.65 | 671.65 |
| Year | on p1 (base 714.30) | on p2 | on p2 (base 125.87) | **on p1 (base 710.23)** |
| Total pages | 100 | 102 | 102 | **101** |

The supervisor moved **−30.82 pt** (694.82 → 664.00), exactly round 3's
predicted +30.7 pt excess. The glyph-box heights reported by PyMuPDF still
show Basmala h=39.79 (r5/r6/r7) vs Word 26.56, and «إعداد الطالبة:» /
«إشراف:» h=26.52 vs Word 17.67 — those are **glyph ink heights** (the
glyphs correctly stay in Simplified Arabic), not line pitches, so they are
expected to stay. Do not treat them as the line height; the pitch is the
layout-relevant measure.

With the supervisor bottom at 671.65, 48.35 pt of room remained to the
720 pt text-area bottom, and the year line is 15.54 pt — it should have
fit. It did not, so p11's own line height in WC had to be much taller
than 15.54 pt.

## 4. Fix B — the paragraph-mark spaces line (the second cause)

p11 (the year paragraph) wraps to **two** lines: a spaces-only first line
(the `<w:tab/>` + ~147 spaces) and the year line. In r6 the spaces line
was **41.40 pt** tall; in Word it is ~16.64 pt. That 41.40 pt is what kept
the year off p1.

Root cause: p11's paragraph mark (`w:pPr/w:rPr`) carries
`w:sz w:val="72"` = **36 pt**, while its runs are 14 pt. Every other
paragraph checked has its mark size equal to its runs (p0 24/24, p7 16/16,
p10 16/16, p161/p162/p200 16/16) — p11's 36 pt mark is anomalous (the
student evidently set the paragraph's font size to 36 pt once and then set
the runs to 14 pt, leaving the mark behind). `extents()` in
`layout/src/para/lines.rs` fell back to the paragraph mark's height for
**any** line with no text clusters — including a spaces-only line in a
non-empty paragraph — so the spaces line took the 36 pt mark's height.

Word does not do that. The old comment in `extents()` claimed "a line of
only them takes the paragraph mark's", citing a Word measurement with 9 pt
text — but in that measurement the mark and the text were the **same**
size (9 pt), so it could not distinguish "the mark's height" from "the
text's height". The corrected rule, consistent with both that measurement
and p11, is: **a spaces-only line takes its own spaces' and tabs' height
(the paragraph's text font), not the mark's.** The mark's size affects line
height only for a line with no clusters at all — an empty paragraph or the
empty line after a final break.

Change (`crates/layout/src/para/lines.rs`, `extents()`): Space/Tab clusters
now record their own style's line extent (`space_asc`/`space_desc`) instead
of being skipped entirely; when a line has no text clusters, it takes the
spaces/tabs' own height if any exist, and only falls back to the mark when
there are no clusters at all. Lines **with** text are unchanged (spaces and
tabs still never make a line taller than its text). The doc comment on the
existing test `spaces_and_tabs_do_not_make_a_line_taller` is corrected to
match.

New test `a_line_of_only_spaces_takes_the_spaces_height_not_the_marks`
(layout): a paragraph whose only line is spaces, 9 pt text, 36 pt mark —
its height must not change when the mark is 36 pt. **Fails without the
fix** (verified by stashing `lines.rs`: FAILED; with the fix: ok).

Effect on p11: the spaces line is now the 14 pt text's height (TNR, via
the theme line face — the spaces' run carries direct majorBidi), the two
lines total ~31 pt, they fit in the 38.35 pt of room, and the year is back
on p1. **102 → 101 pp.**

## 5. Verification — the cover in r7

- **Year "2026 م" on p1** (r7 p1: 56 words, same as Word's 56; year
  y0=693.71, y1=716.92, sz 14; Word y0=701.83, y1=717.37 — bottom within
  0.45 pt). r7 p2 has 22 words starting with «اآلية», same as Word's p2.
- **Basmala line height now TNR's 26.58 pt** (was SimpArab 39.79): pitch
  to the next line 38.78 pt vs Word 38.88 pt (r5: 45.07). University →
  next 43.16 vs Word 43.32; college 43.15 vs 43.20; department 38.44 vs
  38.79. All within 0.35 pt.
- **The two 16 pt lines**: «إعداد الطالبة:» → «إشراف:» pitch 64.24 vs
  Word 64.95; «إشراف:» → supervisor 32.33 vs Word 32.40; supervisor →
  year 46.23 vs Word 46.76. All within 0.71 pt.
- **r7 embeds** `LiberationSerif` (the Times New Roman metric twin — the
  theme line-height face resolves through it) + `SimplifiedArabic` (the
  glyphs). Glyphs stay Simplified Arabic; only line heights use the theme
  font.

## 6. Full re-measurement (Phase 11 way)

Alignment regenerated for 101 pages (`fixes-round4/scripts/align_seq.py`,
DP, no overrides — `dispute.py` flagged **0** disputed pages; the old
cover-year override no longer applies because the spill is closed).
`compute_metrics.py` updated from 102 to 101 WC pages.

| | r5 (102 pp) | r7 (101 pp) |
|---|---|---|
| SSIM aligned mean / median | 0.8450 / 0.8323 | **0.8456 / 0.8323** |
| mean abs pixel diff (aligned) | 9.843 | 9.785 |
| median \|dx\| / \|dy\| (bbox) | 43.18 / 24.83 pt | **33.49 / 24.83 pt** |
| SSIM same-number mean / median | 0.8160 / 0.8175 | 0.8296 / 0.8186 |
| Worst 5 by SSIM | 91/0.6844, 87/0.7253, 64/0.7346, 86/0.7356, 74/0.7364 | **identical pages and values** |
| Cover (Word 1) SSIM | 0.8746 (WC [1,2]) | **0.9118 (WC [1])**; dy 11.84 → 1.83 |
| Drift | 0 to Word 41, +2 after | **0 to Word 42, +1 after** |
| Multi-page blocks | Word 1 → [1,2], Word 42 → [43,44] | **only Word 42 → [42,43]** |

SSIM is essentially unchanged (+0.0006) — this round is a page-count fix,
not a per-page similarity change. Position accuracy improved (median |dx|
43.18 → 33.49 pt) because the drift is now +1 instead of +2 for most
pages, and the cover's dy collapsed (11.84 → 1.83). The worst 5 pages are
identical to r5 — the table-geometry / shaping-width pages are untouched,
as expected: round 4 changed nothing there.

## 7. Checks

- `cargo fmt --all --check`: clean.
- `cargo clippy -p wordcraft-doc -p wordcraft-fonts -p wordcraft-layout --all-targets -- -D warnings`: clean. Two lints fixed by restructuring, never by `allow`: `borrowed_line` dead after the `line_metrics` refactor (folded into `borrowed_line_gap`); `shape_around` cognitive complexity 31/30 (extracted `theme_line_face()` helper + `then_some().flatten()`).
- `cargo xtask layers`: **OK: 19 crates, no layering violations.**
- `cargo test -p wordcraft-doc`: **356 passed, 0 failed** (355 + 1 new direct-only test).
- `cargo test -p wordcraft-fonts`: **148 passed, 0 failed, 1 ignored.**
- `cargo test -p wordcraft-layout`: **906 passed, 3 failed, 2 ignored** — the same 3 pre-existing failures as round 2 (`auto_hyphenation_breaks_long_words`, `fragmented_hidden_text_lays_out_like_the_visible_text`, `hyphenation_and_proofing_follow_each_runs_language`), re-confirmed with the same messages — hyphenation tests needing craft-i18n pattern data this checkout lacks, not caused by this change. Plus the 1 new spaces-line test (passes; fails without the fix).
- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli --release` — 14m 10s, binary 78,765,128 B, `wordcraft-cli 0.18.1`.
- Clean-room (§23–25): joining-type table was round 2; this round adds no copied code or assets and no font files. The `ThemeFont` enum mirrors craft-libs' public type shape (same variant names/serde) because the bridge passes it through JSON — that is interface compatibility, not copied implementation.

## 8. What remains

- **The Ch2 split (Word p42 → WC [42,43])** — the only remaining +1 page. Root cause (round 3 §3): WC's Arabic advances are ~2.6% wider than Word's Uniscribe for the same font file (harfrust vs Uniscribe); largest single contributor "التواصل" (+1.6 pt, +5.8%). Needs the **shaping-width investigation** next: compare harfrust vs Uniscribe advances word-by-word, find which GSUB/GPOS feature or ligature/kerning behaviour accounts for it.
- **Table geometry** — the worst 5 pages (91, 87, 64, 86, 74) are the same shaping-width problem, not column widths (`apply_cell_widths` is correct as-is; round 3 §4). The shaping fix helps both at once.
- **The 10 pt anomaly at the top of WC p43** (candidate: docDefaults `after=200` applied where Word suppresses it at a page break) — only after the shaping work.
- **Open, not a blocker:** whether Windows Word 2013 includes the lineGap for line height (round 3 §5) — Simplified Arabic has lineGap 0, so it does not move this thesis; the theme path deliberately leaves the gap out to hit Word's 26.58 exactly.

## 9. Files

- Code (13 files, ~9 new tests): `crates/doc/src/lib.rs`, `crates/doc/src/props.rs`, `crates/doc/src/props/char_props.rs`, `crates/doc/src/resolve.rs`, `crates/doc/src/theme.rs` (new), `crates/fonts/src/lib.rs`, `crates/fonts/src/script.rs`, `crates/fonts/src/word.rs`, `crates/layout/src/para/builder.rs`, `crates/layout/src/para/lines.rs`, `crates/layout/src/para/model.rs`, `crates/layout/src/para/paragraph.rs`, `crates/layout/src/tests.rs`.
- Render: `fixes-round4/sm-thesis-wordcraft-r7.pdf` (101 pp, 1,366,337 B, Letter). The 77-page first r6 PDF was overwritten by the 102-page r6 PDF (same filename) — do not use the 77-page version; it is gone.
- Measurement: `fixes-round4/metrics.json`, `metrics.csv`, `alignment.json`, `wordcraft/` (101 PNGs), `wordcraft-layout.txt`, `wordcraft-bbox.xml`, `scripts/` (compute_metrics.py, align_seq.py, bbox_stats.py, dispute.py — counts updated 102 → 101). `word/`, `word-layout.txt`, `word-bbox.xml` are symlinks to the `fixes-round2/` reference renders.
- This report: `fixes-round4.md`.
