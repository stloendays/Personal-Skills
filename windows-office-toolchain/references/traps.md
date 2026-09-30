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

- **PermissionError on save** means the file is open in WPS. Write a new file
  name and leave the WPS process alone.
- **Never overwrite a user-edited document.** Write a dated or versioned file
  name, and bring the user's edits back into the generator before
  regenerating.
