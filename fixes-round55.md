# Round 55: causal mechanism hunt for the 1.15× ceil (docx XML line spacing); the 12 misses across 6 pitch families; blk191/192 minimal pair deep-dive with exact inputs — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no variant built, no
SSIM re-measurement needed (no engine file touched, no build run — all
SSIM numbers are the r48 r62 baselines by construction).** All three steps
of this round end without a shippable fix:

1. **Line-spacing XML — NO causal mechanism exists.** The 30.592 family is
   XML-uniform: all 25 paragraphs carry NO `w:spacing` element at all
   (no direct line/lineRule/before/after, pStyle None, no
   contextualSpacing) and inherit the line spacing from the document
   defaults. The step-ups (23) and the floors (1 multi-line + 1 caught)
   are byte-identical in the XML, and the engine-computed pitch/asc/desc
   are identical to 6 decimals (30.591797 / 18.875 / 7.726562). The
   spacing *condition* is strictly worse than the pitch *value* as a
   predictor (single + docDefaults-inherited: 25/35 TP at FP_D 13, vs
   single + pitch 30.592: 23/35 TP at FP 0). The 1.15× ceil has no XML
   cause; the R54 lead stays banked, not shipped.
2. **The 12 misses do NOT form a second clean family.** (a) Restricted
   hunt (12 + 523 within-family comparators, line-spacing variable
   added): no single and no pair separates — best pairs 8/12 TP at
   FP ≥ 112. (b) Position is a clean negative in the other direction:
   0/12 misses are first-on-page, at_top, immediately before a table,
   or after a table (page==1 catches only the 2 cover-page +2s, FP 1).
   (c) The 12 do NOT all fail the same R1 leg: 6 both-legs-fail, 2
   v02-only, 1 ph-only, 3 drop-band-blocked (both legs pass, but the
   drop band routes R1 to 0) — and unblocking the band would flip 82
   in-band floors to +1.
3. **blk191/blk192 deep-dive with exact inputs — NO separator.** All 30
   exact first-baseline features are identical except the decision
   inputs themselves (v/vmod/ph), derived drift quantities, content,
   and position counters. Neither chunk is within 1e-4 of a phase
   boundary (nearest 13.06 pt / 78.98 pt) or of the T=0.066 threshold.
   Every pair-separator candidate (21 tested, incl. the suggestive
   ph-signal: blk192's three lines all sit ph > T while blk191's all
   sit ph < T), evaluated as a supplementary branch where R1 predicts
   0, brings new FP_DE ≥ 2 (mostly ≥ 14) for ≤ 3 new TP — the
   ph-signal does not generalise. The pair is recorded as the sharpest
   known obstacle to any threshold CEIL branch.

No host incident this round: fonts verified present before measuring
(Simplified Arabic 2, Carlito 4, Times New Roman 4, Arial 4);
PyMuPDF + scikit-image present (no re-render was needed); VM confirmed
DOWN (`pgrep qemu` empty) and never booted; no build was run (none
needed); `git status -- crates/` empty at round end.

## 1. Line-spacing XML hunt (`r55a_linespacing.py` → `r55a.out`, `r55a_joint.json`)

Join: raw `w:spacing` (direct pPr) + style-chain + docDefaults, per
body-paragraph index (same indexing as `r47docx.load_docx`: index among
`w:body` children), joined to the R54 612-chunk joint table by
(doc, block). 0/612 blocks missing from the raw parse in either doc.
Cohorts as in R54 (A 16, B 19, C 129, D 302, E 146).

### 1.1 Document-level spacing facts (new)

| | SM (thesis-final-v3-gridfix.docx) | doc2 (marketing-thesis-final.docx) |
|---|---|---|
| docDefaults `w:pPrDefault/w:spacing` | after=160, **line=278, lineRule=auto** | after=200, **line=276, lineRule=auto** |
| Normal style spacing | after=200, **line=276, lineRule=auto** | *no spacing element at all* |
| Heading1/2/3 spacing | line=278, auto | Heading2/3: line=240, auto |
| Title / Footer / FootnoteText / Header | line=240, auto | line=240, auto |

Two document facts worth banking. (i) **SM is internally inconsistent:
its docDefaults say line=278 while its Normal style says line=276.**
276/240 = 1.15 exactly (Word's default multiple); 278/240 = 1.1583.
The measured pitch is 30.592 = 26.602 × 1.15 exactly, so Word applies
the 1.15 multiple, NOT the docDefaults 278 (which would give 30.808).
(ii) In doc2, Normal carries no spacing at all, so style-None
paragraphs resolve to docDefaults 276 — the same 1.15 multiple, reached
by a different path. The engine computes pitch_ex = 30.591797 in both
documents, i.e. it too applies the 1.15 multiple and ignores the
276-vs-278 distinction.

### 1.2 Q(a): do the 30.592 paragraphs carry an explicit line spacing? NO

All 25 rows of the 30.592 family — A 13, B 10, C 1, D 1 — are
identical: `raw_line=None, raw_lineRule=None, pstyle=None,
line_src=docDefaults, raw_before=None, raw_after=None,
contextualSpacing=False`, features `line_tw=None, lineRule=None`.
Resolved line differs only by document (SM 278, doc2 276), and both
values occur in A and in B, so the resolved value separates nothing.
The 30.592 paragraphs carry NO line spacing in the XML; they inherit
the default. By contrast the 26.602 family DOES carry explicit spacing
in the XML: 27/35 direct `line=240, lineRule=auto` (25 doc2 + 2 SM) and
8/35 via style Heading3 (doc2, line=240) — all resolved 240/auto.
So the XML *does* distinguish the two families (inherited default vs
direct 1.0×), but within the 30.592 family it distinguishes nothing:
the step-ups and the floor are the same paragraph XML.

### 1.3 Q(b): does the style hierarchy differ? NO

Every 30.592 paragraph is pStyle None in both documents. There is no
style override anywhere in the family — no Heading style, no direct
override, no contextualSpacing. keepNext (A 3/13, B 3/10 True), jc
(both 10/13 A, 9/10 B; None 3 A, 1 B), first_sz (32 = 16 pt, all 25),
at_top (3 B True), first_on_page (1 A, 4 B True), next/prev type (all
`p`) — every one of these overlaps across A/B/C/D within the family.

### 1.4 Q(c): does the engine-computed pitch separate them? NO

`pitch_ex` is a single distinct value, 30.591797, for A+B (n=23), C
(n=1) and D (n=1) alike; `asc_ex` 18.875 and `desc_ex` 7.726562 likewise
identical across all three groups. The Breaker's pitch before
quantisation is the same number for the step-ups and the floor — the
nominal 1.15 multiple is not the variable; the *decision* is.

### 1.5 The spacing variable is strictly worse than the pitch value

| predicate | TP_AB/35 | FP_C | FP_D | FP_E |
|---|---|---|---|---|
| single AND pitch == 30.592 (R54 lead, rechecked) | 23 | 0 | 0 | 0 |
| single AND line from docDefaults | 25 | 3 | 13 | 1 |
| single AND no direct line spacing | 27 | 4 | 18 | 1 |
| single AND bold AND no direct line | 26 | 2 | 15 | 1 |
| single AND resolved line == 276 | 15 | 17 | 18 | 1 |
| single AND line NOT direct/style | 25 | 3 | 13 | 1 |

The extra TP of the spacing predicates comes from the 30.502 family
(regular SA16 × 1.15, also docDefaults-inherited: 1 B + 12 C + 7 D)
and the 20.970 B row — i.e. the spacing condition fires on other
1.15× families whose members mostly floor. The signal is carried by
the pitch value (bold SA16 at 30.592), not by the spacing condition.
**The 1.15× ceil has no causal mechanism in the docx XML.** The R54
lead stays banked: a fitted pitch threshold on n=25, not a rule.

Per-family raw-spacing cross-tabs (counts by cohort), for the record:

- 30.592 (n=25): all (None, None, docDefaults) — A 13, B 10, C 1, D 1.
- 26.602 (n=35): direct 240/auto — A 2, C 14, D 11; style Heading3
  (240) — A 1, B 1, C 1, D 5.
- 39.902 (n=154): all direct 360/auto — B 3, C 68, D 78, E 5.
- 39.785 (n=266): direct 360/auto — B 2, D 143, E 120; one direct
  240/auto D.
- 30.502 (n=20): all (None, None, docDefaults) — B 1, C 12, D 7.
- 20.970 (n=50): direct 276/auto — C 1, D 26, E 15; docDefaults —
  B 1, D 6, E 1.
- 53.047 (n=10): all direct 480/auto — B 1, C 9.

## 2. The 12 misses (`r55b_misses.py` → `r55b.out`)

Correction to the task's shorthand, verified in code: the "12 misses"
are the A+B step-ups NOT caught by the R54 lead (35 − 23 = 12), not
the B-only remainder (19 − 10 = 9). Per family: 26.602: 4 (A 3 + B 1),
39.902: 3, 39.785: 2, 30.502: 1, 20.970: 1, 53.047: 1 — matching R54
§1.8 exactly. The 12 are SM blk4, blk10 (p1), blk35 (p12), blk108
(p25), blk194 (p78), blk259 (p92); doc2 blk31 (p5), blk85 (p18),
blk99 (p19), blk169 (p28), blk394 (p103), blk425 (p106).

Per-family confusion matrices (family n, A/B/C/D/E, misses):

| pitch | n | A | B | C | D | E | misses |
|---|---|---|---|---|---|---|---|
| 20.970 | 50 | 0 | 1 | 1 | 32 | 16 | 1 |
| 26.602 | 35 | 3 | 1 | 15 | 16 | 0 | 4 |
| 30.502 | 20 | 0 | 1 | 12 | 7 | 0 | 1 |
| 39.785 | 266 | 0 | 2 | 0 | 144 | 120 | 2 |
| 39.902 | 154 | 0 | 3 | 68 | 78 | 5 | 3 |
| 53.047 | 10 | 0 | 1 | 9 | 0 | 0 | 1 |

### 2.1 (a) Restricted hunt — no second clean family

Singles on the 12 vs the 523 within-family comparators (C+D+E at the
same pitches), line-spacing variable included: best single is
`ph > 0.05` (9/12 at FP 269) and `single_line` (11/12 at FP 223);
`raw_line None` 4/12 at FP 32; `line_src docDefaults` 2/12 at FP 26;
`resolved 278` 2/12 at FP 15; `heading_style` 4/12 at FP 16;
`dy0 ≤ −0.08` (SM only) 6/12 at FP 34. Pairs over 25 predicates: **no
pair with TP ≥ 6 and FP = 0**; best pairs are `single_line AND ph >
0.05` (8/12, FP 112), `bold AND single_line` (8/12, FP 161),
`single_line AND jc=both` (8/12, FP 163). The 12 do not resolve into
a second clean family — they are scattered across the same feature
space as their comparators.

### 2.2 (b) Document position — clean negative

| predicate | TP/12 | FP within-family/523 |
|---|---|---|
| next chunk is a table (immediately before a table) | 0 | 18 |
| first chunk on its page | 0 | 151 |
| at_top | 0 | 134 |
| previous chunk is a table | 0 | 9 |
| table above on page | 0 | 16 |
| lines_since_table == 0 | 0 | 7 |
| lines_since_table ≤ 2 | 0 | 11 |
| page == 1 | 2 | 1 |

Not one of the 12 misses sits at a page top, first on its page,
immediately before a table, or immediately after a table. The only
position signal is page==1 (the 2 SM cover-page +2s, blk4/blk10, FP
1) — the same cover-page enrichment R54 found (5/16 +2s on p1), still
not separable (the other 10 misses are mid-document). Position does
not form a second family; it rules the 12 out of every positional
explanation tried.

### 2.3 (c) R1 legs separately — the 12 fail four different ways

| miss | pitch | v02 | ph | leg pattern |
|---|---|---|---|---|
| SM blk259 | 20.970 | 0.1072 ✓ | 0.0772 ✓ | **drop-band-blocked** |
| D2 blk85 | 26.602 | 0.0062 ✗ | 0.0762 ✓ | v02-only fails |
| D2 blk99 | 26.602 | 0.0642 ✗ | 0.0142 ✗ | both fail |
| SM blk4 | 26.602 | 0.0885 ✓ | 0.0585 ✗ | ph-only fails |
| SM blk10 | 26.602 | 0.0584 ✗ | 0.0984 ✓ | v02-only fails |
| SM blk194 | 30.502 | 0.0155 ✗ | 0.0555 ✗ | both fail |
| D2 blk394 | 39.785 | 0.0769 ✓ | 0.1169 ✓ | **drop-band-blocked** |
| D2 blk425 | 39.785 | 0.0788 ✓ | 0.1188 ✓ | **drop-band-blocked** |
| SM blk35 | 39.902 | 0.0373 ✗ | 0.0373 ✗ | both fail |
| SM blk108 | 39.902 | 0.0373 ✗ | 0.0373 ✗ | both fail |
| D2 blk169 | 39.902 | 0.022 ✗ | 0.062 ✗ | both fail |
| D2 blk31 | 53.047 | 0.0123 ✗ | 0.0523 ✗ | both fail |

Fail-pattern counts: both-fail 6, v02-only-fail 2, ph-only-fail 1,
drop-band-blocked 3. **The 12 do not all fail the same leg** — there
is no single-leg repair. The 3 drop-band-blocked misses are a distinct
failure mode worth naming precisely: both ceiling legs pass, but
`bands() AND allow_drop` routes R1 into the drop branch, which returns
0 (not −1, since both values exceed T). The band is load-bearing in
the other direction: in-band, both-legs-pass rows number 88 (D 82,
E 3, B 3) — unblocking the band for both-pass chunks would flip 82
floors (and 3 drops) to +1. Contrast with caught +1s (C leg patterns:
both 53, v02-only 28, ph-only 48) and floors (D: both 93, neither 116,
ph-only 44, v02-only 49): every leg pattern occurs in every cohort.
No leg-level repair exists.

R1's current error profile on the 612, for the record: 29 false
positives on D+E (all 28 FP_D are out-of-band either-leg fires; 0
in-band FP_D — the drop-band gate never fires +1 on a floor) and 20
missed A+B, i.e. 49 decision errors.

## 3. blk191/192 minimal pair deep-dive (`r55c_pair.py`, `r55c_sep.py`, `r55c_gated.py`)

Exact inputs: `features45.json` (anchor dump, f32, 9 decimals) +
`r55a_joint.json`. SM blk191 (p78, dec=0, R1 predicts +1 — the
inseparable R1 FP) vs blk192 (p78, dec=+1, R1-caught). Both: pitch
30.592, bold SA16, jc=both, sb=sa=0, line None, keepNext False, pStyle
None, 3 lines, 4 runs, first word 'الحدود', single_line False.

### 3.1 (a) All exact first-baseline features side by side

Identical (the full list): pitch_ex 30.591796875, asc_ex 18.875,
desc_ex 7.7265625, all pitch/asc/desc mods (32- and 64-bit),
bold_ex True, first_bold True, first_sz 32, size_ex 16.0, jc both,
keepNext/keepLines/widowControl False, line_tw/lineRule None, pstyle
None, sb/sa 0.0, single_line_para False, n_lines_chunk 3, n_lines_tm
3, n_lines_anchor 4, para_n_runs 4, para_lines_all 3, is_heading
False, centered False, at_top False, allow_drop True, drop_fires
False, first_class arabic, line1_nwords 13, line1 first word
'الحدود' (reversed 'دودحلا' in the dump), l0 0, l1 3, is_first_chunk
True, is_last_chunk_of_para True, prev/next type `p`, prev_bold True,
prev/next sb/sa 0.0, gap_since_table None, lines_since_table None.

Differing — and only these: v_ex (405.572265625 vs 507.16796875),
vmod/vmod02/vmod_ex/vmod02_ex (0.0423/0.0723 vs 0.0980/0.0280),
ph/phi/phi_ex (0.05 vs 0.07), word_phase_first (0.05 vs 0.07),
top_mod (0.0573 vs 0.0130), shift (−0.072 vs −0.028), woff0 (−0.042
vs +0.022), resid (+0.00027 vs −0.00002), gap (9.99998 vs 9.82001),
gap_mod (0.0400 vs 0.1000), h (314.741 vs 416.337), la_ex (9 vs 12),
lines_above / n_lines_before (9 vs 12), lines_since_jump (4 vs 2),
n_trans_before (1 vs 2), trans_prev_dist (4 vs 2), trans_next_dist
(1 vs 3), prev_dec (1 vs 0), prev_vmod (0.0100 vs 0.0420),
prev_nlines (2 vs 4), prev_keepNext (True vs False), next_dec (1 vs
2), next_vmod (0.0980 vs 0.0237), next_phi (0.07 vs 0.10),
next_dy0 (−0.05 vs −0.32), next_dy_jump (+0.016 vs −0.374),
next_nlines (3 vs 1), cur_dy/dy0 (−0.03 vs −0.05), and the derived
later-line quantities in §3.2. Content: first line 'الحدود الزمانية…'
vs 'الحدود المكانية…'; line1_has_digit True vs False; line1_ink_desc
7.70868 vs 11.34888 (the ink height 26.54 vs 30.18 — a descender in
blk192's first line, content, not a rule input).

In short: **the two chunks are identical in every formatting,
spacing, style and layout input; they differ only in where they sit
(v/vmod/ph) and in what follows/precedes them.** Any threshold CEIL
branch sees blk191 as "v02 0.0723 > T, ph 0.0423 < T" and blk192 as
"v02 0.0280 < T, ph 0.0980 > T" — the two legs fire in opposite
directions on the pair, so no single-leg threshold and no AND/OR
combination of the two legs separates them: either-leg fires on both
(191 via v02, 192 via ph), ph-only fires on 192 but misses 22 other
A+B step-ups (§3.3), both-legs fires on neither.

### 3.2 (b) Second- and third-line metrics

| | blk191 | blk192 |
|---|---|---|
| dys | [−0.03, −0.058, −0.066] | [−0.05, −0.058, +0.054] |
| dy0 / dy1 / dy2 | −0.03 / −0.058 / −0.066 | −0.05 / −0.058 / +0.054 |
| drift / slope | −0.036 / −0.018 | +0.104 / +0.052 |
| step12 / step23 | −0.028 / −0.008 | −0.008 / **+0.112** |
| maxdev | 0.036 | 0.104 |
| later_mean_minus_dy0 | −0.032 | +0.048 |

Per-line phased values (v + k·pitch): blk191 lines ph 0.0423, 0.0141,
0.0059 — all below T, vmod02 descending 0.0723 → 0.0641 → 0.0559
(Word sits progressively further below WC down the chunk). blk192
lines ph 0.0980, 0.0898, 0.0816 — **all three above T**, vmod02
0.0280 → 0.0198 → 0.0116. The third line is the sharpest within-chunk
contrast: blk192's step23 = +0.112 (≈ one full grid step up between
lines 2 and 3) vs blk191's −0.008 (flat). Word treats blk192's whole
chunk as "high" and blk191's whole chunk as "low" — the difference is
visible on every line, not only the first. But these are outcome
quantities (later-line dys depend on the first-line decision), so
they diagnose the pair; they cannot be branch inputs without
circularity — and §3.3 shows they do not generalise anyway.

### 3.3 (c) Following chunk and accumulated phase error along p78

p78 chunks in order (blk187–194): decisions 1, 1, 0, 1, **0 (191)**,
**1 (192)**, 2 (193), 1 (194). The following chunk blk193 ('أخلاقيات
البحث') is itself a +2 (dec=2, dy0 −0.32, v_ex 608.763672) — the
third +2 on the page's tail; the preceding chunk blk190 is dec=+1
(dy0 −0.15). Accumulated phase error at the pair: cum_dy 0.09 (191)
vs 0.07 (192); cum_intra −0.040 vs −0.076; cum_abs_intra 0.172 vs
0.208; drift_since_jump −0.022 vs +0.008; lines_since_jump 4 vs 2.
No accumulated-error threshold separates them either (both cum_dy
within 0.02 of each other; the page's cum_dy swings −0.20…+0.24
across its 8 chunks). The pair sits mid-page in a run of 30.592
chunks (blk188, 190, 191, 192, 193 all pitch 30.592; blk187/189/194
are 30.502) — i.e. the page is a near-uniform 1.15× bold sequence in
which Word steps some chunks up and others not, with no input
difference between the two neighbours.

### 3.4 (d) Grid-phase boundary distance — neither is near a boundary

| | blk191 | blk192 |
|---|---|---|
| v_ex | 405.572265625 | 507.167968750 |
| grid_phase | 0.05 | 0.07 |
| dist to B1 251.1 / B2 418.63 / B3 586.15 | 154.47 / **13.06** / 180.58 | 256.07 / 88.54 / **78.98** |
| dist to nearest 0.12 grid line | 0.042266 | 0.022031 |
| \|v02 − 0.066\| | 0.006266 | 0.038031 |
| \|ph − 0.066\| | 0.023734 | 0.031969 |

Neither chunk is within 1e-4 of a phase boundary (nearest: blk191
13.06 pt from B2; blk192 78.98 pt from B3) nor within 1e-4 of the
T=0.066 threshold (nearest: blk191's v02, 0.0063 away — 63× the
1e-4 tolerance, and 2× the 0.003 pt resolution limit of the old
3-decimal decision data). **No boundary effect explains the pair.**
The exact inputs confirm the R42 conclusion with 9-decimal inputs:
the pair differs only in vmod/ph, and the two legs disagree on it.

### 3.5 Every pair separator fails on the full 612

21 candidates that are TRUE on blk192 and FALSE on blk191, each
evaluated as a supplementary branch (fires only where R1 predicts 0
— the only fires that would change anything):

| candidate | new TP_AB/35 | new FP_D | new FP_E | FP_DE |
|---|---|---|---|---|
| ph > T | 3 | 122 | 3 | 125 |
| ph > T AND v02 ≤ T | 0 | 40 | 0 | 40 |
| ALL lines ph > T | 2 | 27 | 0 | 27 |
| step23 > 0.05 | 0 | 24 | 1 | 25 |
| dy2 > 0 | 0 | 36 | 4 | 40 |
| drift > 0 | 0 | 21 | 0 | 21 |
| later_mean_minus_dy0 > 0 | 0 | 30 | 0 | 30 |
| next_dec == 2 | 3 | 3 | 1 | 4 |
| line1_ink_desc > 9.5 | 0 | 2 | 0 | 2 |
| la_ex ≥ 12 | 2 | 14 | 3 | 17 |
| cum_intra < −0.058 | 1 | 18 | 0 | 18 |
| top_mod < 0.03 | 3 | 14 | 0 | 14 |
| single AND pitch30.592 (R54 lead, for contrast) | 11 | 0 | 0 | **0** |

The closest pair-derived candidates are useless: `line1_ink_desc >
9.5` brings FP_DE 2 for 0 new TP (it is a content accident — a
descender in blk192's first line); `next_dec == 2` brings FP_DE 4
for 3 new TP. The suggestive ph-signal is the most instructive
failure: `ph > T AND v02 ≤ T` — the exact leg combination the pair
exhibits — adds **0 new TP and 40 new FP**. And the leg-separated
R1 table shows why: ph-only (with the drop-band gate) catches 10/35
A+B at FP_D 15 vs either-leg 15/35 at FP_D 28 — dropping the v02
leg trades 5 TP for 13 fewer FP_D, and ph-only misses 22 A+B
including 8 of the 10 B misses the 30.592 lead catches. The v02 leg
is load-bearing (R53 §3.1, confirmed again here); the ph leg alone
is not the true signal. **No separator exists for blk191/blk192 on
any tested exact feature. The pair stands as the sharpest known
obstacle to any threshold CEIL branch** — any future CEIL proposal
must state what it does with this pair, and the answer cannot be a
threshold on vmod, ph, drift, later-line dys, content, neighbours,
or accumulated phase error.

## 4. Root cause per worst page (updated with Round 55 evidence)

- **p91 (0.9632, worst).** Unchanged. Gap = paren-font residual
  (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — NO layout
  fix exists) + CEIL cells + phase-gate over-fire cells. New this
  round: the R54 lead fires on pp 1, 18–24, 77–78 only — nothing on
  p91, so p91's CEIL cells are not 30.592-family and the lead would
  not move p91 at all.
- **p87/88/89 (0.9735/0.9740/0.9756).** First lines land exactly;
  the 481.87–565.75 true-drop block is missed by the fixed gate
  (r63 caught it: +0.005). New this round: the 3 drop-band-blocked
  misses show the drop band itself swallows true ceils — but the
  band is load-bearing (88 in-band both-pass rows: 82 floors), so
  there is no unblocking fix. The gate has no known separator.
- **p12 (0.9723).** dec=+1 CEIL lines blk35/37/38/39. blk35 remains
  unreachable — confirmed a third time: both R1 legs fail
  (v02 = ph = 0.0373), it is one of the 6 both-fail misses, and the
  39.902 family (3 misses vs 68 C + 78 D + 5 E) has no separating
  predicate (best within-family pair 8/12 TP at FP ≥ 112, §2.1).
- **p78 (0.9848).** blk191/192 now fully characterised with exact
  9-decimal inputs (§3): identical in every formatting/spacing/style
  input; differ only in vmod/ph (legs fire in opposite directions),
  derived drift, content and neighbours; neither near a phase
  boundary (13.06 / 78.98 pt); 21 pair separators tested, all fail
  with FP_DE ≥ 2. Sharpest known obstacle to any threshold CEIL
  branch — recorded, not solved.
- **p95 (0.9809).** blk272 lost true DROP. Unchanged.
- **p7 (0.9782).** TOC cells; the 1 true phase-scale CEIL (tbl25
  r21) has no separating feature (Round 53 §3.3). Unchanged.

## 5. SSIM / page count — unchanged by construction

No engine change was made, no variant was built, no build was run
and no re-render was produced: the on-disk release binary is the
Round 53 r62 binary, untouched (`git status -- crates/` empty), and
the r62 reference render stands (md5
`8a88b64936fab55df1294d2c7207666b`, 100 pp). Overall mean **0.9822
@150 dpi / 0.9829 @300 dpi**, min 0.9632 (p91), median 0.9804;
page count **100 pp**; **0 pages regressed** (no change); drift
0.0000.

## 6. What remains / next step

1. **probe51ceil Word run** (separate coordinator + user's fresh
   plain-words confirmation — NOT this round's scope). Still the
   remaining discriminator: its low-zone cells directly test the
   over-fire region, and the R54 lead (single-line + pitch 30.592)
   is a low-vmod CEIL claim whose only evidence is 25 thesis/doc2
   paragraphs with byte-identical XML — a Word probe is the only
   way to learn whether the 1.15× ceil is structural or a
   fitted-threshold artefact. Readout `r51k_ceil_readout.py` is
   smoke-tested.
2. **R54 lead banked, still unshipped: single-line AND pitch_mod >
   0.10** (≡ pitch 30.592, 1.15× default pitch) — 23/35 TP, 0 FP on
   C+D+E; would fix 10 B first lines (plus SM blk186 0→+1, still
   short of its +2) with 0 new decision-data errors. This round
   proves it has no causal mechanism in the docx XML (all 25
   paragraphs carry no spacing element; the spacing condition is
   strictly worse than the pitch value) and no engine-computed
   variable separates the step-ups from the floor. It ships only
   if the probe51ceil Word run gives it a mechanism, or if a parent
   judgment call accepts it as a fitted rule despite the missing
   mechanism — it must not ship silently on the threshold alone.
3. **blk191/blk192 minimal pair** (p78) — now the sharpest *proven*
   obstacle: 9-decimal exact inputs, 21 separators tested, all
   fail. Any future CEIL proposal must state what it does with
   this pair.
4. **New document fact banked:** SM's docDefaults line=278 vs its
   Normal style line=276 (doc2: docDefaults 276, Normal has no
   spacing). Word applies the 1.15 multiple (pitch 30.592), not the
   docDefaults 278 (which would give 30.808) — the engine agrees
   (pitch_ex 30.591797 in both docs). If a future round touches
   line-spacing resolution, this inconsistency is the test case.
5. **R1 error profile on the 612, banked:** 29 FP on D+E (28 FP_D,
   all out-of-band either-leg fires; 0 in-band FP_D) + 20 missed
   A+B = 49 decision errors. The drop-band gate never fires +1 on
   a floor; the either-leg's v02 arm is the FP source and is also
   load-bearing (ph-only loses 5 TP).
6. Standing open items unchanged: number-cell pitch (Word EXACTLY
   18.00 pt vs WC 15.48); probe34c/n/d and probe34e Word runs
   (separate coordinator); probe34n verdict needs majority ≥7/12;
   LTR FULL RULE banked (259/313, 82.7% Tm-exact, not 0-error);
   v3.1b banked; the 2026-12-04 Command Center log-confirmation
   still outstanding (held per the no-report-between-rounds order).

## Appendix: files

- Report: `fixes-round55.md` (this file). Log entry prepended to
  `FIDELITY-LOG.md`.
- Scratch (not committed): `~/workspace/r55-scratch/` —
  `r55a_linespacing.py` / `r55a.out` (raw XML spacing + style
  hierarchy + docDefaults per cohort; pitch_ex identity check;
  spacing-predicate scoring) / `r55a_check.py` (26.602 style-row
  verification, 30.592 pPr uniformity) / `r55a_joint.json`
  (612-chunk joint table + raw line-spacing fields);
  `r55b_misses.py` / `r55b.out` (the 12 misses: per-family confusion
  matrices, position tests, R1 leg separation, restricted
  single/pair scan, in-band breakdown);
  `r55c_pair.py` / `r55c.out` (blk191/192 exact-feature side-by-side,
  2nd/3rd-line metrics, p78 order + cum error, boundary distances,
  midpoint separator scan) / `r55c_sep.py` / `r55c_sep.out`
  (leg-separated R1 tables, proper pair-separator test) /
  `r55c_gated.py` / `r55c_gated.out` (pair separators as supplementary
  branches, gated on R1 predicting 0).
- No engine files changed; no tests added (measurement-only round —
  nothing to §29-test; the §29 rule needs a fix to test); no
  scratch files committed (§35); no push to GitHub (parent handles
  pushes); this round booted nothing and attempted no guest work.
- Reference md5s verified unchanged at round end: SM docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb` (282,659 B); SM Word PDF
  `bc2d013b38c5b3504a7010d0cf948103` (100 pp); doc2 docx
  `50d2bb09274900857530c5032d95f87f`; r62 reference render
  `8a88b64936fab55df1294d2c7207666b` (100 pp).
