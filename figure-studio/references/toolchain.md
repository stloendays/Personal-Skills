# Toolchain

Verified on this machine 2026-09-23. Re-verify before claiming a package is
available — a directory is intent, not proof.

## Interpreters

| Purpose | Interpreter | Has |
|---|---|---|
| **Composition + chemistry** | `D:\Tools\pur_bridge_env\Scripts\python.exe` | matplotlib 3.11.1, numpy 2.5.1, pandas 3.0.5, scipy 1.18.0, **rdkit 2026.3.6**, Pillow 12.3.0, plotly 6.9.0 |
| **3D atomistic render** | `D:\Tools\render-venv\Scripts\python.exe` | **ovito 3.16.0**, numpy 2.5.2 — *no matplotlib* |
| Catalysis/materials data prep | `D:\Research\CatalystForge\.venv\Scripts\python.exe` | matplotlib 3.11.0, pymatgen 2025.10.7, networkx 3.6.1 |

The split is real and deliberate: `render-venv` cannot compose, `pur_bridge_env`
cannot render atoms. This is why the two-stage pattern exists. Do not try to
merge them.

Advanced chart types (raincloud, forest, UpSet, Taylor, ternary, clustered heatmap with
dendrograms, parity density, free-energy diagram) need nothing beyond matplotlib + numpy + scipy:
`assets/advanced.py`. Ternary no longer needs Origin; mpltern is not installed and not needed.

Not installed anywhere, do not offer: seaborn, cairosvg, svgutils, ASE,
adjustText, Inkscape. `convert` on PATH is Windows' own, **not** ImageMagick.

## 1. matplotlib — the composition layer

The default and the backbone. Everything lands here: data panels, drawn
schematics, and imported structure renders. Lay out in millimetres with the
`Page` class (`assets/style.py`), never in inches or fractions.

```python
from style import Page, INK, RED, PALE_B
pg = Page(183.0, 124.0)          # mm
ax = pg.ax(14, 70, 48, 34)       # data panel, mm from bottom-left
cv = pg.canvas(90, 70, 80, 40)   # schematic: data units == mm, aspect equal
pg.letter("a", 4, 120)
pg.save(HERE, "Fig1")
```

`canvas()` is the one that matters for schematics — with data units equal to
millimetres, a 2.6 mm bond is 2.6 mm on paper on every panel of every figure.

## 2. RDKit 2026.3.6 — molecular structures from SMILES

Use when the molecule has a known, public structure and you want it
**correct by construction** rather than hand-placed.

```python
from rdkit import Chem
from rdkit.Chem.Draw import rdMolDraw2D
m = Chem.MolFromSmiles("O=C=Nc1ccc(Cc2ccc(N=C=O)cc2)cc1")   # 4,4'-MDI
d = rdMolDraw2D.MolDraw2DCairo(1200, 600)                   # Cairo verified working
o = d.drawOptions(); o.baseFontSize = 0.9
o.setBackgroundColour((1, 1, 1, 0))                         # transparent
d.DrawMolecule(m); d.FinishDrawing()
open("mol.png", "wb").write(d.GetDrawingText())
```

Both `MolDraw2DSVG` and `MolDraw2DCairo` work. Prefer **SVG** when the structure
must stay vector, **Cairo PNG** when it will be `imshow`n into a panel.

RDKit vs. hand-drawn (`assets/chem.py`), decide honestly:

| Situation | Use |
|---|---|
| Known molecule, standard depiction | RDKit — it cannot draw a wrong valence |
| Repeat unit with `[ ]ₙ` brackets, polymer end groups | `chem.py` — RDKit has no good repeat-bracket layout |
| Linkage/interaction cartoon (H-bond, hard-segment association) | `chem.py` |
| Backbone not public | `chem.block()` — never guess |

RDKit will happily parse a SMILES you typed wrong into a valid but different
molecule. **Print `Chem.MolToSmiles(m)` back and check the atom count.**

## 3. OVITO 3.16.0 — 3D atomistic renders

For nanoparticles, surfaces, slabs, MD snapshots — anything where size, facet
or packing is the point. Renders to transparent PNG, composed in later.

```python
from ovito.vis import Viewport, TachyonRenderer
vp = Viewport(type=Viewport.Type.Ortho, camera_dir=dvec,
              camera_pos=centre - dvec * 300.0, fov=fov)
vp.render_image(size=(3600, 900), filename=png,
                background=(1.0, 1.0, 1.0), alpha=True,
                renderer=TachyonRenderer(ambient_occlusion=True,
                                         ambient_occlusion_brightness=0.8))
```

Verified available: `TachyonRenderer`, `OpenGLRenderer`, `CreateBondsModifier`,
`ColorCodingModifier`, `SelectTypeModifier`. Use **Tachyon** — OpenGL is
unreliable headless.

Rules that come from real figures:
- `alpha=True` always, so the panel background shows through.
- **One camera and one support for a comparison series.** If five particle
  sizes are being compared, they share a viewport or the comparison is a lie.
- Render at ~4× the final panel pixel width, then `crop_rgba()` in `style.py`.
- Say in the caption when shapes are illustrative rather than characterization.

The "side view" is defined by the **cell**, not a fixed camera angle: the line
of sight follows a lattice vector and lies in the surface plane, so it changes
when the cell angle changes.

## 4. Origin 2024 via `originlab` MCP — legacy / specific plot types

Installed at `D:\BaiduNetdiskDownload\Origin\Origin64.exe`; MCP checkout
`D:\Tools\originlab-mcp` (branch `local/figure-quality`, field notes in its
`docs/FIELD_NOTES.md`).

**Default to matplotlib instead.** Origin earns its place only for plot types
that are genuinely painful elsewhere — some 3D surface/contour work, Origin-native templates a collaborator already owns.

The MCP server process and the Origin-side bridge are separate. Start the Origin
MCP Bridge Start App (or run the checkout's `addon.py` inside Origin) first;
server import success is **not** proof of a live GUI connection.

Read `references/traps.md` before every Origin session. Roughly ten distinct
silent-failure modes are recorded there.

## 5. Headless Chrome — SVG rasterization

`C:\Program Files\Google\Chrome\Application\chrome.exe` (verified present).
The only reliable rasterizer here, since Inkscape and ImageMagick are absent.

```bash
chrome.exe --headless=new --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1 --default-background-color=FFFFFFFF \
  --window-size=W,H --screenshot=out.png file:///path/in.svg
```

Also how contact sheets get built (`build_overview.py` pattern). A rendered
overview carries text as glyphs, so it goes stale silently when labels change —
regenerate it whenever a panel changes.

## 6. BioRender MCP — `search-biorender`, `custom-figure-*`

Available for biological schematics and icon assets. Outputs are drafts subject
to BioRender's own licensing; check the publication terms before a figure goes
into a submission. Rarely relevant to this user's catalysis/polymer work.

## 7. Not a figure tool

`nature-figure` (third-party, `D:\Tools\nature-skills`) is a generic
matplotlib/R router with an OpenRouter AI-image route. `nature-figures` (local)
is the older Origin-only recipe and **contains a stale `@CTP=0` instruction that
writes user preferences** — see `traps.md`. This skill supersedes both for work
on this machine.
