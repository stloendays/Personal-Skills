# Origin 2024 + originlab MCP: measured facts

Machine: `D:\BaiduNetdiskDownload\Origin\Origin64.exe`, FileVersion 10.1.0
(Origin 2024, `@V = 10.100178`). MCP: garethbeaumo/originlab-mcp v0.2.1 at
`D:\Tools\originlab-mcp`. All numbers below were measured on 2026-09-04 by
building figures and measuring the exported files, not read from documentation.
Re-measure if Origin is upgraded.

## Dark mode

`@CTP` controls Origin's Dark Mode and is register-based, so it persists across
Origin instances and is a real user preference.

| `@CTP` | SVG stroke | PNG background |
|---|---|---|
| 2 (this user's setting) | `#D9D9D9` | 56 (dark) |
| 0 | `black` | 255 (white) |

Set `@CTP=0` before building, restore `@CTP=2` after. While dark mode is on,
Origin also remaps named colours at render time — `color(white)` came back as
`#262626` — so colour commands cannot compensate for it. Setting `page.color`,
`layer.color`, `@DM` and `@GDM` all failed to change the export; `@CTP` is the
only lever that worked.

GUI equivalents, if the user prefers to fix it permanently: Preferences >
Options > Page tab, uncheck "Dark Mode: Copy as displayed, excluding background
auto color"; or the "Follow Dark Mode Color" checkbox in the Export Graph
dialog.

## Page geometry

`page.width` / `page.height` are in **1/1000 inch** and ignore `page.unit`.
Setting `page.unit` to 1..5 changed nothing in the readback. Origin snaps the
value slightly (asked 3504, got 3497).

Default graph page is 6432 × 4923 = 163.4 × 125.0 mm.

Setting `page.width=89` — i.e. treating the unit as mm — collapses the page to
2.3 mm and exports coloured rectangles with no plot. This returns `ok`.

`layer.left/top/width/height` are already in **% of page** (default 17.86 /
11.58 / 68.24 / 71.77) and do not need `layer.unit` changed.

`create_plot` does not rescale axes to the data. `layer -a;` does.

## Export scaling

`export_graph`'s `width` is in pixels and determines the physical size of the
vector output; the page size only fixes the aspect ratio.

| `width` px | PDF MediaBox |
|---|---|
| 400 | 34.57 mm |
| 600 | 51.51 mm |
| 800 | 68.79 mm |
| 1000 | 85.72 mm |
| 1400 | 119.94 mm |
| 1600 | 137.23 mm |

Fit: `pt = 0.2425 × px + 0.5`. Verified: `width=1038` → 88.90 mm against an
89 mm target. 183 mm → 2137 px.

Formats: `png`, `svg`, `pdf` only.

## Type size

Origin's font number is not printed points. Measured from cap heights in a
1038 px (88.90 mm) export:

| `font_size` | rendered |
|---|---|
| 7 | 3.73 pt |
| 11 | 6.78 pt |

`true_pt ≈ 0.533 × font_size`, so 5/6/7 pt ← 9/11/13. Re-measure if the page
width changes, since the relationship is relative to page size.

## Nature specification

Sources: [Formatting guide](https://www.nature.com/nature/for-authors/formatting-guide),
[building and exporting figure panels](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/).

- Widths 89 mm (single), 120 or 136 mm (1.5), 183 mm (double). Max height
  170 mm; full page depth 247 mm.
- All text between **5 pt and 7 pt**, sans-serif, Helvetica or Arial.
- Preferred formats .ai, .eps, .pdf, editable/unflattened. **Not accepted** for
  main figures: .jpeg, .tiff, .png, Canvas, DeltaGraph, Tex, ChemDraw,
  SigmaPlot, Coreldraw. Extended Data rasters max 300 dpi.
- Avoid red/green combinations and rainbow scales. Keys inside the figure
  rather than colour descriptions in the caption. Avoid coloured text. Text
  contrast ratio > 4.5.
- Panels labelled alphabetically.

## MCP tool quirks

- `execute_labtalk` parameter is `command`. Passing `script` fails validation.
- `get_labtalk_variable` rejects any name containing `.` or `@`, so neither
  `page.width` nor `@CTP` can be read back through the MCP. `execute_labtalk`
  returns only an execution flag, not the value, so LabTalk state is
  effectively write-only from the MCP — restore `@CTP=2` from a known value
  rather than trying to read it.
- `set_graph_title` succeeds but the title is absent from the export.
- `apply_publication_style` defaults (axis_title_size 28, tick_font_size 20,
  line_width 2, symbol_size 10) are sized for Origin's default 163 mm page and
  are far too large once the page is 89 mm.
- `set_graph_font`'s `target` accepts only `all`, `axes`, `title`, `legend`,
  `tick`. Free text objects from `add_text_label` are in none of those groups
  and keep Origin's default size no matter when they are created. Size them
  individually via the `label_name` the tool returns:
  `<label_name>.fsize=<n>; <label_name>.font=font(Arial);`
- `create_plot` already builds a legend object; `set_legend` and `legend -r`
  adjust it but neither creates one, and on a small page it can land outside
  the page entirely.
- `close_origin` releases COM cleanly and leaves no orphan `Origin64` process.

## Measured 2026-09-21 (PUR-NEW panel set)

- **Session-only dark-mode lever: `@GVC=0`.** `@GVC` (Graph-Virtual-Color) is
  typed `bool`, not `registry`, so it is not persisted and needs no restore.
  `0` = keep the page white, `1` = virtual colour, `2` = follow the GUI dark
  mode (this user's value). With `@GVC=0` the page exports at 255,255,255 and a
  layer set to `color(200,220,240)` renders exactly that. Prefer it over
  `@CTP=0`, which writes a user preference. Confirming the diagnosis: under
  dark mode a custom RGB is remapped, `color(200,220,240)` → `(27,63,99)`,
  while an indexed saturated colour (`layer.color=2`) renders pure red.
- **Every text object exports with a stray rule along it.** Axis titles, legend
  entries and `add_text_label` text each get an extra `<path>` immediately after
  their `<text>` in the SVG, drawn at cap height (baseline − ascent), full text
  width, `stroke-linecap:butt`. Tick labels are clean. `.underline`, `.frame`
  and `.border` do not exist on the object, `Text.text$` reads back plain, and
  changing the font does not help — it is not a property that can be turned off.
  Related: `@LCT` is documented as "line cap for frame around text and legend
  objects", so this is Origin's text frame leaking one edge.
  Fix in post: delete the `<path>` that follows each `<text>` in the SVG, then
  **rasterize the cleaned SVG** instead of editing the PNG. Chrome does it with
  no extra dependency, taking W,H from the SVG's own `width`/`height` (ceil):
  `chrome --headless=new --disable-gpu --hide-scrollbars
  --force-device-scale-factor=1 --default-background-color=FFFFFFFF
  --window-size=W,H --screenshot=out.png file:///in.svg`.
  Scripts: `clean_origin_export.py` then `render_svg.sh`, both under
  `D:\Research\PUR-NEW\analysis\figures_origin\scripts\`.
  Editing the PNG directly is lossy and was the wrong route. The rule sits at
  cap height, exactly on the top bar of capital letters, so whitening the band
  cuts `E` down to `Ɛ`. The raster is also offset from the SVG coordinates
  (~4 px at width 2000) and its line runs ~15 px past each nominal endpoint, so
  a fixed pad leaves an ~8×3 px stub at both ends of every title. If the PNG
  must be edited, whiten a pixel only where there is no ink beyond stroke width
  above and below it, and walk along the dark run to find the true ends — that
  is what `clean_png_text_rules` in the MCP now does.
- **`apply_publication_style` is not worth using.** It overwrites every plot
  colour with its own Okabe-Ito palette (so set colours *after* it, never
  before), it renders all connecting lines as 1-px hairlines whatever
  `line_width` says, and `set_plot_line_width` cannot recover them afterwards.
  Its `x_label`/`y_label` are written verbatim, so `\+(o)C` appears literally;
  `set_axis_title` does parse the escapes. A plain `create_plot` plus
  `set_graph_font` / `set_axis_title` / `set_tick_style` / `set_plot_color`
  gives solid lines and a correct legend.
- **`set_plot_line_style`'s map is correct**; an earlier note here claimed it
  was off by one, which calibration disproved. `set %C -l 0` = no line,
  `1` = solid (duty 1.00), `2` = dash. When a style call appears to do nothing
  or to draw the wrong thing, the cause is layer grouping, not the code map —
  the group's increment rules take over every per-curve property. Ungroup with
  `Layer.Plot.Ungroup()` (or build with `group=False`) and the codes behave.
- **Never call `set_legend` with a `position`.** It computes the anchor
  linearly, so on a log axis the legend lands far off-scale (Y=15 on a
  1000–40000 axis) and looks deleted; the object still exists. Place it by
  hand in data units instead: `win -a GraphN; Legend.x=<x>; Legend.y=<y>;`.
  A legend once lost cannot be rebuilt — `legendupdate`, `legendupdate mode:=0`,
  `legend -r 1` and `label -sl -n Legend` all fail — the graph has to be
  recreated. (`label -sl` does create an object but `\n` inside the LabTalk
  string becomes a literal "n".)
- **`import_csv` header detection needs ≳5 data rows and no blank cells.** With
  fewer, or with gaps, the header row is imported as data, column A turns Text,
  the X axis goes categorical and long names are lost. Re-importing into the
  same sheet does **not** re-type the columns — import to a new sheet name.
  For a 2-bar panel, pad to 7 rows with off-axis dummy X values and lay the
  series out XYXY rather than leaving blanks.
- Per-plot styling via LabTalk does not work at all: `range rr=[Graph1]1!2;
  rr.color=...`, `set rr -c ...`, `set rr -k/-z/-w` all return True and change
  nothing. Use the MCP's `set_plot_color` / `set_plot_symbols` /
  `set_symbol_size` per plot index.
- `export_all_graphs` reports "no graphs to export" even when graphs exist;
  export one at a time.

## Measured 2026-09-23 (Catalyst-Essay F8 rebuild)

- **Text-object properties resolve against the *active graph*, not the graph
  you name.** `Text.fsize=20;` returns `False` whenever a different graph is
  active, which reads exactly like the "property does not exist" no-op above
  and sends you hunting for the wrong cause. Activate first and it returns
  `True` and applies: `win -a GraphN; Text.fsize=20;`. Same for `Text1`,
  `Text2`, … from successive `add_text_label` calls.
- **Line objects from `add_line_to_graph` cannot be restyled by name.**
  `Line.color=...` works on a graph holding one line, but with several lines
  `Line1` / `Line2` / `Line3` all return `False` — the second and later objects
  are not addressable. `add_line_to_graph`'s own `color` and `line_style`
  arguments are accepted and ignored, so every line after the first draws
  solid black. Colour-coded segments need one graph per colour, or a plotted
  series instead of line objects.
- **The SVG cleanup route works unchanged on a two-panel figure:**
  `clean_origin_export.py` removed 14 rules from the left panel and 10 from the
  right, and Chrome rasterised both with glyphs intact (verified at native
  resolution on `CH\-(4) suppression`, subscript and all). Do the cleanup on
  the SVG and rasterise; never touch the PNG.
- `page.height` is inert on the `line` template here: `page.width` alone drives
  both dimensions and the page stays square, so a wide two-panel page could not
  be built. Multi-panel layout via `layer2.left/top/width/height` is also a
  silent no-op, and `layer -s 2` and `larrange` both error. One graph per panel,
  composed after export, is the route that works.
