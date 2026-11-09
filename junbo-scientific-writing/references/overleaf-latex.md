# Overleaf / LaTeX sub-module (Springer Nature template, shared projects)

Distilled from the NCE manuscript, 2026-11-06 to 11-09: Word → sn-jnl template, SI to LaTeX, then collaborating with
the advisor in the same Overleaf project. Scripts: `scripts/overleaf/`.

## Advisor conventions in a shared Overleaf project (advisor 2026-11-09)

- **References live in `references.bib`**; the .tex has one line `\bibliography{references}`. New references go into
  the .bib only, never a hand-written `thebibliography`. The SI uses the same .bib: reuse the main-text key for a
  shared reference; give SI-only entries collision-free keys (`surnameYEAR`, e.g. `valden1998`) under a
  `% ---- Cited only in SI.tex ----` comment at the end of the .bib, so the main text's `refN` sequence stays free.
- **One sentence per line** in prose and captions; blank lines between paragraphs unchanged. Write new text the same
  way. Tables, display math, headings and the title block are not split.
- The reference style is whatever `sn-nature.bst` prints; do not restyle it.
- Author blocks the advisor typed are left exactly as typed, even when SI and main differ; report a mismatch in one
  line instead of fixing it.

## Never overwrite, never conflict

1. **Refresh first.** Reload the project, read the current text of every file you will touch, and diff it against
   your last local copy (line hashes: FNV-1a per line in page JS, same function locally → only differing lines are
   pulled). Rebuild the live version locally and confirm its SHA-256 equals the page's before computing any edit.
2. **Edit through the editor, not by upload.** Re-uploading a file replaces the doc and races with collaborators.
   Apply a minimal change list through CodeMirror 6 (`document.querySelector('.cm-content').cmView.view.dispatch`),
   which goes through Overleaf's OT channel like typing. `make_changes.py OLD NEW out.json` builds the list
   (line diff, then character diff inside each changed hunk); a whole-SI conversion was 479 changes / 9 KB.
3. **Small batches, back to front.** `apply_changes.js` checks the start hash, dispatches 25 changes at a time from
   the end of the file (earlier offsets stay valid), waits ~1 s per batch, stops on "Disconnected / Out of sync /
   offline", and checks the end hash. One 479-change transaction triggered "Out of sync".
4. **Appending to a shared file** (the .bib): one insert at `doc.length`, after checking the new keys are absent;
   verify the old text is an unchanged prefix.
5. **Verify on the server**: reload the page, re-hash the file, then compile.

If "Out of sync" appears, click *Reload editor*: unsent local edits are dropped and the server copy (the
collaborator's) is kept. Close that tab before editing from another browser so it cannot replay the unsent ops.

## Browser

- Use the user's **Chrome** for live Overleaf editing. In the hidden built-in browser pane the socket throttles and
  drops ("Editing paused… offline"), the page can stall in `readyState: loading`, and `window.open` replaces the tab.
- Overleaf's CSP blocks `fetch` to `127.0.0.1` and iframes, so a local CORS server cannot receive page data. Read
  small things through the JS tool's return value (a key/DOI list of the .bib, a file's head, hashes); Chrome's tool
  output blocks long hex strings, so return `hash === expected` booleans instead.
- Switching files: click `.entity` inside the `[role=treeitem]`, then poll until the editor text starts with the
  expected header; `aria-selected` is not reliable.

## Compiling a second root (SI.tex) without the GUI

- `POST /project/{id}/compile` ignores `rootDoc_id`; set the root with `POST /project/{id}/settings {rootDocId}`,
  compile, then set it back to main.tex in the same script. Same endpoint takes `{compiler:'pdflatex'}`.
- CSRF token: `meta[name=ol-csrfToken]`; doc ids: `[data-file-id]`. Logs: `outputFile.url + '?clsiserverid=' +
  clsiServerId` for `output.log`, `output.blg`, `output.bbl`.
- Check: errors (`^! `), `Citation … undefined`, `Missing character`, bibitem count and order in the .bbl, overfull
  boxes by size. Free plan compile limit is ~10 s.

## Template facts (sn-jnl v3.1, `[pdflatex,sn-nature]`)

- `\PassOptionsToPackage{super}{natbib}` before `\documentclass` for superscript citations; `\bibnumfmt` → "N.".
- Compiler must be **pdfLaTeX**: Overleaf's default for a pandoc upload is LuaLaTeX, which with T1/ec fonts drops
  č, š (Krejčí).
- The class text block is 13.1 cm single column; the SI uses `\geometry{reset,a4paper,margin=25mm}` (16 cm, as the
  Word SI) for wide tables. Wide tables: `pdflscape` + `longtable` with `\endfirsthead/\endhead`, full grid,
  p-columns as fractions of `\linewidth`. On landscape pages the class header reports a 495 pt overfull in the
  output routine; content stays inside the page, ignore it.
- Headings with sub/superscripts need `\texorpdfstring{tex}{plain}` for bookmarks; `secnumdepth` 0 for unnumbered
  Nature headings.

## Checks that caught real problems

- Markdown → tex: number multiset and word sequence compared after stripping markup (7,708/7,708 numbers).
- Sentence splitting: assert the whitespace-normalised text is unchanged; scan for remaining mid-line
  `. Capital` boundaries. Pitfalls met: `\textdegree{}C.` and `273 K.` end sentences (do not treat a single
  capital as an initial in prose); `et al.\cite{x} Mass …` ends one, `et al. for …` does not.
