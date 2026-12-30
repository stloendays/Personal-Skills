---
name: visual-check
description: Look at images with fewer tokens — figures, slides, PDF pages, game screenshots, video frames and contact sheets. vcheck runs local OCR and pixel checks, skips unchanged images, and hands over one small preview plus crops of flagged or changed regions. Use before opening any produced image — 看图, 检查图, 截图, 渲染检查, 出图检查, contact sheet, figure check, slide check, video frame check.
---

## Default visual standard

Use pure black (#000000) text on white (#FFFFFF) surfaces in all new or revised deliverables, including headings, body text, captions, table labels, links, footnotes, axes, tick labels, legends, and annotations. Use typographic hierarchy, spacing or underlining rather than gray or tinted text. Retain meaningful colored data marks, brand logos and small intentional accents; use explicitly requested exceptions only when necessary. Verify actual rendered text colors and backgrounds before delivery, including mobile views and exports where applicable.

# Visual check (vcheck)

Over 60 days, agents read 4,758 images, about 6 M tokens. One figure was read 20 times unchanged, and whole pages were
read just to verify a few words (user, 2026-10-27: keep checking, but cut repetition and waste).

**Looking at the result is still required.** `vcheck` makes each look smaller and rarer; it does not replace it.

## Workflow

1. After producing or changing an image, run `vcheck <image|pdf|dir> [...] --rules figure|slide|frame|screenshot`
   instead of reading it. Add `--sheet` for several slides or frames.
2. Read **one** file per new version:
   - `preview.jpg` (900 px, flagged items boxed and numbered);
   - `sheet.jpg` for a batch;
   - `diff.jpg` when only part changed (before | after crops of the changed regions).
3. For each finding, read only its crop `crops/<id>.png`. Fix, rerun, read the new diff.
4. Check wording from `text.json` (OCR lines with boxes) instead of zooming into pixels. Use
   `--expect "Fe first" ...` to have missing strings reported.
5. `UNCHANGED since …` means identical bytes. Do not read the image again.

The `image-read-dedupe` hook also refuses a second Read of byte-identical image bytes in one context. A repeat within
2 minutes goes through. Compaction resets it.

## What it checks

| Finding | Meaning |
|---|---|
| `text_overlap` | Two text boxes on top of each other |
| `text_on_marks` | Lines or markers inside a label's box (legend over data) |
| `struck_text` | A horizontal line running through a label and past both its ends (leader or dashed line) |
| `clipped_text` | Text touching the image edge |
| `small_text` | Estimated font size below `--min-pt` (default 5) − 0.3 pt; needs DPI (PNG pHYs, `--dpi` or `--width-in`; slides use 13.333 in) |
| `low_contrast` | Luminance contrast below 1.6:1 at OCR confidence ≥ 0.8 |
| `low_conf` | Garbled text, OCR confidence below 0.5, 3 or more characters |
| `spelled_greek` | "sigma", "Phi" … printed as words next to maths |
| `cut_content` | Ink along an edge, or an almost blank image |
| `frame_punctuation`, `frame_url`, QR | `--rules frame`: 。 anywhere, ，、；： at a line end, links, QR codes |
| `expect_missing` | An `--expect` string not found, ignoring whitespace and case, with up to 2 OCR errors |

Not checked or not flagged:
- Text inside embedded photos and screenshots (blocks with many colours) skips the contrast, marks, confidence and
  line checks: it is source content.
- A finding repeated at the same place on 3 or more pages of one batch is a template element (logo, footer) and is
  hidden.
- Slide language is checked at the text layer by `deckkit/check.py`, not here.

## Calibration (2026-10-27, 36 real inputs)

| Sample | Inputs | Flagged | Findings | Before calibration |
|---|---|---|---|---|
| Paper figures | 8 | 1 | 1 (a 4.5 pt subscript) | 109 |
| Slides | 21 | 1 | 1 (atom legend) | 105 |
| Game screenshots | 3 | 0 | 0 | 2 |
| Video contact sheets | 4 | 4 | 13 | 159 |

- **Speed:** a second run on the same 36 files: all UNCHANGED in 0.24 s. Fresh OCR takes about 4 s per figure (CPU,
  RapidOCR); cached OCR, about 1–2 s.
- **Tokens:** image tokens fall from 65 k (full images) to about 10 k (previews, sheets and crops).
- **Remaining false positives:**
  - contact sheets: frames caught mid-transition, and time badges at the sheet edge;
  - legend markers next to text.

## Notes

- Runtime: TonyVideo `.venv` (RapidOCR, cv2). Wrappers: `vcheck` and `vcheck.cmd` in `C:\Users\ASUS\.local\bin`.
- PDFs render through the CatalystForge interpreter and `windows-office-toolchain/scripts/pdf2png.py`.
- Cache: `%LOCALAPPDATA%\vcheck\`, holding the index, thumbnails, OCR by SHA-1, and `out/<name>-<sha8>/`.
- Use `--force` only after a context reset. `--json` prints full records. The OCR text is never printed otherwise.
- Thresholds are named constants at the top of `scripts/vcheck.py`. Retune them on real samples, not invented ones.
