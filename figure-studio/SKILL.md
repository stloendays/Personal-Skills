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
- `references/advanced-charts.md` — claim → advanced chart (raincloud, forest, UpSet, Taylor, parity,
  ternary, clustered heatmap, free-energy diagram, …) implemented in `assets/advanced.py`
- `references/traps.md` — verified silent failures; read before touching Origin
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

1. **Look at the PNG before reporting done.** `Read` the output image. Every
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
8. **No box-and-arrow flowcharts, ever — and no rigid templates either.** (user, 2026-09-30:
   "我非常不喜欢这张box-and-arrow flowchart"; then "不用这么死板…让这个流程图更好看一些".) Rounded boxes
   joined by arrows, decision boxes and yes/no branches are out for every workflow, pipeline, method
   or contract schematic. Design the schematic; the default is a **metro-map track**
   (`assets/track.py`: one line, parameters as stations, soft bands grouping stages, failing verdicts
   as curved branches carrying their condition). A plain **parameter strip** (`assets/strip.py`)
   suits a single stage. See `references/composition.md` → "Workflows are designed, not boxed".
   Reference implementation: QSQ Fig. 1b.
9. **A figure must not state more than the data shows.** Captions and in-figure
   text describe what was measured. A mechanism that nothing measures does not
   go in a figure, however plausible.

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
(`AdvancedGallery_A/B/C`) and audits each page. Run it after editing `advanced.py` and look at the
three PNGs. Its first build shipped a legend on the data, a colour-bar label on a Taylor diagram and a
stats line running into the next panel. The audit caught none of them.

## Where figures live

```
<project>/analysis/figures_composite/
    style.py            # project's visual system; copy, do not import across projects
    layout.py           # legend boxes and the overlap audit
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
