# Round 49 — (both/either) ceiling FPs, LTR lineGap/2 mechanism, probe33b readout, probe34c/n/d design — NO ENGINE CHANGE (vAlign cell rule implemented, measured, REVERTED)

Measurement-only round for the engine. Engine stays r62 (`bf20366`).
**Result: the vAlign cell rule — clean on all 66 probe cells — was implemented,
§29-tested, measured, and REVERTED: both of its branches are refuted on the
thesis (r62's cell baselines match Word exactly where the rule moves them
+0.12). The (both/either) ceiling has no clean refinement; the LTR mechanism
is found (lineGap/2, 82.7% Tm-exact) but is not 0-error; three probes are
designed, WC-rendered, and waiting for their Word runs.**

## 0. What shipped

Nothing. The one engine change attempted this round (the vAlign cell rule,
§5) was reverted in full (`crates/layout/src/flow.rs`,
`crates/layout/src/table_flow.rs`, `crates/layout/src/tests.rs` back to HEAD;
no modified files remain). The release binary was rebuilt after the revert so
binary == source == r62 (re-render byte-check vs `sm-r48.pdf` in §5).

Checks on the reverted tree: `cargo fmt --all --check` clean;
`cargo clippy -p wordcraft-layout --all-targets -- -D warnings` clean
(exit 0); full layout suite 935 passed, 3 failed — the same 3 pre-existing
failures, untouched by this round's diff (`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language` — hyphenation/proofing
needs craft-i18n language data, absent here). The §29 test written for the
reverted rule (`cell_center_rule_never_drops_and_ceils_high`) was verified to
FAIL with the old logic stubbed in and PASS with the rule, then removed with
the revert; it is recorded in §5 for Round 50, which will need it in revised
form.

Host incident this round (2026-12-06 ~09:41 UTC): a host VM replacement wiped
`/usr/share/fonts` (Simplified Arabic, Carlito, Times New Roman gone).
Reinstalled from `~/workspace/fonts/` with md5s verified (SA
`dd1e2ecd17620c6c80cdc79f20aa1bde`, SA-Bold
`55f991fdf8b6fafeea3407839babafd9`, TNR times.ttf
`01d51f020433ac2343dc03c097aac735`, timesbd
`a0ca394c46c62f25631b7151bbdc2d88`, timesi `4e08287934414b094529e48aceba0c4b`,
timesbi `325b7ab333620d3debaceea720b2ed27`, Carlito 4 faces) + `fc-cache`;
verified SA 2, Carlito 4, TNR 4 present before any measurement. The r62
release binary survived the replacement. VM stayed DOWN throughout
(`pgrep -x qemu-system-x86` exit 1 before every build); the VM was not
touched. Reference md5s unchanged at round end (SM docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
`bc2d013b38c5b3504a7010d0cf948103`).

## 1. (both/either) ceiling FP refinement — NO CLEAN REFINEMENT

Base rule (Round 48 banked, T = 0.066): DROP iff bands() & allow_drop &
vmod02 < T & phased < T; CEIL iff non-bands & (vmod02 > T | phased > T).
Decision data: `~/workspace/r45-scratch/features45.json` (SM, 275 first
lines), `~/workspace/r46-scratch/doc2/doc2_features.json` (337).
Scripts: `fixes-round49/scripts/r49a_fp.py`, `r49b_fp2.py`.

Regression decomposition (vs r61): SM 5 regressions, ALL ceiling-side dec=0
false ceilings (p1 blk1/blk3/blk6, p18 blk81, p78 blk191 — blk191 is the
inseparable R1 false positive from Round 42). 0 DROP-side regressions.
doc2 29 regressions = 22 ceiling-side dec=0 + 1 DROP-side false drop
(blk426, vm02 = 0.024, vmph = 0.064, bands, allow) + 6 missed drops the new
rule loses vs r61 (blk191/222/226 vm02 = 0.068 vmph = 0.038; blk358/378/393
vm02 = 0.067 vmph = 0.017 — all 39.785 pitch, the (F,T) pattern: vmph < T
but vm02 ≥ T, so the both-condition fails). The dec=+2 "FPs" (SM 5, doc2 10
— rule predicts +1, truth +2) are NOT regressions vs r61 (r61 predicts 0;
+1 is closer to truth). Only dec=0 FPs drive regressions. Counting note:
r48o (bands on 3-decimal fields) reported SM ceiling FP 12 (7 dec=0,
5 dec=+2); r49a (bands on _64 exact fields) gives 10 (5 dec=0, 5 dec=+2) —
2 rows differ in bands() between precisions; TP counts 55 (r49a) vs 56
(r48o).

FP cohort findings (no refinement ships — none reaches 0 regressions on
both documents):
- No single clause carries all FPs (SM FP: both 3, vm02-only 4, ph-only 3;
  doc2 FP: both 14, vm02-only 13, ph-only 6; TPs spread across all three
  clauses too) — clause-splitting cannot remove FPs without losing TPs.
- FPs sit lower in vmph on average (SM dec=0 mean vmph 0.061 vs TP 0.089;
  doc2 0.062 vs 0.083).
- doc2 26.523 cluster: all 8 FPs are single_line_para=True, sa=8.0, chunk_idx
  5–12 (research-question paras, p17–18); the 4 TPs at 26.523 are all
  single=False — separates within that pitch class only, not globally
  (FP0 single=True 19/22 vs TP 48/73).
- p1 title-page FPs: SM 3, doc2 3; TPs on p1: SM 1, doc2 0 — excluding page 1
  would trade 6 FPs for 1 TP, not clean.
- Sequential +2 (prev_dec==+1 predicts +2): strong on SM (dec=+2
  prev_dec==+1 in 4/5 vs TP +1 in 4/55) but refuted cross-document — on
  doc2 it LOSES 19 correct (251 vs 270). Not a general rule.
- Best joint threshold scan: Td = 0.070 / Tc = 0.075 → 522/612 total,
  17 regressions (SM 5, doc2 12); Tc = 0.10 → SM 0 regressions but doc2 11
  and fixes drop to 52. Tested and exhausted: clause splits, Tc 0.08–0.11,
  min-gate (either>T AND min>m), asymmetric both-clause, non-bold-only,
  phi gates, la>0, pitch exclusions, centered exclusion, +2-as-2.
  The (both/either) package stays BANKED.

## 2. LTR per-type offset mechanism hunt — MECHANISM FOUND (lineGap/2), NOT SHIPPED

Data: `~/workspace/r47-scratch/pom/pom2_features.json` (POM v5, 313 first
lines; dec dist −4:3, −3:71, −2:119, −1:22, 0:84, +1:14). Correction found
early: dy0 lives in `dys[0]`, not the `dy0` field (0.0 throughout
pom2_features). Scripts: `fixes-round49/scripts/r49c.py` … `r49m.py`
(r49e is the font-metrics script whose first version printed a mislabeled
"gap/2" — it actually printed the FULL gap; the corrected gap/2 values are
in r49f/r49k).

### 2a. The mechanism — Word splits the external leading (lineGap/2)

TNR hhea (all 4 faces identical): asc 1825, desc −443, lineGap 87
(upm 2048). SA hhea gap = 0; Carlito gap = 0. WC's asc = (hhea_asc + FULL
gap)/upm × size (13.070 @14pt); Word's first-line ascent = hhea_asc +
gap/2. Offset dy0 = v_ex − Word_first ≈ gap/2 = 0.297 pt @14pt (0.255 @12,
0.340 @16). Implied Word ascent (units) clusters tightly (std 5–6 units ≈
0.03–0.04 pt): regular body 1867 (predicted 1868.5, off 1.5 units);
regular 12pt centered 1871–1874; bold other 1904–1905; Heading1 1902–1904;
TOC bold in-table 1909–1912; '2.x.1' 1883–1884; options 1852.

Tm-exact (nearest phased-grid point after subtracting the offset; grid
phase origin 83.5, period 167.5, jumps [0.03, 0.02, 0.03]): r61 grid alone
58/313 (18.5%); gap/2 all 124/313 (39.6%); gap/2 regular-only 178/313
(56.9%); gap/2 − typoDiff(bold, corrected) 205/313 (65.5%); + Arial-option
branch 253/313 (80.8%); + in-table→0 branch (FULL RULE) **259/313 (82.7%)**,
matching the R48 (bold,sa) fit's ~80% but with a derived law instead of
fitted cell medians. FULL RULE errors by group: 2.x.1 7/7 miss, TOC table
3/17, bold other 8/82, option 12/64, regular body 24/143. Of 54 misses, 53
are off by exactly 0.12 (boundary flips from ±0.03 residual wobble), 1 other.

### 2b. What is NOT derived

- **Bold correction is empirical, not a law:** bold dy0 ≈ 0.05 vs regular
  ≈ 0.30; correction ≈ 0.25 pt. Typo-asc difference (TNR regular 1420 −
  bold 1387 = 33 units = 0.226 pt @14) matches numerically (205/313) vs
  constant 0.25 (204/313) — indistinguishable — but the sign is OPPOSITE to
  any "Word uses typo asc" story (bold typo asc is SMALLER yet bold
  Word_asc is LARGER: 1904 vs 1867), so report as empirical correction,
  not a law. Corrected bold flag matters: `bold_ex` misses style-bold —
  the 8 Heading1 '4.x' rows are bold via style (Heading1 style rPr has
  `<w:b/>`); corrected bold n = 106 (vs 98 raw).
- **Option branch (○/☐ first lines):** 64 rows (questionnaire options,
  sa = 2.0, ind left = 454, keepNext, section 13), Word_asc median 1852 ≈
  Arial hhea asc 1854 (off 2 units); branch takes options 4/64 → 52/64
  Tm-exact. BUT attribution is UNPROVEN: fontTools cmap says TNR DOES
  contain U+25CB, and Arial does NOT contain U+2610 (yet the 4 ☐ rows sit
  in the same 1852 cluster) — so the "Arial fallback" story is contradicted
  on both glyphs. The 1852 cluster is real; the font attribution is not.
  Also ruled out: section (all 14 sectPr have identical 1-inch margins;
  the 2 regular non-option section-13 rows have normal dy0 +0.344/+0.324),
  prev_sa/sb collapsing, keepNext alone.
- **'2.x.1' sub-headings unresolved:** 7 rows (bold, sa = 160, keepNext,
  Chapter 2), Word_asc 1883 (between body 1867 and bold 1904), dy0
  0.136–0.247, all on-grid; only docx difference vs '2.x' headings
  (dy0 ~0.05–0.08) is space_after = 160. No mechanism found.
- **Table-cell sub-rule (candidate):** the 17 in-table rows are the TOC
  bold lines (section 1: 15, section 9: 2), vAlign None, Word_asc ≈ 1910 ≈
  WC asc 1912 (dy0 ≈ 0.001) — i.e. in table cells Word uses the FULL
  ascent (no gap split). n = 17, all bold — weak/confounded evidence;
  gains ~6 Tm-exact (253 → 259).
- **Section is NOT the separator:** every section has both low-dy0 (bold)
  and high-dy0 (regular) rows. pstyle: only 8 Heading1 in features;
  outlineLvl: none in direct pPr; line spacing: none in direct pPr
  (Normal style: after = 0, sz = 28, ascii = TNR; docDefault line = 276 =
  1.15× explains pitch 18.513 = 1.15 × 16.099). Theme: majorFont latin
  Calibri, minorFont Cambria — refuted as heading font (headings' pitch /
  ascent are TNR-based; the 8 Heading1 paras carry direct rFonts ascii =
  TNR).

### 2c. Validation on SM/doc2 — PASSES

Bidi base by first STRONG char (unicodedata.bidirectional; digits are weak
EN): SM 0 genuinely LTR-base first lines (275/275 RTL); doc2 exactly 1
(p69 blk272 'Correlation) …', pitch 39.785 = SA pitch, so its first-run
font gap = 0 → offset 0). No SM/doc2 first line has a TNR-like pitch
(18.513/15.869/21.158/23.803): 0 rows. **The LTR rule moves 0 SM/doc2 first
lines.** (An earlier r49l attempt misclassified digit-leading Arabic paras
as LTR and simulated moves of 13 SM / 29 doc2 rows — that simulation is
INVALID; do not use it.)

### 2d. Ship-gate verdict

The FULL RULE is 259/313 (82.7%) Tm-exact, NOT 0-error, so it does NOT meet
the ship gate. Bank it as a mechanism + candidate rules; do NOT implement.
Remaining errors: 7 '2.x.1' rows, ±0.03 wobble (53 boundary flips at
exactly 0.12), option-branch attribution unproven.

## 3. probe33 variant (b) readout — ROLE IS vAlign-BASED, NOT ROW-BASED

Source: existing Word run `~/workspace/r33-scratch/probe33-word.pdf`
(md5 `beddafa545acf219de670bd99c87ea16`, 4 pp), WC render
`probe33-wc.pdf` (md5 `3104db858ccbdd7afc97535df40fed70`), docx
`probe33.docx` (md5 `7946d94dbd78e9d0d8772889a3e73f4f`), CELL dump
`cell33.log`. Scripts: `fixes-round49/scripts/r49n_probe33b.py`,
`r49o_rawtm.py`, `r49p_probe33b_raw.py`.

Design: one table/page (header row 0 + 3 data rows, 2 cols); P1 items
vAlign=center 3-line; **P2 items vAlign=top 3-line (variant b)**; P3 items
center 2-line; P4 = P1 replicate. Header cells get NO explicit vAlign
(Word default top) on every page — so on P2 every cell is top. Anchor para
'تمهيد'; header cells 'العبارة'/'العدد'; item paras SA11 1.15× (pitch
20.970, before = 20, after = 27); number paras 2-line Calibri digits
(pitch 15.442).

### 3a. The P3 discrepancy — RESOLVED (cluster-mean artefact)

`tm_extract` clusters Tm values within 0.5 pt and reports the cluster
MEAN. On P3 it merged the item first line (129.02) with the number first
line (129.26 ×2) into 129.18, and likewise row 2 (173.78 + 174.02 ×2 →
173.94) and row 3 (218.66 + 218.90 ×2 → 218.82). Raw ungrouped Tm values
(r49o) separate them: P3 item row1 = 129.02 (FLOOR), row2 = 173.78
(FLOOR), row3 = 218.66 (CEIL = floor + 0.12); number rows = 129.26 /
174.02 / 218.90 (floor − 2.76). Lesson: never trust a 0.5 pt cluster mean
where two cell first lines can coincide; use raw Tm for cell readouts.

### 3b. Results (Word first baselines vs floor(v) = v − vmod)

- Header row 0 (v = 106.597, vmod 0.017, floor 106.58): Word 106.46 =
  floor − 0.12 → **DROP on all 4 pages**.
- Item rows 1–3 (vmod 0.047, floor 129.02/194.78/260.54): Word
  129.02/194.78/260.57 → **FLOOR on P1, P2, P4** (row 3 at floor + 0.03
  residue).
- P3 item rows (2-line): 129.02 FLOOR, 173.78 FLOOR, 218.66 CEIL.
- Number cells (EXCLUDED from the ROLE matrix — contaminated by the
  number-pitch effect): Word pitch 18.00–18.12 vs WC 15.44; first baselines
  shifted −2.61..−2.84 vs floor on centered pages (P1/P4), ~0.00 on P2
  (top). The pitch effect is a CENTERING effect: top-aligned number cells
  sit AT the floor (126.50/192.26/258.05 on P2), centered ones at
  floor − 2.76.

### 3c. Confusion matrices

(a) Row-index ROLE rule (T_h = 0.05, T_c = 0.08): P1/P2/P4 **12/12**,
P3 **4/4**, ALL **16/16** (4 DROP + 11 FLOOR + 1 CEIL). P3 row2 (vmod
0.077) FLOORs → T_c > 0.077; P3 row3 (0.107) CEILs → T_c ≤ 0.107.
Combined with probe34-B's T_c ∈ (0.067, 0.097]: probe33b NARROWS
**T_c to (0.077, 0.097]**. T_h interval unchanged (0.037, 0.067].

(b) vAlign predictor WITHOUT a vmod gate (top → DROP): on P2 predicts DROP
for all 4 cells → **3 errors / 4** (header right, all 3 items wrong).
BUT the vAlign predictor WITH the round-33 vmod gate (top → DROP iff
vmod < 0.044) ALSO fits probe33b 16/16 (items at 0.047 floor) — so
probe33b does NOT separate row from vAlign. The deciding evidence is
probe30b section E (see §3d).

(c) vmod-only engine rule (DROP iff pitch_mod > 0.06 AND vmod < 0.044):
ALSO fits probe33 (header 0.017 drops, items 0.047+ floor) — the
role-vs-vmod separation rests on probe34-B (same vmod 0.017: header DROPs
while item FLOORs; same vmod 0.117: header FLOORs while item CEILs), NOT
on probe33.

### 3d. The deciding evidence — probe30b section E REFUTES the row rule

probe30b section E is a 3-row table of identical top-aligned cells
(Reg11 1.0×, 'اختبار' + break + SENT×2, no vAlign anywhere). Word p14
first baselines: row 0 = 85.34, row 1 = 158.78, row 2 = 232.22 vs WC
85.48/158.92/232.35 — **all three rows DROP by exactly −0.14** at
vmod ~0.02 (fixes-round30.md: "all three rows DROP by exactly −0.14").
Rows 1–2 are ITEM rows, and they drop. The row rule (items never drop)
is REFUTED. The vAlign rule — top cells drop iff pitch_mod > 0.06 AND
vmod < 0.044; center cells never drop and ceil iff vmod > 0.087 — fits
ALL probe cell data: probe30/30b (20 cells, 1 known miss: Bold14 C5 at
vmod 0.08), probe33/33b (16 cells), probe34-B (30 cells). **66 probe cells,
0 errors (plus the C5 known miss).** The discriminator is vAlign, not the
row. (probe30 B/C/D cells are single-cell tables = row 0, so they are
consistent with both rules; only section E separates them.)

## 4. Designed probes — probe34c, probe34n, probe34d (NOT run in Word)

Built in `~/workspace/r49-scratch/` (NOT in the repo, §35), WC-rendered
with r62 and with r63; Word runs are for a later round. Builder:
`fixes-round49/scripts/r49q_probes.py`. Predictions recorded in
`~/workspace/r49-scratch/probe34-wc-predictions.json`.

### 4a. probe34c — single-spaced bold SA16, 7 lines (closes the 26.602 drift)

probe34-A tested 115%/150% only, never single-spaced; doc2's drift class
is single-spaced bold SA16 (pitch 26.602, +0.069/line, last-line
elevation). 8 pages: 2 classes (bold / regular control) × 4 anchor values
(temhid space_after 0/2/4/6 twips). Each probe para has EXACTLY 7 lines,
forced with `<w:br/>`. Bold runs set BOTH w:b and w:bCs. line = 240
(1.0×), size 16. File: `probe34c.docx` (37,123 B, md5
`5454f27a3ecf6f2c02e72e7d0bbcb331`). Caveat recorded, not tested: doc2's
drift paras may also be in a LIST context; this probe tests spacing ×
bold only.
WC (r62 = r63, body paras unaffected by the cell rule): anchor 84.86;
bold first probe baselines 111.74/111.86/111.98/112.10 (anchor sweep moves
+0.12 per 2 twips); bold pitches alternate 26.52/26.64 (grid-quantized
around 26.602, mean 26.58); regular pitches uniform 26.52. **WC predicts
NO drift: flat, grid-quantized pitch. The Word run decides drift
(+0.069/line, last line +0.42) vs flat.**

### 4b. probe34n — number-cell pitch probe (separates 18.09 vs 17.79)

One table per page, header row + 6 data rows, 2 cols. Each data row's
col-1 cell is a 2-line Calibri 11 number para ('12' + break + '%40.0')
with the row's (before, after) in pt. P1 vAlign=center (probe33 geometry);
P2 vAlign=top (separates pitch from centering — probe33b found top-aligned
number first baselines sit AT floor). Rows (before, after) pt: (0,0),
(1.0,1.35), (1.0,0), (0,1.35), (2.0,2.7), (0.5,0.5). File:
`probe34n.docx` (37,166 B, md5 `8586a09b7d01a138790750043a73b373`).
Candidates for Word's 18.00 pt pitch: A: (Calibri asc 10.474 + SA desc
5.258) × 1.15 = 18.09 → pitch CONSTANT 18.00 across all rows; B: line
height + before + after = 15.442 + b + a → pitch TRACKS before+after
(17.79 at (1.0,1.35), 20.14 at (2.0,2.7)).
WC r62 prediction: number pitch **15.48 constant on every row, both
vAligns** (WC ignores before/after for pitch; the (1.0,0)/(0,1.35) rows
still read 15.48). WC r63 prediction: same pitches, but the P1 (center)
LABEL cells ceil +0.12 (132.74 → 132.86, 198.38 → 198.50, 230.90 →
231.02, 265.34 → 265.46, 299.54 → 299.66) while the number lines and all
of P2 (top) are unchanged — the r63 render is the record of what the
reverted rule did to center cells. Note: P2 row5 pitch reads 15.10, a
Tm-cluster merge artefact (label baseline within 0.5 pt of number line1);
re-derive from raw Tm in the Word readout.

### 4c. probe34d — LTR option-branch separator (POM)

TNR 14pt 1.15× LTR body paras, page-top, one variant per page: d1
'○'-first line (U+25CB), no indent, sa = 0; d2 indented (ind left = 454),
sa = 2.0 pt (40 twips), NO circle; d3 plain control; d4 full POM-option
geometry (circle + indent + sa = 2.0). File: `probe34d.docx` (36,917 B,
md5 `d3d1c662cf1a30767164b5f5f01d11a6`). WC prediction (r62 = r63):
identical first baseline 100.51 for all 4 variants (pitch 18.51; the
indented variants wrap to 6 lines instead of 5). Word dy0 decides:
d3 ~+0.30 regular, d4 ~+0.05 option-cluster; d1 low → glyph, d2 low →
indent/spacing.

## 5. Engine fix attempt — vAlign cell rule: IMPLEMENTED, MEASURED, REVERTED

### 5a. The change (reverted)

`crates/layout/src/flow.rs`: `cell_first_baseline_drops(pitch, vmod,
centered)` — top: pitch_mod > 0.06 AND vmod < 0.044 (unchanged r62 rule);
center: never drops. New `cell_first_baseline_ceils(pitch, vmod, centered)`
— center: pitch_mod > 0.06 AND vmod > 0.087 (midpoint of (0.077, 0.097]);
top: never ceils. `cell_baseline_shift(v, pitch, centered)` — three-way
target (floor − 0.12 / floor / floor + 0.12). `crates/layout/src/table_flow.rs`:
the `place` closure looks up the owning `CellPart` for each `Placed::Lines`
item (`row.cells`, `CellPart::align`: `Some` with `VAlign::Center` ⇒
centered; `None` — including a center cell whose content exactly fills its
row, dy 0 — ⇒ top-placed in fact) and passes `centered` to the shift.
Bottom cells untested by any probe; kept the top rule. The pitch gate was
kept on both branches (untested on probes — every probe cell pitch has
remainder 0.090 — the conservative choice).

§29 test added in `crates/layout/src/tests.rs`:
`cell_center_rule_never_drops_and_ceils_high` (top drops at 0.017/0.037,
floors at 0.047/0.067; center never drops at 0.017–0.117; center ceils at
0.097/0.107/0.117, floors at 0.077; top never ceils; shift values on the
0.02 + k×0.12 grid) + the existing `cell_first_baseline_snaps_to_the_grid`
updated to the new signatures. Verified per §29: the new test FAILS with
the predicates stubbed to the old logic and PASSES with the rule. Both
tests were removed with the revert; Round 50 will need the new test in
revised form once the separator in §5c is found.

Checks while the change was in: `cargo fmt --all --check` clean;
`cargo clippy -p wordcraft-layout --all-targets -- -D warnings` clean
(exit 0); full layout suite 935 passed, 3 failed (the same 3 pre-existing
failures as §0). Release build 14m 25s (VM DOWN, verified by `pgrep`
immediately before).

### 5b. Measurement — Phase-11 style, r62 → r63 (the reverted build)

Script: `fixes-round49/scripts/r49s_measure.py` (baseline: r48's
`ssim150-r48.json` / `ssim300-r48.json` = r62). Validation first: this
host's freshly installed scikit-image 0.26.0 (the host replacement wiped
pip packages) reproduces the r48 150-dpi SSIM values EXACTLY (max diff
0.0000, mean 0.9822), so the delta comparison is valid. Thesis rendered
100 pp (unchanged).

| DPI | mean r62 → r63 | min | regressions >0.002 | improvements >0.002 |
|-----|---------------|-----|--------------------|---------------------|
| 150 | 0.9822 → 0.9822 (−0.0000) | 0.9632 (p91, unchanged) | **0** | **0** |
| 300 | 0.9829 → 0.9829 (−0.0000) | 0.9659 → 0.9652 (p87) | **0** | **0** |

Per-page deltas: 150 dpi — p86 −0.0012, p87 −0.0006, p88 −0.0007,
p89 −0.0007, everything else 0.0000. 300 dpi — p87 −0.0007, p88 −0.0008,
p89 −0.0007, everything else 0.0000. By the LETTER of the ship rule (any
page regressing >0.002 ⇒ revert) r63 passes (0 regressions). It was
reverted anyway, on the per-line evidence in §5c: the rule moves thesis
lines AWAY from Word while fixing nothing (p91 untouched, 0 improvements),
and the probe rule it implements is contradicted by thesis data in both
branches. Shipping a change that slips under the threshold while making
the thesis measurably worse on 4 pages would be wrong; the ship rule is a
guard, not a license.

### 5c. Per-line evidence — BOTH branches refuted on the thesis

Diff of Tm baselines (Word PDF vs sm-r48.pdf vs sm-r49.pdf), script
`fixes-round49/scripts/r49t_moved.py`:

- Full r63 moves 47 thesis lines (p86: 8, p87: 13, p88: 13, p89: 13),
  all +0.12 except a few +0.04..+0.06 second-order moves. Nearly every
  moved line was EXACT under r62 (err 0.00) or closer, and is +0.12 away
  under r63. Examples (p86): line 5 r62 = 166.34 = Word → r63 166.46
  (+0.12); line 8 r62 = 210.74 = Word → r63 210.86 (+0.12); line 10
  r62 = 231.74 = Word → r63 231.86 (+0.12). Two lines improve slightly
  (p86 line 21: −0.15 → −0.03; p87/88/89 line 16: −0.06 → −0.01) — not
  enough to offset the rest, and p91 (worst page) moves 0 lines.
- Branch separation (dev build with ONLY the ceil branch stubbed off,
  script note in the stub — DO NOT commit a stub; the stub was removed
  with the revert): (i)-only (center never drops, no ceil) moves 27 lines
  (p86: 6, p87–89: 7 each), ALL of them a subset of r63's 47. So BOTH
  branches move thesis lines away from Word:
  - Branch (i) "center never drops" REFUTED: the 27 (i)-only lines are
    center cells where r62's DROP matches Word exactly (p86 line 8:
    r62 = 210.74 = Word; line 10: 231.74 = Word) — Word DROPS thesis
    center cells at low vmod. This directly contradicts probe34-B
    (center items floor at vmod 0.017).
  - Branch (ii) "center ceils at high vmod" REFUTED: the extra 20 lines
    r63 moves (47 − 27) are center cells at vmod > 0.087 where r62's
    FLOOR matches Word exactly (p86 line 5: r62 = 166.34 = Word) — Word
    FLOORs thesis center cells at high vmod. This directly contradicts
    probe34-B (center items ceil at 0.097/0.117) and probe33 P3 row 3
    (ceils at 0.107).
- The missing separator (Round 50): probe center cells and thesis center
  cells differ in some variable the probes never varied. Candidates:
  (a) cell-paragraph line count — the thesis Likert tables' non-item cells
  hold 1-line paras (counts / short words) while probe center cells hold
  2–3-line paras, but whether the moved lines are the 1-line cells is
  UNVERIFIED (the Round-50 dump decides it); (b) centering offset dy —
  thesis 1-line cells sit in tall rows (large dy) while probe cells nearly
  fill their rows (dy ≈ 0);
  (c) pitch — EXCLUDED as a separator (thesis Likert cells are SA11
  1.15×, pitch 20.970 mod 0.090, same as the probes). Next step: dump WC
  cell features (vmod, pitch, line count, dy, vAlign) for the thesis
  Likert cells and the probe34-B cells and find the separator; then a
  targeted Word probe (1-line vs 3-line center cells at the same vmod).
  Note the implementation subtlety for Round 50: `CellPart::align` is
  `None` when dy = 0, so a center cell whose content fills its row reads
  as top-placed through that field — the separator must be read from the
  cell's declared vAlign (`cell.props.valign`), not from `align`.

## 6. Root causes per worst page (r62, unchanged by this round)

- **p91 (0.9632 @150, 0.9712 @300 — worst page):** item-cell first lines
  (Tables 11/12 heading area). The vAlign rule moves 0 lines on p91 — its
  cells' vmods sit outside both the drop and ceil zones, or the gap is the
  number-cell pitch effect (Word 18.00 vs WC 15.44, first baseline 2.76
  low), which this rule does not touch. Still open; probe34n targets the
  pitch half.
- **p87 (0.9735 → 0.9729 @150 under r63; 0.9659 @300) / p88 (0.9740 →
  0.9733 @150; 0.9678 @300) / p89 (0.9756 → 0.9749 @150):** table pages
  (Likert Tables 8–11). The r63 moves here are the §5c refutation, not a
  fix: r62's cell baselines are already exact on the moved lines. The
  residual gap on these pages is NOT a cell-drop error — it is the
  center-cell first-line placement at vmod ~0.09–0.12 (Word floors where
  the probe rule ceils) plus the number-cell pitch effect.
- **p12 (0.9723 @150, 0.9739 @300):** solved-phase floor for blk38/39 sits
  0.07/0.04 pt below r61's constant-phase floor; fixed by the banked G5
  ceiling, not by this round's work. Unchanged.
- **p78 (0.9848 @150, 0.9837 @300):** blk191, the inseparable R1 false
  positive — genuine regression under r41b at both dpis. Unchanged.
- **p95 (0.9809 @150, 0.9749 @300):** blk272, the lost true DROP; the
  150-dpi r41b regression was a rasterization artifact. Unchanged.
- p26 (0.9727 @150) and p64 (0.9738 @150) round out the worst six; neither
  moved this round.

## 7. What remains / next step (Round 50)

1. Cell-feature dump: WC cell features (vmod, pitch, line count, dy,
   declared vAlign) for the thesis Likert cells vs probe34-B cells — find
   the separator that §5c shows must exist (line count? dy?). The probe
   rule is clean; the thesis contradicts both branches; the separator is
   the whole question.
2. Word runs (VM, separate coordinator): probe34c (drift vs flat),
   probe34n (pitch 18.00 constant vs tracking before+after), probe34d
   (glyph vs indent/spacing for the POM option branch).
3. LTR: resolve the 7 '2.x.1' rows (Word_asc 1883) and the option-branch
   attribution (probe34d decides it); the FULL RULE (82.7%) needs a
   0-error mechanism before it can ship.
4. (both/either) ceiling stays BANKED — no clean refinement exists
   (§1); the 6 missed doc2 drops (39.785, vm02 ≥ T > vmph) and the
   blk426 DROP-side FP are the specific open cases.
5. Number-cell pitch: probe34n's Word run separates 18.09 vs 17.79.
6. +2 first-line headings (6 SM + 10 doc2, unpredicted, all quadrants)
   still unexplained.

## 8. Scratch (NOT committed)

`~/workspace/r49-scratch/`: r49a–r49t scripts + `.out` files,
`probe34c/n/d.docx` (+ `-pages.json`, `-wc.pdf`, `-r63.pdf`, `-r63-tm.json`,
`probe34-wc-predictions.json`), `sm-r49.pdf` (r63 render),
`sm-r49-dev.pdf` ((i)-only dev render), `ssim150-r49.json`,
`ssim300-r49.json`, `dpi150/` + `dpi300/` renders. Committed scripts are
in `fixes-round49/scripts/` (the `.py` files only).
