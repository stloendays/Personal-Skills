"""One line and arrow system for workflow figures (figure-studio, 2026-12-03).

Work in millimetres at the final print size: `fig, ax = canvas(183, 120)` gives an axes whose data units are mm.
Every connector in a figure comes from this file, so all lines share one look:

    main_arrow   module to module: black filled shaft 2.0 pt, filled head 3.0 x 2.8 mm, rounded elbows
    curve_arrow  a curved main arrow: tapered body (0.3 mm tail -> 1.1 mm), broad head 3.4 x 3.2 mm
    step_arrow   step inside a module: black 1.0 pt, filled head 1.8 x 1.6 mm
    branch       an alternative outcome: curved 1.2 pt line in the outcome colour, ends in a 1.4 mm node
    leader       callout or zoom leader: black 0.5 pt, 0.5 mm dot on the object end, no head
    frame        module frame: "core" solid black 1.0 pt, "support" dashed black 0.75 pt, "tint" neutral fill
                 with no edge; corner radius 2.5 mm; title centred on the top edge on a white knock-out

Run this file to write flowlines_specimen.png next to it.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Polygon, Circle

PT = 25.4 / 72  # mm per point
INK = "#000000"
SUB = "#595959"   # descriptor text; never lighter than this
TINT = "#EEF1F5"
FONT = "Arial"

STYLE = {
    "main": {"lw": 2.0, "head_len": 3.0, "head_w": 2.8},
    "curve": {"tail_w": 0.3, "body_w": 1.1, "head_len": 3.4, "head_w": 3.2},
    "step": {"lw": 1.0, "head_len": 1.8, "head_w": 1.6},
    "branch": {"lw": 1.2, "node_r": 0.7},
    "leader": {"lw": 0.5, "dot_r": 0.5},
    "frame": {"core_lw": 1.0, "support_lw": 0.75, "dash": (0, (4, 2.5)), "radius": 2.5},
    "gap": 1.5,          # mm left between an arrow tip and its target
    "title_pt": 8, "label_pt": 7, "small_pt": 6,
}


def canvas(w_mm, h_mm, dpi=300):
    plt.rcParams.update({"font.family": FONT, "mathtext.default": "regular"})
    fig = plt.figure(figsize=(w_mm / 25.4, h_mm / 25.4), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_mm)
    ax.set_ylim(0, h_mm)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def _head(ax, tip, direction, length, width, color=INK, z=4):
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    tip = np.asarray(tip, float)
    base = tip - d * length
    ax.add_patch(Polygon([tip, base + n * width / 2, base - n * width / 2], closed=True, fc=color, ec="none",
                         zorder=z))


def _shorten(points, end_cut):
    pts = [np.asarray(p, float) for p in points]
    d = pts[-1] - pts[-2]
    pts[-1] = pts[-1] - d / np.linalg.norm(d) * end_cut
    return pts


def main_arrow(ax, points, color=INK):
    """Straight or elbowed module-to-module arrow through `points` (mm)."""
    s = STYLE["main"]
    pts = _shorten(points, STYLE["gap"])
    tip, prev = pts[-1], pts[-2]
    d = tip - prev
    body = pts[:-1] + [tip - d / np.linalg.norm(d) * (s["head_len"] * 0.9)]
    xs, ys = zip(*body)
    ax.plot(xs, ys, color=color, lw=s["lw"], solid_capstyle="butt", solid_joinstyle="round", zorder=3)
    _head(ax, tip, d, s["head_len"], s["head_w"], color)


def _bezier(p0, p1, bend, n=80):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    mid = (p0 + p1) / 2
    d = p1 - p0
    c = mid + np.array([-d[1], d[0]]) * bend
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * c + t ** 2 * p1


def curve_arrow(ax, p0, p1, bend=0.25, color=INK):
    """Curved main arrow: narrow tail, broad head (the user's 2026-12-02 rule)."""
    s = STYLE["curve"]
    p1 = np.asarray(p1, float)
    pts = _bezier(p0, p1, bend)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    tip_cut = STYLE["gap"]
    keep = arc <= arc[-1] - tip_cut - s["head_len"] * 0.9
    body = pts[keep]
    tang = np.gradient(body, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    nrm = np.c_[-tang[:, 1], tang[:, 0]]
    w = np.linspace(s["tail_w"], s["body_w"], len(body))[:, None] / 2
    ax.add_patch(Polygon(np.r_[body + nrm * w, (body - nrm * w)[::-1]], closed=True, fc=color, ec="none", zorder=3))
    end = pts[arc <= arc[-1] - tip_cut][-1]
    _head(ax, end, end - body[-2], s["head_len"], s["head_w"], color)


def step_arrow(ax, p0, p1, color=INK):
    s = STYLE["step"]
    pts = _shorten([p0, p1], STYLE["gap"] * 0.6)
    d = pts[1] - pts[0]
    stop = pts[1] - d / np.linalg.norm(d) * s["head_len"] * 0.9
    ax.plot([pts[0][0], stop[0]], [pts[0][1], stop[1]], color=color, lw=s["lw"], solid_capstyle="butt", zorder=3)
    _head(ax, pts[1], d, s["head_len"], s["head_w"], color)


def branch(ax, p0, p1, color, bend=-0.3, label=None, label_pt=None):
    s = STYLE["branch"]
    pts = _bezier(p0, p1, bend)
    ax.plot(pts[:, 0], pts[:, 1], color=color, lw=s["lw"], solid_capstyle="round", zorder=3)
    ax.add_patch(Circle(p1, s["node_r"], fc=color, ec="none", zorder=4))
    if label:
        ax.text(p1[0] + 2, p1[1], label, color=color, fontsize=label_pt or STYLE["label_pt"], va="center")


def leader(ax, obj, label_end):
    s = STYLE["leader"]
    ax.plot([obj[0], label_end[0]], [obj[1], label_end[1]], color=INK, lw=s["lw"], zorder=3)
    ax.add_patch(Circle(obj, s["dot_r"], fc=INK, ec="none", zorder=4))


def stream(ax, points, color=INK, head=True, dashed=False):
    """Process stream or in-module connection: orthogonal polyline, 1.0 pt, small filled head."""
    s = STYLE["step"]
    pts = [np.asarray(p, float) for p in points]
    if head:
        d = pts[-1] - pts[-2]
        stop = pts[-1] - d / np.linalg.norm(d) * s["head_len"] * 0.9
        body = pts[:-1] + [stop]
    else:
        body = pts
    xs, ys = zip(*body)
    ax.plot(xs, ys, color=color, lw=s["lw"], ls=(0, (3, 2)) if dashed else "-", solid_capstyle="butt",
            solid_joinstyle="miter", zorder=3)
    if head:
        _head(ax, pts[-1], pts[-1] - pts[-2], s["head_len"], s["head_w"], color)


def feedback(ax, points, color=INK):
    """Backward or iterative loop: dashed black 1.2 pt, orthogonal, filled head (NCE Fig. 1a 'Backward design')."""
    pts = [np.asarray(p, float) for p in points]
    d = pts[-1] - pts[-2]
    stop = pts[-1] - d / np.linalg.norm(d) * 2.2
    xs, ys = zip(*(pts[:-1] + [stop]))
    ax.plot(xs, ys, color=color, lw=1.2, ls=(0, (4, 2.5)), solid_joinstyle="miter", zorder=3)
    _head(ax, pts[-1], d, 2.4, 2.2, color)


def junction(ax, xy, color=INK):
    """Filled dot where streams merge or split."""
    ax.add_patch(Circle(xy, 0.9, fc=color, ec="none", zorder=5))


def bracket(ax, x0, x1, y, title=None, sub=None, tick=1.4):
    """Stage-group bracket above a run of steps, with a bold title and a dark-grey descriptor."""
    ax.plot([x0, x0, x1, x1], [y - tick, y, y, y - tick], color=INK, lw=0.8, solid_joinstyle="miter", zorder=3)
    if title:
        ax.text((x0 + x1) / 2, y + (5.2 if sub else 1.6), title, ha="center", va="bottom",
                fontsize=STYLE["title_pt"], fontweight="bold", color=INK)
    if sub:
        ax.text((x0 + x1) / 2, y + 1.4, sub, ha="center", va="bottom", fontsize=STYLE["label_pt"], color=SUB)


def separator(ax, x, y0, y1):
    """Light dashed vertical rule between stage groups."""
    ax.plot([x, x], [y0, y1], color="#BDBDBD", lw=0.6, ls=(0, (3, 2.5)), zorder=1)


def step_label(ax, x, y, title, sub=None):
    """Bold step name under its object, optional dark-grey descriptor below."""
    ax.text(x, y, title, ha="center", va="top", fontsize=STYLE["title_pt"], fontweight="bold", color=INK)
    if sub:
        ax.text(x, y - 3.6, sub, ha="center", va="top", fontsize=STYLE["label_pt"], color=SUB)


def frame(ax, x, y, w, h, kind="support", title=None):
    f = STYLE["frame"]
    common = dict(boxstyle=f"round,pad=0,rounding_size={f['radius']}", zorder=1)
    if kind == "tint":
        ax.add_patch(FancyBboxPatch((x, y), w, h, fc=TINT, ec="none", **common))
    else:
        ls = "-" if kind == "core" else f["dash"]
        lw = f["core_lw"] if kind == "core" else f["support_lw"]
        ax.add_patch(FancyBboxPatch((x, y), w, h, fc="white", ec=INK, lw=lw, ls=ls, **common))
    if title:
        ty = y + h - (3.2 if kind == "tint" else 0)
        bg = TINT if kind == "tint" else "white"
        ax.text(x + w / 2, ty, title, ha="center", va="center", fontsize=STYLE["title_pt"], fontweight="bold",
                color=INK, zorder=5, bbox=dict(fc=bg, ec="none", pad=1.2))


def _vessel(ax, x, y, w, h, fill=None, level=None, dots=None, color="#D98C3A"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={w * 0.35}", fc="white",
                                ec=INK, lw=1.4, zorder=2))
    if level:
        ax.add_patch(FancyBboxPatch((x + 0.5, y + 1.2), w - 1.0, h * level, boxstyle="square,pad=0",
                                    fc="#C7D0E8", ec="none", zorder=2))
    if dots:
        rng = np.random.default_rng(3)
        for _ in range(dots):
            ax.add_patch(Circle((x + 1.2 + rng.random() * (w - 2.4), y + 2 + rng.random() * (h - 4)), 0.45,
                                fc="#F2B880", ec=color, lw=0.4, zorder=3))


def _compressor(ax, x, y, w=7, h=9):
    ax.add_patch(Polygon([(x, y), (x + w, y + h * 0.22), (x + w, y + h * 0.78), (x, y + h)], closed=True,
                         fc="white", ec=INK, lw=1.4, zorder=2))


def _specimen(out):
    """A small process schematic in the user's own NCE Fig. 1a / 3a style, using every connector."""
    fig, ax = canvas(183, 92)
    # stage groups
    bracket(ax, 6, 62, 80, "Stage group", "short descriptor")
    bracket(ax, 66, 177, 80, "Second group", "bracket 0.8 pt, title bold 8 pt, descriptor #595959")
    separator(ax, 64, 18, 76)
    # stage 1: object -> object with main arrows
    _vessel(ax, 10, 40, 12, 22, dots=26)
    step_label(ax, 16, 36, "Reactor", "Re/TiO$_2$")
    main_arrow(ax, [(24, 51), (36, 51)])
    _vessel(ax, 38, 42, 10, 18, level=0.35)
    step_label(ax, 43, 36, "Flash", "main_arrow 2.0 pt")
    main_arrow(ax, [(50, 51), (80, 51)])
    # stage 2: process streams, junction, recycle, purge
    _compressor(ax, 80, 46.5)
    stream(ax, [(87, 51), (98, 51)], head=False)
    junction(ax, (98, 51))
    stream(ax, [(98, 51), (106, 51)])
    _vessel(ax, 106, 40, 11, 22, dots=24)
    step_label(ax, 92, 36, "stream 1.0 pt", "orthogonal, junction dot")
    stream(ax, [(117, 51), (130, 51)])
    _vessel(ax, 130, 42, 10, 18, level=0.35)
    stream(ax, [(135, 60), (135, 68), (98, 68), (98, 51.9)])
    ax.text(116, 69.5, "recycle", ha="center", fontsize=STYLE["label_pt"], color=INK)
    junction(ax, (135, 64))
    stream(ax, [(135, 64), (152, 64)], color="#C0392B")
    ax.text(153, 64, "Purge", va="center", fontsize=STYLE["title_pt"], fontweight="bold", color="#C0392B")
    stream(ax, [(140, 46), (158, 46)])
    ax.text(159, 46, "product", va="center", fontsize=STYLE["label_pt"])
    step_label(ax, 135, 36, "One red stream", "the single highlighted path")
    # feedback loop and a curved arrow
    feedback(ax, [(150, 30), (150, 14), (16, 14), (16, 27)])
    ax.text(83, 15.5, "Backward design (feedback, dashed 1.2 pt)", ha="center", va="bottom",
            fontsize=STYLE["title_pt"], fontweight="bold")
    ax.text(4, 3, "All lines #000000 except the one highlighted stream. No module frames: brackets and separators "
            "group the steps; objects carry the step.", fontsize=6)
    fig.savefig(out, dpi=300)
    plt.close(fig)


# ---- module vocabulary from the user's NCE Fig. 2a (ACSA overview) ----
MODULE_EDGE = "#A6A6A6"
CHIP_EDGE = "#BFBFBF"
BANDS = {"blue": "#DDE1EE", "green": "#DDE8D5", "sand": "#F1E6C8"}   # pale bands, NCE Fig. 2a
TAGS = {"blue": "#7A8AC0", "green": "#4F7F45"}                      # filled category tags


def module(ax, x, y, w, h, title=None):
    """Container for one module: soft grey 1.0 pt, radius 3 mm, title bold top-left inside."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=3", fc="white", ec=MODULE_EDGE,
                                lw=1.0, zorder=1))
    if title:
        ax.text(x + 3, y + h - 3, title, ha="left", va="top", fontsize=STYLE["title_pt"] + 1, fontweight="bold",
                color="#4D5A7A")


def chip(ax, x, y, text, w=None):
    """Stage name in a white pill with a light grey edge (NCE Fig. 2a 'active site', 'synthesis loop')."""
    w = w or 2.0 * len(text) * 0.62 + 6
    ax.add_patch(FancyBboxPatch((x - w / 2, y - 2.4), w, 4.8, boxstyle="round,pad=0,rounding_size=1.6", fc="white",
                                ec=CHIP_EDGE, lw=0.8, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=STYLE["label_pt"] + 0.5, color=INK, zorder=3)


def tag(ax, x, y, text, kind="green"):
    """Filled category tag with white text ('language model', 'code')."""
    w = 2.0 * len(text) * 0.55 + 4
    ax.add_patch(FancyBboxPatch((x - w / 2, y - 1.9), w, 3.8, boxstyle="round,pad=0,rounding_size=1.0",
                                fc=TAGS[kind], ec="none", zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=STYLE["small_pt"] + 0.5, color="white", zorder=3)


def band_label(ax, x, y, w, text, kind="blue"):
    """Pale rounded band with a bold summary label under a run of steps."""
    ax.add_patch(FancyBboxPatch((x, y - 2.8), w, 5.6, boxstyle="round,pad=0,rounding_size=1.4", fc=BANDS[kind],
                                ec="none", zorder=1))
    ax.text(x + w / 2, y, text, ha="center", va="center", fontsize=STYLE["title_pt"] + 1, fontweight="bold",
            color=INK, zorder=2)


def scale_bar(ax, x, y, length, text):
    """'~1 nm ____' scale label: bold text, dark grey 2 pt bar to its right."""
    ax.text(x, y, text, ha="right", va="center", fontsize=STYLE["label_pt"], fontweight="bold", color=INK)
    ax.plot([x + 1.2, x + 1.2 + length], [y, y], color="#4D4D4D", lw=2.0, solid_capstyle="butt")


def zoom_cone(ax, box, target_top, target_bottom, fill="#E6E9F2"):
    """Zoom from a small square on one object to the next object: black 0.6 pt square and two leaders."""
    x, y, w = box
    ax.add_patch(FancyBboxPatch((x, y), w, w, boxstyle="square,pad=0", fc="none", ec=INK, lw=0.6, zorder=4))
    ax.add_patch(Polygon([(x, y + w), target_top, target_bottom, (x, y)], closed=True, fc=fill, ec="none",
                         alpha=0.6, zorder=1.5))
    ax.plot([x, target_top[0]], [y + w, target_top[1]], color=INK, lw=0.6, zorder=3)
    ax.plot([x, target_bottom[0]], [y, target_bottom[1]], color=INK, lw=0.6, zorder=3)


def _specimen_modules(out):
    fig, ax = canvas(183, 80)
    module(ax, 3, 52, 40, 24)
    ax.text(16, 70, "Literature", fontsize=8, fontweight="bold", va="top")
    ax.text(16, 64.5, "papers and SI:\n90 methanol\n52 ammonia", fontsize=7, va="top", linespacing=1.3)
    main_arrow(ax, [(43, 64), (52, 64)])
    module(ax, 52, 52, 128, 24, "Module title")
    tag(ax, 90, 73, "language model", "blue")
    tag(ax, 140, 73, "code", "green")
    ax.text(80, 64, "Extract", ha="center", fontsize=8, fontweight="bold")
    ax.text(80, 58.5, "module 1.0 pt #A6A6A6, r 3 mm", ha="center", fontsize=6.5)
    step_arrow(ax, (100, 62), (114, 62))
    ax.text(140, 64, "Self-check", ha="center", fontsize=8, fontweight="bold")
    ax.text(140, 58.5, "tags: filled, white text", ha="center", fontsize=6.5)
    main_arrow(ax, [(70, 52), (70, 45)])
    module(ax, 3, 3, 177, 42)
    for x, t in [(22, "active site"), (62, "supported particle"), (102, "catalyst pellets"), (150, "cost per tonne")]:
        chip(ax, x, 39, t)
    _vessel(ax, 14, 17, 14, 14, dots=30)
    zoom_cone(ax, (25, 24, 2.4), (52, 30), (52, 17))
    _vessel(ax, 52, 17, 18, 13, dots=40)
    scale_bar(ax, 20, 13, 9, "~1 nm")
    scale_bar(ax, 58, 13, 9, "~10 nm")
    main_arrow(ax, [(82, 23), (128, 23)])
    ax.text(105, 26.5, "main arrow, labels above and below", ha="center", fontsize=6.5)
    band_label(ax, 10, 7, 66, "pale summary band, bold 9 pt", "blue")
    band_label(ax, 84, 7, 44, "process optimization", "green")
    band_label(ax, 133, 7, 44, "catalyst-dependent cost", "sand")
    fig.savefig(out, dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    _specimen(Path(__file__).with_name("flowlines_specimen.png"))
    _specimen_modules(Path(__file__).with_name("flowlines_specimen_modules.png"))
