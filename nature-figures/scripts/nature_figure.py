"""Build a Nature-spec figure in Origin through the originlab MCP server.

Usage:
    uv run --with mcp --with pillow --with numpy python nature_figure.py \
        data.csv out.pdf --x 0 --y 1 2 --xlabel "Time (h)" --ylabel "Signal (a.u.)"

Encodes the constants measured in references/origin-facts.md. It always writes a
companion PNG next to the PDF and prints a self-check, but the PNG still has to
be looked at - see SKILL.md.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = r"D:\Tools\originlab-mcp\.venv\Scripts\originlab-mcp.exe"

# mm -> (page.width in 1/1000 inch, export width in px)
COLUMN = {89: (3504, 1038), 120: (4724, 1400), 136: (5354, 1587), 183: (7205, 2137)}
# Okabe-Ito, colourblind-safe, no red/green pair
PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7",
           "#E69F00", "#56B4E9", "#F0E442", "#000000"]
# Origin font number -> printed points is true_pt ~= 0.533 * font_size
PT = {5: 9, 6: 11, 7: 13}


def mm_to_page(mm: float) -> int:
    return round(mm / 25.4 * 1000)


def mm_to_px(mm: float) -> int:
    """Inverse of the measured pt = 0.2425*px + 0.5."""
    return round(((mm / 25.4 * 72) - 0.5) / 0.2425)


class Origin:
    def __init__(self, session: ClientSession):
        self.s = session
        self.failures: list[str] = []

    async def __call__(self, tool: str, args: dict | None = None) -> dict:
        res = await self.s.call_tool(tool, args or {})
        txt = "\n".join(getattr(c, "text", str(c)) for c in res.content)
        try:
            d = json.loads(txt)
        except json.JSONDecodeError:
            self.failures.append(f"{tool}: {txt[:120]}")
            return {}
        if not d.get("ok"):
            self.failures.append(f"{tool}: {str(d.get('message'))[:120]}")
        return d

    async def lt(self, command: str) -> dict:
        return await self("execute_labtalk", {"command": command})


async def build(args) -> int:
    width_mm = args.width_mm
    page_w, _ = COLUMN.get(width_mm, (mm_to_page(width_mm), 0))
    page_h = mm_to_page(args.height_mm)
    px = mm_to_px(width_mm)
    pdf = Path(args.output).resolve()
    png = pdf.with_suffix(".png")

    params = StdioServerParameters(command=SERVER, args=[])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            o = Origin(session)

            # @CTP cannot be read back through the MCP (get_labtalk_variable
            # rejects both '@' and '.'), so the caller states what to restore.
            ctp = args.restore_ctp

            await o("new_project")
            await o.lt("@CTP=0;")                      # light mode, before drawing

            await o("import_csv", {"file_path": str(Path(args.data).resolve())})
            await o("create_plot", {"x_col": args.x, "y_cols": args.y,
                                    "plot_type": args.plot_type})

            await o.lt(f"page.width={page_w}; page.height={page_h};")
            await o.lt("layer.left=18; layer.top=8; layer.width=76; layer.height=70;")
            await o.lt("layer -a;")                    # create_plot leaves axes unscaled

            for i, _ in enumerate(args.y):
                await o("set_plot_color", {"color": PALETTE[i % len(PALETTE)],
                                           "plot_index": i})
            await o("set_symbol_size", {"size": args.symbol_size})
            await o("set_tick_style", {"tick_direction": "in", "major_length": 4,
                                       "minor_count": 1, "show_minor": True})
            if args.xlabel:
                await o("set_axis_title", {"axis": "x", "title": args.xlabel})
            if args.ylabel:
                await o("set_axis_title", {"axis": "y", "title": args.ylabel})

            title_pt, tick_pt = PT[args.title_pt], PT[args.tick_pt]
            await o("set_graph_font", {"font_name": "Arial", "font_size": title_pt,
                                       "target": "all", "tick_font_size": tick_pt,
                                       "legend_font_size": tick_pt})

            # set_graph_font's targets are only all/axes/title/legend/tick, so
            # free text labels are never restyled by it and land at Origin's
            # default size. Size each one through its returned object name.
            for spec in args.label or []:
                text, xs, ys = spec.rsplit(",", 2)
                d = await o("add_text_label",
                            {"text": text, "x": float(xs), "y": float(ys)})
                name = d.get("data", {}).get("label_name")
                if name:
                    await o.lt(f"{name}.fsize={title_pt}; {name}.font=font(Arial);")

            # Legend placement is unreliable on small pages; direct labels are
            # preferred. Only ask for a box when the caller explicitly wants one.
            if args.legend_box:
                await o("set_legend", {"visible": True, "position": args.legend,
                                       "font_size": tick_pt})

            for path in (pdf, png):
                path.unlink(missing_ok=True)
                await o("export_graph", {"output_path": str(path), "width": px})

            await o.lt(f"@CTP={int(ctp)};")            # restore the user's setting
            await o("close_origin")

    print(f"page  {page_w} x {page_h} (1/1000 in) = {width_mm} x {args.height_mm} mm")
    print(f"type  titles {title_pt} -> ~{title_pt * 0.533:.1f} pt, "
          f"ticks {tick_pt} -> ~{tick_pt * 0.533:.1f} pt")
    print(f"out   {pdf.name} ({pdf.stat().st_size if pdf.exists() else 0} B), {png.name}")
    if o.failures:
        print("\nFAILED CALLS:")
        for f in o.failures:
            print(f"  {f}")
        return 1
    print(f"\nNow open {png} and look at it before calling this done.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data")
    p.add_argument("output", help="target .pdf; a .png is written alongside")
    p.add_argument("--x", type=int, default=0)
    p.add_argument("--y", type=int, nargs="+", default=[1])
    p.add_argument("--plot-type", default="scatter")
    p.add_argument("--xlabel", default="")
    p.add_argument("--ylabel", default="")
    p.add_argument("--width-mm", type=float, default=89, help="89, 120, 136 or 183")
    p.add_argument("--height-mm", type=float, default=68, help="max 170")
    p.add_argument("--title-pt", type=int, choices=(5, 6, 7), default=7)
    p.add_argument("--tick-pt", type=int, choices=(5, 6, 7), default=6)
    p.add_argument("--symbol-size", type=float, default=4)
    p.add_argument("--label", action="append", metavar="TEXT,X,Y",
                   help="annotation in data coordinates, e.g. --label 'treated,3.4,1.75'; "
                        "repeatable. Use for panel letters and direct series labels.")
    p.add_argument("--legend-box", action="store_true",
                   help="ask for a legend box (placement is unreliable; verify the PNG)")
    p.add_argument("--legend", default="top_right")
    p.add_argument("--restore-ctp", type=int, default=2,
                   help="Origin Dark Mode setting to restore afterwards (this user: 2)")
    args = p.parse_args()
    if args.height_mm > 170:
        p.error("Nature figures must not exceed 170 mm in height")
    return asyncio.run(build(args))


if __name__ == "__main__":
    sys.exit(main())
