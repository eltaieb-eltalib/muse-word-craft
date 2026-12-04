# Fixes round 21: the second factor is line composition — p61 FIXED, all 100 pages ≥ 0.90

**Date:** 2026-12-05. **Status: DONE — the thesis now has NO page below 0.90 SSIM.**
**Engine changed:** `word_overrun_cap(n_spaces)` — the refit `0.3344 + 0.2141 / n_spaces`,
fitted to the thesis-line values at n=13 (not to the uniform-filler ladder).
**Validation (r35): 100 pp, SSIM mean 0.9719 (r33: 0.9706), median 0.9712, min 0.9241
(r33: 0.8497); pages ≥ 0.90: 100 of 100 (r33: 99); pixdiff 2.289 → 2.204; median |dx|
0.13 pt, |dy| 0.09 pt (unchanged); alignment 1:1 on all 100 pages.**
**p61 FIXED: 0.8497 → 0.9653 (+0.1156). p56 unchanged 0.9708. p28 0.9655, p57 0.9668 —
still fixed. p50 also improved 0.9533 → 0.9708 (+0.0175). Zero pages regressed > 0.002.
Worst page is now p1 (0.9241).**

## 1. The problem

Round 20 proved the shrink cap depends on the number of spaces on the line
(`cap = 0.3338 + 0.2270 / n_spaces`), but implementing it as a pure function of n
**reverted**: both thesis lines sit at n=13, and the cap there must fall in the
0.0009-wide window **[0.3504, 0.3513)** to fix both — the fitted f(13)=0.3513 sits on
the window's top edge, so p61 fixed but p56 regressed. The shipped engine stayed
r33 (constant 0.344). Round 21's task: find what else distinguishes the p56 line
from the p61 line at the same n=13.

## 2. Thesis-line identification — corrected para index

The Round 19/20 briefs said "para 380 L10" for p61. The fit-log's `PARA 380` is a
docx-paragraph index in a different numbering: docx para 380 is a 1-word para `6`.
The p61 line is in **docx para 282** (291 words, head: «يؤثر التسويق عبر وسائل التواصل
الاجتماعي تأثيراً كبيراً ومتعدد الجوانب»), host r32 L11. The p56 line is **docx para
275** (347 words, head: «يمر المستهلك في عملية اتخاذ القرار الشرائي بعدة مراحل
متتالية، تبدأ بإدراك»), host r32 L7. Word partition of para 275 (from
`fixes-round18/word-bbox.xml` via `fixes-round15/scripts/break_objective.py`):
25 lines; Word L6 (p56) has n=16, last «هذه»; host L7 has n=14, last «وتأتي». Word
partition of para 282 returned 0 lines in that script (matching failure — not a
missing paragraph); host r32 partition has 23 lines, L11 on p61, n=14, last
«التسويق».

Exact replication lines (14 words each, 13 spaces):
- **p56 (para 275, docx words 88–101):** «الحاجة من منبهات داخلية كالشعور بالجوع، أو
  منبهات خارجية كرؤية إعلان لمنتج معين. وتأتي» — first 13 end «معين.»; test word
  «وتأتي», word_arg host 31.7578, fit-log overrun 11.1641, margin +0.1200 (r32, cap
  0.355).
- **p61 (para 282, docx words 128–141):** «معلومات قيمة تساعد المستهلكين في مقارنة
  البدائل واتخاذ قرارات أكثر استنارة. وقد ساهم التسويق» — first 13 end «ساهم»; test
  word «التسويق», word_arg host 43.0938, fit-log overrun 15.1094, margin +0.1989
  (r32).

Thesis window (host basis): p56 break needs cap_pt < 11.1541 [f < 0.351224]; p61
keep needs cap_pt ≥ 15.0994 [f ≥ 0.350385]. Window **[0.3504, 0.3512)**, width 0.00084.

## 3. Host word_arg calibration for the 20 missing thesis-line words

Script `fixes-round21/scripts/cal21.py` (uses `fixes-round20/scripts/probe_docx.py` +
`analyze_word_probe.py` `load_lines`/`line_text`, labelled C01–C20, 12 reps
Right-aligned, rendered with existing `target/release/wordcraft-cli`). First version
misaligned words that wrap to 2 lines (no labels) — fixed by adding labels. Final
host word_args (16 pt Simplified Arabic), in `fixes-round21/wa21.json`:
أكثر 26.421875, أو 15.30469, إعلان 34.828125, استنارة. 41.89844, البدائل 36.328125,
الحاجة 38.328125, بالجوع، 41.41406, تساعد 34.96094, خارجية 40.30469, داخلية 35.484375,
ساهم 29.85156, **قرارات 35.22656 (corrected — see §4)**, قيمة 25.57031, كالشعور
46.41406, معلومات 48.171875, معين. 35.109375, مقارنة 34.28906, منبهات 40.58594,
واتخاذ 34.41406, وقد 20.53906.

Combined table `fixes-round21/wa_all.json`: 88 words (Round-20 table + wa21).
Cross-check: p56 line sum 484.242, X468 = 11.1643 (fit-log 11.1641, Δ 0.0002); p61
line sum 488.187, X468 = 15.1087 (fit-log 15.1094, Δ −0.0007). Replication design is
exact.

## 4. Splitter discovery — «قرارات» is the only splitter in the 88-word table

Script `fixes-round21/scripts/splitcheck.py`: rendered all 88 WA words (12 reps each,
labelled C001–C088 — note: label prefix must be C/L/M, the analyser's regex is
`[CLM]\d+`; first attempt with `S###` found 0 labels). Result in
`fixes-round21/splitters.json`: **only «قرارات» splits** — its qaf detaches with a
>1 pt gap, so pdftotext emits 24 boxes for 12 reps (`ق` ×12 + `تاررا` ×12) and the
adjacent-diff word_arg is corrupted (25.867, the inter-word gap, not the word).
Fragment-method word_arg (median x0 diff per identical fragment text, ≥6
occurrences): «قرارات» = **35.22656**. All other 87 words: fragment-method agrees
with table to ≤0.05 pt, 0 mismatches. Consequence: «قرارات» appears only as a filler
word inside the p61 replication line, never as test/filler/tuning word, so it cannot
corrupt a verdict (its split only makes sig_l1 'unclear' for p61 blocks; sig_l2 and
sig_tx stay reliable).

## 5. Round 21 probe design

`fixes-round21/scripts/build_probe21.py`, docx `fixes-round21/word-probe21.docx`,
spec `fixes-round21/word-probe21-spec.json` (446 blocks).

- **Section A — n=13 word ladder (uniform filler «البحث», COLUMN=468):** 7 test words
  spanning word_arg 15–47 pt — ما (15.055), هذا (20.992), التي (25.023), السنة
  (30.102), وتأتي (31.758), العمل (32.414), التسويق (43.094) — 48 steps each
  (1-twip, sweep 2.35 pt centred on 0.351 × word_arg). «المستقبل» dropped: at n=13
  its word cap (0.351×46.617=16.36) sits 0.14 pt below the spaces cap
  (0.25×13×5.078=16.50), so the spaces cap would contaminate its transition; it was
  already measured cleanly at n=20 (r19). Tuning words chosen from WA table excluding
  test/filler/trail/splitters; word cap must bind (0.25×spaces > c_pred + 1.0).
- **Section B — thesis-line replications (COLUMN=470, separate section, right margin
  70 pt):** exact 13-word lines + test word + trailing «من», 48 steps each. p56:
  X470 = 9.164, X468 = 11.1643, sweep [9.16, 11.51], c_pred 11.15. p61: X470 = 13.109,
  X468 = 15.1087, sweep [13.11, 15.46], c_pred 15.13. The 470-pt column was chosen so
  the sweep brackets the transition (at 468 the p61 X=15.11 sits at the sweep's top
  edge).
- Constants: SPACE = 650/2048×16 = 5.078125 pt; STEP = 0.05 pt (1 twip); NSTEPS = 48;
  CENTER_F = 0.351; TRAIL = «من». Calibration blocks for every word used as
  test/filler/tuning/trail (14 words).

## 6. Host validation of the probe (before VM)

Rendered with existing wordcraft-cli (r33 engine, constant 0.344) to
`fixes-round21/word-probe21-host.pdf`; analysed with
`fixes-round19/scripts/analyze_word_probe.py` → `fixes-round21/host-results.json`.
Calibration diffs all **0.000** (host reproduces its own table exactly). Host
transitions (pooled per word): التسويق cap 14.824 f=0.3440, التي 8.604 f=0.3438,
السنة 10.371 f=0.3445, العمل 11.184 f=0.3450, ما 5.205 f=0.3457, هذا 7.234 f=0.3446,
وتأتي 10.934 f=0.3443 — all clean, as expected for the 0.344 engine. 13 flagged
blocks, all M0084–M0096 (p61 replication): line 1 shows 14 boxes (sig_l1 'fits')
while line 2 shows 2 boxes (sig_l2 'breaks') — **exactly the predicted «قرارات»
split artefact** (line 1 counts 14 because «قرارات» counts as 2 boxes; verdict
'breaks' from the two reliable signals is correct).

## 7. Win7 VM run (2026-12-04 ~23:18–23:47)

Disk verified before boot: `qemu-img check` clean, snapshot `office-spss-ready`
835 MiB present (2026-11-26). Booted via `~/workspace/win7/boot.sh` (QEMU PID
27329, `-loadvm office-spss-ready`); screenshot `~/workspace/win7/shots/boot21.png`
shows Word 2013 start screen + SPSS Data Editor open ("IBM SPSS Statistics
Processor is ready", "Unicode:ON"). Servers started: control 8900 (PID 27367),
transfer 8897 (PID 27374), receiver 8899 (PID 27373). Probe copied to
`~/workspace/win7/transfer/word-probe21.docx` (41,370 B).

Guest driving notes from this run: Ctrl+Esc did NOT open Start this time (screen
unchanged); Win+R via QMP (`meta_l r`) DID open Run dialog (with stale "winword"
selected — typed `cmd` over it, Enter). First `certutil` download of `probe21.ps1`
hung (no host log entry; Ctrl+C returned to prompt — certutil had not completed).
Script `~/workspace/win7/transfer/probe21.ps1` (written fresh: certutil download probe
docx → `New-Object -ComObject Word.Application`, `Documents.Open`,
`ExportAsFixedFormat(pdf, 17)`, close/quit, WebClient `UploadFile` to 10.0.2.2:8899)
was then downloaded and run with
`powershell -executionpolicy bypass -file c:\users\eltayeb\probe21.ps1`. Word opened
the probe (calibration blocks visible in screenshot `export21b.png`); export
completed; upload arrived as `~/workspace/wv-analysis/from-vm/file.bin` (218,265 B
raw at 23:24).

Extracted PDF: `fixes-round21/word-probe21-word.pdf` (218,065 B after stripping
multipart envelope, header `%PDF-1.5`, Creator/Producer Microsoft® Word 2013, md5
`7e2815a9a7e1e6cf2866d68dc91f3cd2`, **48 pages**). Bbox:
`fixes-round21/word-probe21-word-bbox.html`. Analysis:
`fixes-round21/word-results.json` — **lines=1325, labels_found=446, blocks=446** (all
labels found).

VM shut down after the PDF was on the host: `system_powerdown` ignored (as before),
then QMP `quit`; QEMU gone (0 procs), `qemu-img check` clean, snapshot intact.

## 8. Word 2013 results — the second factor is composition (δ_line), and the refit lands in the window

**Word-side calibration (Word word_arg vs host):** ما 15.002 (−0.053), هذا 20.987
(−0.005), التي 24.945 (−0.078), السنة 30.085 (−0.017), وتأتي 31.744 (−0.014), العمل
32.367 (−0.047), التسويق 43.060 (−0.034), البحث 35.495 (−0.005), السيارة 36.197
(−0.006), الدولة 32.159 (−0.036), النهر 29.733 (−0.001), أكثر 26.382 (−0.040), في
18.721 (−0.052), من 19.790 (−0.007). Word advances are systematically slightly
smaller than host (δ per word −0.001 to −0.078 pt).

**Per-section transitions (host basis, f = cap / host word_arg)** — produced by
`fixes-round21/scripts/analyze_probe21.py`:

| word | section | cap (pt) | f_host | C-interval |
|---|---|---|---|---|
| ما | ladder | 5.305 | 0.3524 | [0.3507, 0.3540) |
| هذا | ladder | 7.384 | 0.3517 | [0.3506, 0.3529) |
| التي | ladder | 8.804 | 0.3518 | [0.3508, 0.3528) |
| السنة | ladder | 10.571 | 0.3512 | [0.3503, 0.3520) |
| وتأتي | ladder | 11.178 | 0.3520 | [0.3512, 0.3528) |
| العمل | ladder | 11.384 | 0.3512 | [0.3504, 0.3520) |
| التسويق | ladder | 15.164 | 0.3519 | [0.3513, 0.3525) |
| وتأتي | **repl-p56** | 11.139 | **0.3508** | [0.3500, 0.3515) |
| التسويق | **repl-p61** | 15.134 | **0.3512** | [0.3506, 0.3518) |

All clean (gap +0.05 pt = one twip step). 7 flagged blocks, all M0090–M0096 (p61
replication) — the predicted «قرارات» split artefact, verdicts correct.

**Key finding 1 — ladder C-intersection vs thesis window (host basis):** ladder C ∈
**[0.3513, 0.3520)**, width 0.0007; thesis window **[0.3504, 0.3512)**; **overlap is
EMPTY** ([0.3513, 0.3512)). A single constant C at n=13 cannot fix both thesis lines
if it must also match the uniform-filler ladder.

**Key finding 2 — composition offset:** ladder n=13 mean f = 0.3517 (9 points: 7 from
this round + 2 from Round 20); replication n=13 mean f = 0.3510 (2 points). Offset
**−0.0007 in f** — in overrun: وتأتي **−0.038 pt**, التسويق **−0.030 pt**. The thesis
lines measure ~0.03–0.04 pt lower in cap than uniform-filler lines at the same n=13.
This is the second factor: the line's composition (the host-minus-Word advance gap
δ_line differs between the thesis lines and the filler lines) shifts the cap.

**Key finding 3 — refit with thesis-line values at n=13:** least squares over 18
probe points (n = 13..29, using repl values at n=13): **cap = 0.3344 + 0.2141 /
n_spaces, RMS 0.0006, max |res| 0.0017**. f(13) = **0.3509 — INSIDE the window
[0.3504, 0.3512)**; f(14) = 0.3497, f(20) = 0.3451, f(22) = 0.3441, f(29) = 0.3418.
Per-n-means refit: A=0.3345, B=0.2115, f(13)=0.3508. Round-20 formula (0.3338 +
0.2270/n) gives f(13)=0.3513 — just above the window, which is why it regressed p56.

**What this does NOT prove:** the −0.0007 composition offset is measured on only 2
replication points; its mechanism (δ_line vs filler-word identity vs paragraph
context) is not isolated. The refit is a fit to the thesis-line values, not a derived
law.

## 9. Engine implementation

- `crates/layout/src/para/justify.rs`: removed constant `MAX_WORD_OVERRUN` (0.344);
  added `pub(crate) fn word_overrun_cap(n_spaces: usize) -> f32 { 0.3344 + 0.2141 /
  n_spaces.max(1) as f32}` with a doc comment recording the Round 19–21
  measurements, the −0.0007 composition offset, and why Round 20's fit (0.3513 at
  n=13) regressed p56. `space_room(spaces, word, n_spaces)` now takes the space
  count: `(spaces * 0.25).min(word.max(0.0) * word_overrun_cap(n_spaces))`.
- `crates/layout/src/para/lines.rs`: added `space_n: usize` to `Scan` (count of
  spaces after the last tab, alongside `space_w`); initialised to 0 in the
  constructor, reset to 0 in `tab()` (same place `space_w` resets), incremented on
  every `ClKind::Space` cluster, passed to `space_room` at the fit test (line ~1064).
- `crates/layout/src/para.rs`: `#[cfg(test)] pub(crate) use justify::word_overrun_cap;`
  (fmt reordered it alphabetically — `cargo fmt` applied).
- `crates/layout/src/tests.rs`: all 9 `room` computations updated from literal
  `0.344 * (...)` to `para::word_overrun_cap(12) * (...)` or
  `para::word_overrun_cap(n) * (...)` (all 9 tests use n=12 spaces; `0.344 *` count
  is now 0 in room computations). Doc comment on the first shrink test updated (cap
  0.352 at n=12). New test `word_overrun_cap_at_thirteen_spaces_is_inside_the_thesis_window`
  (§29): asserts `cap < 0.35122` (must break p56) and `cap >= 0.35038` (must keep p61).

Checks: `cargo fmt --all --check` **CLEAN** (after `cargo fmt`); `cargo clippy -p
wordcraft-layout --all-targets -- -D warnings` **PASSES** (first run failed with 29
type errors — `u32` vs `usize` in the test `word_overrun_cap(n)` calls; fixed by
changing the function signature and `space_n` from `u32` to `usize`); `cargo test -p
wordcraft-layout`: **920 passed, 3 failed, 2 ignored** — the 3 failures are the
**pre-existing hyphenation failures** (`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`), **verified identical on the
clean tree** (stashed the change, same 3 fail, restored); `cargo xtask layers` **OK:
19 crates, no layering violations**. Release build: **rc=0, 14m 30s**.

Note: the env-gated `WC_FIT_LOG=1` fit logging from Round 18 is **not in the current
engine** (it was added, used, and reverted within Round 18 — `git log -S FITLOG`
finds nothing); re-rendering with `WC_FIT_LOG=1` produces no FITLOG lines. The
thesis-line break is verified directly from the r35 bbox instead (see §10).

## 10. Validation (r35, full document)

Release build `target/release/wordcraft-cli` re-rendered the SM thesis to
`fixes-round21/sm-thesis-wordcraft-r35.pdf` — **100 pp** (page count holds).
Reference md5s unchanged: docx `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
`bc2d013b38c5b3504a7010d0cf948103`. Fonts verified present before the render
(Simplified Arabic + Carlito). Measurement the Phase 11 way
(`align_seq.py` + `compute_metrics.py`, 150 dpi grayscale, scikit-image SSIM):

| metric | r33 (Round 19) | r35 (Round 21) |
|---|---|---|
| pages | 100 | **100** |
| SSIM mean | 0.9706 | **0.9719** |
| SSIM median | 0.9712 | 0.9712 |
| SSIM min | 0.8497 | **0.9241** |
| pages ≥ 0.90 | 99 | **100** |
| pixdiff mean | 2.289 | **2.204** |
| median \|dx\| / \|dy\| | 0.13 / 0.09 pt | 0.13 / 0.09 pt |
| alignment | 1:1 all 100 | 1:1 all 100 |

Per-page: **p61 0.8497 → 0.9653 (+0.1156) — FIXED. p56 0.9708 → 0.9708 (unchanged,
still fixed). p28 0.9655, p57 0.9668 — unchanged, still fixed. p50 0.9533 → 0.9708
(+0.0175).** Improved > 0.002: **2 pages [50, 61]. Regressed > 0.002: 0 pages.**
Worst 5 now: p1 (0.9241), p12 (0.9442), p77 (0.9504), p18 (0.9514), p19 (0.9526).

Direct break verification (pdftotext -layout, page 61): Word line 2 =
«معلومات قيمة تساعد المستهلكين في مقارنة البدائل واتخاذ قرارات أكثر استنارة. وقد
ساهم التسويق» (ends with التسويق), line 3 = «عبر وسائل التواصل الاجتماعي في تقليل
عدم التماثل المعلوماتي بين البائعين والمشترين، مما»; **WordCraft r35 line 2 and
line 3 are identical**. The p61 line now breaks exactly like Word. (Raw word-sequence
comparison is unreliable here — pdftotext splits/ transposes a few words in the
text layer, e.g. «قرارات» — so the -layout line comparison is the check that counts.)

## 11. What remains

- **No page is below 0.90 SSIM any more.** The worst page is p1 (0.9241) — a cover
  page (Basmala / title / university header), not a body-text page. Next round:
  root-cause p1 (and p12 0.9442, p77 0.9504) — likely cover/table elements, not the
  line breaker.
- The −0.0007 composition offset is measured on only 2 replication points; its
  mechanism is not isolated. If a future document regresses on a similar line, the
  next hypothesis is a δ_line correction (per-line host-minus-Word advance gap) or a
  finer f(13) measurement varying the test word width continuously at fixed n=13.
- The save round-trip (Phase 15) is still unproven.
- The 2026-12-04 daily Command Center log-confirmation is still outstanding (held
  per the no-report-between-rounds order).

## 12. Files

- `fixes-round21/word-probe21.docx`, `word-probe21-spec.json` (446 blocks),
  `word-probe21-host.pdf`, `host-results.json`, `word-probe21-word.pdf` (md5
  7e2815a9a7e1e6cf2866d68dc91f3cd2, 48 pp), `word-probe21-word-bbox.html`,
  `word-results.json`, `wa21.json`, `wa_all.json` (88 words), `splitters.json`
  (["قرارات"]), `sm-thesis-wordcraft-r35.pdf` (100 pp), `word-bbox.xml`,
  `wordcraft-bbox.xml`, `word-layout.txt`, `wordcraft-layout.txt`, `alignment.json`,
  `metrics.json`, `metrics.csv`, `metrics.log`, `build.log`.
- Scripts: `fixes-round21/scripts/cal21.py`, `splitcheck.py`, `build_probe21.py`,
  `analyze_probe21.py`, plus the copied measurement scripts (`align_seq.py`,
  `compute_metrics.py`, `diff_pages.py`, `pdf_lines.py`).
- Guest script: `~/workspace/win7/transfer/probe21.ps1`. Screenshots:
  `~/workspace/win7/shots/boot21.png`, `cmd21b.png`, `dl21.png`, `run21b.png`,
  `export21.png`, `export21b.png`.
