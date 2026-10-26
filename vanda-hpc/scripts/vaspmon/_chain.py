"""Ordered-chain monitor policy, derived from Stage 7; configured by runner.py.

HISTORY -> check (retained from the supplied Stage-7 monitor)
09-10/11 LDIPOL sloshing -> SCF amplitude after 150 steps, last 30, 0.01 eV.
09-11 relaxation NELM hits -> last three ionic steps vs INCAR NELM.
09-12 walltime/watchdog -> PBS used/limit minus 300 seconds and watchdog marker.
09-12 ZBRENT/EDDDAV/segfault -> core fatal marker scan.
09-13 queued counted as running -> PBS job_state, never queue presence alone.
09-15/20/23 PBS system holds -> ATTENTION, no chain-policy qdel.
09-18 fixed forces inflated Fmax -> only atoms with selective flag T.
09-21/23 stale WAVECAR and AFM -> per-Ce signed moments.
09-23 simultaneous quota deaths -> home/scratch gates and 15-minute end window.
09-24 allocation expiry -> silent helper refresh, never print credentials.
09-30 intermediate Ce/Rh moments -> scientific acceptance hooks.
09-30 truncated PBS names -> track PBS IDs and full job-script names.
10-13 desorption/O2 -> scientific geometry hooks, never automatic continuation.
10-19 generated PBS omitted run_stage definition -> split at calls, keep function.
10-21 stale relaxed OUTCAR after resume -> newest stage-tagged OUTCAR.
Stage 7 CH4 dissociation/recombination/H2 -> report geometry and block resume.
"""
from core import *

def running_row(name, kind, st, j, d):
    stt = j.get('job_state')
    wall = j.get('resources_used', {}).get('walltime', '—')
    jid = j['id']
    if stt == 'H' or 'too many failed attempts' in j.get('comment', ''):
        attention.append('%s: PBS %s 被挂起（%s）；监控不 qdel/重投，需用户决定' % (name, jid, j.get('comment', '')[:120]))
        rows.append([name, jid, 'H', '挂起', '—', '—', '—', '—', '—', j.get('comment', '')[:40]])
        return
    if stt != 'R':
        qt = pbs_time(j.get('qtime'))
        waited = (NOW - qt).total_seconds() / 3600 if qt else 0
        if waited > QUEUE_WAIT_H:
            info.append('%s: 已排队 %.0f h（qstat -Qf batch_cpu 看拥堵）' % (name, waited))
        rows.append([name, jid, stt, '排队中', '—', '—', '—', '—', '—', ''])
        return
    stage = current_stage(d) or '?'
    ions, cur = osz(os.path.join(d, 'OSZICAR'))
    a = age_h(os.path.join(d, 'OSZICAR'))
    if a is not None and a > STALL_H and (hms(wall) or 0) >= 3600:
        attention.append('%s: 作业 R 但 OSZICAR 已 %.1f h 未更新（可能卡死）' % (name, a))
    if len(cur) >= OSC_MIN_STEPS:
        amp = max(abs(x[2]) for x in cur[-OSC_WINDOW:])
        if amp >= OSC_AMP:
            attention.append('%s: %s 当前 SCF 已 %d 步，最近 %d 步 |dE| 仍达 %.2g eV，在振荡' % (name, stage, len(cur), OSC_WINDOW, amp))
    try:
        sym, _, flg, _ = readpos(os.path.join(d, 'POSCAR'))
    except (IndexError, ValueError):
        sym, flg = [], []
    oc = outcar_tail(os.path.join(d, 'OUTCAR'))
    ce = extra_columns(name, kind, d).get('Ce 磁矩', '—') if sym else '—'
    fm, note = None, ''
    if stage == STAGES[1]:
        lim = incar_nelm(os.path.join(d, 'INCAR'))
        hit = [n for n, e0, mag, nscf in ions[-3:] if nscf >= lim]
        if hit:
            attention.append('%s: 弛豫第 %s 离子步 SCF 用满 NELM=%d，这些步的受力不可信' % (name, ','.join(map(str, hit)), lim))
        for (n0, e0, m0, _), (n1, e1, m1, _) in zip(ions, ions[1:]):
            if m0 is not None and m1 is not None and abs(m1 - m0) > MAG_JUMP:
                attention.append('%s: 第 %d→%d 离子步总磁矩 %.2f→%.2f μB 跳变（Ce 自旋翻转？）' % (name, n0, n1, m0, m1))
                break
        for (n0, e0, m0, _), (n1, e1, m1, _) in zip(ions, ions[1:]):
            if e1 - e0 > E_RISE:
                attention.append('%s: 第 %d→%d 离子步 E0 升高 %.3f eV' % (name, n0, n1, e1 - e0))
                break
        fm = forces_free(oc, flg) if flg else None
    if stage in (STAGES[1], STAGES[-1]):
        note = structure_flags(name, kind, d, attention)
    e = ions[-1][1] if (stage == STAGES[1] and ions) else (cur[-1][1] if cur else None)
    prog = 'SCF %d' % (cur[-1][0] if cur else 0)
    rows.append([name, jid, 'R %s' % wall, stage, '%d（%s）' % (len(ions), prog) if stage == STAGES[1] else prog,
                 fmt(fm, '%.3f'), fmt(e, '%.4f'), ce, '—', note])


def accept(name, kind, d):
    """(ok, problems, E, Fmax, ce, note) for a finished chain."""
    probs = []
    # newest stage file, so a resumed stage (OUTCAR_stageB_relax_rN, OUTCAR_stageC_SP_rN) is the one judged
    # (2026-10-21: C1 r2 converged in OUTCAR_stageB_relax_r2 but the stale OUTCAR_stageB_relax was read)
    ro = newest(d, 'OUTCAR_' + STAGES[1] + '*') or os.path.join(d, 'OUTCAR_' + STAGES[1])
    so = (newest(d, 'OUTCAR_' + STAGES[-1] + '*') or os.path.join(d, 'OUTCAR_' + STAGES[-1])) if kind != 'gas' else ro
    rtxt, stxt = read(ro), read(so)
    if not rtxt or not stxt:
        return False, ['缺少 %s' % (os.path.basename(ro) if not rtxt else os.path.basename(so))], None, None, '—', ''
    sym, _, flg, _ = readpos(os.path.join(d, 'POSCAR'))
    fm = forces_free(rtxt, flg)
    if STAGE_RULES[1]['accept'] not in rtxt:
        probs.append('弛豫 OUTCAR 无 "reached required accuracy"')
    if kind != 'gas' and STAGE_RULES[-1]['accept'] not in stxt:
        probs.append('单点 OUTCAR 无 "EDIFF is reached"')
    if fm is None or fm > FMAX_ACCEPT:
        probs.append('Fmax_free %s > %.2f eV/Å' % (fmt(fm, '%.3f'), FMAX_ACCEPT))
    fd = fixed_disp(d)
    if fd is not None and fd >= FIX_TOL:
        probs.append('固定原子相对 POSCAR_start 移动 %.2e Å' % fd)
    ce = extra_columns(name, kind, d).get('Ce 磁矩', '—')
    probs.extend(accept_extra(name, kind, d))
    e0 = e_sigma0(stxt)
    if e0 is None:
        probs.append('读不到 energy(sigma->0)')
    flags = []
    note = structure_flags(name, kind, d, flags)
    attention.extend(flags)
    return not probs and not flags, probs, e0, fm, ce, note


def make_resume(name, kind, d, stage, n):
    """Write INCAR_<stage>_r<n> and job_resume_r<n>.pbs for the chain stage -> ... -> stageC_SP."""
    base = dict(zip('ABC', STAGES))[stage]
    tag = '%s_r%d' % (base, n)
    inc = read(os.path.join(d, 'INCAR_' + base))
    wf = os.path.join(d, 'WAVECAR')
    wav = os.path.exists(wf) and os.path.getsize(wf) > 0
    if stage == 'A':
        inc = re.sub(r'^ISTART = \d+', 'ISTART = 1', inc, flags=re.M)
        inc = re.sub(r'^ICHARG = \d+', 'ICHARG = 0', inc, flags=re.M)
    elif stage == 'B':
        inc = re.sub(r'^ISTART = \d+', 'ISTART = %d' % (1 if wav else 0), inc, flags=re.M)
        inc = re.sub(r'^ICHARG = \d+', 'ICHARG = %d' % (1 if wav else 2), inc, flags=re.M)
    else:
        inc = re.sub(r'^ALGO = \w+', 'ALGO = All', inc, flags=re.M)
        inc = re.sub(r'^NELM = \d+', 'NELM = %d' % RESUME_NELM, inc, flags=re.M)
    inc = re.sub(r'\| %s\s*$' % base, '| ' + tag, inc, count=1, flags=re.M)
    write(os.path.join(d, 'INCAR_' + tag), inc)
    chain = [tag] + ([STAGES[1]] if stage == 'A' else []) + \
        ([STAGES[-1]] if stage in ('A', 'B') and kind != 'gas' else [])
    job = read(os.path.join(d, 'job.pbs'))
    # split at the first run_stage *call*, keeping the run_stage () { ... } definition
    # (2026-10-19: splitting at '\nrun_stage ' dropped the definition -> Exit 127 "run_stage: command not found")
    head = re.split(r'\nrun_stage (?!\()', job, 1)[0]
    need = ' '.join('INCAR_' + t for t in chain) + ' POSCAR KPOINTS POTCAR' + (' WAVECAR' if stage != 'B' else '')
    head = re.sub(r'^for f in .*; do$', 'for f in %s; do' % need, head, count=1, flags=re.M)
    head = re.sub(r'^#PBS -N \S+', '#PBS -N %sr%d_%s' % (JOB_PREFIX, n, name[:10]), head, count=1, flags=re.M)
    # D1-D3 (user, 2026-10-17): relax with Gamma-only KPOINTS_relax, final SP with KPOINTS_final (2x2x1)
    split_k = os.path.exists(os.path.join(d, 'KPOINTS_relax')) and os.path.exists(os.path.join(d, 'KPOINTS_final'))
    body = []
    if split_k:
        body.append('cp KPOINTS_%s KPOINTS' % ('final' if stage == 'C' else 'relax'))
    for t in chain:
        if t == STAGES[-1]:
            body.append('cp POSCAR POSCAR_start; cp CONTCAR POSCAR' + ('; cp KPOINTS_final KPOINTS' if split_k else ''))
        relax = t.startswith(STAGES[1])
        body.append('run_stage %s %s %s' % (t, 'LSTOP' if relax else 'LABORT', 'relax' if relax else 'scf'))
    pbs = 'job_resume_r%d.pbs' % n
    write(os.path.join(d, pbs), head + '\n' + '\n'.join(body) + '\necho "end=$(date --iso-8601=seconds) rc=0"\n')
    return pbs, tag


def auto_resume(name, kind, st, d, last, why, fatal, ex):
    """Mechanical resume of a non-fatal stop; returns the new PBS id or None (caller then raises ATTENTION)."""
    if fatal or not last or (ex is not None and int(ex) in (2,)) or (ex is not None and int(ex) < 0):
        return None
    n = st.get('auto_n', 0) + 1
    if n > MAX_AUTO:
        why.append('自动续算已达上限 %d 次' % MAX_AUTO)
        return None
    stage = next((chr(65 + i) for i, s in enumerate(STAGES) if last.startswith(s)), '')
    if stage not in ('A', 'B', 'C'):
        return None
    flags = []
    structure_flags(name, kind, d, flags)
    if flags:
        why.append('结构标记（%s），不自动续算' % '；'.join(flags)[:80])
        return None
    if stage in ('A', 'C') and not os.path.exists(os.path.join(d, 'WAVECAR')):
        why.append('缺 WAVECAR，不自动续算')
        return None
    if BLOCKED:
        if DRY:
            actions.append('%s: would resume r%d from %s with new INCAR/PBS files (same settings)' % (name, n, last))
        return None
    if stage == 'B':
        ions, _ = osz(os.path.join(d, 'OSZICAR'))
        con = os.path.join(d, 'CONTCAR')
        if not ions or not os.path.exists(con) or os.path.getsize(con) == 0:
            why.append('弛豫没有写出离子步/CONTCAR，不自动续算')
            return None
        sh('cp POSCAR POSCAR_before_r%d && cp CONTCAR CONTCAR_before_r%d && cp CONTCAR POSCAR' % (n, n), cwd=d)
    pbs, tag = make_resume(name, kind, d, stage, n)
    new = qsub(pbs, d, name)
    if not new:
        why.append('自动续算 qsub 失败，见需要处理')
        return None
    st.update({'auto_n': n, 'jid': new, 'phase': 'run'})
    for k in ('exit', 'msg', 'walltime_hit', 'end'):
        st.pop(k, None)
    log_action('%s 自动续算 r%d：%s → 从 %s 续（%s），新作业 %s' % (name, n, '；'.join(why), tag, pbs, new))
    return new


def ended(name, kind, st, d):
    jid = st['jid']
    o = newest(d, '*.o%s' % jid) or newest(d, '*.o[0-9]*')
    t = read(o) if o else ''
    h = job_hist(jid)
    if h:
        st['exit'] = h.get('Exit_status')
        used, lim = hms(h.get('resources_used', {}).get('walltime')), hms(h.get('Resource_List', {}).get('walltime'))
        st['walltime_hit'] = used is not None and lim is not None and used >= lim - 300
        st['end'] = h.get('obittime')
    ex = st.get('exit')
    starts = re.findall(r'stage=(\S+) start', t)
    notconv = re.findall(r'stage=(\S+) (SCF|RELAX) NOT converged', t)
    watchdog = 'watchdog_stop' in t
    chain_ok = bool(re.search(r'^end=.* rc=0', t, re.M))
    if chain_ok:
        ok, probs, e0, fm, ce, note = accept(name, kind, d)
        if ok:
            st.update({'phase': 'final', 'E0': e0, 'fmax': fm, 'ce': ce, 'note': note, 'exit': ex})
            log_action('%s 验收通过（E0 %s, Fmax_free %s, %s %s）' % (name, fmt(e0, '%.5f'), fmt(fm, '%.4f'), ce, note))
            rows.append([name, jid, '完成', '已验收', '—', fmt(fm, '%.3f'), fmt(e0, '%.5f'), ce, fmt(ex, '%s'), note])
            return
        msg = '%s: 链正常结束（Exit %s）但验收未过：%s' % (name, ex, '；'.join(probs) or '见结构标记')
        st.update({'phase': 'stopped', 'msg': msg, 'E0': e0, 'fmax': fm, 'ce': ce, 'note': note})
        attention.append(msg)
        rows.append([name, jid, '结束', '验收未过', '—', fmt(fm, '%.3f'), fmt(e0, '%.5f'), ce, fmt(ex, '%s'), note])
        return
    fatal = fatal_markers(d, [o])
    last = starts[-1] if starts else None
    why = []
    if notconv:
        stg, what = notconv[-1]
        why.append('%s %s' % (stg, 'SCF 未收敛（exit 3）' if what == 'SCF' else '弛豫未收敛（exit 4）'))
    if watchdog:
        why.append('看门狗 250200 s 触发 STOPCAR')
    if st.get('walltime_hit'):
        why.append('撞 72 h 墙被杀')
    if fatal:
        why.append('致命错误：' + '；'.join(fatal))
    if ex is not None and int(ex) < 0:
        why.append('PBS Exit %s（系统/节点问题）' % ex)
    if ex is not None and int(ex) == 2 and not last:
        why.append('输入缺失（exit 2）')
    if not o:
        why.append('没有 .o%s 输出文件' % jid)
    if last and not os.path.exists(os.path.join(d, 'OUTCAR')):
        why.append('缺 OUTCAR')
    if not why:
        why.append('非正常结束（Exit %s，最后阶段 %s）' % (ex, last or '启动前'))
    newjid = None if QUOTA_BLOCK else auto_resume(name, kind, st, d, last, why, fatal, ex)
    if newjid:
        rows.append([name, newjid, 'Q', '自动续算 r%d' % st['auto_n'], '—', '—', '—', '—', fmt(ex, '%s'),
                     ('；'.join(why))[:60]])
        return
    if QUOTA_BLOCK:
        why.append('配额超限，暂不自动续算')
    ions, cur = osz(os.path.join(d, 'OSZICAR'))
    msg = '%s: PBS %s 已结束，%s；未自动续算，需要处理' % (name, jid, '；'.join(why))
    st.update({'phase': 'stopped', 'msg': msg})
    attention.append(msg)
    abnormal.append((name, pbs_time(st.get('end'))))
    rows.append([name, jid, '结束', last or '—', str(len(ions)) if ions else '—', '—',
                 fmt(ions[-1][1] if ions else None, '%.4f'), '—', fmt(ex, '%s'), '；'.join(why)[:60]])


def run(state):
    global QUOTA_BLOCK
    qq = quotas()
    for key, lim, label in (('home', HOME_ATTN, 'home'), ('scratch', SCRATCH_ATTN, 'scratch')):
        if key in qq and qq[key][2] >= lim:
            QUOTA_BLOCK = True
            attention.append('%s 配额 %.1f%%（%.1f/%.0f G）超过 %.0f%%，作业可能被一起杀掉（09-23 教训）' % (label, qq[key][2], qq[key][0], qq[key][1], lim))
    al = allocation()
    jobs = queue()
    for name, (jid0, kind) in (SYSTEMS.items() if jobs is not None else []):
        st = state['systems'].setdefault(name, {'phase': 'run', 'jid': jid0})
        d = FOLDERS[name]
        try:
            names = []                                   # job.pbs plus any stageA resume script (2026-10-17: s7r_*)
            for js in ['job.pbs'] + sorted(os.path.basename(x) for x in glob.glob(os.path.join(d, 'job_resume*.pbs'))):
                if os.path.exists(os.path.join(d, js)):
                    nm = re.search(r'^#PBS -N (\S+)', read(os.path.join(d, js)), re.M)
                    if nm:
                        names.append(nm.group(1))
            live = [j for n in names for j in jobs.get(n, []) if j.get('job_state') in ('R', 'Q', 'H', 'W', 'E', 'B', 'S', 'T')]
            if not live:
                live = [j for js in jobs.values() for j in js if j['id'] == st['jid'] and j.get('job_state') not in ('F', 'X')]
            if live:
                j = sorted(live, key=lambda x: int(x['id']))[-1]
                if j['id'] != st['jid']:
                    info.append('%s: 队列中的作业号 %s 与记录 %s 不同（用户重投？），改为跟踪新作业' % (name, j['id'], st['jid']))
                    st.update({'jid': j['id'], 'phase': 'run'})
                    for k in ('exit', 'msg', 'walltime_hit', 'end'):
                        st.pop(k, None)
                running_row(name, kind, st, j, d)
            elif st.get('phase') == 'final':
                rows.append([name, st['jid'], '完成', '已验收', '—', fmt(st.get('fmax'), '%.3f'), fmt(st.get('E0'), '%.5f'),
                             st.get('ce', '—'), fmt(st.get('exit'), '%s'), st.get('note', '')])
            elif st.get('phase') == 'stopped':
                attention.append(st['msg'])
                rows.append([name, st['jid'], '结束', '待用户', '—', fmt(st.get('fmax'), '%.3f'), fmt(st.get('E0'), '%.5f'),
                             st.get('ce', '—'), fmt(st.get('exit'), '%s'), '见需要处理'])
            elif PAUSED:
                rows.append([name, st['jid'], '不在队列', '（PAUSE，未处理）'] + ['—'] * 6)
            else:
                ended(name, kind, st, d)
        except Exception as e:
            attention.append('%s: 监控脚本处理出错 %s: %s' % (name, type(e).__name__, str(e)[:150]))
    ends = sorted((t, s) for s, t in abnormal if t)
    for (t0, s0), (t1, s1) in zip(ends, ends[1:]):
        if (t1 - t0).total_seconds() <= SIMUL_MIN * 60:
            attention.append('%s 与 %s 在 %s 前后 %d 分钟内同时非正常结束，疑似集群/配额事件' % (s0, s1, t0.strftime('%m-%d %H:%M'), SIMUL_MIN))
            break
    if not DRY and not PAUSED and jobs is not None and all(state['systems'].get(k, {}).get('phase') == 'final' for k in SYSTEMS):
        if not state.get('done') or not os.path.exists(RES):
            write(EOUT, ''.join('%s %.8f\n' % (k, state['systems'][k]['E0']) for k in SYSTEMS))
            os.makedirs(os.path.dirname(RES), exist_ok=True)
            write(RES, (RESULT_TITLE + '（%s）\n\n%s\n') % (NOW.strftime('%Y-%m-%d %H:%M'), results_table(state)))
            state['done'] = True
            log_action('%d 个作业全部验收，%s 与 %s 已写出' % (EXPECTED, os.path.basename(EOUT), os.path.relpath(RES, S)))
    return qq, al


