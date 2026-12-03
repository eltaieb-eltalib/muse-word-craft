# WordCraft — Architecture Examination (Phase 2, read-only)

> **Scope & method.** Read-only examination of the source tree at
> `~/workspace/WordCraft-Word-Fidelity-Arabic/` (upstream
> https://github.com/storytold/wordcraft, HEAD `8d75a12b482092a9188022e9b956f9fad6f71404`,
> 2026-12-03, "Merge pull request #4207"). No code was run, built, tested or imported;
> no `cargo`/`rustc`/`trunk`/`npm`/package-manager or `git` command was run inside the
> WordCraft directories. Everything below was read from files in this checkout
> (`muse.read`, `ls`/`find`/`wc`/`grep` on file contents).
>
> **One hard boundary, read this first.** The DOCX reader/writer itself is **not in this
> checkout**. The local crate `crates/docx` is a thin bridge (3 files, `lib.rs` +
> `model_bridge.rs` 636 lines + `fit.rs` 64 lines) that delegates all OOXML parsing and
> serialisation to the external git dependency `craft-docx` / `craft-wordmodel` from
> `storytold/craft-libs` at rev `d73e274a01408ef433a291a667e6014937d72165`
> (`Cargo.toml`, `[workspace.dependencies]`). That library's source is not vendored here,
> so §3 below can name the local entry points and the bridge, but **cannot** name the
> internal functions that parse `document.xml`, `styles.xml`, `numbering.xml`, etc. —
> those live in craft-libs. The same applies to `craft-pdf`, `craft-proof`,
> `craft-zip`, `craft-xml`, `craft-rtf`, `craft-odf`, `craft-metafile` and the other
> `craft-*` crates: their behaviour is only visible here through the call sites and the
> re-exported types. Any Phase-3 work that needs to change DOCX parsing must obtain the
> craft-libs source at that rev.
>
> **Version.** Workspace version `0.18.1`, edition 2024, Rust ≥ 1.95
> (`Cargo.toml` `[workspace.package]`). Dual licence MIT OR Apache-2.0.
> `docs/architecture.md` (last reviewed 2026-10-28, updated 2026-11-05) counted
> 333,448 Rust source lines across 16 crates, 3 apps and `xtask`, 821 `#[test]`
> functions; those counts are quoted from that file, not re-measured here.

---

## 1. Language, frameworks, build system, package manager

| Aspect | Finding (source) |
|---|---|
| Language | **Rust only** — AGENTS.md rule 11: "Apps SHOULD be Rust only: no handwritten JavaScript or TypeScript, Tauri, Electron or webview." `unsafe` is forbidden workspace-wide (`[workspace.lints.rust] unsafe_code = "forbid"`, and each crate `lib.rs` repeats `#![forbid(unsafe_code)]` plus `#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic, clippy::unimplemented, clippy::todo, clippy::unreachable)]`). |
| Build system / package manager | **Cargo workspace**, resolver `"3"` (`Cargo.toml` `[workspace]`, `members = ["crates/*", "apps/*", "xtask"]`). `cargo xtask ci` runs fmt, clippy `-D warnings`, ~800 tests, asset-attribution check, layering check and the wasm build (README.md, AGENTS.md). |
| UI framework | **egui 0.37 / eframe 0.37** — but from a **storytold fork** pinned in `[patch.crates-io]`: `egui`, `eframe`, `epaint`, `egui-wgpu`, `egui-winit`, `egui_glow`, `egui_extras`, `egui_kittest` all at git rev `07c20531f89717e461c0f387dd1f9649553f9321` of `github.com/storytold/egui.git`; `winit` from `github.com/storytold/winit.git` rev `0dfcec0eb62fda5904137a63a6dd0c3d83295f45`. GPU via **wgpu** (egui-wgpu); desktop default DirectX 12 on 64-bit Windows, WebGPU with WebGL2 fallback on the web (README.md "Downloads"). |
| Rasteriser | **vello_cpu 0.2.0** (`crates/render`, `Cargo.lock`) — CPU rasterisation of the display list; multithreading feature on non-wasm targets. |
| Web | **Trunk + wasm-bindgen 0.2.129** (`apps/wordcraft-web/Trunk.toml`: `trunk build --release`, dist `../../dist/web`, serve `127.0.0.1:8771`; `index.html` loads the wasm via `<link data-trunk rel="rust" data-bin="wordcraft-web" data-wasm-opt="z" data-weak-refs />` into a single `<canvas id="wordcraft_canvas">`). No handwritten JS/TS in the app itself (AGENTS.md rule 11). |
| Other build inputs | Optional: **craft-fonts** via `CRAFT_FONTS_DIR` (Japanese + Arabic faces, see §7), **craft-i18n** `language-data/` via `CRAFT_I18N_DIR` pinned by `craft-i18n.rev` (spelling/hyphenation data). `crates/ui-egui/build.rs` uses `craft-fonts-build` (subset feature) + `toml`. Desktop Windows build uses `winresource 0.1` for icon/VERSIONINFO. |
| Date/time | `chrono 0.4.45` only (AGENTS.md rule 12). |

---

## 2. Overall architecture — workspace layout and layering

### 2.1 Workspace members

**Crates** (`crates/`, 15 directories in this checkout — `docs/architecture.md`
counts 16 crates as of 2026-10-28, so one crate has been removed/merged since;
`validate` is a standalone test/validation crate not in the layer table):

| Crate (package) | Layer | Job (from its `Cargo.toml` description / `docs/architecture.md`) |
|---|---|---|
| `geom` (`wordcraft-geom`) | L0 | Units (pt, twips, EMU, inch, cm), rectangles, measurement parsing, picture decoding (`image` feature). |
| `control-key` (`wordcraft-control-key`) | L0 standalone | Control-port key-file location/reading, shared by app and MCP bridge. |
| `validate` (`wordcraft-validate`) | standalone | Structural-integrity validation of OOXML packages (`scan.rs` 5,547 lines, `model.rs` 9,049 lines, `lib.rs` 11,211 lines) — not in the `xtask/src/layers.rs` TABLE. |
| `doc` (`wordcraft-doc`) | L1 | Document model + edit primitives + bidi classification. |
| `fonts` (`wordcraft-fonts`) | L1 | Font database, metrics, outlines, HarfRust shaping, Word font substitution, OpenType MATH. |
| `layout` (`wordcraft-layout`) | L2 | Line breaking, pagination, tables, notes, hit testing, display-list generation. |
| `docx` (`wordcraft-docx`) | L2 | OOXML reader/writer — thin bridge over `craft-docx` (see §3). |
| `docbin` (`wordcraft-docbin`) | L2 | Word 97–2003 `.doc` reader over CFB (`craft-doc-binary`). |
| `formats` (`wordcraft-formats`) | L2 | TXT / Markdown / HTML / RTF / ODT / LaTeX import-export through the shared model. |
| `render` (`wordcraft-render`) | L3 | vello_cpu rasteriser: pages/thumbnails from the display list; PNG/JPEG. |
| `pdf` (`wordcraft-pdf`) | L3 | PDF export via `craft-pdf` / Krilla. |
| `engine` (`wordcraft-engine`) | L4 | `Session`, undo, 422 commands, document feature catalog, file I/O dispatch. |
| `mcp` (`wordcraft-mcp`) | L5 | MCP server exposing commands as tools. |
| `zotero` (`wordcraft-zotero`) | L5 | Zotero word-processor protocol answered against a `Session`. |
| `ui-egui` (`wordcraft-ui-egui`) | L6 | Front end: ribbon, canvas, rulers, panes, dialogs, i18n, themes, control channel. |

**Apps** (`apps/`):

| App | Job |
|---|---|
| `wordcraft` (`apps/wordcraft`, `src/main.rs` + logging/prefs/profile/window files) | Desktop app (eframe + wgpu; logging, window geometry, file associations). |
| `wordcraft-cli` (`apps/wordcraft-cli`) | `convert`, `text`, `inspect`, `render`, `run`, `commands`, `parity`, `mcp`, `zotero`. The headless engine path — the one Phase 3 fidelity work will drive. |
| `wordcraft-web` (`apps/wordcraft-web`) | Browser build (eframe web runner, WebGPU with WebGL2 fallback). |

**Tooling:** `xtask` (`xtask/src/main.rs`, `layers.rs`, `parity.rs`, `assets.rs`,
`docx_corpus.rs`, `visual_diff.rs`, `stats.rs`, `version.rs`, `ico.rs`).

**External shared libraries (all one craft-libs pin, rev `d73e274…`):**
`craft-proof` (spelling/grammar/hyphenation, aliased as `wordcraft-proof`),
`craft-font-store`, `craft-font-catalog`, `craft-ssip`, `craft-wordmodel`,
`craft-docx`, `craft-mcp-server`, `craft-rtf`, `craft-doc-binary`, `craft-flow`,
`craft-odf`, `craft-markdown`, `craft-html`, `craft-latex`, `craft-math`,
`craft-mime`, `craft-sheet`, `craft-ods`, `craft-xls`, `craft-xlsx`, `craft-xml`,
`craft-zip`, `craft-codepage`, `craft`, `craft-keymap`, `craft-metafile`,
`craft-nightly`, `craft-image-codecs`, `craft-tiff`, `craft-pdf` (write feature),
plus patched crates-io crates `krilla` (0.8.2, git-patched from craft-libs),
`hayro*`, `linesweeper`, and the egui/winit forks above.

### 2.2 Layering rule (enforced, not just documented)

`xtask/src/layers.rs` (`TABLE`, `check()`): a crate may only depend on strictly
lower layers; intra-layer order allows only `doc → fonts` and `docx → formats`
(`INTRA_LAYER_ORDER`); UI crates (`egui`, `eframe`, `winit`, `egui_kittest`,
`rfd`, `bevy*`) are forbidden below L6 (`UI_MIN_LAYER = 6`); `validate` and
`control-key` are `Standalone` (no workspace deps); apps and `xtask` are `Exempt`.
`cargo xtask layers` verifies this from `cargo metadata`. AGENTS.md: "nothing
below `ui-egui` depends on egui, eframe, winit or rfd."

### 2.3 Data flow (DOCX → model → screen → PDF → DOCX)

Per `docs/architecture.md` §"Data flow" and the code read:

1. **Open:** `crates/engine/src/io.rs` — `open_bytes` / `open_bytes_with` /
   `read_bytes` dispatch by extension (and by content sniffing in `open_by_content`):
   `docx|docm|dotx|dotm` → `wordcraft_docx::read_with` (`engine/src/io.rs:268-269`,
   `read_docx`); `.doc/.dot` → `wordcraft-docbin`; `txt/md/html/rtf/odt/tex` →
   `wordcraft-formats`; XML → `wordcraft_docx::read_xml`. Encrypted packages are
   detected first (`wordcraft_docx::is_encrypted`, `PASSWORD_REQUIRED` /
   `WRONG_PASSWORD`). Result: a `wordcraft_doc::Document`.
2. **Edit:** every user-visible action is a `CommandSpec` in
   `crates/engine/src/cmd/*.rs` (id, label, ribbon place, shortcut, params, `enabled`,
   `run`), run through `Session::run`; snapshots for undo are cheap because blocks
   are `Arc`-shared; an escaped panic is caught and the document restored
   ("never-crash standard"). UI-only commands (`ui.*`) live in
   `crates/ui-egui/src/lib.rs`. 422 commands (README.md).
3. **Layout:** `wordcraft_layout::layout(doc, &mut LayoutCache, &LayoutOptions) ->
   DocLayout` (`crates/layout/src/lib.rs:346`) turns the document into pages of
   positioned glyphs/boxes/images (a display list), incrementally — paragraph layout
   is memoised per paragraph revision in `LayoutCache` (`crates/layout/src/cache.rs`);
   README claims ~1.4 ms re-layout for typing in a 188-page document.
4. **Draw:** the UI paints pages through `wordcraft-render` (CPU raster, cached per
   page, pixel-aligned) on an egui/wgpu canvas; `crates/layout/src/display/page.rs`
   `page_display(doc, page, opts) -> Vec<Draw>` (`display/page.rs:32`) and
   `page_layers` produce the draw items.
5. **PDF:** `crates/pdf/src/export.rs` `export(doc, opts)` re-runs the **same**
   `layout()` and walks the same display list into Krilla (`export_layout` reuses an
   existing layout). See §10.
6. **Save:** `engine::io::save_bytes` / `save_bytes_with` pick a writer by extension
   (`wordcraft_docx::write` / `write_as` / `write_flat` / `write_wordml2003`,
   `wordcraft-formats::*`, ODT encryption, DOCX agile/Standard encryption).

---

## 3. DOCX import — what the local code does (and does not do)

**Local entry points** (`crates/docx/src/lib.rs`):

| Function | Lines | What it does |
|---|---|---|
| `read(bytes)` / `read_with_password(bytes, pw)` / `read_with(bytes, &ReadOptions)` | 45–69 | Delegates to `craft_docx::read_with` with a `ReadOptions { password, chunks }` bridge, then `model_bridge::from_shared_model(shared)` converts `craft_wordmodel::Document` → `wordcraft_doc::Document`. |
| `read_xml(bytes)` | 71–75 | Flat Word XML (`.xml`) via `craft_docx::read_xml` + same bridge. |
| `write(doc)` / `write_as(doc, flavor)` / `write_flat(doc)` / `write_wordml2003(doc)` | 77–99 | `model_bridge::to_shared_model(doc)` then `craft_docx::write*`. |
| `decrypt(bytes, pw)` / `is_encrypted(bytes)` | 16–24 | `wordcraft_doc::cfb_guard::check` then `craft_docx::decrypt` / `is_encrypted`. |
| `read_sources(bytes)` | 138+ | Bibliography `b:Sources` via `craft_docx::read_sources`. |
| `embedded_fonts(doc)` | 144+ | Font files embedded in the font table, via `doc.passthrough` + `craft_docx::embedded_fonts`. |
| `chart_items` / `chart_xml` / `smart_art_items` | 101–136 | Chart/SmartArt drawing items and chart XML via `craft_docx`. |

**Re-exported from `craft_docx`** (`lib.rs:10-14`): `DocxError`, `EmbeddedFont`,
`Flavor`, `XmlKind`, `check_password`, `check_protection_password`, `encrypt`,
`protection_hash`, `sniff_xml`, `MAX_XML_FILE`, `MAX_PASSWORD_CHARS`, etc.

**The bridge** (`crates/docx/src/model_bridge.rs`, 636 lines): converts between the
shared `craft-wordmodel` and the app model in both directions
(`from_shared_model`, `to_shared_model`, plus a generic `convert`/`convert_ref`
via serde JSON round-trip). It also preserves unmodelled content:
`document.passthrough` (`BTreeMap` of part-name → bytes, `crates/doc/src/document.rs:76,155,177,198`)
carries embedded parts, custom-XML roots and a manifest
(`model_bridge.rs:433-468`, `EMBEDDED_PARTS`, `CUSTOM_XML_ROOTS`), and `fit.rs`
(64 lines) preserves a fit-state part. `docs/file-format-parity.md` documents the
preservation policy: "Unmodelled-part preservation", "Custom XML store
preservation", "Settings preservation", "Imported TOC result preservation",
"Cached field result formatting".

**What could NOT be verified in this checkout:** which ZIP entries
(`word/document.xml`, `word/styles.xml`, `word/numbering.xml`,
`word/footnotes.xml`, `word/endnotes.xml`, `word/header*.xml`,
`word/footer*.xml`, `word/settings.xml`, `word/fontTable.xml`,
`word/_rels/*.rels`, `[Content_Types].xml`, theme, `word/comments.xml`,
`docProps/*`, `word/embeddings/*`, `word/media/*`) are read, in what order, with
what error handling, and which OOXML elements map to which model fields — all of
that is inside `craft-docx`/`craft-wordmodel` in craft-libs (rev `d73e274…`),
whose source is **not present** in this tree (no `craft-docx`/`craft-libs`
directory was found; `~/.cargo/git/checkouts/` was empty at read time).
The local test suite is the best in-tree evidence of coverage:
`crates/docx/tests/it/` has 50+ test files, including `bidi.rs`, `bidi_runs.rs`,
`section_text_direction.rs`, `section_page_number_type.rs`, `section_line_numbering.rs`,
`section_metadata_preservation.rs`, `complex_script_inheritance.rs`,
`east_asian_lang.rs`, `east_asian_layout.rs`, `footnotes` via `note_comments.rs`,
`toc_ranges.rs`, `passthrough.rs`, `roundtrip.rs`, `malformed.rs`,
`missing_pictures.rs`, `strict_drawings.rs`, `vml_shapes.rs`, `text_boxes.rs`,
`alt_chunks.rs`, `glossary.rs`, `citations.rs`, `custom_xml.rs`.
`crates/validate` (`scan.rs`, `model.rs`, `package.rs`) is the in-tree OOXML
package validator and names parts, but it validates structure, it is not the reader.

**ZIP / XML libraries (workspace level):** `zip 3` (workspace dep, deflate only;
`Cargo.lock` also lists `zip 9.1.0` for another consumer), `quick-xml 0.41`
(workspace; `0.42.0` also in lock), `craft-zip`, `craft-xml` (both craft-libs).
Which of these `craft-docx` itself uses internally could not be read here.

---

## 4. OOXML parsing — XML library and model mapping

- **In this repo:** `quick-xml 0.41` is the declared workspace XML dependency
  (`Cargo.toml`), used directly by `crates/validate` (`validate/Cargo.toml`:
  `quick-xml`, `zip`, `craft-xml`, `craft-image-codecs`, `craft-tiff`, `png 0.18`).
  `crates/docx` itself depends on `craft-xml` (not `quick-xml` directly) and on
  `craft-docx` + `craft-wordmodel`.
- **Mapping:** two-stage — `craft-docx` parses WordprocessingML into the shared
  `craft-wordmodel::Document`, then `model_bridge.rs` converts that into
  `wordcraft_doc::Document` (and back on save). The conversion is generic
  (`convert`/`convert_ref`, serde-based) plus hand-written passthrough/fit-state
  handling. No XML tag-by-tag mapping table exists in this repo; it lives in
  craft-libs.
- **Related parsers in-tree:** `crates/docbin` (`.doc` via `craft-doc-binary` +
  `cfb 0.15`), `crates/formats` (RTF via `craft-rtf`, ODT via `craft-odf`, HTML via
  `craft-html`, Markdown via `craft-markdown`, LaTeX via `craft-latex`, math via
  `craft-math`), `crates/doc/src/encoding.rs` + `encoding_legacy_tests.rs`
  (legacy code pages via `craft-codepage`, `encoding_rs 0.8`).

---

## 5. Internal document model (`wordcraft-doc`, L1)

`crates/doc/src/lib.rs` (modules) and the core types:

| Type | File | Notes |
|---|---|---|
| `Document` | `src/document.rs` (944 lines) | Owns `blocks: Blocks` (body), `parts` (secondary stories), `styles: StyleSheet`, `passthrough: BTreeMap<String, Arc<[u8]>>` (unmodelled parts), settings, media. Methods: `story()`, `story_mut()`, `container()`, `para()`, `table()`, `sections()`, `note_options()`, `plain_text()` / `shown_text()` / `final_text()`, `word_count()`, `text_box_chains()`, `normalize_runs()`, `add_media()`, `bookmarks()`. |
| `Block` / `Blocks` | `src/block.rs` | Body block: paragraph, table, or section break holder. `Block` is the unit `Session` snapshots share via `Arc`. |
| `Paragraph` | `src/para.rs:28` | `props: ParaProps`, `runs: Vec<Run>`, optional `section: SectionProps` (section break at end of paragraph). |
| `Run` | `src/para/run.rs:33` | Text + `CharProps`; inline objects via `src/para/inline_object.rs`, floats via `src/para/float.rs`, inline kinds via `src/para/inline_kinds.rs`. |
| `CharProps` | `src/props/char_props.rs:232` | Font, size, bold/italic/underline, colour, spacing, scale, position, kern, caps, hidden, lang, **`rtl: Option<bool>` (`w:rtl`)**, **`cs: Option<bool>` (`w:cs`)**, **`font_cs: Option<String>` (`w:rFonts/@w:cs`)**, `size_cs`, `bold_cs`, `italic_cs`, **`lang_bidi: Option<String>` (`w:lang/@w:bidi`)**, `font_ea`, `lang_ea`, `east_asian_layout: EastAsianLayout`, `Ligatures`, `EmphasisMark`, `CombineBrackets`. |
| `ParaProps` | `src/props/para_props.rs:380` | `align: Align` (`Left/Right/Center/Justify/Distribute`, `Align::visual(rtl)` swaps Left/Right), **`bidi: Option<bool>`**, **`text_direction: Option<ParagraphTextDirection>`**, indents, spacing, line spacing (`LineSpacing`), tabs (`TabStop`, `TabAlign`, `TabLeader`), borders/shading, `keep_next`, `keep_lines`, `widow_control`, `NumRef`, `TextFrame`. |
| `Table` / `Row` / `Cell` | `src/table.rs:60/37/11` | Grid, cell margins, spans, table properties (`src/props/table_props.rs`). |
| `SectionProps` | `src/section.rs:770` (1,110 lines) | Page size/margins, orientation, columns (`Columns`, RTL columns mirrored at `section.rs:958-979`), headers/footers (`HeaderSet`), page-number type (`NumFormat`, `ChapterSep`), line numbering (`LineNumbering`), doc grid (`DocGrid`), vertical alignment (`PageVAlign`: Top/Center/Justify/Bottom), **`rtl: bool` (`w:bidi`)**, `text_direction: TextDirection`, note options (`NoteProps`/`NoteOptions`, `NotePos`, `NoteRestart`). |
| `Style` / `StyleSheet` | `src/styles.rs:25/479` | `StyleKind`, paragraph/character/table/numbering styles, `TableStyleParts`/`TableStyleProps`. |
| `Numbering` / `Level` | `src/numbering.rs` (912 lines) | Lists, multilevel, restart, `Counters`. |
| `Part` / `PartKind` / `TextBody` | `src/parts.rs:28/63/75` | Secondary stories: `Header`, `Footer`, `Footnote`, `Endnote`, `Comment`, `TextBox`; `NoteSeparators` (separator / continuationSeparator / continuationNotice). |
| `FieldRange` | `src/fields.rs` | Fields (TOC, PAGE, PAGEREF, etc.) as ranges over runs. |
| `bidi` helpers | `src/bidi.rs` | See §7. |
| `resolve` | `src/resolve.rs` (634 lines) | `ResolvedChar` / `ResolvedPara`: style inheritance resolved to concrete values before layout. |
| `settings` | `src/settings.rs` | Document settings incl. compat mode (`COMPAT_MODE_CURRENT` = 15, Word 2013+), hyphenation zone, `characterSpacingControl`, `doNotExpandShiftReturn`. |
| Other model modules | `src/` | `chart.rs`, `graphic.rs`, `math.rs` (+ `math_edit`, `math_latex`, `math_linear`), `review.rs` (comments/revisions), `control.rs` (content controls), `connector.rs`, `freeform.rs`, `wordart.rs`, `smart_art.rs`, `fill.rs`, `wrap.rs`, `kept.rs`, `cluster.rs` (grapheme/complex-script clusters), `text_walk.rs`, `collate.rs`, `locale_number.rs`, `cjk_numbers.rs`, `symbol_fonts.rs`. |

---

## 6. Layout engine (`wordcraft-layout`, L2) — custom, not browser/CSS/canvas

**It is a hand-written custom engine in pure Rust.** No browser, no CSS, no HTML
layout: `crates/layout/src/lib.rs` header states it directly — "`para`: one
paragraph → lines (shaping, first-fit line breaking, tabs, list labels,
alignment)… `layout`: sections → pages and columns; tables; keep/widow rules;
page breaks; headers and footers; page-number fields… `display`: a page → draw
items… `hit`: point ↔ position, caret geometry, line navigation, selection
rectangles."

### 6.1 Module map

| File | Role |
|---|---|
| `src/lib.rs` (415 lines) | Entry point `layout(doc, cache, opts) -> DocLayout` (:346); `Page`, `DocLayout`, `LayoutOptions` (incl. `ViewMode`: Print/Web/Draft/Read/Outline; `NumeralMode`; `ProofOptions`; `HideDeleted`), `LayoutCache` re-export. |
| `src/para.rs` + `src/para/` | One paragraph → lines. See §8. |
| `src/flow.rs` (1,389 lines) | Section → page/column flow: `place_para`, `place_para_in_flow`, `place_para_joined`/`place_para_alone`, `Flow` struct with `keep_together`, `keep_again`, `fit_lines`, `settled_end`, `strict_widow_control`, `next_first_line` (keep-with-next lookahead), `line_numbers`, footnote placement hooks. |
| `src/page.rs` | `PageBuilder`: page assembly, `justify_page` (vertical justification), `flush_notes`, `notes_h`, `body_floor`, `mark_block`/`unmark_block`, page borders (`page_border_rules`). |
| `src/pass.rs` (847 lines) | `layout_pass` — multi-pass layout (`MAX_PAGE_REF_PASSES`, `MAX_TOTAL_PASSES` in `cache.rs`): pages are re-laid-out until page-number fields / TOC / cross-references settle. |
| `src/ctx.rs` | Layout context (`Ctx`, `Pass`). |
| `src/cache.rs` | `LayoutCache`, per-paragraph memoisation, `Totals`. |
| `src/table.rs` (1,950 lines) + `src/table_flow.rs` | Table layout: `layout_table`, `layout_table_rows`, `split_row` / `split_row_keeping_cells`, `measure_table_columns`, `autofit_widths`, `preferred_grid`, `apply_cell_widths` / `apply_pct_widths`, `cell_borders` / `CellBorders`, `table_style`, row splitting across pages, vertical merges (`grow_vertical_merges`). |
| `src/notes.rs` | Footnotes/endnotes: `note_info`, `note_numbers`, `footnote_pages`, `NoteBox` (splittable, `cuts`, `kept_cuts`, `split`), `place_endnotes`, `para_notes`, `table_notes`, separators (`NoteSeps`). |
| `src/headers.rs` | Headers/footers: `headers_footers`, `section_side` (first/odd/even, mirror), `header_table_areas`, `headers_footers_refer_to_pages`, `bookmark_pages`, `mirror_even_pages`. |
| `src/fields.rs` | Field evaluation: `FieldCtx`, `NoteNum::note_mark`, `field_text` / `field_text_on`, `field_number`, `pageref_page`, `format_switch`, `case_switches`, `dollar_text`, `field_name`, `reference_link`. PAGE/PAGEREF/NUMPAGES/STYLEREF-class fields. |
| `src/floats.rs` (880 lines) | Floating objects, wrap areas, `EarlyFloats`, `merge_early`, `wrap_area`, `left_out_objects`. |
| `src/boxes.rs` (962 lines) | Text boxes / frames: `layout_box`, `fit_box`, `push_para`, `BOX_INSET_X/Y`. |
| `src/textbox.rs`, `src/vertical.rs`, `src/contour.rs`, `src/kinsoku.rs` | Text-box flow, vertical text, float contours, CJK kinsoku. |
| `src/balloons/` + `src/balloons.rs` | Comment balloons / markup area. |
| `src/display/` + `src/display.rs` (148 lines) | Page → `Draw` items: `display/page.rs:page_display`, `page_layers`, `ItemDisplay::draws`, `object_display`; `display/lines.rs`, `display/glyphs.rs`, `display/objects.rs`, `display/paint.rs`, `display/options.rs`. |
| `src/hit.rs` (1,180 lines) | Point ↔ position, caret geometry, `VisualStep`. |
| `src/outline.rs`, `src/styleref.rs`, `src/math/`, `src/wordart.rs`, `src/metafile.rs`, `src/missing.rs`, `src/substituted.rs`, `src/strict.rs`, `src/placed.rs`, `src/work.rs` | Outline view, STYLEREF, equations, WordArt, WMF/EMF text layout, missing-glyph/picture reporting, substituted-font reporting, strict-mode media checks, placed-item geometry, work accounting. |
| `src/tests.rs` (19,796 lines) + `src/tests/` (`bidi.rs` 895 lines, `pages.rs` 1,169 lines, …) | Layout tests, incl. dedicated bidi tests. |

### 6.2 Keep / widow / orphan — exact locations

- **Model flags:** `ParaProps.keep_next`, `keep_lines`, `widow_control`
  (`crates/doc/src/props/para_props.rs`, resolved in `crates/doc/src/resolve.rs`
  into `ResolvedPara` fields `rp.keep_lines`, `rp.keep_next`, `rp.widow_control`).
- **Enforcement:** `crates/layout/src/flow.rs` —
  `Flow::keep_together` (:475, "if `!(rp.keep_lines || (rp.keep_next && …))`"),
  `Flow::keep_again` (:517), `Flow::settled_end` (:659, "Widow/orphan control
  (2-line minimum at either end)… orphan: move the first line to the next page…
  widow: take one more line along… Neither split of a three-line paragraph is
  allowed… it moves whole, as in Word"), `Flow::strict_widow_control` (:695,
  Word 2013 layout), `next_first_line` (:1237, keep-with-next lookahead incl.
  widow/orphan and keep-lines of the *next* paragraph), `fit_lines` (:585),
  `stays_at_bottom` / `ends_page` (:629/:642). Notes: `page.rs:198`
  ("Widow/orphan control in the note keeps two of a paragraph's lines on either
  side").
- **Line spacing:** `para/lines.rs:1210` `baseline_offset(spacing: LineSpacing,
  asc, height, desc)`; `LineSpacing` enum in `doc/src/props/para_props.rs:127`.

---

## 7. Text measurement & fonts — shaping and bidi (the Arabic question)

### 7.1 Short answer

- **Shaping: HarfBuzz, via the pure-Rust port `harfrust 0.13.3`** (workspace dep;
  `Cargo.lock` also lists `harfrust 0.12.0` for another consumer). **Not** the C
  HarfBuzz, **not** `rustybuzz` (the name appears only in `docs/shared-pdf.md`
  as something Krilla's `simple-text` path used and WordCraft deliberately does
  **not** build), **not** browser shaping, **not** canvas `measureText`.
- **Font parsing/metrics/outlines: `skrifa 0.47`** (workspace dep; lock also has
  0.42.1/0.44.0/0.49.0 for other consumers) + `kurbo 0.13`.
- **Measurement:** shaped glyph advances from HarfRust, scaled by
  `size / face.upem * scale` — see `crates/fonts/src/lib.rs` `shape()` family and
  `crates/layout/src/para/paragraph.rs` `word_widths`. There is a skrifa-only
  fallback path (cmap + advance width, no shaping) when `face.hb()` is `None`
  (`fonts/src/lib.rs` `shape_dir`, "if shaped.is_none() && let Some(f) =
  face.skrifa()").
- **Bidi: real UAX #9 via `unicode-bidi 0.3.18`** (`unicode-bidi-mirroring 0.4.0`
  in lock), plus a Word-specific post-pass. **Not** a custom bidi algorithm.
- **Arabic joining:** handled by HarfRust's Arabic/USE shaper with explicit
  pre/post context so joining survives run/format splits (see below).
- **No kashida/tatweel justification anywhere** (searched `kashida|tatweel`:
  only hits are the tatweel character U+0640 listed as a word character in
  `doc/src/bidi.rs:27` and the `is_word_char` test). Justification stretches
  spaces only (§8).

### 7.2 Shaping pipeline (`crates/fonts/src/lib.rs`)

- `pub fn shape(face, text, features, map) -> Vec<ShapedGlyph>` (:126) —
  `ShapedGlyph { gid, cluster (byte offset), x_advance, x_offset, y_offset }`
  in font units. Doc comment: "Glyphs come in logical order: right-to-left runs
  are shaped right to left, then their clusters put back in text order (each
  cluster's glyphs keep the shaper's order); line layout reorders them visually."
- `pub struct ShapeContext<'a> { before, after }` (:134) — "The text shown on
  either side of what is being shaped. Only a letter's form depends on it: the
  letters of an Arabic word join across a change of formatting, so each piece has
  to know what it continues (#4093)." `shape_in` (:147) threads it through;
  `ShapeContext::at_edges_of` supplies it only at the piece's edges.
- `pub fn shape_run(face, text, features, map, rtl)` (:167) / `shape_run_in`
  (:172) — "Right-to-left runs get Arabic joining, mirrored brackets and
  right-to-left mark positioning"; RTL output is regrouped cluster-by-cluster
  from visual (descending-cluster) order back to logical order.
- `fn shape_dir` (:~200) — the core: `face.hb()` → `harfrust::FontRef`, then
  **one shaping call per script run** (`script::script_runs`, see below),
  `UnicodeBuffer`, `buf.set_pre_context` / `set_post_context`,
  `buf.guess_segment_properties()`, `buf.set_direction(RightToLeft|LeftToRight)`,
  cached `ShapePlan` (thread-local, max 64, `shape_plan`, `PlanFace` keyed by
  face id + font-data pointer/length + face index), `shaper.shape(buf,
  ShapeOptions::new().plan(…).features(features))`. OpenType features via
  `pub fn feature(tag)` / `feature_value` (`"liga"`, `"-kern"`, `"ss01"`, `ssty`).
- `fn direction_runs(text)` (:~95) — maximal runs of one direction from
  `is_rtl(c)` (strong R/AL via `unicode_bidi::bidi_class`, fast path
  `c >= '\u{590}'`); neutrals join the run they are in.
- `pub fn is_rtl(c)` (:88), `pub fn first_glyph(face, chars)` (:313).
- `FaceRef` / `FontFace` (`src/fontdb/face.rs`): `pub shaper:
  harfrust::ShaperData` (:85), `pub instance: Option<harfrust::ShaperInstance>`
  (:90), `pub fn hb()` (:208, `harfrust::FontRef::from_index`), `has_layout_tables`
  (:370, "Does the face carry OpenType glyph substitution (GSUB)? Complex scripts
  (Myanmar, Khmer, …)"), `vertical_metrics`, advance-width via skrifa
  `glyph_metrics`.

### 7.3 Script itemisation (`crates/fonts/src/script.rs`)

- `script_runs(text)` — maximal single-script byte ranges
  (`unicode-script 0.5`, `Script`); Common/Inherited/Unknown join neighbours;
  Hiragana/Katakana/Bopomofo fold into Han. Rationale in the file: "A shaper
  picks its script-specific engine (the Myanmar, Khmer, Indic or Universal
  Shaping Engine reordering…) from the run's script, so text mixing scripts in
  one face must be shaped one script at a time."
- `joins_cursively(c)` — Arabic, Syriac, Mongolian, N'Ko, Adlam, Mandaic,
  Manichaean, Hanifi Rohingya, Sogdian, Chorasmian, Old Uyghur, Psalter Pahlavi,
  Phags-Pa (`c.script()` in that set, `c >= '\u{0600}'`).
- `needs_layout_tables(c)` — scripts whose shaping needs OpenType layout tables,
  **including Arabic and Syriac** (plus Myanmar, Khmer, Indic scripts, Thai, Lao,
  Tibetan, Tai Tham, Balinese, Javanese).
- `script_fallbacks(c)` / `fallback_rank(c, family)` — per-script preferred
  families. **Note: Arabic has NO entry in `script_fallbacks`** (the `match`
  covers Myanmar, Khmer, Devanagari, Bengali, Thai, Lao, Tamil/Telugu/Kannada/
  Malayalam/Gujarati/Gurmukhi/Oriya, else `&[]`); Arabic fallback is handled
  instead by the generic RTL path in `fontdb/fallback.rs` (below) and by
  `word.rs` name substitution. `is_emoji(c)` with `COLOR_EMOJI` list.

### 7.4 Font database, substitution, fallback (`crates/fonts/src/fontdb*`, `word.rs`)

- `FontDb` (`src/fontdb.rs`): bundled OFL fonts + optional craft-fonts faces +
  user fonts + installed system fonts (catalogued lazily on first lookup,
  native only). `with_font_dirs`, `with_static_fonts`; `GLOBAL: OnceLock<FontDb>`;
  bounded FIFO caches for outlines/hinting/shape plans; `FallBackCache` /
  `RunFallbackCache` / `DiagramFallbackCache`; `SysFallback` + `CoverageIndex`
  (per-file cmap coverage read on demand).
- **Bundled fonts** (`assets/fonts/`, `src/fontdb/face.rs::BUNDLED`): Inter
  (Regular/Medium/SemiBold), JetBrains Mono, Source Sans 3 (Regular/Bold/It/
  Semibold), Source Serif 4 (Regular/Bold/It/BoldIt/Semibold). **No Arabic font
  is bundled in `assets/fonts/`.** `DEFAULT_FAMILY = "Source Serif 4"`
  (`fonts/src/lib.rs:56`).
- **Arabic without system fonts** comes only from the optional craft-fonts build
  input: `fontdb.rs:141-144` — "then the craft-fonts Japanese faces… then the
  other craft-fonts faces: Simplified Chinese… and **Arabic, so Arabic and
  Persian text draws without system fonts (#1652)** (all empty without
  `CRAFT_FONTS_DIR`)". On the web, `apps/wordcraft-web/src/web/font_store.rs`
  supplies fonts; on desktop, system font dirs are scanned
  (`names::system_font_dirs`).
- **Substitution by name** (`src/word.rs`, 1,206 lines): `substitutes(family)`,
  `substitutes_by_name`, `substitute(db, family)`, `metric_compatible`,
  `has_named_substitutes` / `has_own_substitutes` / `has_installed_substitute`.
  Arabic/Persian lists (name-matched only):
  - `NASKH` (:86): `["Noto Naskh Arabic", "XB Zar", "XB Niloofar", "Amiri",
    "Vazirmatn", "Noto Sans Arabic", "DejaVu Sans", "Source Serif 4"]` — for
    "B Nazanin, B Lotus, B Zar, Traditional Arabic" and similar.
  - `ARABIC_SANS` (:87): `["Vazirmatn", "Sahel", "Shabnam", "Samim",
    "Noto Sans Arabic", "Noto Naskh Arabic", "DejaVu Sans", "Source Sans 3"]`.
  - Name predicates (:272-354): "simplified arabic", "traditional arabic",
    "arabic typesetting", "adobe arabic", "times new roman (arabic)",
    "arabic transparent", etc. **"Simplified Arabic" is recognised as a name
    and mapped to the Naskh list — but Simplified Arabic itself is not bundled
    and is not in the substitute lists; if it is not installed, text falls to
    Noto Naskh Arabic / Amiri / Vazirmatn, which have different metrics.**
  - Latin metric twins: Times New Roman → Liberation Serif / Tinos / Source
    Serif 4; Arial → Carlito / Liberation Sans; Courier New → Liberation Mono
    class (`METRIC_TWINS`). No metric twin exists for any Arabic font.
- **Fallback search** (`src/fontdb/fallback.rs`): `fallback_order` ranks by
  (RTL-ness, shaping/layout-table need, family preference); for RTL/Arabic
  characters (`is_rtl(c) || arabic_block(c)`, :166, :304) it prefers
  `RTL_FALLBACKS` and warns "fonts (that breaks Arabic joining)" (:164) —
  i.e. the code knows per-character fallback breaks joining, and the run-level
  fallback (`fallback_for`, :~300) requires one face covering **all** chars of
  the run. `fallback_data.rs` holds `arabic_block`, `RTL_FALLBACKS`,
  `BALLOT_BOXES`, `DiagramFallbackKey`.
- **WOFF/WOFF2 user fonts:** `wuff 0.2.9` + `brotli-decompressor 5`
  (`Cargo.toml`); user-added fonts load from the settings folder at startup
  (`apps/wordcraft/Cargo.toml` comment, #582; `fontdb/user.rs`:
  `decode_font_file`, `sniff`, `MAX_FONT_FILE_BYTES`).
- **OpenType MATH:** `fonts/src/math.rs`, `word.rs` line-metrics helpers
  (`line_metrics`, `one_em`).

### 7.5 Bidi — model vs layout (two layers)

- **Model classification** (`crates/doc/src/bidi.rs`, 100 lines): cheap predicates
  only — "The full Unicode Bidirectional Algorithm (UAX #9) runs in layout;
  this module only answers the cheap questions the model and the engine need."
  `is_rtl_script(c)` (ranges 0x0590–0x08FF, 0xFB1D–0xFDFF, 0xFE70–0xFEFF,
  0x10800–0x10FFF, 0x1E800–0x1EFFF — Hebrew, Arabic incl. presentation forms,
  Syriac, Thaana…), `is_complex_script(c)` (RTL + Indic 0x0900–0x0EFF),
  `is_word_char(c)` (letters/digits + ZWNJ U+200C, ZWJ U+200D, tatweel U+0640,
  Arabic combining marks — so Persian/Arabic words select/move as one word),
  `has_rtl(text)`, `first_strong_is_rtl(text)` (UAX #9 P2/P3, incl. explicit
  U+200F/U+200E handling).
- **Full algorithm** (`crates/layout/src/para/bidi.rs`): `pub fn bidi_levels(text,
  rtl_para) -> Vec<u8>` — `unicode_bidi::ParagraphBidiInfo::new(text,
  Some(level))` with base level RTL iff `rtl_para`, levels per byte (UAX #9 up
  to I2); empty fast path when LTR and no RTL chars. Then the Word-specific
  post-pass `keep_latin_text_together` (:~50, #2150): Latin runs keep their
  digits/spaces/punctuation ("2-naphthol", "Windows 11" after a Persian word)
  instead of UAX #9's default reassignment; handles explicit embeddings/
  isolates, NSM marks (rule W1), sentence punctuation at edges.
  `pub fn visual_order(levels) -> Vec<usize>` — UAX #9 rule L2 (highest level
  down to lowest odd, reverse runs at/above each level). `Dir` enum
  (`Para` / `Own(&[u8])` / `Guess`), `strong_rtl(c)`.
  `ParaLayout.bidi_levels: Vec<u8>` is stored per paragraph
  (`para.rs`: "Bidi embedding level of each byte of the paragraph text (UAX #9,
  before the per-line rule L1). Empty when the paragraph is plain left-to-right
  text.").
- **Where bidi is consumed:** `para/lines.rs` (`use super::bidi::{even_row,
  reorder_line}`), `para/paragraph.rs` (building), `para/builder.rs`;
  `layout/src/lib.rs` re-exports `para::{bidi_levels, visual_order}`.
  **RTL paragraph layout:** `para/lines.rs` `Breaker.rtl_para` — "A right-to-left
  paragraph is laid out from its start edge, as if mirrored: indents, tabs, the
  list label and alignment are measured from the right. Lines are mirrored back
  (and bidirectional text reordered) once broken; floating objects are mirrored
  in." Section RTL columns: `doc/src/section.rs:958-979`.
- **UI mirroring is separate:** `crates/ui-egui/src/rtl.rs` mirrors the
  *interface* for an RTL interface language (Arabic) via egui
  `Layout::prefer_right_to_left` / `Style::right_to_left`; "The document itself
  is never mirrored: its direction belongs to the document."
- **Numerals:** `LayoutOptions.numeral: NumeralMode` (`layout/src/lib.rs:127-189`):
  `Arabic` (Western digits), `Hindi` (Eastern Arabic-Indic digits),
  `Context` (Hindi in/around RTL text, Western elsewhere), `System`
  (Hindi when the system locale is an Arabic-script language — Arabic, Persian,
  Urdu, Pashto, Sindhi, Kurdish — else Western). Resolved via
  `NumeralMode::resolve(system_locale)`.
- **Tests:** `crates/layout/src/tests/bidi.rs` (895 lines),
  `crates/docx/tests/it/bidi.rs` + `bidi_runs.rs`,
  `section_text_direction.rs`; `fonts/src/lib.rs` test
  `is_rtl_matches_the_bidi_class` (exhaustive over all code points).

### 7.6 What is NOT there (read, not assumed)

- No `rustybuzz`, no C HarfBuzz, no `ttf-parser` as a direct shaping path
  (ttf-parser appears only as a transitive dep Krilla's unused `simple-text`
  would have pulled in; `docs/shared-pdf.md` says it is deliberately not built).
- No kashida justification, no tatweel insertion, no Arabic-specific line
  stretching: `justify.rs` / `lines.rs:813` `justify_line` distribute slack over
  **spaces** (Justify) or **all clusters incl. spaces** (Distribute) only.
- No Arabic entry in `script_fallbacks`; no metric-compatible Arabic substitute;
  no bundled Arabic font in `assets/fonts/` (Arabic coverage depends on
  craft-fonts build input or installed system fonts).
- No `w:kinsoku`-style Arabic rules; `kinsoku.rs` is CJK-only. No
  `characterSpacingControl` Arabic handling beyond the settings flag.

---

## 8. Line breaking, paragraph layout, page breaking — exact algorithms/files

### 8.1 Paragraph build (`crates/layout/src/para/`)

| File | Role |
|---|---|
| `paragraph.rs` (968 lines) | `layout_para` — entry: resolve runs (`resolve.rs`), shape clusters, build `ParaLayout`. `word_widths` (word widths measured once, re-measured beside floats). |
| `builder.rs` (895 lines) | Builds clusters/glyphs/styles from shaped runs; `left_out` (what layout leaves out: hidden/deleted text). |
| `chars.rs` (254 lines) | Per-character face resolution: `substitute_face`, `east_asian_substitute_face`, `lookup_family`, `ligature_features`, `remap_range`, `thai_run_face`, `caps_char`/`push_caps` (All Caps mapping keeps clusters pointing at the original string — see `fonts::shape` `map` param), `draws_something`, `reported_font_name`. |
| `model.rs` | `ParaLayout` fields, `Cluster`/`ClKind`, `Glyph`, `Line`, `LineEnd`, `ParaEnv`, `StyleRun`, `Label`, `RubyLayout`, `VisCl`, `Enclosed`, `PARA_MARK_WIDTH`. `ParaLayout` carries `glyphs`, `clusters`, `lines`, `label`, `height`, `text_len`, `joined_cluster_starts` ("Drawing segments that start inside a whole-paragraph grapheme/complex-script cluster. Font or run formatting can split the drawing, but cannot introduce an edit/wrap stop"), `has_page_fields`, `notes`, `issues`, `drop_cap`, `hyph_after`, `bidi_levels`. |
| `lines.rs` (1,273 lines) | **Line breaking.** `Breaker` struct + `break_lines(pl, env, mark_style, level)`. |
| `bidi.rs` | §7.5. |
| `justify.rs` | Justification helpers (below). |
| `tabs.rs` | `next_tab`, `resolve_tab`, `ptab_stop`, `pl_text_at`; decimal/centre/right/left tab stops, leaders. |
| `grid.rs` | Document grid (`Grid`, `Exclusion`, `is_east_asian`) — line-pitch snapping. |
| `proof.rs` | Proofing runs per paragraph (`proof_runs`, `paragraph_issues`, `lang_at`). |

### 8.2 Line-breaking algorithm (`para/lines.rs`)

**First-fit greedy, explicitly documented as such** (`layout/src/lib.rs`:
"first-fit line breaking, as word processors do"; `para.rs` header: "break
lines (first-fit, as word processors do)"). **Not** Knuth–Plass / total-fit.
Mechanics (read from `lines.rs`):

- `Breaker` holds the paragraph's resolved props, exclusions (float wrap areas),
  `width`, `first_left`/`base_right`, `default_tab`, `tab_origin`, `hyph_limit`,
  pre-measured `widths: Vec<f32>` (one per word), `rtl_para`, `grid`, `bidi`,
  `shrink_spaces` (compat ≥ 15 only), `expand_break`, `zone`
  (`HYPHENATION_ZONE = 0.25"`, `justify.rs`), `hcache` (hyphen glyph cache).
- Scanning: `scan()` / `step()` / `cluster()` walk clusters; `tab()` /
  `place_tab()` handle tab stops; `wrap()` ends a line; `break_long_word()`
  splits an over-long word; `note_break()` handles footnote-reference breaks;
  `end_display()` / `empty_last_line()` / `hang_drop_cap()` handle edge cases.
- Break opportunities come from `unicode-linebreak 0.1.5` (workspace dep, used
  via `unicode-segmentation 1` for words/graphemes) plus soft hyphens and
  automatic hyphenation points (`justify.rs::hyphenation_points`: soft hyphens
  always; dictionary/pattern hyphenation per run language when auto-hyphenation
  is on; Vietnamese excluded). `settle_clusters`, `extents`, `measure`
  compute line widths; `content_end` / `line_end_kern` handle trailing-space
  hanging and end-of-line kerning.
- **Justified-line fitting (Word 2013+, compat 15):** `justify.rs::space_room`
  ("at most a quarter of the spaces' width, and at most 0.355 of the word's
  own… Measured in Word for Mac") and `shrink_line_spaces` (take up to
  `MAX_SPACE_SHRINK = 0.25` of inner spaces, proportionally, never trailing
  spaces) let a word overrun the line and still fit by shrinking spaces.
  `lines.rs:207`: `shrink_spaces: rp.align == Align::Justify &&
  settings.compat_mode >= COMPAT_MODE_CURRENT`.
- **Alignment/justification of the finished line** (`lines.rs:613-657`):
  `align()`; `justify = display.is_none() && ((align == Justify && stretch_end)
  || align == Distribute)`; `justify_line(pl, xs, …, distribute)` (:813)
  distributes `slack` over spaces (Justify) or over every inter-cluster gap
  (Distribute). A justified line ending in a manual line break is stretched
  unless `w:doNotExpandShiftReturn` (`expand_break`, `settings.rs:144`).
- **RTL:** lines are built in logical order from the start (right) edge and
  mirrored back; `mirrored_exclusions` mirrors float exclusions;
  `even_row`/`reorder_line` (from `para/bidi.rs`) produce visual order per line.
- **Tabs:** `tabs.rs` resolves each tab against `TabStop`s (incl. positional
  tabs `PTabAlign`/`PTabBase`), decimal tabs align on the decimal separator
  (`width_to_decimal`).

### 8.3 Pagination / page breaking (`flow.rs`, `page.rs`, `pass.rs`, `cache.rs`)

- `flow.rs::place_para_in_flow` (:1046) is the per-paragraph page-placement
  driver: `keep_together` → `keep_again` → `fit_lines` → `settled_end`
  (widow/orphan) → `emit` → `after_lines` → `finish`; overflow lines,
  column balancing, late floats (`place_due`/`settle_late`/`recheck_late`),
  footnote boxes per line (`notes_on_line`, `notes_limit`, `notes_split`,
  `add_notes`), line numbers (`line_numbers`).
- `page.rs::PageBuilder` assembles a page: body, footnotes (`flush_notes`,
  `notes_h`), vertical alignment (`justify_page` :276 — justified vertical
  alignment shares leftover room equally; `PageVAlign::Justify`).
- `pass.rs::layout_pass` + `cache.rs::MAX_PAGE_REF_PASSES` /
  `MAX_TOTAL_PASSES`: repeated passes until PAGE/PAGEREF/TOC numbers settle;
  `headers.rs::headers_footers` runs after pagination (headers/footers are
  laid out per page once page numbers are known); `notes.rs::footnote_pages`
  maps footnote ids → pages.
- Columns: `section.rs::Columns` + `flow.rs` column balancing; RTL sections
  mirror column order (`section.rs:979`).
- **No Knuth–Plass, no global page optimisation:** pagination is sequential,
  paragraph-by-paragraph, with local keep/widow/orphan repairs and bounded
  re-passes for page references only.

---

## 9. Tables, images, footnotes/endnotes, headers/footers, lists, fields

| Feature | Implementation (files) | Status / notes from the code |
|---|---|---|
| Tables — model | `doc/src/table.rs`, `doc/src/props/table_props.rs`, `doc/src/styles.rs` (`TableStyleParts`, `TableStyleProps`) | Grid, spans, cell margins, table styles with banded rows. |
| Tables — layout | `layout/src/table.rs` (1,950 lines: `layout_table`, `layout_table_rows`, `split_row`, `measure_table_columns`, `autofit_widths`, `autofit`, `preferred_grid`, `apply_cell_widths`/`apply_pct_widths`, `cell_borders`, `grow_vertical_merges`, `line_split`), `layout/src/table_flow.rs` | Autofit (fixed/auto layout), percentage widths, header-row repeat and row split across pages are implemented; `docs/layout-parity.md` lists open items: "Floating tables across header and body", "Legacy table contextual spacing". |
| Images / pictures | Model: `doc/src/para/inline_object.rs`, `doc/src/graphic.rs`, `doc/src/picfx.rs`, `geom/src/picture.rs` (1,357 lines, decode within a memory budget). Layout: `layout/src/floats.rs`, `boxes.rs`, `display/objects.rs`, `metafile.rs` (WMF/EMF via `craft-metafile`). Render: `render/src/media.rs`. PDF: `pdf/src/picture.rs`. Strict mode reports missing/unsupported pictures (`layout/src/strict.rs`, `missing.rs`). | External targets are never fetched (README: "An external picture target is never fetched: it is reported, not loaded"). |
| Footnotes / endnotes | Model: `doc/src/parts.rs` (`PartKind::Footnote/Endnote`, `NoteSeparators`), `doc/src/section.rs` (`NoteProps`, `NoteOptions`, `NotePos`, `NoteRestart`). Layout: `layout/src/notes.rs` (`note_info`, `note_numbers`, `footnote_pages`, `NoteBox::split/cuts/kept_cuts`, `place_endnotes`, `para_notes`, `table_notes`); flow integration in `flow.rs` (`notes_on_line`, `add_notes`) and `page.rs` (`flush_notes`). Fields: `layout/src/fields.rs::NoteNum::note_mark` (number formatting). | Footnote splitting across pages with widow control inside notes (`page.rs:198`) is implemented. |
| Headers / footers | Model: `doc/src/section.rs::HeaderSet` (default/first/even). Layout: `layout/src/headers.rs` (`headers_footers`, `section_side`, `header_table_areas`, `mirror_even_pages`, `bookmark_pages`). | First-page / odd-even / mirror margins handled; `docs/layout-parity.md`: "Header margin anchors", "Footer page tables" are open items. |
| Lists / numbering | Model: `doc/src/numbering.rs` (912 lines: `Numbering`, `Level`, `Counters`), `doc/src/props/para_props.rs::NumRef`. Layout: `para/lines.rs::place_label`, `para/paragraph.rs` (label measurement), `doc/src/locale_number.rs` + `cjk_numbers.rs` (number formatting incl. CJK). | Multilevel, restart, set-value, custom formats per README. |
| Fields — TOC / PAGE | Model: `doc/src/fields.rs` (`FieldRange`). Layout: `layout/src/fields.rs` (`field_text`, `field_text_on`, `field_number`, `pageref_page`, `format_switch`, `case_switches`, `dollar_text`, `field_code_text`, `reference_link`, `FieldCtx` with `page_at`, `note_mark`). Engine: TOC building in `crates/engine/src/cmd/` (references commands). | PAGE/PAGEREF/NUMPAGES resolve through the multi-pass layout (`pass.rs`); TOC field *results* are preserved on import (`docs/file-format-parity.md`: "Imported TOC result preservation", "Cached field result formatting"); TOC *regeneration* is an engine command, not a layout primitive. |
| Text boxes | Model: `doc/src/parts.rs::TextBody`, `para/float.rs`. Layout: `layout/src/textbox.rs`, `boxes.rs`, `flow.rs::place_page_text_frame`. | Linked text-box chains (`Document::text_box_chains`). |
| Drop caps, line numbers, columns, sections | Layout: `para.rs::drop_cap`, `flow.rs::line_numbers`, `section.rs::Columns`, `page.rs`. | Implemented; see `docs/layout-parity.md` for open edge cases ("List-label line spacing", "Contextual paragraph spacing"). |
| Charts / SmartArt / equations | Model: `doc/src/chart.rs`, `smart_art.rs`, `math.rs`. Layout: `layout/src/math/`, `wordart.rs`. DOCX: `docx/src/lib.rs::chart_items` / `smart_art_items`. | Charts are re-drawn from `ChartSpec` (not embedded as pictures); SmartArt likewise. |
| Track changes / comments | Model: `doc/src/review.rs`. Layout: `layout/src/balloons/`. | Comment balloons in margin; tracked deletions hidden per `HideDeleted`. |

### 9.1 Missing / stubbed

- **No `todo!` / `unimplemented!` in the engine crates at all** — they are
  denied by clippy (`clippy::todo`, `clippy::unimplemented` are `deny` in every
  crate `lib.rs`; the only hits for those strings are the lint attributes
  themselves). A `grep` for `TODO|FIXME|XXX` across `layout/`, `fonts/`,
  `docx/`, `pdf/`, `doc/` returned **no** hits (the earlier combined grep
  output was empty for that pattern). Gaps are therefore tracked in docs, not
  in code markers:
  - `docs/gaps.md` ("Where WordCraft falls short of Word") — ranked list, §"Ranked"
    and §"By kind"; README summarises the project as ~60% ready for real work.
  - `docs/layout-parity.md` — open layout items (see table above + "Missing
    black-circle glyphs", "Missing ballot boxes", "Floating tables across header
    and body", "List-label line spacing", "Legacy table contextual spacing",
    "Contextual paragraph spacing", "Header margin anchors", "Footer page
    tables", "Validation fonts", "Diagram font fallback", "Graphemes across
    drawing segments").
  - `docs/file-format-parity.md` — open format items ("Drawing payloads",
    "Legacy DOC/DOT document properties", "Note conversion", "Paragraph-default
    preservation", "Saving many content controls", "Field arguments",
    "Citation refresh source lookups", "PDF figure lookup work").
  - Unimplemented *Word catalog* commands are not code stubs: they are
    registered as disabled in the UI
    (`ui-egui/src/app/command_board.rs::unimplemented_catalog_commands`, test
    `unimplemented_catalog_commands_publish_disabled_state`, #7310; ribbon test
    `unimplemented_stub_ribbon_buttons_are_disabled` for Dictate, Ink to Math,
    Translate, Block Authors).
- **Passthrough, not stubs:** unmodelled OOXML is preserved byte-for-byte in
  `Document.passthrough` and re-emitted on save (§3), so round-tripping does not
  silently drop it.

---

## 10. PDF export (`wordcraft-pdf`, L3)

- **Entry:** `crates/pdf/src/export.rs` — `pub fn export(doc, opts) ->
  Result<Vec<u8>, PdfError>` runs the **same** `wordcraft_layout::layout()`
  as the screen path, then `export_layout_inner` → `write_attempt` →
  `Exporter`. `pub fn export_layout(doc, lay, opts)` reuses an existing layout.
  Same display list as screen: `wordcraft_layout::display::page_display`
  (`pdf/src/lib.rs` doc comment).
- **PDF library:** **`craft-pdf`** (craft-libs, `write` feature only) over
  **Krilla 0.8.2** (git-patched from craft-libs; `[patch.crates-io]` in root
  `Cargo.toml`). `docs/shared-pdf.md`: "Krilla remains 0.8.2 with raster-image
  support only… its naive `simple-text` shaping and the unmaintained `rustybuzz`
  and `ttf-parser` crates behind it are **not built**. WordCraft shapes text
  itself and hands Krilla positioned glyphs, so it does not enable the shared
  `write-simple-text` feature." No embedded-PDF-pages support (`write-pdf`
  feature off). Hayro (`hayro-syntax 0.7.2`, `hayro-interpret 0.7.0`,
  `hayro-cmap 0.1`) is a **dev-dependency only** (PDF test verification).
- **What is written** (`pdf/src/lib.rs` doc + `exporter.rs` 470 lines,
  `glyphs.rs` 154 lines, `paint.rs`, `picture.rs`, `tags.rs`, `metadata.rs`,
  `options.rs`, `imposition.rs`): real selectable text with embedded subsetted
  fonts + Unicode mapping from paragraph text; synthetic bold (fill + stroke)
  and italic (skew) following the renderer; fills/rules/underlines (solid,
  dotted, dashed, double, wave), shapes, pictures (JPEG passed through, rest
  embedded losslessly; WMF/EMF as vector paths + embedded bitmaps) with crop
  and opacity; page colour, watermark; link annotations (URL + `#bookmark`);
  outline from headings; metadata (title/author/subject/keywords/language/
  creation date); tagged PDF best-effort (one structure element per paragraph,
  `H1`–`H6`, `Figure` with alt text; headers/footers/decorations/watermark as
  artifacts); imposition (single/booklet, sheet copies, collation).
- **RTL in PDF:** `pdf/src/glyphs.rs` — `left_to_right`, `split_clusters`,
  `visual_order` (:83, "Indices of a run's glyphs in visual order, left to
  right…"), `baseline`, `cluster_ends`; RTL detection reuses
  `wordcraft_fonts::is_rtl` (:110, :116). The PDF writer receives positioned
  glyphs in visual order from the layout display list; the Unicode mapping is
  taken from paragraph text (logical order), so extraction order vs visual
  order depends on `glyphs.rs`'s cluster handling — a fidelity-sensitive spot
  for Arabic (see §13).
- **Failure handling:** bounded retry — a font Krilla cannot subset fails the
  whole export, so that font's glyphs are drawn as outlines instead and the
  document rewritten (max `MAX_OUTLINED_FONTS = 32`, `export.rs`); sizes
  clamped, unknown fonts/undecodable pictures skipped (grey box). Strict mode
  (`file.exportPdf` with `strict: true`, CLI `convert --strict`, exit code 3)
  refuses to write if a drawn character has no glyph or a picture is left out.
- **Not a separate layout path:** PDF uses the layout engine; pagination
  differences between screen and PDF can therefore only come from
  `LayoutOptions` differences (e.g. markup/comments), not from a second engine.
  Screen rasterisation (`wordcraft-render`, vello_cpu) and PDF share the display
  list but not the backend.

---

## 11. External dependencies with versions

From root `Cargo.toml` `[workspace.dependencies]` and `Cargo.lock` (resolved
versions; where the lock lists several versions, the one the workspace pins is
given first):

| Area | Crate | Version |
|---|---|---|
| XML | `quick-xml` | **0.41.0** (lock also 0.42.0) |
| ZIP | `zip` | **3.0.0** (workspace, deflate only; lock also 9.1.0) |
| Fonts — parsing/metrics | `skrifa` | **0.47.0** (lock also 0.42.1, 0.44.0, 0.49.0) |
| Fonts — shaping | `harfrust` | **0.13.3** (workspace `0.13`; lock also 0.12.0). `harfbuzz 15.0.0` appears in lock as harfrust's version string suffix (`0.1.0+harfbuzz-15.0.0` — a related crate entry). |
| Fonts — WOFF/WOFF2 | `wuff` 0.2.9, `brotli-decompressor` 5 | as pinned |
| Text algorithms | `unicode-bidi` **0.3.18**, `unicode-linebreak` **0.1.5**, `unicode-segmentation` 1, `unicode-script` 0.5 | as pinned |
| Geometry | `kurbo` 0.13 (serde feature) | |
| Raster | `vello_cpu` **0.2.0** | |
| PDF | `krilla` **0.8.2** (git-patched, craft-libs), `craft-pdf` 0.1.0 (git, `write` feature) | |
| UI | `egui` / `eframe` / `egui_extras` / `egui_kittest` **0.37.0** (storytold fork, rev `07c20531…`); `winit` 0.30 (storytold fork, rev `0dfcec0e…`); `rfd` 0.17; `arboard` 3.7; `web-time` 1.1; `sys-locale` 0.3 | |
| WASM | `wasm-bindgen` 0.2.129, `wasm-bindgen-futures` 0.4.79, `js-sys` 0.3, `web-sys` 0.3 | |
| Serialisation | `serde` 1 (derive, rc), `serde_json` 1 (float_roundtrip) | |
| Misc foundation | `thiserror` 2, `log` 0.4, `chrono` 0.4.45, `regex` 1, `regex-automata` 0.4, `rayon` 1, `image` 0.25, `base64` 0.23, `encoding_rs` 0.8, `cfb` 0.15, `miniz_oxide` 0.9, `aes` 0.9, `sha1` 0.11, `sha2` 0.11, `hmac` 0.13, `zeroize` 1, `getrandom` 0.3, `libc` 0.2, `proptest` 1 | |
| Shared (git, craft-libs rev `d73e274a01408ef433a291a667e6014937d72165`) | `craft-proof`, `craft-wordmodel`, `craft-docx`, `craft-pdf`, `craft-zip`, `craft-xml`, `craft-rtf`, `craft-odf`, `craft-markdown`, `craft-html`, `craft-latex`, `craft-math`, `craft-mime`, `craft-sheet`, `craft-ods`, `craft-xls`, `craft-xlsx`, `craft-flow`, `craft-doc-binary`, `craft-metafile`, `craft-font-store`, `craft-font-catalog`, `craft-ssip`, `craft-codepage`, `craft`, `craft-keymap`, `craft-mcp-server`, `craft-nightly`, `craft-image-codecs`, `craft-tiff` — all `=0.1.0` at that rev | |
| Spelling/hyphenation data | craft-i18n `language-data/` at the commit in `craft-i18n.rev` (build input, not a Cargo dep) | |

---

## 12. What runs in the browser vs native

| Piece | Native (desktop/CLI) | Browser (WASM) |
|---|---|---|
| Engine, model, layout, fonts, shaping, PDF | Same Rust crates (`doc`, `fonts`, `layout`, `docx`, `pdf`, `engine`, `render`). No platform-specific layout code path; `#[cfg(target_arch = "wasm32")]` only swaps clocks (`js-sys`, `web-time`), disables thread use (`render::default_threads` returns 0 on wasm; `vello_cpu` multithreading off), and disables native-only features (system font scan, file dialogs, self-update, `getrandom`/`craft-font-store` on some paths). | Same crates compiled to `wasm32-unknown-unknown`. |
| UI | `apps/wordcraft`: eframe + wgpu native window (winit; DirectX 12 default on 64-bit Windows, OpenGL on 32-bit Windows, Wayland/XWayland on Linux). | `apps/wordcraft-web`: eframe web runner on a single `<canvas>` (`index.html`), WebGPU with WebGL2 fallback; `craft` facade features `web-api`, `web-host`, `platform-browser`, `platform-appearance`, `platform-clipboard`, `print`, `settings`, `window`. The HTML shell is ~30 lines (canvas + loading div + trunk link); **there is no HTML/CSS document rendering** — the document is drawn by the same Rust display list on a canvas. |
| Fonts on web | System font dirs scanned (`fontdb/names.rs::system_font_dirs`). | `apps/wordcraft-web/src/web/font_store.rs` — fonts come from the web host/bridge, not a system scan. |
| CLI | `apps/wordcraft-cli`: `convert`/`text`/`inspect`/`render`/`run`/`commands`/`parity`/`mcp`/`zotero`; headless, no UI crate. | N/A (no CLI in the browser). |
| Control / MCP | `apps/wordcraft/src/control_server.rs`, `crates/ui-egui/src/control.rs`; `wordcraft-cli mcp` (requires `--automation-read-root` + `--automation-write-root`). | Browser host API (`craft` `web-api`/`web-host`) instead of the TCP control channel. |
| Spelling/grammar | `craft-proof` + Hunspell dictionaries / craft-i18n data; `espeak-ng`/`espeak`/Speech Dispatcher for Read Aloud (Linux). | Same proofing crates where they compile for wasm; speech via browser where applicable (not verified in this read). |

**Bottom line:** the fidelity-relevant code (DOCX → model → shaping → layout →
PDF) is **one Rust codebase**; the browser build differs only in hosting
(canvas + wgpu/WebGL), font sourcing, clocks and threading. A layout fix in
`crates/layout` or `crates/fonts` therefore fixes desktop, CLI and web together.
Conversely, nothing about Arabic fidelity can be fixed in HTML/CSS — there is
none in the document path.

---

## 13. What can be improved WITHOUT a full rewrite — ranked for Arabic fidelity

All items are tied to files/functions actually read. Ranked by
(expected Arabic-fidelity gain) ÷ (blast radius).

### 1. Bundle a real Arabic font and give Arabic a metric-stable substitute (highest leverage, smallest code change)

- **Evidence:** `assets/fonts/` contains only Inter, JetBrains Mono, Source
  Sans 3, Source Serif 4 — no Arabic face. Arabic rendering without system
  fonts depends entirely on the optional craft-fonts build input
  (`crates/fonts/src/fontdb.rs:141-144`, #1652). `crates/fonts/src/word.rs:86-87`
  maps Arabic/Persian document fonts (incl. "simplified arabic", :304) to
  `NASKH`/`ARABIC_SANS` lists (`Noto Naskh Arabic`, `Amiri`, `Vazirmatn`,
  `Noto Sans Arabic`…) — none of which is bundled, and none of which is
  metric-compatible with Simplified Arabic / Traditional Arabic / Times New
  Roman (Arabic). On a machine without those fonts installed, Arabic text
  silently re-flows at different widths — the single biggest source of
  page-count drift for Arabic theses.
- **Fix:** add an OFL Arabic face (e.g. Noto Naskh Arabic + Noto Sans Arabic,
  or Amiri) to `assets/fonts/` / `fontdb/face.rs::BUNDLED` (following the
  existing `BUNDLED` pattern and the `ATTRIBUTION.md` + `cargo xtask assets`
  rule), and/or ship the craft-fonts Arabic faces by default; add the chosen
  face to the `NASKH`/`ARABIC_SANS` lists in `word.rs` as first preference.
  Also record in `word.rs` that no metric twin exists for Arabic, so
  `metric_compatible` never claims one.
- **Risk:** font-licence/attribution process (AGENTS.md rules 24–25: fonts
  belong in craft-fonts; read `standards/licences.md` first). Layout code
  untouched.

### 2. Kashida-aware justification for justified Arabic paragraphs

- **Evidence:** justification today only stretches/shrinks **spaces**:
  `crates/layout/src/para/justify.rs` (`MAX_SPACE_SHRINK = 0.25`,
  `space_room`, `shrink_line_spaces`) and `crates/layout/src/para/lines.rs:813`
  `justify_line` (Justify → spaces; Distribute → all gaps). A grep for
  `kashida|tatweel` finds no justification logic — only U+0640 listed as a
  word character (`crates/doc/src/bidi.rs:27`). Word justifies Arabic primarily
  by elongating joining letters with kashida (and secondarily by space
  stretching); space-only justification is exactly the "words become spaced
  out / stretched apart" defect the user's thesis work checks for.
- **Fix (localised):** in `justify_line` / `shrink_line_spaces`, when the line
  contains Arabic joining letters (`fonts::script::joins_cursively`, already
  exists), distribute part of the slack as kashida elongation at join points
  instead of (or before) widening spaces — glyph advances for the elongated
  forms come from the already-shaped glyphs; the shaping layer already knows
  joining (`ShapeContext`, `shape_run_in`). Start with
  `Align::Justify` lines whose space-stretch would exceed a threshold, and
  keep `Distribute` semantics unchanged. Needs a shaping-aware hook: the
  kashida glyph (U+0640) advance from `wordcraft_fonts::shape`.
- **Risk:** medium — touches `lines.rs`/`justify.rs` only, but kashida
  placement interacts with HarfRust clusters; needs golden tests against
  Word's justified Arabic output.

### 3. Arabic entry in `script_fallbacks` + run-level fallback that never splits a joining word

- **Evidence:** `crates/fonts/src/script.rs::script_fallbacks` has **no Arabic
  arm** (Myanmar/Khmer/Indic/Thai/Lao only, else `&[]`), so Arabic falls back
  through the generic path. `crates/fonts/src/fontdb/fallback.rs:164` comments
  that per-character fallback "breaks Arabic joining", and the run fallback
  (:~300) already requires one face covering all chars — but the *preferred
  order* for Arabic is only `RTL_FALLBACKS` + `word.rs` name lists, with no
  script-specific ordering (contrast Thai/Myanmar, which get explicit lists).
  A mixed Arabic/Latin run in a font lacking Arabic can therefore pick a
  Latin-first fallback and shape the Arabic part in a second face mid-word.
- **Fix:** add `Script::Arabic => &["Traditional Arabic", "Simplified Arabic",
  "Noto Naskh Arabic", "Amiri", "Noto Sans Arabic", "Tahoma", "Arial", …]`
  to `script_fallbacks` (mirroring the existing per-script pattern), and make
  `fallback.rs::fallback_for` prefer a single face for a whole joining run
  (it already tries; the fix is ordering + a test that a joining Arabic word
  never splits faces). Small, testable in `fonts` alone.
- **Risk:** low.

### 4. Make `w:cs` / `w:rFonts/@w:cs` resolution actually drive face choice (verify the `cs` path end-to-end)

- **Evidence:** the model carries the complex-script properties faithfully —
  `CharProps.cs`, `font_cs`, `size_cs`, `bold_cs`, `italic_cs`, `lang_bidi`
  (`crates/doc/src/props/char_props.rs:319-342`) and `is_complex_script`
  (`doc/src/bidi.rs`) — and the DOCX tests cover `complex_script_inheritance`
  (`crates/docx/tests/it/complex_script_inheritance.rs`). But the layout-side
  consumer is `crates/layout/src/para/chars.rs` (`substitute_face`,
  `lookup_family`, `east_asian_substitute_face`) plus `resolve.rs`; whether a
  run with `font="Times New Roman"` + `font_cs="Simplified Arabic"` resolves
  its Arabic clusters to the `cs` face (rather than to the Latin face's
  fallback) is a single choke point. If it resolves wrong, every Arabic run in
  a Latin-font thesis shapes in the wrong face.
- **Fix:** read `chars.rs` + `resolve.rs` against a fixture (Times New Roman /
  Simplified Arabic, `cs` set) and, if the `cs` face is not preferred for
  Arabic-script clusters, change `substitute_face`/`lookup_family` to prefer
  `font_cs` for `is_complex_script` chars. Then add a regression test in
  `layout/src/tests/bidi.rs` (which already exists, 895 lines).
- **Risk:** low–medium; confined to `layout/src/para/chars.rs` +
  `doc/src/resolve.rs`.

### 5. Verify (and if needed fix) PDF visual-order / Unicode-mapping for RTL runs

- **Evidence:** PDF reuses the layout display list, but its glyph handling is
  separate: `crates/pdf/src/glyphs.rs` (`visual_order` :83, `split_clusters`,
  `left_to_right`, `baseline`, `cluster_ends`) re-derives visual order and
  `pdf/src/lib.rs` states the Unicode mapping is "taken from the paragraph
  text". If `visual_order` and the ToUnicode CMap disagree on an Arabic run
  (ligatures, presentation forms, mixed Arabic/Latin digits), the PDF looks
  right but copy-paste/search yields reversed or decomposed text — the classic
  Arabic-PDF defect — and page-number fields in headers/footers inherit it.
  `crates/pdf/src/tests.rs` (3,885 lines) is the place to check coverage.
- **Fix:** add a PDF round-trip test (write PDF → parse with the existing
  hayro dev-deps → extract text → compare with logical paragraph text) for a
  mixed Arabic/Latin justified paragraph with a PAGE field; fix in
  `glyphs.rs` only if it fails.
- **Risk:** low (test-first; no layout change unless the test fails).

### 6. (Next tier) Line-breaking: Arabic-aware break opportunities

- **Evidence:** breaks come from `unicode-linebreak 0.1.5` + hyphenation
  (`justify.rs::hyphenation_points`); Arabic has no hyphenation, so the only
  break points are spaces — correct in principle — but `unicode-linebreak`'s
  treatment of Arabic punctuation (، ؛ ؟), ZWJ/ZWNJ and tatweel-adjacent breaks
  is untested in-tree. `layout/src/tests/bidi.rs` + `para/lines.rs::Breaker`
  are the files. A targeted test (Arabic comma/semicolon line-end behaviour,
  no break after ZWJ, no break inside a joining word) costs little and would
  catch regressions; any fix would be in `lines.rs` break scanning, not in the
  algorithm (first-fit greedy is Word-like and should stay).

### 7. (Next tier) Page-count calibration hooks — `w:compat` / `characterSpacingControl`

- **Evidence:** layout already keys behaviour on compat mode
  (`settings.compat_mode >= COMPAT_MODE_CURRENT`, `lines.rs:207`;
  `doc/src/settings.rs:125,144` for `characterSpacingControl` /
  `doNotExpandShiftReturn`). Word's Arabic-relevant compat switches (e.g.
  `w:doNotExpandShiftReturn`, `w:useWord2010TableStyleRules`,
  `w:compatSetting compatibilityMode`) are read in settings; if a thesis
  file's compat settings are not honoured in `flow.rs`/`lines.rs`, pagination
  drifts. Audit `settings.rs` against the compat flags Word 2013 writes for
  Arabic documents and wire any missing ones into `LayoutOptions` — no
  engine change, settings + layout only.

### Explicitly NOT recommended (would be a rewrite)

- Replacing HarfRust with C HarfBuzz or a browser shaper; replacing
  `unicode-bidi` with a custom bidi implementation; replacing the first-fit
  breaker with Knuth–Plass; replacing the custom layout engine with a
  browser/CSS engine. All four are load-bearing, tested (layout tests alone
  are ~20k lines in `tests.rs`), and the Arabic gaps found are at the edges
  (fonts, justification, fallback ordering, PDF mapping), not in the core
  algorithms.

---

## 14. Index — who owns what

| Concern | Exact files / directories |
|---|---|
| DOCX zip/XML reading | **Not in this checkout** — `craft-docx`/`craft-wordmodel` in storytold/craft-libs rev `d73e274…` (git dep, `Cargo.toml`). Local bridge only: `crates/docx/src/lib.rs`, `crates/docx/src/model_bridge.rs`, `crates/docx/src/fit.rs`. Validation (not reading): `crates/validate/src/{scan,model,package,lib}.rs`. Entry dispatch: `crates/engine/src/io.rs` (`open_bytes`, `read_docx`, `save_bytes`). |
| OOXML part mapping (document/styles/numbering/footnotes/endnotes/headers/footers/settings/fontTable/sectPr/rels) | craft-libs `craft-docx` (not readable here). In-tree evidence of coverage: `crates/docx/tests/it/*.rs` (esp. `bidi.rs`, `bidi_runs.rs`, `section_*.rs`, `note_comments.rs`, `toc_ranges.rs`, `passthrough.rs`, `roundtrip.rs`). |
| Document model | `crates/doc/src/` — `document.rs`, `block.rs`, `para.rs`, `para/run.rs`, `para/inline_object.rs`, `para/float.rs`, `table.rs`, `section.rs`, `styles.rs`, `numbering.rs`, `parts.rs`, `fields.rs`, `props/{char_props,para_props,table_props}.rs`, `resolve.rs`, `settings.rs`, `bidi.rs`, `cluster.rs`. |
| Layout — paragraph/line breaking | `crates/layout/src/para.rs`, `crates/layout/src/para/{paragraph,builder,chars,model,lines,bidi,justify,tabs,grid,proof}.rs`. Algorithm: first-fit greedy (`lines.rs::Breaker`, `break_lines`). |
| Layout — pagination/page breaking | `crates/layout/src/{lib.rs:346 layout,flow.rs,page.rs,pass.rs,cache.rs,ctx.rs}`. Keep/widow/orphan: `flow.rs::{keep_together,keep_again,settled_end,strict_widow_control,next_first_line}`. |
| Layout — tables | `crates/layout/src/{table.rs,table_flow.rs}`. |
| Layout — footnotes/endnotes | `crates/layout/src/notes.rs`; model `crates/doc/src/{parts.rs,section.rs}`. |
| Layout — headers/footers | `crates/layout/src/headers.rs`; model `crates/doc/src/section.rs::HeaderSet`. |
| Layout — fields (TOC/PAGE/PAGEREF) | `crates/layout/src/fields.rs`; model `crates/doc/src/fields.rs`; TOC commands in `crates/engine/src/cmd/`. |
| Layout — display list (screen + PDF input) | `crates/layout/src/display.rs`, `crates/layout/src/display/{page,lines,glyphs,objects,paint,options}.rs` (`page_display`, `page_layers`). |
| Text shaping / measurement | `crates/fonts/src/lib.rs` (`shape`, `shape_in`, `shape_run[_in]`, `shape_dir`, `ShapeContext`, `direction_runs`, `is_rtl`), `crates/fonts/src/script.rs` (`script_runs`, `joins_cursively`, `needs_layout_tables`, `script_fallbacks`), `crates/fonts/src/fontdb/face.rs` (`FontFace.shaper: harfrust::ShaperData`, `hb()`). Libraries: `harfrust 0.13.3`, `skrifa 0.47`, `kurbo 0.13`. |
| Arabic / RTL handling | Model: `crates/doc/src/bidi.rs`, `crates/doc/src/props/char_props.rs:319-342` (`rtl`/`cs`/`font_cs`/`lang_bidi`), `crates/doc/src/props/para_props.rs:35,454-457` (`ParagraphTextDirection`, `bidi`), `crates/doc/src/section.rs:813-818,958-979` (`rtl`, RTL columns). Layout: `crates/layout/src/para/bidi.rs` (`bidi_levels`, `keep_latin_text_together`, `visual_order`), `crates/layout/src/para/lines.rs` (`rtl_para`), `crates/layout/src/lib.rs:127-189` (`NumeralMode`). Fonts: `crates/fonts/src/{script.rs,word.rs:83-87,272-354 (NASKH/ARABIC_SANS),fontdb/fallback.rs:164,304-308}`. UI only: `crates/ui-egui/src/rtl.rs`. Tests: `crates/layout/src/tests/bidi.rs`, `crates/docx/tests/it/{bidi,bidi_runs,section_text_direction,complex_script_inheritance}.rs`. |
| Font database / substitution / fallback | `crates/fonts/src/fontdb.rs`, `crates/fonts/src/fontdb/{face,fallback,fallback_data,lookup,names,catalog,user}.rs`, `crates/fonts/src/word.rs`, `crates/fonts/src/{color,math,download}.rs`. Bundled fonts: `assets/fonts/`. |
| Tables — layout | `crates/layout/src/table.rs`, `crates/layout/src/table_flow.rs` (see §9). |
| Footnote layout | `crates/layout/src/notes.rs`, `crates/layout/src/flow.rs` (`notes_on_line`, `add_notes`), `crates/layout/src/page.rs` (`flush_notes`). |
| PDF export | `crates/pdf/src/{lib,export,exporter,glyphs,paint,picture,tags,metadata,options,imposition}.rs`; writer `craft-pdf` + Krilla 0.8.2 (`docs/shared-pdf.md`). |
| Screen rendering | `crates/render/src/{lib,media,color_glyph,context_pool}.rs` (vello_cpu 0.2.0). |
| Engine / commands / I/O | `crates/engine/src/{lib,session,session.rs,cmd.rs,cmd/,io.rs,io_ext.rs,catalog.rs,keymap.rs,doc_state.rs}`. |
| UI (egui) | `crates/ui-egui/src/` (`lib.rs`, `app/`, `canvas.rs`, `ribbon/`, `rtl.rs`, `control.rs`, …). |
| Apps | `apps/wordcraft/src/` (desktop), `apps/wordcraft-cli/src/` (CLI), `apps/wordcraft-web/src/` + `Trunk.toml` + `index.html` (web). |
| Layering enforcement | `xtask/src/layers.rs` (`TABLE`, `check()`); run via `cargo xtask layers` / `cargo xtask ci`. |
| Known gaps (docs, not code) | `docs/gaps.md`, `docs/layout-parity.md`, `docs/file-format-parity.md`, `docs/parity-checklist.md`, `docs/target-app-parity.md`, `docs/architecture.md`. |

---

## Appendix — facts checked and not found (negative results, for the record)

- `grep -rn "todo!|unimplemented!"` over `crates/{layout,fonts,docx,pdf,doc}`:
  only the `#![deny(clippy::todo, clippy::unimplemented, …)]` lint attributes.
  No `TODO`/`FIXME`/`XXX` comments were found in those crates by grep.
- `grep -rn -i "kashida|tatweel"` over crates + `docs/layout-parity.md` +
  `docs/gaps.md`: only `doc/src/bidi.rs:27` (U+0640 as a word character) and
  justification-adjacent hits. No kashida justification exists.
- `grep -rn -i "rustybuzz|harfbuzz"`: `harfrust` is the only shaper;
  `rustybuzz` appears only in `docs/shared-pdf.md` as deliberately excluded.
- `crates/docx` has 3 source files; `crates/fonts` shaping entry is
  `fonts/src/lib.rs::shape*`; `crates/layout` paragraph engine is
  `layout/src/para/` (10 files).
- craft-libs source (`craft-docx`, `craft-wordmodel`, `craft-pdf`, …) is **not**
  present in this checkout or in `~/.cargo/git/checkouts/` (empty at read time);
  all statements about DOCX internals beyond the bridge are therefore marked
  as unverifiable here rather than asserted.
