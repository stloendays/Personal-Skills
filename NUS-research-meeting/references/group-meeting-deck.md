# Group-meeting deck and structure figures

Standing requirements the user set for the NUS group-meeting (biweekly meeting)
decks of the ComputeChem / Dynamic-SMSI work. They are acceptance criteria, not
style suggestions. Each item carries the date the user set it.

## Toolchain

| Job | Interpreter / tool |
|---|---|
| OVITO structure renders | `D:\Tools\render-venv\Scripts\python.exe` (ovito 3.16 + numpy, no matplotlib) |
| matplotlib panels, python-pptx deck | `D:\Research\CatalystForge\.venv\Scripts\python.exe` (python-pptx 1.0.2) |
| Page-by-page visual check | `C:\Users\ASUS\Desktop\Export-Slides.ps1 -Path <deck.pptx> -OutDir <dir> -Width 1500` (WPS COM; no PowerPoint or LibreOffice on this machine) |
| Show a structure to the user | `D:\Tools\OVITO\ovito.exe` (GUI); desktop shortcut「OVITO 打开最新结构」 |

The system `python` is the Microsoft Store stub. Always call one of the two
interpreters above by absolute path.

**Build every new deck with `deckkit`** (`scripts/deckkit/`, README there; 2026-10-27).
- The library holds the helpers and one function per slide kind:
  - `title_slide`, `table_slide`, `figure_slide`, `states_slide`;
  - `param_slide`, which reads INCAR and KPOINTS;
  - `lit_slide`, `compare_slide`, `energy_diagram_slide`, `placeholder`.
- The rules on this page are built into the library's defaults, so a meeting's script holds content only.
- Import it with `sys.path.insert(0, r'C:\Users\ASUS\.claude\skills\NUS-research-meeting\scripts')`, then
  `from deckkit import ...`.
- `examples/deck_20261029.py` rebuilds the 29 Oct deck identically: `compare.py` reports no differences.
- After building, run
  `cfpy C:\Users\ASUS\.claude\skills\NUS-research-meeting\scripts\deckkit\check.py <deck.pptx> --png-dir <dir>`.
  It writes a JSON of rule findings and one `contact_sheet.jpg` of all slides. For the rendered pages,
  `vcheck <png dir> --rules slide --sheet` adds OCR-based overlap and clipping checks and skips unchanged pages. Look at the contact sheet and at the
  flagged slides only, not at every page.
- On the 1029 deck the checker reports 17 findings, all real:
  - table body text at 15–17 pt against 12–14;
  - two tables on slide 4;
  - notes length.
- The stage-3 and stage-4 builders remain as history. Do not copy helpers from them.

## Slides

- **English on the slides** (2026-09-01). This covers titles, table headers,
  cells and notes lines. Chinese belongs only in the speaker notes and in
  outline or caption files meant for the user.
- **Page number on every slide, written as the real number** (2026-09-01, 2026-09-24).
  Keep the `SLIDE_NUMBER` placeholder of the template's `Title and Content`
  layout. Set the cached `<a:t>` text of the `slidenum` field to that slide's
  number, because WPS shows the cached text and does not renumber. After
  inserting or deleting a slide, regenerate every number.
- **Title slide is centred** (2026-09-30). Centre "Group meeting", the title,
  the subtitle, and the name and date with `PP_ALIGN.CENTER`. Each text box
  spans the full slide width. A left-aligned title slide is rejected.
- **Font sizes** (2026-09-02):
  - concluding sentence 16–24 pt (20–24 on figure slides, 16 on table slides);
  - table header 14–18 pt and table body 12–14 pt;
  - section label 20 pt bold navy;
  - view labels on figures ("side view", "top view", "front view") 20 pt bold;
  - bond-length labels stay at 10 pt.
  - Nothing else goes below 12 pt.
- **Tables** (2026-09-02, 2026-09-08):
  - one table per slide, on a plain white background with visible grid lines;
  - no banded rows and no coloured columns;
  - text centred both horizontally and vertically;
  - key words and the result numbers in bold;
  - red only for the single value the slide is about.
  - Comparison tables have three columns. There is no "Match / Differs" column.
  - Rationale cells hold short phrases, such as "Paper: 0.05 eV Å⁻¹" or "Not reported".
- **Text** (2026-09-02, 2026-09-08):
  - no light-grey text;
  - no subtitle line under the slide title;
  - one concluding sentence per slide;
  - state facts, not the reasoning or the process;
  - written register, with no openers like "Headline." or "Worth pointing out".
  - Avoid em dashes and semicolons. Split the sentence instead.
- **Legend pieces** are grouped into one object (2026-09-02).

## Speaker notes (备注 / 批注)

Write the speaker notes by default, without being asked (2026-09-08).

- **English paragraph first, then a Chinese paragraph with the same meaning**
  (2026-09-23). The slide body stays English-only.
- About 70–150 English words per slide, in 4–7 short sentences (2026-09-24).
  Explain the slide's logic and give the key numbers to say aloud. Do not read
  the table out.
- Keep any sentence the user added in the notes verbatim, and translate it into
  the other language.
- When editing an existing deck, add the Chinese version to every slide's notes
  and leave the English text untouched.

## What goes on the parameter slides

A single slide titled **"INCAR: key parameters"** (2026-09-30, replacing the
2026-09-24 full-INCAR pages). The user's reason: the submitted script and the
presentation are different things.

- **Rows:** ENCUT, ISPIN, MAGMOM, U (LDAUU), ISMEAR / SIGMA, EDIFF, IBRION / NSW,
  EDIFFG, k-mesh.
- **Columns:** Tag | Relaxation | Final single point | gas-phase reference.
- **Under the table:** one line stating which energy is used, for example
  "Energies are E₀ of the final single points."
- **Leave out:**
  - the full INCAR text;
  - technical tags such as PREC, LASPH, LREAL, mixing and parallelisation;
  - POTCAR dates and the VASP version;
  - any "Job script and acceptance" slide (2026-09-29: "之后不要再出现了");
  - any stage-A spin single-point pre-convergence (2026-09-28).
- **Structure-input slide:** atom count, fixed/free atoms, initial magnetic
  moments, vacuum and cell. Nothing else.
- Read every value from the actual files in the stage's `inputs/`. Never write
  a value from memory.

The values on this slide follow the project input conventions:

- ENCUT = 450 eV for all new calculations (2026-09-24). 400 eV results never
  enter a 450 eV comparison.
- ISPIN = 2 everywhere (supervisor rule).
- MAGMOM is left unset unless the literature supports a value (2026-09-30).
  When it is set, cite the source.
- Relaxation uses ISMEAR 1 / SIGMA 0.10. The final static single point, which
  provides the energy, uses ISMEAR 0 / SIGMA 0.05 (2026-09-28).
- Models have the bottom atom plane at z = 0 with ≥ 15 Å vacuum above
  (2026-09-24).

## Literature and supervisor sources

Every operating setting taken from a paper carries the paper's screenshot, and every result that the
literature supports carries the supporting paper (2026-09-24, extended 2026-10-20: "里面可以加一些你的操作文献依据，和结
果的支撑文献（目前暂时没有的结果不用找）"). Each reaction path or mechanism on a slide has computational-chemistry
literature behind it (2026-10-14).

- **Not sources** (2026-10-13 and 10-20, replacing the 09-24 rule): the supervisor's own documents (discussion
  progress, plans, task notes) are never quoted or screenshotted on a slide, and basic method references (PBE, PAW,
  DFT+U, NEB, D3, JANAF and the like) are not listed.
- Do not search literature for results that have not been computed yet.

- Reference implementation: `extract_literature.py` next to the deck builder.
  It writes `lit/*.png` and `sources.json`.
- Render the PDF with pypdfium2 using `draw_annots=False`, so the user's own
  highlights stay out. Locate words with pdfplumber.
- Elsevier PDFs have crop box ≠ media box. Convert the coordinates with
  `x − crop_x0` and `top + crop_y1 − media_height`. Check every crop so it
  carries no half lines.
- To show who changed what in the supervisor's docx, export it through WPS COM
  (`Kwps.Application`, `ExportAsFixedFormat(pdf, 17)`) with the revision
  balloons, then crop. Use the Dropbox version as the source of truth.
- Each screenshot carries one source line: "Source: author, journal volume,
  page (year), Fig./Table/Section". The last slide lists the full references,
  for the settings and results shown (not the basic method references, see above).
- Convert screenshots above ~700 kB to JPEG (quality 92, 4:4:4) so the deck
  stays under the 10 MB upload limit.
- Paper screenshots are copyrighted. They never go to a public repository.

## Content boundaries

- **Unfinished parts get a placeholder**, an empty cell or a dashed box on the slide where the result will go; the
  slide is not dropped (2026-09-07, 09-30, 10-20).
- **What was computed today goes into Next plan**, not onto the result slides (2026-09-19).
- **Plots for Prof. Li's tasks and group meetings show the core data only**: no explanatory sentences, shaded
  guide bands or title sentences on the plot, and a comparison plot includes every system already computed on the
  same scale (2026-10-13: "图上不要有废话，只保留最核心的数据"; the supervisor asked "这个图是不是没画全？"). This
  rule is for this line of work only.

- No "Issues found" slide and no rework narrative ("first attempt gave…")
  (2026-09-02). Write methods as the current state. Report a real scientific
  uncertainty as part of the results.
- No stage-A material anywhere the supervisor sees it: Dropbox, deck or
  deliverable (2026-09-28).

## Structure figures

- OVITO, orthographic, one cell, bonds drawn, bond lengths labelled (2026-09-02).
- The top view looks straight down the surface normal. The side view has
  elevation 0 and looks along a lattice direction in the surface plane (for
  Rh(111), along a2 − a1, azimuth 150°).
- Metal–metal bonds are faded. Bonds involving adsorbates or the interface stay
  strong. H is never white on a white background.
- **The frame is the real calculation cell, with the real vacuum** (2026-09-24).
  Measure "frame top to highest atom" and report it.
- Place atoms the way Materials Studio does: no centring shift, z re-zeroed so
  the bottom atom centres sit on the bottom line, and in-plane fractional-0
  atoms mirrored at 1, never in z.
- Two styles coexist (2026-09-24):
  - white background: `render_stage2.py`;
  - Materials Studio: `render_ms_style.py` or `render_stage3_ms.py`, with a
    black background, CPK colours and half-and-half ball-and-stick bonds. Bonds
    are on by default. The front view is labelled only "front view".
- Gas-phase units have no frame and are cropped to the atoms. Bulk cells get
  boundary atoms in all three directions. One field of view per family of
  systems.

## Regeneration and delivery

- The user edits decks in the Dropbox cloud copy. Before regenerating, pull the
  latest deck, fold the user's wording and notes back into the build script,
  and write a new dated file name. Never overwrite a user-edited deck. If the
  deck is open in WPS and `prs.save()` fails with PermissionError, save under a
  new file name. Do not kill the WPS process.
- **Before delivering:** export the deck to PNG with `Export-Slides.ps1` and
  look at every page. Check that the title slide is centred, that every page
  number is right, and that nothing wraps, overflows or duplicates. A
  programmatic overflow check does not replace this.
- **Dropbox upload** (LiGroup@NUS/.../TONG Junbo/Slides): the deck, plus minimal
  inputs only (INCAR, KPOINTS, POSCAR, POTCAR species note, job script). No .py
  files, no plotting scripts, no long README (2026-09-28). How to upload
  without the mouse or a file dialog (Chrome connector + synthetic drop, also
  whole folder trees): skill `quiet-debugging`, "Recipe: upload a file without
  the native picker".
- **Deliverable package** when a topic is finished:
  `<topic>_deliverable_<YYYYMMDD>` containing:
  - inputs and OUTCAR/OSZICAR/CONTCAR;
  - a README that opens with the comparison table;
  - the figures and the deck.
  - It contains none of Claude's scripts, no POTCAR, and no WAVECAR, CHGCAR or
    vasprun files.
