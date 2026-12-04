# Fixes — Round 2: Kashida-aware justification (Phase 7 core)

## The question this round had to answer first

Before writing any code, the round measured whether Word 2013 actually uses
kashida (tatweel) justification in this thesis at all. The answer is **no**:

| Evidence (all measured on the real files) | Word 2013 | WordCraft r3 |
|---|---|---|
| Tatweel (U+0640) characters in the PDF | **2** in 100 pp | **2** in 102 pp |
| Where those 2 tatweels are | source text (p12 «التسويق…», p78 «فرداً…») | same source text (pp 13, 80) |
| Inter-word gap, dense body lines (pp 30–35) | mean 5.55 pt, median 5.22, stdev 1.44, p90 7.23 | mean 5.51, median 5.33, stdev 1.32, p90 6.95 |
| "kashida" in document.xml / settings.xml | zero mentions | — |
| Justified paragraphs (`w:jc="both"`) | 200 (compat mode 15) | — |

Word's spaces carry the full slack, exactly as WordCraft's space-only
justification does. Natural space in Simplified Arabic 14 pt is 4.44 pt, so
both stretch spaces ~25%. **Turning kashida on for this thesis therefore makes
WordCraft less like Word (narrower spaces than Word's, tatweels Word doesn't
have), not more.** The round implemented kashida anyway — it is a real
capability the engine needs, and the prior-art test `justify-kashida` calls
for it — but the honest expectation, set before coding, was that it would not
close the +2 page gap. It did not.

## What was built

Kashida-aware justification: justified lines give their slack to tatweel
elongations at valid joining positions **first**, then the remainder to spaces.
With no eligible kashida positions a line behaves exactly as before.

### Layout (`crates/layout/src/para/`)

- **NEW `kashida.rs`** — joining-type table from Unicode ArabicShaping.txt
  data (`JoiningType`: Dual / Right / Cause / Transparent / NonJoining),
  `joining_type(c)`, `joins_forward` (Dual|Cause), `joins_backward`
  (Dual|Right|Cause), `first_base`/`last_base` (skip transparent combining
  marks), `kashida_between(before, after)`, and
  `kashida_after_flags(text, clusters) -> Vec<bool>` (both clusters Text,
  adjacent in the paragraph text, boundary letters join across).
  Unlisted letters default to NonJoining — a missed kashida is invisible, a
  wrong one breaks joining. `MAX_KASHIDA_PER_EM = 1.0` (max elongation per
  tatweel = 1 em). Two unit tests.
- **`para.rs`** — `pub(crate) mod kashida;`, `ParaLayout.kashida_after: Vec<bool>`
  (one flag per cluster).
- **`paragraph.rs`** — computed in `layout_para` after `keep_graphemes_whole`,
  before `break_lines`.
- **`model.rs`** — `Line.kashida: Vec<(usize, f32)>` (cluster index after which
  the tatweel is drawn, width in points).
- **`lines.rs`** — `justify_line` rewritten: eligible kashida positions from
  `pl.kashida_after`, inside content, capped by `MAX_KASHIDA_PER_EM *
  style.size`; slack goes to kashida first (even split, capped; leftover from
  capping goes to spaces), then the rest to spaces. No kashida positions →
  identical to the old behaviour (all slack to spaces). `distribute`
  alignment and the no-spaces-no-kashida path unchanged. Returns the kashida
  list; `align` returns it; `close_line` stores it in the `Line`;
  `empty_last_line` gets `kashida: Vec::new()`. A one-word line is still not
  letter-spaced to the margin.

### Rendering (`crates/layout/src/display/lines.rs`)

- **NEW `draw_kashida` + `RunPaint`** — called in `draw_glyph_runs` after each
  run's glyphs. For each kashida boundary in the run it draws the elongation
  at the gap's left edge (the right edge of whichever adjacent cluster is
  visually left), in the run's colour and opacity.
- **Rendering changed once during the round (r4 → r5).** The first version
  drew each tatweel as a single-glyph `Draw::Glyphs` stretched with `x_scale`.
  That worked visually, but it **fragmented the PDF text layer**: each tatweel
  became its own single-glyph text run, and text extraction interleaved bidi
  controls and line breaks around every one (measured below). The final
  version draws the elongation as a **`Draw::Fill` rectangle** — a
  presentation stroke, not a character — at the tatweel glyph's own vertical
  band (from its outline bbox, so the stroke sits exactly where the font's
  joining stroke sits), with a generic fallback band if the outline is empty.
  A justification kashida is not in the document, so it must not be in the
  text layer either; the source tatweels (the 2 in this thesis) still come
  through the normal glyph runs. Pixel diff r5 vs r4 on a body page is 0.028
  (identical rendering), and the text layer is clean again.

## Measurement (SM thesis, same docx + Word 2013 reference as Phase 11)

Reference files verified unchanged (md5): docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
`bc2d013b38c5b3504a7010d0cf948103`.

| | Word 2013 | r3 (round 1) | r4 (glyph kashida) | r5 (fill kashida, final) |
|---|---|---|---|---|
| Pages | 100 | 102 | 102 | **102** |
| SSIM mean (content-aligned) | — | 0.8458 | 0.8451 | **0.8450** |
| SSIM median | — | 0.8332 | 0.8327 | **0.8323** |
| Pixdiff mean | — | 9.806 | 9.834 | **9.843** |
| Worst 5 pages (SSIM) | — | 91 / 87 / 86 / 64 / 74 | same 5 | **same 5** (0.6844 / 0.7253 / 0.7346 / 0.7356 / 0.7364) |
| Drift | — | Word 1→[1,2], 42→[43,44], 43–100→+2 | identical | **identical** |
| Bbox median \|dx\| / \|dy\| (unique-word) | — | 51.99 / 24.81 pt | 52.13 / 24.81 pt | **52.18 / 24.81 pt** |
| Inter-word gap mean / median / stdev (pp 30–35) | 5.37 / 5.19 / 1.55 | 5.42 / 5.33 / 1.22 | 4.89 / 5.08 / 0.77 | **4.88 / 5.08 / 0.69** |
| Tatweel count in PDF | 2 | 2 | 22,839 | **2** |
| Extracted text chars (`pdftotext -raw`) | 154,161 | 140,597 | 232,052 | **140,704** |
| Bidi controls / newlines in extracted text | 43,250 / 5,698 | 31,622 / 2,796 | 77,396 / 25,633 | **31,722 / 2,796** |

Files: `fixes-round2/sm-thesis-wordcraft-r4.pdf` (glyph version, superseded),
`fixes-round2/sm-thesis-wordcraft-r5.pdf` (final), `fixes-round2/` holds the
r5 measurement (`word/`, `wordcraft/`, `alignment.json`, `metrics.json`,
`metrics.csv`, `word-layout.txt`, `wordcraft-layout.txt`, `word-bbox.xml`,
`wordcraft-bbox.xml`, `scripts/`); the r4 measurement is under
`fixes-round2/r4/`.

## Verdict: the +2 gap did NOT close — and why

- **Page count 102 vs Word's 100, drift identical to r3.** The two splits are
  unchanged: cover year "2026م" spills onto its own page (WC p2) and one
  split at Word p42 → WC [43,44]. The worst pages are the same table-geometry
  pages (91/87/64/86/74).
- **Kashida cannot change pagination as implemented, by construction.**
  Line breaking runs on natural (unjustified) widths *before* justification;
  justification only redistributes the slack inside an already-chosen line.
  So kashida changes how a line looks, never which words are on it. Closing
  the +2 needs a line-breaking / page-breaking difference, not a justification
  difference. (That is also why the gap numbers moved but the page count did
  not: the spaces narrowed, the breaks stayed.)
- **For this thesis kashida moves WordCraft away from Word, not toward it.**
  Word stretches spaces (mean gap 5.37 pt); with kashida on, WordCraft's gaps
  narrow to 4.88 pt and tighten (stdev 1.55 → 0.69) — a real, correct
  kashida, and a worse match to this reference. The space-only behaviour of
  r3 was already the Word-matching behaviour here. Kashida is a capability
  for documents whose Word rendering actually uses it; it is not a fix for
  this thesis.
- **What kashida did prove:** the engine now elongates at valid joining
  positions only (joining-type table + unit tests), the elongations render at
  the font's own joining height (r5 vs r4 pixel diff 0.028 — the Fill stroke
  and the stretched glyph are the same pixels), and the text layer stays
  faithful to the document (2 tatweels, 140,704 chars vs r3's 140,597).
  The r4 detour is documented here, not hidden: a glyph per elongation
  fragments the text layer ~3x, which is why the rendering was changed.

## What remains (+2 pages)

| Section | Word → WC | Cause (best evidence) |
|---|---|---|
| Front matter +1 | 10 → 11 | Cover year line "2026م" spills onto its own page (WC p2). One-line spill, not gradual drift. |
| Ch2 +1 | 52 → 53 | One split at Word p42 → WC [43,44]. A single page boundary flips. |
| Everything else | +0 | Ch1, Ch3, Ch4, conclusion, references, appendix paginate exactly. |

Next turns (in phase order): the cover-year spill and the Ch2 split are
page-breaking questions — the line breaker is packing one line fewer (or one
line more) at those two boundaries. The candidates to measure next are the
line-height / leading difference at those exact pages and the table geometry
on the worst pages (Word 91/87/86/64/74), not justification.

## Checks

- `cargo fmt --all --check`: clean.
- `cargo clippy -p wordcraft-layout --all-targets -- -D warnings`: clean
  (3 lints fixed by restructuring, not by `allow`: `too_many_arguments` →
  `RunPaint` bundle, `neg_cmp_op_on_partial_ord`, `single_range_in_vec_init`;
  the Fill rewrite then removed the dead `RunPaint.text_bg` field).
- `cargo test -p wordcraft-layout`: 906 passed, 3 failed, 2 ignored. The 3
  failures are pre-existing on the clean tree (verified by stashing the
  change and re-running): hyphenation tests that need craft-i18n pattern data
  (`CRAFT_I18N_DIR`), which this checkout does not have — not caused by this
  change. The 2 new kashida unit tests pass.
- `cargo xtask layers`: OK, no violations.
- Clean-room (AGENTS.md §23–25): the joining-type table is written from
  Unicode data (standard knowledge), no other product's code or assets, no
  font files in the repo.
