# Icon-led layered pathway figures (user reference, 2026-12-27)

**Style name:** 图标驱动的分层科研路径图 / icon-led layered scientific pathway.

This is an additional **optional archetype**, approved by Junbo after showing a published chemical-science/mathematics pathway illustration. Use for graphical abstracts, process-mechanism overviews, competing reaction routes, materials-selection maps and research workflows where recognizable scientific icons carry the narrative. It is not the default for quantitative panels, molecular formulas, process-control P&IDs, or a paper already using a different house style. The prior preference for NCE black-line frameless/soft-module figures remains valid. This is a narrow alternative to the old generic box-and-arrow prohibition: content-rich icon modules and semantic groups are welcome; generic boxes with paragraphs and arbitrary arrows remain out.

## Visual grammar drawn from the reference

1. **Layered scientific meaning.** Divide the page into 2–4 purposeful horizontal bands, e.g. physical system / model / evidence & decision. Put a short domain label on the left margin, vertical if it fits without rotation/cropping issues. A stage colour repeats in its boundary, header, route arrow and a short label; do not use colour as arbitrary decoration.
2. **Within a band, two complementary submodules.** Group via consistent rounded dot-dash or fine dashed outlines, with white margins around each group. Use at most one outlined title pill per module. Keep one frame grammar throughout; no card shadows, gradients, glossy 3D emojis, excessive UI text boxes, or crowded paragraph blocks.
3. **Icon-first, labels below.** Make the chemical material, vessel, instrument, catalyst, molecule, simulation lattice, equation, or output immediately identifiable using simple flat line art. Draw in a coherent family: dark outlines, consistent strokes, 1–3 muted flat colours inside each icon, consistent silhouette/scale, short labels (usually 1–3 words). Reuse exactly the same icon for the same entity before and after modelling; only add a question/check/hold state indicator when evidence actually changes. A schematic symbol must not pretend to be an actual molecular structure, field map, or quantitative plot.
4. **Compare paths, not boxes.** Use a consistent arrow family and actual route logic. Examples: forward flow, branching alternatives, cross-links for reassignment, and a single larger curved transition arrow between layers when helpful. Reserve strong coloured solid arrows for the selected/supported route and pale grey dashed arrows for inactive or undetermined alternatives. The exact interpretation belongs in the legend (an untested route is not a rejected route); encode selection with line type/label as well as colour.
5. **Read left-to-right then downward.** Align icon centres and label baselines. Maintain clear gutters; place arrowheads in the empty gap before objects (at least 1.5 mm); avoid intersections with title pills, captions, other arrowheads, or icons. When paths cross, route them so endpoints remain distinguishable and the scientific meaning is unmistakable. Prefer one directional cross-layer transition rather than excessive arrows.
6. **High-information illustrations, not presentation cards.** Replace decorative icons and unnecessary text with authentic chemical objects, a verified structural diagram, an actual small data inset with units, or an original vector illustration when each contributes evidence. Do not add fictional apparatus, material properties, measured values, successful checkmarks, or causal relationships. Explicitly mark conceptual examples.

## Suggested design tokens at 183 mm double-column width

This reference-specific palette deliberately uses domain colours; adapt to the manuscript's registered identity if needed.

| Role | Token | Example |
|---|---|---|
| Physical/chemistry | #217A48 | green band and links |
| Mathematical/model | #285C96 | blue band and links |
| Integrated/decision | #167B82 | teal band and links |
| Icon outlines and default text | #253143 | dark ink |
| Inactive route | #D7DDE2 | dashed + textual state |
| Inner group frame | #B8C3CE | pale dash-dot |

Use white background, Arial/house sans-serif, module title 9–10 pt bold, short object label 8–9 pt, supporting label 6.5–7.5 pt (never below the chosen journal's minimum); outer and module borders 0.9–1.3 pt, icon outlines about 1.0–1.4 pt, main route arrows about 1.5–1.9 pt, dashed group frame about 0.8 pt. Keep the same physical sizes at final export, reduce layout complexity instead of shrinking all text. Palette colours are alternatives for this archetype only, not a standing change for data plots. Use greyscale and colour-vision checks; never rely on red vs green alone.

## Practical figure construction

- Start with the scientific claim and a source matrix: domain, module title, entity, icon/source, arrow kind, verification state, data/source file.
- Draft the actual connected route graph before drawing. Restrict figures to evidence-backed claims; distinguish candidate, selected, not selected, and unresolved rather than conflating them.
- Use editable SVG or vector/DrawingML/PowerPoint elements. Original pictograms in the specimen are reusable; when sourcing an external icon, verify its licence and citation requirements. Do not extract/copy a published figure's distinctive icon set, graphic composition, or experimental results merely because it was supplied as inspiration. Redraw original components and keep a provenance list.
- Export SVG (live text, grouped elements), PDF at physical manuscript width, PNG 600 dpi, and editable PowerPoint on request. Inspect the full figure and each element at final print scale. If raster generation is explicitly requested, treat the output as a conceptual draft; confirm the target journal policy and scientific details before submission.
- Run the standard Figure Studio alignment/overlap, text-size and visual QA. Additional checks: domain labels do not overlap neighboring bands; icons share scale and stroke; all arrowheads end in clear space; no grey route is falsely presented as rejection; no schematic plot is presented as observed data; small labels are readable; panels are independent and editable.

## Original worked specimen

- [Example SVG](../assets/icon_pathway_example.svg): an original conceptual transport workflow with three domain bands, two submodules each, original vector icons for channel geometry, boundary data, reference, governing equation, field, mesh, interval, ranking, check and hold. No scientific numerical claim; reuse the grammar without copying the supplied article figure.
- [Python source](../assets/icon_pathway_example.py): standard-library SVG generator. Named icons, arrows and headings are independently adaptable. Run **python icon_pathway_example.py --out my_figure.svg**. Export SVG with your vector backend, e.g. **inkscape my_figure.svg --export-type=pdf --export-filename=my_figure.pdf** and **inkscape my_figure.svg --export-dpi=600 --export-type=png --export-filename=my_figure.png**; check both and preserve source.

Selection rule: if the scientific story is about the object, transformations or alternatives and the user requests icon-rich explanatory visuals, prefer this archetype. If it is evidence-heavy data or a compact NCE pipeline, use the existing Figure Studio style. Do not force a 3×2 grid.
