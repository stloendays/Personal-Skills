"""D3 scientific hooks: geometry, bottom-layer acceptance and Stage-4 reference."""
from core import *

def ce_moments(outcar_txt, sym):
    rr = last_complete_block(outcar_txt, 'magnetization (x)', len(sym), 4)
    if not rr:
        return []
    try:
        return [float(rr[i].split()[-1]) for i in range(len(sym)) if sym[i] == 'Ce']
    except ValueError:
        return []


def rh_max_moment(outcar_txt, sym):
    """max |m| over Rh atoms, last LORBIT 11 magnetization block (None if absent)."""
    b = re.findall(r' magnetization \(x\)\n.*?\n-+\n(.*?)\n-+', outcar_txt, re.S)
    if not b:
        return None
    mom = [fnum(r.split()[-1]) for r in b[-1].splitlines()]
    v = [abs(x) for s, x in zip(sym, mom) if s == 'Rh' and x is not None]
    return max(v) if v else None


def spin_label(m):
    if not m:
        return '?'
    up = sum(1 for x in m if x > 0.3)
    dn = sum(1 for x in m if x < -0.3)
    if up == 0 and dn == 0:
        return '无磁（Ce⁴⁺）'
    return 'FM' if (up == 0 or dn == 0) else 'AFM %d↑%d↓' % (max(up, dn), min(up, dn))


def spin_signs(m):
    """per-Ce sign string in POSCAR order: up/down for |m| >= 0.8, 0 for |m| < 0.3, ? in between."""
    return ''.join('↑' if x >= 0.8 else '↓' if x <= -0.8 else '0' if abs(x) < 0.3 else '?' for x in m)


def n_ce3(m):
    return sum(1 for x in m if abs(x) >= 0.8)


def legacy_structure_flags(sysname, d):
    fn = os.path.join(d, 'CONTCAR')
    if not read(fn).strip():
        fn = os.path.join(d, 'POSCAR')
    try:
        sym, pos, flg, cell = readpos(fn)
    except (IndexError, ValueError):
        return
    cart = [[sum(p[k] * cell[k][j] for k in range(3)) for j in range(3)] for p in pos]
    if 'Rh' in sym:
        zrh = max(c[2] for c, s in zip(cart, sym) if s == 'Rh')
        far = [(i + 1, s, c[2] - zrh) for i, (c, s) in enumerate(zip(cart, sym)) if s in ('Ce', 'O') and c[2] - zrh > DESORB_DZ]
        if far:
            attention.append('%s: 原子离开表面（%s，高于顶层 Rh > %.0f Å），疑似脱附' % (
                sysname, ', '.join('%s%d +%.1f Å' % (s, i, z) for i, s, z in far[:4]), DESORB_DZ))
    oi = [i for i, s in enumerate(sym) if s == 'O']
    for a in range(len(oi)):
        for b in range(a + 1, len(oi)):
            f = [pos[oi[a]][k] - pos[oi[b]][k] for k in range(3)]
            f = [x - round(x) for x in f]
            dv = [sum(f[k] * cell[k][j] for k in range(3)) for j in range(3)]
            dd = math.sqrt(sum(x * x for x in dv))
            if dd < OO_MIN:
                attention.append('%s: O%d–O%d 距离 %.2f Å，疑似形成 O₂' % (sysname, oi[a] + 1, oi[b] + 1, dd))
                return


def stage4_ref(sysname):
    """(E0, Ce moments) of the Stage-4 no-D3 final single point (read only)."""
    spd = os.path.join(ORIG, sysname, 'final_sp')
    oc = read(os.path.join(spd, 'OUTCAR_final_sp'))
    try:
        sym = readpos(os.path.join(spd, 'POSCAR'))[0]
    except (IndexError, ValueError):
        sym = readpos(os.path.join(ORIG, sysname, 'CONTCAR'))[0]
    return e_sigma0(oc), ce_moments(oc, sym)


def accept(sysname, d):
    """(ok, desc, E0, Ce moments, Fmax) for a finished relaxation + final SP chain."""
    ro = newest(d, 'OUTCAR_%s*' % RELAX)
    so = newest(d, 'OUTCAR_%s*' % SP)
    if not ro or not so:
        return False, '缺少 %s' % ('弛豫 OUTCAR_%s*' % RELAX if not ro else '单点 OUTCAR_%s*' % SP), None, [], None
    rtxt, stxt = read(ro), read(so)
    sym = readpos(os.path.join(d, 'POSCAR'))[0]
    fm = forces_free(outcar_tail(ro), readpos(os.path.join(d, 'POSCAR'))[2])
    reached = STAGE_RULES[0]['accept'] in rtxt
    scf_ok = STAGE_RULES[1]['accept'] in stxt
    disp, nfix = bottom_rh_disp(os.path.join(ORIG, sysname, 'CONTCAR'), os.path.join(d, 'POSCAR'))
    m = ce_moments(stxt, sym)
    e0 = e_sigma0(stxt)
    rhm = rh_max_moment(stxt, sym)
    n_attn = len(attention)
    ok = reached and scf_ok and fm is not None and fm <= FMAX_ACCEPT and disp < FIX_TOL and e0 is not None and bool(m)
    mid = [x for x in m if 0.3 < abs(x) < 0.8]
    if mid:
        attention.append('%s: Ce 磁矩 %s 有中间值（既不像 Ce4+ 的 0 也不像 Ce3+ 的 1），未验收' % (sysname, ['%.2f' % x for x in m]))
    if rhm is not None and rhm > 0.3:
        attention.append('%s: Rh 局域磁矩最大 %.2f μB（> 0.3），磁性解可疑，未验收' % (sysname, rhm))
    if disp >= FIX_TOL:
        attention.append('%s: 底部两层 Rh（%d 个原子）相对 Stage-4 CONTCAR 移动了 %.2e Å，未验收' % (sysname, nfix, disp))
    e4, m4 = stage4_ref(sysname)
    desc = ('Fmax_free %s, 底两层 Rh 位移 %.1e Å, Ce %s (%s, Ce³⁺ %d %s), E0 %s；Stage-4 无 D3: Ce³⁺ %d %s, E0 %s'
            % (fmt(fm, '%.4f'), disp, ['%.2f' % x for x in m], spin_label(m), n_ce3(m), spin_signs(m), fmt(e0, '%.5f'),
               n_ce3(m4), spin_signs(m4), fmt(e4, '%.5f')))
    if m4 and m and (n_ce3(m4) != n_ce3(m) or spin_signs(m4) != spin_signs(m)):
        info.append('%s: D3 后 Ce³⁺ 个数/自旋 %d %s，Stage-4 无 D3 为 %d %s（如实报告）'
                    % (sysname, n_ce3(m), spin_signs(m), n_ce3(m4), spin_signs(m4)))
    legacy_structure_flags(sysname, d)
    if not reached:
        desc += '；弛豫 OUTCAR 无 "reached required accuracy"'
    if not scf_ok:
        desc += '；单点 OUTCAR 无 "EDIFF is reached"'
    return ok and len(attention) == n_attn, desc, e0, m, fm


def final_spin(st):
    return 'Ce³⁺ %s %s（Stage-4 无 D3：%s %s）' % (st.get('n_ce3', '?'), st.get('signs', ''),
                                              st.get('n_ce3_stage4', '?'), st.get('signs_stage4', ''))


def results_rows(state):
    s = state['systems']
    out = ['| 体系 | E0 PBE+U+D3 重弛豫 (eV) | E0 Stage-4 无 D3 (eV) | 差 (eV) | Ce³⁺ / 自旋 D3 | Ce³⁺ / 自旋 Stage-4 | Fmax_free |',
           '|---|---|---|---|---|---|---|']
    for k, cfg in SYSTEMS.items():
        v = s.get(k, {})
        e, e4 = v.get('E0'), v.get('E0_stage4')
        out.append('| %s | %s | %s | %s | %s %s | %s %s | %s |' % (
            cfg['key'], fmt(e, '%.5f'), fmt(e4, '%.5f'), fmt(None if None in (e, e4) else e - e4, '%+.3f'),
            v.get('n_ce3', '?'), v.get('signs', ''), v.get('n_ce3_stage4', '?'), v.get('signs_stage4', ''),
            fmt(v.get('fmax'), '%.3f')))
    out.append('')
    out.append('E0 = energy(sigma->0) of OUTCAR_final_sp_D3 (ISMEAR 0, SIGMA 0.05, EDIFF 1E-6, IVDW 12)；'
               '写入 %s，本地 analyse_D3_frozen.py 读取。' % EOUT)
    return '\n'.join(out)


def structure_flags(name, kind, d, out):
    global attention
    previous = attention
    attention = out
    legacy_structure_flags(name, d)
    attention = previous
    return ''

def extra_columns(name, kind, d):
    return {}

def accept_extra(name, kind, d):
    disp, count = bottom_rh_disp(os.path.join(ORIG, name, 'CONTCAR'), os.path.join(d, 'POSCAR'))
    return ['底部两层 Rh 位移 %.2e Å（%d 个原子）' % (disp, count)] if disp >= FIX_TOL else []
