# Fixes round 26: the bidi base level follows the first strong character — p22 footnote markers FIXED

**Round 26 (2026-12-05). Engine r44. One engine fix, validated. p22
0.9595 → 0.9636 (+0.0041). 1 page improved >0.002, 0 regressed >0.002.
Mean SSIM 0.9786 → 0.9787; min 0.9580 (p91, unchanged); ALL 100 pages
≥0.95 SSIM (88 ≥0.97). Page count stays 100 pp.**

Reference (unchanged): docx `~/workspace/sm-purchase-analysis/thesis-final-v3.docx`
(282,659 B, md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`); Word 2013 PDF
`thesis-final-v3-gridfix.pdf` (100 pp, md5 `bc2d013b38c5b3504a7010d0cf948103`).
Renders: `fixes-round26/sm-thesis-wordcraft-r44.pdf` (100 pp); metrics
`fixes-round26/metrics.json` / `metrics.csv` (script
`fixes-round26/scripts/compute_metrics.py`, Word renders in `fixes-round26/word/`,
copied from round 25; alignment identity 1:1 — both 100 pp).

Baseline for this round is r42 (the Round 25 follow-up, commit `91faafd`,
which validated the sibling's bidi fix — see below), not r40: mean 0.9786,
min 0.9580, 88 pages ≥0.97.

## The sibling's bidi fix — validated, already committed as 91faafd

The sibling's Round 25 bidi fix (`european_terminators_to_paragraph_level` in
`crates/layout/src/para/bidi.rs`: a bare "0.0%" cell reads "%0.0" in Word,
p86–89 Table 7) was validated by the sibling and committed as the Round 25
follow-up (`91faafd`, "percent sign at the paragraph level — p86-89 FIXED").
I verified it independently before building on it: my own rebuild from
`26cd10a` + the preserved patch (`~/workspace/r25-scratch/sibling-bidi-fix.patch`)
produced a PDF **byte-identical** to the sibling's r42
(md5 `02215da290ff8ad52411c6c2376e26e5` for both), and my metrics run on it
reproduced the sibling's numbers exactly:

| page | r40 | r42 | Δ |
|------|-----|-----|---|
| p86 | 0.9658 | 0.9760 | +0.0102 |
| p87 | 0.9633 | 0.9738 | +0.0105 |
| p88 | 0.9644 | 0.9743 | +0.0099 |
| p89 | 0.9655 | 0.9759 | +0.0104 |

Mean 0.9782 → 0.9786, min 0.9580, 0 pages regressed >0.002. The fix is kept;
this round's work starts from HEAD `91faafd`. (The sibling's intermediate r41
was built without the Round 25 table fix — p91 0.9490 there — so r41 is not a
baseline for anything; r42 is.)

## p91 (0.9580, worst page) — both remaining causes REFUTED, no fix

**Table-height excess REFUTED.** Measured with a new script
(`~/workspace/r26-scratch/table91.py`, reading rule positions from the raw PDF
streams): Table 1 (Table 12) centre-to-centre height Word 140.88 vs r40 140.82
(Δ −0.06); Table 2 Word 211.23 vs r40 211.23 (Δ 0.00); top rule +0.06/+0.03,
bottom rule 0.00/+0.03. There is NO height excess left — Round 25's ~+0.18 pt
figure was evidently a pre-bottom-border-fix measurement. **`band_b` in
`layout_table_rows` is NOT a remaining defect** — no fix to make there. (The
apparent second stroke at y=97.53/501.59 is the grey header shading fill's top
edge, correctly placed 0.25 pt below the rule centre — not a duplicate rule.)

**Body baseline offset — measured precisely, no fix.** New script
`~/workspace/r26-scratch/baselines26.py` (fontmap Tm baselines): +0.08–0.17 pt
on body/table lines, document-wide (p19/p21/p22/p91), NON-accumulating, pitches
match to ±0.1 pt. The Tf-size anomaly (Word Tf 11.04/15.96 vs WC 11.0/16.0) was
examined and REFUTED as the cause (it predicts opposite signs for p91 vs p22,
but both measure +0.1). No single line-height/font-metric rule explains it; it
sits at the ±0.1 pt measurement noise floor and is sub-pixel at 150 dpi
(0.2 px). No fix guessed — fix only if a clear measurement emerges.

p91 is 0.9580 in r42, r43 and r44 alike. Root cause still open.

## Fix — the bidi base level follows the first strong character (p22)

**Ground truth (measured with `pdftotext -bbox`, Word p22 vs WC r42):** the
footnote bands y=643–701 pt dominate p22's diff (mean|d| 36–40), while body
bands are only 5–12. Word puts the marker "1" at x=75.5–78.8 (left edge,
before "Impact" at 81.0) and "2" at x=92.7–95.9 (before "Setiawan," at 98.2);
WC r42 puts "Impact" at x=75.4 (left edge) and the marker "1" at x=536.7–540.0
(right edge), "2" likewise — so WC's footnote text is shifted left by ~5.6 pt
(the marker width) and the marker is on the opposite end. Footnote line y
positions match within 0.14 pt (Word 644.20/657.31/669.43/688.84/701.95 vs WC
644.31/657.19/669.40/688.93/701.81). All 43 footnote paragraphs in the docx
carry `w:bidi`; the English ones (id 5, 6, 7, 8) have NO `w:rtl` on their text
runs, while Arabic ones do. The marker is an atomic cluster (`note_ref` in
`crates/layout/src/para/paragraph.rs`, shaped via `shape_atomic`).

**Root cause:** the paragraph level came from `crates/layout/src/para/paragraph.rs`:
`let rtl = rp.bidi || (!bidi_is_explicit(p, env) && first_strong_rtl(&p.text))`
— for footnote paragraphs `rp.bidi` is true (`w:bidi` present) → level 1 → UAX
#9 reversal puts the marker at the right end. Word puts the marker at the left
for English footnotes and at the right for Arabic ones — i.e. Word's marker
placement follows the footnote text's first strong character, not `w:bidi`.
The text itself lays out LTR in both PDFs (only the marker is misplaced).
Scope check (measured): in `document.xml`, 669 paragraphs carry `w:bidi` and
ZERO have first-strong L — the conflict exists only in the footnotes (4
English ones). 295 `w:bidi` body paragraphs have no strong character at all
(they keep the explicit direction under the new rule). No table carries
`tblPr` bidi. The 9 table paragraphs with first-strong L are the Roman-numeral
index entries ("i", "ii", …) with no explicit direction — unaffected either way.

**The fix, in two parts** (`crates/layout/src/para/bidi.rs`,
`crates/layout/src/para/paragraph.rs`, `crates/layout/src/para.rs`):

1. **Base level** (`layout_para`): `let rtl = match first_strong(&p.text)
   { Some(rtl) => rtl && !(bidi_is_explicit(p, env) && !rp.bidi), None =>
   rp.bidi };` — the base level follows the first strong character when one
   exists. The explicit direction is NOT simply ignored: an explicitly
   left-to-right paragraph stays left to right even when its first strong
   character is right to left (test #2150 — a Persian-first paragraph with
   `w:bidi` off still reads left to right). An explicitly right-to-left
   paragraph does NOT force a right-to-left base level (the footnote case).
   With no strong character the explicit direction stands. `rp.bidi` (the
   layout direction: indents, alignment, line mirroring) is untouched — setting
   it was tried and reverted in Round 11 (it flips 128 paragraphs). New
   `first_strong(text) -> Option<bool>` in `bidi.rs` replaces `first_strong_rtl`
   (whose doc comment claimed the direction is taken from first-strong only
   "when no explicit direction is set" — refuted by the p22 measurement).
   `bidi_is_explicit` is restored with the asymmetric rule documented.
2. **Paragraph level in `reorder_line`** (`bidi.rs`): the base level is stored
   on `ParaLayout` as `bidi_rtl` and used ONLY as the fallback for clusters
   the level vector does not cover. The per-line rule L1 keeps the line's
   layout direction (`rtl_para`). The two must not be confused — see the
   r43 regression below.

**The r43 regression (measured, fixed, not shipped).** The first version of
this fix used the base level for BOTH the fallback and L1. r43: p22 improved
0.9595 → 0.9636 (+0.0041) BUT 7 pages regressed >0.002 — p5 −0.0943,
p97 −0.0544, p99 −0.0272, p4 −0.0297, p100 −0.0147, p3 −0.0083, p7 −0.0045;
mean 0.9786 → 0.9763, min 0.8950. Root cause: an Arabic paragraph with NO
explicit direction (Round 11's set — TOC, front matter, questionnaire) has
layout LTR (`rp.bidi` false) but base RTL. Its trailing spaces take the L1
level; giving them the base level 1 reversed them to the line's start and
shifted the whole line right by a space. The L1 level is the line's layout
direction, the fallback level is the bidi base level. After the split (r44),
all 7 pages return EXACTLY to their r42 values (deltas +0.0000) and p22 keeps
its gain. r43 is kept as evidence (`fixes-round26/sm-thesis-wordcraft-r43.pdf`,
mean 0.9763) and is NOT the shipped engine.

**Measured effect (r44 vs r42, 100 pp):** p22 0.9595 → 0.9636 (+0.0041) —
marker "1" now at x=73.2–76.5 (left), "Impact" at 78.7, exactly the Word
layout mirrored. **Improved >0.002: 1 page (22). Regressed >0.002: 0 pages.**
Overall mean 0.9786 → 0.9787, median 0.9757 → 0.9758, min 0.9580, median
|dx| 0.13 pt, |dy| 0.07 pt (unchanged); alignment 1:1 on all 100 pages.
Worst pages now: 91 (0.9580), 22 (0.9636), 49 (0.9671), 23 (0.9677),
67 (0.9678).

**p22 remaining gap (0.9636):** the footnote lines sit ~2.3 pt left of Word's
(marker 73.2 vs 75.5, "Impact" 78.7 vs 81.0 — a uniform line-position offset,
not a cluster-spacing issue). The footnote paragraphs carry no indent and the
Footnote Text style carries no indent, so the offset is not an indent rule
being missed; its mechanism is not pinned down. Band analysis on r44 p22:
footnote bands y=633.6–652.8 (mean|d| 26.65) and y=691.2–710.4 (23.69) still
dominate; body bands are 0–5.9. Next round: measure what sets the footnote
area's left edge before guessing a fix.

**Test (§29):** `a_paragraphs_bidi_base_level_follows_its_first_strong_character`
(`crates/layout/src/tests.rs`) — an English paragraph with explicit `w:bidi`
keeps its leading number first; an Arabic one puts it last; an LTR paragraph
is unchanged. Verified it PASSES with the fix and FAILS without it (`git stash`
on the three engine files only). It uses Inter only — no system font added to
the test DB (Round 25 pollution lesson). The #2150 test
(`latin_text_keeps_its_digits_spaces_and_punctuation_in_order`) pins the
explicit-LTR side of the rule and caught the naive first version: with the
naive rule it failed ("2-naphthol: the Latin text comes after the Persian
words, on their right"); it passes with the asymmetric rule.

## Checks

- `cargo test -p wordcraft-layout --lib`: **927 passed, 3 failed, 2 ignored**
  — the 3 are the pre-existing hyphenation tests
  (`auto_hyphenation_breaks_long_words`,
  `fragmented_hidden_text_lays_out_like_the_visible_text`,
  `hyphenation_and_proofing_follow_each_runs_language`), verified identical on
  the clean tree in Round 24. (The `a_megabyte_long_word_lays_out_quickly`
  timing test failed once under parallel-build load and passes alone in 11.01 s
  — load flakiness, as in Round 25.)
- `cargo test -p wordcraft-doc --lib`: **357 passed, 0 failed**.
- `cargo fmt --all --check`: clean. `cargo clippy -p wordcraft-layout
  --all-targets -- -D warnings`: clean. `cargo xtask layers`: OK, 19 crates,
  no violations.
- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p
  wordcraft-cli --release` — r44 in 19m 41s, binary newer than the last source
  edit; render 100 pp. Reference md5s unchanged after the round (docx
  `99c2d9b9…`, Word PDF `bc2d013b…`); all fonts verified present before the
  r44 render (SA Regular + Bold, Carlito 4 faces, TNR 4 faces, md5s verified).

## Incidents

- **Host VM replacement mid-round wiped `/usr/share/fonts` again** (after the
  r43 render): Simplified Arabic, Carlito and Times New Roman all gone.
  Reinstalled from `~/workspace/fonts/` (renamed to the expected filenames
  `simpo.ttf`/`simpbdo.ttf`/`times*.ttf`) + `fc-cache`, md5s verified
  (SA `dd1e2ecd…`, SA Bold `55f991fd…`, TNR `01d51f02…` / `a0ca394c…` /
  `4e082879…` / `325b7ab3…`). Noto Naskh Arabic survived in
  `/usr/share/fonts/truetype/noto/` (base-image fonts are not wiped; only the
  manually added ones are). The r43 render itself is valid (rendered before
  the replacement).
- **Service restart during the r43 metrics run** — the PNGs/layout/bbox had
  already been written from the r43 PDF, so the metrics were re-run after the
  restart with no re-render needed.
- **Orphaned pre-compaction command stashed my changes mid-build.** A
  clean-tree verification command from before the compaction (`git stash push`
  + suite + `git stash pop`) ran while the r44 build was in flight and stashed
  the four changed files. It completed (test + pop) and the changes were
  restored byte-identically (diff re-verified). The r44 binary is unaffected:
  the layout crate had compiled before the stash (rustc for wordcraft-cli
  started 07:03, the stash ran 07:17), and the r44 render differs from r43 in
  exactly the L1-split behaviour.
- **Leftover probe removed:** a `#[cfg(test)] mod r26_probe` block (a
  marker-levels probe that panics by design, from the pre-compaction
  root-cause analysis) was sitting uncommitted at the end of `bidi.rs`. It is
  NOT part of this change and was deleted before committing (§35 — no scratch
  in the tree).

## What remains

- **p91 (0.9580, worst page):** the +0.08–0.17 pt body baseline offset
  (unexplained, at the measurement noise floor) — no fix guessed.
- **p22 (0.9636):** the ~2.3 pt footnote-line left shift — measure what sets
  the footnote area's left edge before fixing.
- **p49 (0.9671), p23 (0.9677), p67 (0.9678):** not yet root-caused.
- **Round-trip (Phase 15)** still unproven. The rayaleflam ligature under
  `ligatures="none"` not separately verified.
- The 2026-12-04 daily Command Center log-confirmation remains outstanding
  (held under the no-report-between-rounds order).
