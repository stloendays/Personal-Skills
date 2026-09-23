#!/usr/bin/env python3
"""DynSMSI round-2 monitor. Runs on the Vanda login node (called every 5 h by monitor_round2.ps1).

Each run applies MONITOR_HANDOFF.md mechanically:
  held job ("too many failed attempts")      -> qdel + resubmit the same script in its dir (max 2 per system)
  relaxation stopped, not converged          -> restart_seg.sh (72 h, from CONTCAR)
  relaxation converged                       -> acceptance -> <sys>_final_sp from the D2_final_sp template -> qsub
  SP stage "SCF NOT converged"               -> resume_if_failed.sh (B2 ALGO=All -> C from WAVECAR)
  SP killed/crashed without markers          -> archive the partial stage, resubmit job.pbs / job_resume.pbs
  SP finished (end=... rc=0)                 -> stage-C E0, Ce moments, spin arrangement
  all three candidates finished              -> dE table vs the 30a layer, DONE
It keeps the 40 G home quota clear (offload_to_scratch.sh). Anything it will not decide goes to ATTENTION, which
makes monitor_round2.ps1 start a headless Claude takeover. The ATTENTION conditions come from the failures seen
in this project so far (see HISTORY below); INFO items are shown but do not start Claude.

HISTORY -> check
  09-10/11  LDIPOL on metal/oxide slab: SCF charge-sloshing, dE 0.1-8 eV for 200+ steps   -> SCF oscillation check
  09-11     spin SCF hit NELM inside a relaxation; later ionic steps meaningless           -> NELM-in-relaxation check
  09-11/15  queues disabled before maintenance; qsub refused                              -> INFO, retried next run
  09-12     watchdog margin < one ionic step: 7 jobs killed at walltime                   -> walltime-kill classification
  09-12     ZBRENT "fatal error in bracketing" abort of CG near the minimum               -> fatal-marker scan, no blind restart
  09-12     restart helper silently did nothing (empty glob under pipefail)               -> every action must yield a job id
  09-13     monitor counted queued jobs as running                                        -> job_state from qstat JSON
  09-15/20/23 PBS "too many failed attempts" system hold (Exit -3/-10)                   -> qdel+qsub, repeat -> ATTENTION
  09-18     "maxF" column included fixed atoms and was misread as not converged          -> free-atom forces only
  09-20/21/23 B2 NELM hits while still descending (30a twice, D2 once)                   -> resume; 2nd B2 hit -> ATTENTION
  09-21     I1 seg1: LSTOP not reached within the 2.5 h margin, PBS walltime kill, no WAVECAR;
            seg2 restarted from the stale stage-1 WAVECAR and the Ce spins went 4 up -> 3 up 1 down
                                                                                         -> stale-WAVECAR + cross-segment spin checks
  09-23     D2 SP total mag ~0 read as "spin collapse"; really AFM 2 up 2 down vs FM relax -> per-Ce spin comparison at SP end
  09-23     home quota 40 G exceeded: all jobs died in the same minute, no VASP error     -> quota gate + simultaneous-death check
  09-23     auto_free chain guards held; compute-node qsub unreliable                    -> no server-side guard jobs
  09-23     scheduled Claude runs hit session / Fable limits; two agents on the same jobs -> handled in the .ps1 (lock, fallback)
"""
import os, re, json, glob, math, shutil, subprocess, datetime, time, traceback

ROOT = os.path.expanduser('~/Rh_CeO2_personal/Dynamic_SMSI_stage2_interfaces_20260910')
R = os.path.join(ROOT, 'round2')
MON = os.path.join(R, 'monitor')
STATE = os.path.join(MON, 'state.json')
SUBLOG = os.path.join(R, 'SUBMISSION_round2.txt')
TEMPLATE_SP = os.path.join(R, 'D2_final_sp')
E_LAYER = -329.31448          # 30a unified SP, stage C E0 (eV)
E_LAYER_RELAX = -329.45481    # 30a relaxation E0 at 400 eV / 4x4x1
REF_SHIFT = E_LAYER - E_LAYER_RELAX   # +0.140 eV basis/k-mesh/LDIPOL shift seen for 30a
SHIFT_TOL = 0.30              # eV; a candidate whose SP-relax shift differs more than this -> ATTENTION
FMAX_ACCEPT = 0.02            # eV/A, free atoms only
CE_MAG_RANGE = (0.8, 1.2)     # |m(Ce)| for Ce3+ acceptance
CE_MAG_LOW = 0.5              # any |m(Ce)| below this in a final SP -> ATTENTION
MAX_NELM_HITS = 2             # B2 NELM hits -> escalate instead of resuming
MAX_CRASH_RESUB = 3           # abnormal-end resubmissions per system -> escalate
MAX_HOLD_RESUB = 2            # system-hold resubmissions per system -> escalate
QUOTA_OFFLOAD, QUOTA_BLOCK = 85.0, 95.0   # % of home quota
STALL_H = 2.0                 # running job whose OSZICAR has not changed for this long
OSC_MIN_STEPS, OSC_WINDOW, OSC_AMP = 150, 30, 1e-2   # SCF oscillation: after 150 steps, |dE| >= 1e-2 in last 30
MAG_JUMP = 1.5                # muB change of total mag between consecutive ionic steps
E_RISE = 0.10                 # eV rise of E0 between consecutive ionic steps
DESORB_DZ = 5.0               # A above the top Rh layer
OO_MIN = 1.45                 # A; shorter O-O distance = O2 formation
QUEUE_WAIT_H = 24
SIMUL_MIN = 15                # abnormal ends of >= 2 systems within this many minutes
CADENCE_H = 5
RELAX_OF = {'D1': 'inputs/D1_two_units', 'D2': 'inputs/D2_two_units', 'I1': 'inputs/I1_compact_island'}
FATAL = [
    (r'No space left on device|Disk quota exceeded', 'home 配额/磁盘写满'),
    (r'ZBRENT: fatal', 'ZBRENT 线搜索致命错误（需换优化器）'),
    (r'Error EDDDAV|EDDDAV: Call to ZHEGV|ZHEGV failed', 'EDDDAV/ZHEGV 对角化失败'),
    (r'Sub-Space-Matrix is not hermitian', '子空间矩阵非厄米'),
    (r'BRMIX: very serious problems', 'BRMIX 电荷混合严重错误'),
    (r'VERY BAD NEWS|internal error in subroutine', 'VASP 内部错误'),
    (r'forrtl: severe|[Ss]egmentation fault|SIGSEGV', '程序崩溃（forrtl/段错误）'),
    (r'BAD TERMINATION|killed by signal', 'MPI 进程被杀'),
    (r'Cannot allocate memory|out of memory|oom-kill', '内存不足'),
]

NOW = datetime.datetime.now()
actions, attention, info, rows, abnormal = [], [], [], [], []

DEFAULT_STATE = {
    'systems': {
        'D1': {'kind': 'sp', 'dir': 'D1_final_sp', 'name': 'r2sp_D1'},
        'D2': {'kind': 'sp', 'dir': 'D2_final_sp', 'name': 'r2sp_D2'},
        'I1': {'kind': 'relax', 'dir': 'inputs/I1_compact_island', 'name': 'r2_I1_compact_island',
               'sp_dir': 'I1_final_sp', 'sp_name': 'r2sp_I1'},
    },
    'nelm_hits': {'D1': 0, 'D2': 1, 'I1': 0},
    'crash_resub': {'D1': 1, 'D2': 1, 'I1': 1},     # 2026-09-23 quota kill already resubmitted once
    'hold_resub': {'D1': 0, 'D2': 0, 'I1': 0},
    'relax_info': {},
    'finished_dirs': [],
    'final': {},
    'done': False,
}


# ---------------------------------------------------------------- helpers
def ts():
    return datetime.datetime.now().isoformat(timespec='seconds')


def sh(cmd, cwd=None, timeout=120):
    try:
        p = subprocess.run(cmd, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           universal_newlines=True, timeout=timeout)
        return p.returncode, p.stdout.strip()
    except subprocess.TimeoutExpired:
        return 124, 'timeout after %d s: %s' % (timeout, cmd)


def read(fn, tail=None):
    try:
        with open(fn, errors='replace') as f:
            if tail:
                f.seek(max(0, os.path.getsize(fn) - tail))
            return f.read()
    except (OSError, TypeError):
        return ''


def write(fn, s):
    with open(fn, 'w') as f:
        f.write(s)


def log_action(msg):
    actions.append(msg)
    with open(SUBLOG, 'a') as f:
        f.write('%s [monitor] %s\n' % (ts(), msg))


def qsub(script, cwd, sysname):
    rc, out = sh('qsub %s' % script, cwd=cwd)
    if rc == 0 and 'stdct' in out:
        return out.split()[0].split('.')[0]
    low = out.lower()
    with open(os.path.join(ROOT, 'PENDING_RESUBMIT.txt'), 'a') as f:
        f.write('%s %s (qsub %s): %s\n' % (ts(), os.path.relpath(cwd, ROOT), script, out[-120:]))
    if any(k in low for k in ('disabled', 'not enabled', 'not accepting', 'queue is closed', 'stopped')):
        info.append('%s: 队列暂不接收作业（%s），多半是维护，下次检查自动重试' % (sysname, out[-120:]))
    elif any(k in low for k in ('project', 'credit', 'allocation', 'amgr', 'budget')):
        attention.append('%s: qsub %s 被拒（%s）；疑似额度会话失效，需用户在可见终端执行 `ssh -tt vanda amgr login`'
                         % (sysname, script, out[-160:]))
    else:
        attention.append('%s: qsub %s 失败（%s）' % (sysname, script, out[-200:]))
    return None


def queue():
    """Job_Name -> list of job dicts (this user's jobs only are visible on Vanda); None if qstat is unusable."""
    rc, out = sh('qstat -f -F json', timeout=60)
    jobs = {}
    try:
        if rc != 0:
            raise ValueError
        for jid, j in json.loads(out).get('Jobs', {}).items():
            j['id'] = jid.split('.')[0]
            jobs.setdefault(j.get('Job_Name'), []).append(j)
    except ValueError:
        attention.append('qstat 不可用或输出无法解析（rc=%s）：%s；本次只报告不操作' % (rc, out[:200]))
        return None
    return jobs


def job_hist(jid):
    rc, out = sh('qstat -xf -F json %s' % jid, timeout=60)
    try:
        return list(json.loads(out)['Jobs'].values())[0]
    except (ValueError, KeyError, IndexError):
        return {}


def hms(s):
    try:
        h, m, x = (int(v) for v in s.split(':'))
        return h * 3600 + m * 60 + x
    except (ValueError, AttributeError):
        return None


def pbs_time(s):
    try:
        return datetime.datetime.strptime(s, '%a %b %d %H:%M:%S %Y')
    except (ValueError, TypeError):
        return None


def home_quota(live=False):
    """(used G, quota G, %). `hpc space` is a cached report refreshed ~hourly; live=True measures with du."""
    rc, out = sh('hpc space', timeout=90)
    m = re.search(r'/home/svu/junbotong\s+([\d.]+)G\s+([\d.]+)G\s+([\d.]+)%', out)
    if not m:
        return None
    used, tot = float(m.group(1)), float(m.group(2))
    if live:
        rc, out = sh('du -sb --apparent-size /home/svu/junbotong 2>/dev/null | tail -1', timeout=1200)
        if rc == 0 and out.split() and out.split()[0].isdigit():
            used = int(out.split()[0]) / 1024 ** 3
    return used, tot, 100 * used / tot


def readpos(fn):
    L = read(fn).split('\n')
    sc = float(L[1].split()[0])
    cell = [[float(x) * sc for x in L[k].split()[:3]] for k in (2, 3, 4)]
    el = L[5].split()
    cnt = [int(x) for x in L[6].split()]
    n = sum(cnt)
    i = 7
    sd = L[i].strip()[:1] in 'sS'
    i += 2 if sd else 1
    pos, flg = [], []
    for k in range(n):
        t = L[i + k].split()
        pos.append([float(x) for x in t[:3]])
        flg.append(t[3:6] if sd else ['T'] * 3)
    sym = [e for e, c in zip(el, cnt) for _ in range(c)]
    return el, cnt, pos, flg, sym, cell


def last_complete_block(txt, key, nlines, skip, first=False):
    """Rows of the last (or first) occurrence of `key` with `nlines` complete rows after `skip` header lines."""
    parts = txt.split(key)[1:]
    for blk in (parts if first else reversed(parts)):
        rr = blk.split('\n')[skip:skip + nlines]
        if len(rr) == nlines and all(len(r.split()) >= 4 for r in rr):
            return rr
    return None


def forces_free(d, first=False):
    try:
        flg, sym = readpos(os.path.join(d, 'POSCAR'))[3:5]
    except (IndexError, ValueError):
        return None
    rr = last_complete_block(read(os.path.join(d, 'OUTCAR')), 'TOTAL-FORCE', len(sym), 2, first)
    if not rr:
        return None
    try:
        F = [[float(x) for x in r.split()[3:6]] for r in rr]
    except ValueError:
        return None
    free = [i for i, f in enumerate(flg) if f[0] == 'T']
    return max(math.sqrt(sum(c * c for c in F[i])) for i in free)


def ce_moments(outcar_txt, sym):
    rr = last_complete_block(outcar_txt, 'magnetization (x)', len(sym), 4)
    if not rr:
        return []
    try:
        return [float(rr[i].split()[-1]) for i in range(len(sym)) if sym[i] == 'Ce']
    except ValueError:
        return []


def spin_label(m):
    if not m:
        return '?'
    up = sum(1 for x in m if x > 0.3)
    dn = sum(1 for x in m if x < -0.3)
    return 'FM' if (up == 0 or dn == 0) else 'AFM %d↑%d↓' % (max(up, dn), min(up, dn))


SCF_RE = re.compile(r'^(?:DAV|RMM|CGA|SDA):\s*(\d+)\s+(\S+)\s+(\S+)')
ION_RE = re.compile(r'^\s*(\d+)\s+F=\s*(\S+)\s+E0=\s*(\S+)\s+d E =\s*(\S+)(?:\s+mag=\s*(\S+))?')


def fnum(s):
    try:
        return float(s)
    except ValueError:
        return float('nan')


def osz(d):
    """(completed ionic steps [(n, E0, mag, nscf)], SCF lines of the ionic step in progress [(n, E, dE)])."""
    ions, cur = [], []
    for l in read(os.path.join(d, 'OSZICAR')).split('\n'):
        m = SCF_RE.match(l)
        if m:
            cur.append((int(m.group(1)), fnum(m.group(2)), fnum(m.group(3))))
            continue
        m = ION_RE.match(l)
        if m:
            ions.append((int(m.group(1)), fnum(m.group(3)), fnum(m.group(5)) if m.group(5) else None, len(cur)))
            cur = []
    return ions, cur


def nelm(d):
    m = re.search(r'^\s*NELM\s*=\s*(\d+)', read(os.path.join(d, 'INCAR')), re.M)
    return int(m.group(1)) if m else 60


def latest_o(d, name):
    fs = [f for f in glob.glob(os.path.join(d, name + '.o*')) if re.search(r'\.o\d+$', f)]
    return max(fs, key=os.path.getmtime) if fs else None


def age_h(fn):
    try:
        return (time.time() - os.path.getmtime(fn)) / 3600
    except OSError:
        return None


def fatal_markers(d, extra=()):
    found = []
    for f in list(glob.glob(os.path.join(d, 'vasp*.out'))) + [x for x in extra if x]:
        if age_h(f) is not None and age_h(f) < 24 * 4:
            t = read(f, tail=200000)
            for pat, what in FATAL:
                if re.search(pat, t) and what not in found:
                    found.append(what)
    return found


def offload(dirs):
    dirs = [os.path.join(R, x) for x in dirs if os.path.isdir(os.path.join(R, x))]
    if not dirs:
        return
    rc, out = sh('./offload_to_scratch.sh ' + ' '.join('"%s"' % x for x in dirs), cwd=ROOT, timeout=3000)
    moved = [l for l in out.split('\n') if l.startswith('moved')]
    if moved:
        log_action('offload_to_scratch: %d 个 WAVECAR/CHG 移到 /scratch/junbotong/home_offload（原位留软链接）' % len(moved))
    for l in out.split('\n'):
        if 'FAILED' in l:
            attention.append(l)


def fmt(x, f='%.4f'):
    return (f % x) if isinstance(x, (int, float)) and not (isinstance(x, float) and math.isnan(x)) else (x or '—')


def e_sigma0(txt):
    v = re.findall(r'energy\(sigma->0\)\s*=\s*(-?[\d.]+)', txt)
    return float(v[-1]) if v else None


def structure_flags(sysname, d):
    """Desorption / O2 formation from the latest CONTCAR (falls back to POSCAR)."""
    fn = os.path.join(d, 'CONTCAR')
    if not read(fn).strip():
        fn = os.path.join(d, 'POSCAR')
    try:
        el, cnt, pos, flg, sym, cell = readpos(fn)
    except (IndexError, ValueError):
        return
    cart = [[sum(p[k] * cell[k][j] for k in range(3)) for j in range(3)] for p in pos]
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


def relax_ref(state, sysname):
    """E0 (400 eV) and spin label of the accepted relaxation feeding this system's SP."""
    if sysname in state['relax_info']:
        return state['relax_info'][sysname]
    d = os.path.join(R, RELAX_OF.get(sysname, ''))
    txt = read(os.path.join(d, 'OUTCAR'))
    if 'reached required accuracy' not in txt:
        return None
    sym = readpos(os.path.join(d, 'POSCAR'))[4]
    v = {'E0': e_sigma0(txt), 'spin': spin_label(ce_moments(txt, sym))}
    state['relax_info'][sysname] = v
    return v


# ---------------------------------------------------------------- per-system handlers
def handle_held(sysname, j, state):
    comment = j.get('comment', '')
    if 'too many failed attempts' not in comment:
        return False
    args = j.get('Submit_arguments', '').split()
    vl = j.get('Variable_List', {})
    wd = vl.get('PBS_O_WORKDIR') if isinstance(vl, dict) else None
    if wd is None:
        m = re.search(r'PBS_O_WORKDIR=([^,]+)', str(vl))
        wd = m.group(1) if m else None
    state['hold_resub'][sysname] = state['hold_resub'].get(sysname, 0) + 1
    if state['hold_resub'][sysname] > MAX_HOLD_RESUB:
        attention.append('%s: PBS %s 第 %d 次被系统挂起（%s）；先查 home 配额和节点，未再重投'
                         % (sysname, j['id'], state['hold_resub'][sysname], comment))
        return True
    sh('qdel %s' % j['id'])
    if len(args) == 1 and args[0].endswith('.pbs') and wd:
        new = qsub(args[0], wd, sysname)
        if new:
            log_action('%s: PBS %s 被系统挂起（%s），qdel 后原样重投 %s → %s' % (sysname, j['id'], comment, args[0], new))
            rows.append((sysname, new, 'Q（重投）', '挂起后重投', '—', '', 'qdel+qsub'))
        return True
    attention.append('%s: PBS %s 被系统挂起，提交参数 "%s" 不是单一脚本，已 qdel，需人工重投' % (sysname, j['id'], ' '.join(args)))
    return True


def running_checks(sysname, cfg, d, ions, cur):
    """ATTENTION conditions for a job in state R (history: sloshing, NELM inside relaxations, spin flips)."""
    if len(cur) >= OSC_MIN_STEPS:
        amp = max(abs(x[2]) for x in cur[-OSC_WINDOW:])
        if amp >= OSC_AMP:
            attention.append('%s: 当前 SCF 已 %d 步，最近 %d 步 |dE| 仍达 %.2g eV，在振荡（历史上是 LDIPOL/混合问题）'
                             % (sysname, len(cur), OSC_WINDOW, amp))
    if cfg['kind'] != 'relax':
        return
    lim = nelm(d)
    hit = [n for n, e0, mag, nscf in ions[-3:] if nscf >= lim]
    if hit:
        attention.append('%s: 弛豫第 %s 离子步 SCF 用满 NELM=%d，这些步的受力不可信' % (sysname, ','.join(map(str, hit)), lim))
    for (n0, e0, m0, _), (n1, e1, m1, _) in zip(ions, ions[1:]):
        if m0 is not None and m1 is not None and abs(m1 - m0) > MAG_JUMP:
            attention.append('%s: 本段第 %d→%d 离子步总磁矩 %.2f→%.2f μB 跳变（Ce 自旋翻转？）' % (sysname, n0, n1, m0, m1))
            break
    segs = sorted(glob.glob(os.path.join(d, 'seg[0-9]*')), key=os.path.getmtime)
    if segs and ions and ions[0][2] is not None:
        prev = osz(segs[-1])[0]
        if prev and prev[-1][2] is not None and abs(ions[0][2] - prev[-1][2]) > MAG_JUMP:
            attention.append('%s: 续算后自旋态改变：%s 末总磁矩 %.2f → 本段首 %.2f μB（09-21 I1 同样情况：上一段被强杀没写 WAVECAR，'
                             '从旧波函数重新起自旋，4↑ 变 3↑1↓）' % (sysname, os.path.basename(segs[-1]), prev[-1][2], ions[0][2]))
    for (n0, e0, m0, _), (n1, e1, m1, _) in zip(ions, ions[1:]):
        if e1 - e0 > E_RISE:
            attention.append('%s: 本段第 %d→%d 离子步 E0 升高 %.3f eV' % (sysname, n0, n1, e1 - e0))
            break
    structure_flags(sysname, d)


def running_row(sysname, cfg, j, d):
    ions, cur = osz(d)
    st = j.get('job_state')
    wall = j.get('resources_used', {}).get('walltime', '—')
    if st != 'R':
        qt = pbs_time(j.get('qtime'))
        if qt and (NOW - qt).total_seconds() > QUEUE_WAIT_H * 3600:
            info.append('%s: 已排队 %.0f h（先看 batch_cpu 拥堵：qstat -Qf batch_cpu | grep state_count）'
                        % (sysname, (NOW - qt).total_seconds() / 3600))
        rows.append((sysname, j['id'], st, '排队中', '—', '', ''))
        return
    a = age_h(os.path.join(d, 'OSZICAR'))
    if a is not None and a > STALL_H and (hms(wall) or 0) >= 3600:
        attention.append('%s: 作业 R 但 OSZICAR 已 %.1f h 未更新（可能卡死）' % (sysname, a))
    running_checks(sysname, cfg, d, ions, cur)
    if cfg['kind'] == 'relax':
        nprev = sum(len(re.findall(r'^\s*\d+\s+F=', read(f), re.M))
                    for f in glob.glob(os.path.join(d, 'seg*', 'OSZICAR')))
        fm = forces_free(d)
        prog = '离子步 %d（累计 %d）' % (len(ions), nprev + len(ions))
        e = ions[-1][1] if ions else None
        extra = 'Fmax_free %s' % fmt(fm, '%.3f')
    else:
        o = latest_o(d, cfg['name'])
        stages = re.findall(r'stage=(\S+) start', read(o)) if o else []
        stage = stages[-1].replace('stage', '') if stages else '?'
        e = cur[-1][1] if cur else None
        prog = '%s SCF %d' % (stage, cur[-1][0] if cur else 0)
        extra = 'dE %s' % (('%.1e' % cur[-1][2]) if len(cur) > 1 else '—')
    rows.append((sysname, j['id'], 'R %s' % wall, prog, fmt(e), extra, ''))


def classify_end(sysname, d, o):
    """Exit status / walltime / fatal markers of the job that produced .o file `o`."""
    m = re.search(r'\.o(\d+)$', o or '')
    h = job_hist(m.group(1)) if m else {}
    ex = h.get('Exit_status')
    used = hms(h.get('resources_used', {}).get('walltime'))
    lim = hms(h.get('Resource_List', {}).get('walltime'))
    walltime = used is not None and lim is not None and used >= lim - 300
    fat = fatal_markers(d, [o])
    return {'id': m.group(1) if m else '?', 'exit': ex, 'walltime': walltime,
            'start': pbs_time(h.get('stime')), 'end': pbs_time(h.get('obittime')), 'fatal': fat}


def build_final_sp(sysname, cfg, d, el, cnt):
    spd = os.path.join(R, cfg['sp_dir'])
    tel, tcnt = readpos(os.path.join(TEMPLATE_SP, 'POSCAR'))[:2]
    if (tel, tcnt) != (el, cnt):
        attention.append('%s: 元素/个数 %s %s 与模板 %s %s 不一致，未建 %s' % (sysname, el, cnt, tel, tcnt, cfg['sp_dir']))
        return None
    os.makedirs(spd)
    shutil.copy(os.path.join(d, 'CONTCAR'), os.path.join(spd, 'POSCAR'))
    incars = [os.path.basename(x) for x in glob.glob(os.path.join(TEMPLATE_SP, 'INCAR_stage*'))
              if re.fullmatch(r'INCAR_stage[A-Za-z0-9]+_[A-Za-z_]+', os.path.basename(x))]
    for f in ['POTCAR', 'KPOINTS', 'job.pbs', 'job_resume.pbs', 'resume_if_failed.sh'] + incars:
        shutil.copy2(os.path.join(TEMPLATE_SP, f), os.path.join(spd, f))
    tname = re.search(r'^#PBS -N (\S+)', read(os.path.join(TEMPLATE_SP, 'job.pbs')), re.M).group(1)
    tsys = tname.replace('r2sp_', '')
    for f in ('job.pbs', 'job_resume.pbs'):
        s = read(os.path.join(spd, f))
        s = re.sub(r'^#PBS -N \S+', '#PBS -N %s' % cfg['sp_name'], s, flags=re.M)
        s = re.sub(r'^#PBS -l walltime=\S+', '#PBS -l walltime=72:00:00', s, flags=re.M)
        s = re.sub(r'-ge \d+ \]', '-ge 250200 ]', s)
        write(os.path.join(spd, f), s)
    for f in glob.glob(os.path.join(spd, 'INCAR_stage*')):
        write(f, read(f).replace('SYSTEM = r2 SP %s ' % tsys, 'SYSTEM = r2 SP %s ' % sysname))
    os.makedirs(os.path.join(R, 'results', 'contcars'), exist_ok=True)
    shutil.copy(os.path.join(d, 'CONTCAR'),
                os.path.join(R, 'results', 'contcars', '%s_CONTCAR' % os.path.basename(d)))
    return spd


def ended_relax(sysname, cfg, d, state, quota_ok):
    txt = read(os.path.join(d, 'OUTCAR'))
    ions, _ = osz(d)
    o = latest_o(d, cfg['name'])
    if 'reached required accuracy' in txt:
        el, cnt, p0, flg, sym, _ = readpos(os.path.join(d, 'POSCAR'))
        p1 = readpos(os.path.join(d, 'CONTCAR'))[2]
        fm = forces_free(d)
        disp = max(max(abs(a - b) for a, b in zip(p0[i], p1[i])) for i in range(len(sym)) if flg[i][0] == 'F')
        m = ce_moments(txt, sym)
        e0 = e_sigma0(txt)
        ok = (fm is not None and fm <= FMAX_ACCEPT and disp < 1e-6 and m
              and all(CE_MAG_RANGE[0] <= abs(x) <= CE_MAG_RANGE[1] for x in m))
        desc = 'Fmax_free %s, 固定原子位移 %.1e, Ce %s (%s), E0(400 eV) %s' % (
            fmt(fm), disp, ['%.2f' % x for x in m], spin_label(m), fmt(e0, '%.5f'))
        n_attn = len(attention)
        structure_flags(sysname, d)
        if not ok or len(attention) > n_attn:
            attention.append('%s: 弛豫报 reached 但验收未过（%s），未建单点' % (sysname, desc))
            rows.append((sysname, '—', '收敛待判', '验收未过', fmt(e0), 'Fmax_free %s' % fmt(fm), '需人工'))
            return
        if os.path.exists(os.path.join(R, cfg['sp_dir'])):
            attention.append('%s: %s 已存在但不在队列中，未覆盖' % (sysname, cfg['sp_dir']))
            return
        if not quota_ok:
            attention.append('%s: 弛豫已验收，但 home 配额过高，暂不建单点' % sysname)
            return
        spd = build_final_sp(sysname, cfg, d, el, cnt)
        if not spd:
            return
        new = qsub('job.pbs', spd, sysname)
        log_action('%s 弛豫验收通过（%s）；建 %s（模板 D2_final_sp，72 h）并提交 A→B2→C：%s'
                   % (sysname, desc, cfg['sp_dir'], new))
        if new:
            state['relax_info'][sysname] = {'E0': e0, 'spin': spin_label(m)}
            state['finished_dirs'].append(cfg['dir'])
            state['systems'][sysname] = {'kind': 'sp', 'dir': cfg['sp_dir'], 'name': cfg['sp_name']}
            state['nelm_hits'][sysname] = 0
            state['crash_resub'][sysname] = 0
            state['hold_resub'][sysname] = 0
            offload([cfg['dir']])
        rows.append((sysname, new or '—', '弛豫已收敛', '单点已提交', fmt(e0), 'Fmax_free %s' % fmt(fm), '建单点'))
        return
    # not converged: watchdog stop, walltime kill, or abnormal end
    watchdog = bool(o) and 'watchdog_requested_stop' in read(o)
    c = classify_end(sysname, d, o)
    if c['fatal']:
        attention.append('%s: 弛豫段 PBS %s 以致命错误结束（%s），未自动续算' % (sysname, c['id'], '；'.join(c['fatal'])))
        abnormal.append((sysname, c['end']))
        return
    if not ions:
        attention.append('%s: 上一段弛豫（PBS %s, Exit %s）没有完成任何离子步就结束了，未自动续算' % (sysname, c['id'], c['exit']))
        return
    how = '看门狗停机' if watchdog else ('撞墙时被 PBS 杀（看门余量不够一个离子步）' if c['walltime'] else '非正常结束 Exit %s' % c['exit'])
    if not watchdog and not c['walltime']:
        abnormal.append((sysname, c['end']))
        state['crash_resub'][sysname] = state['crash_resub'].get(sysname, 0) + 1
        if state['crash_resub'][sysname] > MAX_CRASH_RESUB:
            attention.append('%s: 弛豫第 %d 次非正常结束（PBS %s），停止自动续算' % (sysname, state['crash_resub'][sysname], c['id']))
            return
    if c['walltime'] and not watchdog:
        info.append('%s: PBS %s 撞墙时被杀，CONTCAR 为最后完成的离子步；看门余量可能需加大' % (sysname, c['id']))
    if not quota_ok:
        attention.append('%s: 需续算但 home 配额过高，暂不提交' % sysname)
        return
    wav = os.path.join(d, 'WAVECAR')
    wtime = datetime.datetime.fromtimestamp(os.path.getmtime(wav)) if os.path.exists(wav) else None
    if c['start'] and (wtime is None or wtime < c['start']):
        attention.append('%s: 上一段（PBS %s）没有写出新的 WAVECAR，续算将从 %s 的旧 WAVECAR/CHGCAR 起步，Ce 自旋可能被重置'
                         '（09-21 I1 由此从 4↑ 变成 3↑1↓）；已照常续算，请判断是否把 MAGMOM 设为上一段末各原子磁矩'
                         % (sysname, c['id'], wtime.strftime('%m-%d %H:%M') if wtime else '（无）'))
    fm = forces_free(d)
    fm0 = forces_free(d, first=True)
    if fm is not None and fm0 is not None and fm >= fm0:
        attention.append('%s: 这一段 %d 个离子步 Fmax_free 没有下降（%.3f → %.3f eV/Å）；已照常续算，请判断是否换优化器/检查势能面'
                         % (sysname, len(ions), fm0, fm))
    rc, out = sh('./restart_seg.sh %s' % os.path.relpath(d, ROOT), cwd=ROOT, timeout=600)
    m = re.search(r'restart (\d+)\.stdct', out)
    if m:
        log_action('%s 弛豫%s（本段 %d 步，E0 %.5f，Fmax_free %s）→ restart_seg.sh 72 h：%s'
                   % (sysname, how, len(ions), ions[-1][1], fmt(fm, '%.3f'), m.group(1)))
        rows.append((sysname, m.group(1), 'Q（续算）', '上段 %d 步' % len(ions), fmt(ions[-1][1]),
                     'Fmax_free %s' % fmt(fm, '%.3f'), 'restart_seg'))
    elif 'PENDING_RESUBMIT' in out or 'refused' in out:
        info.append('%s: restart_seg.sh 已准备好续算但 qsub 被拒（队列关闭？），下次检查自动重试' % sysname)
    else:
        attention.append('%s: restart_seg.sh 没有产生新作业号：%s' % (sysname, out[-200:]))


def sp_done_checks(sysname, e0, m, state):
    ref = relax_ref(state, sysname)
    low = [x for x in m if abs(x) < CE_MAG_LOW]
    if low:
        attention.append('%s: 单点 Ce 磁矩 %s，有 Ce 不再是 Ce³⁺（|m| < %.1f）' % (sysname, ['%.2f' % x for x in m], CE_MAG_LOW))
    if ref and ref.get('spin') and ref['spin'] != spin_label(m):
        attention.append('%s: 单点自旋排列 %s 与弛豫 %s 不同；ΔE 比较前需判断是否要在同一自旋态下比较'
                         % (sysname, spin_label(m), ref['spin']))
    if ref and ref.get('E0') is not None and e0 is not None:
        shift = e0 - ref['E0']
        if abs(shift - REF_SHIFT) > SHIFT_TOL:
            attention.append('%s: 单点 − 弛豫能量差 %+.3f eV，与 30a 的 %+.3f eV 相差 > %.1f eV，结果可疑'
                             % (sysname, shift, REF_SHIFT, SHIFT_TOL))


def ended_sp(sysname, cfg, d, state, quota_ok):
    o = latest_o(d, cfg['name'])
    txt = read(o) if o else ''
    if re.search(r'^end=.* rc=0', txt, re.M):
        oc = read(os.path.join(d, 'OUTCAR_stageC_ldipol_final'))
        e0 = e_sigma0(oc)
        sym = readpos(os.path.join(d, 'POSCAR'))[4]
        m = ce_moments(oc, sym)
        mag = re.findall(r'number of electron\s+[\d.]+\s+magnetization\s+(-?[\d.]+)', oc)
        state['final'][sysname] = {'E0': e0, 'ce_mag': m, 'spin': spin_label(m),
                                   'tot_mag': float(mag[-1]) if mag else None, 'dir': cfg['dir']}
        log_action('%s 统一单点完成：stage C E0 = %s eV，Ce %s（%s）'
                   % (sysname, fmt(e0, '%.5f'), ['%.2f' % x for x in m], spin_label(m)))
        sp_done_checks(sysname, e0, m, state)
        state['finished_dirs'].append(cfg['dir'])
        cfg['kind'] = 'done'
        offload([cfg['dir']])
        rows.append((sysname, '—', '完成', 'stage C', fmt(e0, '%.5f'), spin_label(m), '取能量'))
        return
    c = classify_end(sysname, d, o)
    if c['fatal']:
        attention.append('%s: 单点 PBS %s 以致命错误结束（%s），未自动重投' % (sysname, c['id'], '；'.join(c['fatal'])))
        abnormal.append((sysname, c['end']))
        return
    if not quota_ok:
        attention.append('%s: 单点需续算但 home 配额过高，暂不提交' % sysname)
        return
    fail = re.findall(r'stage=(\S+) SCF NOT converged', txt)
    if fail:
        _, cur = osz(d)
        if fail[-1] == 'stageB2_spin_all':
            state['nelm_hits'][sysname] = state['nelm_hits'].get(sysname, 0) + 1
            if state['nelm_hits'][sysname] >= MAX_NELM_HITS:
                attention.append('%s: B2 第 %d 次撞 NELM（末步 E %s, dE %s），按规程不再自动续算，需诊断（问 Fable）' % (
                    sysname, state['nelm_hits'][sysname], fmt(cur[-1][1]) if cur else '?',
                    ('%.1e' % cur[-1][2]) if cur else '?'))
                rows.append((sysname, '—', '停', 'B2 撞 NELM', fmt(cur[-1][1]) if cur else '—', '', '需诊断'))
                return
        if len(cur) >= OSC_MIN_STEPS and max(abs(x[2]) for x in cur[-OSC_WINDOW:]) >= OSC_AMP:
            attention.append('%s: %s 撞 NELM 时 |dE| 仍 ≥ %.0e eV（振荡而非缓慢下降）；已照常续算，请判断混合参数'
                             % (sysname, fail[-1], OSC_AMP))
        rc, out = sh('./resume_if_failed.sh', cwd=d, timeout=300)
        m = re.search(r'(\d+)\.stdct', out)
        if m:
            log_action('%s: %s SCF 未收敛 → resume_if_failed.sh（B2 ALGO=All → C，从 WAVECAR）：%s'
                       % (sysname, fail[-1], m.group(1)))
            rows.append((sysname, m.group(1), 'Q（续算）', fail[-1].replace('stage', '') + ' 撞 NELM', '—', '', 'resume'))
        else:
            attention.append('%s: resume_if_failed.sh 没有产生新作业号：%s' % (sysname, out[-200:]))
        return
    # killed / crashed without markers
    abnormal.append((sysname, c['end']))
    state['crash_resub'][sysname] = state['crash_resub'].get(sysname, 0) + 1
    if state['crash_resub'][sysname] > MAX_CRASH_RESUB:
        attention.append('%s: 单点第 %d 次非正常结束（PBS %s, Exit %s），停止自动重投'
                         % (sysname, state['crash_resub'][sysname], c['id'], c['exit']))
        return
    starts = re.findall(r'stage=(\S+) start', txt)
    done_st = re.findall(r'stage=(\S+) end=\S+ rc=0', txt)
    first = starts[0] if starts else 'stageA_nospin'
    script = 'job.pbs' if (first == 'stageA_nospin' and 'stageA_nospin' not in done_st) else 'job_resume.pbs'
    cur_st = starts[-1] if starts else '?'
    arch = os.path.join(d, 'crash_%s' % NOW.strftime('%Y%m%d_%H%M'))
    os.makedirs(arch, exist_ok=True)
    for f in ['OSZICAR', 'OUTCAR', 'vasp_%s.out' % cur_st] + ([os.path.basename(o)] if o else []):
        if os.path.exists(os.path.join(d, f)):
            shutil.move(os.path.join(d, f), os.path.join(arch, f))
    new = qsub(script, d, sysname)
    how = '撞墙时被杀' if c['walltime'] else '非正常结束（Exit %s）' % c['exit']
    log_action('%s: 单点在 %s %s，部分输出归档到 %s，重投 %s：%s'
               % (sysname, cur_st, how, os.path.basename(arch), script, new))
    rows.append((sysname, new or '—', 'Q（重投）', cur_st.replace('stage', '') + ' 中断', '—', '', 'resubmit'))


def de_table(state):
    fin = state['final']
    lo = min([v['E0'] for v in fin.values()] + [E_LAYER])
    lines = ['| 形貌 | stage-C E₀ (eV) | ΔE = E(30a) − E (eV) | 相对最低 (eV) | Ce 自旋 |',
             '|---|---|---|---|---|',
             '| 30a 连续层（参比） | %.5f | 0 | %+.3f | — |' % (E_LAYER, E_LAYER - lo)]
    for k in sorted(fin, key=lambda k: fin[k]['E0']):
        v = fin[k]
        lines.append('| %s | %.5f | %+.3f | %+.3f | %s |' % (k, v['E0'], E_LAYER - v['E0'], v['E0'] - lo, v['spin']))
    return '\n'.join(lines)


# ---------------------------------------------------------------- main
def run(state):
    q = home_quota()
    if q and q[2] >= QUOTA_OFFLOAD:
        if state['finished_dirs']:
            offload(sorted(set(state['finished_dirs'])))
        q = home_quota(live=True) or q
    quota_ok = not (q and q[2] >= QUOTA_BLOCK)
    if not quota_ok:
        attention.append('home 配额 %.1f%%（%.2f/%.0f G），暂停一切新提交；需清理或把计算目录迁到 /scratch'
                         % (q[2], q[0], q[1]))
    jobs = queue()
    paused = os.path.exists(os.path.join(MON, 'PAUSE'))
    if paused:
        attention.append('monitor/PAUSE 存在：本次只报告，不执行任何操作')
    for sysname, cfg in (list(state['systems'].items()) if jobs is not None else []):
        try:
            if cfg['kind'] == 'done':
                v = state['final'].get(sysname, {})
                rows.append((sysname, '—', '完成', 'stage C', fmt(v.get('E0'), '%.5f'), v.get('spin', ''), ''))
                continue
            d = os.path.join(R, cfg['dir'])
            js = [j for j in jobs.get(cfg['name'], []) if j.get('job_state') in ('R', 'Q', 'H', 'W', 'E', 'B')]
            if js:
                j = js[0]
                if j.get('job_state') == 'H' and not paused and handle_held(sysname, j, state):
                    continue
                running_row(sysname, cfg, j, d)
            elif paused:
                rows.append((sysname, '—', '不在队列', '（PAUSE，未处理）', '—', '', ''))
            elif cfg['kind'] == 'relax':
                ended_relax(sysname, cfg, d, state, quota_ok)
            else:
                ended_sp(sysname, cfg, d, state, quota_ok)
        except Exception as e:
            attention.append('%s: 监控脚本处理出错 %s: %s' % (sysname, type(e).__name__, str(e)[:150]))
    ends = sorted((t, s) for s, t in abnormal if t)
    for (t0, s0), (t1, s1) in zip(ends, ends[1:]):
        if (t1 - t0).total_seconds() <= SIMUL_MIN * 60:
            attention.append('%s 与 %s 在 %s 前后 %d 分钟内同时非正常结束，疑似集群/配额事件（先查 hpc space 与 '
                             '/home/svu/vanda/quotas/junbotong.home.txt 的 Hard Last Exceeded）'
                             % (s0, s1, t0.strftime('%m-%d %H:%M'), SIMUL_MIN))
            break
    tracked = {c['name'] for c in state['systems'].values()}
    for name, js in (jobs or {}).items():
        for j in js:
            if name not in tracked and j.get('job_state') not in ('F', 'X'):
                rows.append((name, j['id'], j.get('job_state'), '（非监控对象）', '—', j.get('comment', '')[:40], ''))
                if j.get('job_state') == 'H':
                    info.append('%s (PBS %s) 处于 H：%s' % (name, j['id'], j.get('comment', '')))
    if all(c['kind'] == 'done' for c in state['systems'].values()) and not state['done']:
        os.makedirs(os.path.join(R, 'results'), exist_ok=True)
        write(os.path.join(R, 'results', 'round2_dE_table.md'),
              '# Round 2 形貌能量对比（%s）\n\nΔEᵢ = E(30a 层) − E(形貌ᵢ)；ΔE > 0 表示该形貌比连续层更稳定。'
              '统一单点：ENCUT 500，Γ 6×6×1，EDIFF 1e-6，ISPIN 2，LDIPOL on，PBE+U 5 eV。\n\n%s\n'
              % (NOW.strftime('%Y-%m-%d %H:%M'), de_table(state)))
        state['done'] = True
        log_action('三个候选单点全部完成，ΔE 表写入 round2/results/round2_dE_table.md')
    return q


def main():
    os.makedirs(MON, exist_ok=True)
    lock = os.path.join(MON, 'lock')
    try:
        os.mkdir(lock)
    except FileExistsError:
        if (age_h(lock) or 0) < 1:
            print('===REPORT===\n另一个监控实例正在运行，本次跳过。\n===ACTIONS===\n===ATTN===\n===TOAST===\n'
                  '监控跳过（已有实例在运行）\n===FLAGS===\nATTENTION=0\nDONE=0')
            return
        os.rmdir(lock)
        os.mkdir(lock)
    q, state = None, None
    try:
        if os.path.exists(STATE):
            state = json.loads(read(STATE))
        else:   # finished runs as of 2026-09-23: round-1 systems, 30a SP, accepted D1/D2 relaxations
            state = json.loads(json.dumps(DEFAULT_STATE))
            state['finished_dirs'] = ['30a_layer_ref/final_sp', 'inputs/D1_two_units', 'inputs/D2_two_units'] + sorted(
                '../inputs/' + os.path.basename(x) for x in glob.glob(os.path.join(ROOT, 'inputs', '*')) if os.path.isdir(x))
        for k, v in DEFAULT_STATE.items():
            state.setdefault(k, json.loads(json.dumps(v)))
        q = run(state)
        write(STATE, json.dumps(state, indent=1, ensure_ascii=False))
    except Exception as e:
        attention.append('监控脚本整体出错 %s: %s | %s' % (type(e).__name__, str(e)[:200],
                                                        traceback.format_exc().strip().split('\n')[-2][:200]))
    finally:
        os.rmdir(lock)

    # ------------------------------------------------------------ report
    done = bool(state and state.get('done'))
    nxt = (NOW + datetime.timedelta(hours=CADENCE_H)).strftime('%m-%d %H:%M')
    if done:
        concl = '三个候选的统一单点全部完成，ΔE 表已生成，监控可以结束。'
    elif attention:
        concl = '有 %d 项需要处理（见下）。' % len(attention)
    elif actions:
        concl = '本次自动执行了 %d 个操作，其余作业正常。' % len(actions)
    else:
        concl = '所有作业正常运行，无需操作。'
    out = ['# Vanda round-2 监控 %s SGT' % NOW.strftime('%Y-%m-%d %H:%M'), '', concl, '',
           '| 体系 | PBS | 状态 | 进度 | E (eV) | Fmax_free / SCF dE | 本次操作 |',
           '|---|---|---|---|---|---|---|']
    out += ['| %s |' % ' | '.join(str(c) for c in r) for r in rows]
    if q:
        out += ['', 'home 配额：%.2f / %.0f G（%.1f%%）' % q]
    if attention:
        out += ['', '**需要处理：**'] + ['- ' + a for a in attention]
    if actions:
        out += ['', '**本次操作：**'] + ['- ' + a for a in actions]
    if info:
        out += ['', '**备注：**'] + ['- ' + a for a in info]
    if done:
        out += ['', de_table(state)]
    out += ['', '下次检查：%s SGT' % nxt]
    report = '\n'.join(out)
    write(os.path.join(MON, 'status_latest.md'), report + '\n')
    with open(os.path.join(MON, 'monitor.log'), 'a') as f:
        f.write(report + '\n\n')
    toast = '; '.join('%s %s %s' % (r[0], r[3], r[5]) for r in rows[:4]) or concl
    if attention:
        toast = '需要处理 %d 项：%s' % (len(attention), attention[0][:80])
    print('===REPORT===\n%s\n===ACTIONS===\n%s\n===ATTN===\n%s\n===TOAST===\n%s\n===FLAGS===\nATTENTION=%d\nDONE=%d' % (
        report, '\n'.join(actions), '\n'.join(attention), toast, 1 if attention else 0, 1 if done else 0))


if __name__ == '__main__':
    main()
