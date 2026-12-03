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


def _specimen(out):
    fig, ax = canvas(183, 96)
    frame(ax, 4, 46, 52, 40, "support", "Supporting module (dashed)")
    frame(ax, 66, 46, 52, 40, "core", "Core module (solid)")
    frame(ax, 128, 46, 51, 40, "tint", "Tinted group (no edge)")
    step_arrow(ax, (12, 64), (30, 64))
    ax.text(21, 59, "step_arrow  1.0 pt", ha="center", fontsize=6)
    leader(ax, (90, 62), (104, 72))
    ax.text(104.5, 72, "leader 0.5 pt", fontsize=6, va="center")
    ax.text(150, 62, "$\\mathit{f}_m < \\tau$", ha="center", fontsize=7)
    main_arrow(ax, [(56, 66), (66, 66)])
    main_arrow(ax, [(118, 76), (124, 76), (124, 70), (128, 70)])
    main_arrow(ax, [(153, 46), (153, 32), (100, 32), (100, 24)])
    ax.text(127, 34.5, "main_arrow  2.0 pt shaft, 3.0 x 2.8 mm head", ha="center", fontsize=6)
    curve_arrow(ax, (20, 44), (60, 14), bend=0.25)
    ax.text(8, 22, "curve_arrow\ntail 0.3 → body 1.1 mm", fontsize=6, va="center")
    branch(ax, (100, 46), (82, 12), "#C0392B", bend=-0.2, label="branch 1.2 pt, outcome colour")
    ax.text(4, 3, "All ink #000000, Arial; frames r = 2.5 mm; arrow tips stop 1.5 mm short of their target.",
            fontsize=6)
    fig.savefig(out, dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    _specimen(Path(__file__).with_name("flowlines_specimen.png"))
