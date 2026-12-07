# fixes-round74.md — Round 74: nominal advances for tables holding a justified paragraph (doc2 front matter) — SHIPPED as r69

## 0. Verdict up front

1. **Decision table CLEAN (scope B). The Round 63 banked jc=both "stretch" mechanism is REFUTED.** Word does not stretch inter-word spaces in doc2's front-matter index tables: its spaces are explicit `[()] TJ` runs ~5.04 pt wide (natural space 5.078 pt), and its ink equals the NOMINAL (cmap/hmtx) sum on every measured row — not the shaped sum. The engine's r68 shaped advances undercount these cells by 0.57–0.88×, so their rows never wrapped. The real mechanism: for complex-script text in a table holding a justified paragraph, the layout advance of each cluster is the nominal advance (sum over its characters of `face.advance(face.glyph_for(ch))`), while the drawn glyphs stay the shaped forms, positioned at nominal-advance origins (plus the shaper's x_offset). Full decision table: `~/workspace/r74-scratch/decision-table.md`.
2. **Shipped as engine r69.** Doc2: **105 pp → 107 pp = Word's 107 pp** (tbl42 spill +1, tbl44 second page +1). All 62 front-matter lines (tbl42 28 + tbl44 34) match Word exactly: same characters, same baselines, same line breaks — including every predicted wrap (tbl42 rows 13/15; tbl44 rows 6/9/10/11/12/13/14/15/16). SM: **byte-identical render** (md5 `8a88b649…`, 100 pp), SSIM 0.9822 @150 / 0.9829 @300, **0 regressions, 0 improvements, all 100 per-page deltas exactly 0.0**. POM: **byte-identical render** (md5 `1b424195…`, 48 pp).
3. **Residual (recorded, not a ship-blocker): first-glyph shaped-ink shortfall on last lines.** On ~4 last lines the engine's ink is 1–6 pt narrower than Word's at the line's right edge (worst: 'يعملون بها' −6.41 pt, 'قائمة الملاحق' −4.95 pt, 'والمبيعات' −2.24 pt, header fragment 'ةح' −1.04 pt). The ADVANCES are proven correct (inter-word gap exactly the 5.08 pt space; justified lines match Word to ≤0.6 pt; all breaks exact) — the shortfall is the shaped glyphs' ink not filling their nominal advance boxes at word edges (first glyph entry side). It touches no break and no page count. It is a separate mechanism (first-glyph ink alignment) needing its own decision table — see §7, do not bolt it on here.
4. **Probes: still no Word PDFs** for probe64both.docx or probe51ceil.docx anywhere in the workspace — both still await their Word runs.
5. **Host incident:** a runtime restart mid-round (during the first release-build attempt) was a host replacement: it wiped `/usr/share/fonts` (all counts 0) and the pip packages, and the interrupted build produced no binary (verified: binary still the r68 md5 `a42bdec4…`). Fonts reinstalled from `~/workspace/fonts/` (md5s verified) + `fc-cache` (SA 2, Carlito 4, TNR 4, Arial 4); scikit-image 0.26.0 + PyMuPDF reinstalled. The first SM render after the restart came out 109 pp (font fallback) and was discarded; all measurements below were made after the reinstall. VM never touched; all six reference md5s unchanged.

## 1. Decision table (step 1, written before implementing)

Full table: `~/workspace/r74-scratch/decision-table.md` (scripts `r74a`–`r74ay`, outputs `r74b_word.json`, `r74c_word42/44.json`). Headline evidence:

### 1.1 Round 63 banked mechanism REFUTED

- Round 63 banked (mechanism unidentified): Word ink/harfbuzz = 1.32–1.48 on multi-word tbl42 rows, ~20 pt stretch per inter-word space, scoped to jc=both cells. That is WRONG.
- Direct Word 2013 PDF content-stream measurement (doc2 p9, row-2 line `الفصل الأول: التسويق الإلكتروني`, baseline y≈198.5): Word's inter-word spaces are explicit `[()] TJ` runs in WinAnsi SA Bold, ~5.04 pt wide (natural space advance 5.078 pt). The `:` is a separate WinAnsi run (`-0.0512 Tc [(:)] TJ`) at the word's left end.
- fontTools natural advances (Simplified Arabic, 16 pt) match Word ink to ~0.1 pt: row-2 line 232.29 vs 232.38; row-3 line 345.57 vs 345.8; single-word rows exact (`المقدمة` 43.0 vs 43.0, `الخاتمة` 45.1 vs 45.0, `النتائج` 53.6 vs 53.8, `التوصيات` 72.1 vs 72.2). R63's "harfbuzz 172.0 / 245.31" numbers were erroneous — cause unknown, do not reuse.
- Natural widths of all tbl42/44/46 col-0 rows (cell text area 400.2 pt): only tbl42 rows 13 (`المبحث الأول: نبذة تعريفية عن مصرف الادخار والتنمية الاجتماعية`, 439.38 bold-nominal) and 15 (`المبحث الثالث: عرض وتحليل البيانات واختبار فرضيات الدراسة`, 428.57 bold) exceed 400.2 — they wrap on NATURAL width alone. No stretch mechanism is needed. tbl44 rows 6, 9–16 and tbl46 rows 3, 5, 6 also exceed 400.2 naturally. Header col-1: bold `الصفحة` natural 54.53 pt > 45.9 pt text area, so Word's 3-line wrap (`رقم` / `الصف` / `حة`) is also natural.

### 1.2 The real bug: engine advances Arabic by shaped advances; Word uses nominal advances in these tables

- Engine r68 render of tbl42 (doc2 p9): row-2 line ink 171.9 pt vs Word 232.4 (ratio 0.740); row-3: 245.3 vs 345.8 (0.709); row-13: 339.1 vs nominal 445.74 (0.761, kept on 1 line); row-15: 319.3 vs 444.04 (0.719); `النتائج` 30.4 vs 53.6 (0.566); `المقدمة` 37.8 vs 43.0 (0.879). Ratios vary 0.57–0.88 — not a uniform scale.
- Engine PDF content stream (doc2 p9, row-3): each word its own TJ run with explicit Tm; per-word spans (incl. trailing space): `وأهميته` 40.28 (natural 61.98), `الإلكتروني` 56.05 (82.30), `التسويق` 43.09 (67.48), `مفهوم` 33.08 (45.24), `الأول:` 36.08 (39.92), `المبحث` 36.68 (48.66). TJ adjustments tiny (70.8–146.5 thousandths of an em ≈ 1.1–2.3 pt) — narrowing is NOT from TJ adjustments.
- Embedded subset font /W array (CIDFont xref 1902, f2 = SA regular) sums exactly to run spans; its widths are CONTEXTUAL presentation-form advances. Subset glyph names prove it: `tehmedial` 500 units (3.91 pt), `yehmedial` 500, `noonmedial` 500, `lamisolated` 424 (3.31 pt), `seenmedial` 1087 (8.49 pt), `hehfinal` 768 (6.00 pt), `hehinitial` 922 (7.20 pt), `yehfinal` 1205 (9.41 pt), `qaf` 1191 (9.30 pt), `waw` 885 (6.91 pt), `arabicalef` 424, `alefwithhamzaabove` 424, `jeemmedial` 1085, `aleffinal` 470.
- System SA nominal vs medial advances (16 pt, regular): teh 11.41 vs tehmedial 3.91; seen 13.14 vs seenmedial 8.49; yeh 10.21 vs yehmedial 3.91; lam 8.10 vs lamisolated/medial 3.31; noon 8.41 vs noonmedial 3.91; heh 9.82 vs hehfinal 6.00 / hehinitial 7.20 / hehmedial 6.30; qaf 9.30 (same); waw 6.91 (same); arabicalef 3.31 (same). Bold forms differ similarly (teh 10.39 vs tehmedial 4.34; seen 14.39 vs seenmedial 9.73).
- Word's per-glyph TD advances do NOT match any single presentation form either (e.g. bold `التسويق`: ق 15.80, ي 3.19, و 8.30, س 14.36, ت 14.05, ل 3.67, ا 3.54), but their SUM matches the nominal sum (62.91 vs fontTools bold 62.8). Per-glyph distribution is a Word/Uniscribe positioning detail; only per-word totals matter.

### 1.3 Word ink = nominal sums — measured table (16 pt SA, avail 400.2 pt)

Single-line tbl44 rows (regular): r1 279.94 ink vs 279.93 nominal / 219.44 shaped; r2 271.32 vs 271.30 / 214.34; r3 328.57 vs 328.52 / 259.48; r4 277.70 vs 277.52 / 216.43; r5 330.29 vs 330.40 / 257.75; r7 341.84 vs 341.91 / 275.27; r8 316.68 vs 316.86 / 250.88. All match nominal to ≤0.18 pt. Bold singles: `المقدمة` Word 43.0 = nominal-bold 42.98 (shaped-bold 37.81); `الموضوع` Word 56.45 = nominal-bold 56.55 (shaped-bold 49.30); `النتائج` 53.6 = nominal 52.75 (shaped 32.66).

Word line breaks = nominal greedy + justification shrink: non-last lines justified to exactly 400.2 (measured 400.08–400.28); last lines unstretched, equal nominal remainder.

| row | Word lines | nominal greedy (+shrink) | shaped |
|---|---|---|---|
| tbl44 r6 | 2 (L1 400.11, L2 77.48) | 2 ✓ | 1 ✗ |
| tbl44 r9 | 2 (L1 400.23, L2 367.64) | 2 ✓ (L1 nom 406.18, shrink 1.00/gap) | 3 ✗ |
| tbl44 r10 | 3 (400.28, 400.20, 154.96) | 3 ✓ (L3 nom 154.91) | 2 ✗ |
| tbl44 r11 | 3 (400.28, 400.17, 62.52) | 3 ✓ (L2 nom 402.31, shrink 0.30/gap) | 2 ✗ |
| tbl44 r12 | 2 | 2 ✓ | 2 ✓ |
| tbl44 r13 | 2 (L1 400.08, L2 68.66) | 2 ✓ (L1 nom 402.18, shrink 0.28/gap) | 1 ✗ |
| tbl44 r14/15/16 | 2 each | 2 ✓ | 1 ✗ (r14/15), 2 ✓ (r16) |
| tbl44 r1–5, r7, r8, r17 | 1 | 1 ✓ | 1 ✓ |
| tbl46 r3/r5/r6 | 2 each | 2 ✓ (nom 441.66/443.54/454.85) | 1 ✗ |
| tbl46 r1/r2/r4 | 1 | 1 ✓ | 1 ✓ |
| tbl42 r13/r15 | 2 each | 2 ✓ (nom-bold 439.38/428.57) | 1 ✗ |

Max shrink Word accepts: +5.98 pt over 6 gaps = 1.00 pt/gap (≈20% of 5.08 pt space). Greedy-nominal predicted splits match Word's observed splits on r9/r10/r11 (e.g. r10 L1 `جدول (10): المتوسطات الحسابية والانحرافات المعيارية` 361.41, L2 `والأوزان النسبية لعبارات المحور 2: استخدام البريد` 343.09, L3 `الإلكتروني التسويقي` 154.91); r9 greedy gives 3 lines vs Word's 2 because Word's shrink lets L1 take `والأوزان` (406.18) and L2 take `الإلكتروني` (367.69) — shrink, not a different breaker.

Word body text IS shaped: doc2 body p20/p30 (`التسويق` ink 38.03 = shaped 39.15, nominal 62.40; `على` 21.08 = shaped 21.14; `في` 13.66 = shaped 13.70; `وسائل` 30.07 = shaped 30.73). SM body likewise (`بالتسويق` 42.36 = shaped 43.05, nominal 73.81; per-word x-positions match engine to ~0.3 pt on SM p25, 15 lines, same baselines within 0.5 pt, same ink widths). Doc2 body tables are shaped (`ذكر` Word 19.52 = shaped-reg 19.52; `الجنس` 32.06 = shaped 32.15; `أنثى` 20.46 = shaped 20.54). SM tables are shaped (engine matches Word; freq header `المئوية` Word 22.30 = WC 22.35, @11.04 pt bold, jc=center — NOT jc=both, so the R63 "freq header identical 72.6" claim is not a nominal case: shaped-bold 25.12 vs nominal-bold 34.35, ink 22.30 is shaped-scale).

### 1.4 SM jc=both cross-check: NO such mechanism in SM

SM body (jc=both, non-cell) is shaped and engine already matches Word. SM tables contain ZERO jc=both paragraphs and ZERO TableGrid tables. Doc2 body tables contain ZERO jc=both paragraphs. POM tables contain ZERO jc=both paragraphs; its TableGrid tables are all English — Latin advances are identical nominal vs shaped, so even the TableGrid scope would not move POM.

### 1.5 Scope — the underdetermined part (flagged, decided: rule B)

Nominal cells are exactly doc2 tbl42/44/46 (ALL paragraphs in them, both jc=both col-0 AND jc=center headers — headers are nominal too: `الموضوع`, `الصفحة` 3-line wrap). Paragraph-level properties CANNOT separate headers from shaped cells (their pPr is `[keepNext, bidi, jc=center]`, identical to doc2 body-table paras), so scope must be table-level. Three table-level rules are extensionally identical on the whole corpus (SM + doc2 + POM):

- (A) tblStyle == "TableGrid".
- (B) the table contains at least one jc=both paragraph. ← CHOSEN.
- (C) tblLayout == fixed AND the table contains a jc=both paragraph.

(B) chosen: narrowest scope covering all nominal cells, touches nothing else in corpus (SM 0, POM 0, doc2-body 0 jc=both table paras). (A) would additionally touch POM's English TableGrid tables (harmless for Latin advances, but unproven). **Causal reason Word uses nominal advances here is UNKNOWN** — no Word mechanism is known linking table style or justified cell text to unshaped measurement; scope is a correlate, exact on this corpus, may mis-fire on unseen documents. If this is judged too weak, the fallback is NOT ship, keep doc2 at 105 pp.

Docx table facts: tbl42/44/46 are `tblStyle=TableGrid`, `tblLayout=fixed`, `tblW w=0 type=auto`, `jc=center`, `bidiVisual`; col-0 `tcW 8220 dxa` (=411 pt), col-1 56.7 pt grid; `tblCellMar` from TableNormal style (left/right 108 dxa = 5.4 pt each) → text area 411 − 10.8 = 400.2 pt; col-1 text area 45.9 pt. All rows `cantSplit`, `jc=center` on trPr; paras `keepNext` (tbl42 40/42, tbl44 34/36, tbl46 12/14), jc=both counts 20/17/6. SM freq table (body-idx 204) is `tblLayout=fixed`, no style, jc=center paras, 0 jc=both. Doc2 body tables (275, 280, 285, 290, 295, 300, 307, 312, 315, 318, 321, 324, 330, 334, 338, 342, 345) have no style, no layout, 0 jc=both.

### 1.6 Decision table (step 1 checks)

| Check | Result |
|---|---|
| Engine-computable from the document (not Word-derived) | PASS — nominal advances from the font's cmap/hmtx via the existing `face.advance(face.glyph_for(ch))` API; scope from resolved paragraph alignment |
| Reproduces Word's line breaks on tbl42/tbl44 | PASS — predicted wraps (tbl42 r13/r15; tbl44 r6/9/10/11/12/13/14/15/16; tbl46 r3/r5/r6) all match Word's observed breaks; see §6 for render verification |
| Reproduces Word's ink positions within tolerance | PASS on justified lines (≤0.6 pt) and most last lines (≤0.25 pt); residual on ~4 last lines up to 6.41 pt — first-glyph shaped-ink shortfall, §7 |
| Does NOT change any non-jc=both cell | PASS — SM render byte-identical, POM render byte-identical (see §6) |
| Single coherent rule, not a per-table constant | PASS — one flag, one scope rule, one advance model |
| Score on the error target (doc2 front-matter pagination) | PASS — 105 → 107 pp, tbl42 spill +1, tbl44 second page +1 |

## 2. Implementation (prototype → ship, engine r68 → r69)

Branch `r74-nominal-proto` (local only; parent handles pushes). Files changed:

- `crates/layout/src/para/builder.rs` — the mechanism. In `shape_around`, per segment: `nominal = self.env.nominal_advances && key.complex`; a `nom_adv` closure sums the (mapped) characters' cmap/hmtx advances at the segment size/scale. After each cluster's shaped glyph loop, `apply_nominal_advance` (new method) moves the cluster's glyphs to their nominal origins (nominal advance of the characters before each glyph's cluster within the cluster, plus the shaper's x_offset) and returns the cluster's nominal advance, which replaces the shaped `adv`; kern is set to 0 (kerning is a shaped property). A cluster whose nominal sum is zero while the shaper gave it width (a glyph the font lacks) keeps the shaped advance (`None`). `split_ligature_advances` is skipped when nominal (nominal advances already give each letter of a ligature its own character's advance). The `cluster_kind` decision was extracted to a free function (clippy cognitive-complexity: `shape_around` was 33/30 after the first cut; extracting the fixup + `cluster_kind` + collapsing the call to a single `if let` brought it back under).
- `crates/layout/src/para/model.rs` — `ParaEnv.nominal_advances: bool` (with doc comment).
- `crates/layout/src/ctx.rs` — `Ctx.nominal_advances: bool` (ambient flag, set by the table layout); threaded through `para_env`, `para_key` (cache `Key`), and the `number_para` literal (`false`).
- `crates/layout/src/cache.rs` — `Key.nominal: bool` (a paragraph laid out nominally must not satisfy a shaped cache lookup, and vice versa).
- `crates/layout/src/table.rs` — `table_uses_nominal_advances(doc, t)` (rule B: any direct cell paragraph — nested tables decide for themselves — whose resolved alignment is `Align::Justify`); `layout_table_rows` sets the ambient flag for its own tables (save/restore, so nested tables and following text are unaffected); `measure_table_columns` measures autofit widths with the same model.
- `crates/layout/src/boxes.rs` — no change needed (the flag travels through `layout_box` → `ctx.para_labelled`, which reads the ambient flag; verified against the threading plan — the `BoxContext::Cell` path was already the single entry).
- `crates/layout/src/flow.rs`, `crates/layout/src/para.rs`, `crates/layout/src/pass.rs` — `nominal_advances: false` at the remaining `ParaEnv`/`Ctx` construction sites (probe literal, test literals, main `Ctx` construction, test `Ctx` construction).

Clippy note: the first cut pushed `shape_around` to cognitive complexity 33/30 and `apply_nominal_advance` to 10 args (limit 7). Fixed by extracting the helper (6 non-self params: glyph range, text slice + span, advance closure, single scale; the shaped-advance guard is computed inside from the glyph slice; the first glyph's cluster is the cluster start, used as the base for per-glyph offsets) — NOT by silencing the lint (§13).

## 3. §29 tests (both verified FAIL without the fix by stubbing, never by stashing)

- `para::builder::tests::nominal_advance_moves_glyphs_to_nominal_origins` — three one-character clusters ("abc") with shaped advances of 5 pt and nominal advances of 10 pt/char: asserts the returned advance is the nominal sum (30.0), glyph dx values move to nominal origins (0.0, 11.0 with a 1 pt GPOS x-offset on the second, 20.0), and the zero-nominal guard returns `None` and leaves glyphs put. Stubbing `apply_nominal_advance` to return `None` → test FAILS; reverted → passes.
- `table::width_tests::nominal_advances_scope_is_tables_holding_a_justified_paragraph` — a table with a jc=both paragraph is in scope; centred, unaligned, and paragraph-less tables are not. Stubbing `table_uses_nominal_advances` to `false` → test FAILS; reverted → passes.

Checks: `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout --all-targets -- -D warnings` clean; `cargo test -p wordcraft-layout`: **940 passed / 3 failed / 2 ignored** — the 3 failures are the pre-existing i18n failures (`auto_hyphenation_breaks_long_words`, `fragmented_hidden_text_lays_out_like_the_visible_text`, `hyphenation_and_proofing_follow_each_runs_language`); 940 = 938 expected + the 2 new tests.

## 4. Release build

`CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli --release`: exit 0, 13m 51s (retry). First attempt ran 13m 23s and was interrupted by the runtime restart (host replacement) with no binary produced — verified before retrying (binary still the r68 md5 `a42bdec4…`, old timestamp). New binary md5 **`f2f89dc646cb742101590be415168564`** (was `a42bdec44c1e0a1a90f9dad537e2a7d8`). VM verified down before building (`pgrep qemu-system` empty).

## 5. Measurement (script `~/workspace/r74-scratch/r74z_measure.py`)

| Document | r68 | r74 | Word |
|---|---|---|---|
| SM thesis | 100 pp, md5 `8a88b649…` | **100 pp, md5 `8a88b649…` (byte-identical)** | 100 pp |
| Doc2 (e-marketing) | 105 pp, md5 `5d03d508…` | **107 pp, md5 `9f25d350…`** | **107 pp** |
| POM thesis | 48 pp, md5 `1b424195…` | **48 pp, md5 `1b424195…` (byte-identical)** | 48 pp |

SM SSIM vs Word 2013 PDF (Phase-11 method): **150 dpi mean 0.9822 (r68 0.9822, delta 0.0), min 0.9632 (p91); 300 dpi mean 0.9829 (r68 0.9829, delta 0.0), min 0.9659. Regressions > 0.002: 0. Improvements > 0.002: 0. All 100 per-page deltas exactly 0.0 at both dpis.** Ship rule passes with zero margin consumed. `pdffonts` on doc2-r74.pdf confirms Simplified Arabic (not Noto).

## 6. Front-matter verification (scripts `r74z_front2.py`, `r74z_front3.py`)

- Line counts: tbl42 Word 28 lines / r74 28 lines; tbl44 Word 34 / r74 34. Every Word line has an r74 line at the same baseline (no-line-at-y = 0); **all 62 lines have identical character content** (order-free multiset comparison — the two PDFs' text layers fragment/order RTL clusters differently, so exact word-list equality is the wrong check; the joined visual strings are reversals of each other, the character multisets are identical).
- Ink widths: justified (non-last) lines match Word to ≤0.6 pt (e.g. tbl42 row-2/row-3 442.4 vs 442.4; tbl44 L1s 442.3 vs 441.8). Single-word rows match to ≤0.25 pt. Baselines: WC − Word dy mean −0.08…−0.10 pt, median −0.05…−0.12, range [−0.20, 0.00] — the engine's normal sub-pixel baseline offset, same scale as SM's median |dy| 0.07 pt.
- Front-matter SSIM @150 dpi vs Word (new measurement — doc2 was never SSIM'd before): p9 0.8810, p10 0.9951, p12 0.8498, p13 0.9489. Dense index pages (p9/p12) sit lower than sparse spill pages (p10/p13): the 0.1–0.2 pt baseline offset moves dense Arabic text by up to half a pixel, plus the last-line ink shortfall (§7) and glyph-rendering differences. Pixel-boundary check on the moved lines: baselines agree to ≤0.24 pt worst case (≤ half a 150-dpi pixel); no line crosses a pixel boundary away from Word's row beyond that sub-pixel offset.
- Pagination accounting (doc2, full): front matter +2 (tbl42 spill +1, tbl44 second page +1); nothing else in the document moved (SM/POM byte-identical renders prove the scope).

## 7. Residual: first-glyph shaped-ink shortfall on last lines (next-round lead, NOT a ship-blocker)

On last lines (unstretched — justification cannot absorb the difference) the engine's ink is narrower than Word's at the line's right edge:

| line | Word ink | WC ink | Δ |
|---|---|---|---|
| tbl44 r6 L2 `يعملون بها` (p12 y=333.5) | 77.48 | 71.06 | −6.41 |
| tbl42 `قائمة الملاحق` (p10 y=171.5, whole line incl. col-1 `87`) | 442.4 | 437.4 | −5.00 |
| tbl42 `قائمة المصادر` (p9 y=711.5, whole line incl. col-1 `84`) | 442.4 | 437.4 | −4.95 |
| tbl44 r13 L2 `والمبيعات` (p12 y=708) | 68.7 | 66.4 | −2.24 |
| header fragment `ةح` (p9/p10/p12/p13 y=144.5) | 14.9 | 13.8 | −1.04 |

Evidence it is ink, not advances: the inter-word gap on the `يعملون بها` line is exactly the 5.08 pt space (run origins 457.07 → 486.70 = `بها` 24.55 + space 5.08), and the nominal sums match Word's ink on these same texts (nominal `يعملون بها` 77.38 vs Word 77.48; nominal `قائمة الملاحق` bold 86.08 vs Word 86.11; nominal `والمبيعات` 68.79 vs Word 68.7). The nominal glyphs' own right side bearings are tiny (≤1.12 pt, fontTools `glyf` bboxes) — the shortfall is the SHAPED forms' ink (yeh-initial, qaf-initial) not filling their nominal advance boxes at the word's entry side. Word's ink fills the box. A fix would align the first glyph's ink (not its origin) to the line edge — a global RTL rendering change touching every RTL line in SM/POM/doc2, needing its own decision table (measure Word's first-glyph ink alignment across many lines, derive the rule, verify SM stays byte-identical or improves). Do NOT bolt it onto this round.

## 8. Root causes per SM page (unchanged — SM render byte-identical)

p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; digits match exactly) — NO layout fix exists. p87/p88/p89 (0.9735/0.9740/0.9756) — 6 dropped line-2s, CLOSED in R68; residual is center-cell placement at vmod ~0.09–0.12 + snap-boundary scatter. p12 (0.9723) — dec=+1 CEILs; blk35 unreachable, CLOSED. p78 (0.9848) — blk191 inseparable R1 FP; blk192 k=1 step anomaly. p95 (0.9809) — blk278 + blk280 over-drops (phase-scale error −1 each) + δ scatter; NOT blk272 (engine DOES drop blk272, R69 correction). p85/p92/p96 hold the 4 over-drop FPs (blk228/257/261/283, inseparable as a set).

## 9. Probes

No Word PDF for probe64both.docx or probe51ceil.docx exists anywhere in the workspace (workspace-wide find returns only the .docx, the engine `-wc.pdf` renders, predictions and decision matrix). Both still await their Word runs. NOT run in Word here — needs a separate coordinator with the user's fresh confirmation.

## 10. What remains / next step

- **Doc2 is now at Word's page count (107 pp) with exact front-matter breaks.** The remaining doc2 work is the body (same open items as SM: CEIL mechanism hunt CLOSED in R73, 4 over-drop FPs inseparable, p12 CEILs CLOSED) plus the §7 first-glyph ink alignment lead (new, needs its own decision table before any implementation).
- **Next round candidate:** §7 first-glyph ink alignment — decision table first (measure Word's first-glyph ink vs nominal origin across SM body + doc2 tables; if the rule is "first glyph's ink touches the line edge", score it on the error target with pixel-boundary analysis; STOP if it moves SM).
- The φ gate stays reverted — do NOT re-add it. Solved-phase floor (R71), any CEIL branch (R72/R73), and all banked leads stay banked (parent judgment call only).
- Host note for the next round: the runtime restart in this round was a host replacement — always re-verify fonts (`fc-list`: SA 2, Carlito 4, TNR 4, Arial 4) and pip packages (PyMuPDF, scikit-image 0.26.0) before measuring; a 109-pp SM render means the fonts are gone.
