# Fixes round 10 — p56 horizontal drift + p23 shift (one line down)

**Status: MIXED — p23 improved, p56 NOT fixed (root cause identified, fix needs a new line breaker), one page regressed (p22) via a pagination cascade. No code change landed: the first fix attempt was measured, proven wrong, and reverted.**

## Result (r16, Carlito installed, code = round 9)

| | Round 9 (r15) | Round 10 (r16) |
|---|---|---|
| Pages | **100** | **100** |
| SSIM mean (aligned) | 0.9437 | **0.9431** (−0.0006) |
| SSIM median | 0.9434 | 0.9432 |
| SSIM min | 0.8398 | 0.8284 |
| Pages ≥ 0.90 SSIM | 95 | 95 |
| Alignment | 1:1 on all 100 pp | 1:1 on all 100 pp |
| bbox median \|dx\| | 0.22 pt | 0.21 pt |
| bbox median \|dy\| | 0.09 pt | 0.09 pt |

Per-page (SSIM, before → after): **p23 0.8399 → 0.8644 (+0.0245)**,
p83 0.9625 → 0.9703 (+0.0078); **p22 0.8977 → 0.8284 (−0.0693)**,
p85 0.9774 → 0.9704 (−0.0070); all other pages within ±0.005.
Worst pages now: **22 (0.8284), 56 (0.8398), 23 (0.8644), 7 (0.8922),
100 (0.8997)**.

Reference md5s unchanged (docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
`bc2d013b38c5b3504a7010d0cf948103`). Full layout suite: **913 passed,
3 failed** — the same 3 pre-existing hyphenation/proofing failures
(missing craft-i18n data); the new test count is 912 (round 9) + 1,
but that test was reverted with the fix it guarded (see below).

## p23 — root cause: Calibri substituted by Liberation Sans in the footnotes (FIXED as a font prerequisite)

The p23 body block sits one line (~40 pt) too low because WordCraft's
p22 holds **12 body lines** where Word holds **13**; the line
«بناء على توصيات المؤثرين…» is Word p22's last body line but WordCraft
p23's first. The page-break decision is driven by the footnote area
(`notes_limit` in `flow.rs` subtracts the footnote heights from the
body): WordCraft's footnote area on p22 was one line too tall.

The footnote area is too tall because of a **font substitution** — the
same class of root cause as Round 1, but for the Latin text. The
footnote (`FootnoteText`, 10 pt) inherits its Latin font from the
`Normal` style: **Calibri** (ascii/hAnsi). Neither Calibri nor its
metric-compatible twin Carlito is installed on the host, so WordCraft
falls back to Liberation Sans (Arial metrics), **~12% wider** than
Calibri. Measured on p22 footnote 2 (Word vs WordCraft r15):
`Consumer` 41.4 → 46.1 pt, `Purchase` 37.0 → 42.2,
`Decisions` 38.2 → 43.3, `Brand` 24.2 → 26.7, `Awareness,` 46.6 →
52.2. The wider font makes footnote 2 take **3 lines instead of
Word's 2** (Word's line 2 ends «…Customer Engagement.»; WordCraft's
ends «…Customer» and spills «Engagement.» to a third line), the
footnote area grows by one line, the body area shrinks, and p22's
13th body line spills to p23.

**Fix (host prerequisite, no code):** install **Carlito** (OFL,
metric-compatible with Calibri) from google/fonts, four faces, to
`/usr/share/fonts/truetype/carlito/` + `fc-cache`, with copies kept in
`~/workspace/fonts/carlito/` (survives a VM replacement; see
SETUP.md). Verified: with Carlito the footnote Latin word widths match
Word to **±0.1 pt** (`Purchase` 37.0 → 37.1, `Decisions` 38.2 → 38.3,
`Brand` 24.2 → 24.2), footnote 2 is back to **2 lines** like Word, and
**p23 improves 0.8399 → 0.8644**. Carlito is OFL (free), so installing
it on the host is allowed; it is **not** bundled into the repo
(AGENTS.md §25: fonts belong in craft-fonts).

**Caveat — the p22 regression is a pagination cascade, not a font
error.** Installing Carlito also changes the footnote heights on p21
(the Latin URLs in its Arabic footnotes now render at Calibri metrics),
and p21's 13th body line sits on a razor-thin `notes_limit` threshold
(the line plus its kept `space_after` must clear the separator):
r16 p21 holds 12 body lines where Word and r15 hold 13, so the line
«نأ هذه صئاصخلا…» spills to p22, and p22 regresses 0.8977 → 0.8284.
The footnote rendering itself is now correct; the page-break
threshold is font-metric-sensitive. Fixing that sensitivity (how the
footnote heights feed `notes_limit`) is the Round 11 target.

## p56 — root cause: greedy line breaker vs Word's total-fit breaker (NOT fixed; no per-line fix exists)

The p56 drift is real and measured: dy = 0 for all 174 matched words,
but dx grows down the page (top lines ≈ 0, then 14, 42, 53, 81, 96, …
peak ~115 pt mid-page). The drifting paragraph is docx para 275
(2110 chars, single long justified paragraph, `jc=both`,
`w:line="360"`, `<w:bidi/>`, 16 pt Simplified Arabic). Word widths are
identical Word vs WordCraft (±0.1 pt); the natural space is 5.08 pt
in both. On p56, **7 of 16 WordCraft lines have natural total >
468 pt** (overruns +2.6 to +13.1) with gaps shrunk to 4.0–4.9 pt, while
Word's corresponding lines break earlier and stretch gaps to 5.4–8.3 pt.

**Decisive probe proof** (`probe-para275.docx` / `probe-para275-c15.docx`,
same paragraph text, same properties): with compatibilityMode 14
WordCraft breaks before «وتأتي» — 13 words, gaps 5.1–5.8, matching
Word exactly. With compatibilityMode 15 (the thesis's mode, only the
settings value flipped) WordCraft fits «وتأتي» — 14 words, gaps 4.2,
reproducing the thesis r15 line 3 exactly. So the compat-15 shrink
gate is what packs the extra word on.

**First fix attempt — DISABLED the shrink for RTL, measured, proven
wrong, reverted.** `shrink_spaces` was gated with `&& !rp.bidi`
(`lines.rs`) plus a regression test. The re-render was a clear
**regression: 101 pp (was 100), SSIM mean 0.9437 → 0.8703**, alignment
broken from Word 43 onward (Word 42's content spans WC [42, 43]). The
hypothesis "Word 2013 does not shrink spaces in RTL" is **false**:
a fragment-safe gap measurement over all 16 pt body lines shows Word
shrinks on **219 of 671 lines (33%)**, gaps down to 3.85 pt, overruns
to 33.4 pt — and WordCraft-with-shrink shrinks on 222 lines, nearly
the same count. Disabling the shrink removes a load-bearing behaviour
and costs a page. The change and its test were reverted
(`git checkout -- crates/layout/src/para/lines.rs
crates/layout/src/tests.rs`); the working tree is back to round 9.

**Why no per-line gate can fix p56 (proven by counterexample).** The
Mac constants (`MAX_SPACE_SHRINK = 0.25`, `MAX_WORD_OVERRUN = 0.355`
in `justify.rs`, measured on Latin text) over-fit p56 but under-fit
elsewhere. p56 line 3: overrun 10.9 pt, word+space 31.78 pt, ratio
0.343 — Word rejects it (breaks before «وتأتي»). p13 y=298.3: overrun
23.2 pt, word+space 58.58 pt, ratio 0.396 — Word **accepts** it (fits
16 words, shrinks to gap 3.88). Any gate that rejects p56's 10.9
overrun also rejects p13's 23.2, and any gate that accepts p13's 23.2
also accepts p56's 10.9 — under every measure (overrun, overrun/word,
overrun/spaces, rendered gap) p56 is the *easier* fit, yet Word fits
p13 and not p56. The two paragraphs have **identical** paragraph
properties (`w:bidi`, `w:spacing`, `w:jc`, same rPr), so no paragraph
property distinguishes them either. Conclusion: **Word's line breaking
is a paragraph-level (total-fit / Knuth-Plass-like) optimisation, and
WordCraft's greedy breaker cannot reproduce its decisions with any
per-line threshold.** The p56 fix requires a better line-breaking
algorithm (lookahead / total-fit), which is Round 11+ work — not a
gate tweak. (Side note: `pdftotext -bbox` fragments Arabic words, so
naive word-count natural-width arithmetic overcounts spaces; the
gap-based measurement used here is fragment-safe.)

## What remains

- **p56 (0.8398):** needs a total-fit / balanced line breaker (see
  above). This is the largest remaining fidelity gap and the Round 11
  target.
- **p22 (0.8284, regressed this round):** the `notes_limit` /
  footnote-height sensitivity — a tiny font-metric change moves a body
  line across a page boundary. Investigate how the note-box heights
  (incl. trailing `space_after`, URL line-breaking inside Arabic
  footnotes) feed the limit, and whether Word reserves the same amount.
- **p23 (0.8644):** improved but still 3rd worst; should recover
  further once the p21/p22 pagination cascade is fixed.
- **p7 (0.8922), p100 (0.8997):** unchanged this round; not yet
  investigated.
- **Phase 15 (round-trip) still unproven:** display matches Word, but
  whether a WordCraft-saved file reopens in Word with its settings
  preserved is untested.
- **Host prerequisites to verify before every measurement:**
  Simplified Arabic (`fc-list | grep -i simpl`) **and** Carlito
  (`fc-list | grep -i carlito`) — a VM replacement wipes
  `/usr/share/fonts`; reinstall from `~/workspace/fonts/` + `fc-cache`.

## Files

- `fixes-round10.md` (this report), `metrics.json` / `metrics.csv`,
  `alignment.json`, `sm-thesis-wordcraft-r16.pdf` (100 pp),
  `word/` + `wordcraft/` 150-dpi renders, `word-bbox.xml`,
  `wordcraft-bbox.xml`, `word-layout.txt`, `wordcraft-layout.txt`.
- `scripts/`: `align_seq.py`, `compute_metrics.py`, `bbox_stats.py`,
  `dispute.py` (from round 9) + `analyze_pages.py` (per-line dx/dy
  bands; bbox XML is XHTML-namespaced), `make_probe.py`,
  `shrink_test.py`, `word_shrink_test.py` (position-based width lookup
  — **unreliable**, produced absurd natural totals; do not reuse as-is).
- `probe-para275.docx/.pdf` (compat 14, matches Word),
  `probe-para275-c15.docx/.pdf` (compat 15, reproduces the thesis
  divergence), `probe-space.docx/.pdf` (natural space = 5.08 pt).
- `build.log` is scratch (not committed). No code change in this round
  (the shrink-disable fix was reverted); `SETUP.md` gains the Carlito
  prerequisite section.
