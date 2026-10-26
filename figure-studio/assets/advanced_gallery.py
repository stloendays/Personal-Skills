"""Gallery of every chart in advanced.py, in the house style. Self-test and visual reference.

    D:/Tools/pur_bridge_env/Scripts/python.exe advanced_gallery.py

Writes AdvancedGallery_A (distributions, comparisons, model evaluation), AdvancedGallery_B (matrices,
sets, composition, catalysis) and AdvancedGallery_C (multi-objective, Taylor, descriptor map, scan
grid) as svg/pdf/png next to this file, and runs the overlap audit on each.
ALL DATA ARE SYNTHETIC and every page says so; names are generic on purpose.
"""
import os

import numpy as np
from matplotlib.patches import Patch
from scipy import stats

import advanced as A
import layout as L
from style import DARK_B, FE, MID_G, OS, OTHER, PALE_B, RED, RU, INK, Page

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)
D = "\u0394"


def page_a():
    pg = Page(183.0, 180.0)
    A.demo_stamp(pg)

    # a  raincloud, horizontal, with the statistics for the pair under discussion
    g = [rng.normal(0.050, 0.012, 40), rng.normal(0.036, 0.010, 40), rng.gamma(6, 0.007, 40)]
    ax = pg.ax(17, 127, 44, 38)
    A.raincloud(ax, g, ["Codec A", "Codec B", "Codec C"], colors=[RU, FE, OS], highlight=1,
                value_label="per-atom charge error (e)")
    A.stats_line(ax, A.compare(g[0], g[1]), y=1.03, size=5.3)
    pg.letter("a", 3, 177)

    # b  ggbetweenstats-style violin + box + every point + bracket
    h = [rng.normal(1.00, 0.10, 12), rng.normal(1.12, 0.09, 12), rng.normal(1.05, 0.12, 12)]
    ax = pg.ax(78, 131, 42, 40)
    A.violin_box_points(ax, h, ["ref.", "variant 1", "variant 2"], colors=[OTHER, RU, FE], highlight=1,
                        value_label="normalized rate")
    ax.set_ylim(0.62, 1.52)
    r = A.compare(h[0], h[1])
    A.bracket(ax, 0, 1, 1.40, A.p_text(r["p"]) + ", $\\mathit{g}$ = %.2f" % r["g"])
    pg.letter("b", 64, 177)

    # c  ridgeline across an ordered condition
    rid = [rng.normal(m, s, 300) for m, s in zip([0.2, 0.35, 0.5, 0.8, 1.1, 1.3], [.10, .12, .15, .2, .25, .3])]
    ax = pg.ax(138, 127, 40, 44)
    A.ridgeline(ax, rid, ["%d\u00d7" % v for v in (5, 10, 20, 40, 80, 160)], highlight=3,
                value_label="error / tolerance")
    pg.letter("c", 126, 177)

    # d  forest plot with pooled estimate
    k = 7
    est = rng.normal(0.03, 0.02, k)
    se = rng.uniform(0.006, 0.02, k)
    ax = pg.ax(22, 67, 48, 42)
    A.forest(ax, ["Dataset %d" % (i + 1) for i in range(k)], est, est - 1.96 * se, est + 1.96 * se,
             weights=1 / se ** 2, pooled=(0.031, 0.022, 0.040), highlight=4, header=D + " [95% CI]",
             value_label=D + " metric vs. baseline", fmt="%.3f")
    pg.letter("d", 3, 114)

    # e  dumbbell
    lab = ["site %s" % s for s in "ABCDEFGH"]
    a0 = rng.uniform(0.15, 0.40, 8)
    b0 = a0 * rng.uniform(0.35, 1.08, 8)
    ax = pg.ax(112, 67, 30, 40)
    A.dumbbell(ax, lab, a0, b0, "baseline", "fine-tuned", highlight=2, value_label="MAE (eV)")
    pg.letter("e", 97, 114)

    # f  mirror density with a decision threshold
    pos = rng.normal(0.62, 0.10, 800)
    neg = rng.normal(0.41, 0.11, 3000)
    ax = pg.ax(153, 67, 26, 42)
    A.mirror(ax, pos, neg, ("relevant", "irrelevant"), threshold=0.52, value_label="similarity score")
    pg.letter("f", 144, 114)

    # g  parity plot, 20 000 points, density-coloured, residual inset
    n = 20000
    ref = rng.normal(-0.5, 0.8, n)
    pred = ref + rng.standard_t(4, n) * 0.06
    ax = pg.ax(17, 12, 44, 44)
    A.parity(ax, ref, pred, unit="eV", tol=0.1, highlight=np.abs(pred - ref) > 0.5)
    ax.set_xlabel("reference $\\mathit{E}$ (eV)")
    ax.set_ylabel("predicted $\\mathit{E}$ (eV)")
    pg.letter("g", 3, 59)

    # h  coverage calibration
    nom = np.linspace(0.05, 0.95, 10)
    obs = np.clip(nom + 0.08 * np.sin(np.pi * nom) - 0.03, 0, 1)
    ax = pg.ax(78, 12, 40, 40)
    A.calibration(ax, nom, obs, obs - 0.035, obs + 0.035)
    ax.set_xlabel("nominal coverage")
    ax.set_ylabel("observed coverage")
    pg.letter("h", 66, 59)

    # i  Pareto front
    cx = rng.uniform(1, 10, 80)
    cy = 1.0 / cx + rng.uniform(0, 0.35, 80)
    nd = A.nondominated(cx, cy)
    hi = np.where(nd)[0][np.argsort(cx[nd])][2]
    ax = pg.ax(138, 12, 40, 40)
    A.pareto(ax, cx, cy, highlight=hi, xlabel="cost (a.u.)", ylabel="error (a.u.)")
    pg.letter("i", 126, 59)

    L.audit(pg.fig)
    pg.save(HERE, "AdvancedGallery_A")


def page_b():
    pg = Page(183.0, 196.0)
    A.demo_stamp(pg)

    # a  correlation triangle
    names = ["d-band", "CN", D + "E$_O$", D + "E$_C$", "strain", "q$_B$"]
    Z = rng.normal(size=(60, 6))
    Z[:, 2] += 0.9 * Z[:, 0]
    Z[:, 3] += 0.7 * Z[:, 2]
    Z[:, 4] -= 0.6 * Z[:, 1]
    R = np.corrcoef(Z.T)
    P = np.array([[stats.pearsonr(Z[:, i], Z[:, j])[1] if i != j else 0 for j in range(6)] for i in range(6)])
    ax = pg.ax(4, 140, 46, 46)
    m = A.corr_triangle(ax, R, names, p=P)
    A.cbar(pg.ax(52, 146, 2.0, 34), m, "Pearson $\\mathit{r}$", ticks=[-1, -0.5, 0, 0.5, 1])
    pg.letter("a", 3, 193)

    # b  bubble matrix: method x dataset, size = |delta|, colour = signed delta
    Dm = rng.normal(0.01, 0.025, (6, 8))
    Dm[2] += 0.03
    ax = pg.ax(88, 147, 54, 36)
    sc = A.bubble_matrix(ax, np.abs(Dm), Dm, ["method %d" % i for i in range(1, 7)],
                         ["set %d" % i for i in range(1, 9)], vmin=-0.07, vmax=0.07, smax=48, s_ref=0.07,
                         highlight=(2, 5))
    A.cbar(pg.ax(146, 150, 2.0, 30), sc, "signed " + D, ticks=[-0.06, 0, 0.06])
    A.size_key(ax, [0.02, 0.05], 0.07, smax=48, fmt="|" + D + "| = %g", loc="upper left",
               bbox_to_anchor=(1.26, 1.04), frame=False)
    pg.letter("b", 70, 193)

    # c  clustered heatmap with dendrograms and a row annotation bar
    k1, k2 = 16, 10
    base = rng.normal(size=(k1, k2))
    grp = np.repeat([0, 1, 2], [6, 5, 5])
    base[grp == 0, :4] += 1.6
    base[grp == 1, 4:7] += 1.6
    base[grp == 2, 7:] -= 1.6
    res = A.cluster_heatmap(pg, 4, 72, 82, 60, base, ["cand %02d" % i for i in range(k1)],
                            ["f%d" % i for i in range(k2)], row_groups=grp,
                            group_colors={0: FE, 1: RU, 2: OS}, center=0.0, label_w=12)
    L.legend(res["ax"], [Patch(color=c) for c in (FE, RU, OS)], ["class I", "class II", "class III"],
             loc="upper left", bbox_to_anchor=(-0.02, -0.15), ncol=3, frame=False)
    A.cbar(pg.ax(62, 72.5, 20, 1.8), res["mesh"], "z-score", orientation="horizontal", ticks=[-3, 0, 3])
    pg.letter("c", 3, 134)

    # d  UpSet
    U = np.arange(400)
    sets = {"model A": set(rng.choice(U, 180, replace=False)), "model B": set(rng.choice(U, 150, replace=False)),
            "model C": set(rng.choice(U, 120, replace=False)), "BM25": set(rng.choice(U, 200, replace=False))}
    A.upset(pg, 100, 76, 80, 56, sets, max_bars=11, highlight=("model A", "model B"))
    pg.letter("d", 97, 134)

    # e  ternary composition map
    a, b, c = A.Ternary.lattice(40)
    v = np.exp(-((a - 0.45) ** 2 + (b - 0.35) ** 2) / 0.05) + 0.4 * np.exp(-((c - 0.8) ** 2) / 0.02)
    ax = pg.ax(4, 8, 50, 50)
    T = A.Ternary(ax, labels=("A", "B", "C"))
    mt = T.contourf(a, b, c, v, levels=12)
    T.scatter([0.2, 0.1], [0.2, 0.1], [0.6, 0.8], s=12, color="white", edgecolor=INK, lw=0.5)
    T.scatter([0.45], [0.35], [0.2], s=16, color=RED, edgecolor="white", lw=0.5, zorder=7)
    A.cbar(pg.ax(52, 16, 2.0, 30), mt, "activity (a.u.)", ticks=[0, 0.5, 1.0])
    pg.letter("e", 3, 64)

    # f  free-energy diagram, two pathways, a TS and the potential-determining step
    ax = pg.ax(75, 14, 52, 42)
    st = ["*", "*A", "*AB", "*AB$_2$", "*P", "P"]
    A.energy_profile(ax, [0, -0.42, 0.18, -0.05, -0.61, -0.90], st, color=OTHER, label="surface 1",
                     annotate=False)
    A.energy_profile(ax, [0, -0.65, -0.30, 0.25, -0.40, -0.90], st, color=DARK_B, label="surface 2",
                     ts={1: 0.12}, pds=True)
    ax.set_ylabel(D + "$\\mathit{G}$ (eV)")
    ax.set_xlim(-0.45, 5.9)
    L.legend(ax, loc="lower left")
    pg.letter("f", 63, 64)

    # g  waterfall decomposition
    ax = pg.ax(140, 22, 40, 34)
    A.waterfall(ax, ["strain", "ligand", "ensemble", "solvation"], [-0.21, 0.08, -0.33, 0.12], start=0.95,
                start_label="parent", total_label="final", value_label=D + "E (eV)", highlight=2)
    pg.letter("g", 131, 64)

    L.audit(pg.fig)
    pg.save(HERE, "AdvancedGallery_B")


def page_c():
    """Wide panels: parallel coordinates, Taylor diagram, 2D descriptor map, annotated scan grid."""
    pg = Page(183.0, 124.0)
    A.demo_stamp(pg)
    n = 120
    X = np.column_stack([rng.uniform(0.2, 1.4, n), rng.uniform(0.5, 3.0, n), rng.uniform(40, 400, n),
                         rng.uniform(0.0, 0.3, n), rng.uniform(0.1, 0.9, n)])
    score = -X[:, 0] + 0.3 * X[:, 1] - 0.002 * X[:, 2]
    ax = pg.ax(6, 68, 104, 46)
    A.parallel(ax, X, ["overpot. (V)", "stability (h)", "cost ($/g)", "E$_{hull}$ (eV)", "selectivity"],
               invert=[True, False, True, True, False], highlight=int(np.argmax(score)))
    pg.letter("a", 3, 121)

    A.taylor(pg, (126, 70, 42, 42), 1.0,
             [("M1", 0.82, 0.93), ("M2", 1.08, 0.97), ("M3", 0.65, 0.80), ("M4", 1.25, 0.88)], highlight=1)
    pg.letter("b", 117, 121)

    x = np.linspace(-2.5, 0.5, 120)
    y = np.linspace(-1.5, 1.5, 120)
    XX, YY = np.meshgrid(x, y)
    ZZ = -0.55 * (XX + 1.0) ** 2 - 0.8 * (YY - 0.1) ** 2 + 0.25 * (XX + 1.0) * (YY - 0.1) - 0.15
    ax = pg.ax(16, 13, 40, 40)
    pts = (np.array([-1.9, -1.1, -0.4, -1.4, 0.1]), np.array([0.8, 0.2, -0.9, -0.5, 1.1]))
    mp = A.map2d(ax, XX, YY, ZZ, points=pts, labels=["M1", "M2", "M3", "M4", "M5"], highlight=1)
    ax.set_xlabel(D + "$\\mathit{E}_\\mathrm{C}$ (eV)")
    ax.set_ylabel(D + "$\\mathit{E}_\\mathrm{O}$ (eV)")
    A.cbar(pg.ax(58, 17, 2.0, 32), mp, "log rate (a.u.)")
    pg.letter("c", 3, 58)

    enc = [300, 350, 400, 450, 500, 550]
    kp = ["2\u00d72\u00d71", "3\u00d73\u00d71", "4\u00d74\u00d71", "5\u00d75\u00d71", "6\u00d76\u00d71"]
    E = np.abs(40 * np.exp(-(np.array(enc) - 300) / 60.0)[None, :] + 25 * np.exp(-np.arange(5) / 0.9)[:, None]
               + rng.normal(0, 0.3, (5, 6)))
    ax = pg.ax(100, 14, 60, 38)
    mh = A.annot_heatmap(ax, E, kp, [str(e) for e in enc], fmt="%.1f", highlight=(2, 3))
    ax.set_xlabel("cutoff energy (eV)")
    ax.set_ylabel("k-point mesh")
    A.cbar(pg.ax(163, 17, 2.0, 32), mh, "|" + D + "E| to tightest (meV/atom)")
    pg.letter("d", 84, 58)

    L.audit(pg.fig)
    pg.save(HERE, "AdvancedGallery_C")


def page_d():
    """Spectra: a magnified key window with direction arrows, an offset stack with sloped backgrounds and fitted
    components, and an oblique (staggered) stack."""
    pg = Page(183.0, 74.0)
    A.demo_stamp(pg)
    g = lambda x, c, w, h: h * np.exp(-0.5 * ((x - c) / w) ** 2)  # noqa: E731

    # a: edge spectra with a magnified white line
    e = np.linspace(5700, 5770, 700)
    edge = lambda c: 1 / (1 + np.exp(-(e - c) / 1.6))  # noqa: E731
    sets = [("ref. oxide", OTHER, edge(5727) + g(e, 5735, 3.0, 0.25), 1.0),
            ("ref. fluoride", RED, edge(5719) + g(e, 5723.5, 1.4, 1.1) - g(e, 5737, 4, 0.25), 1.0),
            ("fresh", FE, edge(5721) + g(e, 5724.5, 2.2, 0.42), 1.0),
            ("gas A", DARK_B, edge(5721) + g(e, 5724.5, 2.2, 0.47), 1.0),
            ("gas A + B", RU, edge(5721) + g(e, 5724.5, 2.2, 0.44), 1.0),
            ("gas B", OS, edge(5721.6) + g(e, 5725, 2.2, 0.36), 1.0),
            ("gas B + A", MID_G, edge(5721.4) + g(e, 5724.8, 2.2, 0.39), 1.0)]
    ax = pg.ax(13, 12, 52, 54)
    for name, c, y, w in sets:
        ax.plot(e, y, color=c, lw=1.0 * w, label=name)
    ax.set_xlim(5700, 5770)
    ax.set_ylim(-0.05, 2.3)
    ax.set_yticks([])
    ax.set_xlabel("Energy (eV)")
    ax.set_ylabel("Normalized absorption (a.u.)")
    ax.legend(loc="upper left", fontsize=5.6, handlelength=1.4, borderaxespad=0.3, labelspacing=0.25)
    win = (e > 5722.5) & (e < 5727.5)
    tops = [y[win].max() for _, _, y, _ in sets[2:]]
    top, low = max(tops), min(tops) - 0.07
    axin = A.zoom_inset(pg, ax, (5722.5, 5727.5), (low - 0.02, top + 0.16), (37, 37, 27, 27),
                        include=[n for n, _, _, _ in sets[2:]])
    # reversible switches as paired translucent arrows in the free band above the curves, one pair per gas
    for xu, xd, lab, c in ((5723.2, 5723.95, "A ↔ A+B", DARK_B), (5725.95, 5726.7, "B ↔ B+A", OS)):
        A.shift_arrow(axin, (xu, top + 0.01), (xu, top + 0.09), color=c, width=0.8)
        A.shift_arrow(axin, (xd, top + 0.09), (xd, top + 0.01), color=c, width=0.8)
        axin.text((xu + xd) / 2, top + 0.105, lab, fontsize=6.0, fontweight="bold", ha="center", va="bottom")
    pg.letter("a", 2, 71)

    # b: offset stack with sloped backgrounds, fitted components and a value per trace
    be = np.linspace(925, 877, 400)
    comps_c = [(916.7, 1.1), (907.5, 2.5), (903.8, 1.2), (901.0, 1.2), (898.4, 1.1), (888.6, 2.5),
               (885.2, 1.2), (882.5, 1.1)]
    ax = pg.ax(82, 12, 45, 54)
    ys, comps, raws, bases, notes = [], [], [], [], []
    for k, r in enumerate([0.09, 0.14, 0.19, 0.23]):
        h = np.array([0.55, 0.22, 0.10 + r, 0.45, 0.62, 0.30, 0.12 + r, 0.70])
        base = np.interp(be, [877, 925], [0.18 - 0.02 * k, 0.02])
        parts = [g(be, c, w, hh) for (c, w), hh in zip(comps_c, h)]
        env = base + np.sum(parts, axis=0)
        cols = [PALE_B if i not in (2, 6) else FE for i in range(len(parts))]
        comps.append([(base + p, cl) for p, cl in zip(parts, cols)])
        ys.append(env)
        raws.append(env + rng.normal(0, 0.012, len(be)))
        bases.append(base)
        notes.append("ratio = %.2f" % r)
    lv = A.stacked(ax, be, ys, ["3.0% M/S", "2.0% M/S", "0.6% M/S", "0.2% M/S"], offset=0.98, baselines=bases,
                   components=comps, raw=raws, notes=notes, colors=[DARK_B] * 4, invert_x=True, label_x=924.5)
    ax.set_ylim(-0.32, lv[0] + 0.9)
    ax.set_xlabel("Binding energy (eV)")
    pg.letter("b", 70, 71)

    # c: oblique stack (staggered in x and y) of patterns across a series
    t2 = np.linspace(20, 80, 900)
    pk = [(28.6, 1.0), (33.1, 0.3), (47.5, 0.55), (56.4, 0.45), (69.4, 0.12), (76.7, 0.2)]
    pats = [sum(g(t2, c + 0.06 * k, 0.28 + 0.05 * k, hh) for c, hh in pk) + rng.normal(0, 0.006, len(t2))
            for k in range(5)]
    ax = pg.ax(143, 12, 37, 54)
    A.stacked(ax, t2, pats, ["600 °C", "500 °C", "400 °C", "300 °C", "fresh"], offset=0.32, dx=2.2,
              colors=[RU, RU, RU, RU, RED], lw=0.7, label_at="end")
    ax.set_xlim(18, 80 + 4 * 2.2 + 14)
    ax.set_xticks([20, 40, 60, 80])
    ax.set_xlabel("2θ (°)")
    pg.letter("c", 133, 71)

    L.audit(pg.fig)
    pg.save(HERE, "AdvancedGallery_D", rerun_args=["d"])


if __name__ == "__main__":
    import sys
    pages = {"a": page_a, "b": page_b, "c": page_c, "d": page_d}
    for key in (sys.argv[1:] or list(pages)):
        pages[key]()
