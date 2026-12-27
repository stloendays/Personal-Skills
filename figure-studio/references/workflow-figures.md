# Scientific workflow figures

Use this module for paper workflows, mechanism schematics and workflow panels in
slides. Start with the object and its transformation. Give the most informative
operation the largest or clearest visual treatment.

## Alternate archetype — icon-led layered pathways (2026-12-27)

When Junbo requests icon-rich chemical/process/mechanism or comparative pathway diagrams, consult [icon-led layered pathway figures](icon-pathway-workflow.md). This explicitly approved alternative uses semantic coloured stage boundaries/route arrows, dashed subgroups and original flat pictograms. The black-connector and grey-module rules below remain default for the NCE-style workflow; do not mix the two families within one panel.

## Typography, lines and colour

- Use one font family for headings, annotations, legend text, axis labels and
  tick labels. Follow the manuscript's house font, with Arial as the default.
  Set symbols in compatible mathematical type. Use weight and size for hierarchy.
- Use black (#000000) for text, arrows, connectors and drawn borders by default.
  Give a border to a view that needs one, such as a cropped inset or chart.
  Give main arrows a substantial filled shaft and a clear head. Make them
  heavier than chart axes and leaders at final print width. Draw a curved
  arrow as a smooth tapered shape with a narrow tail and a broad head. Keep
  the tips clear of the objects, axes and words they point to.
- Start with a white or neutral grey ground. Reserve colour for established
  scientific meanings such as element identities, data series or field values.
  Carry the same palette and colour mapping across comparable panels.

## Line and arrow system (fixed; user, 2026-12-03: "线的风格起码要一致，你来规定一些具体的风格")

**The model is the user's own work:** NCE manuscript Fig. 1a, Fig. 2a and Fig. 3a, drawn by the user in PowerPoint
(user, 2026-12-03: "NCE那篇最后的几个我改过的流程图也是我喜欢的风格"; Fig. 2a: "还有一张里面也可以"). Rendered
copies: [user_NCE_Fig1a.png](user_NCE_Fig1a.png), [user_NCE_Fig2a.png](user_NCE_Fig2a.png),
[user_NCE_Fig3a.png](user_NCE_Fig3a.png). Editable sources in `D:\论文-AI4S\wt-sup20\figures\composite\`:
`fig1\Fig1a.pptx`, `fig_field\Fig2a.pptx`, `fig4\Fig3a.pptx` (branch `manuscript/nce-compact-2026-10-21` of
`stloendays/Catalyst-Essay`). Open the matching pptx and reuse its shapes before drawing new ones. What makes them work:

- **Two container modes, never mixed in one figure.**
  - *Frameless* (Fig. 1a, 3a): the objects carry the steps (a render, a flat line-art vessel, compressor or column, a
    real-shaped mini chart). A bold name sits under each object with a short dark-grey descriptor below it.
  - *Soft modules* (Fig. 2a): each module sits in a rounded rectangle with a soft grey 1.0 pt edge `#A6A6A6`,
    radius 3 mm, white fill, its title bold at the top left. Stage names are white pills with a light grey edge
    (`chip`); a category is a small filled tag with white text (`tag`, "language model" blue, "code" green); a run of
    steps closes with a pale rounded summary band in bold (`band_label`). Scale changes show a black zoom square with
    two leaders and a pale cone (`zoom_cone`) and a "~1 nm" scale bar (`scale_bar`).
    Specimen: `assets/flowlines_specimen_modules.png`.
- **Grouping by brackets and separators**, not boxes: a thin bracket over each stage group with a bold title and a
  descriptor, and light dashed vertical rules between groups.
- **Flat line art**: black 1.4 pt outlines, white fill, one muted fill per meaning (pale blue liquid, orange catalyst
  particles). Optional thin coloured bands mark which route covers which stages (NCE Fig. 1a ammonia / methanol /
  Au-TiO₂ bars: pale fill, darker edge of the same hue).
- **Black, orthogonal connectors**: thick short arrows between stages, thin right-angle process streams with small
  filled heads and junction dots, a dashed loop for feedback. **One** stream in red carries the point (Fig. 3a
  "Purge").

Every connector comes from `assets/flowlines.py`; `assets/flowlines_specimen.png` shows them in this style. Sizes are
at final print width (183 mm double column); scale everything by one factor for a slide.

| Kind | Function | Use | Line | Head |
|---|---|---|---|---|
| Main arrow | `main_arrow` | stage → stage | black filled shaft 2.0 pt, straight or right-angle elbows | filled triangle 3.0 × 2.8 mm |
| Stream | `stream` | process stream, step inside a stage | black 1.0 pt, orthogonal routing | filled triangle 1.8 × 1.6 mm |
| Junction | `junction` | streams merge or split | — | filled dot Ø 1.8 mm |
| Feedback | `feedback` | backward design, recycle of the method, iteration | black dashed 1.2 pt (4/2.5), orthogonal | filled triangle 2.4 × 2.2 mm |
| Highlight | `stream(color=…)` | the one path the figure is about | 1.0 pt in the accent colour, label bold in the same colour | as stream |
| Curved main arrow | `curve_arrow` | only when a straight route would cross artwork | tapered body 0.3 → 1.1 mm (user 2026-12-02 "弯曲的时候要选择头大尾小的那种") | filled triangle 3.4 × 3.2 mm |
| Branch | `branch` | a failing verdict leaving a decision (metro track) | curved 1.2 pt in the outcome colour | 1.4 mm end node |
| Leader | `leader` | callout or zoom inset | black 0.5 pt | 0.5 mm dot on the object end |
| Bracket | `bracket` | stage-group header | black 0.8 pt | — |
| Separator | `separator` | between stage groups | `#BDBDBD` dashed 0.6 pt | — |

- **One figure uses one arrow family.** Straight and elbow arrows are the default. Curved main arrows replace them only
  where routing forces it, never mixed for variety. Hollow outlined block arrows (⇨), grey arrows and open-V heads are
  not used. PUR Fig. 1 v4 mixed four arrow kinds and four frame colours; the fixed system replaces that mix.
- **Containers come from `module()` (soft grey) or nothing.** `frame()` (dashed or solid black, title on the edge,
  as in the DJ-perovskite sample) is the fallback for a figure that must match an outside template. Never coloured
  frames, never two container styles in one figure.
- Borders of drawn objects, insets and charts are black (zoom squares 0.6 pt, line art 1.4 pt, chart axes 0.8 pt).
- Arrow tips stop 1.5 mm short of their target. Keep 2 mm between any line and text.
- Text: Arial (or the paper's house font) everywhere. Step and group names 8 pt bold black. Descriptors 7 pt
  `#595959`, never lighter. Small counts 6 pt. Variables in `\mathit{}`.
- Colour is for data, elements, route bands and the one highlighted path. Lines and text stay black (user,
  2026-12-02: "箭头是黑色的，边框出现也是黑色的，不要乱搭配颜色").

## Choosing the layout

| Figure | Layout | Reference |
|---|---|---|
| A paper's main workflow figure (Fig. 1), stages from atom to plant or from data to decision | Objects in reading order, bracket groups, main arrows between stages, feedback loop underneath | the user's NCE Fig. 1a (first choice); the user's samples (MOF → CO₂RR, DJ perovskite loop) for mixing renders and charts |
| An overview that pairs a method pipeline with a multiscale object (data → model → scales → cost) | Soft modules: pipeline module on top, multiscale row below with chips, zoom cones, scale bars and summary bands | the user's NCE Fig. 2a |
| A process or reactor loop | Line-art equipment with orthogonal streams, junction dots and one highlighted stream | the user's NCE Fig. 3a |
| A procedure or decision path inside one panel | Metro-map track (`assets/track.py`): one line, parameters as stations, failing verdicts as branches | QoI Fig. 1b |
| One stage with a few parameters | Parameter strip (`assets/strip.py`) | |

A bare track alone is too thin for a paper's main figure: the user rejected `operator_track.png` (2026-12-02,
"这重流程图作为论文的主图太丑"). Pair a track with renders or real data panels, as QoI Fig. 1a does above 1b.

## Give each module its own visual job

- Choose a 3D render or a real photograph if it helps identify the input,
  explains its geometry, or makes a transformation visible. Use the project's
  verified structure and field to render an atomistic scientific claim.
- Mix forms when they explain different things. A crystal can establish the
  object, a section can show a field, and an inset plot can show the decision
  or result. Give a local enlargement a source mark and a leader.
- Reuse a relevant later figure when its data explain a step. Take a clean
  crop from the source artwork or replot the needed series from the original
  data. Keep the units, scale, cohort, thresholds and series identities.
  Credit or cross-reference the parent figure where useful.
- Label each important handoff once. Anchor alternative outcomes to the
  actual decision with their conditions. Keep in-figure labels short and put
  definitions, experimental parameters and longer explanations in the caption.

## Compose the reading order

- Look at the current manuscript and any author or Claude draft supplied for
  the project. Compare relevant published figures at page size. Borrow ideas
  about hierarchy, spacing and how the panels fit the page.
- Sketch the primary route using only the actual input, operation and output.
  Add secondary charts and zooms beside the step that they explain. Contrast
  the main path with smaller branches and lighter inset leaders. Compare the
  complete layout with the silhouette of the main path before polishing.
- Center a heading above the visible extent of its image or group of images.
  Use the objects, charts and fields to set the module widths, heights and
  alignments. Give the main scientific operation more space. Vary the
  composition as the contents change.
- Route arrows through clear gutters. Leave space around arrowheads, chart
  ticks, inset borders and labels. Check the entire route including branches
  and control points. Apply intentional overlays only where they show a
  scientific relationship.

[BioRender graphical abstract guide](https://www.biorender.com/blog/top-4-tips-for-designing-a-graphical-abstract)
· [Scientific Visualization with Python and Matplotlib](https://github.com/rougier/scientific-visualization-book)

## Collect and prepare visual assets

- Search project assets first. For online material, prefer the original
  author or institutional source and search collections such as Wikimedia
  Commons or Openverse when useful. Open the file's original page and check
  that its licence covers the intended adaptation and delivery. Record the
  creator, source URL, licence and edits. Carry the attribution into the
  figure or caption where required.
- For a small scientific object, [Bioicons](https://github.com/duerrsimon/bioicons)
  has editable SVG icons with per-icon credit and licensing. Check the icon's
  scientific fit and licence when using one.
- Crop, isolate, or remove the background of suitable assets to match the
  composition. Keep the original alongside the edited asset. Preserve
  experimental details, scale and meaning. Add text, arrows and figure
  boundaries as editable objects after placing the asset.
- A generative image model can make isolated small schematic props such as a
  storage object or sample holder. Ask for the viewing angle, neutral
  lighting, transparent background and no text. Keep the model, prompt and
  intended use with the asset. Treat such props as illustrations and follow
  the target journal's current policy and disclosure rules for publication.
  Derive data-bearing visuals, specimen images and scientific structures
  from their attributable source material.

[Wikimedia reuse guidance](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia) · [Springer Nature visual-content policy](https://www.springernature.com/gp/policies/editorial-policies/ai-manuscript-preparation)

## Final composition and Figure-Best check

- Inspect the standalone artwork and the assembled paper or slide at intended
  size. Check optical centering, typography, arrow weight, the tapered shapes
  and overlap between graphics and text. Check that arrows point to the
  correct objects and inset scales and legend symbols match their parent views.
- Before delivery, open the final figure in Figure-Best and confirm its layers
  load. Import every prepared image or linked chart into the workflow studio.
  Check the images on the canvas, including transparency, crops and aspect
  ratios. Use the source figure's editable link for charts when available.
- Save, reopen and export a real Figure-Best document. Make a reversible edit
  in a test copy to check the expected layer or image is editable. Inspect the
  exported layout at final size and verify all embedded images are present.
  Keep the native document, publication exports, source data and asset
  provenance together. Report the parts that were checked.
