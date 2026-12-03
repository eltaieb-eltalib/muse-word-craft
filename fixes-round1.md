# Fixes round 1 — Arabic font metrics (Phase 8, first fixes) + Phase 7 groundwork

Date: 2026-12-03/04. All numbers are measured, from commands actually run
(see `fixes-round1/` and `fixes-round1/r3/` for the raw metrics, alignment,
renders and scripts; the scripts are the Phase 11 pipeline copied and
re-pointed at 102 WordCraft pages).

## Baseline (Phase 11, before this round)

| | Microsoft Word 2013 | WordCraft 0.18.1 |
|---|---|---|
| Pages | **100** | **109** (+9, +9%) |
| SSIM mean (content-aligned) | — | 0.8124 |
| Mean block ratio | — | 0.6689 |

Root cause (Phase 5/11): Arabic font substitution — Simplified Arabic
→ Noto Naskh Arabic (+3.7% wider advances, +2.7% taller lines) — compounded
by space-only justification (no kashida). Drift: front matter +2, Ch1 +1,
Ch2 +6, Ch4 0.

## Step 1 — re-run with the genuine Simplified Arabic installed (no code)

The parent reinstalled the genuine font on the host
(`/usr/share/fonts/truetype/simplified-arabic/simpo.ttf`,
md5 `dd1e2ecd17620c6c80cdc79f20aa1bde`, verified in `fc-list`).

**Result, same unmodified thesis docx, same pre-fix binary:**

| | Pages | SSIM mean | SSIM median | PixDiff mean | Mean block ratio |
|---|---|---|---|---|---|
| Baseline (Noto Naskh) | 109 | 0.8124 | 0.7971 | 11.67 | 0.6689 |
| **System font (r2)** | **102** | **0.8456** | **0.8331** | **9.84** | **0.7754** |

Per-section drift, r2 (Word → WordCraft): front matter 10 → 11 (**+1**),
Ch1 13 → 13 (+0), Ch2 52 → 53 (**+1**), Ch3 4 → 4 (+0), Ch4 14 → 14 (+0),
conclusion 3 → 3 (+0), references 1 → 1 (+0), appendix 3 → 3 (+0).
Total **+2** (was +9). The only split Word pages are 1 (cover year line
"2026م" spills onto WC p2) and 42 (one Ch2 split). Content alignment needed
**zero** overrides (baseline needed 2); 0 disputed pages.

Evidence the system font is really used (not just installed):
- `strace` on the convert: WordCraft opens
  `/usr/share/fonts/truetype/simplified-arabic/simpo.ttf`.
- `pdffonts` on the r2 PDF embeds `SimplifiedArabic` (CID TrueType);
  the baseline PDF embedded `NotoNaskhArabic-Regular` + `-Bold`.
- Word's own reference PDF embeds `Simplified Arabic` + `Simplified Arabic,Bold`.

**So the system-font path already works: no code was needed to make
WordCraft use the real metrics when the font is installed.** The +9 → +2
closure is the font alone.

## Fix 1 — use the real Simplified Arabic metrics: decision

The task offered two options: bundle `simpo.ttf` into `assets/fonts/`, or
wire the fontdb to prefer the installed system font. The system path is
already wired and proven (above), and it is also the mechanism this codebase
intends — `AGENTS.md`: "Proprietary font requests use installed fonts".
Bundling was **not** done: the repo's clean-room rules (AGENTS.md §23–25)
forbid copying another product's assets and direct font files to
craft-fonts, and a proprietary Monotype font must not be redistributed
inside a code repository. The fix for Fix 1 is therefore the documented
prerequisite, not a vendored file:

- **Prerequisite (added to `SETUP.md`):** Simplified Arabic must be
  installed on the system (`/usr/share/fonts/truetype/simplified-arabic/simpo.ttf`;
  verify with `fc-list | grep -i simplified` and `fc-match "Simplified Arabic"`).
  Without it WordCraft silently substitutes Noto Naskh Arabic and the thesis
  costs +7 pages (109 vs 102).
- **Verified `w:cs` / `font_cs` drives the face choice end-to-end:**
  `crates/doc/src/resolve.rs:67–134` (`ResolvedChar.font_cs`, `resolve()`
  returns the cs variant for rtl/cs runs) → `crates/layout/src/para/chars.rs`
  `lookup_family` / `substitute_face` → `crates/fonts/src/word.rs::resolve`
  (`db.has_family(family)` first, so an installed family is used verbatim,
  `substituted=false`). Empirically confirmed by the embedded
  `SimplifiedArabic` in the r2/r3 PDFs.

Known limitation: only the Regular face is installed on this host. Word's
reference PDF embeds a real `Simplified Arabic,Bold`; WordCraft synthesises
bold from the Regular face (`synth_bold`). A genuine bold face may close
more of the residual drift — flagged as follow-up, not fixed here.

## Fix 2 — Arabic entry in `script_fallbacks` + run-level fallback (code)

**Problem:** when a run's primary font lacks Arabic glyphs (e.g. a Latin run
carrying an Arabic word), the fallback preferred the wider Naskh substitute
even with Simplified Arabic installed:
- `crates/fonts/src/script.rs::script_fallbacks` had **no Arabic arm**
  (Myanmar, Khmer, Devanagari, Bengali, Thai, Lao, Indic — then `_ => &[]`),
  so the system loader had no preferred Arabic list.
- `crates/fonts/src/fontdb/fallback_data.rs::RTL_FALLBACKS` (all three
  platform variants) started with `Noto Naskh Arabic` and did not list
  Simplified/Traditional Arabic at all, so both the per-character
  (`fallback.rs::loaded_fallback`, rank closure) and the run-level
  (`fallback_order`) rankings preferred Noto Naskh.

**Change** (commit `Fix 2`, 3 files):
- `script.rs`: `Script::Arabic` arm —
  `["Simplified Arabic", "Traditional Arabic", "Arabic Typesetting",
  "Sakkal Majalla", "Noto Naskh Arabic", "Amiri", "Noto Sans Arabic",
  "Vazirmatn"]` (Word's Arabic document fonts first, then the open faces;
  same order as the NASKH substitutes in `word.rs`).
- `fallback_data.rs`: `"Simplified Arabic", "Traditional Arabic"` head all
  three `RTL_FALLBACKS` lists. The rank only orders *loaded, covering*
  faces, so an absent name is skipped and Hebrew fallback is unaffected
  (a face that does not cover the character never wins).
- Tests (3 new, all in `crates/fonts`):
  - `script::tests::arabic_prefers_microsoft_arabic_faces_over_open_substitutes`
    (arm order + `fallback_rank` ordering; deterministic).
  - `fontdb::fallback_data::tests::rtl_fallbacks_prefer_microsoft_arabic_faces`
    (list order; deterministic).
  - `tests::arabic_fallback_prefers_installed_simplified_arabic`
    (end-to-end: per-char *and* run-level fallback return Simplified Arabic
    when both it and Noto Naskh are installed; skipped cleanly when they
    are not; also checks the joining forms in that face).
  - All three were verified to **fail with the functional hunks reverted**
    and pass with them; the two pre-existing Arabic fallback tests still pass.

**Checks:** `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-fonts
--all-targets -- -D warnings` clean; `cargo test -p wordcraft-fonts`:
**146 passed, 0 failed, 1 ignored**; `cargo xtask layers`: OK, no violations.

**End-to-end proof** (`fixes-round1/fallback-probe.docx`: a Calibri run
carrying the word العربية, plus a Simplified Arabic control run):

| | Fonts embedded in the probe PDF |
|---|---|
| Before Fix 2 | `LiberationSans`, **`NotoNaskhArabic-Regular`**, `SimplifiedArabic` |
| **After Fix 2** | `LiberationSans`, **`SimplifiedArabic`** only |

The Calibri-run Arabic word now falls back to the installed Simplified
Arabic; Noto Naskh is no longer embedded. Body text already used
run-level fallback (`fallback_for_run` in `chars.rs`/`builder.rs`), so a
joining word is drawn in one face; the renderer's per-character
`fallback_for` calls are UI marks/box labels only, not body text.

**Thesis re-measurement with Fix 2 (r3):** pages **102** (unchanged),
SSIM mean **0.8458** (r2: 0.8456; +0.0002 is subsetting noise), pixdiff
9.81 (r2: 9.84), same two split pages, same worst-5 pages with identical
SSIMs, per-section drift identical to r2. Fix 2 is behaviour-neutral on
this thesis — expected, since its primary font already covers Arabic —
and fixes mixed-font documents, proven by the probe.

## Step 5 — PDF visual-order / ToUnicode for RTL runs: verified, no fix

Checked with `pdftotext -raw` (content-stream order, no layout bidi) on a
body sentence against the docx logical order: **both** Word's reference PDF
and WordCraft's r2 PDF emit the Arabic glyphs in visual (right-to-left)
order in the content stream. WordCraft's `pdf/src/glyphs.rs`
(`visual_order`, `split_clusters`) therefore matches Word's behaviour;
copy-paste reconstruction is the reader's job in both cases. No fix needed.

## What remains (+2 pages)

| Section | Word → WC | Cause (best evidence) |
|---|---|---|
| Front matter +1 | 10 → 11 | Cover year line "2026م" spills onto its own page (WC p2). One-line spill, not gradual drift. |
| Ch2 +1 | 52 → 53 | One split at Word p42 → WC [43,44]. Gradual drift is gone (was +6); a single page boundary flips. |
| Everything else | +0 | Ch1, Ch3, Ch4, conclusion, references, appendix paginate exactly. |

Worst pages are now table-geometry pages (Word 91/87/86/64/74, SSIM
0.68–0.74 — narrower WordCraft table columns, taller rows), not body-text
pages. The remaining body-text drift is the space-only justification
(no kashida) — **that is the next turn**, as scoped. A genuine Simplified
Arabic Bold face (not installed here) may also close part of the residual.

## Files

- `fixes-round1/sm-thesis-wordcraft-r2.pdf` (102 pp, system font, pre-Fix-2 binary)
- `fixes-round1/sm-thesis-wordcraft-r3.pdf` (102 pp, post-Fix-2 binary)
- `fixes-round1/metrics.json` / `metrics.csv` / `alignment.json` (r2);
  `fixes-round1/r3/` ditto for r3
- `fixes-round1/wordcraft/` (r2 150 dpi renders), `fixes-round1/r3/wordcraft/`
  (r3 renders); `word/` is a symlink to `comparison-baseline/word/`
  (the same Word reference renders, not duplicated)
- `fixes-round1/fallback-probe.docx`, `probe-before.pdf`, `probe-after.pdf`
- `fixes-round1/scripts/` (Phase 11 pipeline re-pointed at 102 pages;
  alignment needs no overrides for r2/r3)
- `fixes-round1.md` (this file)
