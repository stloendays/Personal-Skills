---
name: modular-slide-builder
description: "Build presentation slides with a reference-first modular reconstruction workflow: create or use a full-slide blueprint, recreate each visual module independently with transparent backgrounds where appropriate, assemble separately movable PowerPoint modules, render for visual QA, and package reusable assets."
---

## Default visual standard

Use pure black (#000000) text on white (#FFFFFF) surfaces in all new or revised deliverables, including headings, body text, captions, table labels, links, footnotes, axes, tick labels, legends, and annotations. Use typographic hierarchy, spacing or underlining rather than gray or tinted text. Retain meaningful colored data marks, brand logos and small intentional accents; use explicitly requested exceptions only when necessary. Verify actual rendered text colors and backgrounds before delivery, including mobile views and exports where applicable.

# Modular Slide Builder

## Core contract

Treat the full-page visual as a **blueprint**, never as the final slide.

Build in this order:

1. Understand the slide's information story and scope.
2. Generate one complete reference image to lock composition.
3. Decompose the reference into semantic modules.
4. Recreate each module independently; do not crop final modules from the reference image.
5. Assemble the independent modules in PowerPoint as separately movable objects/groups.
6. Render and visually verify the PPTX.
7. Package the reusable module assets into a ZIP.
8. Return direct download links for the PPTX and ZIP.

The current skill defines **workflow, modularity, style locking, QA, and handoff**. Do not hard-code one universal palette or font family for every project, but once the user provides or approves a style for the current deck, lock that style and keep it consistent across every generated module and assembled slide.

## Scope lock

Respect the requested page count exactly.

- If the user asks for one page, complete only that page.
- If the user asks to redo one module, replace only that module unless its geometry forces local reflow.
- Do not redesign unaffected modules during a local revision.
- Reuse the same slide grid and module coordinates across iterations unless the user requests a layout change.

If the user supplies a reference image or earlier generated slide, preserve its information hierarchy and approximate geometry while recreating the components independently.

## Stage 1 — Define the slide story

Before generating visuals, reduce the slide to a small semantic layout plan. Identify:

- slide purpose: overview, workflow, validation, results, conclusion, etc.
- one headline message
- primary modules and their hierarchy
- which modules contain factual data versus decorative imagery
- which modules need native PPT text/charts for accuracy

Use a simple region plan such as:

- top: title / subtitle / badge
- middle-left: problem or strategy card
- middle-center: workflow or main figure
- middle-right: data / comparison / evidence
- bottom: output or conclusion strip

Do not expose a long planning essay to the user unless asked.

## Stage 2 — Generate the complete reference image

Generate one coherent full-slide reference image first when the user has not already approved one.

Use the full-page image only to decide:

- spatial balance
- module proportions
- visual hierarchy
- whitespace
- approximate alignment
- image-to-text balance

Never insert this full-page image as the only content of the final PPTX.

If the user already approved a full-page reference from the conversation, use that as the blueprint and skip regenerating it unless the user asks for a redesign.

## Stage 2.5 — Lock a style signature

Before generating independent modules, define a compact **style signature** for the current slide/deck.

Capture at least:

- color palette and contrast logic
- surface treatment: flat / gradient / glass / card / glow
- border radius
- stroke and divider style
- shadow intensity
- icon language
- chart styling conventions
- illustration/rendering mode
- text density and title hierarchy

Treat the style signature as binding for the rest of the slide.

- If the user gives explicit style guidance, obey it.
- If a reference slide or approved blueprint establishes the look, extract the style from it and reuse it.
- If one module is regenerated later, match the existing style signature instead of improvising a new look.
- Do not let modules drift into mixed aesthetics. One slide should read as one system.

For multi-module image generation, reuse prior approved modules or the blueprint as style anchors whenever possible.

## Stage 3 — Create a module manifest

Convert the approved blueprint into a module list. Give every module a stable ID and filename before generating assets.

Use this default naming pattern:

`slideNN_<order>_<semantic-name>.<ext>`

Example:

- `slide01_00_background.png`
- `slide01_01_title.png`
- `slide01_02_badge.png`
- `slide01_03_problem-card.png`
- `slide01_04_data-card.png`
- `slide01_05_workflow.png`
- `slide01_06_output-strip.png`

Record approximate placement as x/y/w/h in slide coordinates. For a normal widescreen deck, use 16:9 / 13.333 × 7.5 in unless the reference clearly uses another ratio.

For complex pages, consult `references/module-manifest.md`.

## Stage 4 — Recreate modules independently

Recreate every final module from scratch as its own asset or native PPT group.

**Never use a crop from the full reference image as a final module.** Cropping is allowed only for temporary visual analysis.

Choose the implementation by content type:

- **Background / atmosphere / complex illustrative card** → generate as a separate image asset.
- **Photo or scientific illustration** → generate or source as a separate image asset.
- **Title, labels, short text, dividers, arrows, simple icons** → prefer native PowerPoint text/shapes when practical.
- **Numerical chart or data table** → render from the actual values with native PowerPoint/PptxGenJS or a deterministic plotting workflow; do not rely on an image model to reproduce exact numbers.
- **Mixed visual card** → use an image shell plus native text, or group its components so the whole card remains movable.

When image generation is used for a module:

- generate the module independently using the approved blueprint and style signature as visual guidance;
- keep the composition self-contained;
- **default to a transparent background for every standalone module image**;
- keep only the intended visible object/card/figure and leave the surrounding canvas transparent;
- the main exceptions are full-slide backgrounds or deliberate full-bleed backplates;
- if a module is a card, the card itself may be opaque, but the area outside the card should still be transparent;
- preserve enough padding for clean placement without baking in unrelated background;
- visually match palette, glow, borders, line weights, and rendering style across all modules;
- verify all visible text; regenerate or replace text natively if it is misspelled or distorted.

A **module** means one logical unit that the user can select and move in PowerPoint without disturbing unrelated units. A module may be one image or a grouped set of native elements.

## Stage 5 — Assemble the PPTX

For PPTX creation, follow the installed Slides skill and use PptxGenJS for net-new decks.

Assembly order:

1. background
2. large structural decorations
3. title / subtitle / badge
4. main content cards and figures
5. workflow / connectors
6. bottom conclusion or output strip
7. minor labels and accents

Preserve the approved blueprint's relative geometry, but correct small spacing or alignment defects during assembly.

Keep modules separately movable. Do not flatten the assembled slide back into a single image.

When placing generated module images, preserve their alpha channel. Do not raster-flatten transparent modules onto white rectangles unless the module is intentionally designed as a filled card or panel.

When several native elements form one module, group them if the presentation library supports it; otherwise keep their geometry stable and visually contiguous.

## Stage 6 — Visual QA

Always render the completed PPTX to slide images before delivery.

Check at minimum:

- no module is missing
- no accidental crop
- no severe overlap
- no out-of-bounds elements
- no low-resolution scaling artifacts
- transparent modules do not show accidental white boxes or baked backgrounds
- consistent module alignment and margins
- visual style is coherent across modules: matching palette, glow/shadow logic, card treatment, iconography, and chart styling
- title hierarchy matches the reference
- numerical values and labels match the source
- no image-generated gibberish remains in important text
- the slide still works at presentation scale, not only when zoomed in

Run the slide diagnostics required by the Slides skill and fix all severe warnings before delivery.

If the rendered result diverges materially from the approved blueprint, iterate before handing it off.

## Stage 7 — Package assets

Create a clean asset folder containing only final module assets used by the slide. Exclude temporary generations, discarded variants, montages, and intermediate crops.

Use `scripts/package_slide_assets.py` to create the ZIP when practical.

Default ZIP contents:

- background asset
- each independent visual module (prefer PNG with transparency when generated as a standalone image)
- any deterministic chart/table image used in the slide
- optional `manifest.json` describing module filenames and positions

Do not require the user to reconstruct the ZIP manually.

## Stage 8 — Deliver

Return direct artifact links, not filesystem paths.

For a completed slide workflow, provide:

- final `.pptx`
- module-assets `.zip`

Optionally include the full reference image if it is useful for comparison.

Keep the final user-facing message short. State what is included and give clickable download links.

## Revision workflow

When the user says a specific element should change:

1. identify the module ID;
2. regenerate or rebuild only that module;
3. preserve the prior module's bounding box unless the user requests a layout change;
4. replace the module in the PPTX;
5. re-render the affected slide;
6. update the ZIP so it contains the new module, not the superseded one;
7. return the refreshed PPTX and ZIP.

Do not force the user through the full workflow again for a local replacement.

## Content integrity

Treat user-provided data, wording, files, and approved scientific claims as authoritative for the slide.

- Do not invent numerical results unless the user explicitly asks for illustrative/hypothetical values.
- Do not silently replace project terminology with generic wording.
- Do not let image generation become a source of scientific data.
- If a source-backed figure is needed, build it from the source data rather than visually imitating a number-heavy screenshot.

## Style handling

Do not assume one permanent global style for every project. Instead, establish **one consistent style per task/deck** and enforce it.

Determine style in this priority order:

1. explicit user instruction
2. user-provided reference slide/image/deck
3. approved blueprint or earlier generated slides in the same task
4. neutral professional presentation defaults

Once a style is established:

- keep all generated modules visually consistent;
- reuse the same visual grammar across pages;
- regenerate outlier modules if they feel mismatched;
- prefer transparency around standalone module assets so they can be recomposed cleanly without style-breaking background blocks.

If the user later defines reusable style rules, add them as a separate reference file rather than mixing them into the core modular workflow.
