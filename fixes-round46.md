# Round 46 — new features for the 4 missed ceilings (all negative) + first out-of-sample test on a second document (e-marketing thesis) — measurement-only, NO engine change

**Date:** 2026-12-06. **Engine:** r61 (commit `de92185`), unchanged.
**Report:** `fixes-round46.md`. **Scripts:** `fixes-round46/scripts/`
(`r46a/b/c.py` step 1; `r46d_phase.py`, `r46e_build.py`, `r46f_analyze.py`,
`r46g_align.py`, `tm_extract.py`, `tm_match2.py`, `anchor_analysis2.py`,
`anchor_analysis_val.py` step 2).
**Data:** `~/workspace/r46-scratch/` (`lines46.json`, `doc2/` with
`doc2_features.json`, `doc2_lines.json`, `tm_table2.json`, `word-tm2.json`,
`wc-tm2.json`, `anchor_table2.json`, `word2-bbox.xml`, `wc2-bbox.xml`).
**Reference md5s verified unchanged at round end:** SM docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, SM Word PDF
`bc2d013b38c5b3504a7010d0cf948103`, e-marketing docx
`50d2bb09274900857530c5032d95f87f`, e-marketing PDF
`fad9e569e2c6e31bde09d4330a9b6d09`, POM v5 docx
`e7a5bbfab16f69f42f85b5c1a672509b`, POM v5 PDF
`9b034af0628c487c194aad30f37c6ee0`. **VM stayed down the whole round
(no qemu process); no guest work was attempted** (probe34/probe40 remain
blocked — see §6). Fonts verified present before measuring
(Simplified Arabic 2 faces, Carlito, Times New Roman).

## Verdict up front

**Measurement-only. No engine change, no re-render, r61 SSIM stands**
(mean 0.9821 @150 dpi / 0.9829 @300 dpi, 100 pp, 0 pages regressed).
Three findings, one of them decisive:

1. **Step 1 — no 0-error discriminator exists for the 4 missed ceilings**
   in the new feature set either (later-line content, paragraph keep
   behaviour, following-line decision, vertical neighbourhood,
   "second ceiling in a ceilinging chunk"). Best combined gate:
   `to_end<=4 & (dec=+1 & bold | w_nwords==1 & bold)` TP=3 FN=1 FP=4.
   The 4 missed ceilings (blk5 k2 p1, blk174 k1 p71, blk192 k1 p78,
   blk279 k1 p95) remain inseparable on layout + step + content + keep
   + next-line + neighbourhood features.
2. **Step 2 — the phase model CONFIRMS out-of-sample; the la gate BEATS
   the is_cont gate (1–0 on the single disagreeing line); v3.1 drops to
   94.3% on the second document (from 99.1% on the thesis), concentrated
   in the 26.6 pitch family; the ceil2 gate (vmod>0.115 → +2) is
   REFUTED.** The second document's pagination diverges (WC 99 pp vs
   Word 107 pp), so per-page Tm matching was impossible — a global
   content alignment was built instead (§4).
3. **Nothing ships.** Step 1 yielded no discriminator. Step 2 validates
   v3.1's *existing* choice (la, not is_cont) — it changes nothing — and
   its new weaknesses (26.6 family, keepNext ceilings) do not meet the
   ship gate (must fix blk174 k1 AND blk192 k1 with 0 regressions on the
   thesis). **C3 (v3.1 + ceil2) must NOT ship: on doc2 the ceil2 gate
   fires 6 times with 0 TP.**

## 1. Step 1 — new features for the 4 missed ceilings (all negative)

Built on `lines46.json` (1088 lines, per-line Word-side text from
`word-bbox.xml`, WC-side from `wordcraft-bbox.xml`, matched by predicted
ink top, RTL logic verbatim from Round 43). v3.1 re-check on lines46:
**806/813 exact, same 7 errors** — the new features sit on the same
decision data. Positives (missed ceilings, true n=+1, v3.1=0):
blk5 k2 p1 (pitch 59.854, bold, dec 0, vp 0.1309), blk174 k1 p71
(39.902, bold, dec +1, vp 0.1992), blk192 k1 p78 (30.592, bold, dec +1,
vp 0.1598), blk279 k1 p95 (20.97, NOT bold, dec 0, vp 0.2087).
Confusion matrices are over the 813 non-first lines (TN = 809 − FP).

### (a) Later-line content — no 0-error gate

| gate | TP | FN | FP |
|---|---|---|---|
| `w_nwords==1` | 2 | 2 | 3 |
| `w_nwords==1 & bold` | 2 | 2 | **0** |
| `w_nwords<=2` | 2 | 2 | 9 |
| `w_last_cls==other` (punct) | 1 | 3 | 120 |
| `w_has_digit` / `w_has_latin` | 0 | 4 | 89 / 10 |
| `nx_starts_bullet` | 1 | 3 | 5 |
| `nx_first_cls==other` | 1 | 3 | 13 |

`w_nwords==1 & bold` catches blk5 k2 and blk174 k1 (both single-word
bold lines) with 0 FP — but misses blk192 (15 words) and blk279
(7 words), has no mechanism (why would a 1-word bold line ceiling?),
and fails the ship gate's explicit clause (must fix blk174 AND blk192).
All 4 positives' first word is Arabic; digits/Latin in the line: TP=0.
Next line starts with a bullet: TP=1 FP=5 (blk279's next line starts
with •). `w_nwords` for positives: [1, 1, 7, 15]; ceilings overall
range 1–20 words.

### (b) Paragraph keep behaviour — dead end, with a correction

**Correction to the Round-46 step-1 summary as first written:** the
line "keepNext/keepLines/widowControl are ALL False on all 813
non-first lines" is wrong. `lines46.json` itself has `keepNext=True`
on 84 lines; re-verified directly, docx `keepNext=True` on 84/275 SM
chunks and the engine's `rp.keep_next=true` on 89 chunks, with all 84
docx-True also engine-True (the engine propagates keepNext correctly).
What is true, and what was actually tested, is narrower: **keepNext is
False on all 4 missed ceilings' own paragraphs AND on their following
paragraphs** (docx and engine agree), `keepLines` and `widowControl`
are False on all 4, `keepNext_to_heading` / `keepNext_to_table` are
False on all 4. Only blk279's *previous* paragraph has keepNext=True
(1 of 4 — not a discriminator). `next_type` is 'p' for all lines.
Keep behaviour cannot explain the 4 missed ceilings on this document.
(KeepNext is NOT dead in general: doc2 has keepNext=True on 51/337
chunks, and it marks the 3 missed 39.902 ceilings there — §5.)

| gate | TP | FN | FP |
|---|---|---|---|
| `keepNext` / `keepLines` / `widowControl` | 0 | 4 | 0 |
| `keepNext_to_heading` / `keepNext_to_table` | 0 | 4 | 0 |
| `prev_keepNext` | 1 | 3 | 641 |
| `is_last_line_of_para` | 3 | 1 | 108 |

### (c) Following line's decision — no signal

Positives' `n_next` = 0, None, 0, 0 (modal values). Ceilings are never
followed by drops in the document (0/33 have `n_next=−1`), but that is
a property of ceilings generally, not a discriminator: `n_next==−1`
TP=0 FP=174; `n_next==0` TP=3 FP=493; `n_next==+1` TP=0 FP=64.
The (c) cross-tab: true n=+1 lines have n_next ∈ {0:11, +1:14, +2:2,
None:6} — ceilings are followed by ceilings about as often as by
floors.

### (d) Vertical neighbourhood — no signal

All 4 positives are within 4 lines of page end (to_page_end = 4, 0, 3,
2), but `lines_to_page_end<=4` as an add-on gate gives TP=4 FP=273
(47% of the 576 v3.1==0 candidates are within 4 lines of page end;
P(4/4)≈5% — coincidence of small numbers). Best combinations:

| gate | TP | FN | FP |
|---|---|---|---|
| `to_end<=4` | 4 | 0 | 273 |
| `to_end<=4 & bold & dec=+1` | 2 | 2 | 4 |
| `to_end<=4 & bold` | 3 | 1 | 4 |
| `to_end<=4 & k==1` | 3 | 1 | 34 |
| `to_next_table<=2` / `to_next_heading<=2` | 0 | 4 | 5 / 6 |
| `to_transition<=2` | 1 | 3 | 62 |

`to_table` / `to_heading` are None for all 4 positives;
`to_transition=1` only for blk192 (FP=62). (r46a's first (d) attempt
was buggy — cell rows have no `block` key — r46c fixed it by ordering
ALL anchor rows per page by ideal v.)

### (e) "Second ceiling in a ceilinging chunk" — one perfect confusable

| gate | TP | FN | FP |
|---|---|---|---|
| `dec=+1` | 2 | 2 | 23 |
| `dec=+1 & bold` | 2 | 2 | 6 |
| `dec=+1 & bold & vp>0.15` | 2 | 2 | 2 |
| `dec=+1 & bold & vp>0.15 & k==1` | 2 | 2 | **1** |
| `dec=+1 & bold & vp>0.15 & k==1 & w_nwords==1` | 1 | 3 | 0 |

The single FP, **blk74 k1 p17**, is a perfect confusable: bold,
dec=+1, k==1, vp=0.2056 (HIGHER than both positives), to_end=0 (same
as blk174), last_line=True, 9 words. Only `w_nwords==1` separates
blk174 from blk74. blk192 k1 (ceiling) vs blk192 k2 (floor) share bold,
dec=+1, n_prev=+1, la=12, pitch 30.592, size 16; vp 0.1598 vs 0.1516
does not separate the other FPs. Best combined gate overall:
`to_end<=4 & (dec=+1 & bold | w_nwords==1 & bold)` TP=3 FN=1 FP=4.

**Step 1 verdict: NO 0-error discriminator with a mechanism exists in
the new feature set. The 4 missed ceilings remain inseparable.**

## 2. Step 2 — second document: the e-marketing thesis

Chosen over POM because its body is Simplified Arabic 16 → 39.785
pitch family → directly tests the la/is_cont cell. (POM: TNR 14 body,
kept as a third-document candidate.) Files (never modified):
`~/workspace/wv-analysis/from-vm/marketing-thesis-final.docx` (md5
`50d2bb09…`) + `marketing-thesis-final.pdf` (107 pp, Letter, Creator
Microsoft Word 2013, md5 `fad9e569…`).

### 2.0 The anchor dump, re-added and validated (temporary, reverted)

The Round-34 dump was re-added in `crates/layout/src/flow.rs`
`Flow::emit()` (env-gated `WORDCRAFT_ANCHOR_DUMP`, 6-decimal scalars —
3-decimal input was proven lossy in Round 41), rebuilt (~15 min),
and **reverted before commit** (`git checkout -- crates/layout/src/flow.rs`;
`git diff` empty; 0 dump references remain; the committed tree is
exactly r61 + this report).

First attempt produced 362 unique chunk keys vs the canonical 288 —
74 extra chunks, ALL with shift==0.0 (canonical: 0 with shift==0.0),
all LTR/non-bidi paragraphs (front-matter/appendix, mostly TNR 14,
pitch 20.970). Root cause: the original dump only fired where the
baseline-shift computation runs. Fix: gate the dump on the same
condition (`!pb.web && rp.bidi && first line without an inline
object`). Re-rendered SM thesis: **576 ANCHOR lines → 288 body chunks,
byte-identical PDF** (md5 `c5378ffb…`), keys identical to canonical,
v/shift/pitch/asc within 0.0005 (the canonical table's 3-decimal
rounding; mine are more precise), at_top/carry/keep_next/keep_lines/
prev_kind/sb/sa 0 mismatches, dy/anchor_err 0 mismatches >0.01 where
both matched — and mine matches 6 MORE chunks (dy None 43 vs 49).
Two cosmetic divergences, neither consumed by any pipeline script:
text is full/untrimmed in mine vs 50-char truncated + trimmed +
whitespace-collapsed in canonical; `notes` is `fit.notes.len()` in mine
vs canonical's value (mine+1 on 64 chunks — canonical apparently
counts the emit `notes` parameter). `anchor_analysis.py`'s empty-cells
crash (`min()` of an empty sequence) was guarded in both copies.

### 2.1 Pagination diverges: WC 99 pp vs Word 107 pp

| | Word 2013 | WordCraft r61 |
|---|---|---|
| pages | 107 | **99** |
| Tm baselines | 1758 | 1780 |
| pdftotext words / lines | 14,610 / 1637 | 13,319 / 1725 |

WC has MORE lines on FEWER pages (≈18.0 vs ≈16.4 lines/page) and
1,291 fewer words. The divergence is front-matter first: Word's
introduction chapter starts on **p23**, WC's on **p11** — WC compresses
the front matter 22 pp → 10 pp (−12), then runs 4 pp LONGER than Word
over body+appendix (+4), net −8.

**Diagnosed mechanism (front matter).** The TOC / lists are TABLES
following headings, and Word isolates each heading on its own page
before its table while WC flows heading + table continuously:
Word p8 = `الفهرس` alone (+ roman `v`); WC p8 = title + TOC entries.
Word p11 = `فهرس الجداول` alone (+ `viii`); WC p11 is already in TOC
entries. The headings carry `keepNext=True` and the tables carry
`cantSplit` + repeating header rows (`tblHeader`); there are NO
`w:br type="page"` breaks anywhere in the docx (0) — the 18 section
breaks are all `sectPr type=nextPage`, and the الفهرس break is NOT a
section break. The exact Word rule (keepNext-before-table +
cantSplit interaction) is not fully determined from the available
data — it needs a Word probe (blocked, §6). The body+appendix +4 pp
(WC less dense there) is not yet diagnosed; table row heights are the
prime suspect.

**Version-skew caveat.** The Word PDF's cover date reads
«يوليو 2020م»; the docx (and WC's render) says «يوليو 2026م». The
reference PDF predates a docx edit. The body content matches (the
alignment below confirms it line by line); the skew is confined to
the cover as far as the alignment can tell, but the PDF and docx are
not the same version — flag it, don't hide it.

**Consequence for the pipeline.** Per-page Tm matching is meaningless
when pagination diverges, so the planned `tm_match2.py` route was
abandoned and a global content alignment built instead (§4).

### 2.2 Phase model (a): CONFIRMED out-of-sample

`r46d_phase.py` on Word's own baselines (no WC involved): the SM
phase model **(83.5, 167.5) is the BEST fit for the second document
too — 1332/1394 = 95.55%** of body-area Word baselines, top of the 2D
scan (origin 70–100, T 160–175, 0.5 steps; next best 1331/1394).
Phase histogram: {0.00: 24, 0.02: 467, 0.05: 417, 0.07: 368, 0.10: 118}.
Jump 2 ∈ (418.13, 419.23] (SM: 418.53 ✓ inside); jump 3 ∈ (586.03,
586.18] (SM: 586.05 ✓ inside); jump 1 interval EMPTY/INVERTED
(polluted — pages starting mid-phase / table-heavy pages). The 62
residual mismatches (4.45%) are table-cell lines and other non-body
lines: on the matched body lines the phase fit is **846/846 = 100%**
(§5a). The same (83.5, 167.5) fits a different document best — a
strong out-of-sample confirmation of the phase model.

## 3. Step 2 method — global content alignment (`r46g_align.py`)

Because pagination diverges, WC lines were aligned to Word lines
GLOBALLY by content + order (the phase grid is page-independent, so
per-line n needs only the Word baseline of each WC line):

1. Word lines: exact Tm baselines (1758) + text from bbox rows. Each
   Tm baseline takes the bbox row with the largest yMin strictly below
   it within 48 pt; rows single-use. **Clustering fix:** bbox rows
   whose yMin differ by <5 pt are merged first — a lone diacritic
   (tanwin/shadda) sits ~4 pt below its line's main row and otherwise
   steals the mapping (Word p4: baseline 148.82 took the 1-word `ً`
   row at 134.1 instead of the 18-word row at 130.0, leaving blk21
   unmatchable).
2. WC lines: from the anchor dump (431 chunks → 1043 lines),
   baseline_k = v + shift + k·pitch, text from WC bbox rows within
   ±2.5 pt of the predicted ink top.
3. Two-phase sequential alignment on **character ratio** (normalised
   char string, spaces removed), not word-Dice: pdftotext splits the
   same Arabic word at different points on the two sides (WC
   `انتريسم` vs Word `انتريس م`), which broke word-Dice (true pairs
   0.21–0.75; a 1-word Word line "matched" anything containing it —
   first attempt: 49% aligned). Character ratio: true pairs ~1.0,
   random pairs 0.11–0.30. Phase 1 anchors LONG lines (chars ≥25,
   ratio ≥0.75, window 60; far search to +400 at ratio ≥0.97 when the
   near window fails — needed once, across the LTR English abstract +
   TOC tables, which have no WC body-chunk lines: Word idx 65→194).
   Phase 2 matches the rest only between neighbouring anchors.
4. **dy-consistency cleaning:** a true match has |dy| < ~0.5 pt
   (grid decisions ≤0.24 + anchor offset ~0.06). 45 matches with
   |dy|>1.0 were false (identical-text lines 6 pt away — the
   recommendations' repeated endings, dys +6.03/+5.91/+6.12 — and
   letter-spaced TOC fragments, dy −135/−141 for `المقدمة`/`تمهيد`);
   the pitch chain confirms it (false matches sit 33.6 pt apart, not
   39.785). Unmatched, pieces split at gaps.
5. Chunking for `r46e_build.py`: a WC chunk's matched lines are
   grouped into pieces by (Word page, contiguity); a piece starts at
   its first matched line, so `r46e_build`'s dys list never has an
   interior None (which would shift k indices). Each piece becomes one
   synthetic TM row with page = the WORD page of its first line (so
   `lines_above`, prev-chunk and table logic are all Word-side, and
   `r46e_build.py` runs UNCHANGED). 6 (page, block) collisions
   (two pieces of one block on one Word page) resolved by keeping the
   longer piece (9 lines dropped). `table_above_page` is False for
   every chunk (no ANCHOR-CELL dump — see §5 note on 20.97).

**Alignment audit:** 937/1043 WC body lines matched (89.8%); after
dy-cleaning 892 kept dys, median −0.030, range [−0.32, +0.24] —
exactly the expected range for true matches. 337 synthetic TM rows
(pieces) from 431 chunks; 94 chunks dropped (no matched line):
front-matter LTR/short chunks, the Quran verse (Uthmani text extracts
differently on the two sides, best ratio 0.447), the 9 single-line
20.97 headings (WC p11 introduction outline — their Word counterparts
are 12 pages away with no anchor in between), the 17 empty 20.142
chunks (image-only paragraphs, text=''), and 31/42 empty 30.502
chunks. Unmatched WC lines by pitch: 39.785: 25, 30.502: 32, 20.142:
17, 20.97: 9, 26.602: 1, 39.902: 1 (rest ≤7).

## 4. Step 2 results — the out-of-sample verdicts (`r46f_analyze.py`)

Built with `r46e_build.py` (combined port of the Round 37/38/39/43
chain, solved phase throughout; validated on SM inputs first:
275 chunks, 1088 lines, max |resid| 0.000016, v3.1 re-score 806/813
with the IDENTICAL 7 errors). Doc2: **337 chunks, 883 lines**;
dec {0:156, −1:87, +1:84, +2:10}; n {0:497, −1:242, +1:129, +2:10,
−2:5}; max |resid| 0.030 (1 non-grid line, p19 blk102 k0 — v=586.033,
0.017 below jump 3 at 586.05, a jump-boundary edge, not a refutation).

### (a) Phase model: 336/337 chunk first lines, 846/846 body baselines

Chunk-first-line phase accuracy under (83.5, 167.5): **336/337 =
99.70%** (SM: 269/269). The single miss is p19 blk102 (v=586.033,
pred φ=0.07, word φ=0.10, dec=+1) — the jump-3 boundary edge above.
Matched-body Word baselines: **846/846 = 100%**.

### (b) la gate vs is_cont gate: la WINS, 1–0, on the single disagreement

| cell | n | la-rule | is_cont-rule | disagreements |
|---|---|---|---|---|
| 39.785 dec=−1 | 363 | TP=201 FN=0 FP=0 | TP=201 FN=0 FP=0 | **0** |
| 39.785 dec=0 odd-k | 104 | TP=19 FN=0 FP=0 | TP=18 **FN=1** FP=0 | **1** |

The one disagreement is **blk217 p53 k3** (n=−1, vp=0.0247,
dvp=−0.0445, la=1, is_cont=1): a mid-page continuation (l0=7, 12-line
paragraph `للهواتف الذكية من أسرع أدوات المبيعات ال…`, dec=0) whose
4th line Word DROPS (off=−0.1200, resid 0.00003 — exact grid). The
la-rule fires (la≥1 & dvp<−0.04 & vp<0.095) and is right; the
is_cont-rule requires is_cont==0, so it misses a real drop.
**Verdict: the la gate is the right one; the is_cont gate is refuted
by one clean counterexample.** (Thin evidence — one line — but it is
a real disagreement resolved in la's favour, and the la-rule is
perfect on both cells on doc2.) Fresh-top chunks (la=0, is_cont=0):
40; continuation-at-top (la=0, is_cont=1): 30. Note v3.1 ALREADY uses
the la gate — this verdict confirms v3.1's existing choice and changes
nothing in the engine.

### (c) v3.1 per-line exactness on doc2: 515/546 = 94.32% (SM: 99.14%)

| | doc2 | SM thesis |
|---|---|---|
| r61 per-chunk (predict dec for every line) | 653/883 = 73.95% | 630/1089 = 57.9% |
| v3.1 non-first | **515/546 = 94.32%** | 806/813 = 99.14% |
| r61 first lines (dec == n) | 337/337 = 100% | r41b 255/275 = 92.7% |
| v3.1 projected total | 852/883 = 96.5% | 1061/1088 = 97.5% |
| v3.1 fixed vs r61 (non-first) / regressed | 202 / **3** | 292 / 2 |

v3.1's 31 errors decompose as **24 in the 26.6 pitch family
(pp19–24) + 4 missed 39.785 ceilings + 3 missed 39.902 ceilings**:

* **26.6 family (24 errors).** The error paragraphs are the
  "previous studies" summaries — BOLD, size 16, style None,
  keepNext=False, pitch 26.523/26.602, jc=both, texts `مشكلة الدراسة:…` /
  `هدف الدراسة:…` / `منهج الدراسة:…` / `أهم النتائج:…` /
  `الفرضية الأولى/الثانية/الثالثة:…` (Word pp19–24). 21 are 26.602
  misses (pitch_mod 0.082 → G5 never fires → v3.1=0, true ±1/−2);
  3 are 26.523: blk96 k1 and blk97 k1 are G5 FALSE POSITIVES
  (pitch_mod 0.003 → G5 fires at vp 0.147/0.114, true n=0), blk98 k1
  is a miss (true −1). On SM the 26.6 family is handled (7 chunks;
  non-first lines all correct except blk39 k1, the +2): SM's 26.523
  lines are non-bold body text where G5's vp>0.095 correctly predicts
  +1 (blk37/38, dec=+1), while doc2's G5 FPs are BOLD. **Lead:
  test "G5 AND NOT bold" on both documents (next round).** A 26.6
  rule fitted on doc2 alone cannot ship — it does not fix blk174/192
  and has no independent validation.
* **4 missed 39.785 ceilings** (v3.1=0, true +1): blk217 k11 p53
  (vp 0.1859, vmod 0.1159), blk237 k1 p62 (vp 0.2179, vmod 0.1179),
  blk310 k3 p81 (vp 0.2182, vmod 0.1182), blk410 k1 p105 (vp 0.2160,
  vmod 0.1160). All have vmod ≈ 0.116–0.118 and vp ≈ 0.19–0.22 —
  the same signature as SM's blk39 (+2). See (d): vmod>0.115 does not
  separate +1 from +2, so no rule ships off this.
* **3 missed 39.902 ceilings** (v3.1=0, true +1): blk314 k1 p83
  `جدول (9): المتوسطات الحسابية والانحرافات`, blk320 k1 p89
  `جدول (11): …`, blk340 k1 p96 `الفرضية الثالثة: …` — all bold,
  keepNext=True, la=0, l0=0, k=1, vp=0.0973, vmod=0.0773, phi=0.02
  (byte-identical features). Rule `bold & keepNext & la=0 & k==1`:
  doc2 TP=3 FP=0. But on SM there are ZERO such lines (untestable),
  and blk174/blk192 have keepNext=False, so it cannot ship and does
  not meet the ship gate. (The first two are table captions,
  keepNext-linked to their tables; the third is a hypothesis
  paragraph — the shared feature is keepNext + top-of-page, not
  captionhood.)
* The 3 v3.1 regressions vs r61 are blk96 k1 p19, blk117 k1 p21,
  blk137 k1 p23 (all ceilings where r61's dec was accidentally right).

### (d) ceil2 gate (vmod>0.115 → +2): REFUTED out-of-sample

Non-first +2 lines on doc2: **0**. The ceil2 gate (v3.1==+1 &
vmod>0.115) fires 6 times, **TP=0 FP=6** (all true +1). Cross-document
vmod>0.115 population: SM 76 lines (n: 0:63, 1:12, 2:1); doc2 47
lines (n: 0:25, 1:22, 2:0). The rule `vmod>0.115 & vp>0.17 → +1`:
SM TP=1 FP=19 (plus the blk39 +2), doc2 TP=6 FP=10. **vmod>0.115
marks neither +1 nor +2 reliably. C3 (v3.1 + ceil2) must NOT ship** —
on doc2 it would create 6 regressions for 0 fixes, and on SM its
single +2 (blk39) is outweighed by the 19 SM FPs of the neighbouring
rule. The 4 doc2 missed ceilings with vmod 0.116–0.118 are a
coincidence of small numbers.

### (e) First-line +2 headings reproduce on doc2: 10 chunks

dec=+2 first lines: p1 blk8/9/10 (cover student names, 30.592 bold),
p18 blk80 `ثانياً: الأهمية العملية:` (30.592 bold), blk85
`أهداف الدراسة:` (26.602 bold, Heading3), p19 blk93/95/103
(`الفرضية الرئيسية:` / `الفرضيات الفرعية:` / `الحدود الزمنية:…`,
30.592 bold), p20 blk106 `أولاً: دراسة البكري (2022):`, p23 blk133
`رابعاً: دراسة الشمري (2018):`. Same signature as SM's 6 unexplained
+2 first lines (bold headings, mostly 30.592). The +2 first-line
phenomenon is systematic, not an SM artifact; its mechanism is still
unknown (SM: pPr literally identical to +1 siblings — Round 42).
Next round: compare full pPr/style/spacing of +2 vs +1 headings on
BOTH documents.

### (f) 20.97 branch: untestable on doc2

Doc2's 9 pitch-20.970 chunks are all single-line headings (WC p11
introduction outline: `تمهيد`, `مشكلة الدراسة`, …) — all dropped by
the alignment (see §3) — and there are no 20.97 body lines. The
20.97 DROP branch (which consults `table_above_page`, False for every
doc2 chunk — no ANCHOR-CELL dump was implemented) therefore has no
doc2 test. The branch stands on its SM evidence (0 errors on
non-first lines) only.

## 5. Root cause per page (SM thesis, measured)

SSIM is r61 (fixes-round42/ssim300-comparison.csv); line errors are
from lines45 + v3.1 re-score. **Before/after: identical — no engine
change, no re-render, 0 pages regressed.** Page count stayed 100 pp.

| page | SSIM @150 / @300 | r61 line errors | v3.1 line errors | root cause (measured) |
|---|---|---|---|---|
| p91 | **0.9626** / 0.9707 (worst @150) | 3 | **0** | Not a grid error: all 3 r61 errors (blk251 k2/k3, blk253 k2 — 20.97, Table 11/Cronbach + Pearson) are fixed by v3.1. Residual is the Table 12 "(…)" font-substitution (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; digits exact) + table rendering. NO layout fix exists. |
| p87 | 0.9712 / **0.9643** (worst @300) | 4 | **0** | Table 7 page. All 4 r61 errors (blk235 k1/k2/k5/k6 — 20.97, dec=−1 → true 0) fixed by v3.1. Residual is table-cell rendering, not line decisions. |
| p88 | 0.9717 / 0.9661 | 3 | **0** | Table 8 page. All 3 r61 errors (blk238 k1/k2/k5, same pattern) fixed by v3.1. Same as p87. |
| p12 | 0.9723 / 0.9739 | 1 | **1** | blk39 k1 — the document's ONLY non-first +2 line (26.523, dec=+1, true +2, v3.1=+1): under-predicted by 1 grid step (0.12 pt). Rest of the gap is Chapter-1/front-matter rendering. |
| p78 | 0.9848 / 0.9837 | 4 | **1** | blk192 k1 — missed bold ceiling (30.592, vp 0.1598, la=12, dec=+1, true +1, v3.1=0): the v3.1 regression on this page. (blk192 k2, blk187 k2, blk189 k2/k3 are all fixed by v3.1.) r41b regressed p78 −0.0051 @150 / −0.0033 @300 — real at both resolutions, hence the revert. |
| p95 | 0.9809 / 0.9749 | 3 | **1** | blk279 k1 — missed ceiling (20.97, vp 0.2087, bold=False, la=22, dec=0, true +1, v3.1=0): the v3.1 regression on this page. (blk272 k1, blk274 k1 fixed by v3.1.) r41b −0.0023 @150 (artifact) / −0.0008 @300. |

Overall: **mean SSIM 0.9821 @150 / 0.9829 @300, median 0.9804,
min 0.9626 (p91); 100 pp, 100 ≥0.95, 99 ≥0.97, 1:1 alignment on all
100 pages; median |dx| 0.13 pt, |dy| 0.07 pt. Drift: none** — the
SM re-render with the dump is byte-identical to r61 (md5
`c5378ffb…`), and the reverted tree is exactly r61.

## 6. Ship decision, blockers, what remains

**Ship decision: measurement-only.** (1) Step 1: no clean discriminator
with a mechanism for the 4 missed ceilings. (2) Step 2: the la verdict
confirms v3.1's existing rule — no change. The 26.6 weakness and the
keepNext ceilings are real but do not meet the ship gate (fix blk174
AND blk192 with 0 regressions). (3) C3/ceil2 is refuted — do not ship.
The CURRENT ship rule (any page regressing >0.002 at 150-dpi SSIM ⇒
revert) is unchanged; the Round-42 proposed arbiter (Tm-exact +
300-dpi SSIM) is NOT adopted — no parent judgment was sought or given
this round.

**Blockers (unchanged):** probe34/probe40 Word runs remain blocked by
the runtime security flag on the guest PowerShell workflow (rounds
34–35) — they need the user's plain-words go-ahead naming that step,
sought separately. No VM work was attempted this round. The 2026-12-04
daily Command Center log-confirmation is STILL OUTSTANDING, held per
the no-report-between-rounds order.

**What remains / next step (Round 47 leads, in order):**
1. 26.6 pitch family: test "G5 AND NOT bold" on both documents
   (doc2's 26.523 G5 FPs are bold; SM's G5 TPs are non-bold), then a
   26.602 rule (pitch_mod 0.082 — G5 never fires) fitted on doc2 and
   checked for 0 regressions on SM's 7 chunks.
2. keepNext ceilings: `bold & keepNext & la=0 & k==1` (doc2 TP=3
   FP=0, SM untestable) — needs a third document (POM: TNR 14 body)
   or a probe to validate.
3. First-line +2 headings: compare full pPr/style/spacing of +2 vs
   +1 headings on BOTH documents (10 on doc2, 6 on SM).
4. The 4 missed ceilings: still inseparable on every feature set
   tried (layout, step, content, keep, next-line, neighbourhood).
   Next lead is a feature outside the current set or the blocked
   probe34/40 Word runs.
5. Doc2 pagination (99 vs 107): confirm the keepNext+cantSplit
   table-break mechanism with a Word probe (blocked); diagnose the
   body+appendix +4 pp (WC less dense — table row heights suspected).
6. Save round-trip (Phase 15) still unproven. blk76 sequential drop
   still needs the engine to predict k1=−1 first.

## Files changed

* `fixes-round46.md` (this report) + `fixes-round46/scripts/`
  (r46a/b/c, r46d_phase, r46e_build, r46f_analyze, r46g_align,
  tm_extract, tm_match2, anchor_analysis2, anchor_analysis_val +
  `.out` audit files). **No engine code changed; the temporary anchor
  dump in `crates/layout/src/flow.rs` was reverted before commit
  (tree = r61 + report). No scratch files committed (§35). No push
  (parent handles pushes).**
