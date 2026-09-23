---
name: nature-figures
description: Legacy Origin-2024 recipe for data figures, kept for its Origin/LabTalk specifics. Superseded by the figure-studio skill, which should be used for new figure work; consult this only when driving Origin directly through the originlab MCP.
---

> **Superseded by the `figure-studio` skill.** That skill owns the intake
> table, the verified toolchain (matplotlib / RDKit / OVITO / Origin), the
> per-project style registry, and the full trap list. Use it instead.
>
> **Correction to this file:** prefer `@GVC=0` over `@CTP=0` for a white export
> background. `@GVC` is a session-only bool; `@CTP` writes user preferences and
> cannot be read back through the MCP, so restoring it is a guess.


# Nature-quality data figures

Applies to any request that ends in a figure of data: 作图, plot this, 画个图,
make a chart, tidy this figure up, prepare it for submission.

Two mediums, two different specs. Decide first, because the type sizes are
opposite:

| Target | Width | Text size | Colour |
|---|---|---|---|
| **Journal figure** (default) | 89 / 120 / 136 / 183 mm | **5–7 pt** | colourblind-safe, no red/green pair |
| **Slide / 讲稿 figure** | fill the slide | **16–24 pt** | high contrast, one red highlight |

The user's slide rules (see their global memory: white table backgrounds with
grid lines, no light-grey body text, no small type, highlight one value in red)
govern the slide case and **override** the 5–7 pt journal rule there. Never
ship a 7 pt figure into a talk.

## The one non-negotiable rule

**Export it, open the PNG with Read, and look at it before reporting done.**

Origin reports success on operations that produce a broken figure. Verified
failures on this machine: a page-size command that silently collapsed the page
and exported coloured rectangles; axes left unscaled so all data sat in one
corner; a legend rendered off the page edge; a series drawn in near-white on
white. Every one of those returned `ok`.

So the loop is: build → export PNG → `Read` it → fix what you see → re-export.
Never skip the look. Never report a figure as done on the strength of `ok`
responses.

## Recipe

Full working reference: `scripts/nature_figure.py` in this skill directory.
Constants and their derivations: `references/origin-facts.md`.

Order matters.

1. **Light mode first.** `execute_labtalk({command: "@CTP=0;"})` *before*
   creating the graph. Without it every export is dark-themed and unusable —
   this install ships with `@CTP=2`. Restore `@CTP=2` when you are done; it is
   a register-based setting that persists into the user's Origin UI.

2. **Data in.** `import_csv` / `import_excel`, then `create_plot`.

3. **Physical page.** `page.width` / `page.height` are in **1/1000 inch**,
   never mm, whatever `page.unit` says:

   | Column | mm | `page.width` |
   |---|---|---|
   | single | 89 | 3504 |
   | 1.5 | 120 / 136 | 4724 / 5354 |
   | double | 183 | 7205 |

   Height: `mm / 25.4 * 1000`, and the figure must not exceed 170 mm (6693).

4. **Layer margins**, in % of page: `layer.left=18; layer.top=8;
   layer.width=76; layer.height=70;`. Small pages need generous margins or the
   axis titles fall off the page.

5. **Rescale the axes** — `create_plot` does not: `execute_labtalk({command:
   "layer -a;"})`.

6. **Type.** Origin's font number is not the printed point size. Measured on an
   89 mm page: `true_pt ≈ 0.533 × origin_size`.

   | Want | Set `font_size` |
   |---|---|
   | 7 pt | 13 |
   | 6 pt | 11 |
   | 5 pt | 9 |

   `set_graph_font({font_name: "Arial", font_size: 13, target: "all",
   tick_font_size: 11, legend_font_size: 11})`. Sans-serif only.

7. **Colour, explicitly, every series.** Origin's defaults include a near-white
   that vanishes on paper. Okabe–Ito, in order:

   `#0072B2` blue · `#D55E00` vermillion · `#009E73` green · `#CC79A7` pink ·
   `#E69F00` orange · `#56B4E9` sky · `#F0E442` yellow · `#000000` black

   Never pair red with green. No rainbow/jet colourmaps. No coloured text.

8. **Ticks in, minor ticks on**: `set_tick_style({tick_direction: "in",
   major_length: 4, minor_count: 1, show_minor: true})`.

8b. **Annotations, then size each one.** `add_text_label` places text in data
   coordinates and is the right way to do panel letters and direct series
   labels. `set_graph_font` will *not* size them at any point in the sequence —
   its only targets are `all`, `axes`, `title`, `legend`, `tick`, and free text
   objects are in none of them, so they render at Origin's default and dwarf
   the figure. Take `label_name` from the tool's response and set the size
   yourself:

   `add_text_label({text: "a", x: …, y: …})` → `execute_labtalk({command:
   "<label_name>.fsize=13; <label_name>.font=font(Arial);"})`

   Labelling curves directly beats a legend box: it is what Nature asks for
   ("keys or keylines in the figure"), and it sidesteps the placement bug below.

9. **Export.** `export_graph` — `width` is in pixels and sets the physical
   size: `pt = 0.2425 × px + 0.5`.

   | mm | `width` px |
   |---|---|
   | 89 | 1038 |
   | 183 | 2137 |

   Export **PDF** for submission (Nature takes .ai/.eps/.pdf and rejects
   .png/.tiff/.jpeg for main figures) and a PNG at the same width purely so you
   can look at it.

## What to check when you look

- Background white, ink black. Any grey background means `@CTP` was not 0.
- Every series visible and distinguishable in greyscale as well as colour.
- Axes span the data; no data touching or crossing the frame.
- Tick labels, axis titles and legend all fully inside the page, nothing clipped.
- Legend does not sit on top of data.
- Units on both axis titles.
- Text neither hairline-thin nor shouting — compare against the 5–7 pt target.
- Panel labels **a b c**, lowercase bold, top-left of each panel.

## Known defects on this install

- **Phantom hairline over text.** *Every* exported text object — axis titles,
  legend entries, `add_text_label` annotations — carries a thin line spanning
  the text width at cap height, in both PNG and SVG. It reproduces on every
  template and is not removable through `xb.frame`, `xb.underline` or
  `label -r`; those properties read back as `nan`, so the writes are silent
  no-ops. Root cause not established. Say so when handing a figure over for
  submission; in the vector PDF each one is a separate path object and deletes
  in one click in Illustrator or Inkscape.
- **`set_graph_title` does not appear** in the export. Use `add_text_label`.
- **Legend placement is unreliable** at small page sizes: with the same
  `set_legend` call it rendered inside the page at `layer.top=10;
  layer.height=66` and was absent from the page entirely at `top=8; height=70`
  and `top=14; height=62`. `legend -r` did not change this. Prefer direct
  series labels; if a legend box is required, look at the PNG and adjust the
  layer margins until it lands.
- `execute_labtalk` takes `command`, not `script`.
- LabTalk state is write-only from the MCP: `get_labtalk_variable` rejects any
  name containing `.` or `@`, and `execute_labtalk` returns only an execution
  flag. So restore `@CTP=2` from the known value rather than reading it back.

## Reporting

Say what the figure shows and give the numbers that matter. Do not narrate the
build steps, and do not annotate every minor imperfection — state the ones that
affect the science or the submission, then stop.
