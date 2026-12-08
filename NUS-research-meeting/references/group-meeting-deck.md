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

**Template: the NUS master** (user, 2026-12-05: "模板为啥不用之前的那个了？套回去").
- Every deck uses `assets/nus_template.pptx`: the master of the 29 Oct deck, with a navy bar at the top left of the
  title, the NUS Department of Chemistry logo at the bottom left, and a navy line along the bottom.
- `deckkit.new_deck(template=...)` takes it directly. When a deck was built or patched without it, move every slide
  onto it, as `apply_template` in `DynSMSI_stage7_first_CH_cleavage_20261015\组会_20261216uild.py` does. The
  geometry is the same 16:9, so shapes keep their positions.
- Keep content above 6.9 in. The logo and the line occupy the bottom 0.55 in.
- The 12 Nov to 3 Dec decks were built on the plain default theme by mistake. Do not copy that.

**Names: kind plus date, nothing else** (user, 2026-12-05: "之后不要随便写什么written啥的……一切从简").
- Folder `组会_YYYYMMDD`, deck `group_meeting_YYYYMMDD.pptx`, scripts `build.py` and `render.py`.
- No written, final, updated, report, draft or the user's name. A second version beside the first gets `_v2`.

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

## Layout exemplars: match these slides (user, 2026-12-03)

The user rejected Codex's 3 December redraws as ugly and asked that the earlier slides serve as the model:
"很丑，颜色很差……区分都不明显，图案也很花哨"; "看看 claude 以前做的组会的图，比你好看很多"; "标题要加粗";
"时间啥的也不要加啊". Before drawing any group-meeting figure or slide, open these PNGs, then copy their layout and
the plotting code that made them (`DynSMSI_stage7_first_CH_cleavage_20261015\组会_20261123_written\build_written_20261123.py`:
`fig_png`, `s_A_profile`, `s_B_profile` and the four-path overview).

| Exemplar (folder `exemplars/`) | Slide kind | What to copy |
|---|---|---|
| `good_20261123_slide09.png` | one NEB energy profile + key-value panel | Solid model-coloured line with filled markers. The ordinary NEB is a thin grey dashed reference. Only the barrier is in red bold. The right panel has navy bold headings over plain key values. |
| `good_20261123_slide16.png` | energy + distances, two panels | The same Image axis on both panels. One colour and one marker per distance. A navy-bold lead phrase in the key-fact line, then plain text, with the single key number in red bold. One concluding sentence at the bottom. |
| `good_20261123_slide22.png` | a running band against a converged reference | Status goes in the title ("ordinary NEB (running)") and in the key-fact line ("Step 53, not converged: Fmax 0.84 eV/Å"). The reference band is drawn faded. |
| `good_20261123_slide31.png` | all models on one plot | Model colours A/B/C/D. The legend sits outside on the right and uses full chemical names. Converged bands are solid with filled markers, and a running band is dashed with open markers. |
| `good_20261123_slide10.png` | band images in a row | Bold header above each image. The energy is bold beside the structure, with three or four named distances below it. |
| `rejected_20261203_slide22.png`, `rejected_20261203_slide31.png` | **do not copy** | See the list of faults below. |

**Figure style** (all from `fig_png` in the 23 Nov builder):
- Arial 16, ticks pointing in, frameless legend, axes line 1.0, zero line `#888888` at 0.8.
- Converged or main data: solid line `lw 2.2`, filled markers `ms 9` with a thin black edge (`mec k`, `mew 0.6`).
- Running band: dashed line, open markers (`mfc white`) in the model colour.
- Reference band: thin, faded (`alpha ≈ 0.55`) or grey dashed.
- Model colours: A `#1F4E9A`, B `#C0392B`, C `#1E8449`, D `#7D3C98`.
- Distances: C–H charcoal `#2C2C2C`, H–O purple `#7D3C98`, C–Ce ochre `#B7950B`, C–O or C–Rh in the model colour.
- Each series gets its own marker shape.
- x axis is "Image" with ticks IS, 1 … FS. y axis is "E − E(IS) (eV)". The right panel shows a physical observable, normally distances.
- Annotate only the values the slide talks about. The one key value is red bold `#E00000`; the others are ink or the series colour, at 14–15 pt.
- Running-band open markers stay heavy, as on slide 22 of 23 Nov: `ms 10`, `mew 1.8`, `lw 2.0–2.2`. Never use dotted
  lines or thin open circles.
- Two routes of the same model are told apart by two strong, clearly different colours and different marker shapes.
  Line dashes alone do not do it. The second route never borrows another model's colour (blue is A, red is B, purple
  is D). For model C: the first route uses the model green `#1E8449` with triangles, and the second uses charcoal
  `#2C2C2C` with squares. The two differ in grayscale too.
- Check the result at projection size and in grayscale.

**Palettes: pick one of these four, never improvise** (user, 2026-12-03: "配色什么的也要给几组推荐，目前我不喜欢他的").
All four are rendered on the same Stage 7 data in `exemplars/palettes_sheet.png`, with a grayscale copy in
`palettes_sheet_gray.png`. Each sheet has three panels: the four models, the two C routes, and the distances. The
script that drew them is `scripts/palette_preview.py`, and its `PALETTES` dict holds the exact values. Use one
palette for the whole deck.

| # | Name | A | B | C (route 1) | C route 2 | D | C–H | H–O | C–Ce | When |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | House navy (default) | `#1F4E9A` | `#C0392B` | `#1E8449` | `#2C2C2C` | `#7D3C98` | `#2C2C2C` | `#7D3C98` | `#B7950B` | Every group-meeting deck unless the user asks otherwise. It matches the navy titles and all decks since September. |
| 2 | Okabe–Ito | `#0072B2` | `#D55E00` | `#009E73` | `#1A1A1A` | `#CC79A7` | `#1A1A1A` | `#CC79A7` | `#E69F00` | Colour-blind-safe. Use it for figures that leave the group: posters, the paper, other audiences. |
| 3 | Journal muted | `#3C5488` | `#DC4B3E` | `#00897B` | `#3A3A3A` | `#8E5A9B` | `#3A3A3A` | `#8E5A9B` | `#C9A227` | Softer and closer to Nature-family figures. Use it for SI or manuscript drafts. |
| 4 | Deep earth | `#22577A` | `#B23A48` | `#2D6A4F` | `#D17A22` | `#6A4C93` | `#1A1A1A` | `#6A4C93` | `#D17A22` | Warmest and highest-contrast. Use it when two routes of one model must stand apart most strongly: the orange second route differs by hue as well as by marker shape. |

- C–Rh and C–O distance lines take the A colour or the B colour of the same palette.
- Red `#E00000` stays reserved for the single highlighted value in every palette.
- Grey `#888888` is only for the zero line and a faded reference band, never for a data series that matters.
- Do not mix palettes inside one deck. Do not add colours outside the chosen row. A new system takes the next unused
  colour from palette 2.

**Slide text:**
- Title 32 pt bold navy `#003576`, with the full system name ("Model C, Ce₂O₃ cluster/Rh(111): …").
- Panel and image headers bold.
- Key-fact line 17 pt: navy bold lead phrase, plain body, the key number red bold.
- Concluding sentence 20 pt, plain.

**Faults in the rejected 3 December pair. Never repeat them:**
- Snapshot time on the slide ("3 Dec, 11:28 SGT"). No dates, clock times or time zones on result slides. The ionic
  step number may stay when it identifies the band ("Step 176, not converged").
- A caveat sentence as the conclusion ("Peak energies are provisional…"). State the status as a fact in the title or
  key-fact line, as slide 22 of 23 Nov does.
- Dotted grey against dashed green, both with open circles: low contrast and busy. Use solid lines with filled markers
  for the main data.
- Unfamiliar axes for a meeting audience ("Path length from initial state (Å)", "Ionic steps relative to snapshot",
  "Fractional image index"). Use Image IS … FS. When two bands have different image counts, draw them on separate
  panels or on a normalized axis that keeps the IS and FS labels.
- A force-history panel where the audience expects geometry. Plot distances unless the user asks for convergence.
- An all-bold key-fact line with "|" separators. Keep the structure of the lead phrase, plain text, and one red number.
- Shorthand in the legend ("Layer/Rh", "Radical · endpoints", "step 176"). Use the chemical names.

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
- **Parallel routes: once one succeeds, the others drop out of every report** (user, 2026-12-08: "失败的尝试，或者
  多个方案一起做，有一个成功，其他的就不需要做了"). When several routes or attempts were run for the same step and one
  converges, decks, written reports, figures, tables and chat summaries present only the successful route. A failed
  attempt or an abandoned alternative is not mentioned, compared or offered as a follow-up. Example: C10 → C9 converged
  and went to CI-NEB on 12-08. C14 → C9 was stopped and is not mentioned again. The abandoned run stays on Vanda and in
  the logs (`SUBMISSION_stage7.txt`, `monitor_actions.md`) as provenance. Do not propose a CI-NEB, a frequency
  check or a resume for it unless the user brings it back.
- No stage-A material anywhere the supervisor sees it: Dropbox, deck or
  deliverable (2026-09-28).

## Structure figures

- **IS / TS / FS slides use the Materials Studio default views** (user, 2026-12-06: "得和MS那种default的三视图视角一样",
  then "侧视图放一个就行"). Show one side view, View along A with c up, and the top view, View along C with a to the
  right, both from the positive end of the axis. Use the model's own fractional coordinates: no in-plane shift to
  centre the adsorbate, the bottom plane at z = 0, in-plane fractional-0 atoms repeated at 1, and the real cell as the
  frame. Each structure has the side view on the left, the energy and distances at the top right and the top view
  below them. Put a small white "a" or "c" in the corner of each view. The renderer is `render.py` in
  `组会_20261205\`. Save the renders as JPEG (quality 92) so the deck stays under 10 MB.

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
- **Dropbox upload:** follow "Dropbox upload" below.
- **Deliverable package** when a topic is finished:
  `<topic>_deliverable_<YYYYMMDD>` containing:
  - inputs and OUTCAR/OSZICAR/CONTCAR;
  - a README that opens with the comparison table;
  - the figures and the deck.
  - It contains none of Claude's scripts, no POTCAR, and no WAVECAR, CHGCAR or
    vasprun files.

## Dropbox upload (user, 2026-09-23 to 2026-12-05)

Upload only when the user asks for it in the current conversation.

**Destination.** Everything goes under `/LiGroup@NUS/Group members/TONG Junbo/` in the group Dropbox
(web: `https://www.dropbox.com/home/LiGroup@NUS/Group%20members/TONG%20Junbo`).
- The deck goes in `Slides/`.
- The input folder goes in the stage folder under `Rh-CeO2-SMSI-Junbo Tong performed/`. For Stage 7 that is
  `CH4_first_CH_cleavage_20261015/`, beside `endpoints/` and `ordinary_NEB/`; the first upload there was
  `neb_inputs_20261205/`.

**What goes up.** Upload the deck plus one folder of minimal inputs for the calculations the deck discusses
(user, 2026-09-28: "最简即可，不要太多废话，不要上传无关的py脚本，作图的脚本也不用"):

```
group_meeting_YYYYMMDD.pptx
neb_inputs_YYYYMMDD/            (or <kind>_inputs_YYYYMMDD for relaxations)
  POTCAR.txt                    3 lines max: PAW species in POSCAR order, which folders are endpoints, restart band
  <route>/                      e.g. C10_C9, C14_C9: INCAR, KPOINTS, job_neb.pbs, 00 ... NN/POSCAR
```

- For a transition-state review (advisor, 2026-12-05: "过渡态的结构整理……初态、末态和搜索的过渡态……INCAR 也放上去"),
  upload `ts_structures_YYYYMMDD/<band>/` with `IS.vasp`, `TS.vasp`, `FS.vasp`, `INCAR_IS_FS`, `INCAR_NEB` and
  `KPOINTS`, plus a three-line `notes.txt` saying which image each TS is. The slides go into the meeting deck itself,
  never a separate deck (user, 2026-12-06: "我不是让你单独做，接合回到原来的PPT里面"). Add one IS | TS | FS slide
  after each band's energy profile, and an appendix with the full INCAR texts and a table of the NEB tags that differ
  between bands. The generator is `build.py` in `DynSMSI_stage7_first_CH_cleavage_20261015\组会_20261205\`.
- Take INCAR, KPOINTS, the job script and each image's POSCAR straight from the live Vanda directory. Read the
  PAW titles with `grep TITEL POTCAR` on Vanda.
- Leave these out:
  - POTCAR itself;
  - OUTCAR, WAVECAR, CHGCAR and vasprun;
  - any .py, plotting or building script;
  - figures already in the deck;
  - README files longer than three lines.
- Names follow the naming rule: kind plus date, nothing else.

**Before uploading.**
- The user edits decks in the cloud. If a deck of the same name is already in the folder, pull it first. Check that
  its `server_modified` has not changed since you last read it, so no user edit is overwritten.
- Stage the files in a new short folder such as `D:\s7up_YYYYMMDD`. The browser upload tool rejects long OneDrive
  paths, and each call must stay under 10 MB.
- Never delete an older staging folder without asking.

**How.**
1. Use the user's signed-in Chrome through the Claude in Chrome connector. If it reports "not connected", run the
   `chrome-autolaunch` skill and retry. Never use the mouse or the native file dialog.
2. Open the Slides page and find the hidden input `#uploader-file-field`. Put the files into it with `file_upload`.
3. Dispatch synthetic `dragenter`, `dragover` and `drop` events carrying those files on `main`. For one file,
   `new DragEvent(type, {bubbles: true, cancelable: true, dataTransfer: dt})` is enough. For a folder tree, attach a
   fake FileSystemEntry tree. The full recipe is in skill `quiet-debugging`, "Recipe: upload a file without the
   native picker".
4. A file with the same name becomes a new version. The old version stays in Dropbox history.

**Afterwards.**
- Wait for the page to report that every file uploaded ("已上传 N 个文件（共 N 个文件）"). Reload the folder and
  check that the deck's listed size matches the local size in MiB. Open the input folder and check its tree.
  When a Dropbox connector is available, also fetch the deck back and compare SHA-256.
- Record the upload in `PROJECT_STATE.md`: what was uploaded, where, and when.
