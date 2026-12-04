"""Deterministic figure lint: the review findings that `layout.audit` cannot see.

`layout.audit` only asks whether two text boxes intersect. Every check here comes
from a defect a human reviewer had to find by eye in a real figure set (PUR
temperature paper, 2026-12-04, three review rounds), so the next agent finds it
by running code instead:

  nonlinear_line   a two-point "reference line" on a symlog / semilog axis
                   (S3a: the "y = x" line passed y = 0.025 at x = 0.1)
  keyless_legend   a legend entry with no visible symbol, or an encoding spelled
                   out in words ("filled ±3 °C open ±1 °C")
  title_gap        panel title far above its frame, or uneven across panels
  empty_band       an empty strip at the top/bottom of the page or between rows
  precision        mixed or excessive decimals on one unit ("49.00 °C" next to
                   "45.0 °C")
  twin_series      two long lines in one panel with the same colour and dash
                   (measured curve indistinguishable from the model secant)
  partial_frame    a data panel with some spines on and some off
  flat_hierarchy   every text the same size, or frames >= 1 pt: the signature of
                   a global post-pass (print_style) that the user rejected
  small_text       text below 5 pt

Usage, right before saving, next to the overlap audit:

    from lint import lint
    layout.audit(pg.fig)
    lint(pg.fig)                    # prints findings, returns a list

`lint` never changes the figure. A finding is a prompt to look, not proof of a
defect; where a rule is deliberately broken, say why in the figure script.
"""
import re
import numpy as np
from matplotlib.colors import rgb_to_hsv, to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

MM = 25.4
TITLE_GAP_MAX = 4.5      # mm, title baseline area to the top of its panel content
TITLE_GAP_SPREAD = 1.6   # mm, allowed spread of that gap inside one figure
EDGE_BAND_MAX = 4.0      # mm of empty paper at the top or bottom edge
ROW_GAP_MAX = 6.5        # mm of empty paper between two rows of panels
WORD_KEYS = re.compile(r"\b(filled|open|hollow|solid|dashed|dotted)\b", re.I)
UNIT_NUMBER = r"(?<![\d.])(-?\d+(?:\.(\d+))?)\s*{unit}"


def _visible_text(t):
    return t is not None and t.get_visible() and t.get_text().strip()


def _data_axes(fig):
    return [ax for ax in fig.axes if ax.axison]


def _mm(fig, bbox):
    """Window-extent bbox (pixels) -> (x0, y0, x1, y1) in mm from the bottom left."""
    s = MM / fig.dpi
    return bbox.x0 * s, bbox.y0 * s, bbox.x1 * s, bbox.y1 * s


def _norm_ls(ls):
    return {"-": "solid", "--": "dashed", ":": "dotted", "-.": "dashdot"}.get(ls, str(ls))


def _check_nonlinear_line(fig, out):
    for i, ax in enumerate(fig.axes):
        xs, ys = ax.get_xscale(), ax.get_yscale()
        bent = xs != ys or "symlog" in (xs, ys) or "logit" in (xs, ys)
        if not bent:
            continue
        for ln in ax.get_lines():
            x, y = (np.asarray(v, dtype=float) for v in ln.get_data())
            if len(x) != 2 or ln.get_linestyle() in ("None", "", " "):
                continue
            if np.isclose(x[0], x[1]) or np.isclose(y[0], y[1]):
                continue      # vertical / horizontal guides stay straight on any scale
            out.append(("error", "nonlinear_line", f"axes {i} ({xs}/{ys})",
                        f"two-point line {x.tolist()} -> {y.tolist()} is drawn straight in display "
                        f"space, which is not straight in data space here; sample it "
                        f"(np.linspace, 200 points)"))


def _handle_is_blank(h):
    if isinstance(h, Line2D):
        no_line = h.get_linestyle() in ("None", "", " ", "none") or h.get_linewidth() == 0
        no_mark = h.get_marker() in (None, "None", "", " ", "none")
        return no_line and no_mark
    if isinstance(h, Patch):
        fc, ec = h.get_facecolor(), h.get_edgecolor()
        return fc[3] == 0 and (ec[3] == 0 or h.get_linewidth() == 0)
    return False


def _check_keyless_legend(fig, out):
    legends = [(f"axes {i}", ax.get_legend()) for i, ax in enumerate(fig.axes)]
    legends += [("figure", lg) for lg in fig.legends]
    for where, lg in legends:
        if lg is None or not lg.get_visible():
            continue
        handles = getattr(lg, "legend_handles", None) or getattr(lg, "legendHandles", [])
        for h, t in zip(handles, lg.get_texts()):
            if _handle_is_blank(h):
                out.append(("error", "keyless_legend", where,
                            f"legend entry '{t.get_text()}' has no visible symbol"))
    texts = [(f"axes {i}", t) for i, ax in enumerate(fig.axes) for t in ax.texts]
    texts += [("figure", t) for t in fig.texts]
    for where, t in texts:
        if _visible_text(t) and len(WORD_KEYS.findall(t.get_text())) >= 2:
            out.append(("warn", "keyless_legend", where,
                        f"'{t.get_text()[:40]}' describes an encoding in words; draw a symbol key"))


def _content_top(ax, r):
    """Top of what a panel draws: frame, ticks, texts and clip-free artists."""
    return ax.get_tightbbox(r).y1


def _check_title_gap(fig, r, out):
    axes = [ax for ax in fig.axes if ax.get_visible()]
    if not _data_axes(fig):
        return
    s = MM / fig.dpi
    gaps = []
    for t in fig.texts:
        if not _visible_text(t) or len(t.get_text().strip()) < 3 or t.get_fontweight() not in ("bold", 700, "heavy"):
            continue          # panel titles are bold figure texts; letters and notes are skipped
        tb = t.get_window_extent(r)
        best = None
        for ax in axes:
            ab = ax.get_tightbbox(r)
            frame = ax.get_window_extent(r)
            if frame.x1 < tb.x0 or frame.x0 - 25 / s > tb.x1:
                continue      # not horizontally under this title
            if ab.y1 > tb.y0 + 0.5 / s:
                continue      # panel content is not below the title
            gap = (tb.y0 - _content_top(ax, r)) * s
            if best is None or gap < best[0]:
                best = (gap, ax)
        # A schematic canvas (axis off) under the title has its own spacing; measure data panels only.
        if best is not None and best[1].axison:
            gaps.append((best[0], t.get_text()[:32]))
    for gap, name in gaps:
        if gap > TITLE_GAP_MAX:
            out.append(("warn", "title_gap", f"'{name}'",
                        f"{gap:.1f} mm between title and panel (max {TITLE_GAP_MAX})"))
    if len(gaps) > 1:
        vals = [g for g, _ in gaps]
        if max(vals) - min(vals) > TITLE_GAP_SPREAD:
            out.append(("warn", "title_gap", "figure",
                        f"title-to-panel gaps range {min(vals):.1f}-{max(vals):.1f} mm; keep one rhythm"))


def _check_empty_band(fig, r, out):
    W, H = (v * MM for v in fig.get_size_inches())
    boxes = []
    for ax in fig.axes:
        if ax.get_visible():
            b = ax.get_tightbbox(r)
            if b is not None and b.width > 0:
                boxes.append(_mm(fig, b))
    for t in fig.texts + list(fig.legends):
        if t.get_visible():
            boxes.append(_mm(fig, t.get_window_extent(r)))
    if not boxes:
        return
    ys = sorted((max(0, b[1]), min(H, b[3])) for b in boxes)
    lo = min(y0 for y0, _ in ys)
    hi = max(y1 for _, y1 in ys)
    if lo > EDGE_BAND_MAX:
        out.append(("warn", "empty_band", "bottom", f"{lo:.1f} mm of empty paper below the content"))
    if H - hi > EDGE_BAND_MAX:
        out.append(("warn", "empty_band", "top", f"{H - hi:.1f} mm of empty paper above the content"))
    reach = ys[0][1]
    for y0, y1 in ys[1:]:
        if y0 - reach > ROW_GAP_MAX:
            out.append(("warn", "empty_band", f"y = {reach:.0f}-{y0:.0f} mm",
                        f"{y0 - reach:.1f} mm empty band between rows"))
        reach = max(reach, y1)


def _check_precision(fig, out, units=("°C", "Pa s", "K")):
    texts = [t for ax in fig.axes for t in ax.texts] + list(fig.texts)
    for unit in units:
        pat = re.compile(UNIT_NUMBER.format(unit=re.escape(unit)))
        found = []
        for t in texts:
            if _visible_text(t):
                for m in pat.finditer(t.get_text()):
                    found.append((len(m.group(2) or ""), m.group(0)))
        if not found:
            continue
        decimals = {d for d, _ in found}
        if unit == "°C" and max(decimals) > 1:
            out.append(("warn", "precision", unit,
                        "more than one decimal: " + ", ".join(s for d, s in found if d > 1)))
        if len(decimals - {0}) > 1:
            out.append(("warn", "precision", unit,
                        "mixed decimals: " + ", ".join(sorted({s for _, s in found}))))


def _same_ink(c1, c2, tol):
    """Two inks meant to differ that print alike: greys within `tol` in value, or one hue
    within 20 degrees and tol/2 in value. Identical colours are one series on purpose."""
    a, b = np.asarray(to_rgb(c1)), np.asarray(to_rgb(c2))
    if np.allclose(a, b, atol=0.01):
        return False      # one colour on purpose: the same series drawn in pieces
    (h1, s1, v1), (h2, s2, v2) = rgb_to_hsv(a), rgb_to_hsv(b)
    if s1 < 0.18 and s2 < 0.18:
        return abs(v1 - v2) < tol
    if min(s1, s2) < 0.18:
        return False      # a grey and a colour never read as one ink
    dh = min(abs(h1 - h2), 1 - abs(h1 - h2)) * 360
    return dh < 20 and abs(v1 - v2) < tol / 2


def _run_together(ax, a, b, mm=3.0):
    """True when two lines pass within `mm` of each other over part of their common range."""
    xa, ya = (np.asarray(v, dtype=float) for v in a.get_data())
    xb, yb = (np.asarray(v, dtype=float) for v in b.get_data())
    lo, hi = max(np.nanmin(xa), np.nanmin(xb)), min(np.nanmax(xa), np.nanmax(xb))
    if not hi > lo:
        return False
    xs = np.linspace(lo, hi, 60)
    oa, ob = np.argsort(xa), np.argsort(xb)
    pa = ax.transData.transform(np.c_[xs, np.interp(xs, xa[oa], ya[oa])])
    pb = ax.transData.transform(np.c_[xs, np.interp(xs, xb[ob], yb[ob])])
    d = np.abs(pa[:, 1] - pb[:, 1]) * MM / ax.figure.dpi
    return np.nanmean(d < mm) > 0.25


def _check_twin_series(fig, out, tol=0.22):
    """Two long lines whose colours differ by less than `tol` per channel and share a dash.

    Near-black #1B1B1B and dark grey #3F4349 count as one colour at print size: that pair
    made a measured curve indistinguishable from a model secant.
    """
    for i, ax in enumerate(fig.axes):
        lines = [ln for ln in ax.get_lines()
                 if len(ln.get_xdata()) >= 10 and ln.get_linestyle() not in ("None", "", " ")]
        for j, a in enumerate(lines):
            for b in lines[j + 1:]:
                if _norm_ls(a.get_linestyle()) != _norm_ls(b.get_linestyle()):
                    continue
                wa, wb = a.get_linewidth(), b.get_linewidth()
                if not _run_together(ax, a, b):
                    continue      # offset traces (stacked spectra) are told apart by position
                if _same_ink(a.get_color(), b.get_color(), tol) and max(wa, wb) / max(min(wa, wb), 1e-6) < 1.6:
                    out.append(("warn", "twin_series", f"axes {i}",
                                f"'{str(a.get_label())[:18]}' and '{str(b.get_label())[:18]}': same dash, "
                                f"colours {a.get_color()} / {b.get_color()}, widths {wa:g} / {wb:g}; "
                                f"change grey level, dash or width, and label each"))


def _check_partial_frame(fig, out):
    for i, ax in enumerate(_data_axes(fig)):
        if ax.name != "rectilinear":
            continue
        if "outline" in ax.spines:
            continue          # a colorbar
        on = [k for k, s in ax.spines.items() if s.get_visible()]
        has_ticks = bool(ax.get_xticks().size or ax.get_yticks().size)
        if on and len(on) < 4 and has_ticks:
            out.append(("warn", "partial_frame", f"axes {i}",
                        f"spines {sorted(on)} only; data panels are full boxes (boxed)"))


def _check_hierarchy(fig, out):
    sizes = []
    for ax in fig.axes:
        sizes += [t.get_fontsize() for t in ax.texts if _visible_text(t)]
        if ax.axison:
            sizes += [ax.xaxis.label.get_fontsize(), ax.yaxis.label.get_fontsize()]
            sizes += [t.get_fontsize() for t in ax.get_xticklabels() + ax.get_yticklabels()
                      if _visible_text(t)]
    sizes += [t.get_fontsize() for t in fig.texts if _visible_text(t)]
    if not sizes:
        return
    small = sorted({s for s in sizes if s < 5})
    if small:
        out.append(("error", "small_text", "figure", f"text at {small} pt; nothing below 5 pt"))
    distinct = {round(s, 1) for s in sizes}
    if len(distinct) < 2 or min(distinct) >= 7.5:      # all one size, or nothing at tick size
        out.append(("error", "flat_hierarchy", "figure",
                    f"only sizes {sorted({round(s, 1) for s in sizes})} pt; letter 9 / title 7 / "
                    f"label 7 / tick 6.5 / note 5.3-6 — no global text reset"))
    heavy = sorted({round(s.get_linewidth(), 2) for ax in _data_axes(fig)
                    for s in ax.spines.values() if s.get_visible() and s.get_linewidth() >= 1.0})
    if heavy:
        out.append(("error", "flat_hierarchy", "figure",
                    f"frames at {heavy} pt; house frame is 0.6 pt — no global line-width floor"))


def lint(fig, verbose=True):
    """Run every check on a finished figure. Returns [(severity, check, where, message)]."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    out = []
    _check_nonlinear_line(fig, out)
    _check_keyless_legend(fig, out)
    _check_title_gap(fig, r, out)
    _check_empty_band(fig, r, out)
    _check_precision(fig, out)
    _check_twin_series(fig, out)
    _check_partial_frame(fig, out)
    _check_hierarchy(fig, out)
    if verbose:
        if out:
            print("  LINT  %d finding(s):" % len(out))
            for sev, chk, where, msg in out:
                print(f"    {sev:5s} {chk:15s} {where}: {msg}")
        else:
            print("  lint clean")
    return out
