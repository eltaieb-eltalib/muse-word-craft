# Round 35 — probe34 Word run still blocked; mark-baseline "quirk" traced to GPOS (no fix); readout ready

Date: 2026-12-06. Engine state: **r61 (commit `de92185`), unchanged — no engine
fix shipped in this round.** SSIM mean **0.9821**, median 0.9804, min 0.9626 (p91);
100 pp; 0 pages improved, 0 pages regressed (nothing was changed). The round's
work is (a) a second, still-blocked attempt at the probe34 Word run, (b) a
complete trace of round 34's finding 5 (the "paren-run baseline quirk") to its
code cause — which turns out to be correct GPOS mark attachment, applied
identically by Word 2013, so **no fix is needed and round 34's diagnosis is
withdrawn** — and (c) a ready probe34 readout script, smoke-tested, for the
moment the Word PDF arrives.

Reference files verified unchanged: thesis docx md5
`99c2d9b97ebc6b7bc10b082fdbb3badb` (`~/workspace/sm-purchase-analysis/thesis-final-v3.docx`);
Word PDF md5 `bc2d013b38c5b3504a7010d0cf948103`
(`~/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf`). Fonts verified
present before measuring (Simplified Arabic 2, Carlito 4, Times New Roman 4).
r61 binary present, md5 `6244ef13ff7de1faa486bf6a8272ac54`.

## 1. probe34 Word run — blocked again (needs user go-ahead via parent)

The task authorized the established probe33 guest workflow for probe34. The
Win7 VM was still up from round 34 (QEMU PID 22605, VNC :1, control server
127.0.0.1:8900, transfer server 127.0.0.1:8000 serving `probe34.docx` and
`export34.ps1` from `~/workspace/r34-scratch/` — both confirmed HTTP 200 from
the host). **The guest step was not executed: a runtime security check flagged
the tool result that echoed the guest PowerShell download commands
(`dl1.txt`/`dl2.txt` contents), and the notice forbids running the flagged
content or anything it names — including the `guest.py` driver — on the
agent's own authority.** Per the notice, the step needs the user to confirm
in plain words whether to go ahead; as a subagent this round reports the
block to the parent instead of circumventing it (re-implementing the same
commands in different words would be evading the guard). No file was
downloaded into the guest, no script was run, no `probe34-word.pdf` was
produced (confirmed absent). The VM is left running for the parent.

The exact step awaiting approval: run the established probe33 workflow for
probe34 — guest downloads `probe34.docx` + `export34.ps1` from the host
transfer server (`http://10.0.2.2:8000/`), runs the export script in Word 2013,
uploads `probe34-word.pdf` back to the host receiver. The files already exist
on disk; invoke them by path, do not re-emit their contents.

## 2. probe34 readout — ready (`~/workspace/r35-scratch/probe34_readout.py`)

Written and smoke-tested this round (WC render as both sides: every dy 0.00,
classifications consistent with the r61 rules). When `probe34-word.pdf`
lands in `~/workspace/r34-scratch/`, run it: it parses the WC ANCHOR /
ANCHOR-CELL dump (`probe34-wc.log`) and the exact Tm baselines of both PDFs
(`tm_extract.py`) and reports:

- **§A (p1–24):** per page — WC natural v, phased vmod (v − floor02(v), the
  quantity the DROP gate sees), WC rendered first (v+shift), Word first
  baseline, Word offset from natural (word_first − v), residual vs WC,
  Word pitch, and FLOOR/DROP/OTHER classification against the 0.02-phase
  grid (floor02(v) = largest x ≤ v with x ≡ 0.02 mod 0.12). Also reports both
  anchor-para baselines, so a page-top phase difference can be separated
  from the probe para's own decision.
- **§B (p25–30):** per cell (header/item/number, rows 1–3) — WC cell v,
  phased vmod, WC rendered first, nearest Word Tm baseline, dy, FLOOR/DROP
  classification.
- **§C (p31–33):** Word first baseline + per-step pitches vs WC's
  (13.428 / 15.442 / 12.955→12.207).

WC's own predictions (from the smoke run — what Word's verdict will be
judged against):

| class | after=0 | after=2 | after=4 | after=6 |
|---|---|---|---|---|
| A16-150 reg (vmod .105/.085/.065/.045) | FLOOR | FLOOR | FLOOR | **DROP** (111.98) |
| A16-150 bold (same vmods) | FLOOR | FLOOR | FLOOR | **FLOOR** (112.10) |
| A16-115 reg/bold | FLOOR | FLOOR | FLOOR | FLOOR (pitch gate: pitch_mod 0.022 < 0.06) |
| A11-115 reg (vmod .087/.067/.047/.027) | FLOOR | FLOOR | **DROP** (105.98) | **DROP** (106.10) |
| A11-115 bold (same vmods) | FLOOR | FLOOR | **FLOOR** (106.10) | **FLOOR** (106.22) |

The discriminator is the descent remainder: regular desc_mod 0.088 sits
inside the DROP band (0.05, 0.10) while bold desc_mod 0.047 sits just below
its lower edge — exactly round 34's hypothesis, as implemented in
`first_baseline_drops` (`crates/layout/src/flow.rs:303`, vmod there is the
phased remainder v − floor, not v mod 0.12). §B: WC number cells FLOOR at
phased vmod 0.107 and DROP at 0.037 (r61 cell threshold 0.044); item cells
DROP at vmod 0.037 on p25. §C: WC 11 pt 1.15× pitch 15.442 (steps 15.48 /
15.36 / 15.48 / 15.48 — the 15.36 step is the 0.12-grid snap, not a pitch
error); 11 pt 1.0× 13.428; 10 pt 1.0× first step 12.955 then 12.207.

## 3. Round 34 finding 5 — traced to code: NOT a bug, diagnosis withdrawn

Round 34 reported "WC draws single-glyph paren runs +1.18/+3.33 pt below the
line baseline" (block 251, p91 lines 3/5/6) and left the placing code path
untraced. Traced this round, end to end, from the r61 WC PDF
(`~/workspace/r34-scratch/sm-thesis-debug.pdf`, md5 `c5378ffb…`):

### 3.1 The glyphs are not parens — they are Arabic combining marks

The WC PDF's p91 content stream has single-glyph Tms at 294.36163 (lines
3/5, baseline 293.18/335.06 → +1.18) and 359.39008 (line 6, baseline 356.06
→ +3.33), all in font f0. f0 is the subsetted **Simplified Arabic**, and its
ToUnicode CMap (obj 1962) maps the subset glyph ids to **U+064B fathatan**
(gid 0x52) and **U+064F dammah** (gid 0x2F) — not `(`. The docx confirms
para 698 carries exactly three combining marks: U+064B after alef in
"منخفضاً" (idx 287), "بعداً" (564), "مختلفاً" (572), and U+064F after yeh
in "يُنصح" (idx 652). Round 34 misread the subset glyph ids (0x52 = 'R',
0x2F = '/') as paren glyphs. The "(…)" Table 12 paren residual is a
separate, font-substitution matter (Word Arial `(` vs Liberation Sans) and
is unaffected by this finding.

### 3.2 The offsets are exactly Simplified Arabic's GPOS mark attachment

`GPOS` Lookup 2 (MarkBasePos), fontTools, upem 2048:

| mark | mark anchor (class 0) | base glyph | base anchor (class 0) | y_offset | at 11 pt |
|---|---|---|---|---|---|
| fathatan U+064B | (240, 1800) | arabicalef | (230, 1580) | 1580 − 1800 = **−220** | **−1.1816 pt** |
| damma U+064F | (270, 1800) | yehmedial | (280, 1180) | 1180 − 1800 = **−620** | **−3.3301 pt** |

Observed Tm offsets: **+1.18 and +3.33** — match to 0.01 pt. (The yeh in
"يُنصح" is the medial form, whose class-0 anchor is 1180; the isolated
yeh's 1080 would give −720 = 3.87 pt, which is NOT observed — the
medial-form anchor is the discriminating check that this is real GPOS
attachment, not a coincidence.)

### 3.3 Code path (verified by reading, not by changing)

HarfBuzz (harfrust) returns the mark's `y_offset` from GPOS →
`crates/fonts/src/lib.rs` `ShapedGlyph.y_offset` → `crates/layout/src/para/builder.rs:750`
`Glyph { dy: y_offset * k }` → `crates/layout/src/display/lines.rs`
`glyphs.push((gid, cx + dx, base − shift − dy))` → `crates/pdf/src/exporter/text.rs`
`glyphs()`: the run's Tm origin is its first glyph's (x0, y0), so a
single-mark run's Tm sits at `base − dy` = baseline + 1.18 / +3.33. The
mark's ORIGIN sits below the baseline while its ink sits above the base
letter — that is what mark attachment means (the mark's anchor at 1800
units above its origin lands exactly on the base letter's anchor height).
There is no misplaced code; the offset is the shaper's correct output
carried faithfully through layout to the PDF.

### 3.4 Word 2013 does the identical thing

Word's p91 content stream (`thesis-final-v3-gridfix.pdf`) applies the same
offsets with `TD` vertical moves: `3.36 -1.2 TD` … `0.12 1.2 TD` on the
fathatan lines and `2.76 -3.36 TD` … `-0.12 3.36 TD` on the dammah line —
−1.2 and −3.36 being Word's 2-decimal rounding of the same −1.1816 /
−3.3301. `pdftotext -bbox` on Word's PDF confirms the ink lands in the
same place: the dammah word's box (346.42–364.73) is the line's font box
(343.06–361.37) shifted down by exactly 3.36 pt, and the fathatan words'
boxes extend 1.20 pt below their line-mates. WC's mark ink is within
**0.03 pt** of Word's. **No engine fix exists to make here; nothing is
regressed on p91 by this.**

### 3.5 Measurement note

`tm_extract.py` clusters Tm y values into "lines", so a mark Tm reads as a
spurious off-baseline cluster in BOTH PDFs. It does not corrupt
`tm_match.py`: the nearest-match tolerance is 0.8 pt and the marks sit
1.18+ pt from any baseline, and both PDFs carry them at the same offsets.
No change to the measurement tools is needed.

## 4. What remains / next step

1. **User go-ahead → run the probe34 guest steps (§1) → run
   `probe34_readout.py` → fix only what §A/§B/§C confirm**, one fix at a
   time, measuring after each; revert any regressing fix. The §A
   discriminator (regular drops / bold floors at vmod ≈ 0.027–0.047) and
   the §B number-cell boundary (WC: FLOOR at 0.107, DROP at 0.037) are the
   decisions the probe settles.
2. The per-line chain stays blocked on the phase-jump mechanism (round 34
   §3) — do not re-apply r59's absolute floor.
3. Still open and unapplied: the 10 pt Latin line-height mechanism
   (TNR10/Carlito10 first baseline ~1.15–1.27 pt too low, pitch ~0.4–0.7
   pt/line too tall) and table row-top quantization (Word's row pitches are
   multiples of 0.12 pt).
4. Then: release build (never while the VM is up — shut it down cleanly via
   QMP first), re-render the thesis, re-measure with the Phase 11 method,
   verify 100 pp and no regressions.

Checks run: reference md5s verified unchanged (above); fonts verified
present; no engine code changed, so no repo checks re-run. The VM was left
running (QEMU PID 22605) for the parent to continue the probe run; shut it
down cleanly via QMP when done and verify the disk + snapshot intact.
