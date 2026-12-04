# Verified silent failures

Every entry here was hit for real on this machine. The common shape: **the call
returns `ok` and the artifact is wrong.** That is why looking at the PNG is a
rule and not a suggestion.

## Advanced charts (`advanced.py`)

**Contour `linestyles` does not take a dash tuple.** `ax.contour(..., linestyles=(0, (2, 2)))`
raises `Do not know how to convert [0, (2, 2), ...] to dashes` in matplotlib 3.11. Use `"dashed"`.

**The audit checks text against text only, and three defects slipped past it on the gallery's first
build.** A dumbbell legend sat on the bottom rows (a sorted dumbbell has no free corner, so the
legend now goes above the axes). A colour-bar label sat on a Taylor diagram's RMSE arcs. A one-line
stats readout ran into the next panel. Contour labels (`clabel`) are in `ax.texts` and are audited;
arcs, gridlines and data marks are not.

**A mean label beside a violin covers the swarm.** Put the mean under the tick label
(`violin_box_points` does), not next to the marker.

## Origin via the MCP

Read this section in full before an Origin session. Fuller notes:
`D:\Tools\originlab-mcp\docs\FIELD_NOTES.md`.

**Export background.** Use `@GVC=0`. It is a bool, session-only, and does not
write the registry. `layer.color=18`, `@DM`, `@GDM` are all no-ops.
`@CTP=0` also works but **writes user preferences**, and `@CTP` cannot be read
back through the MCP, so a restore is a guess. The older `nature-figures` skill
still recommends `@CTP` — prefer `@GVC`.

**Colormaps.** `set_plot_colormap` is silently ignored unless the palette name
ends in `.pal`.

**Legends.** On a contour graph, `label -r Legend`, `set_legend(visible=False)`
and `Legend.show=0` all silently fail. Workaround: `set_legend(font_size=1)` to
shrink it, then delete what survives by bounding box
(`strip_legend_from_svg.py`), then rasterize the cleaned SVG.

**Tick labels.** `layer.*.label.type=0` breaks tick labels into 20-decimal
strings, and `numDecPlaces` / `numericFormat` are no-ops. Hand-place tick
labels as text objects.

**Templates that lie.** The `cmap` template produced a 3D surface, not a colour
scatter. `stacked_offset` / `offsety` applied no offsets and rendered fat square
markers. Fixes: build explicitly coloured scatter series from pre-binned
columns; bake offsets into the data and plot as `line`.

**3D scatter colour.** Symbols stay single-colour until the data is restructured
into separate XYZ triplets plotted via `plot_from_template(template="gl3d")`.

**Grouped categorical plots.** Violin and beeswarm ignore every colour lever.
There is no known workaround — build these in matplotlib.

**Import decay.** `import_csv` started returning `0 rows 2 cols` for every file
mid-session; `reconnect_origin` did not help. Fall back to LabTalk:
`newbook; impASC fname:="..."`.

**Write-only variables.** `page.width` and `@CTP` cannot be read back through
`execute_labtalk`. Restore from a known value, never from a read.

**The bridge is separate from the server.** Server import success does not mean
Origin is connected. Start the Origin MCP Bridge Start App first.

## SVG composition

**The parent must declare `xmlns:olab`.** Origin writes `olab:comment` on its
elements; without the root declaration the whole file fails to parse and a
browser shows a broken-image icon rather than an error.

**Namespace child ids.** Every Origin child carries `<mask id="Cp_1">`. Without
prefixing ids per child, masks collide and whole panels vanish.

**Parsing coordinates out of an SVG.** A fill like `#115FA4` yields `115` and
`4` to a naive number regex. Read coordinates only from `points=`, `d=`, and an
element's own `x=`/`y=`. A `<text>` carries `x` on both the element and its
tspan but `y` only once, so pairing numbers by index mis-assigns `y` — this
deleted an unrelated tick label on the first attempt.

**Phantom text hairlines.** Origin's SVG text leaves hairline artifacts.
Rasterize the cleaned SVG through headless Chrome.

## Rendered overviews go stale silently

A contact-sheet PNG carries panel text as glyphs, not strings, so a grep-based
label audit cannot see it. Old labels survived in overview PNGs after the
panels were relabelled. Regenerate the overview whenever a panel changes.

## Chemistry errors that render cleanly

matplotlib will draw a chemically impossible structure at 600 dpi without
complaint. Both of these shipped before being caught by looking:

- A polyether chain terminated on the ether oxygen, drawing `O–OH` — a
  peroxide. **A skeletal chain must end on carbon.**
- Two reciprocal H-bonds drawn between the same pair of groups, crossing in an
  X. With a rigid offset both cannot be vertical; the geometry does not exist.
  Draw one contact.

Check every drawn structure for valence, termination, and whether the geometry
is physically realizable.

## RDKit

`MolFromSmiles` returns a valid molecule for a mistyped SMILES — a *different*
valid molecule. Round-trip `Chem.MolToSmiles(m)` and check `m.GetNumAtoms()`
against what you intended.

**Default atom palette fights the house style.** RDKit paints N blue and O red
out of the box. That collides with the one-red-per-panel rule and makes an
RDKit panel look foreign next to a `chem.py` panel. Call
`drawOptions().useBWAtomPalette()` for ink-only, or set a custom palette.

**Transparent background needs both.** `setBackgroundColour((1, 1, 1, 0))` on
the draw options *and* `alpha` preserved when reading the PNG back.


## Environment

`render-venv` has OVITO but no matplotlib; `pur_bridge_env` has matplotlib and
RDKit but no OVITO. An `ImportError` here means the wrong interpreter, not a
missing package.

`convert` on PATH is Windows' own conversion utility, **not** ImageMagick.
Inkscape is not installed. Chrome headless is the only rasterizer.

## Building a structure model

**A geometry search must re-check the quantity it optimized.** A stacking
search that verified the steric clash and the H-bond angle, but not the N...O
distance it was minimizing toward, happily wrote a CIF with a 5.63 A
"hydrogen bond". Assert every acceptance criterion on the returned geometry.

**A blanket minimum-contact test fights an H-bond objective.** The H...O
contact is 1.9 A, which any sane clash threshold rejects. Exclude the bonding
pair and use separate cutoffs for heavy-heavy and hydrogen-involving contacts.

**Distance alone does not identify a hydrogen bond.** A 1.70-2.10 A H...O
window over a 123-atom cluster returned 20 hits, of which 2 were real; the rest
were intramolecular contacts inside carbamates and methyl caps. Require
intermolecular, donated by N-H, and near-linear.

**OVITO specifics.** `CreateBondsModifier.set_pairwise_cutoff` (not
`set_pair_cutoff`); particle types must be fetched mutably
(`particle_types_.type_by_id_(id)`) or assignment raises; `render_image` draws
the scene, so an edited `DataCollection` has to be wrapped in
`Pipeline(source=StaticSource(data=...))` and added to the scene; the
simulation cell draws by default and must be switched off with
`data.cell_.vis.enabled = False` when the box is only vacuum padding; size the
Ortho `fov` from the largest in-plane radius, because OVITO chooses the screen
up-vector itself and an axis-derived fov clipped the top of the model.

**One global bond cutoff is wrong for organics.** 1.75 A also bonds the geminal
H-H pairs in a methyl group and draws triangles. Use element-pair cutoffs.

## Composing and rasterizing a sheet

**Child SVG ids collide.** Matplotlib writes a `<defs>` block of glyph paths
and clip paths, referenced by `xlink:href="#id"` and `url(#id)`, and the names
repeat across files. Prefix every id per child and rewrite all three reference
forms, or later figures render with earlier ones' glyphs and clips. The parent
must also declare `xmlns:xlink`.

**`--window-size` is CSS pixels at 96 dpi, not device pixels.** Sizing the
window from a target dpi makes it several times larger than the page, and the
content renders into a corner of it — a 313 mm sheet came out at about a third
of its intended scale and looked like a whitespace problem. Size the window in
CSS px (`mm * 96 / 25.4`) and raise resolution with
`--force-device-scale-factor`.

**Chrome needs the file URL as a positional argument.** Omitting it produces a
successful-looking run and no output file. Check the output exists rather than
the return code.

**For an exact-size PDF, set `@page { size: <w>mm <h>mm; margin: 0 }`** and
pass `--no-pdf-header-footer`. Printing an SVG directly letterboxes it onto A4.

## Overlap

**Looking at the figure does not catch a 20 % overlap.** Two labels can sit
partly on top of each other and still read as fine at a glance. `layout.audit`
measures every text and legend bounding box after a draw and reports real
intersections; run it before every save. Real catches: a run description under
a legend, and two trajectory labels 3 % apart in y.

## Drawing chemistry by hand (`chem.py`)

Every one of these rendered without complaint.

**Cumulated double bonds hide their central carbon.** N=C=O, CO2 and a linear
allene put an sp carbon on a straight line between two double bonds; left
implicit, it vanishes and an isocyanate reads as O=N, a nitroso group.
Labelling the carbon on short bonds leaves the bonds under the label boxes. Use
the condensed form (`OCN-`, `-NCO`), as polyurethane schemes do.

**Repeat-unit brackets: orientation and position.** Brackets open *inward*
("[ ... ]n"). Each must cross a bond such that the enclosed unit, repeated,
rebuilds the polymer. For PPG that is [O-CH2-CH(CH3)]n; a bracket one bond
early enclosed [CH(CH3)-O-CH2-CH(CH3)], which does not. Write the formula out
and check it against the drawing.

**Substituents leave on the exterior of the chain angle.** In a zig-zag, down
from a valley vertex and up from a peak. A substituent drawn into the angle
puts all three bonds of an sp3 carbon in one half-plane.

**Terminal labels sit on their vertex.** A heteroatom label floated a couple of
millimetres off the chain end leaves the reader unsure whether the end vertex
is a carbon. Right-align the label onto the vertex (`ha="right"` with a small
offset) so its white box covers the bond end.

**A figure is not the place for an unmeasured mechanism.** "Holding lets the
association keep building" read naturally beside an H-bond drawing, and nothing
in the repository measured it. State the observation.

## Hidden data points

**A strip plot can hide a point behind another.** Two E_eta values 0.12 %
apart landed on the same pixel and an n = 6 panel showed five dots. Offset
only colliding points (a small swarm); do not fan sorted values across x,
which draws a trend along an axis that means nothing. Count the dots.

## The overlap audit's own blind spots

The first version measured only placed text and legends, and missed a note
sitting on a neighbouring panel's y-axis label. It now also measures axis
labels, titles and tick labels, with two exclusions that matter:

* `get_ticklabels()` returns labels for tick locations **outside the view
  limits**, which are never drawn; auditing them reports collisions with text
  that is not there. Use only ticks inside `axis.get_view_interval()`.
* An Axes with `axis("off")` (every `Page.canvas`) still owns tick-label
  objects that report visible. Skip them.

Test the audit against planted collisions after changing it. A check that
passes everything may simply have gone blind.

## Relabeling figures that already exist (privacy, renaming)

Every one of these was hit removing retired run labels from a paper repository.

**`grep -w` misses a label inside an identifier.** `_` is a word character, so
a label embedded as `E1__XXX__day1_1` never matches `-w`. Use explicit
boundaries: `(^|[^A-Za-z0-9])(LABEL)([^A-Za-z0-9]|$)`.

**A text search cannot see three of the places a label lives.**
- *PNG pixels* — look at every figure that could carry the label.
- *SVG text drawn as glyph paths* — same; the old figure's SVG may be clean
  while its PNG, rendered in the same run, is not.
- *PDF text layers* — compressed, so grep finds nothing. Extract with
  `pypdf` (`page.extract_text()`); an R-generated PDF here held 5-8 matches.

**svglite pins every string to its original width.** Each `<text>` carries
`textLength` with `lengthAdjust='spacingAndGlyphs'`, so a new label is squeezed
or stretched to the old one's width. Resize `textLength` on the relabeled
strings.

**Re-rendering an old R SVG in a browser can damage it.** svglite positioned
plotmath glyphs (an eta label) with fonts not installed here; with substitutes
they collide. Keep the original raster and copy in only the rectangles over the
relabeled strings, each the union of the old and new extents, from a browser
render of the fixed SVG. Then assert that every changed pixel lies inside those
rectangles.

**A PDF with glyph-indexed subset fonts cannot be string-edited, and boxing
over text leaves it selectable.** Rebuild the page from the patched raster.

**reportlab's default ASCII85 image streams are printable text**, and random
runs in them match short labels, so a privacy grep reports a leak that is not
there. Set `reportlab.rl_config.useA85 = 0`. Base64-embedded images in SVGs
have the same property and cannot be avoided; document them.

**Never delete the original before the replacement exists.** Render to a
temporary name and replace on success. The temporary name must keep the real
extension: Chrome picks the screenshot format from it (`.png.new` fails,
`.new.png` works). Chrome also needs an absolute `file:///` path.

**Hash-pinned records keep their old labels.** Frozen run outputs and the
files pinned by an evidence-state manifest are provenance; rewriting them
breaks the recorded hashes. Anonymize everything else, and say which categories
were kept and why.

## Render manifests on Windows

**A SHA-256 render manifest made in a Windows working copy fails on a clean
checkout** (Catalyst-Essay, 2026-09-22: 14 of 33 entries failed). Git had
converted the SVG/CSV files, and the manifests themselves, to CRLF on checkout,
so the hashes described bytes the repository never held. Cover the manifests and
every file they list in `.gitattributes` (`-text` or `eol=lf`), recompute the
hashes from repository bytes (`git show HEAD:<path> | sha256sum`), and keep a CI
job that verifies the manifests on a fresh checkout. When a figure changes,
recompute its manifest entry in the same commit, or CI goes red later
(a Fig. 3 colour change on 2026-10-21 left its hash stale until 2026-10-23).

## Numbers and reference lines that lie quietly (PUR review, 2026-12-04)

**A two-point line is straight only on linear-linear axes.** `ax.plot([0, .42], [0, .42])` on a
symlog y axis draws a straight segment in display space, which is not y = x: at x = 0.1 it sat at
y = 0.025, and it survived the first review. On semilog and symlog axes, sample reference lines
(`xs = np.linspace(lo, hi, 200)`). On log-log axes, y = x is still straight; y = 2x + 1 is not.
`lint` reports this as `nonlinear_line`.

**Round once, from the stored value.** The first round printed the label "43.75 °C". Rounding that
label to one decimal gave 43.8 °C, but the frozen estimate is 43.7451549889 °C, so it should be 43.7 °C. Format
labels with `f"{value:.1f}"` on the source float. Never use `Decimal(f"{v:.2f}")` followed by `quantize`, and never
use the previous figure's label. Then check the manuscript sentence that repeats the number.

**A legend in words is not a key.** "filled ±3 °C open ±1 °C" placed as `ax.text` passes the overlap
audit and still leaves the reader to decode it. Build the key from `Line2D` handles that carry the
real marker and fill. Check the legend entries with `lint` (`keyless_legend`). An entry with no visible
handle is also caught.

**Near-black and dark grey are one ink in print.** `#1B1B1B` at 0.8 pt and `#474B50` at 1.1 pt were
indistinguishable at 183 mm. Separate series by a grey step of at least about 0.25 in value, or by
dash or width (ratio ≥ 1.6). `lint` reports `twin_series` when two lines also run within 3 mm of
each other.
