# Reference Environment — Microsoft Word (ground truth for WordCraft fidelity)

Verified live 2026-12-03 ~21:14 CAT in the Win7 VM (booted from snapshot `office-spss-ready`).

## Machine
- **Host VM:** QEMU 8.2.2, TCG (no KVM), `-m 3072 -cpu max -smp 2`, SeaBIOS, VNC :1 (5901)
- **Disk:** `~/workspace/win7/win7-disk.qcow2` (14,875,295,744 B), snapshot `office-spss-ready` (835 MiB, 2026-11-26)
- **Boot:** `~/workspace/win7/boot.sh` — ALWAYS from the snapshot, no exceptions (snapshot restore rolls the whole disk back)
- **QEMU PID at verification:** 10252
- **Control server:** http://127.0.0.1:8900 (HTTP 200); transfer server 8897 (HTTP 200); receiver 8899 (HTTP 501 on GET = expected)

## Operating system (verified in-guest, `wmic os`)
- **Microsoft Windows 7 Professional, 32-bit, Version 6.1.7601** (SP1)
- **Locale:** 0409 (en-US), CodeSet 1252, computer name ELTAYEB-PC
- **User:** Eltayeb (local account, no password, auto-logon)

## Microsoft Word (verified in-guest, `wmic datafile`)
- **Microsoft Word 2013 SP1, 32-bit**
- **WINWORD.EXE version: 15.0.4569.1504**
- Path: `C:\Program Files\Microsoft Office\Office15\WINWORD.EXE`
- UI language: English (start screen "Word / Recent / Sign in to get the most out of Office")
- Trial install (key skipped); Word + SPSS open at snapshot time

## Fonts (verified in-guest)
- **Simplified Arabic present:** `C:\Windows\Fonts\simpo.ttf`, **124,628 bytes** (genuine Monotype, md5 `dd1e2ecd17620c6c80cdc79f20aa1bde`)
- Host copy: `~/workspace/fonts/Simplified-Arabic.ttf` (same md5); installed in `/usr/share/fonts` (verified in `fc-list`)

## Reference test document (real Arabic research)
- **Primary:** `~/workspace/sm-purchase-analysis/تأثير التسويق عبر وسائل التواصل الاجتماعي على قرارات الشراء لدى المستهلكين.docx`
  - 282,659 B; 314 paragraphs; 16 tables; 14 sections; Letter 612×792 pt; 1-inch margins
  - Simplified Arabic 16, justified; 13 tables; 6 charts; footnotes; 3 indexes (TOC / tables / figures); footers Roman i–ix + decimal 1–84
- **Word 2013 reference PDF:** `~/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf` — 1,133,597 B, **100 pages**, md5 `bc2d013b38c5b3504a7010d0cf948103`
- Also available: e-marketing thesis (107 pp, Word 2013 PDF) and POM thesis (48 pp, English)

## Rules
- Word 2013 in this VM is the ONLY reference. LibreOffice is a measuring tool, never the reference.
- Word 2013 exports the reference PDF (`ExportAsFixedFormat(path, 17)`); WordCraft output is compared against it.
- Screenshots proving the environment: `~/workspace/win7/shots/boot-check2.png` (Word + SPSS open), `ver-os2.png`, `ver-font.png`, `ver-word.png`, `ver-loc.png`.
