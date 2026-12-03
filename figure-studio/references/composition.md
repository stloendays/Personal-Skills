# Composition

## Objects and measurements in a figure set

Junbo asks for visual variety that explains the research (3 December 2026). Identify what readers need to recognize: a molecule, specimen, interface, instrument, sampled region or signal. Put the sourced object alongside the observation it explains. Use individual cases, paired outcomes, distributions or sampling intervals when those forms best answer the question.

- For chemistry, distinguish an exact molecule from a repeat unit or a documented mixture. Check attachment points, heteroatoms, valence and formula subscripts. For an apparatus, draw the reported geometry and identify which source, sample and measurement conditions it represents.
- Use a sample photograph, calibrated micrograph or raw trace when it answers the scientific question. Record the actual specimen, acquisition conditions, scale and image rights. Identify original schematics, reproduced measurements and visual references.
- Plan the whole sequence and check the figures inside the final article. Follow the target journal's current guidance for the relevant submission stage. Compare typefaces, physical widths, captions, colour meanings and line weights across the manuscript and supplement. Preserve group distinctions in greyscale.

Figure 1 of *A molecularly impermeable polymer from two-dimensional polyaramids* puts chemical structure beside microscopy and relates a marked scan to its intensity profile. The connection between object, sampled region and readout is transferable. [Nature, Fig. 1](https://www.nature.com/articles/s41586-025-09674-9#Fig1)

Figure 1 of *Designing supramolecular pastes by controlling host–guest dynamics in reconfigurable networks* compares gel and paste through network drawings, sample photographs, micrographs and rheological measurements. Keeping the two materials in a consistent order makes the comparisons legible across scales. [Nature Communications, Fig. 1](https://www.nature.com/articles/s41467-025-63033-w#Fig1)

## Panel count comes from the argument, not from the grid

The default failure is to pick a 2×2 (or 4×4) grid and then hunt for data to
fill it. That is backwards and it is visible in the result: a panel that exists
because a cell was empty always looks like one.

Procedure:

1. Write the figure's claim in one sentence.
2. List the independent sub-claims that sentence needs. Usually 2–5.
3. One panel each.
4. *Then* choose a layout that fits those panels' natural aspect ratios.

If step 2 yields one sub-claim, ship a one-panel figure. Single-panel figures
are common in good journals and never look thin — a padded 2×2 does.

## Widths are fixed, heights are free

| Width | Use |
|---|---|
| 89 mm | single column; 1–2 small panels |
| 120 / 136 mm | intermediate, allowed by most Nature-family journals |
| 183 mm | double column; the default for a multi-panel main figure |

Height is whatever the content needs, up to ~247 mm (full page). **Do not pad a
figure to a square.** Observed real page sizes in this user's accepted house
style: 183×122, 183×164, 183×168, 183×170.

## Layouts that are not a 2×2

- **Hero + strip.** Full-width schematic on top (the mechanism, or the workflow as a metro-map track),
  a row of 3–4 narrow data panels underneath. The workhorse for a paper's
  Figure 1.
- **L-shape.** One tall panel on the left (a structure render, a heatmap), two
  or three stacked short panels on the right.
- **2 + 1.** Two equal panels on top, one full-width panel below — use when the
  bottom panel is the synthesis of the two above.
- **Strip.** A single row of 3–5 panels, for a series that differs in one
  variable. Share one axis and label it once.
- **Asymmetric columns.** 60/40 or 70/30 splits. Two panels rarely deserve
  equal width; give the width to the one carrying the argument.
- **2×2.** Legitimate when there genuinely are four coordinate sub-claims,
  often a 2×2 factorial. Use it because the argument is 2×2, not by default.

Gutters ~6–8 mm between panels, ~4 mm from the page edge to the panel letter.

## One grid per page (user, 2026-10-12)

"这个C按理说应当居中，目前有点丑，你学习一下优秀论文是如何排版的，形成自己的审美" — about a full-width bar panel
pushed right by long tick labels, with its frame stretched past 100 % to hold annotation text. What well-set
figures do, and what every page here must do:

- **Axes edges sit on one grid.** On a 183 mm page: left-column axes 14–84 mm, right-column axes 108–178 mm, a
  full-width panel 14–178 mm, panel letters at 2 mm and 96 mm, titles at the axes' left edge. A row of three uses
  three equal widths spanning 14–178 mm. Sibling panels get equal widths unless the argument says otherwise.
- **Labels must not push the axes off the grid.** For horizontal bars with long category names, put the name above
  its bar, inside the axes, left-aligned with a hairline inset — not as a y tick label.
- **The frame encloses the data range only.** Never extend xlim past 1.0 or past the last category to make room
  for text. Write values inside the bar segment (white on the dark fill, ink on the pale one), next to the bar
  end, or above the bar on the right.
- **Axis ranges follow the data.** A count axis ends ~30 % above the largest value, in integer ticks; a histogram's
  x range ends ~5 % past the populated bins. Do not keep a range sized for an earlier, larger dataset.
- **Annotations go where the data cannot be.** Above the diagonal of a bound-vs-cost plot, the empty corner of a
  descending series, or the legend. A label on a reference line that sits among the points belongs in the legend.
- Then run `layout.audit` and look at the PNG; the audit does not see text on data marks.
Panel letters lowercase bold 9 pt, top-left, outside the axes.

## Scientific workflow figures

Read [the workflow figure module](workflow-figures.md) for current workflow composition, source evidence, meaningful insets and editable handoff. The track and parameter-strip examples below remain available for compact diagrams.

### Track and parameter-strip layouts

The user rejects box-and-arrow flowcharts outright, and also rejects a mechanically applied
replacement: "不用这么死板，你想想办法，让这个流程图更好看一些" (2026-09-30). Treat a workflow schematic as a
designed object: one visual idea that carries the logic, with the parameters as mathematical symbols.

**Metro-map track** (`assets/track.py`, reference: QSQ Fig. 1b)

```
 Scientific target   Axis 1 . QSQ (soft green band)       Axis 2 . Compression (soft blue band)  Certified
  rho, Q[rho], tau    rho+delta_k  f_m=max|dQ_k|  f_m<tau   rho~   dQ=Q[rho~]-Q[rho]  |dQ|<tau
     o-------------------o-------------o-----------*---------o-------------o-----------*--------(v)
  reference density   5 perturb.  stability floor   \      decoded    same analysis     \   eligible,
                                           f_m>=tau  \                          |dQ|>=tau \  within tau
                                                      * non-evaluable (red)                * eligible, not certified
```

- One line carries the object through the procedure; the line colour may change per section.
- Stations = parameters: white ring node, italic serif symbol above, one short descriptor below.
- Decisions = small solid nodes with the *passing* condition above; each failing verdict leaves as
  a smooth Bezier curve that carries its *failing* condition and ends in a labelled terminal.
- Stage groups = soft rounded bands with no outline, title above in the band's dark colour.
- The success terminal is a larger filled node (a check mark is fine). One red per panel.
- Small white chevrons on the line give direction without arrows.

**Alternative for a single stage: parameter strip** (`assets/strip.py`): bold serif title, symbols
separated by thin rules, descriptors below, one thin arrow under the row.

Both: variables in `\mathit{}` (the house rc sets `mathtext.default = regular`); serif (Times / STIX)
for the schematic is fine next to Arial data panels; descriptors in dark ink, never light grey (a light
branch line takes darker text). No boxes, outlined fills, diamonds or yes/no arrows. Copy the asset
into the project next to `style.py`. Look at the render: a track that crowds its labels needs wider
station spacing, not smaller type.

## Choosing the chart type

| The claim | Use | Not |
|---|---|---|
| Distribution across many observations | violin / box + points, or a rain-cloud | bar with error bar |
| A few observations per group (n ≤ ~10) | show **every point**, plus mean ± s.d. | bar chart hiding n |
| Trend over a continuous variable | line + markers; band for CI | bar |
| Comparison of discrete categories | horizontal bar, sorted by value | pie, radar |
| Two continuous variables | scatter; add a fit only if a model is claimed | connected scatter |
| Composition summing to 100 % | stacked bar | pie, donut |
| Matrix of pairwise values | heatmap, diverging palette centred on the null | 3D surface |
| Flow / budget between states | Sankey or waterfall | grouped bar |
| Same quantity across many conditions | small multiples on shared axes | one crowded panel |
| An effect across datasets / subgroups, with CI | forest plot | grouped bar with error bars |
| Per-item change between two conditions | dumbbell | slopegraph, bump chart |
| Overlap among 4+ sets | UpSet | 4- or 5-set Venn |
| Many-point model vs. reference | density-coloured parity + residual inset | plain scatter that saturates |
| Several models vs. one reference (s.d., r, RMSE) | Taylor diagram | three separate bar charts |
| Property over a 3-component composition | ternary contour | three binary cuts |
| Candidates over 4–8 objectives | parallel coordinates, one in red | radar |
| Reaction energetics | free-energy step diagram | line plot through states |

Implementations of the last eight, plus raincloud, ridgeline, mirror density, corrplot, bubble
matrix, clustered heatmap, annotated scan grid, calibration and Pareto front, are in
`assets/advanced.py`. The claim-to-function map is `references/advanced-charts.md`.

## Refuse to draw these

Each of these shipped in a real draft of this user's work and had to be pulled:

- **Two numbers joined by a thick diagonal line.** A slope implies intermediate
  values that were never measured. Plot two points, or state the difference.
- **Categorical stages joined by a polyline.** Connecting discrete phases
  implies a continuum that does not exist. Use separate bars or a step plot.
- **Two incommensurable quantities on one axis** (e.g. a CV in % and a bare
  ratio). Writing "no common effect-size scale is implied" in the caption does
  not undo a drawing that implies exactly that. Use two panels.
- **A trend line through n = 3** without stating the model and its uncertainty.
- **3D bars, 3D pies, or any 3D used for a 2D quantity.** 3D is for geometry —
  atoms, surfaces, real space. Never for decoration.
- **Decorative chart types from chart galleries** (hiplot and similar): radar, pie, donut, rose,
  moon, waffle, circular barplot, word cloud, streamgraph. They encode by angle or area where
  position would do; the list with reasons is at the end of `advanced-charts.md`.
- **Dual y-axes** unless the two series share units. The crossing point is an
  artifact of the scaling and reviewers read it as meaning.

## Multi-panel assembly

Compose in matplotlib on one `Page`. That keeps one coordinate system, one font
set, and one export.

## Combining finished figures into a sheet

A sheet is a different job from a figure: it shows finished figures together so
they can be read as a set. `assets/make_sheet.py` does it by nesting each
figure's SVG, so the sheet stays vector and keeps live text.

- **Scale figures down individually.** A sheet does not owe anything submission
  size. A 183 mm panel at ~0.78 is comfortable; a figure that is already narrow
  needs less reduction. Set the scale per figure, not globally.
- Balance the columns by total height, not by figure count.
- Caption each figure on the sheet with what it is, and say once on the sheet
  that the scales differ there — otherwise a reader measures off it.
- The per-figure PDFs and SVGs stay the submission artifacts.

Stitching separate SVG exports is also the fallback for Origin output
(`compose_figure.py`). Both paths carry the same id-collision trap — see
`traps.md`.

## Caption discipline

The caption states what is plotted, n, what the error bars are, and the
statistical test. It does not argue the result — the panel does that.

A number that defines what a claim *means* — the denominator a rate is over, n,
which component produced an effect — belongs in the caption. That is the result
itself, not a concession.
