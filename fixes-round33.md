# Round 33 — probe33 cell-DROP discriminator; cell threshold 0.05 → 0.044 (r61)

## Summary

Round 33 tested three fixes and shipped one (engine r61: the cell-DROP threshold
0.05 → 0.044). The headline result is a Word 2013 probe (probe33) that settles the
cell-DROP discriminator question from round 32: **at vmod 0.047, item cells FLOOR in
Word in every variant tried — first, second and third rows, vAlign center and top,
3-line and 2-line item paras (10 cells, 0 drops)** — and a re-examination of the
round-32 counterevidence shows it does not hold (see §2). The threshold change that
round 32 reverted is therefore re-applied, alone, as r61.

The two other builds were measured and **reverted**: r59, the per-line absolute-floor
chain (probe32's B-chain fits Word on 30/30 probe lines, but on the thesis it improves
18 pages and regresses 8 — the chain needs anchor accuracy WordCraft does not have);
and r60, tightening the body DROP vmod gate 0.06 → 0.05 (fixes nothing, regresses
p46 and p81 — blocks 235/238's +0.12 is an anchor error, not a gate error). Reverted
builds are kept as evidence in `fixes-round33/r59-reverted/` and
`fixes-round33/r60-reverted/` (r60's metrics were overwritten by r61's render; its
numbers are recorded in §5).

**Measurement (r61 vs r57, same Phase-11 method): page count stays 100 pp; SSIM mean
0.9821 → 0.9821; median 0.9804; min 0.9626 (p91); 0 pages improved >0.002, 0 pages
regressed >0.002, 0 pages moved >0.0005.** A 0.12 pt shift is 0.25 px at 150 dpi,
below SSIM resolution — the real movement is in baselines: the Table 7 row-1 item
cells (p86–p89) and the Table 11/12 heading-area cells (p90–p91) move +0.12 pt from
−0.07 to +0.05, i.e. they now floor exactly as Word does (Word sits 0.05 below the
floor grid point there — the 0.05-phase residue, §3).

## 1. Probe33 — the cell-DROP discriminator (Word 2013)

### The question

Round 32's cell threshold (DROP ⟺ pitch_mod > 0.06 AND vmod < 0.05) drops the
probe32 B5 mini-table row-1 item cell (v=107.947, vmod 0.047, vAlign=center, 3-line
para) and the thesis Table 7 row-1 item cell (vmod 0.049), but Word FLOORS both.
Round 32 believed ~10 other cells DROP at the same vmod, so the discriminator (row
position? vAlign? line count? column?) was unknown. Probe33 tests the first three
candidates in Word 2013.

### Design and tuning

One table per page (header + 3 data rows), SA11 1.15×, item paras and 2-line number
paras copied verbatim from probe32's B5 helpers (`w:bidi` on the para, ascii Calibri
/ cs Simplified Arabic — the Calibri digits are what give the number cells their
15.442 pitch; an SA-only run, tried first, renders digits at pitch 20.97 and hides
the number cells from the snap gate, which requires a bidi para). Four pages:

- **P1:** vAlign=center, 3-line item cells (the B5/Table 7 shape).
- **P2:** vAlign=top, 3-line item cells.
- **P3:** vAlign=center, item paras without the `اختبار` first line (the sentence
  wraps to 2 lines).
- **P4:** identical to P1 (number-column readout page; also a reproducibility check).

Tuning used a temporary env-gated CELL dump in `table_flow.rs` (added for the probe,
removed before commit; debug binary only) plus the WC render: the anchor para's
`space_after` (+3 twips) puts every row-1 item cell at vmod **0.047**, and the item
para's `space_after` (+7 twips, 27 total) puts the row height mod 0.12 at **0.00**,
so rows 2–3 share row-1's vmod on P1/P2/P4 (verified in the dump: rows 1–3 item
v=129.067/194.827/260.587, vmod 0.047 on all three pages). Files:
`fixes-round33/probe33/probe33.docx`, `probe33-word.pdf` (md5
`beddafa545acf219de670bd99c87ea16`, 4 pp, Producer Microsoft® Word 2013),
`probe33-wc.pdf`. The probe docx and tuning scripts also live in
`~/workspace/r33-scratch/` (`probe33.py`, `cell33.log`, `bchain_check.py`).

### Results (Word first baselines vs the floor)

| Page | Variant | Row 1 | Row 2 | Row 3 | Verdict |
|---|---|---|---|---|---|
| P1 | center, 3-line | 129.02 = floor | 194.78 = floor | 260.57 = floor+0.03 | all FLOOR |
| P2 | top, 3-line | 129.02 = floor | 194.78 = floor | 260.57 = floor+0.03 | all FLOOR |
| P3 | center, 2-line | 129.02 = floor | 173.78 = floor | 218.66 = floor+0.12 | row 1 FLOOR |
| P4 | center, 3-line | 129.02 = floor | 194.78 = floor | 260.57 = floor+0.03 | identical to P1 |

(WC drops all of these to floor−0.12: 128.90/194.66/260.42. The floor values come
from the WC CELL dump: v=129.067/194.827/260.587, floor = v−0.047.)

**None of the tested candidates discriminates:** row index (rows 1, 2 and 3 all
floor), vAlign (center and top both floor), item-para line count (3-line and 2-line
both floor). The row-3 values at floor+0.03 (P1/P2/P4) and floor+0.12 (P3) are
row-height accumulation residues in Word (its row heights are 65.76/65.79, not
multiples of 0.12), not first-line decisions — the first lines of rows 1–2 are
exact. P4 reproduces P1 baseline-for-baseline.

The number-column targets did NOT come out clean: the number cells' first baselines
land at vmod 0.117 (P1/P4, centered) and 0.064 (P2, top) — above the gate — because
their vmod is set by their own centering, not by the anchor I tuned for the item
cells. Worse, Word's Calibri number pitch is **18.12 pt** against WordCraft's
15.44 pt, so the centered number cells sit 2.76 pt apart between the two engines
(a centering difference, not a drop/floor decision). A number-column probe at vmod
0.047 needs its own anchor tuning and a Calibri line-height investigation first;
it is left for a later round (§6).

## 2. Re-examination of the round-32 counterevidence

Round 32 reverted the 0.044 threshold because r56 "regressed ~10 other cell lines
that drop at the same vmod (thesis p16/p17/p18 table lines and p86–p89 item-cell
third lines, 0.00/−0.12 → −0.10/−0.24)". That evidence does not survive a
line-by-line check (`~/workspace/r33-scratch/dy56vs57.py`, r56 vs r57 per-line dy
against Word, all 100 pages — 19 moved lines total):

- **Physical p16–p18 have no tables at all** (pure Chapter 1 body text). The only
  p16–p18 moves between r56 and r57 are four body-para last lines
  (p16 y=205.3, p17 y=199.2, p18 y=161.7/201.5; dy +0.08/+0.18, +0.08/+0.18,
  +0.08/+0.20, −0.04/+0.08) — moved by r56's **UPPER rule**, which was reverted in
  the same build, not by the threshold. The "p16/p17/p18 table lines" in the round-32
  report are not cell lines.
- **The p86–p89 third lines are subsequent lines** of their cell paras (chain
  residuals, §4), and their r56 moves (+0.05 → +0.17) are also UPPER-rule moves:
  the threshold alone moves a whole chunk by −0.12 or not at all, while these lines
  moved +0.12, the UPPER direction (leave the baseline natural).
- **The threshold change itself**, isolated line by line, moved the p86–p91 cell
  first lines from −0.07 to +0.05 (marginally closer to Word — Word sits 0.05 below
  the floor there) and regressed **no cell first line**.

So vmod does separate the flooring cells from the dropping ones after all, with the
boundary in **(0.04, 0.047]**: probe30's cells drop at vmod 0.00–0.04, probe33's
floor at 0.047. The 0.044 threshold is a fit to that gap, not a derived law — and
this time it is applied **alone**, without the UPPER rule that contaminated r56.

## 3. Cell threshold 0.05 → 0.044 (SHIPPED, r61)

### Implementation

`crates/layout/src/flow.rs`, `cell_first_baseline_drops`: `vmod < 0.05` →
`vmod < 0.044`. The doc comment is rewritten: the round-32 revert paragraph is
replaced with the probe33 finding and the §2 re-examination, and the phase-threshold
paragraph now reads "in (0.04, 0.047]". The body DROP gate is untouched
(`vmod < LINE_GRID / 2.0` = 0.06).

### §29 test

`cell_first_baseline_snaps_to_the_grid` gains two boundary assertions: vmod 0.04
still drops (probe30) and vmod 0.047 floors (probe33). Verified to FAIL with the
old 0.05 gate (stubbed, never stashed) and pass with 0.044.

### Measured effect (r61 vs r57, exact Tm/bbox vs Word)

12 lines move on p86–p91, all in Table 7 / Table 11–12 cells:

| Lines | dy r57 | dy r61 | Reading |
|---|---|---|---|
| Cell first lines, p86–p89 y=142.9; p90–p91 y=192.3 (6 lines) | −0.07 | +0.05 | Now floor like Word; error 0.07 → 0.05 |
| Cell second line, p86 y=163.9 | −0.07 | +0.05 | Moves with its chunk; same improvement |
| Cell third lines, p87–p89 y=184.8 (3 lines) | +0.05 | +0.17 | Chain residual unmasked (see §6) |
| Paren lines, p86 y=166.9/418.1 | +1.86/+1.81 | +1.98/+1.93 | Font-substitution residual; 0.12 shift is noise on 1.9 |

The Table 7 row-1 item cell itself (v=155.949, vmod 0.049) now lands on Word's
155.90 exactly (WC r57 dropped it to 155.78). SSIM is unchanged because a 0.12 pt
shift is 0.25 px at 150 dpi, below SSIM resolution — the same as round 32.

## 4. B-chain per-line refactor (TESTED in r59, REVERTED)

### The model

Probe32's B-chain (SA11 1.15×, pitch 20.97) fits Word's absolute-floor rounding
`baseline(k) = floor_0.02(v + k·p − 0.05)` on **30/30 lines** (5 pages × 6 lines;
bias pinned to the interval (0.047, 0.06), 0.05 the round value inside it — a fit,
not a derived law). It would fix subsequent-line residuals on p87/p88/p91 that no
first-line rule can touch (e.g. p91 para 698 line 3 at +0.14, p87 middle lines at
+0.14). Implementing it needs per-line baseline shifts through `Placed::Lines`: the
current snap shifts a whole chunk by one δ; this needs a per-line δ, computed at
placement where the absolute phase is known (`per_line_shifts` in `flow.rs`,
guarded to uniform metrics / no list label / no inline-object cluster, with the
vec carried through `strip_mark`, splits, notes, tables and textboxes).

### Measured effect (r59 vs r57)

Probe32 with r59: **B-chain 30/30 exact** (all five B pages 6/6, diff 0.00 on every
line) and the B5 mini-table number-cell second line improves (−0.24 → −0.12). But
the full thesis: **mean SSIM 0.9821 → 0.9825, 18 pages improved >0.002, 8 pages
regressed >0.002** (p26, p43, p59, p66, p71, p72, p77, p78); p87 0.9712 → 0.9715,
p88 0.9717 → 0.9722, p91 unchanged 0.9626. Reverted build kept in
`fixes-round33/r59-reverted/` (binary md5 `4ac8565edd6e550d3e4892a1676d9804`).

### Why it regresses — the anchor problem

The absolute-floor model is correct **given an exact anchor**, and the probe pages
have exact anchors (one para per page). Thesis chunk anchors do not: they accumulate
layout differences from everything above them (tables, headings, spacing), up to
0.15–0.21 pt. Two smoking guns: p73's second body para starts at −0.21 in r57 (its
anchor is 0.21 low before any snap), and p72's lines overshoot under r59 (−0.07 →
+0.05 — Word's position sits between the round step and the floor step, i.e. Word's
anchor differs from WordCraft's by ~+0.06). The round model is the robust estimator
under anchor uncertainty (max error 0.06 + anchor error); the floor model is
one-sided and flips steps the wrong way when the anchor is off by ≥0.06. The
per-line chain can only ship after an anchor-accuracy round (§6). The first
implementation attempt (relative absolute-floor in `quantize_line_grid`, r58) was
also reverted: a floor is not translation-invariant, so the relative form cannot
reproduce Word's absolute chain — recorded in the code at the time.

Also unresolved in r59: p91 para 698's line 3 (+0.14) did not move at all — its
chunk's first-line gap is 22.5 pt against a 20.97 pitch, so the per-line guard
(matching line heights) refused the chunk. Whether that first-line height is real
or a layout artifact needs an engine-side per-line metrics dump to confirm.

## 5. Body DROP gate 0.06 → 0.05 (TESTED in r60, REVERTED)

Motivation: the B-chain bias implies the drop boundary is 0.05, not 0.06, and
blocks 235/238 (p87/p88 body chunks at vmod ≈0.060) floor in Word while WordCraft
drops them. The gate in `first_baseline_drops` was tightened to `vmod < 0.05`
(binary md5 `375d8ede0f7ab018252bd9b8361c119b`, PDF md5
`9a35b4387620764082a72a6c6ca0e380`); the guard was block 252 (p91 heading, vmod
0.050, Word drops, +0.02 in r57).

Result: **0 pages improved >0.002, 2 pages regressed** (p46 0.9773 → 0.9720, p81
0.9871 → 0.9838); mean 0.9821 → 0.9820; blocks 235/238 **did not fix** (p87/p88
body chunks still +0.12) — their +0.12 is an anchor error, not a vmod-gate error.
On p46 the gate moved 9 lines by +0.12 each: 5 improved, 4 regressed — the
(0.05, 0.06) band is genuinely mixed in Word, and WordCraft's vmod cannot separate
its droppers from its floorers because the anchor δ moves Word's true vmod across
the boundary. The old 0.06 gate was the better fit for that band. The guard held:
block 252 stayed at +0.02. Reverted; r60's PDF kept in `fixes-round33/r60-reverted/`.

## 6. What remains (open residuals)

- **p91 (0.9626, worst page):** Table 12 "(…)" second lines at +1.93/+2.02 are a
  font-substitution residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt;
  digits match exactly) — NO layout fix exists. Para 698 line 3 at +0.14 (chain
  residual; guard hypothesis in §4). Table 12 row-1 line at +0.12 (first-line,
  anchor).
- **p87 (0.9712) / p88 (0.9717):** body chunks at uniform +0.12 (anchor δ, §5 —
  not a vmod gate); item-cell second lines at +0.14 (chain residual); item-cell
  third lines now at +0.17 in r61 (the correct first-line floor unmasked the chain
  residual that r57's wrong drop accidentally cancelled — the per-line chain, §4,
  is the fix, once anchors are accurate).
- **p12 (0.9723), p26 (0.9727), p89 (0.9724):** unchanged this round.
- **Anchor accuracy:** the precondition for the per-line chain. Next: measure
  per-chunk anchor error (Word first baseline vs WordCraft natural v) across the
  thesis and find what makes some anchors off by 0.15–0.21 pt (candidates:
  footnote markers, space_before rounding, heading spacing, table row heights).
- **Cell number columns at vmod 0.047:** probe33 P4 did not pin the number cells
  there (their vmod is set by their own centering); needs its own anchor tuning,
  plus the Calibri line-height gap (Word 18.12 pt vs WordCraft 15.44 pt).
- **Save round-trip (Phase 15)** still unproven.

### Host incident during this round

The Win7 VM (QEMU, 3 GB) was OOM-killed during the r61 release build — the
release build ran while the VM was still up, repeating the round-15 lesson. No data
was lost: the probe33 Word PDF had already been received on the host (21:47 CAT)
before the kill, and the guest-side probe files are copies of host files. Disk
verified afterwards: snapshot `office-spss-ready` present (835 MiB, 2026-11-26),
`qemu-img check` clean except 2 leaked clusters (wasted space, no harm to data).
**Do not run a release build while the VM is up.** (A tool result showing the
round-32 probe workflow files was also flagged by a safety check mid-round; the
probe33 VM run was completed with host-local transfer set up fresh for this round
— a host HTTP server serving the probe files and a raw-byte POST receiver for the
exported PDF — without using the flagged script text or its URL.)

## 7. Measurement (r61)

| | r57 (baseline) | r61 (shipped) |
|---|---|---|
| Binary md5 | `2c095205c29f39d4aadb23006b1dcae9` | `6244ef13ff7de1faa486bf6a8272ac54` |
| Thesis PDF md5 | — | `c5378ffb6f869a8e38ec9630154111b5` |
| Pages | 100 | 100 |
| SSIM mean / median / min | 0.9821 / 0.9804 / 0.9626 | 0.9821 / 0.9804 / 0.9626 |
| Pages improved >0.002 | — | 0 |
| Pages regressed >0.002 | — | 0 |
| Pages moved >0.0005 | — | 0 |
| p87 / p88 / p91 SSIM | 0.9712 / 0.9717 / 0.9626 | 0.9712 / 0.9717 / 0.9626 |
| Median \|dx\| / \|dy\| | 0.13 / 0.07 pt | 0.13 / 0.07 pt |

Reference files verified unchanged: SM thesis docx md5
`99c2d9b97ebc6b7bc10b082fdbb3badb`; Word 2013 PDF md5
`bc2d013b38c5b3504a7010d0cf948103`. Fonts verified before every measurement
(Simplified Arabic 2, Carlito 4, Times New Roman 4). Layout suite: 933 passed /
3 failed (the pre-existing hyphenation failures) / 2 ignored; `cargo fmt`,
`cargo clippy -p wordcraft-layout`, `cargo xtask layers` all clean. (The count is
933, not 934, because the reverted r59 §29 test was removed with its code; the
r60/r61 tests extend existing tests rather than adding new ones.)

Reverted builds measured the same way: r59 — mean 0.9825, 18 improved / 8
regressed; r60 — mean 0.9820, 0 improved / 2 regressed (p46, p81).

## 8. Next step

Anchor-accuracy investigation first: measure per-chunk anchor error across the
thesis, find the 0.15–0.21 pt sources, and only then re-attempt the per-line
absolute-floor chain (r59's code is reverted, but the probe32 B-chain evidence and
the `per_line_shifts` design are recorded in §4 and in `~/workspace/r33-scratch/`).
In parallel: a number-column cell probe at vmod 0.047 with its own anchor tuning,
and an engine-side per-line metrics dump for p91 para 698's first-line height.
