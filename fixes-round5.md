# Round 5 — shaping width: Arabic kerning (GPOS `kern`) was off

**Result: the last +1 page is closed. 101 → 100 pp, matching Word 2013 exactly.
SSIM mean 0.8456 → 0.9227, median 0.7971 → 0.9421. Word positions are now
essentially exact (median |dx| 0.22 pt, median |dy| 0.10 pt, was 99.58 / 54.60 pt).
Alignment is 1:1 on all 100 pages — no multi-page block anywhere.**

## The problem (round 3, restated)

WordCraft measured Arabic ~2.6% wider than Word's Uniscribe for the same font
file (Simplified Arabic, genuine Monotype). The worst word, "التواصل", was
29.1 pt in WordCraft vs 27.5 pt in Word (+5.8%). The Table-13 label measured
220.4 pt in WordCraft vs 215.4 pt in Word against 216.2 pt available, so the
last word wrapped; in Ch2 body text WordCraft fit 12.19 words/line vs Word's
13.44, and the drift accumulated into the split Word p42 → WC [42, 43].

## Root cause (measured, not guessed)

A minimal probe shaped the Table-13 words with harfrust (Simplified Arabic,
11 pt) under different HarfBuzz feature sets, and compared against Word's
measured widths (round 3):

| word (11 pt) | Word | harfrust `kern=0` | harfrust defaults (kern on) |
|---|---|---|---|
| التواصل | 27.5 | 29.1 | 27.5 |
| التسويق | 26.0 | 26.9 | 26.1 |
| الاجتماعي | 35.8 | 35.9 | 35.9 |
| وسائل | 20.6 | 21.4 | 20.6 |
| استخدام | 26.4 | 26.3 | 26.3 |
| الأول: | 21.3 | 22.1 | 21.3 |
| المحور | 23.9 | 24.8 | 23.8 |
| في | 9.4 | 9.4 | 9.4 |
| **full Table-13 label** | **215.4** | **220.4** | **215.5** |

With kerning on, harfrust matches Word to within 0.1 pt on every word and to
0.1 pt on the full label. With kerning off it reproduces WordCraft's old
widths exactly (29.1, 220.4). The difference is one glyph: gid 195 (waw) has
hmtx advance 885 but kerns to 585 in "التواصل" (−300), 740 (−145) in
"التسويق"/"وسائل"/"الأول:", 695 (−190) in "المحور". All other glyphs' shaped
advances equal their hmtx advances. `kern=0,liga=0` is identical to `kern=0`,
so ligatures are not the cause.

The font has **GPOS `kern` for the `arab` script** (features kern, mark,
mkmk) and **no legacy `kern` table**. WordCraft turned kerning off in the
shaper (`kern=0`, `crates/layout/src/para/builder.rs:447,501–516`) and only
re-enabled it when `rc.kerned()` was true. The thesis has **no `w:kern` in
`word/settings.xml`**, so `rc.kerned()` is false, and the manual kern
(`pair_with_next`) was skipped for RTL. So Arabic got **no kerning at all**.

That is the wrong rule. **Uniscribe applies the GPOS `kern` lookups as part
of Arabic shaping, unconditionally** — it is not the optional "Kerning for
fonts" setting (`w:kern`), which only gates Latin kerning. The `w:kern`
setting must gate Latin only; complex scripts kern always.

## The fix

`crates/layout/src/para/builder.rs` — two lines, both gated on
`rc.kerned() || key.complex`:

1. Shaper features: a complex-script run always lets the shaper kern (skips
   `kern_off`); Latin is still gated on `rc.kerned()`. With
   `ligatures=None` this yields an empty feature list (HarfBuzz defaults:
   kern on); with ligatures it yields just the ligature features.
2. Manual kern recording: `pair_with_next` now runs for complex runs too,
   so `line_end_kern` (a line ending inside a word measures its last letter
   without its pair with the next letter) works for Arabic as well.

`SegKey.complex` is true when the run is formatted with complex-script
properties (Arabic, Persian, Hebrew…); it is not the same as `rtl` (odd bidi
level). Latin text is untouched: `w:kern` still gates it exactly as before.

No per-word fudge factors, no change to the test docx, no font file added.
The fix is general: any Arabic text, same font, kerns the way Uniscribe does.

## Regression test

`crates/layout/src/tests.rs`: `arabic_shaping_kerns_like_uniscribe`.
Builds a Document with "التواصل" at 11 pt (`font_cs: "Simplified Arabic"`,
`size_cs: 11.0`), sums the paragraph's cluster advances, and asserts ~27.5
± 0.5 pt with `kern: Some(0.0)` (Word 27.5, unkerned 29.1) and that
`kern: Some(1.0)` gives the same width. It loads simpo.ttf explicitly and
SKIPs if the font is absent (the layout test DB holds only bundled fonts).

**Pitfall, recorded so it is not repeated:** with `kern: None` the test
PASSED even without the fix — a new Document's default kern is 1.0, so
`rc.kerned()` was true. `kern: Some(0.0)` is what reproduces the thesis
condition (no `w:kern` → kern resolves to 0.0). Verified: with the fix the
test passes; with `builder.rs` stashed it fails with "التواصل at 11 pt
without w:kern: 29.148926 (Word 27.5, unkerned 29.1)".

## A test the fix exposed (not caused by it)

`crates/layout/src/tests/bidi.rs`: `letters_join_across_a_change_of_formatting`.
The new regression test loads Simplified Arabic into the global font DB, so
this bidi test now runs against Simplified Arabic instead of being skipped
(or running against another font). Its sanity check required the initial,
medial and final forms of beh to be three *different glyphs* — but
Simplified Arabic draws initial and medial beh with one glyph (gid 343;
final is 168). That is a property of the font, not of the engine: the engine
still shapes the joining forms correctly. The check now requires only that
the first (initial) and last (final) forms differ, which is what proves the
word is shaped contextually rather than as four isolated letters. The
actual test — that splitting the run at a formatting change leaves the
letters unchanged — is untouched.

Verified the failure is the font load, not the kern fix: with `builder.rs`
stashed (old code) and the new test present, the bidi test still failed the
same way; with the assertion fixed, the full suite is back to exactly the
3 pre-existing failures (see Checks).

## Checks

- `cargo fmt --all --check` — clean.
- `cargo clippy -p wordcraft-layout --all-targets -- -D warnings` — clean.
- `cargo xtask layers` — OK: 19 crates, no layering violations.
- `cargo test -p wordcraft-layout` — **908 passed, 3 failed, 2 ignored**.
  The 3 failures are the pre-existing ones (two hyphenation tests needing
  craft-i18n pattern data, `fragmented_hidden_text_lays_out_like_the_visible_text`),
  identical to the r4 baseline. The new test passes.
- `cargo test -p wordcraft-fonts` — 148 passed, 0 failed.
- `cargo test -p wordcraft-doc` — 356 passed, 0 failed.
- The temporary probe test in `crates/fonts/src/lib.rs`
  (`probe_arabic_advances_vs_word`, print-only) was removed before
  committing; its measurements are recorded in this file.

## Build and render

- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli --release`
  — 14m 23s, binary 78,764,976 B, `wordcraft-cli 0.18.1`.
- Render: `wordcraft-cli convert <thesis>.docx fixes-round5/sm-thesis-wordcraft-r8.pdf`
  — **100 pp**, 1,323,158 B, Letter.
- Test docx and reference PDF verified unchanged (md5):
  `thesis-final-v3.docx 99c2d9b97ebc6b7bc10b082fdbb3badb`,
  `thesis-final-v3-gridfix.pdf bc2d013b38c5b3504a7010d0cf948103`.

## Measurements (Phase 11 method, r8 vs Word 2013, 100 pp)

| | r7 (101 pp) | r8 (100 pp) |
|---|---|---|
| Page count | 101 | **100** |
| SSIM mean / median | 0.8456 / 0.7971 | **0.9227 / 0.9421** |
| Mean abs pixel diff | 11.67 | **5.159** |
| % pixels \|diff\| > 30, mean / median | — / — | **3.52% / 2.66%** |
| Position median \|dx\| / \|dy\| | 99.58 / 54.60 pt | **0.22 / 0.10 pt** |
| Words within 2 pt: \|dx\| / \|dy\| | 3.0% / 7.6% | **84.2% / 83.6%** (n=8,003) |
| Content alignment | Word 42 → WC [42,43] | **1:1 on all 100 pages, no multi-page block** |
| Mean block ratio | — | 0.846 |

Per-page highlights (r7 → r8 SSIM):

- **Word 42 (the Ch2 split): 0.7383 → 0.9438**, now a single WC page [42].
  Word 43: 0.7951 → 0.9468. Ch2 pages 42–48 all 0.93–0.96 (were 0.74–0.82).
- **Word 64: 0.7346 → 0.9427. Word 74: 0.7364 → 0.9490.** Both were in the
  worst 5; both are now excellent.
- **The 10 pt anomaly at the top of WC p43 (round 3 §5) is gone**: WC p43's
  median |dy| is now 0.16 pt (was a +10.0 pt first pitch). It was a
  consequence of the kern-driven drift, not a separate bug.
- 95 of 100 pages improved; most by 0.05–0.19 SSIM. Dividers and front
  matter are 0.92–1.00.

## What remains

**Worst 5 pages (r8 SSIM):** Word 92 (0.6855), Word 91 (0.6873), Word 87
(0.7263), Word 49 (0.7347), Word 86 (0.7404). All five are table pages
except Word 49.

1. **Table pages (86, 87, 91, 92) — vertical offset, not width.** The label
   now fits (Table 13's label is 215.5 pt vs 216.2 pt available), but the
   tables sit ~25–31 pt too high in WordCraft. Measured on p91 (bbox):
   the table header is at y=73.5 in WC vs y=98.4 in Word (−24.9 pt), the
   first data row y=97.0 vs 121.9 (−24.9 pt), the caption y=213.3 vs 238.2
   (−24.9 pt). p92 shows the same sign (−30.9 pt). Median |dy| on these
   pages is 24.85–30.84 pt while |dx| is 0.2–0.3 pt — the columns are
   right, the rows are high. The content *above* the table occupies ~25 pt
   less in WC: a vertical-spacing difference (paragraph/table spacing
   before the table), not a shaping difference. Next investigation: find
   which spacing Word applies above the table that WC does not.
2. **Word 92 regressed (0.8179 → 0.6855).** The correlation table and its
   discussion now land on a different page in WC than in Word (the table
   is on WC p92; Word puts that block a page later). This is the same
   table-pagination shift as (1), seen from the other side: when the
   tables move, the page that held the discussion changes. Fix (1) and
   re-measure 92.
3. **Word 49 (0.7376 → 0.7347, unchanged) — heading pagination.** The
   heading "سلوك المستهلك في البيئة الرقمية" is at the top of Word p49
   but at the bottom of WC p48; the body starts on p49 in both. Word keeps
   the heading with its following paragraph (`w:keepNext`) and pushes both
   to p49; WC puts the heading at the bottom of p48, separated from its
   body. Median |dy| on p49 is 49.84 pt. Next investigation: whether WC
   honors `keepNext` on that heading paragraph.
4. Word 30 (0.7609), Word 82 (0.8348), Word 90 (0.8088) are unchanged from
   r7 and were not investigated this round.

## Files

- `crates/layout/src/para/builder.rs` — the fix (2 lines).
- `crates/layout/src/tests.rs` — `arabic_shaping_kerns_like_uniscribe`.
- `crates/layout/src/tests/bidi.rs` — font-robust sanity check (see above).
- `fixes-round5/sm-thesis-wordcraft-r8.pdf` (100 pp), `wordcraft/` (100 PNGs),
  `word-layout.txt`, `wordcraft-layout.txt`, `word-bbox.xml`,
  `wordcraft-bbox.xml`, `alignment.json`, `metrics.json`, `metrics.csv`,
  `scripts/` (align_seq / compute_metrics / bbox_stats / dispute, with the
  hardcoded 101-page count parameterised to the actual WordCraft page
  count). `word` is a symlink to `../fixes-round2/word` (the shared Word
  reference renders, as in round 4).
