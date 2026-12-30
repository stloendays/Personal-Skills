---
name: windows-office-toolchain
description: >-
  Produce and check Word, PowerPoint and PDF deliverables on this Windows
  machine, which has no Microsoft Word, PowerPoint, LibreOffice or pandoc — only
  WPS Office (COM), python-docx / python-pptx / pypdfium2 / pdfplumber in the
  CatalystForge venv, docx-js under node, and headless Chrome. Use for any
  .docx / .pptx / .pdf work: building a report, handbook, CV, proposal, patent
  disclosure or group-meeting deck; converting markdown to docx; updating a TOC;
  exporting docx or pptx to PDF; rendering pages or slides to PNG for a visual
  check; finding which page holds a string. Triggers: Word 文档, docx, PPT,
  pptx, 幻灯片, 导出 PDF, 转 PDF, 目录更新, 渲染检查, 逐页目检, 手册, 交付文档.
---

## Default visual standard

Use pure black (#000000) text on white (#FFFFFF) surfaces in all new or revised deliverables, including headings, body text, captions, table labels, links, footnotes, axes, tick labels, legends, and annotations. Use typographic hierarchy, spacing or underlining rather than gray or tinted text. Retain meaningful colored data marks, brand logos and small intentional accents; use explicitly requested exceptions only when necessary. Verify actual rendered text colors and backgrounds before delivery, including mobile views and exports where applicable.

# Windows office toolchain

Other office skills assume LibreOffice (`soffice`) for conversion and
rendering. **This machine has none of it.** Anything that shells out to
`soffice`, `docx2pdf`, Word COM automation through `winword`, or `pdftoppm`
will fail here. Use the routes below. They were verified on 2026-09-30.

## What is installed

| Need | Tool | Where |
|---|---|---|
| Python with office libraries | pypdfium2 5.13, python-docx 1.2, python-pptx 1.0.2, pdfplumber 0.11.9, openpyxl 3.1.5, Pillow 12.3 | `D:\Research\CatalystForge\.venv\Scripts\python.exe` |
| docx → PDF, update fields and TOC | WPS Writer COM `KWps.Application` (also answers to `Word.Application`) | `D:\WPS Office\12.1.0.28792\office6\wps.exe` |
| pptx → PNG per slide, or PDF | WPS Presentation COM `Kwpp.Application` | `scripts/Export-Slides.ps1` |
| Spreadsheets | WPS Spreadsheets COM `Ket.Application` is registered, but no export route has been verified yet | — |
| Markdown → docx | docx-js under node v24 (`npm install docx` in the working folder; it is not global) | `assets/md2docx.js` |
| SVG/HTML → PDF or PNG | headless Chrome | `C:\Program Files\Google\Chrome\Application\chrome.exe` |

Missing: Word, PowerPoint, LibreOffice, pandoc, pdftoppm, Inkscape. The `python`
on PATH is the Microsoft Store stub, so always call the venv interpreter by its
absolute path.

## Rule 1: render it and look at every page

Run `vcheck` first (skill `visual-check`): it skips unchanged images, flags overlaps, clipping, small and struck text locally, and gives one small preview plus crops, so the look costs a fraction of a full read. For decks and PDFs use `vcheck <png dir> --rules slide --sheet`.

Every tool here reports success on output that is visibly broken. A deliverable
is not done until its pages have been rendered to PNG and read with the Read
tool. Programmatic overflow checks do not replace this. Page-number wrapping,
duplicated figure text, a gap drawn by a zero-width space and a left-aligned
title slide were all found only by looking.

- **docx:**
  1. `pwsh scripts/render_docx.ps1 -Docx <file.docx>` updates the fields and
     the TOC, saves, exports the PDF, and prints the page and word counts.
  2. `<venv python> scripts/pdf2png.py <file.pdf> <outdir> [scale] [pages]`
     renders the pages. `pages` looks like `1-3,7`.
  3. `<venv python> scripts/find_pages.py <file.pdf> "<text>" ...` reports
     which page holds each string.
- **pptx:** `& scripts/Export-Slides.ps1 -Path <deck.pptx> -OutDir <dir> -Width 1500`
  writes `slide-NN.png`. `-Format pdf` writes a PDF instead. The deck is opened
  read-only and stale PNGs are cleared first.
- **PDF you did not make:** render it with pypdfium2:
  `PdfDocument(p)[i].render(scale=2).to_pil()`. Pass `draw_annots=False` to
  hide the user's own highlights. The Read tool cannot rasterise PDFs on this
  machine.

## Building documents

### docx

- **From markdown:** use `assets/md2docx.js`. Run
  `npm install docx` in the working folder, then
  `node md2docx.js in.md out.docx`, then `render_docx.ps1` to fill the TOC.
  - Output: A4, a cover page from `%%title:` / `%%subtitle:` / `%%author:` /
    `%%date:`, a TOC from `%%toc`, header/footer page numbers, and grid tables.
  - Inline `$formula$` is rendered in Cambria Math with `_{}` / `^{}` runs.
  - `![caption](fig.png)` takes PNG only and is numbered as 图 N-M.
  - `---pagebreak` inserts a page break and `> ` makes a callout.
- **Editing an existing docx:** use python-docx. Keep the original, write a new
  file name, then render and compare.
- **Text colour:** pure black `#000000` for every run, headings, header/footer, table text and captions
  (user, 2026-12-14). Set it explicitly in python-docx builds: Word styles such as Title and Heading 1–2 carry a
  blue theme colour by default. `md2docx.js` already writes black.
- **Fonts that render well in WPS:**
  - body text: 宋体 for Chinese, Times New Roman for Latin;
  - headings: 黑体 for Chinese, Arial for Latin;
  - formulas: Cambria Math.
  - Heading styles need `outlineLevel`, otherwise the TOC field finds nothing.
  - `‖` renders badly in Times New Roman, so put it in a Cambria Math run.
- **Upload size limits** (Tencent Docs 10 MB per file, Notion free workspace 5 MiB per attachment): make a copy
  with `scripts/shrink_docx.py IN.docx OUT.docx` (figures to 1800 px, JPEG q84; an 18 MB manuscript became
  3.3 MB), export its PDF with `render_docx.ps1` (4.7 MB), and look at one figure page before uploading. Keep the
  full-resolution files as the deliverable.
- **`render_docx.ps1` saves the docx it converts** (fields and TOC updated). Run it on the build output, not on a
  file the user is editing.
- **Revision view of a supervisor's docx:** open it through `KWps.Application`
  and `ExportAsFixedFormat(pdf, 17)`. The PDF keeps the revision and comment
  balloons, so it shows who changed what. Crop from that PDF.

### pptx

- Build decks with python-pptx from the project template. The group-meeting
  conventions (centred title slide, speaker notes, parameter slide) live in the
  `NUS-research-meeting` skill.
- **Page numbers:** WPS shows the cached text of the `slidenum` field and never
  renumbers. Copy the layout's `SLIDE_NUMBER` placeholder onto each slide and
  set the field's `<a:t>` to the real number. See
  `references/pptx-recipes.md`. Regenerate all numbers after inserting or
  deleting a slide.
- **Speaker notes:** `slide.notes_slide.notes_text_frame`.
- **File locked:** if `prs.save()` raises PermissionError, the deck is open in
  WPS. Save under a new file name, and never kill the WPS process.
- **Image size:** convert images above ~700 kB to JPEG (quality 92, 4:4:4) when
  the deck must pass a 10 MB upload limit.

### PDF from SVG or HTML

Use headless Chrome with an `@page` box of the exact sheet size. figure-studio's
`make_sheet.py` shows the pattern.

## Silent failures

Read `references/traps.md` before shipping. The short list:

- WPS draws U+200B (zero-width space) as a visible gap.
- The Bash tool collapses doubled backslashes inside heredocs.
- `\uXXXX` in Edit/Write strings becomes the literal character.
- A `|` inside a markdown table cell splits the row.
- Justified CJK text letter-spaces a line that holds a long unbroken token.
- Git Bash `sed -i` rewrites a CRLF file with LF line ends (whole-file diff); Python `Path.write_text` on Windows
  turns an LF file into CRLF. Edit with the Edit tool or binary read/write, and check `git diff --stat`.
- `find_pages.py` misses a phrase that wraps across lines in the PDF; search a shorter fragment.

## Scripts

| File | Interpreter | Purpose |
|---|---|---|
| `scripts/render_docx.ps1` | pwsh | docx → update fields and TOC → save → PDF; prints pages and words |
| `scripts/Export-Slides.ps1` | pwsh | pptx → `slide-NN.png` (or PDF) via WPS, read-only |
| `scripts/pdf2png.py` | CatalystForge venv | PDF pages → PNG |
| `scripts/find_pages.py` | CatalystForge venv | strings → page numbers |
| `scripts/shrink_docx.py` | CatalystForge venv | docx copy with downscaled JPEG figures for size-limited uploads |
| `assets/md2docx.js` | node + `docx` | markdown → A4 docx with cover, TOC, tables, formulas and figures |

The desktop copy `C:\Users\ASUS\Desktop\Export-Slides.ps1` is the same script.
