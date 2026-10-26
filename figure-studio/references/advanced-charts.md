# Advanced charts

`assets/advanced.py` holds house-style versions of the stronger chart types in the hiplot.cn
catalogue (https://hiplot.cn/basic, /advance; ~170 basic and ~130 advanced modules, mostly R/Shiny
for biomedicine). The ideas were taken over and rebuilt for this machine's matplotlib stack. The
catalogue's styling, seaborn and R were not. `assets/advanced_gallery.py` builds every function on
synthetic data (`AdvancedGallery_A/B/C/D.{svg,pdf,png}`; D holds the spectra helpers; `advanced_gallery.py d` builds one page). Run it after changing `advanced.py` and look
at all three PNGs.

Copy `advanced.py` into the project next to `style.py` and `layout.py`. It imports the palette
from `style`, so a project palette flows through.

## Pick by claim

| The claim | Function | hiplot origin | Typical use here |
|---|---|---|---|
| Two–five distributions differ, with n ≥ ~15 each | `raincloud` + `stats_line` | Raincloud Shiny, Half Violin | Bader-charge error per codec; score distributions per retriever |
| A few groups differ and the test matters (n ≈ 8–30) | `violin_box_points` + `bracket` | ggbetweenstats | replicate rates per formulation; per-seed metrics |
| One distribution shifts across many ordered conditions (> 4) | `ridgeline` | Ridge, Stack Violin | error vs. compression ratio; energy spread vs. coverage |
| Two classes separate on one score | `mirror` (+ `threshold`) | Mirror Density & Histogram | relevant vs. irrelevant similarity; converged vs. failed jobs |
| An effect holds across datasets or subgroups | `forest` (pooled diamond optional) | Forestplot, Meta-analysis, ezcox | ΔnDCG@10 per BEIR set with bootstrap CI; Δ per material class |
| Per-item before → after | `dumbbell` | Dumbbell, Group Dumbbell | MAE per adsorbate before/after fine-tuning; per-site Δ |
| A total decomposes into additive parts | `waterfall` | Waterfalls | energy decomposition (strain/ligand/ensemble); cost build-up |
| Pairwise association among 5–15 descriptors | `corr_triangle` | Corrplot, Correlation Heatmap | descriptor collinearity before a regression |
| Two quantities over a method × dataset grid | `bubble_matrix` + `size_key` | Matrix Bubble, GO Bubble | |Δ| and sign of Δ per method × dataset |
| Every value of a parameter scan must be readable | `annot_heatmap` | Custom Heatmap | ENCUT × k-mesh convergence; hyper-parameter grids |
| Samples × features form groups | `cluster_heatmap` | Complex Heatmap, Heatmap | candidate × descriptor matrix with class bar |
| Overlap among 4+ sets | `upset` | UpSet Plot, Shiny UpSetR | which retrievers find which documents; which filters each candidate passes |
| Model predictions agree with a reference (many points) | `parity` | Point-density, Extended Scatter | ML vs. DFT energies/forces, 10⁴–10⁶ points |
| Several models vs. one reference: s.d., r, RMSE together | `taylor` | Taylor Diagram | surrogate models vs. DFT; codecs vs. the original field |
| Stated uncertainty matches observed error | `calibration` | Calibration Curve | conformal / ensemble coverage |
| Trade-off between two objectives | `pareto` / `nondominated` | Pareto Chart (re-purposed) | cost vs. error; compression ratio vs. QoI error |
| Candidates over 4–8 objectives | `parallel` | Parallel Coordinate | inverse-design shortlist, one candidate in red |
| A property over a three-component composition | `Ternary` (`contourf`, `scatter`) | Ternary Diagram | alloy / mixed-oxide composition maps |
| Activity over two descriptors | `map2d` | Contour (XY) | 2D volcano over ΔE_C, ΔE_O |
| Energetics along a reaction path | `energy_profile` (`ts`, `pds`) | (catalysis convention) | free-energy diagram with the potential-determining step |
| The decisive difference sits in a small window of a curve (edge shift, white-line height, a shoulder) | `zoom_inset` + `shift_arrow` | (XANES/XPS convention; user example 2026-10-26) | XANES white line under gas A ↔ A+B; a d-band shoulder; a loss-curve tail |
| Several spectra or patterns are compared across loading, temperature or treatment | `stacked` (`baselines`, `components`, `raw`, `notes`) | (XPS/XRD convention; user example 2026-10-26) | Ce 3d stacks with Ce³⁺ ratio per sample; XRD across calcination temperature |
| Many similar traces whose features would overlap in a plain stack | `stacked(..., dx=...)` oblique stack | (waterfall convention, 2D) | XRD or Raman series; spectra along a reaction coordinate |

Helpers: `compare` (Welch / Mann–Whitney / paired t with Hedges' g and a bootstrap 95 % CI),
`p_text`, `swarm` (deterministic beeswarm), `cbar` (house colour bar in an axes you place),
`demo_stamp`. Colour maps: `DIVERGE` (blue–white–orange, white at the null, colourblind-safe),
`SEQ` / `SEQ_G` (single-hue light → dark), and `POS` / `NEG` for signed changes.

## Rules that come with them

- **Statistics are part of the panel, not decoration.** `stats_line` prints test, statistic, df,
  p, effect size with its CI, and n. It goes over two lines because one line ran into the next
  panel. The caption still names the test and says what n counts.
- **Every point stays visible.** Raincloud and violin panels put all observations on a
  deterministic swarm. Parity panels keep every point, drawn `rasterized=True`: the whole of
  gallery page A, 20 000 parity points included, is a 0.5 MB SVG with 145 live text elements.
- **The legend goes outside when the data fills the corners.** A sorted dumbbell has no free
  corner, so its legend sits above the axes by default. Its first build put the legend on the
  bottom row, and the audit could not see it (legend over marks is its blind spot).
- **Taylor diagrams need margin.** The correlation labels sit outside the arc: leave about 6 mm to
  the right of and above the rect, and nothing else there. A neighbouring colour-bar label once
  landed on the RMSE arcs, and the audit passed because it checks text against text only.
- **Heatmap labels need a clear lane.** Put the colour bar horizontally under the heatmap, never in
  the row-label column.
- **Free-energy diagrams:** the thin dashed connectors are the field's convention for consecutive
  elementary steps and do not imply intermediate states. A TS hump appears only where a barrier
  was computed (`ts={i: E_TS}`); never draw a generic hump.
- **Ternary:** state which component each edge's ticks belong to in the caption (a on the left, b
  on the bottom, c on the right here) and whether the fractions are atomic or molar.
- **UpSet, not Venn, beyond three sets.** A four-set Venn cannot show every intersection with
  area; `upset` shows exclusive intersections, sorted.
- **Density colouring: KDE up to ~30 000 points, histogram above.** `density_scatter` picks this
  itself. At 6 000 points (QSQ Fig. 2a, b) the histogram mode looked blocky.
- **Clip clouds at physical limits.** Raincloud KDE tails run past impossible values, such as
  1 − R² > 1 on QSQ Fig. 2c. Pass `bounds`.
- **Near-ceiling metrics go on a deviation axis.** R² values piled at 0.99–1.00 collapse into one
  column. Plot 1 − R² on a log axis, which carries the same information.
- **Style tokens differ between project copies** (QSQ `BLUE`, AI4S `RU`). `advanced.py` takes
  whichever exists, so it drops into any project's `style.py` unchanged.
- **One red per panel still holds.** Every function's `highlight` takes one index, and the colour
  maps avoid red.

## hiplot types deliberately not adopted

Radar, pie, donut, 3D pie, 3D bar, moon chart, word cloud, circular barplot, rose chart, fan plot,
waffle, treemap for comparisons, streamgraph, bump chart, slopegraph, and dual-y-axis. Each
either encodes a quantity as angle or area where position would do, or draws a line between
categorical states. See "Refuse to draw these" in `composition.md`. Sankey is legitimate for
flows, but there is no good static matplotlib renderer here; if one is needed, build it by hand
with `PathPatch` ribbons.

## Magnifying a key region and stacking spectra (user, 2026-10-26)

The user sent a XANES panel with a magnified white line and an XPS panel with offset Ce 3d stacks as the style to
learn: "必要关键的部分要会放大。有些图表的对比可以倾斜一下（颜色不需要模仿）". The colours stay the house palette.

- **Magnify where the claim lives.** When the difference that matters is small against the full range (an edge shift
  of 0.5 eV over 70 eV, a 5% white-line change), keep the full curve and add `zoom_inset`: a dashed box on the
  region, two dashed leaders to the near edge of the inset, the same curves drawn thicker. Copy only the curves the
  comparison is about (`include=`), so a reference that merely crosses the window stays out.
- **The inset stays editable.** It is an ordinary page axes (`pg.ax`), so the figure editor lists it as its own
  chart ("图表 a 27×27 mm") that can be dragged and resized, and its copied curves and labels as separate layers.
  Its two leaders are drawn when the figure is drawn, from wherever the inset is then, so after a drag in the editor
  (`<stem>.tweaks.json` → `"ax@.../axes": {"dx_mm", "dy_mm"}`) "保存并重新出图" joins the box to the side that now
  faces it (verified in the editor on 2026-10-26). Only the stretch of each curve inside the window is copied: an
  SVG bounding box ignores clipping, and full-length copies made the inset's selection box cover half the figure.
- **Place the inset in the panel's empty corner** and check that it hides no data: in Catalyst-Essay Fig. 3f the
  first try sat on two cost lines and its tick labels ran into the main axis; an inset without tick labels, with
  the window's key values written on it, read better. State the window in the caption ("Inset, 0.5–3% purge").
- **Direction of change** goes in the inset as wide translucent arrows (`shift_arrow`), one colour per change, a
  pair of opposite arrows for a reversible switch, and a short bold label in the free band above the curves. Leave
  that band by setting the inset's y range about 60% above the top curve.
- **Offset stacks for series comparison.** `stacked` puts each trace on its own level, draws its sloped background
  (the tilt that makes an XPS stack read at a glance), fills fitted components, keeps the measured points as small
  hollow markers under the fit, writes the sample name under the left end of each trace and one value per trace
  ("ratio = 0.09") under the right end. Choose the offset so that the gap under every trace holds its name and
  value; the y axis carries no ticks. Binding-energy axes run high → low (`invert_x=True`).
- **Oblique stack** (`dx`): each upper trace also moves right, so peaks of neighbouring traces separate; labels go
  after the trace ends (`label_at="end"`), the front trace keeps the true x scale, and the ticks stop where the data
  stop.
