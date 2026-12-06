# Round 53: row-top/accumulation hypothesis REFUTED; CEIL re-fit on the phase scale finds no clean branch — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no new variant built, no
SSIM re-measurement needed (the rebuilt r62 binary re-renders the thesis
byte-identically, so all SSIM numbers are the r48 r62 baselines by
construction).** The two hypotheses of this round both fail cleanly:

1. **Word-side row-top/accumulation variable** (the leading untested
   explanation for the phase-scale DROP over-fire at vmod_ph 0.01–0.02):
   REFUTED on thesis cells. No row-top variant beats the 54-error vmod_ph
   baseline; the best variant is 68, most are 92 ("never drop"). The
   twip-accumulation mechanism is refuted a priori (only 22% of Word row
   heights are twip multiples) and empirically (best twip-flavoured variant:
   92 errors). Probe eps is VOID (space-before placement artifact, §2.6).
2. **CEIL branch on the phase scale**: the (both/either) rule is unchanged
   by the (83.5)→(83.6) phase move (SM catch 56/64, FP 11 — the 1-FP
   difference from Round 48 is a float-wrap fix, not the phase); the
   phase-only variants are strictly worse; the banked G5 ceiling reproduces
   Round 47 exactly (SM non-bold 19/1, doc2 30/0); the union of the two
   best CEIL rules catches 57/64 with 11 FPs; heading-gated variants fail
   (best: 62/64 catch at 43 FPs). No CEIL branch is 0-error, so none ships.

New findings recorded (not fixes): (a) Word's row tops sit ON the phase
grid — an independent confirmation of the phase model; (b) WC places a
positive paragraph-spacing change as an inter-row gap while Word places
space-before inside the cell (found via the probe eps artifact — explains
probe row-2+ geometry, does NOT affect the thesis); (c) WC's last-row
row_h is systematically +0.50 pt over Word's border-to-border last-row
height — border bookkeeping, consistent with band_b.

Host incident mid-round: a VM replacement between the r62 render
verification and the final checks wiped `/usr/share/fonts` (all four
families) and all pip packages (`/usr/local/lib/python3.12/dist-packages`
empty — PyMuPDF and scikit-image gone). Fonts reinstalled from
`~/workspace/fonts/` (md5s verified) + `fc-cache`; pip packages
reinstalled (`pip3 install --break-system-packages pymupdf scikit-image`,
0.26.0). The r62 binary, the verified render and all scratch outputs are
in `~/workspace/` and survived intact.

## 1. r62 rebuild and verification

VM confirmed DOWN before building (`pgrep -x qemu-system-x86` exit 1,
`pgrep -x qemu-system-i386` exit 1, no win7/guest.py/server.py). Fonts
verified present at build time (Simplified Arabic 2, Carlito 4, Times New
Roman 4, Arial 4); scikit-image 0.26.0 present.

- Build: `cargo build --release -p wordcraft-cli`, exit 0, **15m 05s**
  (log `~/workspace/r53-scratch/build-r62.log`).
- Thesis re-render with the rebuilt binary:
  `md5 8a88b64936fab55df1294d2c7207666b` — **byte-identical to the r62
  reference render**, 100 pp.
- Reference md5s unchanged at round end: thesis-v3.docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb` (282,659 B); Word 2013 PDF
  `bc2d013b38c5b3504a7010d0cf948103` (100 pp); re-render
  `8a88b64936fab55df1294d2c7207666b`.

The on-disk release binary is now the true r62 binary (the r52 variant
from Round 52's reverted fix is gone). `git status --short -- crates/`
is empty — no engine file was touched this round.

## 2. Row-top/accumulation hypothesis — REFUTED

### 2.1 Extraction (`r53a_rowtops.py` → `r53a_rowtops.json`)

Word row-top borders were extracted from the Word PDF: table borders are
thin filled rects (~0.48 pt thick) sitting between cell shading rects; a
border's y0 marks the row boundary up to a constant offset that cancels in
diffs. 16 thesis table fragments (pp7–10, 81–84, 86–91, 93); border
counts matched `n_rows + 1` on every fragment (including the multi-table
pages p82 [tbl209/tbl214] and p91 [tbl250/tbl255], split on the large
y-gap).

Key correction: the anchor dump's `row_top` is the CELL CONTENT top (=
true row top + align_dy); true row top = `row_top − align_dy`. Verified
consistent across all 135 rows, 0 inconsistent. WC row height = the
dump's `row_h` field (the span to the next true top — the earlier
"row_h vs span" mismatch was a display artifact of the dump's own
row_top being content-top).

Word row heights vs WC `row_h`: middle rows match within 0.12 pt; the
LAST row of every table is systematically 0.41–0.57 pt shorter in Word
(§2.8).

### 2.2 eps_k — the accumulated row-top difference

eps_k = (Word border accumulation) − (WC true-top accumulation),
relative to the table-fragment top on that page. n=136 rows:
min −0.090, max +0.129, mean +0.0164; |eps|>0.025 on 88 rows, >0.05 on
40. **eps is essentially the phase difference between Word's
grid-snapped row tops and WC's row tops — not an independent rounding
accumulation**: eps values cluster at phase differences (0.00, ±0.02–0.03,
±0.04–0.05, ±0.07, +0.079, +0.089; 91 cells eps=0.00 exactly). Word row
heights are NOT twip-quantized: only 22% are twip multiples (within
0.011); 80/136 have mod-0.12 remainder 0.0 — row heights are mostly
multiples of the 0.12 pt grid.

The 1/2048-em variant is refuted a priori as a gate mechanism (0.0005 pt
is far too fine to flip a 0.02 gate).

### 2.3 Gate scans on 471 usable thesis cells (Word steps {0: 378, −1: 92, +1: 1})

| variant | best errors | at |
|---|---|---|
| **baseline vmod_ph** | **54** (T=0.01: 4 FP + 50 FN; T=0.02: 26 FP + 28 FN; T=0.044: 66 FP + 0 FN) | — |
| (a) vmod_a = (v + eps_k) mod 0.12 | 92 (T=0.005: 0 FP + 92 FN — "never drop"); at T=0.02: 135 (82 FP + 53 FN) | worse |
| (b) vmod_b = v + eps_k + dh/2 (center cells) | 104 (T=0.005) | worse |
| V1 row-top phase alone (all 16 phase subsets) | 92 (empty set) | worse |
| V2 offset-only (v − row_top_true) mod 0.12 | 92 | worse |
| V3 eps DIRECT (drop iff eps_k < T) | 96 (T=−0.05) | worse |
| V4 unwrapped sum (vmod_ph + eps_k) | 68 (T=0.00–0.044; 40 FP + 28 FN) | worse |
| V5 negated eps (v − eps_k) | 101 | worse |

Why (a) fails: eps is usually +0.05…+0.10, pushing bulk floors
(vmod_ph 0.05–0.11) over the 0.12 boundary into the sub-threshold zone
(82 new FPs at T=0.02) while pushing drops up. V6 (diagnostic): eps
would fix 22/26 baseline FPs and 19/28 FNs without the wrap, but breaks
82/352 floors via the wrap — net negative. V1: drops spread across all
4 row-top phases (67/14/8/3) vs floors (168/129/60/21) — row-top phase
separates nothing. V2: the offset takes only 3 values
(0.017/0.062/0.107); drops at all 3 (55/10/27), floors at all 3
(225/123/30).

Combined 537-cell baseline (thesis + probes, Round 52) reproduces
exactly: best 67 errors at T=0.02 (32 FP + 35 FN).

### 2.4 Constant-offset loophole — closed (`r53f_cscan.py`)

Scanning C ∈ [−0.06, +0.06] jointly with T, the best vmod_a is still
92 ("never drop"); per-fragment centred eps best 116. (The tm_diff=0
evidence already constrains C to a multiple of 0.12.)

### 2.5 Word row tops sit ON the phase grid (new structural confirmation)

Border phases computed as grid_phase(y) on the Word borders fall exactly
in the 0.02/0.05/0.07/0.10 bands — Word's row tops are grid-snapped by
the same phase model (ORIGIN 83.6, PERIOD 167.5, steps [0.03, 0.02,
0.03]). The phase model is therefore confirmed by an independent
observable (border geometry), not only by baselines. This also explains
why eps is a phase difference rather than a free variable: the row-top
hypothesis was testing a quantity the phase model already contains.

### 2.6 Probe eps is VOID — space-before placement difference (new finding)

`r53d_probe.py` extracted Word borders for all 28 probe tables
(probe30/30b/33/33b/34-B); border counts matched on all of them. But
eps came out ≈ −0.99 for 30 rows (p33/p34 rows 2–4) — a placement
artifact, not an accumulation:

- The probe33/probe34 docx rows 2–4 have cell-paragraph spacing
  `before=20` twips (1.00 pt), `after=27`, while row 1 has (0,0);
  probe30b tables have (0,0) everywhere.
- **WC places the positive spacing change as a 1-pt inter-row gap**
  (row-top accumulation +1.00 between row 1 and row 2; WC's rule is
  gap = max(0, before(N) − after(N−1)) — 1.00 pt in probes, 0 in the
  thesis where spacing is uniform 20/20).
- **Word places space-before inside the cell** (cell offset +1.00;
  verified on p33 tbl1 r2: Word's first-line offset is ~0.94–1.00 pt
  larger than WC's, while its row top is ~0.99 lower).
- The two placements cancel in the baseline (tm_diff = 0.0 for p33
  rows 1–3, p34 rows 2–3 modulo gate/phase effects), so the probe eps
  (−0.99) measures only half of a compensating pair. The vmod_a probe
  scan (14 errors vs 11 baseline) is based on a bogus eps and is
  invalid. p30 cells are clean (spacing 0,0; eps ≈ 0) and add nothing
  beyond the baseline. Probe baseline gate alone: 11 errors at
  T=0.04/0.044 (66 probe cells, steps {0: 36, −1: 21, +1: 9}).

The 9 probe CEILs are genuine phase-scale CEILs (a v+1.00 "correction"
was considered and rejected: Word_first ≈ wc_first net, since Word's
row top is ~1.00 lower AND its cell offset ~1.00 larger — they cancel;
a v+1.00 shift would contradict Word_first = wc_first).

**Recorded, not fixed:** the WC-vs-Word space-before placement
difference is a real WC layout behaviour. It does not affect the thesis
(uniform spacing) and does not explain the gate (net v difference ≈ 0).
It is out of this round's scope (gate/CEIL decision work); changing the
spacing placement could move many lines and needs its own round.

### 2.7 Last-row +0.50 pt bookkeeping (verified this round)

WC's last-row `row_h` is systematically +0.50 pt over Word's
border-to-border last-row height on every table (Likert r6: 65.91 vs
65.41; tbl255 r9: 23.97 vs 23.47; tbl264 r5: 23.97 vs 23.47; tbl27 r14,
tbl29 r7, tbl204/209/214/219/224, tbl243 r5, tbl250 r6: −0.41…−0.57).
The Word bottom border was verified directly in the PDF (p86 tbl231:
y0=447.5500, black fill, 0.480 thick, full-width segments — no other
rect nearby), so the difference is real, not an extraction artifact.
Interpretation: WC counts the bottom border thickness (~0.5 pt) inside
the last row's height; Word draws it below the row content. Benign
bookkeeping, consistent with band_b (which holds the bottom border
below the content, exactly as Word does). It does not move any baseline
(the Tm shows no +0.5 offset after tables), and it does not affect eps
(the last row's height enters no row's eps) or the vmod_b scan (its
dh inputs were correct as measured).

## 3. CEIL branch re-fit on the phase scale (`r53e_ceil.py`, `r53g_heading.py`)

Definitions: `bands(r)` = pitch_mod64 > 0.06 AND 0.01 < asc_mod64 < 0.08
AND 0.05 < desc_mod64 < 0.10. R1 = (both/either): DROP iff bands AND
allow_drop AND v02 < T AND ph < T; CEIL iff NOT bands AND (v02 > T OR
ph > T). ph recomputed with (83.6, 167.5); v02 = (v_ex − 0.02) % 0.12.
Two corrections made during the re-fit, both recorded: (i) `phased()`
had a float-wrap edge (exact grid multiples came back as 0.12 instead
of 0.00) — fixed; (ii) the first draft of the G5 re-score used chunk
`dec` as ground truth — the correct per-line ground truth is `n`
(Round 47's r47a scores on `X['n']==1`); the first draft's numbers
(SM non-bold TP=12 FP=8) were wrong and are withdrawn.

### 3.1 (both/either) — unchanged by the phase move

| doc | R1 T=0.066 (83.6) | Round 48 (83.5) |
|---|---|---|
| SM (275) | step-correct 243, ceil catch **56/64**, miss 8, **FP 11** | catch 56/64, FP 12 |
| doc2 (337) | step-correct 270, catch **73/84**, miss 11, **FP 33** | catch 73/84, FP 33 |
| POM (313) | step-correct 44, catch **14/14**, miss 0, **FP 198** | catch 14/14, FP 198 |

**0 first lines change ph under (83.5)→(83.6) on any of the three docs.**
The SM FP difference (12→11) is the float-wrap fix, not the phase:
two lines (blk77 p18, blk159 p59) had ph computed as 0.12 (artifact)
and are now 0.00. At T=0.07 SM is FP 10 with catch still 56; at
T=0.075 catch falls to 51. The rule is phase-invariant in practice, and
still not 0-error (8 misses + 11 FPs on SM; 198 FPs on POM — it must
still NOT be applied to LTR).

Phase-only variants are strictly worse:

| variant | SM | doc2 | POM |
|---|---|---|---|
| R2 phase-only CEIL (drop the v02 leg) | catch 45/64, FP 6, step-correct 235 | catch 56/84, FP 20 | catch 14/14, FP 137 |
| R3 phase-only both | step-correct 222 | step-correct 251 | step-correct 61 |

The v02 leg is load-bearing: blk37 (p12) is caught ONLY via
v02=0.080 (its ph=0.050 < T). Dropping the leg loses 11 SM catches and
17 doc2 catches to save 5/13 FPs.

p12 CEIL chunks (R1 T=0.066): blk37 ✓, blk38 ✓, blk39 ✓, **blk35 ✗**
(bold 39.902 caption, v02=ph=0.037 — below every threshold that does
not mass-FP). R2 catches blk38/39 only.

The 8 missed SM +1s (R1 T=0.066): blk35 p12 and blk108 p25 (both bold
39.902, v02=ph=0.037 — identical profile); blk180/181 p77, blk188/190
p78 (bold 30.592, vmod 0.001–0.047); blk194 p78 (30.502, not bold,
v02=0.015 ph=0.056); blk259 p92 (bands=True — the DROP branch shadows
the CEIL branch; pitch 20.970, bold, v02=0.107 ph=0.077). Lowering T
adds FPs without adding catches (T=0.06: FP 21, catch still 56) — the
misses are unreachable by any vmod threshold.

### 3.2 Banked G5 ceiling — reproduces Round 47 exactly

G5 = pitch_mod ≤ 0.0421 AND vp > 0.095 (vp = vmod + phi). Ground truth
per-line step `n`. Non-first lines:

| doc | non-bold TP/FP | bold fires (TP/FP) |
|---|---|---|
| SM (813) | **19/1** (FN 11) | 0 fires (FN 3) |
| doc2 (546) | **30/0** (FN 6) | 2 fires (0/2; FN 9) |

Identical to Round 47. G5 is phase-invariant in practice (0 first lines
change phi under (83.5)→(83.6); the stored (83.5) vp values stand, the
(83.6) change being confined to three 0.10-pt v-windows).

G5-formula applied to FIRST lines (p12 check): SM fires 23, TP=21
FP=2 FN=43 — catches blk37/38/39, misses blk35 (pitch_mod 0.0623 >
0.0421). **Union of R1-CEIL and G5-first-line on SM first lines:
TP=57/64, FP=11** — it adds exactly one catch (blk194) over R1 alone
at the same FP count. Still not 0-error (7 misses, 11 FPs).

### 3.3 Front-matter TOC CEILs — 1 true CEIL, no separator

Thesis TOC cells (tbl25/27/29): 57 cells, **1 true phase-scale CEIL**:
p7 tbl25 r21 c1 'المبحث الأول: التسويق عبر وس…' (vmod_ph 0.109, top,
1-line, col 1). The other 4 Round-51 "CEILs" are confirmed non-CEILs
on the phase scale (Word-floor/engine-drop disagreements). Comparator
cells sharing (top, 1-line, col 1): 52, steps {0: 46, −1: 5, +1: 1};
their vmod_ph values span 0.007–0.109 and **15 comparators have
vmod_ph > 0.09** — vmod_ph does not separate the CEIL (15 above 0.09,
1 ceils). No separating feature on (valign, n_lines, col, vmod_ph).

Probe CEILs (9): all col 0, center, 2–3 lines, vmod_ph 0.067–0.117,
pitch_mod 0.09 (8 p34 + 1 p33, all rows 2–4). Probe FLOORs with
pitch_mod>0.06 span vmod_ph 0.017–0.117 — complete overlap (floors sit
at 0.107 and 0.117 too); 16 FLOORs share (center, 3 lines) with 8 of
the 9 CEILs. No separating feature.

### 3.4 Heading-gated CEIL branches — fail

| candidate | SM | doc2 | POM |
|---|---|---|---|
| H1: R1 OR (non-bands AND is_heading) | TP 58/64, FP 16 | TP 73/84, FP 33 (no-op: is_heading unpopulated) | TP 14/14, FP 198 (no-op) |
| H2: R1 OR (non-bands AND bold AND pitch ∈ {39.902, 30.592, 30.502}) | TP 62/64, **FP 43** | TP 80/84, **FP 76** | TP 14/14, FP 198 |
| H3: R1 OR (non-bands AND is_heading AND bold) | TP 58/64, FP 16 | no-op | no-op |

Only 2 of the 8 R1 misses are headings (blk35 Heading3, blk108
Heading1); the other 6 are pstyle=None. H2 catches 6 more misses but
fires on 32 extra dec=0/dec=+2 lines (it would predict +1 where Word
does +2 on blk182/184/193). **No CEIL branch is 0-error on SM, so none
ships — the p12 regression cause (dec=+1 CEIL lines with no CEIL
branch) remains open.**

## 4. Root cause per worst page (updated with Round 53 evidence)

- **p91 (0.9632, worst).** Unchanged (no variant built). Gap = paren-font
  residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — NO
  layout fix exists) + CEIL cells (the tbl25 r21 case is the same
  phenomenon at the front) + phase-gate over-fire cells. The gate
  over-fire now has NO known separator on any tested variable (§2).
- **p87/88/89 (0.9735/0.9740/0.9756).** First lines land exactly; the
  481.87–565.75 true-drop block is missed by the fixed gate (r63 caught
  it: +0.005). The row-top/accumulation variable — the leading candidate
  for separating those true drops from the 75 false drops — is refuted
  (§2). The gate has no known separator.
- **p12 (0.9723).** dec=+1 CEIL lines blk35/37/38/39. R1 catches 3/4;
  blk35 is unreachable by R1, G5-first-line, and heading gates (bold
  39.902, vmod 0.037). No clean CEIL branch exists (§3).
- **p78 (0.9848).** blk191 inseparable R1 FP — it also appears in R1's
  FP list this round (dec=0, 30.592 bold); any CEIL branch that fires
  on its profile FPs here.
- **p95 (0.9809).** blk272 lost true DROP. Unchanged.
- **p7 (0.9782).** TOC cells; the 1 true phase-scale CEIL (tbl25 r21)
  has no separating feature (§3.3).

## 5. SSIM / page count — unchanged by construction

No engine change was made and no variant was built, so no SSIM
re-measurement was run: the rebuilt r62 binary re-renders the thesis
**byte-identically** to the r62 reference (md5
`8a88b64936fab55df1294d2c7207666b`), so every SSIM number is the r48 r62
baseline by construction. Overall mean **0.9822 @150 dpi / 0.9829 @300
dpi**, min 0.9632 (p91), median 0.9804; page count **100 pp** (verified
on the re-render); **0 pages regressed** (no change); drift 0.0000.

## 6. What remains / next step

1. **probe51ceil Word run** (separate coordinator + user's fresh
   plain-words confirmation — NOT this round's scope). Its low-zone
   cells directly test the over-fire region (vmod_ph 0.01–0.02) and are
   now MORE decision-relevant, since the row-top hypothesis is dead:
   the probe's structure × vmod-zone design is the remaining
   discriminator for the gate. WC predicts DROP on low, FLOOR on
   mid/high; readout `r51k_ceil_readout.py` is smoke-tested.
2. **The +2-heading problem and the CEIL misses share a shape** (bold
   headings at low vmod that step +1/+2 with no vmod separator; R1's
   FPs include dec=+2 lines blk4/10/182/184/193). A joint mechanism
   hunt for "headings step up" is the next analysis after the probe
   runs — the heading gate alone does not separate them (§3.4).
3. **Space-before placement difference** (§2.6): WC inter-row gap vs
   Word intra-cell offset. Real WC behaviour, thesis-unaffecting;
   needs its own round to decide whether (and where) to align it.
4. Standing open items unchanged: number-cell pitch (Word EXACTLY
   18.00 pt vs WC 15.48); probe34c/n/d and probe34e Word runs (separate
   coordinator); probe34n verdict needs majority ≥7/12; LTR FULL RULE
   banked (259/313, 82.7% Tm-exact, not 0-error); v3.1b banked; the
   2026-12-04 Command Center log-confirmation still outstanding (held
   per the no-report-between-rounds order).

## Appendix: files

- Report: `fixes-round53.md` (this file). Log entry prepended to
  `FIDELITY-LOG.md`.
- Scratch (not committed): `~/workspace/r53-scratch/` —
  `build-r62.log` (15m05s, exit 0); `sm-r53-r62.pdf` (r62 re-render,
  md5 `8a88b64936fab55df1294d2c7207666b`, 100 pp);
  `r53a_rowtops.py`/`r53a_rowtops.json` (Word border extraction, 16
  tables); `r53b_rowtop.py`/`r53b_cells.json` (eps_k + gate scans,
  471 thesis cells); `r53c_variants.py`/`r53c_cells.json` (V1–V6);
  `r53d_probe.py`/`r53d_probe_cells.json` (probe eps — VOID);
  `r53f_cscan.py` (constant-offset loophole); `r53e_ceil.py`/`r53e.out`
  ((both/either) + G5 + TOC CEILs); `r53g_heading.py`/`r53g.out`
  (heading gates).
- No engine files changed; no tests added (measurement-only round —
  nothing to §29-test); no scratch files committed (§35).
