"""Render the group-meeting palette options on real Stage 7 data.

Usage: cfpy palette_preview.py <snapshot.json> <out_dir>
Writes palette_<key>.png (colour) and palettes_sheet.png / palettes_sheet_gray.png.
The palettes themselves live in PALETTES; group-meeting-deck.md documents them.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

PALETTES = {
    "house": {
        "name": "1  House navy (default)",
        "A": "#1F4E9A", "B": "#C0392B", "C": "#1E8449", "D": "#7D3C98", "C2": "#2C2C2C",
        "CH": "#2C2C2C", "HO": "#7D3C98", "CCe": "#B7950B", "CRh": "#1F4E9A",
    },
    "okabe": {
        "name": "2  Okabe-Ito (colour-blind safe)",
        "A": "#0072B2", "B": "#D55E00", "C": "#009E73", "D": "#CC79A7", "C2": "#1A1A1A",
        "CH": "#1A1A1A", "HO": "#CC79A7", "CCe": "#E69F00", "CRh": "#0072B2",
    },
    "journal": {
        "name": "3  Journal muted",
        "A": "#3C5488", "B": "#DC4B3E", "C": "#00897B", "D": "#8E5A9B", "C2": "#3A3A3A",
        "CH": "#3A3A3A", "HO": "#8E5A9B", "CCe": "#C9A227", "CRh": "#3C5488",
    },
    "earth": {
        "name": "4  Deep earth (warm, high contrast)",
        "A": "#22577A", "B": "#B23A48", "C": "#2D6A4F", "D": "#6A4C93", "C2": "#D17A22",
        "CH": "#1A1A1A", "HO": "#6A4C93", "CCe": "#D17A22", "CRh": "#22577A",
    },
}

LBL = ["IS", "1", "2", "3", "4", "5", "6", "FS"]
A_CI = [0.0, 0.009, 0.030, 0.092, 0.223, 0.714, 0.303, 0.264]
B_CI = [0.0, -0.000, 0.106, 1.332, 1.309, 1.355, 1.052, 0.315]
C_NOW = [0.0, -0.0116, 0.0124, 0.3487, 1.0048, 1.0351, 0.8114, 0.5570]
D_END = (7, 0.945)

RC = {"font.family": "Arial", "font.size": 15, "axes.linewidth": 1.0, "xtick.direction": "in",
      "ytick.direction": "in", "legend.frameon": False, "mathtext.default": "regular"}
SOLID = dict(ms=9, mec="k", mew=0.6, lw=2.2)
RUNNING = dict(ms=10, mfc="white", mew=1.8, lw=2.0)


def draw(p, routes, out):
    plt.rcParams.update(RC)
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(16, 4.6), dpi=130)
    x = np.arange(8)
    a1.plot(x, A_CI, "-o", color=p["A"], label="A  Rh(111), CI-NEB", **SOLID)
    a1.plot(x, B_CI, "-s", color=p["B"], label="B  Ce$_4$O$_6$/Rh(111), CI-NEB", **SOLID)
    a1.plot(x, C_NOW, "--^", color=p["C"], mec=p["C"], label="C  Ce$_2$O$_3$/Rh(111), NEB", **RUNNING)
    a1.plot(*D_END, "D", color=p["D"], ms=10, mec="k", mew=0.6, ls="none", label="D  Ce$_2$O$_3$/CeO$_2$(111)")
    a1.set_xticks(x, LBL)
    a1.set_xlabel("Image")
    a1.set_ylabel("E − E(IS) (eV)")
    a1.set_ylim(-0.1, 2.25)
    a1.legend(loc="upper left", fontsize=11)

    for key, col, mk, lab in [("C10_to_C9", p["C"], "^", "C10 → C9"), ("C14_to_C9", p["C2"], "s", "C14 → C9")]:
        e = [i["E_minus_IS_eV"] for i in routes[key]["images"]]
        xs = np.linspace(0, 1, len(e))
        a2.plot(xs, e, "--" + mk, color=col, mec=col, label=lab, **RUNNING)
    a2.set_xticks([0, 1], ["IS", "FS"])
    a2.set_xlabel("Image (normalised)")
    a2.set_ylabel("E − E(IS) (eV)")
    a2.set_ylim(-0.1, 1.75)
    a2.legend(loc="upper left", fontsize=12)

    imgs = routes["C14_to_C9"]["images"]
    xs = np.arange(len(imgs))
    for k, col, mk, lab in [("d_C_H_A", p["CH"], "o", "C–H (breaking)"), ("d_H_O38_A", p["HO"], "s", "H–O38"),
                            ("d_C_Ce36_A", p["CCe"], "^", "C–Ce36"), ("d_C_Rh33_A", p["CRh"], "D", "C–Rh33")]:
        a3.plot(xs, [i[k] for i in imgs], "-" + mk, color=col, ms=8, mec="k", mew=0.5, lw=1.8, label=lab)
    a3.set_xticks(xs, ["IS"] + [str(i) for i in range(1, len(imgs) - 1)] + ["FS"])
    a3.set_xlabel("Image")
    a3.set_ylabel("Distance (Å)")
    a3.legend(loc="upper left", fontsize=11, ncol=2)
    a3.set_ylim(0.6, 6.6)
    for ax in (a1, a2):
        ax.axhline(0, color="#888888", lw=0.8)
    fig.suptitle(p["name"], x=0.01, ha="left", fontsize=17, fontweight="bold", color="#003576")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out)
    plt.close(fig)


def main():
    snap, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    routes = json.loads(snap.read_text(encoding="utf-8"))["routes"]
    files = []
    for key, p in PALETTES.items():
        f = out_dir / f"palette_{key}.png"
        draw(p, routes, f)
        files.append(f)
    ims = [Image.open(f).convert("RGB") for f in files]
    sheet = Image.new("RGB", (max(i.width for i in ims), sum(i.height for i in ims)), "white")
    y = 0
    for im in ims:
        sheet.paste(im, (0, y))
        y += im.height
    sheet.save(out_dir / "palettes_sheet.png")
    sheet.convert("L").save(out_dir / "palettes_sheet_gray.png")


if __name__ == "__main__":
    main()
