"""Segmented-relaxation / final-SP policy ported from D3.

HISTORY -> check (retained from the supplied D3 monitor)
09-10/11 charge sloshing -> SCF tail oscillation threshold.
09-11 NELM in relaxation -> last three ionic-step SCF counts.
09-12 watchdog/walltime and fatal VASP aborts -> history plus fatal markers.
09-15/20/23 system holds -> bounded unchanged resubmission.
09-18 fixed forces -> shared free-atom Fmax parser.
09-21 stale WAVECAR -> checkpoint age vs PBS start and Ce-spin evidence.
09-23 quota deaths -> scratch/home submission gates and simultaneous-death alert.
09-24 allocation expiry -> one silent helper refresh retry.
09-30 truncated PBS name -> exact job.pbs name guard before any operation.
09-30 intermediate Ce/Rh moments -> magnetic acceptance in hooks.
10-13 POSCAR overwritten after relaxation -> bottom-Rh reference from Stage 4.
"""
from core import *
import core

def readpos(fn):
    sym, pos, flg, cell = core.readpos(fn)
    el, cnt = [], []
    for s in sym:
        if not el or s != el[-1]:
            el.append(s)
            cnt.append(0)
        cnt[-1] += 1
    return el, cnt, pos, flg, sym, cell

def osz(d, name='OSZICAR'):
    return core.osz(os.path.join(d, name))

def forces_free(d, outcar='OUTCAR', first=False, poscar='POSCAR'):
    flg = core.readpos(os.path.join(d, poscar))[2]
    txt = core.outcar_tail(os.path.join(d, outcar))
    if first:
        # The first complete block is an explicit legacy D3 option.
        txt = core.read(os.path.join(d, outcar))
        blocks = txt.split('TOTAL-FORCE')
        for block in blocks[1:]:
            value = core.forces_free('TOTAL-FORCE' + block, flg)
            if value is not None:
                return value
        return None
    return core.forces_free(txt, flg)

def scratch_quota():
    return core.quotas().get('scratch')

def bottom_rh_disp(ref_fn, new_fn):
    return core.bottom_rh_disp(ref_fn, new_fn)

def latest_o(d):
    fs = [f for f in glob.glob(os.path.join(d, '*.o*')) if re.search(r'\.o\d+$', f)]
    return max(fs, key=os.path.getmtime) if fs else None


def stages_in(o):
    t = read(o) if o else ''
    return (re.findall(r'stage=(\S+) start', t), re.findall(r'stage=(\S+) end=\S+ rc=0', t),
            re.findall(r'stage=(\S+) (SCF|RELAX) NOT converged', t), bool(re.search(r'^end=.* rc=0', t, re.M)),
            'watchdog_stop' in t)


def running_row(sysname, st, j, d):
    stt = j.get('job_state')
    wall = j.get('resources_used', {}).get('walltime', '—')
    if stt != 'R':
        qt = pbs_time(j.get('qtime'))
        if qt and (NOW - qt).total_seconds() > QUEUE_WAIT_H * 3600:
            info.append('%s: 已排队 %.0f h（qstat -Qf batch_cpu | grep state_count 看拥堵）' % (sysname, (NOW - qt).total_seconds() / 3600))
        rows.append((sysname, j['id'], stt, '排队中', '—', '', ''))
        return
    o = latest_o(d)
    starts = stages_in(o)[0]
    tag = starts[-1] if starts else '?'
    ions, cur = osz(d)
    a = age_h(os.path.join(d, 'OSZICAR'))
    if a is not None and a > STALL_H and (hms(wall) or 0) >= 3600:
        attention.append('%s: 作业 R 但 OSZICAR 已 %.1f h 未更新（可能卡死）' % (sysname, a))
    if len(cur) >= OSC_MIN_STEPS:
        amp = max(abs(x[2]) for x in cur[-OSC_WINDOW:])
        if amp >= OSC_AMP:
            attention.append('%s: %s 当前 SCF 已 %d 步，最近 %d 步 |dE| 仍达 %.2g eV，在振荡' % (sysname, tag, len(cur), OSC_WINDOW, amp))
    relaxing = tag.startswith(RELAX)
    if relaxing and ions:
        lim = incar_nelm(os.path.join(d, 'INCAR'))
        hit = [n for n, e0, mag, nscf in ions[-3:] if nscf >= lim]
        if hit:
            attention.append('%s: 弛豫第 %s 离子步 SCF 用满 NELM=%d，这些步的受力不可信' % (sysname, ','.join(map(str, hit)), lim))
        for (n0, e0, m0, _), (n1, e1, m1, _) in zip(ions, ions[1:]):
            if m0 is not None and m1 is not None and abs(m1 - m0) > MAG_JUMP:
                attention.append('%s: 第 %d→%d 离子步总磁矩 %.2f→%.2f μB 跳变（Ce 自旋翻转？）' % (sysname, n0, n1, m0, m1))
                break
        for (n0, e0, m0, _), (n1, e1, m1, _) in zip(ions, ions[1:]):
            if e1 - e0 > E_RISE:
                attention.append('%s: 第 %d→%d 离子步 E0 升高 %.3f eV' % (sysname, n0, n1, e1 - e0))
                break
        structure_flags(sysname, d)
    if relaxing:
        fm = forces_free(d)
        prog = '%s 离子步 %d（累计 %d）%s' % (tag, len(ions), st.get('ions_done', 0) + len(ions),
                                           '，当前 SCF %d' % cur[-1][0] if cur else '')
        rows.append((sysname, j['id'], 'R %s' % wall, prog, fmt(ions[-1][1] if ions else None),
                     'Fmax_free %s' % fmt(fm, '%.3f'), ''))
    else:
        rows.append((sysname, j['id'], 'R %s' % wall, '%s SCF %d' % (tag, cur[-1][0] if cur else 0),
                     fmt(cur[-1][1] if cur else None), 'dE %s' % (('%.1e' % cur[-1][2]) if len(cur) > 1 else '—'), ''))


def classify_end(d, o):
    m = re.search(r'\.o(\d+)$', o or '')
    h = job_hist(m.group(1)) if m else {}
    used = hms(h.get('resources_used', {}).get('walltime'))
    lim = hms(h.get('Resource_List', {}).get('walltime'))
    return {'id': m.group(1) if m else '?', 'exit': h.get('Exit_status'),
            'walltime': used is not None and lim is not None and used >= lim - 300,
            'start': pbs_time(h.get('stime')), 'end': pbs_time(h.get('obittime')), 'fatal': fatal_markers(d, [o])}


def restart_relax(sysname, st, d, c, how):
    if BLOCKED:
        actions.append('%s: would %s (no files changed)' % (sysname, 'restart_relax'))
        return
    st['seg'] = st.get('seg', 0) + 1
    if st['seg'] > MAX_SEG:
        attention.append('%s: 弛豫已续算 %d 段仍未收敛，停止自动续算（请判断是否换优化器/检查势能面）' % (sysname, st['seg'] - 1))
        return
    ions, _ = osz(d)
    wav = os.path.join(d, 'WAVECAR')
    wtime = datetime.datetime.fromtimestamp(os.path.getmtime(wav)) if os.path.exists(wav) else None
    if c['start'] and (wtime is None or wtime < c['start']):
        attention.append('%s: 上一段（PBS %s）没有写出新的 WAVECAR，续算从旧 WAVECAR 起步，Ce 自旋可能被重置（09-21 I1 教训）；已照常续算'
                         % (sysname, c['id']))
    fm, fm0 = forces_free(d), forces_free(d, first=True)
    if fm is not None and fm0 is not None and fm >= fm0 and len(ions) > 5:
        attention.append('%s: 这一段 %d 个离子步 Fmax_free 没有下降（%.3f → %.3f eV/Å）；已照常续算' % (sysname, len(ions), fm0, fm))
    if not os.path.exists(os.path.join(d, 'POSCAR_orig')):
        shutil.copy(os.path.join(d, 'POSCAR'), os.path.join(d, 'POSCAR_orig'))
    cseg = os.path.join(d, 'CONTCAR_seg%02d' % st['seg'])
    shutil.copy(os.path.join(d, 'CONTCAR'), cseg)
    arch = archive(d, 'seg%02d' % st['seg'], ['OSZICAR', 'OUTCAR', 'XDATCAR', 'vasprun.xml', 'OSZICAR_*', 'OUTCAR_*',
                                             'vasp_*.out', '*.o[0-9]*'])
    shutil.copy(cseg, os.path.join(d, 'POSCAR'))
    rtag = RELAX + '_restart'
    # ISTART 1 / ICHARG 1 are already in INCAR_stageB_relax_D3: the restart INCAR is identical apart from its name
    incar_variant(os.path.join(d, 'INCAR_' + RELAX), os.path.join(d, 'INCAR_' + rtag), {'ISTART': 1, 'ICHARG': 1})
    job_from(d, 'job_restart.pbs', 'run_stage %s LSTOP relax\ncp CONTCAR POSCAR\nrun_stage %s LABORT scf' % (rtag, SP),
             'INCAR_%s INCAR_%s' % (rtag, SP))
    new = qsub('job_restart.pbs', d, sysname)
    st['ions_done'] = st.get('ions_done', 0) + len(ions)
    if new:
        log_action('%s: 弛豫%s（本段 %d 步，E0 %s，Fmax_free %s），归档到 %s，从 CONTCAR/WAVECAR/CHGCAR 续算第 %d 段并接最终单点：%s'
                   % (sysname, how, len(ions), fmt(ions[-1][1] if ions else None, '%.5f'), fmt(fm, '%.3f'),
                      os.path.basename(arch), st['seg'] + 1, new))
        rows.append((sysname, new, 'Q（续算）', '上段 %d 步' % len(ions), fmt(ions[-1][1] if ions else None),
                     'Fmax_free %s' % fmt(fm, '%.3f'), '续算'))


def resume_sp(sysname, st, d, c, why, nelm800=True):
    """SP-only job from the relaxed POSCAR and WAVECAR (written by the relaxation; the SP has LWAVE .FALSE.)."""
    key = 'sp_resume' if nelm800 else 'crash'
    lim = MAX_SP_RESUME if nelm800 else MAX_CRASH
    if BLOCKED:
        actions.append('%s: would %s (no files changed)' % (sysname, 'resume_sp'))
        return
    st[key] = st.get(key, 0) + 1
    if st[key] > lim:
        attention.append('%s: 最终单点第 %d 次未完成（PBS %s, Exit %s, %s），停止自动续算，需诊断'
                         % (sysname, st[key], c['id'], c['exit'], why))
        rows.append((sysname, '—', '停', '最终单点未完成', '—', '', '需诊断'))
        return
    _, cur = osz(d)
    if nelm800 and len(cur) >= OSC_MIN_STEPS and max(abs(x[2]) for x in cur[-OSC_WINDOW:]) >= OSC_AMP:
        attention.append('%s: 最终单点撞 NELM 时 |dE| 仍 ≥ %.0e eV（振荡而非缓慢下降）；已照常续算一次' % (sysname, OSC_AMP))
    arch = archive(d, 'sp_try%d' % st[key], ['OSZICAR', 'OUTCAR', 'vasprun.xml', 'OSZICAR_%s*' % SP, 'OUTCAR_%s*' % SP,
                                            'vasp_%s*.out' % SP, '*.o[0-9]*'])
    tag = SP + ('_r%d' % st[key] if nelm800 else '_c%d' % st[key])
    incar_variant(os.path.join(d, 'INCAR_' + SP), os.path.join(d, 'INCAR_' + tag), {'NELM': 800} if nelm800 else {})
    job_from(d, 'job_sp.pbs', 'run_stage %s LABORT scf' % tag, 'INCAR_' + tag)
    new = qsub('job_sp.pbs', d, sysname)
    if new:
        log_action('%s: 最终单点%s，输出归档到 %s，从弛豫 WAVECAR 只重算单点%s：%s'
                   % (sysname, why, os.path.basename(arch), '（NELM 800）' if nelm800 else '', new))
        rows.append((sysname, new, 'Q（续算）', '最终单点重投', fmt(cur[-1][1]) if cur else '—', '', 'SP 续算'))


def ended(sysname, st, d):
    o = latest_o(d)
    starts, done_st, notconv, chain_ok, watchdog = stages_in(o)
    c = classify_end(d, o)
    if chain_ok:
        ok, desc, e0, m, fm = accept(sysname, d)
        if not ok:
            attention.append('%s: 弛豫+单点已结束但验收未过（%s），未继续' % (sysname, desc))
            rows.append((sysname, '—', '收敛待判', '验收未过', fmt(e0, '%.5f'), 'Fmax_free %s' % fmt(fm, '%.3f'), '需人工'))
            st.update({'phase': 'hold', 'E0': e0})
            return
        e4, m4 = stage4_ref(sysname)
        st.update({'phase': 'final', 'E0': e0, 'ce': m, 'spin': spin_label(m), 'n_ce3': n_ce3(m), 'signs': spin_signs(m),
                   'fmax': fm, 'E0_stage4': e4, 'n_ce3_stage4': n_ce3(m4), 'signs_stage4': spin_signs(m4)})
        log_action('%s 验收通过（%s），E0(final_sp_D3) 为最终值' % (sysname, desc))
        rows.append((sysname, '—', '完成', '已验收', fmt(e0, '%.5f'), final_spin(st), '收下'))
        return
    if BLOCKED:
        if DRY:
            actions.append('%s: would apply segmented continuation to %s (Exit %s, fatal %s)' % (sysname, starts[-1] if starts else 'startup', c['exit'], c['fatal']))
        attention.append('%s: 作业已停止，本次只报告' % sysname)
        rows.append((sysname, c['id'], '停', starts[-1] if starts else '启动前', '—', '', '只报告'))
        return
    if c['fatal']:
        attention.append('%s: PBS %s 以致命错误结束（%s），未自动处理' % (sysname, c['id'], '；'.join(c['fatal'])))
        abnormal.append((sysname, c['end']))
        return
    if not scratch_ok_g[0]:
        attention.append('%s: 需续算但 scratch 配额过高，暂不提交' % sysname)
        return
    last = starts[-1] if starts else None
    if notconv:
        stg, what = notconv[-1]
        if what == 'RELAX' and stg.startswith(RELAX):
            restart_relax(sysname, st, d, c, '看门狗停机' if watchdog else '未收敛（NSW 用完）')
            return
        if what == 'SCF' and stg.startswith(SP):
            resume_sp(sysname, st, d, c, 'SCF 未收敛（%s）' % ('看门狗 LABORT' if watchdog else '撞 NELM'))
            return
        attention.append('%s: %s %s NOT converged（非预期组合），未自动处理' % (sysname, stg, what))
        return
    if (c['walltime'] or watchdog) and last and last.startswith(RELAX):
        restart_relax(sysname, st, d, c, '撞墙被杀')
        return
    abnormal.append((sysname, c['end']))
    if last and last.startswith(SP):
        resume_sp(sysname, st, d, c, '非正常结束（Exit %s）' % c['exit'], nelm800=False)
        return
    st['crash'] = st.get('crash', 0) + 1
    if st['crash'] > MAX_CRASH:
        attention.append('%s: 第 %d 次非正常结束（PBS %s, Exit %s），停止自动重投' % (sysname, st['crash'], c['id'], c['exit']))
        return
    if last and last.startswith(RELAX) and read(os.path.join(d, 'CONTCAR')).strip() and osz(d)[0]:
        restart_relax(sysname, st, d, c, '非正常结束（Exit %s）' % c['exit'])
        return
    arch = archive(d, 'crash', ['OSZICAR', 'OUTCAR', 'vasp_*.out', '*.o[0-9]*'])
    script = 'job_restart.pbs' if os.path.exists(os.path.join(d, 'job_restart.pbs')) else 'job.pbs'
    new = qsub(script, d, sysname)
    if new:
        log_action('%s: 在 %s 非正常结束（Exit %s），部分输出归档到 %s，重投 %s：%s'
                   % (sysname, last or '启动前', c['exit'], os.path.basename(arch), script, new))
        rows.append((sysname, new, 'Q（重投）', '中断后重投', '—', '', 'resubmit'))


def run(state):
    q = scratch_quota()
    home = core.quotas().get('home')
    if home and home[2] >= HOME_ATTN:
        attention.append('home 配额超过 %.0f%%，暂停新提交' % HOME_ATTN)
    allocation()
    scratch_ok_g[0] = not ((q and q[2] >= SCRATCH_ATTN) or (home and home[2] >= HOME_ATTN))
    if not scratch_ok_g[0]:
        attention.append('scratch 配额 %.1f%%（%.1f/%.0f G），暂停新提交' % (q[2], q[0], q[1]))
    jobs = queue()
    paused = PAUSED
    if paused:
        attention.append('monitor/PAUSE 存在：本次只报告，不执行任何操作')
    for sysname, cfg in (SYSTEMS.items() if jobs is not None else []):
        st = state['systems'].setdefault(sysname, {'phase': 'run'})
        d = FOLDERS[sysname]
        try:
            nm = re.search(r'^#PBS -N (\S+)', read(os.path.join(d, 'job.pbs')), re.M)
            if not nm or nm.group(1) != cfg['pbs']:
                attention.append('%s: 监控配置的作业名 %s 与 job.pbs 的 #PBS -N %s 不一致，本体系不做任何操作' % (
                    sysname, cfg['pbs'], nm.group(1) if nm else '（缺失）'))
                continue
            if st.get('phase') == 'final':
                rows.append((sysname, '—', '完成', '最终', fmt(st.get('E0'), '%.5f'), final_spin(st), ''))
                continue
            if st.get('phase') == 'hold':
                rows.append((sysname, '—', '等待人工', '验收未过', fmt(st.get('E0'), '%.5f'), '', ''))
                continue
            js = [j for j in jobs.get(cfg['pbs'], []) if j.get('job_state') in ('R', 'Q', 'H', 'W', 'E', 'B')]
            if js:
                j = js[0]
                if j.get('job_state') == 'H' and not paused and handle_held(sysname, j, st):
                    continue
                running_row(sysname, st, j, d)
            elif paused:
                rows.append((sysname, '—', '不在队列', '（PAUSE，未处理）', '—', '', ''))
            else:
                ended(sysname, st, d)
        except Exception as e:
            attention.append('%s: 监控脚本处理出错 %s: %s' % (sysname, type(e).__name__, str(e)[:150]))
    ends = sorted((t, s) for s, t in abnormal if t)
    for (t0, s0), (t1, s1) in zip(ends, ends[1:]):
        if (t1 - t0).total_seconds() <= SIMUL_MIN * 60:
            attention.append('%s 与 %s 在 %s 前后 %d 分钟内同时非正常结束，疑似集群/配额事件' % (s0, s1, t0.strftime('%m-%d %H:%M'), SIMUL_MIN))
            break
    names = {c['pbs'] for c in SYSTEMS.values()}
    for name, js in (jobs or {}).items():
        for j in js:
            if name not in names and j.get('job_state') not in ('F', 'X'):
                rows.append((name, j['id'], j.get('job_state'), '（非监控对象）', '—', j.get('comment', '')[:40], ''))
    if not DRY and not PAUSED and jobs is not None and all(state['systems'].get(k, {}).get('phase') == 'final' for k in SYSTEMS):
        if not state.get('done') or not os.path.exists(EOUT):
            write(EOUT, ''.join('%s %.8f\n' % (cfg['key'], state['systems'][k]['E0']) for k, cfg in SYSTEMS.items()))
            os.makedirs(os.path.dirname(RES), exist_ok=True)
            write(RES, (RESULT_TITLE + '（%s）\n\n%s\n') % (NOW.strftime('%Y-%m-%d %H:%M'), results_table(state)))
            state['done'] = True
            log_action('%d 个体系全部验收，%s 与 %s 已写出' % (EXPECTED, EOUT, RES))
    return q


scratch_ok_g = [True]
