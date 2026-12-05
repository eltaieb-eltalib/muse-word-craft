# SETUP — WordCraft Word Fidelity Arabic

Independent development copy of WordCraft, for making it match Microsoft Word
on Arabic research documents. Local only — never push, never publish.

## Upstream
- **Repo:** https://github.com/storytold/wordcraft
- **Upstream HEAD at import:** `8d75a12b482092a9188022e9b956f9fad6f71404` (2026-12-03, "Merge pull request #4207")
- **Version:** 0.18.1, Rust edition 2024 (needs rustc ≥ 1.95), MIT OR Apache-2.0
- **Pristine clone (read-only reference):** `~/workspace/.wordcraft-upstream/`
- **This repo remote:** `upstream` = https://github.com/storytold/wordcraft (fetch only; no `origin`)
- **Baseline commit:** `30ff0b7` "Initial import from upstream WordCraft 8d75a12b482092a9188022e9b956f9fad6f71404"
- **Reference environment:** see `REFERENCE_ENV.md` (Word 2013 SP1 32-bit in the Win7 VM)
- **Architecture:** see `ARCHITECTURE.md` (922 lines, Phase 2 report)

## Toolchain
```sh
# Install Rust (rustup). The toolchain download can time out once on the
# egress proxy; `rustup default stable` afterwards confirms it.
curl -sSf https://sh.rustup.rs -o /tmp/rustup-init.sh
sh /tmp/rustup-init.sh -y --default-toolchain stable --profile default
rustup default stable   # must print: stable-... installed - rustc 1.100.1
cargo --version          # cargo 1.100.1
rustc --version          # rustc 1.100.1
```
Installed and verified 2026-12-03: **rustc 1.100.1, cargo 1.100.1**.

## Build
```sh
cd ~/workspace/WordCraft-Word-Fidelity-Arabic
# IMPORTANT: cargo's built-in git fetch ignores the egress proxy env vars and
# stalls forever on the storytold git deps. Force the git CLI (which uses the
# proxy) with CARGO_NET_GIT_FETCH_WITH_CLI=true.
CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p wordcraft-cli --release
```
- **Build result (2026-12-03): SUCCESS.** `Finished release profile [optimized] in 16m 13s` (second, resumed run after a host replacement; first run fetched ~700 MB of git deps + 269 crates.io packages, then compiled ~275 crates before the replacement killed it — the resume finished the remaining crates + the final `wordcraft-cli` link).
- **Binary:** `target/release/wordcraft-cli` — 78,710,904 B, `wordcraft-cli 0.18.1`.
- Known slow steps: git fetches of storytold forks (egui 81M, craft-libs 100M, harfbuzz 120M, vectorcraft 80M, winit, winprint.rs) and the final LTO link of `wordcraft-cli` (~12 min CPU on 1.5 cores).

## System fonts prerequisite (Simplified Arabic)

WordCraft resolves a document's requested family to an **installed** font
first (`crates/fonts/src/word.rs::resolve`: `db.has_family(family)` wins,
`substituted=false`). Arabic research documents request **Simplified
Arabic**; when it is not installed WordCraft silently substitutes Noto
Naskh Arabic (+3.7% wider advances, +2.7% taller lines) and the SM thesis
costs **+7 pages (109 vs 102)**. Install it before measuring anything:

```sh
# Genuine Monotype file supplied by the user for this research:
# ~/workspace/fonts/Simplified-Arabic.ttf (md5 dd1e2ecd17620c6c80cdc79f20aa1bde)
sudo mkdir -p /usr/share/fonts/truetype/simplified-arabic
sudo cp ~/workspace/fonts/Simplified-Arabic.ttf /usr/share/fonts/truetype/simplified-arabic/simpo.ttf
sudo fc-cache
fc-list | grep -i simplified   # must show simpo.ttf
fc-match "Simplified Arabic"   # must print: simpo.ttf: "Simplified Arabic" "Regular"
```

Do **not** bundle `simpo.ttf` into this repo: it is a proprietary Monotype
font, and the repo's clean-room rules (AGENTS.md §23–25) keep font files
out of app repos (they belong in craft-fonts) and forbid copying another
product's assets. The installed-font path is the mechanism this codebase
intends ("Proprietary font requests use installed fonts"). The **Bold** face
is installed as well (Round 22): Word's reference PDF embeds a real
`Simplified Arabic,Bold` for the title and bold headings, and WordCraft
renders those in the real face (the title word المستهلكين measures 129.8 pt
in both, vs 120.5 pt with synthesised bold). Fetch it from the Win7 guest
(`C:\Windows\Fonts\simpbdo.ttf`, 116,376 B, md5
`55f991fdf8b6fafeea3407839babafd9`); keep a copy at
`~/workspace/fonts/Simplified-Arabic-Bold.ttf` (survives a VM replacement)
and install it beside the Regular face:

```sh
sudo cp ~/workspace/fonts/Simplified-Arabic-Bold.ttf /usr/share/fonts/truetype/simplified-arabic/simpbdo.ttf
sudo fc-cache
fc-match "Simplified Arabic:bold"   # must print: simpbdo.ttf: "Simplified Arabic" "Bold"
```

Note the `w:bCs` rule (Round 22, `crates/doc/src/resolve.rs`): Word applies bold to
complex-script text only via `w:bCs`, so a run with `<w:b/>` but no `<w:bCs/>`
(table headers, TOC entries) renders in the Regular face even though the Bold
face is installed — the real face is used only where the run carries `w:bCs`.

## System fonts prerequisite (Carlito — Calibri's metric twin)

The same substitution problem hits the **Latin** text. The document's
`Normal` style requests **Calibri** (ascii/hAnsi), which the footnote
(`FootnoteText`, 10 pt) and every Latin run in the body inherit. Neither
Calibri nor its metric-compatible twin **Carlito** is installed on a
stock host, so WordCraft falls back to Liberation Sans (Arial metrics),
which is **~12% wider** than Calibri (measured on the SM thesis p22
footnote 2: `Consumer` 41.4 pt in Word vs 46.1 pt in WordCraft,
`Purchase` 37.0 vs 42.2, `Decisions` 38.2 vs 43.3). The wider font makes
footnote 2 take **3 lines instead of Word's 2**, the footnote area grows
by a line, the body area shrinks, and a body line spills to the next page
(Round 10: p22 loses its 13th body line, all of p23 shifts down one line,
p23 SSIM 0.8399). Carlito is OFL-licensed (free, Google Fonts), so it can
be installed on the host like Simplified Arabic — it is **not** bundled
into the repo (AGENTS.md §25: fonts belong in craft-fonts):

```sh
# Carlito (OFL, metric-compatible with Calibri), from google/fonts:
# https://github.com/google/fonts/raw/main/ofl/carlito/Carlito-{Regular,Bold,Italic,BoldItalic}.ttf
# Keep copies in ~/workspace/fonts/carlito/ (survives a VM replacement);
# /usr/share/fonts is wiped by a replacement, so re-copy + fc-cache after one.
sudo mkdir -p /usr/share/fonts/truetype/carlito
sudo cp ~/workspace/fonts/carlito/Carlito-*.ttf /usr/share/fonts/truetype/carlito/
sudo fc-cache
fc-list | grep -i carlito        # must show all four faces
fc-match "Calibri"               # must print: Carlito-Regular.ttf: "Carlito" "Regular"
```

Verified 2026-12-04 (Round 10): with Carlito installed the footnote
Latin word widths match Word to **±0.1 pt** (`Purchase` 37.0 → 37.1,
`Decisions` 38.2 → 38.3, `Brand` 24.2 → 24.2), footnote 2 is back to
2 lines like Word, and p23 improves (0.8399 → 0.8644). Note: installing
Carlito also perturbs pagination elsewhere (a razor-thin footnote-height
threshold on p21 loses a body line there, regressing p22 0.8977 →
0.8284); the net SSIM is essentially unchanged (0.9437 → 0.9431). The
footnote-height / `notes_limit` sensitivity is the Round 11 target.
Like Simplified Arabic, verify Carlito is present (`fc-list | grep -i
carlito`) before measuring — a host replacement wipes it.

## System fonts prerequisite (Times New Roman — the theme font)

The thesis's theme names **Times New Roman** as the major font for Arabic
(`word/theme/theme1.xml`: `majorFont` `Arab` = Times New Roman), and runs
carrying their own `w:cstheme="majorBidi"` draw their complex-script glyphs
in it (Round 24: the cover's Basmala, «إعداد الطالبة», «إشراف:», the year
line, and the chapter-2 divider). Without the real face installed, WordCraft
resolves "Times New Roman" to its metric twin Liberation Serif, which has
**no Arabic glyphs at all** — the cstheme runs would fall back to Simplified
Arabic, whose reh+hah GPOS kern makes «الرحمن» 4.7 pt too narrow. The real
face is a Microsoft font: do **not** bundle it into the repo (AGENTS.md
§23–25). Fetch it from the Win7 guest (`C:\Windows\Fonts\times*.ttf`) by
reading the disk image read-only (`qemu-img convert -l office-spss-ready`
+ `ntfscat`; the guest need not boot) and keep copies at
`~/workspace/fonts/Times-New-Roman*.ttf` (survives a VM replacement):

```sh
# Genuine Microsoft files from the Win7 guest (2026-12-05, Round 24):
# times.ttf    834,240 B  md5 01d51f020433ac2343dc03c097aac735
# timesbd.ttf  840,736 B  md5 a0ca394c46c62f25631b7151bbdc2d88
# timesi.ttf   661,244 B  md5 4e08287934414b094529e48aceba0c4b
# timesbi.ttf  619,972 B  md5 325b7ab333620d3debaceea720b2ed27
sudo mkdir -p /usr/share/fonts/truetype/times-new-roman
sudo cp ~/workspace/fonts/Times-New-Roman*.ttf /usr/share/fonts/truetype/times-new-roman/
sudo fc-cache
fc-list | grep -i "times new roman"   # must show all four faces
fc-match "Times New Roman"           # must print: times.ttf: "Times New Roman" "Regular"
fc-match "Times New Roman:bold"      # must print: timesbd.ttf: "Times New Roman" "Bold"
```

Verified 2026-12-05 (Round 24): with the real face installed, the Basmala
words match Word to **±0.07 pt** («الرحمن» 56.46 vs 56.47, «الرحيم» 48.35
vs 48.41, «الله» 19.03 vs 19.03, «بسم» 26.71 vs 26.78); the Allah ligature
U+FDF2 forms in it (single glyph gid 3020). The ReactOS `times.ttf` in
`~/workspace/kush1.1/ReactOS-0.4.16/media/fonts/` is Liberation Serif
renamed — no Arabic coverage — and is **not** usable as a substitute.

## Run (headless CLI)
```sh
./target/release/wordcraft-cli --help
./target/release/wordcraft-cli info <file.docx>        # pages, words, paragraphs, sections (JSON)
./target/release/wordcraft-cli convert <in.docx> <out.pdf>
./target/release/wordcraft-cli convert <in.docx> <out.png>
./target/release/wordcraft-cli render <in.docx> <out.png> [--page N] [--scale S]
./target/release/wordcraft-cli validate <file.docx>
./target/release/wordcraft-cli parity
```
Note (repo AGENTS.md): `wordcraft-cli mcp` refuses to start without
`--automation-read-root` and `--automation-write-root`.

## Smoke test (2026-12-03, verified)
Reference document (real Arabic research, unchanged):
`~/workspace/sm-purchase-analysis/تأثير التسويق عبر وسائل التواصل الاجتماعي على قرارات الشراء لدى المستهلكين.docx`
(282,659 B; 314 paragraphs; 16 tables; 14 sections; Letter; Simplified Arabic 16, justified)

```sh
./target/release/wordcraft-cli info "<thesis>.docx"
# -> pages: 109, paragraphs: 860, sections: 14, words: 15949, layoutMs: 1411

./target/release/wordcraft-cli convert "<thesis>.docx" smoke-test/sm-thesis-wordcraft.pdf
# -> wrote smoke-test/sm-thesis-wordcraft.pdf (1,034,883 B, 109 pages, Letter 612x792, PDF 1.7) in 1.5 s
```

**Baseline fidelity gap (measured, not estimated):**
| | Microsoft Word 2013 (reference) | WordCraft 0.18.1 |
|---|---|---|
| Pages | **100** | **109** (+9, +9%) |
| Words | 16,220 | 15,949 |
| Reference PDF | `~/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf` (1,133,597 B) | `smoke-test/sm-thesis-wordcraft.pdf` (1,034,883 B) |

The +9-page gap is the baseline to close (Phases 5–14). Per `ARCHITECTURE.md`
the prime suspects are: no bundled Arabic font (Simplified Arabic is
name-matched to a Naskh substitute with different metrics), space-only
justification (no kashida), and no Arabic arm in `script_fallbacks`.

## Host notes
- A host/VM replacement wipes `/tmp`, kills all processes, and removes apt
  packages (incl. qemu). It does NOT wipe `~` or `~/workspace`: the Rust
  toolchain (`~/.cargo`, `~/.rustup`), the git checkouts (`~/.cargo/git`),
  the crates.io cache, and `target/` all survive, so a build resumes
  incrementally. Re-run `apt-get update` + install qemu if the VM is needed
  again (see REFERENCE_ENV.md / `~/workspace/win7/boot.sh`).
- Build logs: `~/workspace/wc-build2.log` (kept out of the repo).
