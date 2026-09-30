"""Horizontal parameter strips: the replacement for box-and-arrow flowcharts.

The user does not accept box-and-arrow flowcharts (rounded boxes joined by arrows,
decision diamonds, yes/no branches). A workflow, a contract or a method is drawn as one
or more *parameter strips* instead:

      Scientific target                      <- bold serif title, centred
    rho_ref   |   Q(rho)   |    tau          <- the stage's parameters as large italic symbols
    reference | downstream | tolerance       <- one short descriptor under each symbol
    density   |    QoI     |
    ------------------------------------>    <- one thin arrow under the strip = direction of flow

No boxes, no fills, no decision diamonds. Thin vertical rules separate the parameters.
Stages follow each other left to right (and then down, row by row); the arrow under a
row carries the flow. Outcomes are a strip of their own whose symbols are the conditions.

Usage (on a millimetre canvas from style.Page.canvas):

    import strip
    cv = pg.canvas(0, 0, 183, 50)
    y = strip.draw(cv, x0=4, x1=90, y_top=48, title="Scientific target",
                   items=[(r"$\\mathit{\\rho}$", "reference density"),
                          (r"$\\mathit{Q}[\\mathit{\\rho}]$", "downstream QoI"),
                          (r"$\\mathit{\\tau}$", "tolerance")])
    strip.arrow(cv, 4, 179, y)          # one arrow under a whole row of strips

Wrap variables in \\mathit{} (the house rc sets mathtext.default = regular); digits, operators
and roman subscripts then stay upright in the strip's Times font, e.g.
    r"$\\mathit{f}_\\mathrm{m} = \\max_\\mathit{k}\\,|\\Delta\\mathit{Q}_\\mathit{k}|$"

Colours are passed in so each project keeps its own palette; nothing here reads style.py.
"""
SERIF = "Times New Roman"
MATH = "stix"                      # serif italic math, matching the Times text

INK_DEFAULT = "#1B1B1B"
SYMBOL_DEFAULT = "#1F2A44"         # dark navy, as in the reference strip
LABEL_DEFAULT = "#2E3440"          # dark ink: descriptors are never light grey
RULE_DEFAULT = "#C9CDD4"
ARROW_DEFAULT = "#5A7BA6"          # steel blue


def _t(ax, x, y, s, size, color, weight="normal", ha="center", va="center", style="normal"):
    return ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va,
                   family=SERIF, math_fontfamily=MATH, fontstyle=style, zorder=4)


def draw(ax, x0, x1, y_top, title, items, title_size=8.0, symbol_size=10.0, label_size=6.2,
         tag=None, tag_color=None, title_color=INK_DEFAULT, symbol_color=SYMBOL_DEFAULT,
         label_color=LABEL_DEFAULT, rule_color=RULE_DEFAULT, gap_title=5.4, gap_symbol=5.2,
         label_lines=1):
    """Draw one strip between x0 and x1 (mm) hanging from y_top. Returns the y just below the labels.

    items: [(symbol, label)] or [(symbol, label, colour)] -- colour overrides symbol_color for that item.
    tag:   optional short second-line tag under the title (e.g. "axis 1 - reference stability").
    """
    xc = (x0 + x1) / 2
    _t(ax, xc, y_top, title, title_size, title_color, weight="bold", va="top")
    y = y_top - gap_title
    if tag:
        _t(ax, xc, y + 1.2, tag, label_size, tag_color or label_color, va="top", style="italic")
        y -= 3.0
    n = len(items)
    w = (x1 - x0) / n
    ys = y - gap_symbol / 2
    yl = ys - gap_symbol * 0.62
    for k, it in enumerate(items):
        sym, lab = it[0], it[1]
        col = it[2] if len(it) > 2 else symbol_color
        cx = x0 + w * (k + 0.5)
        _t(ax, cx, ys, sym, symbol_size, col)
        _t(ax, cx, yl, lab, label_size, label_color if len(it) < 4 else it[3], va="top", ha="center")
        if k:
            xr = x0 + w * k
            ax.plot([xr, xr], [ys + 3.2, yl - 2.8 * label_lines - 0.4], color=rule_color, lw=0.6, zorder=2,
                    solid_capstyle="butt")
    return yl - 2.8 * label_lines - 1.6


def arrow(ax, x0, x1, y, color=ARROW_DEFAULT, lw=0.9):
    """The single flow arrow under a row of strips."""
    ax.annotate("", xy=(x1, y), xytext=(x0, y), zorder=3,
                arrowprops=dict(arrowstyle="-|>", lw=lw, color=color, mutation_scale=8,
                                shrinkA=0, shrinkB=0))
