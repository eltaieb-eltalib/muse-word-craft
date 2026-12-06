# Round 34 — Anchor-accuracy investigation (Tm-exact measurement; probe34 built, Word run blocked)

Date: 2026-12-06. Engine state: **r61 (commit `de92185`), unchanged — no engine
fix shipped in this round.** SSIM mean **0.9821**, median 0.9804, min 0.9626 (p91);
100 pp; 0 pages improved, 0 pages regressed (nothing was changed). The round's
work is a measurement investigation plus a built probe whose Word run is blocked
(see §7); the Win7 VM is left running for the parent to continue it.

Reference files verified unchanged: thesis docx md5
`99c2d9b97ebc6b7bc10b082fdbb3badb`; Word PDF md5
`bc2d013b38c5b3504a7010d0cf948103`. Fonts verified present before measuring
(Simplified Arabic 2, Carlito 4, Times New Roman 4).

## 1. Exact Tm baselines replace yMin (the measurement upgrade)

All prior rounds measured line positions with `pdftotext -bbox` yMin (ink top).
That is contaminated whenever a line contains a glyph whose ink box differs
between engines — notably `(` / `)` (Word Arial `(` ascends 12.31 pt vs
Liberation Sans 10.32 pt). New tool `~/workspace/r34-scratch/tm_extract.py`
(minimal PDF reader: page tree walk, FlateDecode, `Tm` operators) extracts
exact text baselines from both PDFs: Word writes `1 0 0 1 x y Tm` (bottom-based);
Krilla writes `1 0 0 -1 x y Tm` after a `1 0 0 -1 0 792 cm` flip (already
top-based). `tm_match.py` re-matches every body chunk's WC rendered baselines
(`v+shift+k·pitch`, exact layout values) to the nearest Word Tm baseline
(≤0.8 pt): **275/288 body chunks matched** (yMin matched 260).

Consequences, all measured:
- Exact-vs-yMin anchor error differs by median **+0.042 pt** (max 0.053) — the
  yMin anchor errors were systematically ~0.04 low. Exact anchor error:
  median |err| 0.058, p90 0.120, max 0.276; 167/275 > 0.05, 58 > 0.10, 9 > 0.15.
- Exact within-chunk drift |dy_last − dy_first| ≥ 0.06 in **71/159** chunks
  (yMin said 24/198): per-line dy oscillates ±0.06–0.08 with ~2-line period
  plus a slow downward trend — the signature of Word's baselines sitting on a
  0.12 grid while WC's sit on a uniform pitch from its own anchor.
- **p91 para 698 (block 251) line 3 is NOT +0.14.** Exact Tm: its six Word
  baselines are 251.21, 272.21, 293.09, 314.09, 335.09, 356.09; WC renders
  251.18, 272.18, 293.18, 314.06, 335.06, 356.06 — dys −0.03, −0.03, +0.09,
  −0.03, −0.03, −0.03. Round 33's "+0.14 chain residual" was a yMin artifact
  (line 3 contains `(`). The chain-residual diagnosis for para 698 is withdrawn;
  p91's real body issue is block 253's anchor (+0.11 exact) and the Table 12
  paren substitution (unchanged).

## 2. Bold first-line offset: exactly +0.12 (three independent comparisons)

Clean page-top first chunks (l0=0, at_top, sb=0; 25 chunks, exact Tm) give
deterministic per-class anchor errors (identical repeats within class):

| pitch | class | exact anchor_err | n |
|---|---|---|---|
| 39.785 | SA16 regular 1.5× | +0.075 | 3 |
| 39.902 | SA16 bold 1.5× | −0.045 | 9 |
| 30.502 | SA16 regular 1.15× | −0.045 | 1 |
| 30.592 | SA16 bold 1.15× | −0.165 | 1 |
| 20.970 | SA11 regular 1.15× | +0.057 | 3 |
| 21.032 | SA11 bold 1.15× | −0.063 | 8 |

**Bold − regular = −0.120 in anchor error (i.e. Word's bold first baseline sits
exactly one 0.12 grid step above regular's) in all three size/spacing
comparisons.** Font metrics (fontTools): bold and regular share the ascent
(SA16 18.875, SA11 12.977); the pitch difference comes from the descent
(bold 7.727 vs regular 7.648 at 16 pt). The heading pattern confirms it is a
first-line effect, not a height error: a 1-line bold heading sits ~0.10–0.19
below its expected anchor and the FOLLOWING body paragraph recovers +0.10
(blocks 114→115, 116→117, 122→123, 136→137, 141→142, 147/151/153/155/160/164).

Mechanism hypothesis (unproven, needs probe34 §A): the bold descent remainder
(7.727 mod 0.12 = 0.047) falls just below the DROP band's lower edge (0.05) in
`first_baseline_drops`, so bold first lines FLOOR where regular ones DROP —
one grid step. The regular base itself (−0.085 / +0.035 / −0.067 in Word
offset − asc, by class) has no clean fit yet to leading, pitch mod, desc,
twip rounding or grid quantization (all tried and rejected); Word's first-line
offsets are all ≡ 0.07 (mod 0.12), i.e. grid-quantized, but which grid point a
class takes is not yet derived. **No bold fix was applied** — applying a bare
+0.12 to bold chunks would overshoot them by ~0.09 in absolute terms without
the regular base, and a whole-chunk shift would move lines 2+ that Word leaves
on the grid. Probe34 §A is designed to settle drop-vs-floor per class.

## 3. Grid phase: variable per chunk, with +0.02/+0.03 jumps every ~4 lines

Word baselines are ≡ 0.02 / 0.05 / 0.07 / 0.10 (mod 0.12) — four phases, varying
between chunks on the same page (p1 has all four) and *within* chunks: 89/275
chunks change phase mid-chunk, always monotonically non-decreasing
(0.02 → 0.05 → 0.07 → 0.10), 158 jumps total (+0.02 ×49, +0.03 ×109), mostly
at line indices 1, 5, 9, 13 (every 4 lines). Word's steps are multiples of 0.12
in ~80% of cases, +0.02/+0.03 otherwise. Word's mean pitch ≈ WC's pitch +0.005
(regression over all matched lines: +0.0048 at 39.785, +0.0060 at 20.970) —
the jumps ARE the pitch difference, distributed as discrete corrections.
Probe32's B-pages are all phase 0.02 (their anchors were exact and page-top);
the thesis is not. The phase does not correlate with WC's v, page, pitch,
font, or (in a weak test) line content. `w:docGrid w:linePitch="360"` (18 pt)
is identical in both documents — not the source. No correlation with the
document-grid lines was found ((W−72) mod 18 is spread).

**Consequence for the per-line chain (task 2): the absolute-floor model
(r59, `floor_0.02(v + k·p − 0.05)` on the fixed {0.02+0.12m} grid) fits only
59/159 thesis chunks within 0.03 (Test A); the relative round-half-down model
fits 65/159 (Test B). Neither can reproduce the phase jumps or the variable
phase. Re-applying r59 document-wide would reproduce r59's 18-improved /
8-regressed result. The chain is BLOCKED on the phase-jump mechanism, not
just on anchor accuracy — no chain re-attempt was made in this round.**

## 4. Root causes per worst page (exact Tm)

- **p91 (0.9626):** Table 12 "(…)" second lines are a font-substitution
  measurement artifact in yMin terms, but a real rendering quirk in Tm terms:
  WC draws single-glyph fallback runs (the `(` glyph, id 0x52) at shifted
  baselines — +1.18 pt on block 251 lines 3/5, +3.33 pt on line 6 — while Word
  draws them on the line baseline. Body: block 253 anchor +0.11 exact (its
  three lines at +0.12/+0.12/+0.12 in the old yMin table are a uniform anchor
  error, not a chain residual); block 251's lines are within ±0.09.
- **p87 (0.9712) / p88 (0.9717):** body chunks at uniform +0.12 = anchor error
  (Table 7 row-1 item cell vmod 0.049 floors in Word; the cell rule from r61
  already handles it). The p87/p88 body chunks' first lines sit on the
  0.07-phase grid while WC snaps to 0.02 — a phase mismatch, not a vmod gate.
- **p77 (worst mean |anchor_err| 0.189), p78 (0.141), p1 (0.123), p12 (0.136):**
  Ch3-start (blocks 180–187) and cover blocks carry the largest anchor errors
  (blk 186 "أداة البحث" −0.30 yMin / −0.28 exact; blk 4 "بحث بعنوان:" −0.28;
  blk 182 "منهجية البحث" −0.26). Cover blocks jump −0.35/+0.25/−0.27 between
  consecutive chunks — the cover is a special case (large fonts, pitches
  26.602/33.252/59.854).
- Footnotes are NOT an anchor-error source (notes=1 chunks median |err| 0.037
  vs 0.082 for notes=0). keep_next=true chunks are worse (0.090 vs 0.048) but
  confounded with headings. Error grows down the page (first chunk on a page
  median 0.036 vs later chunks 0.073).

## 5. Other findings

- **WC paren-run baseline quirk** (§4, p91): single-glyph fallback runs are
  placed +1.18/+3.33 pt below the line baseline in the WC PDF. Recorded, not
  fixed — the placing code path was not traced in this round.
- **10 pt Latin line-height and table row-top quantization:** still open,
  untouched (no probe-derived fix applied blindly, per the task).
- **Temporary ANCHOR/ANCHOR-CELL dump** (env-gated `WORDCRAFT_ANCHOR_DUMP`,
  `flow.rs` `emit` + `table_flow.rs` `place`) was used for all measurements and
  **reverted before this report** — the tree is clean at r61 (`de92185`).
  Dump output preserved in `~/workspace/r34-scratch/anchor.log`
  (576 ANCHOR + 976 ANCHOR-CELL raw lines → 288 body + 488 cell chunks after
  dedupe). The debug render is byte-identical to r61 (md5
  `c5378ffb6f869a8e38ec9630154111b5`, 100 pp).
- Measurement scripts: `~/workspace/r34-scratch/` — `tm_extract.py` (exact Tm
  baselines), `tm_match.py` (exact dy/anchor_err/drift), `anchor_analysis.py`
  (yMin matcher, superseded for line positions), `correlate.py`,
  `decompose.py`, `chain.py`, `probe34.py`, `host_transfer34.py`,
  `export34.ps1`, `probe34-wc.pdf` + `probe34-wc.log` (WC render + dump).

## 6. probe34 (built, WC-rendered, Word run pending)

`~/workspace/r34-scratch/probe34.docx` (33 content pages + 1 trailing blank),
WC render `probe34-wc.pdf` (34 pp). Page map in `probe34-pages.json`.

- **§A — bold first-line offset (24 pp):** 6 classes (SA16 reg/bold × 1.5/1.15;
  SA11 reg/bold × 1.15) × anchor sweep (preceding 1-line 'تمهيد', space_after
  0/2/4/6 twips). WC vmods: SA16 0.105/0.085/0.065/0.045; SA11
  0.087/0.067/0.047/0.027 — the after=6 pages reach the DROP zone (regular
  SA16 1.5× drops, bold floors; regular SA11 drops, bold floors). Bold runs
  set both `w:b` and `w:bCs`, as in the thesis. Readout: Word's first baseline
  vs WC's natural v per class → offset + drop/floor per vmod.
- **§B — number cells (6 pp):** probe33 P1 table shape (vAlign=center, 3-line
  items, 2-line numbers, item_after=27), anchor_after swept 0–5 twips. WC
  number-cell vmods span 0.017–0.118 across pages (p23 lands 0.047–0.048 in
  WC's model); Word's Calibri pitch (18.12 vs WC 15.44) shifts Word's vmod,
  so the sweep BRACKETS the floor/drop boundary instead of pinning one vmod.
- **§C — Calibri pitch (3 pp):** pure-Latin Calibri paras, 11 pt 1.0× / 11 pt
  1.15× / 10 pt 1.0×, page-top, 6 lines. WC: 11 pt 1.15× pitch 15.442
  (asc 10.474, desc 2.954); 11 pt 1.0× pitch 13.428; 10 pt 1.0× pitch 12.955
  (first line) then 12.207.

## 7. Blocked step — Word run of probe34 (needs parent decision)

The probe is built and WC-rendered; the Win7 VM is booted from
`office-spss-ready` and waiting (QEMU PID 22605, VNC :1, control server on
127.0.0.1:8900, transfer server on 127.0.0.1:8000 serving `probe34.docx` and
`export34.ps1` from `~/workspace/r34-scratch/`). The remaining guest steps are
the established probe33 workflow: download the two files in the guest
(`http://10.0.2.2:8000/probe34.docx`, `.../export34.ps1`), run the export
script in Word 2013, receive `probe34-word.pdf` on the transfer server.
**That guest-side step was not executed in this round: a runtime security
check flagged the tool result that echoed the guest PowerShell commands, and
the step requires the parent's go-ahead.** No file was downloaded into the
guest, no script was run, no Word PDF was produced. The parent can either run
those guest steps itself (same commands as probe33, with `probe34` in place of
`probe33`) or re-authorize this agent to do so.

## 8. What remains / next step

1. Run probe34 in Word 2013 (§7), measure with `tm_extract.py` +
   a probe34 readout script: bold drop/floor + offset per class (§A), number
   cell floor/drop boundary (§B), Calibri pitch (§C).
2. If §A confirms the DROP-band desc-edge mechanism, fix `first_baseline_drops`
   (or the bold first-line offset) with the probe as evidence, one fix at a
   time, measuring after each; revert any regressing fix.
3. The per-line chain stays blocked until the phase-jump mechanism (§3) is
   understood — do not re-apply r59's absolute floor.
4. Trace the WC paren-run baseline quirk (§4) to its placing code path.
5. Then: release build (never while the VM is up), re-render thesis,
   re-measure with the Phase 11 method, verify 100 pp and no regressions.

Checks run: none of the repo checks were re-run in this round (no engine code
changed; the temporary dump was reverted and the tree is clean at `de92185`).
