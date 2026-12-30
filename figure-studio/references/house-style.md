# House style

The canonical implementation is `assets/style.py`. Copy it into the project,
adjust the palette block for that project, and leave the `Page` class and `RC`
dict alone.

## Typography — journal figures

| Element | Size | Weight |
|---|---|---|
| Panel letter | 9 pt | bold |
| Panel title | 7 pt | bold |
| Axis label | 7 pt | regular |
| Tick label | 6.5 pt | regular |
| In-panel annotation | 5.3–6 pt | regular |
| Heteroatom label | 5.6 pt | regular |

Arial throughout. `svg.fonttype: none` and `pdf.fonttype: 42` keep text live.
Ticks point **in**, 0.6 pt axis lines, 2.4 mm major / 1.3 mm minor.

Nothing below 5 pt. Anything smaller stops being readable after the journal
downsamples the figure.

## Typography — slide figures (opposite rules)

The user's standing slide rules **override** the journal sizes and are not
negotiable:

- Concluding sentences 16–24 pt, table headers 14–18 pt, table bodies 12–14 pt,
  section labels 20 pt bold. **Nothing at 9–11 pt.**
- Tables: plain white background with visible grid lines. No grey banded rows,
  no whole column coloured to encode a category.
- **Pure black text (#000000)** for captions, notes, legends, and labels, including secondary text. Use a white background (#FFFFFF).
- One table per slide; highlight the single value under discussion in red
  rather than shading a column.
- State the fact, not the reasoning behind it.

Never ship a 7 pt journal figure into a talk. Rebuild it at slide sizes.

## Colour

The shared pastel system from `style.py`:

```
INK    #000000   text, bonds, axes
MID    #000000   secondary text (use size and weight for hierarchy)
GRID   #E4E4E4   gridlines
RED    #EB6969   the one element the panel is about, and H-bonds
OTHER  #B3B8C0   everything not being discussed
```

Categorical series: `#89AA7B` (green), `#7789B7` (blue), `#9DACCB` (pale blue),
with `#5E7A52` / `#5A6480` as their dark variants and `#CBD7C3` / `#C6CCDC`
as pale fills. Panel tints: `#E4ECDE`, `#E3E7F0`, `#F0EEEF`.

Rules:

- **One red per panel, maximum.** Red marks the thing being discussed. If
  everything is coloured, nothing is emphasized.
- Colourblind-safe: never encode meaning in a red/green *pair*.
- Colour must be redundant with position, shape or label — a figure has to
  survive being printed in greyscale.
- Diverging palettes (RdYlBu and friends) centre on the null value, and the
  null must be stated in the caption.
- Sequential data never gets a rainbow. Use a perceptually uniform ramp.
- Ready-made maps in `advanced.py`: `DIVERGE` (navy–blue–white–orange–brown, white at the null,
  no red/green), `SEQ` (white → navy) and `SEQ_G` (white → dark green). Signed changes use
  `POS #D8894E` / `NEG #4F86B0`, so `RED` stays free for the one highlighted element.

Set the hierarchy when each artist is created. A final loop over all text or lines can erase the hierarchy in the exported file. In the PUR temperature paper, an 8 pt text reset and a 1 pt line-width floor flattened every panel. Check artist sizes, palette meanings and panel spacing in the final PDF at publication width. The [PUR temperature entry](../projects/registry.md#pur-temperature-manuscript--processing-setpoints-2026-12-04) gives the approved line and fill colours.

## Current Nature-family figures (read 2026-12-05)

The user asked figures to follow current top-journal practice ("学习最新的一些顶刊的优秀作图风格"). From the
published artwork of Nature Computational Science 2026 papers (s43588-026-01076-9, -01066-x, -01065-y) and the
Nature research figure guide (5–7 pt text, 89/183 mm, keys inside the figure, no red/green pairs):

- open frames (left + bottom), no background grid, short ticks; reference lines thin, dashed, grey or the accent;
- colour by family: variants of one method step along one hue from light to dark; one contrasting accent for the
  other family or the key result; baselines grey, told apart by line style and marker;
- filled markers with a dark hairline edge; uncertainty as a light band of the line's own hue;
- quiet type: bold lowercase letters about 8 pt, panel subtitles are a dataset or condition name centred above the
  frame, never a sentence; statistics as one small corner line (`r = −0.904`);
- short frameless keys in an empty corner, related entries grouped by a bracket, or direct end labels;
- flat two-tone schematics with grey stage names across the top; dense pages with narrow gutters.

The user's own Figure-Best edits on the QoI paper agree: every main figure was set to `frame: open`, grids to
`none`. So open frames now apply to QoI (see `projects/registry.md`); the 2026-10-26 full-box rule still holds where a
project's figures already use boxes. Either way, one frame style per paper. Worked example:
`D:\Research\QoI-figures-20261205\figures\STYLE_UNIFIED_20261205.md` and `figures\nc\si\figS11\make_figS11.py`.

## Icon-led pathway alternative (2026-12-27)

User supplied a published chemistry/mathematics pathway reference and requested this style be preserved. For explanatory icon-led workflow or mechanism figures only, the [layered pathway module](icon-pathway-workflow.md) defines purpose-specific coloured bands, consistent dark-outline flat icons, route states and an editable specimen. It does not override the default chart palette or other projects' approved style.

## Per-project divergence

Projects are allowed their own palette and page rhythm. What does **not**
diverge: the `Page` millimetre layout, the tick and font contract, the
export contract, and the one-red rule.

Record any project's deviation in `projects/registry.md` so the next figure in
that project matches the last one.

## Structures

`assets/chem.py` holds the skeletal-formula primitives: `bond` (order 1/2/3),
`atom`, `zig`, `chain`, `benzene` (returns vertices, para pair first),
`carbonyl`, `hbond`, `block`.

- Standard bond length `L = 2.6` mm, bond width 0.9 pt, on a `Page.canvas`, so
  bonds are identical across panels and figures.
- Carbon is implicit; only heteroatoms get labels.
- `hbond` is dotted and red — it is usually the interaction the paper is about.
- `block()` is for a component whose exact backbone is not public. Use it
  without apology; a guessed structure in an otherwise measured figure is worse
  than an honest box.

## Legends

Framed legends are allowed. `layout.legend(...)` gives the house form: 0.5 pt
`#D6D6D6` frame, white fill, `borderpad` 0.42, `labelspacing` 0.32, ink text,
5.4 pt, `zorder` 6 so it sits above the data it is keyed to.

- A legend belongs in a corner the data cannot reach, not floated over it.
- More than five series: legend. Three or four well separated: direct labels.
- Give a legend a title when the encoding needs a word ("dashed = 1 d retest").
- Never ship one without running `layout.audit` and `lint.lint` (both run inside `Page.save`).

## Export

600 dpi, white facecolor, `svg` + `pdf` + `png` written together by
`Page.save()`. Never hand-edit the exported SVG as a way of fixing layout —
change the script and re-export, or the fix is lost on the next build.

## The user's figure feedback (distilled 2026-10-26)

Every item is something the user asked for or rejected on a real figure. Apply them to every new figure.

- **No large empty areas inside a figure** (2026-09-23; "这个a和e留白太多", 10-22; Fig. 2b "形状，留白太多",
  10-23). Fill a panel with its data, shrink it, or change its shape; do not leave a quarter of a panel blank.
- **Panels and text stay separable.** Every panel must be adjustable on its own (2026-09-02). Save a schematic also
  as an editable PPTX for the user's final placement (10-20), and when asked, assemble the whole set as a PPTX with
  each panel as a separate draggable picture (Catalyst-Essay `tools/make_figures_pptx.py`,
  `tools/svg_panel_to_pptx.py`, 10-23).
- **Points outside the axis range**: draw them outside the frame with an arrow and give their values in the caption
  ("Ag and Au lie above the axis range; their log₁₀ bed volumes are 43 and 45", 2026-10-23).
- **From the user's PPT mark-up of 2026-10-23** (Catalyst-Essay Figs. 1–3):
  - rank-against-rank panels get two rank axes, with the labels moved outside;
  - table panels: centred group headers and a rule under the table;
  - a rendered structure sits above the zoom lines that point to it;
  - forest and dot charts: thicker points and lines, and a vertical rule beside the legend;
  - annotations move out of the data area;
  - a flowchart the user draws replaces the generated one; the metro-line default applies only to flowcharts
    Claude designs.
- **Magnify the key window and stack comparable spectra** (2026-10-26, from two published panels the user sent):
  `zoom_inset` + `shift_arrow` for a small decisive difference, `stacked` (sloped backgrounds, per-trace names and
  values, optional oblique offset) for series. Learn the layout, not the colours. See `advanced-charts.md`.
- **Text never has a background** (2026-10-26: "数字要确保都是无背景的"). No white or tinted `bbox` behind a
  label or number, and no white stroke halo (`patheffects.withStroke`): in a reader with a tinted page (eye-care
  mode) the box shows, and it cuts frame lines and data. Put the label where it is free, move it into the legend or
  the key beside the panel, widen the axis so an end label sits inside the frame, or pick a text colour that reads
  on the local fill (`advanced.contrast_ink`). `tweak.apply` strips white halos and edgeless white boxes by default;
  boxes with an edge (a schematic tag) stay.
- **Frames and outlines are one style** (2026-10-26: "外框的风格都要一致"): every chart is a full box at 0.6 pt in
  INK (`boxed`), no panel open or thicker than its neighbours; within a figure every marker has the same outline
  width (0.6 pt); a highlight ring sits a constant gap outside the marker it rings (`ring = (sqrt(s) + 4.5)²`), not a
  fixed area. A label must never mask part of a frame line.
- **Legends are bold by default** (2026-10-26). `tweak.apply` sets legend text bold before the figure is keyed, so
  the editor shows bold as the base; a hand-built key next to a panel is written bold too. If a bold legend reaches
  data, move it out (above the panel, two columns) rather than unbolding it.
- **No global post-pass over the finished figure** (PUR temperature paper, 2026-12-04: "图好丑，即使用了你的skill").
  A `print_style()` that forced every text to 8 pt and every line to ≥ 1 pt erased the type hierarchy and made the
  whole set look heavy. Sizes and widths come only from `RC` and the table above; nothing rescales them afterwards.
- **One colour = one entity for the whole paper** (same review). Colour encodes the material or class that recurs
  across figures (there: polyol), fixed in one palette block. Methods and policies are told apart by line style,
  marker and grey level. The same hue meaning five things in five figures was the second cause of that "ugly" set.
  Use the house palette, not a project's own dark saturated set. Worked before/after:
  `D:/Research/Codex-Guidance/guidance/2026-12-04_PUR_figure-teaching/`.
- **Review findings, PUR paper round 2–3** (2026-12-04; full list and lint mapping in
  [the review checklist](review-checklist.md)):
  - measured data is the thin MID-grey line labelled "measured", and models are dark and dashed;
    raw spikes stay;
  - every encoding has a symbol key; if the curves converge at one end, put a line-sample key in an
    empty corner;
  - offset coincident markers by 0.3 of a categorical step instead of nesting symbols;
  - every printed number is rounded once from the frozen value;
  - panel titles sit about 3 mm above their frames throughout the paper;
  - auxiliary bar panels are boxed too.
- **No undefined symbol on a figure** ("laboratory X" → "laboratory conversion", 2026-10-24).
- **Variety and beauty**: not only bar and line charts. Show a series of the same property as a column of panels for
  direct comparison, and use structure renders where they help (2026-09-04, 09-21, 09-23).
- **No "AI-feel" text cards**: no icon with a three-line description block, no pastel conclusion callout, no subtitle
  that restates the chart. Conclusions go into the caption or the text (2026-09-30).
- **No 3D icons and no 3D charts**; the flat style is the final choice (2026-09-30, later the same day than "有时候我会
  喜欢一些3D的图表"). The 3D look of OVITO structure renders is a different matter and stays.
- **Schematic assets** (2026-10-20):
  - source in this order: a real image with its background removed → that image clarified or completed by GPT →
    only then a tightly constrained generated image;
  - review every generated asset before it goes into a figure;
  - no clip-art shields, magnifiers or objects "shown for the sake of showing";
  - use your own aesthetic judgement;
  - do not merge a figure PR before the user has approved the look ("目前非常的丑，这个先不合并了").
- **The user's figure edits are theirs**: never overwrite or revert a `*.tweaks.json`; commit it only when asked, in
  its own commit (2026-10-23/24).
- Group-meeting figures for the NUS Rh-CeO₂ work follow stricter rules (core data only); see the
  `NUS-research-meeting` skill.
