# Round 50 — Cell-feature dump, Tm re-classification, the δ(y) drift, LTR '2.x.1' + option attribution, probe34c/n/d readouts — NO ENGINE CHANGE (measurement-only)

**Engine stays r62 (commit d3e5833 + this report). No engine change, no rebuild of the shipped binary, no SSIM re-measurement: the dump-build render `sm-r50-dump.pdf` is byte-identical to `sm-r48.pdf` (md5 `8a88b64936fab55df1294d2c7207666b`, 100 pp). SSIM unchanged: mean 0.9822 @150 dpi, 0.9829 @300 dpi, min 0.9632 (p91).**

## 0. Headline: the Round 49 probe-rule claim is VOID, and the problem is reframed

Round 49 reported that the vAlign cell rule "fits all 66 probe cells with 0 errors" and that both its branches are refuted on the thesis. **Both halves of that sentence were measured with the wrong instrument.** The cell classification in Rounds 49–50 (scripts `r50k_cellmatch2.py` / `r50l_final.py`, and the Round 49 probe33b readout's cell side) matched Word's first lines by **ink-top positions** (`pdftotext -bbox` yMin). Ink tops do not track the baseline for Arabic text: re-classifying every cell from **raw Word Tm baselines** (ground truth, script `r50o_rawtm.py`) disagrees with the bbox classification on **222/359 matched cells (61.8%)**.

Under raw Tm the picture is completely different, and it reframes the whole cell problem:

- **Thesis cells NEVER drop and NEVER ceil** (0 DROP, 0 CEIL in 304 cells). Word's first baseline is either exactly WC's grid-snapped baseline (151 cells) or **0.03–0.08 pt below it** (153 cells) — a sub-grid offset, never a grid step.
- **Probe center cells DO ceil** (13 cells, +0.12/+0.15) and probe top cells almost never drop (2 cells: the known C5 miss + the 0.044-boundary cell).
- The residual is not a grid decision at all. It is a **row-uniform sub-grid drift δ(y)** that grows with absolute y down the page (0.00 → +0.03 → +0.05 → +0.08), superposed on the occasional real grid step. Body lines do **not** drift (all pp86–91 body decision lines have resid +0.0000) — it is a table/cell phenomenon.

No separator ships this round, because there is no grid decision left to separate on the thesis. What ships is the corrected measurement, the drift, and the readout tooling for the three pending Word runs.

## 1. Step 1 — Cell-feature dump (the separator hunt)

### 1.1 Temporary ANCHOR-CELL dump (reverted before commit)

Re-added the Round 46 anchor dump, cells only, in `crates/layout/src/table_flow.rs` `place` closure: env-gated `WORDCRAFT_ANCHOR_DUMP`, 6-decimal, stderr. Same gate as the cell snap. Fields: page, table, rowseq, row_top, row_h, v, shift, pitch, x, left, right, path, lines, l0, l1, asc, desc, valign (engine `CellAlign.valign`, `-` when align=None), align_dy, align_h, cell_top, cell_end. Owned values collected before the `&mut it` borrow.

Two things found while doing it:

- **Page-number bug (found and fixed during the round):** the first version used `page_no = pb.number` — the PRINTED page number, which restarts per section in the thesis (dump pages ran 6–79, tables on physical pp86–91 missing). Fixed to `page_no = pb.pages.len()` (physical page, same index `flow.rs` `emit` records). Incremental rebuild + re-render: exit 0, render byte-identical to r62, dump pages now 7–93, 976 lines.
- **Validation:** `sm-r50-dump.pdf` md5 `8a88b64936fab55df1294d2c7207666b` = `sm-r48.pdf`, 100 pp. Probe renders with the dump build: probe34-wc-r50.pdf (34 pp, 48 cell lines), probe33-wc-r50.pdf (4 pp, 32 lines), probe30b-wc-r50.pdf (14 pp, 16 lines), probe30-wc-r50.pdf (28 pp, 4 cell lines). Fresh bboxes via `pdftotext -bbox` in `~/workspace/r50-scratch/`.

The dump was reverted with `git checkout -- crates/layout/src/table_flow.rs` before commit; `git diff` shows no dump references remain and the committed tree is exactly r62 + report. (The dump binary still exists in `target/release/` as scratch; it is not the shipped binary and is not committed.)

### 1.2 The cell-feature table

Scripts: `fixes-round50/scripts/r50g_cells.py` (dump parse + docx tables), `r50k_cellmatch2.py` (bbox matcher — VOID, see §1.3), `r50l_final.py` (final join — bbox side VOID, dump/docx side valid), `r50m_battery.py`, `r50n_tree.py` (confusion battery — VOID, bbox labels), `r50o_rawtm.py` (Tm re-classification — AUTHORITATIVE). Data: `fixes-round50/cells-tm.csv` (370 rows: 304 thesis + 66 probes, one row per cell with all features + both classifications).

Coverage: thesis pp86–91, Tables 7–12 (block idx 231/234/237/240/243/250/255), **304 cells**; probes **66 cells** (probe34-B non-number 30 + probe33 header-col0 + items 16 + probe30b 16 + probe30 §B 4). Features per cell: vmod, pitch, pitch_mod, asc_mod, desc_mod, declared vAlign, cell-para line count, centering dy (`align_dy`, engine), row height, row top, content height, #paras, sb/sa/jc, first-char class, first text, col, rowseq, table, page.

Constants that rule out whole feature families: **all 320 center cells have pitch exactly 20.970, asc_mod 0.017, desc_mod 0.098** — pitch/asc/desc cannot separate anything. Thesis cell paras are uniform: sb=1.0, sa=1.0, jc=center for all 304 — spacing/jc do not separate thesis cells internally. All thesis cells are declared vAlign=center; probes are 39 top / 27 center.

### 1.3 The bbox matcher is VOID (read this before trusting any earlier number in this section)

`r50k_cellmatch2.py` matched by POSITION + Tm snap: WC first-line words near the target y → nearest Word word by position (|Δy|≤6, |Δx|≤5, any text) → dy = median(WC_yMin − Word_yMin) → snap to nearest Word Tm baseline (tol 0.15). It matched 296/304 thesis cells and 63/66 probe cells, and on those labels reported: probe-rule errors 171 thesis / 2 probes; engine-rule errors 30 thesis / 14 probes; "Word drops thesis center cells at low vmod, floors them at high vmod".

**All of that is void.** `r50o_rawtm.py` re-classifies from raw (ungrouped, 0.05-deduped) Word Tm baselines — nearest raw Tm to `wc_first` within 0.15 pt; FLOOR if |diff|≤0.02, DROP if diff ∈ [−0.15,−0.09], CEIL if diff ∈ [+0.09,+0.15], else OTHER (raw diff recorded). Result: **bbox vs Tm agree on 137 cells, disagree on 222**. The bbox dy has a systematic bias for Arabic/digit text (Word's glyph ink tops sit higher relative to the baseline than WC's for the same text, so the matcher invented upward shifts of ~0.05–0.12 pt — i.e. invented DROPs). Consequences:

- The Round 49 claim "vAlign rule fits 66 probe cells, 0 errors" is **withdrawn** — under Tm the probe rule errs on 32/66 probe cells (see §1.4).
- The Round 49 "center-never-drops refuted / center-ceils refuted on the thesis" (r49t's 47 moved lines) stands only for the Tm-exact body lines it was based on; the cell-side reading ("Word drops thesis center cells at low vmod") is **withdrawn** — under Tm, Word drops ZERO thesis cells.
- The confusion battery (`r50m`, `r50n`) and the line-count / align_dy candidate verdicts argued on bbox labels are **void as stated**. (Under Tm there is no DROP/CEIL on thesis cells to separate at all, so those candidates are moot rather than refuted — see §1.5.)
- One bbox-era correction survives intact: the probe-rule prediction in `r50k` originally omitted the pitch gate on both branches (3 false probe30b flags); fixed to the r49 §5a form (top: DROP iff pitch_mod > 0.06 AND vmod < 0.044; center: CEIL iff pitch_mod > 0.06 AND vmod > 0.087). After the fix the bbox probe errors on probes were 2 (C5 + the 0.044-boundary cell) — which is how the void 0-error claim arose. The Tm check also re-verified the probe34-B cross-check: 30/30 agreement with `probe34-readout.json` once OTHER is mapped to CEIL (the old readout had no CEIL label).
- `dy_calc` (=(v−asc)−row_top−cell_top) is identically **−0.5 for every cell** — a broken derived quantity (first-line top == row_top exactly, so it collapses to −cell_top). Dropped from the analysis; the real centering offset is the engine's `align_dy`.

### 1.4 Tm ground truth (authoritative)

| set | n | FLOOR | DROP | CEIL | OTHER | probe-rule errors | engine-rule errors |
|-----|---|-------|------|------|-------|-------------------|--------------------|
| thesis (Tm) | 304 | 151 | 0 | 0 | 153 | 198 | 200 |
| probes (Tm) | 66 | 46 | 2 | 13 | 5 | 32 | 39 |

(WC Tm sanity: `wc_first` coincides with a WC raw Tm line to 0.000 for 346/370 cells; the 24 exceptions are the 8 empty-first-para thesis cells, wc_tm_diff −0.24/−0.36 because no text sits on their first line, and 16 probe30b cells in the first run whose pair mapping pointed at the wrong Word PDF — fixed and re-run; max after fix 0.360, the empty cells only.)

Error breakdown under Tm:

- **Probes, probe rule (32):** (DROP→FLOOR) 19 — top header cells at vmod < 0.044 where BOTH rules predict DROP but Word FLOORs (tm_diff 0.00). The Round 49 "header DROP iff vmod < T_h" claim was a bbox artifact. (FLOOR→CEIL) 6 — center items at low vmod 0.017/0.027 where the probe rule says FLOOR but Word CEILs (+0.12). (FLOOR→OTHER) 5 — the +0.03 row-4 cells (§1.5). (FLOOR→DROP) 2 — C5 + p9, see below.
- **Probes, engine rule (39):** (DROP→FLOOR) 19 (same top cells), (FLOOR→CEIL) 7, (DROP→CEIL) 6, (FLOOR→OTHER) 5, (FLOOR→DROP) 2.
- **Thesis, both rules (~200):** dominated by OTHER cells (153) which neither rule predicts — the grid-decision framing is wrong for the thesis. The remaining thesis errors are (DROP→FLOOR) 47 for the engine rule (cells with vmod < 0.044 where the engine's cell rule predicts DROP but Word FLOORs, tm_diff 0.00) and (CEIL→FLOOR) 45 + (CEIL→OTHER) 39 for the probe rule (high-vmod center cells Word FLOORs).

The 2 probe DROPs under Tm are exactly the known misses, unchanged since Rounds 30/33: **p30b p5 = C5** (Bold14 1.0×, vmod 0.076, tm_diff −0.12) and **p30b p9** (vmod 0.044, tm_diff −0.12 — on the threshold boundary; the true boundary is in (0.04, 0.047], so 0.044 is inside the uncertainty interval, not a clean error). Both rules predict FLOOR for both. The engine's top-cell DROP rule stands with exactly these 2 known misses on 66 probe cells.

The 13 probe CEILs (all center items, n_lines 3 except one n=2): 12× probe34 rows 2–4 + 1× probe33 r4. vmod 0.017 (3 cells, tm_diff +0.12), 0.027 (3, +0.12), 0.097 (3, +0.12), 0.107 (1, +0.12), 0.117 (3, +0.12); the four row-4 cells read +0.15 = +0.12 grid step + 0.03 drift (§1.5). Center cells CEIL at vmod 0.017/0.027 AND 0.097/0.107/0.117, FLOOR at 0.037/0.047/0.067 — a **U-shape** (|vmod − 0.06| > 0.03 fits all 13 CEILs and all probe FLOORs). It has no mechanism and does NOT transfer to the thesis (thesis cells at vmod 0.014–0.017 FLOOR with tm_diff 0.00), so it does not ship. It is recorded as a fit, not a law.

### 1.5 The δ(y) drift — the round's main finding

Define tm_diff = (nearest raw Word Tm) − wc_first for each cell first line. It is **row-uniform** (all cells in a row share it to 0.001) and grows with absolute y:

| row_top (pt) | tm_diff (mod 0.12) | where |
|---|---|---|
| 72–230 | 0.00 | probe rows 1–3, thesis tables 243/250 (all rows), Likert rows 1–3 |
| ~247–426 | +0.03 | probe row 4 (p33/p34), Likert rows 4–6 |
| ~502–573 | +0.05 | table 255 rows 1–4 |
| ~596–693 | +0.08 | table 255 rows 5–9 |

Raw per-row values (thesis): Likert tables 231/234/237/240 rows 1–3 +0.000, rows 4–5 +0.030, row 6 +0.030 (tbl231) / +0.050 (tbl234/237/240); tables 243/250 all rows +0.000; table 255 rows: +0.050, −0.070, +0.050, +0.050, −0.040, +0.080, −0.040, +0.080, +0.076 — all ≡ +0.05/+0.08 mod 0.12 (the negative raw values are the same offset wrapped past the grid line below). The drift **superposes** with real grid steps: probe row-4 CEILs read +0.15 = +0.12 + 0.03.

Three structural facts:

- **Word's vertical positions are not confined to WC's grid.** WC's raw Tm lines are ALL on phase 0.02 mod 0.12 (p86: 33/35; p91: 28/31; probe pages: 17/17). Word's occupy phases {0.02, 0.05, 0.07, 0.10} mod 0.12 (p86: 13/16/7/1; p91: 7/7/9/9; probe pages: 12 at 0.02, 6 at 0.05). The 0.12-pt grid with phase 0.02 (Rounds 29–33) holds for body first lines but not for cell first lines.
- **Body lines do not drift.** All 52 body decision lines on pp86–91 in `lines45.json` have resid +0.0000 (Word == WC exactly, phi 0.02/0.05/0.07/0.10 per chunk). δ(y) is a table/cell phenomenon, not a global vertical scale error.
- **δ ≤ 0.08 pt** (≈1.7 px at 150 dpi) — below the visibility of the 0.002 SSIM ship threshold per page, which is why r62's SSIM is unaffected and why the bbox matcher (which measures ink, not baselines) could mistake it for grid steps.

Mechanism: **UNRESOLVED.** Candidates tested and set aside: row-height twip rounding (predicts a sawtooth/cumulative pattern that does not match the step pattern 0.00 → +0.03 → +0.05 → +0.08); line-pitch unit difference (untested — would predict drift on body lines too, which is absent); per-row centering-dy difference (untested — δ is row-uniform and independent of `align_dy`, which varies within a row). The steps sit at row_top ≈ 230–247 and ≈ 573–596; no clean threshold in row index, row height, max line count, or cumulative table height fits all tables. Next round: test the three hypotheses against the row-level offsets, and check whether δ appears in the thesis's other tables (Tables 3–6, front-matter tables) and in doc2/POM tables.

### 1.6 Separator verdict: NONE ships

- Round 49 candidates (a) line count and (b) centering dy were argued on bbox labels and are **moot under Tm**: there is no DROP/CEIL on thesis cells to separate. (For the record, the bbox battery's cleanest-looking pattern — thesis 2–3-line cells follow the engine rule 105/105 while probe 2–3-line cells follow the probe rule — is void with the labels.)
- Table-level structure is the live candidate for the **probe-only CEIL** (not for a thesis separator): thesis tables are `tblLayout=fixed` + `cantSplit` on every row + `tblHeader` on row 0 + `keepNext` on cell paras (all but the last row); probe tables are layout auto, no cantSplit, no tblHeader, keepNext=False everywhere. A separator built on these would be table-level, not cell-level, and it cannot be 0-error on the thesis as long as OTHER (δ) cells exist — it is a **proposal for a 2×2 probe** (fixed/cantSplit/header/keepNext × plain probe geometry), not a shipped rule.
- `dy_calc` is identically −0.5 (broken, §1.3) and is dropped. `first_cls` paren cells (12, all table 255) followed the probe rule under bbox labels — void with the labels; under Tm they are OTHER (+0.05/+0.076).
- **This round is measurement-only for step 1.** No engine fix: any grid rule fitted to the bbox labels would have been wrong, and no grid rule fits the Tm data (thesis: 0 grid steps to predict).

## 2. Step 2 — LTR '2.x.1' rows + option attribution (probe34d readout prep)

Scripts: `fixes-round50/scripts/r50a_ltr_docx.py`, `r50b_ltr2.py`, `r50c_runs.py`, `r50d_dec.py`, `r50e_keepnext.py`, `r50f_sa.py`. Data: POM features `~/workspace/r47-scratch/pom/pom2_features.json` (313 first lines); POM docx `~/workspace/win7/transfer/pom-v5.docx` (1037 paras).

### 2.1 The 7 '2.x.1' rows — still unresolved, sa=160 refuted as mechanism

The rows (bold, sa=8.0, Word_asc 1883–1884, dy0 +0.136…+0.247, median +0.195, dec −1 (6/7) and −2 (1/7)): '2.1.1 Distinguishing Pain…', '2.4.1 Assessment…', '2.4.2 Pharmacological…', '2.5.1 Knowledge…', '2.6.1 Comparison…', '2.8.1 Implications…', '2.8.2 Literature Gap…'. Docx: style None, no numPr, no ind, no jc, spacing after=160 twips ONLY, keepNext=True, single run `{b: True, color 000000}`, NO rFonts, NO sz — run structure **identical** to '2.x' headings ('2.1 Concept of Pain…', '2.4 Assessment…', '1.1 Background:'). keepNext/keepLines/sb/style identical between 2.x and 2.x.1 (Ch1/Ch2 keepNext=True; Ch3 keepNext=False). Next para after each 2.x.1 also has sa=160.

**sa=160 REFUTED as mechanism** (r50f): 24 non-bold sa=8.0 rows (the body paras following each 2.x.1, same sa=160) have dy0 median +0.322, range +0.243…+0.403 — the REGULAR cluster, not intermediate. sa=8 is only a marker. Bold rows by (text class, sa): ('x.y.z', 8.0) n=7 dy0 median +0.195; ('x.y', 0.0) n=20 median +0.048; ('x.y', 10.0) n=4 median +0.047; ('other', 0.0) n=26 median +0.037; ('other', 3.0/4.0/12.0/14.0) medians +0.082/+0.056/+0.037/+0.036. Only remaining markers for 2.x.1: three-level number in text, Chapter 2, sa=160 block. No mechanism found; dy0 spread 0.136–0.247.

New framing (hypothesis, not proven): 1883 = regular 1867 + 16 units ≈ **+1 grid step** (16/2048×14 = 0.109 pt ≈ 0.12); options 1852 = regular − 15 units ≈ **−1 grid step** (0.103 pt). Both anomalies are ±1 grid step from the gap/2 prediction — suggests a first-line grid-step gate (DROP/CEIL-like) rather than a different font ascent. The FULL RULE's misses: 53/54 off by exactly 0.12 — consistent with a ±1-step phenomenon. (dec = grid-step offset of Word_first from WC natural v_ex; regular body dec −2 mostly, bold-other dec 0 mostly, options dec −3 (56/64) / −2 (5) / −4 (3), 2.x.1 dec −1/−2.)

### 2.2 Option attribution — Arial fallback DOUBLY REFUTED (font cmap facts)

Script: `fixes-round50/scripts/r50p_cmap.py` (output `r50p_cmap.out`), fontTools on the actual files in `~/workspace/fonts/`:

| font (all 4 faces) | U+25CB ○ | U+2610 ☐ | U+25CF ● | U+2713 ✓ | hhea asc/desc/gap, upm |
|---|---|---|---|---|---|
| Times New Roman | True | False | True | False | 1825 / −443 / 87, 2048 |
| Arial | True | False | True | False | 1854 / −434 / 67, 2048 |

(An early one-liner had a bug, `hex(0x25CB) in cmap` always False; the corrected check `0x25CB in cmap` is authoritative.)

**Verdict: the Arial-fallback attribution is doubly refuted.** (1) ○ needs no fallback — TNR contains U+25CB. (2) ☐'s fallback cannot be Arial — Arial lacks U+2610 — yet ☐ rows cluster identically with ○ rows at 1852. The 1852 cluster is real; the font attribution is not. Option rows: 64, sa=2.0, non-bold, ind left=454, keepNext, section 13; first chars 60× U+25CB, 4× U+2610; first-run rFonts NONE on option paras; effective font = Normal style TNR (ascii/hAnsi TNR, no cs; docDefaults cs theme minorBidi; theme major Calibri / minor Cambria — headings' pitch/ascent are TNR-based, theme refuted as heading font). probe34d decides glyph vs indent/spacing when its Word run lands.

Host font scan for asc ratios ~0.9194 (1883/2048) and ~0.9043 (1852/2048): only Arial/Liberation Sans at 0.9053 near the option ratio; nothing common near 0.9194 except irrelevant msbm10 (1884/2048).

### 2.3 What remains for step 2

Nothing host-side except this write-up; probe34d's Word run is for the separate coordinator. Optional next-step proposal (not designed this round): a probe34e for the 2.x.1 side — no probe isolates it yet.

## 3. Step 3 — probe34c/n/d readout prep (done, smoke-tested)

Committed: `fixes-round50/scripts/probe34c_readout.py`, `probe34n_readout.py`, `probe34d_readout.py`, plus `fixes-round50/probe34-wc-predictions.json` (WC predictions per row/variant — the Word verdict is a diff, not a re-analysis). All three smoke-tested with WC renders as stand-in Word PDFs (all dys 0.000, null verdicts as expected). Stand-in readout JSONs written during smoke tests were deleted afterwards.

- **probe34c** (drift vs flat): input Word PDF (default `~/workspace/r50-scratch/probe34c-word.pdf`, or argv[1]). Per page (8: anchor + 7 probe lines) reports dy = Word − WC_pred per line, pitches, least-squares slope (pt/line), last-line elevation (dy[6]−dy[0]), mean pitch; verdict per class DRIFT (slope ≈ +0.069/line, last line +0.42) / FLAT (|slope|<0.02) / MIXED; also anchor dy (Word anchor − 84.86, must be ~0). WC predictions: anchor 84.86; bold pitches mean 26.58, regular 26.52. Geometry: 8 pages, 2 classes (bold/regular) × 4 anchor values (temhid space_after 0/2/4/6 twips); each probe para EXACTLY 7 lines forced with `<w:br/>`; bold runs set BOTH w:b and w:bCs; line=240 (1.0×), size 16. Caveat: doc2's drift paras may also be in a LIST context; probe tests spacing × bold only.
- **probe34n** (number-cell pitch): input Word PDF (default `~/workspace/r50-scratch/probe34n-word.pdf`). Line map (verified vs probe34n-wc.pdf raw Tm): both pages anchor, header(merged), then per row N1, LABEL, N2. P1 center: LABEL at midpoint (N1+N2)/2. P2 top: LABEL 2.52 BELOW N1 (SA asc 12.977 vs Calibri 10.474), EXCEPT row 5 (2.0, 2.7) where number para before=2.0 pushes N1 down so N1=257.54, LABEL=258.02, only 0.48 apart — merge in 0.5-pt clustered Tm (pitch then reads 15.10). ALWAYS uses raw (ungrouped) Tm with 0.2-pt dedupe (20 lines/page expected); sequential y-order matching (Word's taller rows shift later rows down cumulatively). Verdict per row: pitch vs candidate A (18.00 ±0.12, constant) vs B (15.442+b+a ±0.12); overall verdict requires majority ≥7/12, else UNDECIDED (fixed after smoke test showed a 2-vote plurality declaring B on WC stand-in data). Rows (before,after) pt: (0,0), (1.0,1.35), (1.0,0), (0,1.35), (2.0,2.7), (0.5,0.5). Also reports N1 dy vs WC (P1 center rows ~−2.76, P2 top ~0.00). Geometry: one table/page, header + 6 data rows, 2 cols; col-1 cell is 2-line Calibri 11 number para ('12' + break + '%40.0') with row's (before, after); P1 vAlign=center, P2 vAlign=top. Candidates: A (Calibri asc 10.474 + SA desc 5.258) × 1.15 = 18.09 → constant 18.00; B 15.442+b+a → tracks (17.79 at (1.0,1.35), 20.14 at (2.0,2.7)). WC r62 predicts 15.48 constant both vAligns (r63 render also recorded: P1 center LABEL cells ceil +0.12 at 132.74→132.86, 198.38→198.50, 230.90→231.02, 265.34→265.46, 299.54→299.66; number lines and all of P2 unchanged).
- **probe34d** (LTR option separator): input Word PDF (default `~/workspace/r50-scratch/probe34d-word.pdf`). Variants d1 circle-only, d2 indent+sa-only, d3 plain control, d4 full option geometry. Decisive fact: probe paras are LTR (bidi=False in builder), so WC applies NO grid shift — WC rendered first baseline 100.51 IS natural v_ex, dy0 = 100.51 − Word_first. POM reference: regular dy0 ~+0.30 (Word_asc 1867), option ~+0.41 (1852) — option first line ~0.11 pt HIGHER (one grid step). Verdict relative to d3: d1−d3 ≈ −0.11 & d2 ≈ 0 → GLYPH; d2 ≈ −0.11 & d1 ≈ 0 → INDENT/SPACING; both ≈ −0.11 → BOTH/confounded; both ≈ 0 & d4 ≈ −0.11 → NEITHER alone (needs full geometry); d4 ≈ 0 → NO REPRODUCTION. Also reports anchor dy (Word anchor − 82.34) and pitch mean vs WC 18.51. WC Tm: p1/p3 5 lines (anchor + 4 probe), p2/p4 6 lines (anchor + 5, indented wraps to 5), p5 empty (trailing blank from final page break) — readout handles it. Geometry: TNR 14pt 1.15× LTR body paras, page-top, one variant/page; d1 '○'-first (U+25CB), no indent, sa=0; d2 indented (ind left=454), sa=2.0pt (40 twips), NO circle; d3 plain control; d4 full POM-option geometry (circle + indent + sa=2.0). WC prediction (r62=r63): identical first baseline 100.51 all variants, pitch 18.51.

Probe sources (host-side, NOT run in Word): `~/workspace/r49-scratch/probe34c.docx` (md5 5454f27a…), `probe34n.docx` (md5 8586a09b…), `probe34d.docx` (md5 d3d1c662…); builder `fixes-round49/scripts/r49q_probes.py`.

## 4. (both/either) stays banked

Not re-tested this round. Step 1's separator hunt does not touch body chunks, so the ceiling analysis is unchanged.

## 5. What did NOT change (ship-rule accounting)

- No engine change: no fix implemented, no rebuild of the shipped binary, no §29 test added (nothing to test — the finding is that the grid-decision framing is wrong for cells).
- SSIM: unchanged by construction (render byte-identical to r62). Mean 0.9822 @150 / 0.9829 @300, median 0.9804, min 0.9632 (p91), 100 pp, alignment 1:1 on all 100 pages, ALL 100 pages ≥0.90 (100 ≥0.95, 99 ≥0.97). Regressions: 0. Improvements: 0. No re-measurement was run (nothing changed to measure).
- Reference files verified unchanged at round end: docx md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF md5 `bc2d013b38c5b3504a7010d0cf948103`. Fonts verified present (SA 2 faces, Carlito 4, TNR 4; scikit-image 0.26.0 present). VM confirmed DOWN at every build check (`pgrep -x qemu-system-x86` exit 1).

## 6. Root causes per worst page (updated with Tm evidence)

- **p91 (0.9632):** Table 255 — δ +0.05/+0.08 on ALL rows (Word sits 0.05–0.08 below WC's grid line; no grid-step error — r62's grid decisions are all correct here under Tm) + the paren-cell font residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; digits match exactly — NO layout fix exists) + 8 empty-first-para correlation cells whose first lines carry no text. The old "item-cell first lines / number-cell pitch (Word 18.00 vs WC 15.44, first baseline 2.76 low)" reading was partly bbox-based; the Tm reading is: first baselines are at WC's grid line + δ, and the 2.76 offset is a separate number-cell centering effect (align_dy=2.76 on the empty cells) that probe34n will decide.
- **p87 (0.9735) / p88 (0.9740) / p89 (0.9756):** Likert Tables 8–11 (blocks 234/237/240) — δ +0.03 on rows 4–6, 0.00 on rows 1–3. Sub-grid (0.03 pt ≈ 0.6 px @150 dpi), spread over 27 cells/page; the old "center-cell placement at vmod ~0.09–0.12 (Word floors where the probe rule ceils)" reading is void — Word floors everywhere here, 0.03 low.
- **p12 (0.9723):** solved-phase floor for blk38/39 (banked G5 ceiling) — unchanged from Round 49.
- **p78 (0.9848):** blk191 inseparable R1 false positive — unchanged.
- **p95 (0.9809):** blk272 lost true DROP — unchanged.

## 7. What remains / next step

1. **δ(y) mechanism (Round 51, first):** test the three hypotheses against the row-level offsets in `cells-tm.csv` — (i) row-height twip rounding, (ii) line-pitch unit difference, (iii) per-row centering-dy difference — and check whether δ appears in the thesis's other tables (Tables 3–6, front-matter index tables) and in doc2/POM tables. If δ is a row-height rounding effect, it should be predictable from the row heights alone.
2. **CEIL separator probe (2×2 table-structure probe):** thesis tables are fixed-layout + cantSplit + tblHeader + keepNext; probe tables are none of those. Build probe tables that vary exactly one of those four features at a time against plain probe geometry, WC-render host-side, Word run by the separate coordinator. This decides whether the probe-only CEIL is a table-structure effect.
3. **probe34c/n/d Word runs** (separate coordinator + user's fresh plain-words confirmation) + the three committed readouts.
4. **probe34e proposal** for the 2.x.1 side (no probe isolates it yet).
5. The 2026-12-04 daily Command Center log-confirmation is STILL OUTSTANDING — held per the no-report-between-rounds order; send it when 100% is reached or he asks.

## Appendix — files

- Report: `fixes-round50.md` (this file). Data: `fixes-round50/cells-tm.csv` (370 rows). WC predictions: `fixes-round50/probe34-wc-predictions.json`.
- Scripts (`fixes-round50/scripts/`): `r50a_ltr_docx.py`, `r50b_ltr2.py`, `r50c_runs.py`, `r50d_dec.py`, `r50e_keepnext.py`, `r50f_sa.py` (LTR '2.x.1'/options); `r50p_cmap.py` + `r50p_cmap.out` (font cmap facts); `r50g_cells.py`, `r50k_cellmatch2.py`, `r50l_final.py`, `r50m_battery.py`, `r50n_tree.py` (cell-feature dump + bbox matcher/battery — bbox classification VOID, see §1.3; dump parsing + docx features remain valid); `r50o_rawtm.py` (Tm re-classification — authoritative); `probe34c_readout.py`, `probe34n_readout.py`, `probe34d_readout.py` (Word-run readouts).
- Scratch (not committed): `~/workspace/r50-scratch/` — all r50a–r50p scripts + `.out` files, `sm-dump.log`, `sm-r50-dump.pdf`, probe renders/bboxes/dump logs, `cells-r62.json`, `cells-r62-tm.json`, `tm-word-p8*.json`, `tm-wc-p8*.json`.
- Reference md5s (verified unchanged): docx `99c2d9b97ebc6b7bc10b082fdbb3badb`; Word PDF `bc2d013b38c5b3504a7010d0cf948103`.
