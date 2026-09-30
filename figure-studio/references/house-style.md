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
- **No light-grey body text.** Dark ink for captions, notes and labels.
- One table per slide; highlight the single value under discussion in red
  rather than shading a column.
- State the fact, not the reasoning behind it.

Never ship a 7 pt journal figure into a talk. Rebuild it at slide sizes.

## Colour

The shared pastel system from `style.py`:

```
INK    #1B1B1B   text, bonds, axes
MID    #6B6F76   secondary text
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
- Never ship one without running `layout.audit`.

## Export

600 dpi, white facecolor, `svg` + `pdf` + `png` written together by
`Page.save()`. Never hand-edit the exported SVG as a way of fixing layout —
change the script and re-export, or the fix is lost on the next build.
