# Round 8 — line-height-only fix for Word 92 (correlation-table p-value rows); Word 92 fixed, 0.6855 → 0.9417

Date: 2026-12-04. Render: `fixes-round8/sm-thesis-wordcraft-r14.pdf` (100 pp, 1,342,602 B, Letter).
Reference: Word 2013 SP1 32-bit, SM thesis docx (md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`) +
Word 2013 PDF (md5 `bc2d013b38c5b3504a7010d0cf948103`, 100 pp). Both md5s verified unchanged.
Measurement: Phase 11 method (`fixes-round8/scripts/`, `pdftoppm -png -gray -r 150`,
`pdftotext -layout` / `-bbox`, `align_seq.py` + `compute_metrics.py`).

## Result

| | r13 (round 7) | r14 (round 8) |
|---|---|---|
| Pages | 100 | **100** (still exactly Word's 100) |
| SSIM mean | 0.9341 | **0.9376** (+0.0035) |
| SSIM median | 0.9424 | **0.9424** |
| SSIM min | 0.6855 (Word 92) | **0.8316** (Word 89) |
| SSIM max | 0.9999 | 0.9999 |
| pixdiff mean | 4.36 | **4.19** |
| pct>30 mean | 2.82% | **2.67%** |
| median \|dx\| | 0.22 pt | 0.22 pt |
| median \|dy\| | 0.09 pt | 0.09 pt |
| Alignment | 1:1 on all 100 | **1:1 on all 100** |
| Pages ≥0.90 SSIM | 88 | **90** |
| Pages ≥0.95 SSIM | 27 | 27 |

Only 3 pages changed by >0.005 SSIM, all improvements; **0 pages regressed**.

### Worst pages, before → after

| Word page | r13 | r14 | Δ | Verdict |
|---|---|---|---|---|
| 92 (correlation note) | 0.6855 | **0.9417** | +0.2562 | **FIXED** — the note is back on p92 in both |
| 93 | 0.8893 | **0.9353** | +0.0460 | improved — same table area, rows now full height |
| 91 (correlation table) | 0.8140 | **0.8533** | +0.0393 | improved — table rows now 23.5 pt like Word's |
| 89 | 0.8284 | 0.8316 | +0.0032 | slightly improved |
| 87 | 0.8338 | 0.8368 | +0.0030 | slightly improved |
| 88 | 0.8364 | 0.8395 | +0.0031 | slightly improved |

New worst 5 (r14): 89 (0.8316), 87 (0.8368), 88 (0.8395), 56 (0.8398), 23 (0.8399).
Word 92 is no longer the worst page — it is no longer in the worst 6 at all.

## Fix — Latin text in an RTL run takes its line height from the run's Latin font

**Root cause (confirmed in round 7, fix prescribed there).** The correlation table's
p-value rows were 17.05 pt vs Word's 23.5 pt (header/coefficient rows 23.47 pt, correct).
The Latin p-value runs carry `ascii="Simplified Arabic"` with no `w:cs`, plus `<w:rtl/>`.
Word picks a character's font by its SCRIPT, not by the run's direction, so the digits
get Simplified Arabic (tall). WordCraft's `uses_complex` returns true for Latin digits
in an RTL run, so they took the line height from the Normal style's `cs` font (Arial,
short). Round 7's fix narrowed `complex` to the character's script; that made the rows
match in a unit test but changed the DRAWING face — hence advance widths and line
breaking — for every Latin character in an RTL run document-wide: the render went to
102 pp and the correlation pages got worse (91: 0.8140 → 0.7193). It was reverted.

**Change** (`crates/layout/src/para/builder.rs`, new `line_face_for` helper): a complex
segment whose text has NO complex-script characters (Latin digits/letters in an RTL run)
now passes the run's Latin font face (`primary`) as `line_face` to `style()`, which
already separates the line-height face from the drawing face (the `w:cstheme` mechanism
from round 4). The glyphs keep drawing in the complex font — widths and line breaking
are untouched; only the line height changes. Complex-script segments still use the
theme line face when present, else their own face; Latin segments are unchanged.

**Measured proof the rows match.** From `pdftotext -bbox` on p91 (the correlation
table, Table 35): the data-row pitch (label to label) is now **47 pt in both** Word and
WordCraft (was 40.5 pt in r13: coefficient 23.5 + p-value 17.05). Within a row the
coefficient-to-p-value pitch is 23 pt in both (was 21 pt in r13: 526→552 vs Word's
526→549). The note after the table ("ملاحظة: القيم بين الأقواس هي مستوى الدلالة
(Sig. 2-tailed)…") is the first line of **p92 in both** Word and WordCraft (in r13 it
sat on WC p91, which is what made Word 92 the worst page).

**Regression test** (`crates/layout/src/tests.rs`,
`latin_text_in_a_right_to_left_run_uses_the_latin_font_for_its_line_height`): a 3-row ×
5-col table — Arabic rows and a Latin p-value row (run: Latin font Simplified Arabic,
`font_cs` Inter, `rtl`, no `w:cs`). The p-value row sits in the middle (the last row
carries the table's bottom border band, +0.5 pt, so only the first two rows are
comparable). Without the fix it fails — p-value row **13.81 pt vs Arabic row 18.73 pt**;
with the fix it passes (within 0.5 pt). Verified both ways via `git stash` of the
builder change only. (The absolute values differ from the thesis's 23.47/17.81 pt
because the test uses 11 pt text and Inter as the distinguishable complex font; the
relative behaviour — short without the fix, equal with it — is what the test guards.)

**Checks.** `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout
--all-targets -- -D warnings` clean (the first version of the fix pushed `shape_around`
over the cognitive-complexity limit, 31/30, so the whole line-face selection moved into
the `line_face_for` helper instead of an inline `if`); `cargo test -p wordcraft-layout`:
**911 passed, 3 failed** — the 3 failures are pre-existing on the clean base (commit
`0d853d0`, verified by stashing this change: `auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language` — hyphenation/proofing tests that
need the craft-i18n language data, which is not installed here; not caused by this
change). Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p
wordcraft-cli --release`, 14m 22s, binary 78,772,808 B.

## What remains

- **Residual (pre-existing, NOT introduced by this fix): a 5 pt intra-row baseline
  offset for Latin digits in RTL table cells.** In the correlation table and in the
  Cronbach's-alpha table on p91, the Latin digits sit 5 pt below the Arabic label on
  the same row (e.g. correlation row 1: label y=526, coefficients y=531, in both r13
  and r14; Cronbach row 1: label y=122, alpha y=127). The offset is identical in r13
  and r14, so this fix did not cause it — but it is now the main thing limiting p91
  (0.8533). Candidate for round 9: find why a Latin-in-RTL segment's baseline sits
  5 pt below its Arabic neighbours on the same line.
- Worst pages now: 89 (0.8316), 87 (0.8368), 88 (0.8395) — the other correlation /
  regression tables in Chapter 4 — then 56 (0.8398) and 23 (0.8399). The 87/88/89
  tables share the same Latin-in-RTL structure; the baseline offset above is a
  likely contributor, and their row geometry deserves the same bbox check done here
  for p91.
- Not yet proven: the save round-trip (Phase 15) — display matches Word, but whether
  a WordCraft-saved file reopens in Word with its settings preserved is untested.

## Files

- `crates/layout/src/para/builder.rs` — `line_face_for` helper + one call site in
  `shape_around` (line-height-only: drawing face unchanged).
- `crates/layout/src/tests.rs` — regression test
  `latin_text_in_a_right_to_left_run_uses_the_latin_font_for_its_line_height`
  (fails without the fix, passes with it).
- `fixes-round8/` — `sm-thesis-wordcraft-r14.pdf` (100 pp, the round-8 render),
  `metrics.json`, `metrics.csv`, `alignment.json` (1:1 on all 100),
  `word/` (Word reference renders, reused — reference PDF unchanged),
  `wordcraft/` (r14 renders), `word-layout.txt`, `wordcraft-layout.txt`,
  `word-bbox.xml`, `wordcraft-bbox.xml`, `p91-side-by-side.png`,
  `p92-side-by-side.png`, `scripts/` (Phase 11 scripts, copied from round 7).
