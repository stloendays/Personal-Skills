# deckkit

A small python-pptx library for NUS group-meeting decks. Meeting scripts provide
text, data, input folders, images and bilingual speaker notes. Shared slide kinds
own layout, table grids, font sizes, placeholders and real page-number fields.

Use `D:\Research\CatalystForge\.venv\Scripts\python.exe` and set
`$env:PYTHONIOENCODING='utf-8'`. No installation or extra environment is needed.
Put `NUS-research-meeting/scripts` on `sys.path` or `PYTHONPATH`, then import
`deckkit`. Relative data paths are resolved by the meeting script, not by the
library. The package does not read ComputeChem at import time.

```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path('NUS-research-meeting/scripts').resolve()))
from deckkit import new_deck, title_slide, table_slide, renumber

prs = new_deck()                 # or new_deck(template_path), retaining its theme
speaker_notes = (english_paragraph, chinese_paragraph)
title_slide(prs, 'First C–H cleavage', 'Rh and ceria models',
            'Junbo TONG', '29 October 2026', notes=speaker_notes)
table_slide(prs, 'Reaction energies', ['Model', 'ΔE (eV)'],
            [['Rh(111)', '+0.20'], ['Cluster/Rh', '−0.15']],
            'Cleavage is exothermic at the cluster perimeter.',
            highlight=('Cluster/Rh', 'ΔE (eV)'), notes=speaker_notes)
renumber(prs)                    # also run after inserting/deleting slides
prs.save('meeting.pptx')
```

The English paragraph should contain about 70–150 words in 4–7 sentences. Put
the equivalent Chinese paragraph second. Short notes are accepted and reported
by the checker. Every slide constructor requires `notes=(en, cn)` and returns
the python-pptx slide for any meeting-specific additions. Do not generate filler
notes automatically. Chinese is confined to speaker notes.

## Slide functions

The first argument is always `prs`. A concluding sentence is required except on
the title slide. All layout dimensions exposed by these constructors are inches.
Low-level helpers use python-pptx EMU values, normally made with `Inches()`.

| Function | Arguments after `prs` | Keyword arguments and behavior |
|---|---|---|
| `title_slide` | `heading, subtitle, author, date` | `notes=`. Full-width centered boxes, including name and date. |
| `section_slide` | `heading, conclusion` | `notes=`. 20 pt bold navy section label. |
| `table_slide` | `heading, header, rows, conclusion` | `notes=`, `widths=None` (relative weights), `under_table=None`, `highlight=None`, `bold=()`, `top=1.05`, `row_h=0.46`. One table, 16 pt headers, 14 pt body, 16 pt conclusion. |
| `figure_slide` | `heading, images, conclusion` | `notes=`. `images` is 1–4 dictionaries with `path` and `label`. Fits images without distortion; 20 pt bold view labels and a 22 pt conclusion. |
| `states_slide` | `heading, states, conclusion` | `notes=`. 1–4 dictionaries with `label`, `status`, and optional `front`/`top` paths. Each state has front/top labels and a status tag. Missing views get dashed boxes. 22 pt conclusion. |
| `param_slide` | `inputs, energy_used` | `notes=`. Reads chosen INCAR tags and actual KPOINTS. Fixed title `INCAR: key parameters`; prescribed rows and phase columns. The `energy_used` sentence appears below the table at 16 pt. |
| `lit_slide` | `heading, entry, base, conclusion` | `notes=`. `entry` has `file` and `reference` from `sources.json`; `base` is its parent directory. One screenshot, source line, 22 pt conclusion. |
| `compare_slide` | `heading, header, rows, conclusion` | `notes=` and table keywords. Requires exactly three columns; rejects a `Match / Differs` column. |
| `energy_diagram_slide` | `heading, conclusion` | `notes=`, exactly one of `data=` or `draw=`, optional `xlabel='Reaction coordinate'`, `ylabel='Energy (eV)'`. Matplotlib plot embedded in memory with a 22 pt conclusion. |

`highlight=(row_label, column_header)` identifies exactly one red table cell.
`bold={(body_row_index, column_index), ...}` adds bold cells. Key first-column
phrases and cells containing result numbers are bold by default. Tables have a
white header and body, centered text, explicit visible grids, no banding and no
column shading. Long content should be split across slides, rather than shrunk
below the font rules. The high-level table function rejects tables too tall for
its layout.

`placeholder(slide, box, text, size=16, notes=None)` adds a dashed box;
`box=(left, top, width, height)` uses EMU. Example:

```python
from pptx.util import Inches
from deckkit import placeholder
placeholder(slide, tuple(map(Inches, (0.53, 1.0, 5.9, 2.2))),
            'Running\nNEB profile, IS → FS')
```

The optional `notes=` sets that slide's `(en, cn)` notes. Use empty table cells
or placeholders for unfinished data; keep the relevant slide in the deck.

Parameter input example, with filenames selected explicitly:

```python
from deckkit import param_slide
param_slide(prs, {
    'Relaxation': {'folder': input_root / 'A1_CH4_top',
                   'incar': 'INCAR_stageB_relax'},
    'Final single point': {'folder': input_root / 'A1_CH4_top',
                          'incar': 'INCAR_stageC_SP',
                          'kpoints': 'KPOINTS'},
    'gas-phase reference': {'folder': input_root / 'G_CH4',
                            'incar': 'INCAR_stageB_relax'},
}, 'Energies are E₀ of the final single points.', notes=speaker_notes)
```

A phase may instead map model labels to these folder dictionaries:
`{'Relaxation': {'A': {'folder': a}, 'B': {'folder': b}}}`. Each model's tags
and mesh are read, with model labels in its cell. Unprovided phases show
`Not supplied`; absent INCAR tags show `Not set`. Default filenames are `INCAR`
and `KPOINTS`. The parser strips `#`/`!` comments and supports semicolon-separated
assignments. Only automatic Gamma/Monkhorst meshes are accepted. U is displayed
as the actual LDAUU array so element order is not guessed. The fixed rows are
ENCUT, ISPIN, MAGMOM, U (LDAUU), ISMEAR/SIGMA, EDIFF, IBRION/NSW, EDIFFG, k-mesh.
The library does not replace actual input values with conventional values.

Energy diagram data example:

```python
energy_diagram_slide(prs, 'First cleavage', 'The cluster has the lower barrier.',
    data=[{'label': 'Rh(111)', 'x': [0, 1, 2], 'y': [0, 0.8, 0.2]},
          {'label': 'Cluster/Rh', 'x': [0, 1, 2], 'y': [0, 0.5, -0.15]}],
    notes=speaker_notes)
```

Alternatively, `draw=ax_callback` receives a Matplotlib Axes for free-energy
lines, equilibrium markers, or custom reaction diagrams as in `fig_dG_deck.py`.
It is a Python callable, not a string evaluated as code. Default plots use Arial
20 pt and unboxed 16 pt legends. Include all computed comparable systems on the
same scale. Keep plot content to data, axes and labels; explanatory sentences
belong in the slide conclusion. A custom callback is responsible for its plot
content and must not add explanatory titles or shaded guide bands.

## Low-level helpers and migration

`core.py` includes `new_deck(template=None)`, `add_slide(prs, number=None)`,
`title`, `para`, `label`, `table`, `pic`, `lit`, `source`, `notes`, `legend`,
`renumber`, `bond_label`, `incar`, `kmesh`, `m`, and `Assets`.

- `para(slide, runs, left, top, width, size=18, align=PP_ALIGN.LEFT,
  height=0.4, spacing=None)`: paragraphs are strings or lists of `(text, style)`;
  styles `b`, `r`, `n` mean bold, red, navy and can be combined.
- `label(slide, text, left, top, width=Inches(2.5), size=18, bold=True,
  align=PP_ALIGN.LEFT, colour=None)`; `title(slide, text, size=None)`.
- `table(slide, header, rows, widths, top, row_h=0.42, hsize=16, bsize=14,
  red=(), bold=(), left=L0, width=BW, head_h=None, first_bold=True,
  legacy_header=False)` returns the table bottom in inches. Low-level `red`
  uses body-index pairs; new meetings should prefer the named-cell constructor.
- `pic(slide, path_or_stream, left, top, w=None, h=None, frame=False)`.
- `lit(slide, entry, base, left, top, w=None, h=None)` compresses screenshots
  over 700 kB to quality-92 4:4:4 JPEG in memory. It never writes beside sources.
- `source(slide, text, top=Inches(6.42), left=L0, width=Inches(11.5), size=13)`;
  `notes(slide, en, cn)`.
- `legend(slide, left, top, size=16, only=('Rh','Ce','O'), grouped=True)` groups
  all marker/label pieces by default. `bond_label(...)` tags a 10 pt bond label
  for the checker's explicit exception. Other text must stay at least 12 pt.
- `Assets(figures, manifest, literature, sources, cache)` holds meeting-local
  source paths. `ms(name, view)` writes quality-92 JPEGs to `cache`, `litpic`
  embeds historical source bytes, and `state` retains the 1029 front/top footprint.
- `incar(folder, filename='INCAR')`, `kmesh(folder, filename='KPOINTS')` and
  `m(number, nd=2, sign=False)` are reusable input/number helpers.

Template themes are retained. Without a template, the theme uses the original
1029 deck's Aptos Display/Aptos fonts, 13.333 × 7.5 inches, and the existing
navy `003576`, ink `1A1A1A` and red `E00000` palette.

`examples/deck_20261029.py` is an exact-content migration. It contains meeting
content and the original special-purpose placements; all helper implementations
are removed. It reads the original Stage-7 JSON, literature manifest, input
files and rendered structures. It imports no historical build module and writes
only to `examples/out/`. Set `DECKKIT_COMPUTECHEM` to relocate the read-only
ComputeChem root. It explicitly uses `legacy_header=True` and an ungrouped
historical legend to preserve the source deck. Its old formatting violations
are intentionally retained for comparison, rather than silently corrected.
New meeting scripts should use the slide constructors above.

```powershell
$env:PYTHONIOENCODING='utf-8'
& 'D:\Research\CatalystForge\.venv\Scripts\python.exe' .\examples\deck_20261029.py
& 'D:\Research\CatalystForge\.venv\Scripts\python.exe' .\compare.py original.pptx .\examples\out\group_meeting_Junbo_1029.pptx --json .\examples\out\comparison.json
```

## Checker and review

```powershell
& 'D:\Research\CatalystForge\.venv\Scripts\python.exe' .\check.py meeting.pptx --report .\meeting.check.json --png-dir .\meeting-png
```

`--report` defaults to `<current directory>/<deck stem>.check.json`, so checking
a read-only deck does not write beside it. The one-screen summary lists counts
by finding type and flagged slide numbers. JSON gives slide and shape IDs, the
text and estimate where applicable. Checks include:

- text below 12 pt, with a 10 pt exception only for library-tagged bond labels;
- out-of-bounds shapes, intersections with text-bearing shapes, estimated text
  overflow from Arial metrics, box size, paragraph spacing and font size;
- more than one table, nonwhite table fills, missing explicit grid borders,
  alignment, banding, table-font ranges, multiple red table cells, comparison columns;
- grey/light RGB and resolved theme text colours, CJK editable text;
- missing notes, English-first bilingual structure, approximate English word
  and sentence counts, cached real page numbers, title-slide centering/width;
- known semantic view/section/conclusion font ranges, forbidden process slides,
  INCAR slide count/rows/columns, technical tags, energy-used line and non-450-eV
  ENCUT/non-2 ISPIN values, missing pictures on source-backed slides, references.

The checker reports findings without changing the deck. A successful invocation
returns zero even when findings exist; inspect the JSON counts. Invalid files
raise an error. `compare.py` returns zero for no differences and one for a diff.
It compares slide count, normalized editable text (including table text), table
cell contents, speaker notes, picture count, embedded source-image SHA-256 hashes
and picture left/top/width/height with 0.05 inch tolerance. It does not compare
all formatting; the checker supplies the separate rule audit.

`--png-dir` invokes the existing read-only `Export-Slides.ps1` through WPS COM
at width 1500 and makes `contact_sheet.jpg` with numbered thumbnails, at most
1600 px wide. It requires one PNG per slide. Export errors/timeouts are recorded
in JSON, without presenting them as completed visual review. COM export is
limited to 60 seconds; after a timeout inspect the WPS session before retrying.

Overlap/overflow findings are estimates requiring visual confirmation. The
checker does not OCR screenshots or validate chemistry, literature support,
translation equivalence, actual vacuum, structure rendering, or the scientific
meaning of a concluding sentence. Historical shapes lack semantic role tags,
so intent such as subtitle/section/conclusion requires visual review. It also
cannot determine which results were computed today. Keep today's work in Next
plan and preserve user-authored wording and notes.

Look at the contact sheet, then each flagged slide PNG. Confirm that structure
frames show the real calculation cell and vacuum, and that source screenshots
are correctly cropped and support the claim. Last-slide references must cover
the screenshots. Literature screenshots and generated decks containing them
must not be committed to a public repository. Generated output is ignored here.

## Start a new meeting deck in 4 steps

1. Create a small meeting script. Configure its read-only input/data/image paths,
   output directory and optional existing template. Import `deckkit`.
2. Read the actual results and input files once. Supply plain data to the slide
   constructors, a concluding sentence and `(English, Chinese)` notes. Put
   unfinished results in their intended slide as dashed placeholders/empty cells.
3. Call `renumber(prs)` after any edits to ordering, and save to a new dated name.
   Preserve user-edited wording and notes before regeneration.
4. Run `check.py --png-dir`, review the contact sheet and flagged slides, and
   resolve findings. For a migration, also run `compare.py` against the original.

The binding source of rules remains
`../../references/group-meeting-deck.md`. This library automates layout defaults;
it does not replace scientific and visual review.
