# Round 22 — Real Simplified Arabic Bold + the `w:bCs` rule (r37)

**Date:** 2026-12-05. **Engine:** r37 (`wordcraft-cli` release, built 16m 17s).
**Result: SSIM mean 0.9719 → 0.9741 (+0.0022), median 0.9712 → 0.9722, min 0.9241 → 0.9365 (+0.0124).**
Page count stays **100 pp** (exact match with Word). Alignment 1:1 on all 100 pages.
**39 pages improved >0.002, 13 regressed >0.002, 48 neutral.** All 100 pages ≥0.90 SSIM (98 ≥0.95, 67 ≥0.97).
Reference files unchanged (docx md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF md5 `bc2d013b38c5b3504a7010d0cf948103`).

## Target pages (the round's brief)

| page | r35 | r37 | Δ | status |
|---|---|---|---|---|
| p1 (cover) | 0.9241 | **0.9471** | +0.0230 | fixed (was the worst page) |
| p12 (Ch1 start) | 0.9442 | **0.9724** | +0.0282 | fixed |
| p77 (Ch3 start) | 0.9504 | **0.9822** | +0.0318 | fixed |

Worst pages now: **p91 (0.9365)**, p1 (0.9471), p19 (0.9537), p21 (0.9550), p22 (0.9562).

## Root cause 1 — Word uses the real Simplified Arabic Bold face; WordCraft had only the Regular face

Word's p1 PDF embeds `ABCDEE+Simplified Arabic,Bold` for the title and bold headings; WordCraft
rendered all bold text as Regular + synthetic bold (a stroke). Measured title-word widths at 36 pt
(`pdftotext -bbox`, pt):

| word | Word | r35 (synth. bold) | r36 (real bold) |
|---|---|---|---|
| المستهلكين | 129.8 | 120.5 (−9.3) | **129.8 (0.0)** |
| الشراء | 70.3 | 65.1 (−5.2) | **70.2 (−0.1)** |
| لدى | 44.0 | 42.6 (−1.4) | **44.0 (0.0)** |
| التسويق | 93.4 | 85.5 (−7.9) | (title L1, same fix) |
| الزعيم (20 pt) | 36.5 | 35.3 (−1.2) | **36.5 (0.0)** |

The same pattern held for the 16 pt bold chapter headings (p12 "المنهجي" −2.03, p77 "الميداني" −1.99
in r35). GSUB ligatures were ruled out first (fontTools: no ligature rule applies to any of these
words; the Basmala carries no diacritics/tatweel). The vertical drift on p1 (baselines −0.83 pt at
the Basmala growing to −3.54 pt at the supervisor line) and on p12/p77 (a near-constant −0.3 pt
body offset; a +1 px shift cuts MAD 18–30%) is real but secondary — the bold widths dominate the
pixel diff (title lines alone ≈ 28k diff px on p1).

**Fix (host prerequisite, no code):** fetched the real face from the Win7 guest
(`C:\Windows\Fonts\simpbdo.ttf`, 116,376 B, "Simplified Arabic Bold", weight 700, upm 2048,
md5 `55f991fdf8b6fafeea3407839babafd9`) via PowerShell `WebClient.UploadFile` to the host receiver
(multipart envelope stripped on the host), installed it to
`/usr/share/fonts/truetype/simplified-arabic/simpbdo.ttf`, backup copy kept at
`~/workspace/fonts/Simplified-Arabic-Bold.ttf`, `fc-cache`. `fc-match "Simplified Arabic:bold"`
now resolves to `simpbdo.ttf`. WordCraft's `fonts::word::resolve` already requests the bold weight
from fontdb and only synthesises when the face weight is < 600, so the real face is picked up with
no code change. **Clean-room:** the font is NOT in the repo (proprietary Monotype face) — it is a
host prerequisite like `simpo.ttf` and Carlito; documented in `SETUP.md`.

## Root cause 2 — installing the bold face regressed the table pages (r36); Word's rule is `w:bCs`

r36 (bold face only, no code change) fixed p1/p12/p77 but regressed 30 pages (mean 0.9719 → 0.9715,
min 0.9241 → 0.9106; p91 0.9607 → 0.9106, −0.0501). The table pages were the worst hit.
Measured on p91 (Table 12, 11 pt bold): the header word "المحور" is **23.8 pt in Word and in r35,
but 24.9 pt in r36** — Word does NOT use the bold face there. Word's p91 PDF embeds only the
**regular** Simplified Arabic face (no Bold face on that page at all), and the header band's ink
density in Word (25.7) matches regular, not bold.

The docx explains it: the table header run is `<w:b/>` **without** `<w:bCs/>`, while the title run
carries **both** `<w:b/>` and `<w:bCs/>`. Word decides complex-script bold from the **characters**
(Arabic = complex script), not from the `<w:cs/>` element: Arabic text is bold only via `w:bCs`.
The same holds for the TOC entries (p44/p46/p72: `<w:b/>`, no `<w:bCs/>`, RTL) and the
"المبحث الرابع" heading (b, no bCs).

WordCraft's bug was in `crates/doc/src/resolve.rs` (`ResolvedChar::from`): the `bold_cs` fallback
borrowed the Latin `bold` whenever the run was not explicitly marked `<w:cs/>`
(`c.bold.filter(|_| c.cs != Some(true))`). The table runs carry no `<w:cs/>` element, so they
borrowed bold — but Word renders them regular.

**Fix (engine, `crates/doc/src/resolve.rs`):** the Latin borrow is now also suppressed for RTL runs:
```rust
bold_cs: c.bold_cs.or(c.bold.filter(|_| c.cs != Some(true) && c.rtl != Some(true))).unwrap_or(false),
italic_cs: c.italic_cs.or(c.italic.filter(|_| c.cs != Some(true) && c.rtl != Some(true))).unwrap_or(false),
```
Runs that carry `w:bCs` (title, headings, "إعداد الطالبة") still resolve bold and still use the
real Bold face; runs with only `w:b` (tables, TOC entries) now resolve regular, matching Word.
A run that is neither RTL nor `w:cs`-marked still borrows the Latin values (pre-existing behaviour
for Latin runs). Regression test added (§29): `rtl_run_borrows_no_latin_bold_for_complex_script`
(fails without the fix — the old code resolves `bold_cs=true` for that run).

## Verification (r37 vs r35)

- **p91 table header "المحور":** Word 23.8, r35 23.8, r36 24.9, **r37 23.8** ✓; header-band ink:
  Word 25.7, r35 28.6, **r37 25.7** ✓ (exact). Table 11 title words likewise back to Word's widths.
- **p1 title:** المستهلكين 129.8, الشراء 70.2, لدى 44.0 — real bold face kept ✓.
- **Table pages p86–p89:** all improved slightly vs r35 (+0.0018 … +0.0052) — the r36 table regression is fixed.
- **TOC pages p5/p6/p7:** p6 0.9924 → 0.9799 (−0.0125) is the largest remaining regression besides p91;
  the TOC entries (b-only) are now regular, matching Word's face choice, but p6 still sits below r35
  (see "Remaining").
- **Regressions vs r35 (13 pages >0.002):** p91 −0.0242, p6 −0.0125, p37 −0.0100, p40 −0.0097, p13 −0.0071,
  p30 −0.0069, p49 −0.0080, p62 −0.0081, p67 −0.0065, p17 −0.0037, p34 −0.0061, p81 −0.0051, p85 −0.0028.
  Net is clearly positive (39 improved, mean +0.0022, min +0.0124), so the fix is kept.

## Checks

- `cargo test -p wordcraft-doc` — **all pass** (357 tests; incl. the new
  `rtl_run_borrows_no_latin_bold_for_complex_script`).
- `cargo test -p wordcraft-layout` — **920 passed, 3 failed**; the 3 failures
  (`auto_hyphenation_breaks_long_words`, `fragmented_hidden_text_lays_out_like_the_visible_text`,
  `hyphenation_and_proofing_follow_each_runs_language`) are **pre-existing**: the identical 3 fail
  on the clean tree with this change stashed (verified by `git stash` + rerun), because the
  craft-i18n language data for pattern hyphenation is not installed here. They are hyphenation
  tests, unrelated to the bold change.
- `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-doc --all-targets -- -D warnings` clean.
- `cargo xtask layers` — **OK: 19 crates, no layering violations.**
- Fonts verified before the r37 render: Simplified Arabic Regular + Bold and Carlito all present
  (`fc-list`); re-installed Bold from `~/workspace/fonts/` after the VM session (no VM replacement
  occurred during this round, but the check was run anyway).
- The Win7 VM was booted from the `office-spss-ready` snapshot only to fetch `simpbdo.ttf`, then
  shut down (QMP `system_powerdown` hung, finished with QMP `quit`); disk + snapshot untouched.

## Remaining (next round)

- **p91 (0.9365, worst page):** partly recovered (r36 0.9106 → r37 0.9365) but still below r35
  (0.9607). The Table 12 data band's ink is slightly low in r37 (mean 9.7 vs Word 10.1; header band
  is exact at 25.7), and two body-text bands (346–359 pt, 432–444 pt) are worse than in r35.
  Lead: Word's 11 pt table data may carry a very light emboldening that pure-regular does not
  reproduce, or a body-text bold run on p91 differs. Measure the Table 12 data glyphs' stroke
  width against Word before changing anything.
- **p1 (0.9471):** the Basmala words "الرحمن"/"الرحيم" are still −4.7 pt and "الله" +4.9 pt in
  WordCraft (regular 24 pt, NOT a bold-face issue — the Basmala run is Simplified Arabic regular).
  No ligature, diacritic, or font-substitution cause found; needs glyph-level comparison of the
  Basmala's shaped advances (harfrust vs Word's) — a separate root cause from the bold face.
- **p6 (0.9799, −0.0125):** TOC/index page; the TOC entries are now regular (correct face), yet the
  page is below r35 — measure what still differs there (likely the index table's bold entries or
  the page-number column).
- The p1/p12/p77 vertical drift (−0.3 pt body offset; p1 drift to −3.5 pt) is still present and
  unaddressed; it is secondary to the bold widths but is the next-largest systematic effect.

## Files

- `crates/doc/src/resolve.rs` — `bold_cs`/`italic_cs` RTL gate + comment + regression test (36 insertions, 5 deletions).
- `SETUP.md` — Simplified Arabic Bold added as a host prerequisite (face, source, install path, md5).
- `fixes-round22/sm-thesis-wordcraft-r36.pdf` — bold-face-only probe (100 pp; kept as the measurement
  that proved the `w:bCs` rule; NOT the engine).
- `fixes-round22/sm-thesis-wordcraft-r37.pdf` — current engine (100 pp).
- `fixes-round22/metrics.json` / `metrics.csv` — r37 Phase 11 metrics.
- `fixes-round22/scripts/compute_metrics.py` — metrics script (copied from round 21).
- Scratch (not committed): `fixes-round22/pdfstreams.py`, `glyphs.py`, `decode.py`, `tm.py`, `p1-*.txt`,
  `word-p*.png`, `wc-p*.png`, `r35-p91-*.png`, `r36-p91-*.png`, `wordcraft/` renders, `word/` symlink,
  `word-layout.txt`, `wordcraft-layout.txt`, `word-bbox.xml`, `wordcraft-bbox.xml`, `alignment.json`,
  `build.log` (if any). The `word/` symlink and the `wordcraft/` PNG renders are measurement inputs,
  not deliverables.
