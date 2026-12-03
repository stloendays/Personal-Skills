# Scientific workflow figures

Use this module for paper workflows, mechanism schematics and workflow panels in
slides. Start with the object and its transformation. Give the most informative
operation the largest or clearest visual treatment.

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

Every connector in a workflow figure comes from `assets/flowlines.py`, so all lines share one look. The specimen
`assets/flowlines_specimen.png` shows each kind. Sizes are at final print width (183 mm double column; scale
everything by the same factor for a slide).

| Kind | Function | Use | Line | Head |
|---|---|---|---|---|
| Main arrow | `main_arrow` | module → module | black `#000000`, filled shaft 2.0 pt, straight or right-angle elbows (round join) | filled triangle 3.0 × 2.8 mm |
| Curved main arrow | `curve_arrow` | module → module where a straight route would cross artwork | tapered black body 0.3 → 1.1 mm (narrow tail, broad head: user 2026-12-02 "弯曲的时候要选择头大尾小的那种") | filled triangle 3.4 × 3.2 mm |
| Step arrow | `step_arrow` | step inside one module | black 1.0 pt | filled triangle 1.8 × 1.6 mm |
| Branch | `branch` | alternative outcome leaving a decision | curved 1.2 pt in the outcome's colour (one red per figure) | none; ends in a 1.4 mm node with its label |
| Leader | `leader` | callout, zoom inset, label to object | black 0.5 pt | none; 0.5 mm dot on the object end |

| Frame | `frame(kind=…)` | Line | Use |
|---|---|---|---|
| Core | `"core"` | solid black 1.0 pt | the one module that carries the paper's main operation |
| Supporting | `"support"` | dashed black 0.75 pt, dash 4 / gap 2.5 | every other module |
| Group | `"tint"` | no edge, fill `#EEF1F5` | a stage band that groups modules or stations |

- All frames have a 2.5 mm corner radius. A frame title sits centred on the top edge, bold 8 pt, on a white knock-out
  (as in the user's DJ-perovskite sample and PUR Fig. 1).
- **One figure uses one arrow family.** Main arrows are either all straight/elbow or all curved, never mixed. Hollow
  outlined block arrows (⇨), grey arrows, open-V heads and coloured frames are not used at all. PUR Fig. 1 v4 mixed
  four kinds (grey elbow arrows, hollow block arrows, thin black arrows, a grey up-arrow) and blue, black, orange and
  green frames. That mix is what the fixed system replaces.
- Arrow tips stop 1.5 mm short of their target. Keep 2 mm between any line and text.
- Text: Arial (or the paper's house font) everywhere; module title 8 pt bold, labels 7 pt, counts and small numbers
  6 pt; variables in `\mathit{}`; all text black except a branch label, which takes its branch colour.
- Colour is for data, elements and series only. Lines, frames and text stay black (user, 2026-12-02: "箭头是黑色的，
  边框出现也是黑色的，不要乱搭配颜色").

## Choosing the layout

| Figure | Layout | Reference |
|---|---|---|
| A paper's main workflow figure (Fig. 1), several stages | Modules arranged along the reading order, each with its own visual job (render, real chart, icon), joined by main arrows; one core frame, the rest supporting | the user's samples (MOF → CO₂RR, DJ perovskite screening loop); PUR Fig. 1 v4 for content density |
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
