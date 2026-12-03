"""29 October content and placement, preserving the original deck for comparison.

Reads ComputeChem inputs only. All generated files stay in examples/out.
Use slide constructors for new meetings; these low-level placements preserve history.
"""
import json
import os
import sys
from functools import partial
from pathlib import Path
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from deckkit import core as b
from deckkit import Assets, incar, kmesh, m, placeholder

HERE = Path(__file__).resolve().parent
CC = Path(os.environ.get('DECKKIT_COMPUTECHEM', r'D:\OneDrive - National University of Singapore\ComputeChem'))
S7 = CC / 'DynSMSI_stage7_first_CH_cleavage_20261015'
ORIGINAL = S7 / '组会_20261029'
RES, INP = S7 / 'results', S7 / 'inputs'
FIG = RES / 'figures_ms_bonds'
OUTDIR = HERE / 'out'
OUTDIR.mkdir(exist_ok=True)
OUT = OUTDIR / 'group_meeting_Junbo_1029.pptx'
TEMPLATE = CC / 'Rh111_CHx_rev2_20260828/组会_20260901/组会素材_20260901.pptx'
MS = json.loads((FIG / 'manifest.json').read_text(encoding='utf-8'))
EN = json.loads((RES / 'stage7_energies.json').read_text(encoding='utf-8'))
MJ = json.loads((RES / 'muO_DRM_feed_equilibrium.json').read_text(encoding='utf-8'))
D3F = json.loads((CC / 'D3_sensitivity_20261013/D3_frozen.json').read_text(encoding='utf-8'))
SRC = json.loads((ORIGINAL / 'lit/sources.json').read_text(encoding='utf-8'))
assets = Assets(FIG, MS, ORIGINAL, SRC, OUTDIR / '_img')
ms, litpic, state = assets.ms, assets.litpic, assets.state
L0, BW, INK, NAVY = b.L0, b.BW, b.INK, b.NAVY
para, label, pic, notes, title, source = b.para, b.label, b.pic, b.notes, b.title, b.source
# Explicit compatibility option: the historical deck used navy table headers.
table = partial(b.table, legacy_header=True)
C = PP_ALIGN.CENTER

SITE = {  # slide labels of the end states
    "A1_CH4_top": "CH₄*", "A2_CH3top_Hfcc": "CH₃*(Rh top) + H*(fcc)",
    "B1_CH4_Ce": "CH₄* over Ce", "B2_CH4_Os": "CH₄* over O", "B3_CH3Ce_HOs": "CH₃*(Ce) + OH*",
    "B4_CH3Os_HOs": "CH₃O* + OH*",
    "C1_CH4_perimRh": "CH₄* at perimeter Rh", "C2_CH4_Ce": "CH₄* over Ce",
    "C3_CH3perimRh_HOt": "CH₃*(perimeter Rh) + OH*", "C4_CH3perimRh_Hfcc": "CH₃*(perimeter Rh) + H*(Rh)",
    "C5_CH3Ce_HOt": "CH₃*(Ce) + OH*", "C6_CH3farRh_Hfcc": "CH₃*(Rh) + H*(Rh)",
}

def main():
    prs = b.new_deck(TEMPLATE)
    slide = partial(b.add_slide, prs)

    A, B, Cm, D = (EN["models"][k] for k in "ABCD")
    mu_co2 = MJ["CO2_atmosphere"]["dmuO"]
    mu_drm = MJ["dmuO"]
    d3_star = D3F["reduction"]["PBE+U+D3 relaxed"]["layer Ce4O8->Ce4O6"]["dmuO_star"]
    d3_co2 = 0.5 * (mu_co2 - d3_star)                  # Delta G per Ce of Ce4O8 -> Ce4O6 with D3, CO2 feed
    dg = {}
    for line in open(os.path.join(RES, "Fig_dG_850C_two_markers.csv"), encoding="utf-8").read().split("\n")[1:]:
        if line:
            p = line.split(",")
            dg[p[0]] = (float(p[3]), float(p[4]))

    s = slide()
    para(s, [[("Group meeting", "nb")]], Inches(0.3), Inches(1.6), Inches(12.73), size=40, align=C)
    para(s, [[("First C–H cleavage of CH₄ on four models", "n")]], Inches(0.3), Inches(2.5), Inches(12.73), size=30,
         align=C)
    para(s, ["Rh(111), Ce₂O₃ layer/Rh(111), Ce₂O₃ cluster/Rh(111), Ce₂O₃ cluster/CeO₂(111)"],
         Inches(0.3), Inches(3.5), Inches(12.73), size=22, align=C)
    para(s, ["Junbo TONG", "29 October 2026"], Inches(0.3), Inches(4.6), Inches(12.73), size=20, align=C)
    notes(s,
          "This talk follows the plan of 15 October. First, I place both 850 °C experimental atmospheres, pure CO2 "
          "and the CH4 to CO2 one to one feed, on the layer versus cluster free energy diagram. Second, I report the "
          "first C–H cleavage of methane on four models: clean Rh(111), the Ce2O3 layer on Rh(111), the Ce2O3 cluster "
          "on Rh(111), and the new Ce2O3 cluster on CeO2(111). For each model I show the end states, the adsorption "
          "energy and the reaction energy, then the ordinary NEB screening and the CI-NEB refinement.",
          "本次汇报按 10 月 15 日的计划展开。第一，把 850 °C 的两种实验气氛（纯 CO₂ 和 CH₄:CO₂ = 1:1 进料）标在层与团簇的"
          "自由能图上。第二，汇报 CH₄ 在四个模型上的第一步 C–H 断裂：干净 Rh(111)、Ce₂O₃ 层/Rh(111)、Ce₂O₃ 团簇/Rh(111)，"
          "以及新建的 Ce₂O₃ 团簇/CeO₂(111)。每个模型给出初末态结构、吸附能和反应能，然后是普通 NEB 筛选和 CI-NEB 精修。")

    s = slide()
    title(s, "In situ TEM: crystalline Ce₂O₃ bilayer at 800–850 °C")
    f = litpic(s, "tem_p4", L0, Inches(0.85), h=Inches(4.9))
    f.left = int((Inches(13.333) - f.width) / 2)
    para(s, ["The bilayer forms in both CO₂ and CH₄ : CO₂ = 1 : 1 and turns amorphous at 200 °C."],
         L0, f.top + f.height + Inches(0.1), BW, size=18, align=C)
    source(s, SRC["tem_p4"]["reference"] + ".", top=Inches(6.55))
    notes(s,
          "This is page four of the in situ gas-cell TEM report from Zhejiang University. In the dry reforming feed, "
          "CH4 0.5, CO2 0.5 and He 1, a crystalline overlayer two layers thick covers the Rh particle at 800 °C. The "
          "lattice fringe of 0.29 nm matches Ce2O3. On cooling to 200 °C the overlayer becomes amorphous, and on "
          "heating again it recrystallises. In CO2 diluted in He the same bilayer is seen between 800 and 900 °C. "
          "These gas flows are the two atmospheres I use for the oxygen chemical potential later.",
          "这是浙大气氛池原位 TEM 报告第 4 页。在干重整进料（CH₄ 0.5、CO₂ 0.5、He 1）中，800 °C 时 Rh 颗粒表面包覆一层两层厚的"
          "结晶层，0.29 nm 晶格条纹对应 Ce₂O₃。降到 200 °C 包覆层变为无定形，再升温又重新结晶。在 He 稀释的 CO₂ 中，800–900 °C "
          "也是同样的双层。这两种气体流量就是后面计算氧化学势用的两种气氛。")

    s = slide()
    title(s, "In situ TEM: the layer needs oxygen and is Ce₂O₃")
    f = litpic(s, "tem_p5", L0, Inches(0.95), w=Inches(6.6))
    label(s, "850 °C, CH₄ : CO₂ = 1 : 1 → pure CH₄", L0, f.top + f.height + Inches(0.08), width=Inches(6.6), size=16,
          align=C)
    g = litpic(s, "tem_p7", L0 + Inches(6.8), Inches(0.95), w=BW - Inches(6.8))
    label(s, "EELS of the overlayer", g.left, g.top + g.height + Inches(0.08), width=g.width, size=16, align=C)
    para(s, ["In pure CH₄ the bilayer disappears within 7 min. EELS assigns the overlayer to Ce₂O₃."],
         L0, Inches(4.25), BW, size=18)
    source(s, "Gas-cell in situ TEM report, Center of Electron Microscopy, Zhejiang University, 22 Jan 2026, pp. 5 and 7.",
           top=Inches(6.55))
    notes(s,
          "Two more observations from the same report. On the left, at 850 °C the gas is switched from the dry "
          "reforming feed to pure CH4. The outer layer fades within three minutes and the overlayer is gone after "
          "seven minutes, so the layer needs an oxygen source. On the right, EELS on the particle surface differs from "
          "the CeO2 support and is assigned to Ce2O3. This is why the layer and cluster models are built from Ce2O3.",
          "同一报告的另外两个观察。左边，850 °C 下把气体从干重整进料切换成纯 CH₄，外层三分钟内变模糊，七分钟后包覆层完全消失，"
          "说明这一层需要氧源。右边，颗粒表面的 EELS 与 CeO₂ 载体不同，归属为 Ce₂O₃。所以层和团簇模型都用 Ce₂O₃ 构建。")

    s = slide()
    title(s, "Experimental conditions and the four models")
    rows = [["400 °C, H₂", "No SMSI layer", "Contrast"],
            ["850 °C, CO₂", "Crystalline bilayer on Rh", "Marker 1 on the ΔG diagram"],
            ["850 °C, CH₄ : CO₂ = 1 : 1", "Crystalline bilayer on Rh", "Marker 2 on the ΔG diagram"],
            ["850 °C, CH₄", "No SMSI layer", "Contrast"],
            ["EELS", "Overlayer is Ce₂O₃-like", "Ce₂O₃ layer and cluster models"]]
    end = table(s, ["Treatment", "Observation", "Use in this work"], rows, [3.6, 4.4, 4.2], Inches(1.0), row_h=0.48,
                hsize=17, bsize=15)
    rows = [["A", "Rh(111) p(4×4)"], ["B", "Ce₄O₆ layer/Rh(111) p(3×3)"], ["C", "Ce₂O₃ cluster/Rh(111) p(4×4)"],
            ["D", "Ce₂O₃ cluster/CeO₂(111) p(4×4)"]]
    table(s, ["Model", "Structure"], rows, [1.4, 6.0], Inches(end + 0.3), row_h=0.40, hsize=17, bsize=15,
          left=Inches(2.95), width=Inches(7.4))
    source(s, "Gas-cell in situ TEM report, Zhejiang University, 22 Jan 2026, pp. 4–7.",
           top=Inches(6.55))
    notes(s,
          "The table summarises the experimental treatments. A crystalline bilayer forms on Rh only at 850 °C, both "
          "in pure CO2 and in the dry reforming feed with CH4 to CO2 one to one. At 400 °C in H2 and at 850 °C in "
          "pure CH4 no SMSI layer or only a few clusters are seen. EELS identifies the overlayer as Ce2O3-like. The "
          "two 850 °C conditions become the two markers on the next slide. The four models below are used for the "
          "first C–H cleavage. Model D, a Ce2O3 cluster on CeO2(111), is new and tests whether a cluster on the oxide "
          "support activates methane differently from a cluster on Rh.",
          "表中总结了实验处理条件。只有在 850 °C 下 Rh 表面才形成结晶双层，纯 CO₂ 和 CH₄:CO₂ = 1:1 的干重整进料都是如此。"
          "400 °C H₂ 和 850 °C 纯 CH₄ 下没有 SMSI 层，或只有少量团簇。EELS 判定包覆层接近 Ce₂O₃。两个 850 °C 条件就是"
          "下一页图上的两条标记线。下方四个模型用于第一步 C–H 断裂。模型 D（CeO₂(111) 上的 Ce₂O₃ 团簇）是新建的，用来检验"
          "氧化物载体上的团簇与 Rh 上的团簇活化甲烷是否不同。")

    s = slide()
    title(s, "Result 1: layer versus cluster at the two 850 °C atmospheres")
    f = pic(s, os.path.join(RES, "Fig_dG_850C_two_markers.png"), L0, Inches(0.85), h=Inches(5.55))
    x = L0 + f.width + Inches(0.3)
    w = Inches(13.33) - x - Inches(0.35)
    rows = [["Δμₒ (eV)", m(mu_co2), m(mu_drm)],
            ["Ce₄O₆ layer", m(dg["Layer Ce4O6"][0], sign=True), m(dg["Layer Ce4O6"][1], sign=True)],
            ["Ce₄O₇ layer (int. Vₒ)", m(dg["Layer Ce4O7 (interface VO)"][0], sign=True),
             m(dg["Layer Ce4O7 (interface VO)"][1], sign=True)],
            ["Ce₂O₃ cluster", m(dg["Cluster Ce2O3"][0], sign=True), m(dg["Cluster Ce2O3"][1], sign=True)]]
    end = table(s, ["ΔG per Ce (eV)", "CO₂", "CH₄ : CO₂"], rows, [2.3, 1.1, 1.3], Inches(1.0), row_h=0.5, hsize=15,
                bsize=14, left=x, width=w, red={(1, 2)}, bold={(1, 1), (1, 2)})
    para(s, ["The Ce₄O₆ layer is the lowest state under both atmospheres."], x, Inches(end + 0.3), w, size=18,
         height=0.9)
    para(s, ["Feeds of the TEM experiment, 1 bar, gas-phase equilibrium at 850 °C.",
             "CO₂: CO₂ 0.7, He 1.3. CH₄ : CO₂ = 1 : 1: CH₄ 0.5, CO₂ 0.5, He 1."],
         x, Inches(end + 1.45), w, size=14, height=0.9)
    notes(s,
          "This is the free energy diagram from the last meeting, now with the two 850 °C atmospheres of the TEM "
          "experiment. The reference is the Ce4O8 layer, and every line is per Ce with oxygen from a reservoir at "
          "delta mu O. Each marker uses the gas that flows in the experiment, at 1 bar and in gas-phase equilibrium at "
          "850 °C. CO2 with He gives delta mu O = %s eV. The CH4 to CO2 one to one feed with He reacts almost "
          "completely to CO and H2 at this temperature, which gives %s eV. The reduced Ce4O6 layer is the lowest state "
          "at both markers, at %s and %s eV per Ce. In CO2 it sits close to its reduction boundary, and with D3 the "
          "value becomes %s eV. The clusters stay 0.2 to 1.1 eV per Ce above the layer."
          % (m(mu_co2), m(mu_drm), m(dg["Layer Ce4O6"][0], sign=True), m(dg["Layer Ce4O6"][1], sign=True),
             m(d3_co2, sign=True)),
          "这是上次组会的自由能图，现在标上了 TEM 实验的两种 850 °C 气氛。参考态是 Ce₄O₈ 层，每条线都按每个 Ce 计，氧来自化学势为 "
          "Δμₒ 的氧库。每条标记线都用实验中流通的气体，1 bar、850 °C 气相平衡。He 稀释的 CO₂ 给出 Δμₒ = %s eV。CH₄:CO₂ = 1:1 加 "
          "He 的进料在此温度下几乎完全转化为 CO 和 H₂，对应 %s eV。两条标记线处最低的都是还原态 Ce₄O₆ 层，分别为每 Ce %s 和 "
          "%s eV。CO₂ 气氛下它靠近还原边界，加 D3 后为 %s eV。团簇始终比层高每 Ce 0.2–1.1 eV。"
          % (m(mu_co2), m(mu_drm), m(dg["Layer Ce4O6"][0], sign=True), m(dg["Layer Ce4O6"][1], sign=True),
             m(d3_co2, sign=True)))

    s = slide()
    title(s, "Models A–D: clean parents")
    cols = [("A0_ref", "A: Rh(111)", "64 Rh"), ("B0_ref", "B: Ce₄O₆ layer/Rh(111)", "36 Rh, 4 Ce, 6 O"),
            ("C0_ref", "C: Ce₂O₃ cluster/Rh(111)", "64 Rh, 2 Ce, 3 O"),
            ("D", "D: Ce₂O₃ cluster/CeO₂(111)", "50 Ce, 99 O")]
    cw = Inches(3.08)
    for i, (nm, head, comp) in enumerate(cols):
        x = L0 + i * cw
        label(s, head, x, Inches(0.95), width=cw, size=16, align=C)
        if nm in MS:
            t, at = ms(nm, "top")
            fp, af = ms(nm, "front")
            fh = Inches(3.1)
            pic(s, fp, x + int((cw - fh * af) / 2), Inches(1.4), h=fh)
            pic(s, t, x + Inches(0.09), Inches(4.6), w=cw - Inches(0.18))
        else:
            placeholder(s, (x + Inches(0.09), Inches(1.4), cw - Inches(0.18), Inches(4.85)), 'Running\nD1–D3: three Ce₂O₃ starts\non CeO₂(111) p(4×4) 3TL\nThe lowest one becomes D', size=15)
        label(s, comp, x, Inches(6.45), width=cw, size=14, bold=False, align=C)
    b.legend(s, Inches(9.3), Inches(0.25), size=14, only=("Rh", "Ce", "O"), grouped=False)
    notes(s,
          "These are the clean parent structures, all relaxed with the same settings. Model A is the four-layer "
          "Rh(111) p(4 by 4) slab. Model B is the Ce4O6 layer on Rh(111) p(3 by 3), which has a single Ce plane and "
          "four Ce3+ ions. Model C is the lowest Ce2O3 cluster from the cluster study on the p(4 by 4) slab, with two "
          "Ce3+. Model D places a Ce2O3 cluster on a three trilayer CeO2(111) p(4 by 4) slab. The clean CeO2(111) "
          "support is converged. Three starting cluster geometries are still relaxing, and the lowest one will be "
          "the parent of model D.",
          "这些是四个干净母体结构，设置完全相同。模型 A 是四层 Rh(111) p(4×4) 板。模型 B 是 Rh(111) p(3×3) 上的 Ce₄O₆ 层，"
          "只有一个 Ce 平面，含 4 个 Ce³⁺。模型 C 是团簇研究中最低的 Ce₂O₃ 团簇，放在 p(4×4) 板上，含 2 个 Ce³⁺。模型 D 把 "
          "Ce₂O₃ 团簇放在三个三原子层厚的 CeO₂(111) p(4×4) 板上。干净 CeO₂(111) 载体已收敛；三个团簇起始构型还在弛豫，"
          "能量最低者作为模型 D 的母体。")

    s = slide()
    title(s, "INCAR: key parameters")
    rx, sp, gs = (incar(INP / 'A1_CH4_top', 'INCAR_stageB_relax'), incar(INP / 'A1_CH4_top', 'INCAR_stageC_SP'),
                  incar(INP / 'G_CH4', 'INCAR_stageB_relax'))
    u = incar(INP / 'B1_CH4_Ce', 'INCAR_stageB_relax').get("LDAUU", "").split()
    rows = [["ENCUT", rx["ENCUT"] + " eV", sp["ENCUT"] + " eV", gs["ENCUT"] + " eV"],
            ["ISPIN", rx["ISPIN"], sp["ISPIN"], gs["ISPIN"]],
            ["MAGMOM", "Not set", "Not set", "Not set"],
            ["U (LDAUU), Ce 4f", u[1] + " eV" if len(u) > 1 else "—", u[1] + " eV" if len(u) > 1 else "—", "—"],
            ["ISMEAR / SIGMA", "%s / %s" % (rx["ISMEAR"], rx["SIGMA"]), "%s / %s" % (sp["ISMEAR"], sp["SIGMA"]),
             "%s / %s" % (gs["ISMEAR"], gs["SIGMA"])],
            ["EDIFF", rx["EDIFF"], sp["EDIFF"], gs["EDIFF"]],
            ["IBRION / NSW", "%s / %s" % (rx["IBRION"], rx["NSW"]), "%s / %s" % (sp["IBRION"], sp["NSW"]),
             "%s / %s" % (gs["IBRION"], gs["NSW"])],
            ["EDIFFG", rx["EDIFFG"] + " eV Å⁻¹", "—", gs["EDIFFG"] + " eV Å⁻¹"],
            ["k-mesh", "A, C: %s. B: %s. D: %s" % (kmesh(INP / 'A1_CH4_top'), kmesh(INP / 'B1_CH4_Ce'), "Γ"),
             "A, C: %s. B: %s. D: %s" % (kmesh(INP / 'A1_CH4_top'), kmesh(INP / 'B1_CH4_Ce'), "2 × 2 × 1"),
             kmesh(INP / 'G_CH4')]]
    end = table(s, ["Tag", "Relaxation", "Final single point", "CH₄(g)"], rows, [2.6, 3.6, 3.6, 2.4], Inches(0.95),
                row_h=0.48, hsize=17, bsize=14)
    para(s, ["Energies are E₀ of the final single points. CH₄(g): E₀ of the relaxation in a 15 Å box."],
         L0, Inches(end + 0.25), BW, size=16)
    notes(s,
          "This slide gives the key settings, which are the same as in the previous stages. All calculations use "
          "PBE plus U with U equal to 5 eV on Ce 4f, a 450 eV cut-off and spin polarisation, without initial magnetic "
          "moments. Relaxations use first-order Methfessel–Paxton smearing of 0.1 eV and stop at 0.02 eV per "
          "angstrom. The energies come from a final single point with Gaussian smearing of 0.05 eV and a 10⁻⁶ eV "
          "electronic criterion. For the large model D the relaxation uses the Γ point only and the final single "
          "point uses a 2 by 2 by 1 mesh.",
          "这一页给出关键参数，与前几个阶段相同。全部计算用 PBE+U，Ce 4f 的 U = 5 eV，截断能 450 eV，开自旋，不设初始磁矩。"
          "弛豫用一阶 Methfessel–Paxton 展宽 0.1 eV，力收敛到 0.02 eV/Å。能量取自最终单点，高斯展宽 0.05 eV，电子收敛 "
          "10⁻⁶ eV。体系较大的模型 D 弛豫只用 Γ 点，最终单点用 2×2×1 网格。")

    s = slide()
    title(s, "Literature basis: U on Ce 4f and the oxygen chemical potential")
    label(s, "U = 5 eV on Ce 4f", L0, Inches(0.95), width=BW, size=18)
    f = litpic(s, "yu_U", L0, Inches(1.35), w=Inches(8.0))
    source(s, SRC["yu_U"]["reference"] + ".", top=f.top + f.height + Inches(0.05))
    y = f.top + f.height + Inches(0.6)
    label(s, "Δμₒ(T, p) of the gas reservoir", L0, y, width=BW, size=18)
    g = litpic(s, "yu_si_mu", L0, y + Inches(0.4), h=Inches(6.35) - y - Inches(0.4) - Inches(0.1))
    source(s, SRC["yu_si_mu"]["reference"] + ".", top=Inches(6.55))
    notes(s,
          "These are the sources of two settings. The Hubbard U of 5 eV on the Ce 4f states follows Yu and co-workers, "
          "who use the same value for Rh on CeO2. The oxygen chemical potential follows the ab initio thermodynamics "
          "framework in their Supplementary Note, where the surface is in equilibrium with the gas and mu O depends on "
          "temperature and pressure. The temperature dependence and the gas-phase reactions are taken from the "
          "NIST-JANAF tables.",
          "这一页给出两项设定的出处。Ce 4f 的 Hubbard U = 5 eV 沿用 Yu 等人的工作，他们对 Rh/CeO₂ 用了相同的值。氧化学势按照他们"
          "补充材料中的从头算热力学框架：表面与气相平衡，μₒ 随温度和压力变化。温度依赖和气相反应数据取自 NIST-JANAF 表。")

    s = slide()
    title(s, "Literature basis: slab models")
    cw = int((BW - Inches(0.3)) / 2)
    label(s, "A: four-layer Rh(111)", L0, Inches(0.95), width=cw, size=18)
    f = litpic(s, "wang12_model", L0, Inches(1.35), w=cw)
    source(s, "Wang 2012, Section 2.1", top=f.top + f.height + Inches(0.03), width=cw, size=13)
    g = litpic(s, "diaz_model", L0, f.top + f.height + Inches(0.5), w=cw)
    source(s, "Díaz López 2023, Methods", top=g.top + g.height + Inches(0.03), width=cw, size=13)
    x = L0 + cw + Inches(0.3)
    label(s, "D: three O–Ce–O trilayers of CeO₂(111)", x, Inches(0.95), width=cw, size=18)
    h = litpic(s, "lust16_model", x, Inches(1.35), w=cw)
    source(s, "Lustemberg 2016, Models and Computational Details", top=h.top + h.height + Inches(0.03), left=x,
           width=cw, size=13)
    notes(s,
          "These are the sources of the slab models. Wang and co-workers and Díaz López and Comas-Vives both model "
          "Rh(111) with a four-layer slab and fix the bottom layers. Díaz López use a 3 by 3 cell and 15 angstrom of "
          "vacuum. Our model A is the same four-layer slab in a larger p(4 by 4) cell. For the ceria support of model D, "
          "Lustemberg and co-workers model CeO2(111) with nine atomic layers, that is three O–Ce–O trilayers, which is "
          "the thickness used here.",
          "这一页给出板模型的出处。Wang 等人和 Díaz López 等人都用四层板模拟 Rh(111)，并固定底层；Díaz López 用 3×3 晶胞和 15 Å "
          "真空。我们的模型 A 是同样的四层板，但用更大的 p(4×4) 晶胞。模型 D 的氧化铈载体参照 Lustemberg 等人，用九个原子层，即"
          "三个 O–Ce–O 三原子层，与这里的厚度相同。")

    s = slide()
    title(s, "Model A, Rh(111): CH₄* → CH₃* + H*")
    fh, tw = Inches(3.9), Inches(4.0)
    state(s, "A1_CH4_top", L0, Inches(0.9), fh, tw, "IS: " + SITE["A1_CH4_top"])
    state(s, "A2_CH3top_Hfcc", L0 + Inches(6.2), Inches(0.9), fh, tw, "FS: " + SITE["A2_CH3top_Hfcc"])
    rows = [["E_ads(CH₄*)", m(A["E_ads"], sign=True)],
            ["ΔE = E(FS) − E(IS)", m(A["dE"]["A2_CH3top_Hfcc"], sign=True)]]
    end = table(s, ["Energy", "eV"], rows, [3.0, 1.6], Inches(5.35), row_h=0.42, hsize=16, bsize=15,
                left=L0, width=Inches(4.6), red={(1, 1)}, bold={(1, 1)})
    para(s, ["CH₄ is physisorbed on Rh(111). The first C–H cleavage is endothermic by %s eV."
             % m(A["dE"]["A2_CH3top_Hfcc"])], Inches(5.5), Inches(5.45), Inches(7.3), size=18, height=0.9)
    notes(s,
          "On clean Rh(111) methane is only physisorbed. Without dispersion the adsorption energy is %s eV and the "
          "molecule keeps all four C–H bonds at 1.10 angstrom. In the final state the methyl sits on a Rh top site at "
          "2.10 angstrom and the hydrogen in the neighbouring fcc hollow. The first C–H cleavage costs %s eV, which "
          "agrees with the reaction energies reported for Rh(111). This model is the metal reference for the barrier "
          "comparison."
          % (m(A["E_ads"], sign=True), m(A["dE"]["A2_CH3top_Hfcc"], sign=True)),
          "在干净 Rh(111) 上甲烷只是物理吸附。不加色散时吸附能为 %s eV，四个 C–H 键仍为 1.10 Å。末态中甲基在 Rh 顶位，"
          "C–Rh 2.10 Å，氢在相邻 fcc 空位。第一步 C–H 断裂吸热 %s eV，与 Rh(111) 文献的反应能一致。这个模型是势垒比较的"
          "金属参考。" % (m(A["E_ads"], sign=True), m(A["dE"]["A2_CH3top_Hfcc"], sign=True)))

    s = slide()
    title(s, "Literature: CH₄ on Rh(111)")
    f = litpic(s, "wang12_phys", L0, Inches(1.0), w=Inches(6.4))
    g = litpic(s, "wang12_fig11", L0 + Inches(6.7), Inches(0.95), h=Inches(4.6))
    source(s, "Wang 2012, p. 3716 (left) and Fig. 11 (right)", top=g.top + g.height + Inches(0.03),
           left=g.left, width=g.width, size=13)
    rows = [["CH₄ adsorption", "Physisorption", "%s eV" % m(A["E_ads"], sign=True)],
            ["ΔE(CH₃* + H*)", "+11.3 kJ mol⁻¹ (+0.12 eV)", "%s eV" % m(A["dE"]["A2_CH3top_Hfcc"], sign=True)]]
    table(s, ["Rh(111)", "Wang 2012, p(2×2)", "This work, p(4×4)"], rows, [2.3, 2.6, 1.9], Inches(2.4), row_h=0.55,
          hsize=15, bsize=14, left=L0, width=Inches(6.4))
    para(s, ["Both studies find physisorbed CH₄ and an endothermic first C–H cleavage."], L0, Inches(4.4),
         Inches(6.4), size=18, height=0.9)
    notes(s,
          "Our Rh(111) results agree with the literature. Wang and co-workers find methane physisorbed at all four "
          "sites of Rh(111), as we do. Their first C–H cleavage, CH4 to CH3 plus H, is endothermic by 11.3 kJ per mol, "
          "or 0.12 eV, with a barrier of 79.4 kJ per mol. Our reaction energy of %s eV has the same sign. The "
          "difference of about 0.1 eV is within what is expected from their smaller p(2 by 2) cell, which places the "
          "fragments closer to their periodic images."
          % m(A["dE"]["A2_CH3top_Hfcc"], sign=True),
          "我们在 Rh(111) 上的结果与文献一致。Wang 等人发现甲烷在 Rh(111) 四种位点上都是物理吸附，与我们相同。他们的第一步 "
          "C–H 断裂（CH₄ → CH₃ + H）吸热 11.3 kJ/mol，即 0.12 eV，势垒 79.4 kJ/mol。我们的反应能 %s eV 符号相同。约 0.1 eV 的差别"
          "在他们较小的 p(2×2) 晶胞所能解释的范围内，那里碎片离周期镜像更近。" % m(A["dE"]["A2_CH3top_Hfcc"], sign=True))

    s = slide()
    title(s, "Model B, Ce₄O₆ layer/Rh(111): CH₄* → CH₃* + OH*")
    fh, tw = Inches(2.25), Inches(3.55)
    grid = [("B1_CH4_Ce", "IS"), ("B2_CH4_Os", "IS"), ("B3_CH3Ce_HOs", "FS"), ("B4_CH3Os_HOs", "FS")]
    for i, (nm, kind) in enumerate(grid):
        x = L0 + (i % 2) * Inches(6.2)
        y = Inches(0.85) + (i // 2) * Inches(2.75)
        er = B["E_rel"].get(nm)
        head = "%s: %s" % (kind, SITE[nm])
        if er is not None:
            head += ",  " + (("E_ads %s eV" % m(er, sign=True)) if kind == "IS"
                             else ("ΔE %s eV" % m(B["dE"][nm], sign=True)))
        state(s, nm, x, y, fh, tw, head)
    para(s, ["The lowest FS is CH₃O* + OH* on lattice O, %s eV above the lowest CH₄*." % m(B["dE"]["B4_CH3Os_HOs"], sign=True)],
         L0, Inches(6.45), BW, size=18)
    notes(s,
          "On the layer, methane is physisorbed at both starting sites. Over a surface oxygen it binds with %s eV, "
          "slightly more than over Ce with %s eV, so the reaction energies are referred to the oxygen site. Two final "
          "states are converged. With the methyl on Ce and the hydrogen on a lattice oxygen the reaction costs %s eV. "
          "When both fragments bind to lattice oxygen, the methyl forms a methoxy with a C–O bond of 1.43 angstrom, "
          "and the reaction energy drops to %s eV. All four Ce stay Ce3+ in every state. So the layer oxygen, not Ce, "
          "is the site that stabilises the products."
          % (m(B["E_rel"]["B2_CH4_Os"], sign=True), m(B["E_rel"]["B1_CH4_Ce"], sign=True),
             m(B["dE"]["B3_CH3Ce_HOs"], sign=True), m(B["dE"]["B4_CH3Os_HOs"], sign=True)),
          "在层上，甲烷在两个起点都是物理吸附：表面 O 上方吸附能 %s eV，略强于 Ce 上方的 %s eV，所以反应能以 O 位为参考。"
          "已收敛两个末态：甲基在 Ce 上、氢在晶格 O 上时反应能 %s eV；两个碎片都落在晶格 O 上时，甲基与 O 形成甲氧基"
          "（C–O 1.43 Å），反应能降到 %s eV。每个态中 4 个 Ce 都保持 Ce³⁺。稳定产物的是层上的 O，而不是 Ce。"
          % (m(B["E_rel"]["B2_CH4_Os"], sign=True), m(B["E_rel"]["B1_CH4_Ce"], sign=True),
             m(B["dE"]["B3_CH3Ce_HOs"], sign=True), m(B["dE"]["B4_CH3Os_HOs"], sign=True)))

    s = slide()
    title(s, "Literature: lattice O of a ceria overlayer takes CH₃ and H")
    f = litpic(s, "zuo_fig4", L0, Inches(0.95), h=Inches(5.0))
    x = f.left + f.width + Inches(0.4)
    w = Inches(13.33) - x - Inches(0.4)
    para(s, ["CeO₂ on Cu₂O/Cu(111): CH₃ binds an interfacial O and H forms OH."], x, Inches(1.3), w, size=18,
         height=1.2)
    para(s, ["Ce₄O₆ layer on Rh(111), this work: CH₃O* + OH* is the lowest final state (%s eV)."
             % m(B["dE"]["B4_CH3Os_HOs"], sign=True)], x, Inches(2.8), w, size=18, height=1.2)
    source(s, SRC["zuo_fig4"]["reference"] + ".", top=Inches(6.2))
    notes(s,
          "Our layer result has a close precedent. Zuo and co-workers studied an inverse catalyst, ceria nanoparticles "
          "on Cu2O on Cu(111). There, methane dissociates at the interfacial oxygen: the methyl binds to an oxygen of "
          "the oxide and the hydrogen forms a hydroxyl, with a reaction energy of minus 1.23 eV and a barrier of 0.51 "
          "eV. On the Ce4O6 layer we find the same type of product, methoxy plus hydroxyl, as the lowest final state.",
          "我们在层上的结果有相近的先例。Zuo 等人研究了反相催化剂 CeO₂/Cu₂O/Cu(111)。甲烷在界面 O 上解离：甲基与氧化物的 O 成键，"
          "氢形成羟基，反应能 −1.23 eV，势垒 0.51 eV。在 Ce₄O₆ 层上我们得到同类产物（甲氧基加羟基），它是最低的末态。")

    s = slide()
    title(s, "Model C, Ce₂O₃ cluster/Rh(111): CH₄* → CH₃* + H*/OH*")
    fh, tw = Inches(1.95), Inches(3.25)
    grid = [("C1_CH4_perimRh", "IS"), ("C2_CH4_Ce", "IS"), ("C3_CH3perimRh_HOt", "FS"), ("C4_CH3perimRh_Hfcc", "FS"),
            ("C5_CH3Ce_HOt", "FS"), ("C6_CH3farRh_Hfcc", "FS")]
    for i, (nm, kind) in enumerate(grid):
        x = L0 + (i % 3) * Inches(4.15)
        y = Inches(0.85) + (i // 3) * Inches(2.75)
        er = Cm["E_rel"].get(nm)
        head = "%s: %s" % (kind, SITE[nm])
        state(s, nm, x, y, fh, Inches(2.6), head, status="Running")
        if er is not None:
            label(s, ("E_ads %s eV" % m(er, sign=True)) if kind == "IS" else ("ΔE %s eV" % m(Cm["dE"][nm], sign=True)),
                  x, y + Inches(2.33), width=Inches(4.0), size=15, bold=True)
    cfs = {k: v for k, v in Cm["dE"].items() if v is not None}
    c_best = min(cfs, key=cfs.get)
    para(s, ["Lowest FS: %s, ΔE = %s eV relative to the lowest CH₄*."
             % (SITE[c_best], m(cfs[c_best], sign=True))], L0, Inches(6.45), BW, size=18)
    notes(s,
          "On the cluster model methane is again physisorbed. Next to the cluster perimeter it binds with %s eV, a "
          "little more than over Ce with %s eV, which is the strongest adsorption of the three models. Four final states "
          "are converged. The lowest has the methyl on a perimeter Rh atom and the hydrogen on the top oxygen of the "
          "cluster: the reaction energy is %s eV, so the cleavage is exothermic at the perimeter. With the hydrogen on "
          "Rh instead it is %s eV. With the methyl on a Rh top site away from the cluster it is %s eV, and with the "
          "methyl on Ce it is %s eV. Both Ce stay Ce3+."
          % (m(Cm["E_rel"]["C1_CH4_perimRh"], sign=True), m(Cm["E_rel"]["C2_CH4_Ce"], sign=True),
             m(Cm["dE"]["C3_CH3perimRh_HOt"], sign=True), m(Cm["dE"]["C4_CH3perimRh_Hfcc"], sign=True),
             m(Cm["dE"]["C6_CH3farRh_Hfcc"], sign=True), m(Cm["dE"]["C5_CH3Ce_HOt"], sign=True)),
          "在团簇模型上甲烷同样是物理吸附。团簇周界旁吸附能 %s eV，略强于 Ce 上方的 %s eV，是三个模型中最强的。四个末态都已收敛。"
          "最低的是甲基在周界 Rh 上、氢在团簇顶位 O 上，反应能 %s eV，周界上的断裂是放热的；氢改在 Rh 上时为 %s eV；甲基在离团簇"
          "较远的 Rh 顶位时为 %s eV；甲基在 Ce 上时为 %s eV。两个 Ce 都保持 Ce³⁺。"
          % (m(Cm["E_rel"]["C1_CH4_perimRh"], sign=True), m(Cm["E_rel"]["C2_CH4_Ce"], sign=True),
             m(Cm["dE"]["C3_CH3perimRh_HOt"], sign=True), m(Cm["dE"]["C4_CH3perimRh_Hfcc"], sign=True),
             m(Cm["dE"]["C6_CH3farRh_Hfcc"], sign=True), m(Cm["dE"]["C5_CH3Ce_HOt"], sign=True)))

    s = slide()
    title(s, "Model D, Ce₂O₃ cluster/CeO₂(111): CH₄* → CH₃* + OH*")
    dstart = [("D1", "hollow O site, two O down", "Converged", -1187.2721),
              ("D2", "hollow O site, one O down", "Relaxing", -1186.8023),
              ("D3", "gas-phase cluster geometry", "Relaxing", -1188.1878)]
    elow = min(e for *_, e in dstart)
    rows = [[t, g, st, "%.2f" % e, m(e - elow, sign=True)] for t, g, st, e in dstart]
    end = table(s, ["Start", "Cluster placement", "Status", "E, Γ point (eV)", "ΔE (eV)"], rows, [1.2, 4.6, 2.0, 2.2, 1.9],
                Inches(1.0), row_h=0.5, hsize=16, bsize=15)
    para(s, ["All three keep two Ce³⁺ (cluster stays Ce₂O₃). D3 is the lowest so far."], L0, Inches(end + 0.2), BW,
         size=16)
    for i, h in enumerate(["IS: CH₄*", "FS: CH₃* + OH*"]):
        x = L0 + i * Inches(6.15)
        label(s, h, x, Inches(end + 0.75), width=Inches(5.9), size=16)
        placeholder(s, (x, Inches(end + 1.15), Inches(5.9), Inches(1.3)), 'Built on the lowest D parent')
    notes(s,
          "Model D is the new supported cluster. The clean CeO2(111) slab, 48 Ce and 96 O in three trilayers, is "
          "converged with all Ce in the 4+ state. Three Ce2O3 starting placements on it were relaxed at the Γ point. "
          "D1 is converged, at %.2f eV in the Γ-point relaxation. D2 and D3 are in their second relaxation segment. D3, "
          "which starts from the gas-phase cluster geometry, is already %s eV below D1 and %s eV below D2, so it is "
          "the expected parent. All three keep two Ce3+ ions, so the cluster stays Ce2O3 on the support. Once the "
          "parent is final, the adsorbed methane and the methyl plus hydroxyl final states are built on it."
          % (dstart[0][3], m(dstart[0][3] - elow), m(dstart[1][3] - elow)),
          "模型 D 是新建的载体团簇模型。干净 CeO₂(111) 板（三个三原子层，48 Ce、96 O）已收敛，所有 Ce 都是 4+。其上三种 "
          "Ce₂O₃ 摆法用 Γ 点弛豫。D1 已收敛，Γ 点弛豫能量 %.2f eV；D2、D3 在第二段弛豫中。从气相团簇几何出发的 D3 已比 D1 低 %s eV、"
          "比 D2 低 %s eV，预计就是母体。三者都保持两个 Ce³⁺，团簇在载体上仍是 Ce₂O₃。母体确定后在其上建吸附甲烷和甲基加羟基末态。"
          % (dstart[0][3], m(dstart[0][3] - elow), m(dstart[1][3] - elow)))

    s = slide()
    title(s, "First C–H cleavage: end-state energies")

    def v(x, sign=True):
        return m(x, sign=sign) if x is not None else "Running"

    rows = [["A: Rh(111)", v(A["E_ads"]), SITE["A2_CH3top_Hfcc"], v(A["dE"]["A2_CH3top_Hfcc"])],
            ["B: Ce₄O₆ layer/Rh", v(B["E_ads"]), SITE["B4_CH3Os_HOs"], v(B["dE"]["B4_CH3Os_HOs"])],
            ["C: Ce₂O₃ cluster/Rh", v(Cm["E_ads"]), SITE[c_best], v(cfs[c_best])],
            ["D: Ce₂O₃ cluster/CeO₂", "Running", "Running", "Running"]]
    end = table(s, ["Model", "E_ads(CH₄*) (eV)", "Lowest FS", "ΔE (eV)"], rows, [3.3, 2.4, 4.0, 2.0], Inches(1.1),
                row_h=0.6, hsize=17, bsize=15)
    para(s, ["E_ads = E(CH₄*) − E(parent) − E(CH₄, g). ΔE = E(FS) − E(lowest CH₄*)."], L0, Inches(end + 0.3), BW,
         size=16)
    para(s, ["The first C–H cleavage is endothermic on Rh(111) and the layer, and exothermic (%s eV) at the cluster "
             "perimeter." % v(cfs[c_best])], L0, Inches(end + 0.9), BW, size=18)
    notes(s,
          "This table collects the end-state energies. The reaction energy is always referred to the lowest adsorbed "
          "methane of the same model, so no total energies are compared across different cells. Methane is "
          "physisorbed on all three Rh-based models, with adsorption energies between %s and %s eV. The first C–H "
          "cleavage is endothermic on Rh(111) with %s eV and on the layer with %s eV, but exothermic at the cluster "
          "perimeter with %s eV. The products differ. On Rh the fragments stay on the metal, on the layer both go to "
          "lattice oxygen, and at the cluster the methyl sits on a perimeter Rh atom while the hydrogen goes to the "
          "cluster oxygen. Row D follows once its parent is relaxed."
          % (v(A["E_ads"]), v(Cm["E_ads"]), v(A["dE"]["A2_CH3top_Hfcc"]), v(B["dE"]["B4_CH3Os_HOs"]), v(cfs[c_best])),
          "这张表汇总端态能量。反应能都以同一模型中最低的吸附甲烷为参考，不跨晶胞比较总能。甲烷在三个 Rh 基模型上都是物理吸附，"
          "吸附能在 %s 到 %s eV 之间。第一步 C–H 断裂在三者上都吸热：Rh(111) %s eV，层 %s eV，团簇目前 %s eV。产物不同：Rh 上"
          "碎片留在金属上，层上两个碎片都去了晶格 O。团簇这一行要等周界的两个态收敛后才定，D 行等其母体弛豫完成后填入。"
          % (v(A["E_ads"]), v(Cm["E_ads"]), v(A["dE"]["A2_CH3top_Hfcc"]), v(B["dE"]["B4_CH3Os_HOs"]), v(cfs[c_best])))

    s = slide()
    title(s, "Ordinary NEB (LCLIMB = .FALSE.): energy profiles")
    for i, h in enumerate(["A: Rh(111)", "B: Ce₄O₆ layer/Rh", "C: Ce₂O₃ cluster/Rh", "D: Ce₂O₃ cluster/CeO₂"]):
        x = L0 + (i % 2) * Inches(6.2)
        y = Inches(0.9) + (i // 2) * Inches(2.75)
        label(s, h, x, y, width=Inches(6.0), size=16)
        placeholder(s, (x, y + Inches(0.36), Inches(5.9), Inches(2.2)), 'Placeholder\nNEB energy profile, IS → FS')
    notes(s,
          "This slide will show the ordinary NEB energy profiles, one per model, from the lowest adsorbed methane to "
          "the lowest dissociated state. Following the plan, the climbing image is off in this first run. Each "
          "profile is checked for continuity, image spacing, atom motion and spin before any refinement. The highest "
          "image gives only an approximate barrier.",
          "这一页将放普通 NEB 的能量曲线，每个模型一条，从最低的吸附甲烷到最低的解离态。按计划，第一轮不开爬坡像。每条曲线在"
          "精修前先检查连续性、像间距、原子运动和自旋。最高像只给出近似势垒。")

    s = slide()
    title(s, "CI-NEB: first C–H cleavage barriers")
    rows = [[mm, "Placeholder", "Placeholder", "Placeholder"]
            for mm in ["A: Rh(111)", "B: Ce₄O₆ layer/Rh", "C: Ce₂O₃ cluster/Rh", "D: Ce₂O₃ cluster/CeO₂"]]
    end = table(s, ["Model", "Eₐ, ordinary NEB (eV)", "Eₐ, CI-NEB (eV)", "Imaginary mode"], rows,
                [3.3, 3.0, 2.8, 3.1], Inches(1.1), row_h=0.6, hsize=17, bsize=15)
    para(s, ["Placeholder: transition-state structures and the concluding sentence."], L0, Inches(end + 0.4), BW,
         size=18)
    notes(s,
          "This table will separate the three levels of the barrier: the ordinary NEB estimate, the CI-NEB refined "
          "barrier, and the transition state checked by one imaginary mode along the C–H stretch. Only paths that "
          "pass the review of the ordinary NEB go on to CI-NEB.",
          "这张表将分开三个层次的势垒：普通 NEB 估计值、CI-NEB 精修势垒，以及用沿 C–H 伸缩的单一虚频验证的过渡态。只有通过"
          "普通 NEB 审查的路径才进入 CI-NEB。")

    s = slide()
    title(s, "Summary")
    pts = ["1. Under both 850 °C atmospheres the reduced Ce₄O₆ layer is the most stable CeOₓ state on Rh(111).",
           "2. CH₄ is physisorbed on Rh(111), the Ce₄O₆ layer and the Ce₂O₃ cluster (E_ads %s to %s eV)."
           % (v(Cm["E_ads"]), v(A["E_ads"])),
           "3. First C–H cleavage: ΔE = %s eV on Rh(111), %s eV on the layer (CH₃O* + OH* on lattice O)."
           % (v(A["dE"]["A2_CH3top_Hfcc"]), v(B["dE"]["B4_CH3Os_HOs"])),
           "4. At the cluster perimeter the cleavage is exothermic: ΔE = %s eV (CH₃* on Rh + OH* on cluster O)."
           % v(cfs[c_best]),
           "5. Placeholder: NEB and CI-NEB barriers."]
    para(s, pts, L0, Inches(1.1), BW, size=20, spacing=14, height=4.5)
    notes(s,
          "To summarise. First, the reduced Ce4O6 layer is the most stable state under both 850 °C atmospheres, in "
          "line with the bilayer seen in the experiment. Second, methane only physisorbs on the metal, the layer and "
          "the cluster. Third, the first C–H cleavage is endothermic on the metal and on the layer, where the lattice "
          "oxygen takes both fragments. Fourth, at the cluster perimeter it becomes exothermic: the methyl binds to a "
          "perimeter Rh atom and the hydrogen to the cluster oxygen. Point five follows with model D and the barriers.",
          "总结一下。第一，在 850 °C 两种气氛下最稳定的都是还原态 Ce₄O₆ 层，与实验看到的双层一致。第二，甲烷在金属、层和团簇上"
          "都只是物理吸附。第三，第一步 C–H 断裂在金属和层上吸热，层上两个碎片都由晶格 O 接收。第四，在团簇周界上变为放热："
          "甲基落在周界 Rh 上，氢落在团簇 O 上。第五点等模型 D 和势垒算完后补充。")

    s = slide()
    title(s, "Next plan")
    rows = [["1", "Finish the end states of models C and D", "D1–D3, D endpoints"],
            ["2", "Ordinary NEB on the lowest IS/FS pair of each model", "4 paths"],
            ["3", "CI-NEB on the paths that pass the review", "≤ 4 paths"]]
    end = table(s, ["Step", "Calculation", "Scope"], rows, [1.0, 7.0, 4.2], Inches(1.3), row_h=0.75, hsize=18,
                bsize=17)
    para(s, ["PBE+U (U = 5 eV), ENCUT 450 eV, ISPIN 2."], L0, Inches(end + 0.35), BW, size=18)
    notes(s,
          "The next steps follow the plan. First, finish the end states still running: the model D parent and "
          "its end states. Second, run ordinary NEB on the lowest pair of "
          "each model. Third, refine only the paths that pass the review with CI-NEB and check each transition state "
          "with its imaginary mode.",
          "接下来按计划进行。第一，完成还在跑的端态：模型 D 的母体和端态。第二，对每个模型最低的"
          "初末态对跑普通 NEB。第三，只对通过审查的路径用 CI-NEB 精修，并用虚频检查每个过渡态。")

    s = slide()
    title(s, "References")
    refs = ["Gas-cell in situ TEM report, Center of Electron Microscopy, Zhejiang University, 22 Jan 2026.",
            "Z.-K. Yu et al., Nat. Commun. 16, 9072 (2025).",
            "B. Wang, L. Song, R. Zhang, Appl. Surf. Sci. 258, 3714 (2012).",
            "J. A. Díaz López, A. Comas-Vives, Catal. Sci. Technol. 13, 7162 (2023).",
            "P. G. Lustemberg et al., ACS Catal. 6, 8184 (2016).",
            "Z. Zuo et al., J. Am. Chem. Soc. 138, 13810 (2016)."]
    para(s, [[("%d. " % (i + 1), "b"), (r, "")] for i, r in enumerate(refs)], L0, Inches(0.95), BW, size=15, spacing=3)
    notes(s, "Full references for the experiment and the literature shown in this talk.",
          "本次汇报所用实验和文献的完整出处。")

    prs.save(OUT)
    print("saved", OUT, len(prs.slides), "slides")


if __name__ == "__main__":
    main()
