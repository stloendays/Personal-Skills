"""Worked example exercising every documented path in figure-studio.

Run it to verify the toolchain after an environment change:

    D:/Tools/pur_bridge_env/Scripts/python.exe example_figure.py

Panel a  RDKit structure -> transparent PNG -> imshow into a canvas
Panel b  chem.py skeletal drawing with a hydrogen bond
Panel c  a data panel done the honest way: every point, plus mean +- s.d.

It also runs layout.audit, so the self-test covers the overlap check as well as
the three drawing paths.

The numbers in panel c are SYNTHETIC and the figure says so on its face. A demo
composite was once mistaken for a real manuscript figure; label demos loudly.
"""
import io
import os

import numpy as np

import chem as C
import layout as L
from style import DARK_B, INK, MID, PALE_B, RED, Page

HERE = os.path.dirname(os.path.abspath(__file__))


def rdkit_png(smiles, px=(1200, 620)):
    """Structure -> transparent PNG bytes. Round-trips the SMILES as a check."""
    from rdkit import Chem
    from rdkit.Chem.Draw import rdMolDraw2D

    m = Chem.MolFromSmiles(smiles)
    if m is None:
        raise ValueError("SMILES did not parse: %s" % smiles)
    print("  rdkit: %d atoms, canonical %s" % (m.GetNumAtoms(), Chem.MolToSmiles(m)))
    d = rdMolDraw2D.MolDraw2DCairo(*px)
    o = d.drawOptions()
    o.baseFontSize = 0.75
    o.bondLineWidth = 3
    # RDKit's default palette paints N blue and O red, which collides with the
    # house rule of one red per panel and clashes with chem.py's ink-only
    # drawings. Monochrome keeps a RDKit panel and a hand-drawn panel in the
    # same visual language.
    o.useBWAtomPalette()
    o.setBackgroundColour((1, 1, 1, 0))
    d.DrawMolecule(m)
    d.FinishDrawing()
    return d.GetDrawingText()


def urethane(ax, y, x0, flip):
    """-NH-C(=O)-O- drawn left to right at height y.

    flip=True puts the N-H above the nitrogen and points the carbonyl down;
    flip=False is the mirror image. Returns (carbonyl O, amide H) positions.
    """
    s = -1 if flip else 1
    n = (x0, y)
    c = (x0 + C.L, y + s * 1.3)
    o_ester = (x0 + 2 * C.L, y)
    C.bond(ax, n, c)
    C.bond(ax, c, o_ester)
    C.atom(ax, n, "N")
    h = (n[0], n[1] - s * 1.9)
    C.atom(ax, h, "H", size=5.0)
    C.atom(ax, o_ester, "O")
    tip = C.carbonyl(ax, c, up=not flip)
    return (tip[0], tip[1] - (0.55 if flip else -0.55)), h


def main():
    import matplotlib.image as mpimg

    pg = Page(183.0, 62.0)

    # -- a: RDKit ----------------------------------------------------------
    print("panel a")
    png = rdkit_png("O=C=Nc1ccc(Cc2ccc(N=C=O)cc2)cc1")          # 4,4'-MDI
    img = mpimg.imread(io.BytesIO(png), format="png")
    ax = pg.canvas(6, 8, 56, 40)
    ax.imshow(img, extent=[0, 56, 6, 34], zorder=2)
    ax.text(28, 2, "4,4'-MDI  (RDKit, from SMILES)", fontsize=6, color=MID, ha="center")
    pg.letter("a", 3, 59)

    # -- b: hand-drawn skeletal + H-bond -----------------------------------
    # Both units take flip=True, which points the lower N-H up and the upper
    # C=O down. The upper unit is then offset left by one bond length so its
    # carbonyl oxygen sits directly above the lower amide hydrogen, giving a
    # vertical N-H...O=C. Drawing the reciprocal contact as well would need
    # both to be vertical at once, which a rigid offset cannot do -- that is
    # the crossed-X geometry this skill's traps.md warns about.
    print("panel b")
    cv = pg.canvas(66, 8, 52, 40)
    X = 24.0
    _, h_low = urethane(cv, 12.0, X, flip=True)
    o_up, _ = urethane(cv, 26.0, X - C.L, flip=True)
    C.hbond(cv, (h_low[0], h_low[1] + 0.9), (o_up[0], o_up[1] - 0.9))
    cv.text(26, 2, "N–H···O=C  hard-segment association", fontsize=6, color=MID, ha="center")
    pg.letter("b", 63, 59)

    # -- c: every point, mean +- s.d. --------------------------------------
    print("panel c")
    rng = np.random.default_rng(7)
    groups = ["A", "B", "C"]
    vals = [rng.normal(m, s, 6) for m, s in ((42.0, 2.4), (44.6, 2.1), (41.3, 3.0))]
    ax = pg.ax(128, 13, 48, 35)
    for i, v in enumerate(vals):
        col = RED if i == 1 else PALE_B
        ax.scatter(np.full(len(v), i) + rng.uniform(-.09, .09, len(v)), v,
                   s=9, fc=col, ec=DARK_B if i != 1 else RED, lw=0.5, zorder=3)
        ax.errorbar(i, v.mean(), yerr=v.std(ddof=1), color=INK, lw=0.8,
                    capsize=2.4, capthick=0.8, marker="_", ms=9, zorder=4)
    ax.set_xticks(range(3), groups)
    ax.set_xlim(-.5, 2.5)
    ax.set_ylabel(r"E$_\eta$  (kJ mol$^{-1}$)")
    ax.text(.5, 1.04, "n = 6 each; bars are 1 s.d.  ·  SYNTHETIC DEMO DATA",
            transform=ax.transAxes, fontsize=5.6, color=RED, ha="center")
    pg.letter("c", 122, 59)

    L.audit(pg.fig)
    pg.save(HERE, "example_figure")


if __name__ == "__main__":
    main()
