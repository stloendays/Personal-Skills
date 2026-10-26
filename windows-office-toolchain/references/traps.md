# Verified silent failures

Every item here ran "successfully" and produced a wrong document. Each carries
its date and the job where it was seen.

## Rendering

- **U+200B is visible in WPS** (2026-09-23, study handbooks). Zero-width break
  hints turned paths into `C:\ Users\ ...`.
  - Do not insert break hints. Left-align any paragraph that holds a long
    unbroken token.
  - Justified CJK text letter-spaces the whole line before such a token.
- **Heading without outlineLevel** (2026-09-23). The TOC field updates to
  empty. Give heading styles an outline level.
- **`‖` in Times New Roman** renders as a malformed glyph. Put it in the
  Cambria Math run.
- **WPS slide numbers are cached text** (2026-09-24, stage-2 deck). After a
  slide was inserted, every later number was off by one until the cached `<a:t>`
  was rewritten. WPS does not renumber.
- **`$app.Visible = $false` is ignored by some WPS builds.** The window may
  flash. The scripts open the file without a window where the API allows it.

## Tooling

- **Bash heredocs collapse doubled backslashes** before the program sees them.
  `\\r` became a carriage return and `[^\\s…]` became `[^s…]`. Write any script
  that contains backslashes or regexes with the Write tool, not a heredoc.
- **`\uXXXX` inside Edit/Write strings becomes the literal character.** Type
  the real character, or build it at run time.
- **A `|` inside a markdown table cell** (`|e|`, `|u||v|`) silently splits the
  row into extra columns. Escape it or move the expression into a formula run.
- **`python` on PATH is the Microsoft Store stub.** It prints an install hint
  and exits. Call `D:\Research\CatalystForge\.venv\Scripts\python.exe`.
- **Line endings change behind your back** (2026-10-24, Catalyst-Essay). Git Bash `sed -i` on a CRLF file
  wrote it back with LF, so `git diff` showed every line changed. Python `Path.read_text`/`write_text` in text
  mode on Windows does the reverse: an LF file comes back CRLF. Use the Edit tool, or
  `read_bytes().decode()` / `write_bytes()` and replace `\n` with `\r\n` in the search strings when the file
  has CRLF. Check with `file <path>` and `git diff --stat` before committing.
- **Python stdout is GBK in this console.** Printing `ø`, `ü` or `–` from a script raises
  `UnicodeEncodeError: 'gbk' codec`. Set `PYTHONIOENCODING=utf-8` for the run.
- **`find_pages.py` cannot match across a line break.** "through the financing of its metal" was reported NOT
  FOUND because the PDF wraps it. Search a fragment that sits on one line, or render the page and look.
- **Chinese console encoding.** When pwsh redirects a native program's UTF-8
  output, it decodes it as GBK, so `R²` shows as `R虏`. Set
  `[Console]::OutputEncoding = [Text.Encoding]::UTF8` first.

## PDFs you crop from

- **Elsevier crop box ≠ media box.** pdfplumber reports coordinates in the
  media box, while pypdfium2 renders the crop box. Convert with
  `x − crop_x0` and `top + crop_y1 − media_height`, otherwise the crop lands
  in the neighbouring column or the previous paragraph. Look at every crop so
  that none of them carries half a line.
- **User annotations appear in renders.** Pass `draw_annots=False` to
  pypdfium2 to keep the user's own highlights out of a figure.
- **Local WPS copies can hold the user's own comments.** When a supervisor
  document also lives on Dropbox, crop from the Dropbox version.

## Files

- **Uploads over the limit fail late.** Notion answered "File size of 10.548 MiB exceeds the limit of 5 MiB"
  only after the POST; Tencent Docs takes at most 10 MB per `file_upload` call. Check the size first and use
  `scripts/shrink_docx.py` (2026-10-26).
- **A stale PDF looks finished.** On 2026-10-24 the manuscript PDF was built at 15:03, and the user's figure
  edits were saved from 15:13 to 15:30, so the "latest" PDF had none of them. Before calling a build current,
  compare its time with the newest `*.tweaks.json` and figure PNG/SVG/PDF it embeds, and rebuild if any is newer.
- **PermissionError on save** means the file is open in WPS. Write a new file
  name and leave the WPS process alone.
- **Never overwrite a user-edited document.** Write a dated or versioned file
  name, and bring the user's edits back into the generator before
  regenerating.
