# Fixes round 19: Word 2013's shrink cap is 0.344, not 0.355 — measured in Word, in Arabic and Latin

**Date:** 2026-12-04. **Status: DONE — engine changed (one constant), validated on the full document.**
Report files: `fixes-round19/word-probe.docx` + `word-probe-spec.json` (Arabic probe),
`word-probe-word.pdf` (Word 2013 render), `latin-probe.docx` + `latin-probe-spec.json`
(Latin probe), `latin-probe-word.pdf` (Word 2013 render), `sm-thesis-wordcraft-r33.pdf`
(100 pp), `word/` + `wordcraft/` (150 dpi PNGs), `word-layout.txt` / `wordcraft-layout.txt`,
`word-bbox.xml` / `wordcraft-bbox.xml`, `metrics.json` / `metrics.csv` / `alignment.json`,
`scripts/` (probe builders, `analyze_word_probe.py`, measurement scripts).

## Task

Round 18 refuted both remaining local explanations for the p56/p28/p57 break divergence
(kern = +0.0000 exactly; no universal sub-point fit-test difference) and derived bounds for a
word-dependent cap factor f(word_width): f(31.76) < 0.3516, f(32.77) < 0.3546,
f(26.50) ≥ 0.3553, f(25.36) ≥ 0.3552, f(15.52) = 0.3550. This round measures the shrink cap
directly in Word 2013 with synthetic justified paragraphs, to determine whether the cap
factor depends on word width and what its shape is. No total-fit DP breaker (rounds 11, 13,
16 reverted it three times).

## Method — synthetic cap-factor probe

For each test word W, a justified paragraph of filler words + a tuning word + W + a trailing
word, with the column width swept in 1-twip (0.05 pt) steps via per-paragraph right indent
(48 steps, 2.35 pt range). Word either fits W on line 1 (overrun ≤ cap) or breaks before it;
the transition indent gives the cap. The trailing word makes every probe paragraph exactly
2 lines, so line 1 is always a full justified line. A separate no-trailing section
cross-checks whether Word shrinks a last line. All designs are chosen so the word cap binds,
not the 0.25 spaces cap (spaces_cap ≥ cap + 2 pt). Verdicts use three signals (line-2 box
count, line-1 box count, word presence on line 2 by text search) with majority vote.

Two measurement artefacts were found and fixed in the analyser (`scripts/analyze_word_probe.py`):
- Word's PDF sometimes writes a word as two glyph runs («من» as «ن» + «م», gap 0.11 pt vs
  ≥ 3.8 pt between real words); pdftotext then emits two `<word>` elements and the box count
  overcounts by one. Fixed by merging adjacent boxes with gap < 1.0 pt (`merge_fragments`).
  Before the fix the Word Arabic run had 26 flagged blocks; after it, 0.
- The text signal must search for the word's stem (leading «ال» stripped, lam-alef ligature
  folded), because the ligature extracts in the opposite order; and it is meaningless when
  the test word is also the filler or the trailing word (Latin "nn").

Host validation: the wordcraft-cli render of each probe gives f ≈ 0.355 for every word
(Arabic 0.3548–0.3558, Latin 0.3545–0.3563), exactly as the host engine should (it used
0.355 + 0.01). Calibration word_args agree with the host to ±0.000 (Latin) and ±0.08 pt
(Arabic, Word's words measure slightly narrower).

## Result 1 — Word 2013's cap is ~0.344, not 0.355 (Arabic)

Word 2013, Arabic, 16 pt Simplified Arabic, 8 test words (host-basis f = cap / host word_arg):

| word | word_arg (Word) | cap (pt) | f (host basis) | f (Word basis) |
|---|---|---|---|---|
| هذا | 20.987 | 7.220 | 0.3439 | 0.3440 |
| البحث | 35.495 | 12.214 | 0.3441 | 0.3441 |
| الاجتماعية | 57.775 | 19.880 | 0.3441 | 0.3441 |
| المستقبل | 46.539 | 16.056 | 0.3444 | 0.3450 |
| ما | 15.002 | 5.206 | 0.3458 | 0.3470 |
| معها، | 32.702 | 11.275 | 0.3441 | 0.3448 |
| وتأتي | 31.744 | 10.942 | 0.3446 | 0.3447 |
| التي | 24.945 | 8.740 | 0.3493 | 0.3504 |

Six of eight words cluster at **0.3439–0.3446** (median 0.3443); «ما» (0.3458) and «التي»
(0.3493) sit slightly above. There is **no monotonic word-width trend** («هذا» 21 pt →
0.3439, «التي» 25 pt → 0.3493, «وتأتي» 32 pt → 0.3446, «الاجتماعية» 58 pt → 0.3441).
All 8 transitions are clean step functions (0.05 pt gap, 0 flagged blocks).
No-trailing cross-check («وتأتي»): Word's last-line cap = 10.942 = its justified-line cap
exactly — **Word shrinks last lines with the same cap** (host: 11.292 = 11.292).

This REFUTES the round-18 lower bounds f(26.50) ≥ 0.3553 and f(25.36) ≥ 0.3552: those were
computed from host-measured overruns, which overstate Word's actual overrun (Word's lines
are narrower than the host's by ~0.15–0.6 pt per line — the δ correction). After δ, the
bounds fall to ~0.344, consistent with the synthetic measurement.

## Result 2 — Latin disambiguation: the difference is the product, not the script

The upstream 0.355 was measured in Word for Mac (Latin). Two confounds: product (Mac vs
Windows) and script (Arabic vs Latin). A second probe measured the cap for Latin words in
Word 2013, 12 pt Calibri (Carlito on the host), 6 test words:

| word | word_arg (Word) | cap (pt) | f (host basis) | f (Word basis) |
|---|---|---|---|---|
| text | 21.924 | 7.321 | 0.3340 | 0.3339 |
| justified | 42.006 | 14.099 | 0.3365 | 0.3356 |
| nn | 15.336 | 5.210 | 0.3400 | 0.3397 |
| nnnn | 27.924 | 9.553 | 0.3420 | 0.3421 |
| word | 28.056 | 9.628 | 0.3425 | 0.3432 |
| spaces | 35.136 | 12.092 | 0.3436 | 0.3441 |

**Word 2013's Latin cap is 0.334–0.344 (median 0.3410) — also far below 0.355.** So the
difference is the PRODUCT (Word 2013 Windows vs Word for Mac), not the script. The
Latin–Arabic gap in Word 2013 (~0.003) is small next to the product gap (~0.011) and sits
inside the measurement spread; a single constant of 0.344 fits the Arabic thesis (this
project's reference) and is within 0.003 of the Latin median. No-trailing cross-check
("word"): Word 9.628 = main 9.628 — the last-line cap matches for Latin too.

## Fix — MAX_WORD_OVERRUN 0.355 → 0.344

`crates/layout/src/para/justify.rs`: `MAX_WORD_OVERRUN` 0.355 → **0.344** (the combined
median of the 14 Word 2013 measurements, and the Arabic cluster centre; it matches
«وتأتي» 0.3446 and «معها،» 0.3441 — the p56/p28 words — to within 0.0005). Doc comment
updated to cite the Word 2013 Round 19 measurement and note that Word for Mac measured
0.355. `crates/layout/src/tests.rs`: the 9 `room` computations that pinned 0.355 now pin
0.344, and the `justified_spaces_shrink…` doc comment now cites Word 2013 (the updated
tests fail if the constant reverts to 0.355 — they are the regression test for this fix).
`docs/layout-parity.md`: new 2026-12-04 entry beside the 0.355 row it corrects.

Checks: `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout --all-targets`
clean; `cargo xtask layers` OK (19 crates, no violations); layout suite **919 passed, 3
failed — the same 3 pre-existing hyphenation failures** (`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`), verified identical on the clean tree
by stashing the change and re-running (they fail without the change too — missing
craft-i18n pattern hyphenation, unrelated to the cap).

## Validation on the thesis (r33 vs r32)

Render: `wordcraft-cli convert thesis-final-v3.docx fixes-round19/sm-thesis-wordcraft-r33.pdf`
— **100 pp** (page count preserved), md5 `cbb65047577e53653b078b396ca79c87` (differs from
r32, as expected). Alignment 1:1 on all 100 pages. Reference md5s unchanged (docx
`99c2d9b9…`, PDF `bc2d013b…`). Text layer intact: القرار 110, القارر 0, مراحل 25.

| | r32 (cap 0.355) | r33 (cap 0.344) |
|---|---|---|
| SSIM mean | 0.9691 | **0.9706 (+0.0015)** |
| SSIM median | 0.9708 | 0.9711 |
| SSIM min | 0.8432 | **0.8497** |
| Pages ≥ 0.90 | 99 | 99 |
| pixdiff mean | 2.387 | 2.289 |
| median \|dx\| / \|dy\| | 0.13 / 0.09 pt | 0.13 / 0.09 pt |

- **p56 FIXED: 0.8432 → 0.9708 (+0.1276)** — the only page below 0.90 is gone as a problem page.
- **p28 FIXED: 0.9212 → 0.9655 (+0.0443).**
- **p57 FIXED: 0.9230 → 0.9668 (+0.0438).**
- Also improved: p70 +0.0280, p50 +0.0129, p51 +0.0093. **6 pages improved > 0.002.**
- **REGRESSION — p61: 0.9653 → 0.8497 (−0.1156), the ONLY page regressed > 0.002.**
  p61 is now the worst page. All other 93 pages changed by ≤ 0.002.

The fix is kept: it is a measured correction (Word 2013's cap is 0.344, proven by direct
synthetic measurement in both scripts), it fixes the three worst pages, and the net effect
is positive (SSIM +0.0015, worst page 0.8432 → 0.8497) — the same judgement as round 6,
which kept its fix despite the p78/p79 regression. The p61 regression is reported honestly
below, not hidden.

## Root cause of the p61 regression — the cap varies by word

p61's paragraph (para 380, line 10) breaks before «التسويق» in r33 but Word keeps it.
The r32 fit-log gives the exact numbers for that FIT event (j=944, «التسويق»):

- word_arg = 43.094, overrun = 15.109, space_w = 66.016, shrink (0.355) = 15.298,
  **margin = +0.1989** (fits, razor-thin, in r32).
- With cap 0.344: shrink = 0.344 × 43.094 = 14.824, margin = 14.824 − 15.109 + 0.01 =
  **−0.275** → breaks early. That one early break cascades through the whole paragraph
  (Word 37 lines, WC-r33 38 lines), which is the entire −0.1156 SSIM drop.
- For Word to keep «التسويق», its cap for this word must be ≥ (15.109 − 0.01) / 43.094 =
  **0.3504**.

So Word's cap is **not a single constant**: synthetic probes give 0.344–0.349 across words,
and the thesis p61 line needs ≥ 0.3504. The spread (±0.003–0.006) is larger than the sweep
granularity, so it is real, not noise. A single constant cannot be exact for every word;
0.344 is the best single value (it matches 6 of 8 Arabic probe words and the p56/p28 words
to < 0.001, and the Latin median to 0.003). **Next step (round 20): find what the per-word
cap depends on** — candidates: the word's glyphs/length, the line's space count (p61's line
has 13 spaces vs ~23 in the synthetic lines), or the paragraph context. A cap of 0.351
would thread the four thesis cases (p56 needs < 0.3524, p61 needs ≥ 0.3504) but it
contradicts the direct synthetic measurement (0.3446 for «وتأتي»), so it must NOT be adopted
without a measurement that explains the variation — do not guess a fix.

## Incidents

- Win7 VM booted from `office-spss-ready` for both Word renders (Arabic probe 45 pp,
  Latin probe 22 pp — both match the host page counts), then shut down cleanly via QMP
  `quit` to free memory for the build. Disk + snapshot intact; no guest state needed
  afterwards (both PDFs were uploaded to the host first).
- No host replacement during this round; fonts (Simplified Arabic + Carlito) verified
  present before the r33 render.
- Build: `cargo build -p wordcraft-cli --release` 16m 04s, no interruption. The first
  `cargo test` invocation errored on multiple test-name filters (cargo takes one); the
  clean-tree comparison was done with a full-suite run instead.
- The control/transfer/receiver servers (8900/8897/8899) were started for the VM work;
  the VM is down and the servers are idle.
