"""Stage-7 geometry and scientific acceptance; read-only hooks."""
from core import *

DESORB_DZ = 5.0
OO_MIN = 1.45
CH_BOND = 1.4
HH_BOND = 0.9
CO_BOND = 1.6
D_SUPPORT_TOP = 8.297

def ce_summary(sym, mom):
    if mom is None:
        return '—', []
    m = [x for s, x in zip(sym, mom) if s == 'Ce']
    rh = [abs(x) for s, x in zip(sym, mom) if s == 'Rh']
    if not m:
        return ('Rh|m|max %.2f' % max(rh)) if rh else '—', []
    up = sum(1 for x in m if x >= 0.8)
    dn = sum(1 for x in m if x <= -0.8)
    mid = sum(1 for x in m if 0.3 < abs(x) < 0.8)
    if len(m) <= 6:
        signs = ''.join('↑' if x >= 0.8 else '↓' if x <= -0.8 else '0' if abs(x) < 0.3 else '?' for x in m)
        s = 'Ce³⁺ %d %s' % (up + dn, signs)
    else:
        s = 'Ce³⁺ %d（↑%d↓%d）/%d' % (up + dn, up, dn, len(m))
    if mid:
        s += '，中间值 %d' % mid
    return s, m

def structure_flags(name, kind, d, out):
    """Adsorbate / desorption / O2 / H2 flags (report only); appends to `out`. Returns a short note for the row."""
    ini, cur = geom_files(d)
    try:
        sym, p1, flg, cell = readpos(cur)
        p0 = readpos(ini)[1]
    except (IndexError, ValueError):
        return ''
    note = []
    sub = [i for i, s in enumerate(sym) if s not in ('C', 'H')]
    C = [i for i, s in enumerate(sym) if s == 'C']
    H = [i for i, s in enumerate(sym) if s == 'H']
    if C and sub:
        c = C[0]

        def near(p, i):
            return min(dist(cell, p[i], p[j]) for j in sub)
        dC0, dC = near(p0, c), near(p1, c)
        bonded0 = [h for h in H if dist(cell, p0[c], p0[h]) < CH_BOND]
        bonded = [h for h in H if dist(cell, p1[c], p1[h]) < CH_BOND]
        note.append('C–H %d' % len(bonded))
        if kind == 'ch4':
            if len(bonded) < 4:
                out.append('%s: CH₄ 自发解离（C–H 键 4→%d，判据 < %.1f Å）' % (name, len(bonded), CH_BOND))
            if dC > max(4.5, dC0 + 1.5):
                out.append('%s: CH₄ 离开表面（C 到最近表面原子 %.1f→%.1f Å）' % (name, dC0, dC))
        if kind == 'dis':
            if len(bonded) >= 4:
                out.append('%s: CH₃+H 复合成 CH₄（C–H 键 %d）' % (name, len(bonded)))
            elif len(bonded) < 3:
                out.append('%s: CH₃ 继续脱氢（C–H 键 3→%d）' % (name, len(bonded)))
            if dC > max(3.0, dC0 + 0.8):
                out.append('%s: CH₃ 离开表面（C 到最近表面原子 %.1f→%.1f Å）' % (name, dC0, dC))
            for h in [h for h in H if h not in bonded0 and h not in bonded]:
                dH0, dH = near(p0, h), near(p1, h)
                if dH > max(2.5, dH0 + 0.8):
                    out.append('%s: 解离 H%d 离开表面（到最近表面原子 %.1f→%.1f Å）' % (name, h + 1, dH0, dH))
        for a in range(len(H)):
            for b in range(a + 1, len(H)):
                if dist(cell, p1[H[a]], p1[H[b]]) < HH_BOND:
                    out.append('%s: H%d–H%d %.2f Å，形成 H₂' % (name, H[a] + 1, H[b] + 1, dist(cell, p1[H[a]], p1[H[b]])))
        O = [i for i, s in enumerate(sym) if s == 'O']
        co0 = min([dist(cell, p0[c], p0[o]) for o in O] or [9])
        co = min([dist(cell, p1[c], p1[o]) for o in O] or [9])
        if co < CO_BOND <= co0:
            info.append('%s: C–O 成键 %.2f Å（初始 %.2f Å），吸附位变为 O 上（甲氧基类）' % (name, co, co0))
    # Ce/O leaving the surface (carried over from the D3 monitor)
    if 'Rh' in sym:
        ztop = max(zc(cell, p1[i]) for i, s in enumerate(sym) if s == 'Rh')
        far = [(i + 1, s, zc(cell, p1[i]) - ztop) for i, s in enumerate(sym) if s in ('Ce', 'O') and zc(cell, p1[i]) - ztop > DESORB_DZ]
    elif kind == 'sup':
        supp = [i for i in range(len(sym)) if zc(cell, p0[i]) <= D_SUPPORT_TOP]
        ztop = max(zc(cell, p1[i]) for i in supp) if supp else 0
        far = [(i + 1, sym[i], zc(cell, p1[i]) - ztop) for i in range(len(sym)) if i not in supp and zc(cell, p1[i]) - ztop > DESORB_DZ]
    else:
        far = []
    if far:
        out.append('%s: 原子离开表面（%s，高于表面 > %.0f Å），疑似脱附' % (
            name, ', '.join('%s%d +%.1f Å' % (s, i, z) for i, s, z in far[:4]), DESORB_DZ))
    oi = [i for i, s in enumerate(sym) if s == 'O']
    for a in range(len(oi)):
        for b in range(a + 1, len(oi)):
            dd = dist(cell, p1[oi[a]], p1[oi[b]])
            if dd < OO_MIN:
                out.append('%s: O%d–O%d 距离 %.2f Å，疑似形成 O₂' % (name, oi[a] + 1, oi[b] + 1, dd))
                return ', '.join(note)
    return ', '.join(note)

def extra_columns(name, kind, d):
    sym = readpos(os.path.join(d, 'POSCAR'))[0]
    stage = current_stage(d)
    fn = os.path.join(d, 'OUTCAR')
    if stage is None:
        fn = newest(d, 'OUTCAR_stageC_SP*') or newest(d, 'OUTCAR_stageB_relax*') or fn
    return {'Ce 磁矩': ce_summary(sym, moments(outcar_tail(fn), sym))[0]}

def accept_extra(name, kind, d):
    sym = readpos(os.path.join(d, 'POSCAR'))[0]
    fn = (newest(d, 'OUTCAR_stageC_SP*') if kind != 'gas' else newest(d, 'OUTCAR_stageB_relax*'))
    mom = moments(outcar_tail(fn), sym)
    ce, m = ce_summary(sym, mom)
    probs = []
    if any(0.3 < abs(x) < 0.8 for x in m):
        probs.append('Ce 磁矩有中间值（%s）' % ce)
    rh = [abs(x) for s, x in zip(sym, mom or []) if s == 'Rh']
    if rh and max(rh) > 0.3:
        probs.append('Rh 局域磁矩最大 %.2f μB（> 0.3）' % max(rh))
    return probs

def results_rows(state):
    s = state['systems']
    E = {k: s.get(k, {}).get('E0') for k in SYSTEMS}
    eg = E.get('G_CH4')
    out = ['| 体系 | 类型 | E0 (eV) | E − E(ref) − E(CH₄,g) (eV) | 相对本模型最稳 CH₄ 态 (eV) | Fmax_free | Ce 磁矩 | C–H |',
           '|---|---|---|---|---|---|---|---|']
    for k, (jid, kind) in SYSTEMS.items():
        v = s.get(k, {})
        mdl = k[0]
        ref = E.get('%s0_ref' % mdl)
        ch4 = [E[x] for x, (_, kk) in SYSTEMS.items() if x[0] == mdl and kk == 'ch4' and E.get(x) is not None]
        dads = E[k] - ref - eg if kind in ('ch4', 'dis') and None not in (E[k], ref, eg) else None
        drel = E[k] - min(ch4) if kind in ('ch4', 'dis') and ch4 and E[k] is not None else None
        out.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (
            k, kind, fmt(E[k], '%.5f'), fmt(dads, '%+.3f'), fmt(drel, '%+.3f'), fmt(v.get('fmax'), '%.3f'),
            v.get('ce', '—'), v.get('note', '') or '—'))
    out.append('')
    out.append('E0 = energy(sigma->0)：OUTCAR_stageC_SP（ISMEAR 0, SIGMA 0.05, EDIFF 1E-6）；G_CH4 取 OUTCAR_stageB_relax。'
               ' N = %d 个作业全部验收。' % len(SYSTEMS))
    return '\n'.join(out)
