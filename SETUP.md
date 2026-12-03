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
