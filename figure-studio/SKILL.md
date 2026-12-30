---
name: figure-studio
description: >-
  Build publication figures for this machine's research projects — data plots,
  drawn schematics, molecular structures, 3D atomistic renders, and multi-panel
  composites. Use for any request that ends in a figure — 作图, 画图, 出图, 做图,
  配图, 论文图, plot this, make a chart, build Figure 3, tidy this figure for
  submission, add a structure diagram. Owns the intake table, the verified local
  toolchain (matplotlib, RDKit, OVITO, Origin MCP), the per-project style
  registry, panel composition, the accumulated silent-failure list, and a library
  of advanced chart types (raincloud, forest, UpSet, Taylor, parity density,
  ternary, clustered heatmap, corrplot, free-energy diagram, 高级图表).
---

## Default visual standard

Use pure black (#000000) text on white (#FFFFFF) surfaces in all new or revised deliverables, including headings, body text, captions, table labels, links, footnotes, axes, tick labels, legends, and annotations. Use typographic hierarchy, spacing or underlining rather than gray or tinted text. Retain meaningful colored data marks, brand logos and small intentional accents; use explicitly requested exceptions only when necessary. Verify actual rendered text colors and backgrounds before delivery, including mobile views and exports where applicable.

# Figure Studio

Every figure on this machine starts here. The job is not "make a plot" — it is
**one claim per panel, rendered in the project's own visual system, verified by
looking at the output.**

## Step 0 — Ask, with a table. Always.

The user explicitly asked for this and it **overrides the standing "act, don't
ask" rule** for figure work only. Do not skip it, do not infer the answers, do
not fold it into a one-line question.

Print this table with your best-guess defaults already filled in, then let the
user correct rows. Use a markdown table — not AskUserQuestion, which cannot
show a table.

| # | 项目 | 默认（我的判断） | 说明 |
|---|---|---|---|
| 1 | 用途 | 期刊正文图 | 正文图 / SI / 幻灯片 / 答辩 — 字号规则完全相反 |
| 2 | 项目与风格 | 见 `projects/registry.md` | 复用已有风格，还是新建一套 |
| 3 | 版面宽度 | 183 mm | 89 单栏 / 120 / 136 / 183 双栏 |
| 4 | 图号 | Fig. N | 新图还是替换现有图 |
| 5 | 这张图要说的结论 | — | **一句话。没有这句就不要开始。** |
| 6 | 面板与数据来源 | — | 每个面板一个论点 + 对应数据文件路径 |
| 7 | 是否含结构 | 否 | 骨架式(RDKit/chem.py) / 3D(OVITO) / 手绘示意 / 无 |
| 8 | 后端 | matplotlib 组版 | matplotlib / Origin(见 traps) |
| 9 | 输出 | svg + pdf + png @600 dpi，另出合并 sheet | 投稿要 TIFF 时另说 |

Rows 5 and 6 are the only ones that cannot be defaulted. A figure without a
stated conclusion becomes a grid of whatever data happened to exist — that is
exactly how the weak panels in this repo's history got made.

Then read the references you actually need:

- `references/toolchain.md` — what is installed, which interpreter, when to use which
- `references/house-style.md` — typography, palette, the `Page` contract
- `references/composition.md` — panel grammar, chart-type choice, layouts that are not 2×2
- `references/icon-pathway-workflow.md` — user-approved 2026-12-27 icon-led layered scientific pathways: coloured domain bands, flat scientific pictograms, consistent dashed groups, supported/unresolved routes, editable vector example
- `references/advanced-charts.md` — claim → advanced chart (raincloud, forest, UpSet, Taylor, parity,
  ternary, clustered heatmap, free-energy diagram, …) implemented in `assets/advanced.py`
- `references/traps.md` — verified silent failures; read before touching Origin
- `references/review-checklist.md` — code pass (`lint`) + eye pass + how to write a review for another agent
- `projects/registry.md` — per-project visual identity

## The two-stage pattern

Structures render first, composition second, because they need different
interpreters:

```
build_*.py   (render-venv python)  ->  renders/*.png   (OVITO, transparent)
make_figN.py (pur_bridge_env python) ->  FigN.{svg,pdf,png}  (matplotlib)
```

Never inline an OVITO render into the composition script. The render is slow and
deterministic; the layout is fast and iterated twenty times.

## Non-negotiables

For a manuscript set, plan the mix of scientific objects and measurements across the paper. See [objects and measurements in a figure set](references/composition.md#objects-and-measurements-in-a-figure-set) for source-verified examples and checks at the final page width.

Before building or changing a figure, read `references/house-style.md` → "The user's figure feedback": every
item there (whitespace, separable panels, out-of-range points, the 2026-10-23 mark-up, no AI-feel text cards, no
3D icons, asset sourcing and review, no text backgrounds, one frame and outline style, bold legends) was asked
for or rejected by the user on a real figure.

1. **Look at the PNG before reporting done.** Run `vcheck` first (skill `visual-check`): it skips unchanged images, flags overlaps, clipping, small and struck text locally, and gives one small preview plus crops, so the look costs a fraction of a full read. Then read its `preview.jpg`. Every
   tool here returns success on operations that produce a broken figure —
   Origin especially, but matplotlib too (overlapping labels, clipped axes,
   white-on-white). `ok` is not evidence. This is the one rule that has caught
   real defects every single time it was applied.
2. **Chemistry and structures get read as chemistry, atom by atom.** A drawn
   structure is a scientific claim. Looking at the PNG is not reading it: trace
   every bond, count every valence, check every bracket. Past real errors, all
   of which rendered cleanly and several of which survived one review: a
   polyether ending on its ether oxygen (a peroxide); an isocyanate whose
   linear carbon vanished so N=C=O read as O=N (nitroso); repeat brackets
   facing outward and one bond early, enclosing a unit that does not repeat
   into the polymer; a methyl pointing into its own chain angle; two reciprocal
   H-bonds crossing in an X. See `traps.md` for each.
3. **Never invent a structure that is not public.** A supplier polyol with an
   undisclosed backbone is drawn as a labelled block, not a guess. See
   `chem.block()`.
4. **One panel, one claim.** If two panels support the same claim, merge them.
   If a panel supports none, delete it.
5. **Do not draw a relationship the data does not have.** Two points are not a
   trend line. Categorical stages are not a continuum. Two incommensurable
   quantities do not share an axis.
6. **Live text in the SVG.** `svg.fonttype: none`, `pdf.fonttype: 42`. Editors
   and reviewers need selectable text; rasterized labels also defeat grep-based
   label audits.
7. **Run the overlap audit before saving.** `layout.audit(pg.fig)` measures
   every placed text, legend, axis label, title and drawn tick label, and
   reports real intersections. It catches the 20 % overlaps you read past. It
   does **not** check text against data marks, or data marks against each
   other — those you still have to see. An n = 6 strip once showed five dots.
   `lint.lint(pg.fig)` runs next to it (both inside `Page.save`) and reports what a
   reviewer otherwise finds by eye: two-point reference lines on symlog/semilog axes,
   keyless or word-only legends, uneven title gaps, empty bands, mixed decimals,
   look-alike series, partial frames, and a flattened type hierarchy. Before reviewing
   anyone's figure set, and before reporting your own, follow
   [the review checklist](references/review-checklist.md).
8. **No generic box-and-arrow flowcharts, and no rigid templates either.** (user, 2026-09-30:
   "我非常不喜欢这张box-and-arrow flowchart"; then "不用这么死板…让这个流程图更好看一些".) Rounded boxes
   joined by arrows, decision boxes and yes/no branches are out for every workflow, pipeline, method
   or contract schematic. **Every line comes from `assets/flowlines.py`** (one arrow family per figure,
   black ink, fixed weights; see the module's "Line and arrow system" and "Choosing the layout" tables;
   user, 2026-12-03: "线的风格起码要一致"). Design the workflow around the scientific object and its transformation:
   [the scientific workflow figure module](references/workflow-figures.md) covers data-bearing insets,
   image provenance, black connectors and the final check in Figure-Best. A compact
   [metro-map track](assets/track.py) (one line, parameters as stations, soft bands grouping stages,
   failing verdicts as curved branches carrying their condition; reference QSQ Fig. 1b) suits a sequence
   or decision path; a [parameter strip](assets/strip.py) suits one stage. See
   `references/composition.md` → "Scientific workflow figures".
   **Scoped alternative (2026-12-27, user supplied a paper figure):** for icon-rich scientific mechanisms, competing routes and interdisciplinary pathways, use [icon-led layered pathway figures](references/icon-pathway-workflow.md). Its original coloured stage outlines, dotted/dashed subgroups and one consistent coloured/grey route-arrow family are allowed when semantically useful; the old black-line rule remains the default for NCE-style workflows and quantitative plots. Do not turn the new archetype into a generic box-and-arrow template. **User correction, 2026-12-28:** for this icon-rich mode, generate the small illustration modules using a consistent image-model style anchor or a matched sprite sheet; assemble geometry, typography and routes separately as editable vector objects. Use the latest V4 compact journal-style kit for layout and common icons, preserving V3's restrained detail and varied spot colours; avoid oversized dashboard cards, generic big titles and over-literal bespoke icon concepts. One icon means one semantic role throughout a figure/manuscript; never reuse a pictogram for a different concept. Search the reusable icon catalogue before generation and maintain an icon-to-role map. V2 detailed art is optional only if requested; V1 and V3's dashboard-like layout were rejected aesthetically. For data-bearing figures use verified measured/simulated data and follow the appropriate journal image policy.
9. **A figure must not state more than the data shows.** Captions and in-figure
   text describe what was measured. A mechanism that nothing measures does not
   go in a figure, however plausible.

## Coding rules (user, 2026-10-26; applies to all code)

"入口只校验一次，拒绝重复判空和滥用 try/catch；单次逻辑不乱抽函数，低概率防御先征求同意。"

- **Validate once, at the entry point.** Check inputs where they enter (CLI arguments, file or config load, API/IPC boundary, public function). Code past that point trusts the validated values: no re-checking the same value for null, empty or range in callees.
- **No try/catch abuse.** Catch only where the code can actually handle or translate the error (top-level reporting, a real retry or fallback, a boundary that must not throw). Do not wrap blocks just to log-and-rethrow, swallow errors, or "be safe".
- **Do not extract one-off logic.** Logic used in one place stays inline. Extract a function only when it is reused, or when it names a genuinely separate concept the caller needs.
- **Ask before low-probability defense.** Guards for cases the entry validation already rules out (impossible states, rare race or IO edge cases, extra fallbacks) are proposed to the user with the concrete scenario, not added silently. Likely failure modes the task actually depends on are still handled.

## Legends

A framed legend is allowed and is usually right once a panel carries more than
four or five series. Use `layout.legend(...)`: hairline frame, white fill,
tight padding, house ink.

- Put it in a corner the data structurally cannot reach. An Arrhenius panel
  always has two empty corners; a descending series leaves the bottom-left and
  top-right free. Say which corner and why in a comment.
- Direct end-of-line labels stay fine for three or four well-separated series.
  They fail silently when two series converge — two trajectories finishing 3 %
  apart put their labels on top of each other.
- Two columns beat one tall column when the legend sits under the data.
- Whichever you choose, `layout.audit` decides whether it worked.

## Output contract

Every figure ships **three formats, always**: `svg` (editing), `pdf`
(submission), `png` (looking at, and for chat). `Page.save()` writes all three
at 600 dpi with a white facecolor.

**And a combined sheet.** Once a project has more than two figures, also build
one sheet that shows them together, as `svg` + `pdf` + `png`. Use
`assets/make_sheet.py`: it nests each figure's SVG so the sheet stays vector
with live text, namespaces the child ids, and drives headless Chrome for the
PDF with an `@page` box the exact size of the sheet.

On a sheet, **figures may be scaled down individually** — a contact sheet does
not have to show everything at submission size. Scale each figure by what it
needs: a 183 mm panel usually goes to ~0.78, while an already-narrow column
figure needs less reduction. The per-figure PDFs and SVGs remain the
submission artifacts; the sheet is for reading them together.

Send the PNG to the user with `SendUserFile` when the figure is built or
meaningfully changed — not on every intermediate save.

## The figure editor — every figure must stay editable

The user adjusts finished figures by hand in a browser editor (BioRender-like: layers, properties, colours,
drag and drop). The edits are **data**, re-applied on every render, so the script stays the source and a rerun
never loses them. Every figure built with this skill must work with it:

- **Save through `Page.save(here, stem)`** (or call `tweak.apply(fig, here, stem)` right before `savefig` when a
  script does not use `Page`). It reads `<stem>.tweaks.json`, applies it, tags every artist with an SVG id and
  writes `<stem>.tweak_keys.json` with the render command. Never `savefig` around it.
- **One script drawing several figures** passes the arguments that redraw just one:
  `pg.save(HERE, stem, rerun_args=[str(n)])`, and the script must accept them.
- **Save with `facecolor=fig.get_facecolor()`**, not a literal colour, so a background chosen in the editor holds.
- **Build what should be editable as real artists**: labels as `ax.text`/`ax.annotate` (leader lines as
  `annotate(..., arrowprops=...)` so the line follows the label), category labels as tick labels, keys as
  `legend`, markers as `scatter`. Give series a `label=` — the editor shows it as the layer name.
- Keep text strings stable between runs; a text's key is its string, and a changed string orphans its edits
  (the render prints "tweaks: ... match no artist any more").
- **`<stem>.tweaks.json` is part of the figure** and the user's work in progress: keep it beside the figure,
  commit it only when the user says so, in its own commit, and never revert or "clean up" it.
- For a new script, use the Figure-Best project's current TWEAK_VERSION and run `python <tweak.py> --check <figure folder> <stem> --rerun` with the project interpreter before handoff. Resolve any reported errors, including outlined text, a cropped SVG, an unseeded rerender or a missing script. See [Figure-Best](../figure-tweak/SKILL.md) for supported layouts and the editable export contract.
- **Figures not drawn by a script** (Origin, R, a PNG from elsewhere): `figure_tweak.py --overlay <file.svg|png>` (or the editor's “＋ 外部图”) puts an annotation layer on top — text, arrows, brackets, boxes — and writes `<stem>_annotated.svg/png/pdf`; the source is never changed. Prefer redrawing in matplotlib when the data exist.
- **Source of the editor parts**: `D:\Research\FigureTweak\figuretweak\` (public `github.com/stloendays/FigureTweak`)
  is the canonical copy of `tweak.py` (`TWEAK_VERSION` 2.0), `figure_hub.*`, `onboard.py` and the editor. The copies
  in this skill's `assets/` (`tweak.py` 1.2) serve older projects only; take a new project's files from the repo.
  An optional `<root>/figure_labels.json` maps stems to the paper's figure numbers; its order is the order the
  editor lists them in. Two figures with the same stem under one root (QoI: `composite/fig7/Fig7` and
  `nc/fig7/Fig7`) are told apart by their path below the root, and the labels file may key either by that path.
- **The user opens it through Figure-Best** (desktop shortcut `Figure-Best.lnk` →
  `D:\Tools\Figure-Best\Figure-Best.exe`; renamed from FigureTweak in 2.0). The start page lists every paper with
  editable figures (git repository = paper, worktree = version) with thumbnails. **New paper: 接入新论文** on its
  figures folder, or drop the folder on the exe: it hooks `Page.save`, adds `tweak.py`, re-renders, compares PNGs
  pixel by pixel and writes `figure_labels.json`. Registry: `%LOCALAPPDATA%\figure_hub\papers.json`. Port 8766;
  a second launch reuses the server. Details and the debugging table: the `figure-tweak` skill.
- **Mathtext labels** (`$\tau$`, `$10^{-3}$`) are written to the SVG as one `<tspan>` per glyph; the editor handles
  them since FigureTweak 1.0 (before, a reworded or restored one turned into a 16 px letter-spaced line).

What the editor can change: move or resize a whole chart (panel letters stay), move texts, axis titles,
legends and tick/category columns; reword (multi-line or joined into one line), resize, bold/italic, align
left/centre/right and rotate any text or tick column; insert new text; recolour one object or the whole figure
(old colour -> new, so colour-coded series keep their coding); line width (a chart's frame separately from its
data), opacity, show/hide; marker area (marker positions are data and never move); chart and canvas background
and its opacity; line style (solid, dashed with set dash/gap, dotted, dash-dot), the markers on a line (shape, size, edge, hollow); the colour map and colour range of heat maps, contours and colour-coded scatters (colorbars follow their chart and keep their tick wording). Multi-select with align/distribute, snapping guides, an overlap check, undo/redo. Insert arrows, lines/leaders, significance brackets (*, **, n.s.) and rounded boxes; a format painter; and a cross-figure consistency check (panel letters, titles, axis titles, tick labels, legends) that can set one size for all outliers. The consistency check reads the base font sizes recorded by tweak.apply, so keep the same role at the same size in a new figure from the start.

## Self-test

`assets/example_figure.py` exercises all three paths — RDKit structure,
`chem.py` skeletal drawing with a hydrogen bond, and an honest data panel.
Run it after any environment change:

```bash
D:/Tools/pur_bridge_env/Scripts/python.exe example_figure.py
```

It is also the evidence for rule 1. Its first build drew an O···O contact that
cut straight through the donor's own C=O, under a caption reading N–H···O=C.
Every call returned success. Looking at the PNG is what caught it.

`assets/advanced_gallery.py` builds all 20 chart types in `advanced.py` on synthetic data
(`AdvancedGallery_A/B/C/D`; D = magnified insets and spectrum stacks) and audits each page. Run it after editing `advanced.py` and look at the
three PNGs. Its first build shipped a legend on the data, a colour-bar label on a Taylor diagram and a
stats line running into the next panel. The audit caught none of them.

## Where figures live

```
<project>/analysis/figures_composite/
    style.py            # project's visual system; copy, do not import across projects
    tweak.py            # editor hand-edits layer; Page.save calls it
    layout.py           # legend boxes and the overlap audit
    lint.py             # review checks the overlap audit cannot see
    advanced.py         # advanced chart types, if the project uses any
    chem.py             # skeletal primitives, if the project draws structures
    make_sheet.py       # composes the figures into one sheet (svg/pdf/png)
    figN/
        make_figN.py    # composition
        build_*.py      # structure renders, if any
        renders/        # OVITO output, transparent PNG
        FigN.{svg,pdf,png}
    Sheet_all_figures.{svg,pdf,png}
    README.md           # what is drawn atom-for-atom vs. as a block, and why
```

Each project keeps its **own copy** of `style.py`. They are allowed to diverge;
a shared import would couple two manuscripts' visual decisions together.
