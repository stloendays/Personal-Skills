---
name: figure-tweak
description: Make code-generated matplotlib paper figures hand-editable in the FigureTweak (论文调图) browser editor, and drive it — onboard a paper's figure folder, keep figures editable when writing or changing figure scripts, open a paper or a figure, label figures with the manuscript's numbers, and debug editor problems (text that will not edit, a figure missing from the list, a preview that looks wrong). Use for 调图, 图层编辑器, 手动微调论文图, 论文调图, FigureTweak, make this figure editable, tweaks.json, tweak_keys.json, figure_labels.json.
---

# FigureTweak (论文调图)

FigureTweak lets a person adjust finished matplotlib figures by hand in a browser (layers, properties, colours,
drag and drop; BioRender-like) while the figure script stays the single source. Hand edits are stored as data in
`<stem>.tweaks.json` next to the figure and re-applied on every render, so rerunning the script never loses them.

Program: `FigureTweak.exe` from the GitHub releases of this repository, or `pythonw figuretweak/figure_hub.py` from a
checkout. It opens a start page listing every paper on the machine whose figures are editable, with thumbnails.

## How a figure becomes editable

The editor understands figures drawn on a `Page` (a matplotlib figure laid out in millimetres) and saved with
`pg.save(HERE, stem)`, where `Page.save` calls `tweak.apply` just before `savefig`:

```python
def save(self, here, stem, rerun_args=None):
    import tweak                            # hand adjustments from <stem>.tweaks.json (figure editor)
    tweak.apply(self.fig, here, stem, rerun_args)
    for ext in ("svg", "pdf", "png"):       # figure facecolour: white unless the editor changed the background
        self.fig.savefig(os.path.join(here, "%s.%s" % (stem, ext)), dpi=600, facecolor=self.fig.get_facecolor())
```

`tweak.apply` reads `<stem>.tweaks.json`, applies it, tags every artist with an SVG id and writes
`<stem>.tweak_keys.json` (what can be edited, and the command that re-renders the figure). A figure is editable once
that file exists.

**Onboard a paper in one step**: start page → 接入新论文 → choose the folder holding `style.py` (the module with
`class Page`) and the figure scripts. Or drop that folder on `FigureTweak.exe`. Onboarding inserts the two lines
above, puts `tweak.py` next to `style.py`, reruns every script that saves through the Page with the chosen Python,
compares each PNG with the previous one pixel by pixel, and writes `figure_labels.json`. Expect "所有原有 PNG 逐像素一致".
A PNG that changed means the script is not deterministic or the old PNG was stale; look before committing.

Scripts that call `savefig` directly are listed, not changed. Convert them to a Page, or call
`tweak.apply(fig, HERE, stem)` right before their `savefig` and save with `facecolor=fig.get_facecolor()`.

## Rules for figure scripts

- **Text must stay text**: `svg.fonttype: none` (and `pdf.fonttype: 42`). With glyph paths the editor cannot reword.
- **Build what should be editable as real artists**: labels as `ax.text` / `ax.annotate` (leader lines as
  `annotate(..., arrowprops=...)` so the line follows the label), category labels as tick labels, keys as `legend`,
  markers as `scatter`. Give series a `label=`; the editor shows it as the layer name.
- **Keep text strings stable between runs.** A text's key is its string; a changed string orphans its edits (the
  render prints `tweaks: ... match no artist any more`).
- **One script drawing several figures** passes the arguments that redraw just one: `pg.save(HERE, stem,
  rerun_args=[str(n)])`, and the script must accept them.
- **Same base size for the same role** (panel letters, titles, axis titles, ticks, legends) across a paper's figures:
  the editor's consistency check (全稿一致性) compares them and can set one size for all outliers.
- **Commit `<stem>.tweaks.json` and `<stem>.tweak_keys.json`** with the figure; they are part of it.

## Frames and Origin-style axis tools (FigureTweak 1.1, tweak.py `TWEAK_VERSION = "1.1"`)

All stored in `<stem>.tweaks.json`, so the script stays the source and every setting can be switched back:

- **Frame** per chart (`frame`: `full` 有框线, `open` 无框线 = only the two sides carrying tick labels, `none` 无轴线), or
  for the whole figure on `fig/figure` together with `textbox: "none"` (boxed annotations lose the border, and a white
  fill left without a border goes too; an item's own `border: false` keeps its white fill) and `tickdir`. A chart's own setting wins. The canvas panel's 「把这三项用到全稿所有图」 writes the
  figure-level setting into every figure of the paper and re-renders them.
- **Axis dialog** per chart: `xlim`/`ylim`, `xscale`/`yscale`, `xstep`/`ystep`, `xminor`/`yminor`, `grid`,
  `tickdir`; applied before the figure is keyed, so the new tick labels are editable too.
- **Reference lines**: `refs` `[{axis, v, label, color, ls, lw}]` in data coordinates; the view keeps its limits.
- **Legend**: `frame`, `loc`. **Text**: `border: false`.
- The editor's data reader shows data coordinates under the pointer (log axes included).

A paper whose `tweak.py` predates 1.1 shows none of this; re-run 接入新论文 on its figures folder: onboarding upgrades
`tweak.py` and re-renders with the pixel comparison.

## figure_labels.json

At the figures root, maps figures to the manuscript's numbers; its order is the order the editor lists them in.
Key a figure by its stem, or by its path below the root when two figures share a stem:

```json
{"main/fig1/Fig1": "Fig. 1", "FigField": "Fig. 2", "si/fig1/Fig1": "Supplementary Fig. 1"}
```

Labels drive the start page's grouping: "Fig. N" is main text, "Extended Data Fig. N" and "Supplementary Fig. N"
get their own sections.

## Where things live

- Start page registry: `%LOCALAPPDATA%\figure_hub\papers.json` (`scan_roots`, and `papers` display names keyed by a
  repository's main checkout). Folders added on the page and renamed papers go to `config.json` beside it.
- A paper is a git repository; each worktree is a version. Outside git, the folder holding `tweak.py` or
  `figure_labels.json` is the paper.
- Only paths with a figure-ish folder name (`fig`, `plot`, `graph`, `chart`, `图`) are searched more than two levels
  inside a repository, so keep figures under such a folder.

## Debugging

| Symptom | Cause and fix |
|---|---|
| Figure missing from the start page | No `*.tweak_keys.json` yet (render it once through `Page.save`), or the folder is outside the scan: 添加文件夹 |
| Two figures, one shown | Same stem under one root: both are listed by path; label them by path in `figure_labels.json` |
| Huge, letter-spaced text after an edit (editor before 1.0) | Mathtext (`$\tau$`) is one `<tspan>` per glyph; fixed in 1.0 |
| Edits vanished after a rerun | The text string changed in the script; re-key the entry in `<stem>.tweaks.json` |
| Background colour from the editor not kept | `savefig(facecolor="white")` literal; use `self.fig.get_facecolor()` |
| Word/PDF still shows the old figure | The editor re-renders the figure files only; documents that embed them are not rebuilt. Compare the build time with the newest `*.tweaks.json` and figure file, then rebuild the manuscript (2026-10-24: a 15:03 PDF missed edits saved 15:13–15:30) |
| Real figure off although the editor showed it aligned | The preview drew text differently from matplotlib (v5 dropped `text-anchor` and weight; fixed 2026-10-24), so the user's drags compensated for a wrong preview. Fix the preview, then subtract the compensation from those entries (by measured text width) and keep every other edit |
| Selection box of a chart far larger than the chart | An artist inside it draws a long path that is clipped (a copied full-length curve in a zoom inset): SVG `getBBox` ignores clipping. Draw only the visible stretch (`advanced.zoom_inset` does) |
| Lines joining two charts do not follow a dragged chart | They were fixed at script time. Draw them at draw time from the current positions (`advanced._ZoomLeaders`), so the re-render after "保存并重新出图" re-attaches them |
| Re-render fails in the editor | The render log (出图日志) shows the script's last lines; the command is in `<stem>.tweak_keys.json` → `meta` |

**House defaults in `tweak.apply`** (`_house_defaults`, 2026-10-26): before a figure is keyed, legend text is set
bold and white stroke halos and edgeless white boxes behind text are removed. The editor therefore records bold as a
legend's base weight; a weight or box set in `tweaks.json` still wins. Copy the updated `tweak.py` into every
project that has its own copy (Catalyst-Essay `figures/composite/tweak.py` has it) and into the FigureTweak repo.

A figure's user edits (`*.tweaks.json`) are the user's work in progress. Commit them only when the user says so, in
their own commit, separate from code or text changes, and never revert or "clean up" them.

Verify a change to a figure script by rerendering and comparing the PNG pixel by pixel with the previous one.
