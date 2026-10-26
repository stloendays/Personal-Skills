"""Vanda PBS / VASP primitives. Parsing copied verbatim from Stage 7."""
import os, re, json, glob, math, subprocess, datetime, time, shutil

FATAL = [('No space left on device|Disk quota exceeded', '磁盘/配额写满'), ('ZBRENT: fatal', 'ZBRENT 线搜索致命错误'), ('Error EDDDAV|EDDDAV: Call to ZHEGV|ZHEGV failed', 'EDDDAV/ZHEGV 对角化失败'), ('Sub-Space-Matrix is not hermitian', '子空间矩阵非厄米'), ('BRMIX: very serious problems', 'BRMIX 电荷混合严重错误'), ('VERY BAD NEWS|internal error in subroutine', 'VASP 内部错误'), ('forrtl: severe|[Ss]egmentation fault|SIGSEGV', '程序崩溃（forrtl/段错误）'), ('BAD TERMINATION|killed by signal', 'MPI 进程被杀'), ('Cannot allocate memory|out of memory|oom-kill', '内存不足')]
NOW = datetime.datetime.now()
attention, actions, rows, info = [], [], [], []
MAX_HOLD = 2

def log_action(msg):
    actions.append(msg)

SCF_RE = re.compile(r'^(?:DAV|RMM|CGA|SDA):\s*(\d+)\s+(\S+)\s+(\S+)')
ION_RE = re.compile(r'^\s*(\d+)\s+F=\s*(\S+)\s+E0=\s*(\S+)\s+d E =\s*(\S+)(?:\s+mag=\s*(\S+))?')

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


def fnum(s):
    try:
        return float(s)
    except ValueError:
        return float('nan')


def fmt(x, f='%.4f'):
    return (f % x) if isinstance(x, (int, float)) and not (isinstance(x, float) and math.isnan(x)) else (x or '—')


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


def age_h(fn):
    try:
        return (time.time() - os.path.getmtime(fn)) / 3600
    except OSError:
        return None


def newest(d, pattern):
    fs = [f for f in glob.glob(os.path.join(d, pattern)) if os.path.isfile(f)]
    return max(fs, key=os.path.getmtime) if fs else None


def queue():
    rc, out = sh(os.environ.get('VASPMON_QSTAT_CMD', 'qstat -f -F json'), timeout=60)
    jobs = {}
    try:
        if rc != 0:
            raise ValueError
        for jid, j in json.loads(out).get('Jobs', {}).items():
            j['id'] = jid.split('.')[0]
            jobs.setdefault(j.get('Job_Name'), []).append(j)
    except ValueError:
        attention.append('qstat 不可用或输出无法解析（rc=%s）：%s；本次只报告' % (rc, out[:200]))
        return None
    return jobs


def job_hist(jid):
    rc, out = sh('qstat -xf -F json %s' % jid, timeout=60)
    try:
        return list(json.loads(out)['Jobs'].values())[0]
    except (ValueError, KeyError, IndexError):
        return {}


def quotas():
    rc, out = sh('hpc space', timeout=90)
    res = {}
    for key, pat in (('home', r'/home/svu/junbotong\s+([\d.]+)G\s+([\d.]+)G\s+([\d.]+)%'),
                     ('scratch', r'/scratch/junbotong\s+([\d.]+)G\s+([\d.]+)G\s+([\d.]+)%')):
        m = re.search(pat, out)
        if m:
            res[key] = tuple(float(m.group(k)) for k in (1, 2, 3))
    return res


def allocation(project='CFP04-CF-046', refresh=True):
    """Balance line of CFP04-CF-046; refresh the amgr session silently if hpc project asks for a login."""
    rc, out = sh('hpc project', timeout=90)
    m = re.search(re.escape(project) + r'\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)', out)
    if not m and not refresh:
        return None
    if not m:
        sh('bash "$HOME/hpc_login.sh" > /dev/null 2>&1', timeout=180)      # never print the helper or its output
        rc, out = sh('hpc project', timeout=90)
        m = re.search(re.escape(project) + r'\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)', out)
        if m:
            log_action('hpc project 未返回 CFP04-CF-046 额度，已用 ~/hpc_login.sh 静默刷新 amgr 会话，刷新后正常')
        else:
            attention.append('hpc project 读不到 CFP04-CF-046 额度，~/hpc_login.sh 刷新后仍失败（需用户 ssh -tt vanda amgr login）')
            return None
    alloc, left = float(m.group(1)), float(m.group(2))
    if left <= 0:
        attention.append('CFP04-CF-046 余额 %.0f ≤ 0，排队作业可能无法启动' % left)
    return alloc, left


def _inv3(m):
    a, b, c = m
    det = (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]))
    return [[(b[1] * c[2] - b[2] * c[1]) / det, (a[2] * c[1] - a[1] * c[2]) / det, (a[1] * b[2] - a[2] * b[1]) / det],
            [(b[2] * c[0] - b[0] * c[2]) / det, (a[0] * c[2] - a[2] * c[0]) / det, (a[2] * b[0] - a[0] * b[2]) / det],
            [(b[0] * c[1] - b[1] * c[0]) / det, (a[1] * c[0] - a[0] * c[1]) / det, (a[0] * b[1] - a[1] * b[0]) / det]]


def readpos(fn):
    """(symbols, fractional positions, selective flags, cell)."""
    L = read(fn).split('\n')
    sc = float(L[1].split()[0])
    cell = [[float(x) * sc for x in L[k].split()[:3]] for k in (2, 3, 4)]
    el = L[5].split()
    cnt = [int(x) for x in L[6].split()]
    n = sum(cnt)
    i = 7
    sd = L[i].strip()[:1] in 'sS'
    i += 2 if sd else 1
    cart = L[i - 1].strip()[:1] in 'cCkK'
    inv = _inv3(cell) if cart else None
    pos, flg = [], []
    for k in range(n):
        t = L[i + k].split()
        p = [float(x) for x in t[:3]]
        if cart:
            p = [sum(p[j] * inv[j][c] for j in range(3)) for c in range(3)]
        pos.append(p)
        flg.append(t[3:6] if sd else ['T'] * 3)
    sym = [e for e, c in zip(el, cnt) for _ in range(c)]
    return sym, pos, flg, cell


def dist(cell, a, b):
    f = [x - y for x, y in zip(a, b)]
    f = [x - round(x) for x in f]
    v = [sum(f[k] * cell[k][j] for k in range(3)) for j in range(3)]
    return math.sqrt(sum(x * x for x in v))


def zc(cell, p):
    return sum(p[k] * cell[k][2] for k in range(3))


def geom_files(d):
    """(initial, current) structure files: POSCAR_start is written after the relaxation; before that POSCAR is the input."""
    ini = os.path.join(d, 'POSCAR_start')
    if not os.path.exists(ini):
        ini = os.path.join(d, 'POSCAR')
    cur = os.path.join(d, 'CONTCAR')
    if not read(cur).strip():
        cur = os.path.join(d, 'POSCAR')
    return ini, cur


def last_complete_block(txt, key, nlines, skip):
    for blk in reversed(txt.split(key)[1:]):
        rr = blk.split('\n')[skip:skip + nlines]
        if len(rr) == nlines and all(len(r.split()) >= 4 for r in rr):
            return rr
    return None


def outcar_tail(fn):
    t = read(fn, tail=6000000)
    return t


def forces_free(outcar_txt, flg):
    rr = last_complete_block(outcar_txt, 'TOTAL-FORCE', len(flg), 2)
    if not rr:
        return None
    try:
        F = [[float(x) for x in r.split()[3:6]] for r in rr]
    except ValueError:
        return None
    free = [i for i, f in enumerate(flg) if f[0] == 'T']
    return max(math.sqrt(sum(c * c for c in F[i])) for i in free) if free else None


def moments(outcar_txt, sym):
    rr = last_complete_block(outcar_txt, 'magnetization (x)', len(sym), 4)
    if not rr:
        return None
    try:
        return [float(r.split()[-1]) for r in rr]
    except ValueError:
        return None


def e_sigma0(txt):
    v = re.findall(r'energy\(sigma->0\)\s*=\s*(-?[\d.]+)', txt)
    return float(v[-1]) if v else None


def osz(fn):
    ions, cur = [], []
    for l in read(fn).split('\n'):
        m = SCF_RE.match(l)
        if m:
            cur.append((int(m.group(1)), fnum(m.group(2)), fnum(m.group(3))))
            continue
        m = ION_RE.match(l)
        if m:
            ions.append((int(m.group(1)), fnum(m.group(3)), fnum(m.group(5)) if m.group(5) else None, len(cur)))
            cur = []
    return ions, cur


def incar_nelm(fn):
    m = re.search(r'^\s*NELM\s*=\s*(\d+)', read(fn), re.M)
    return int(m.group(1)) if m else 60


def current_stage(d):
    m = re.search(r'\|\s*(stage\w+)\s*$', read(os.path.join(d, 'INCAR')).split('\n')[0])
    return m.group(1) if m else None


def fixed_disp(d):
    """max displacement of the F F F atoms, POSCAR_start -> POSCAR (the relaxed geometry used for the SP)."""
    a, b = os.path.join(d, 'POSCAR_start'), os.path.join(d, 'POSCAR')
    if not os.path.exists(a):
        return None
    sym, p0, flg, cell = readpos(a)
    p1 = readpos(b)[1]
    fx = [i for i, f in enumerate(flg) if f[0] == 'F']
    return max([dist(cell, p0[i], p1[i]) for i in fx] or [0.0])


def fatal_markers(d, extra=(), patterns=None):
    found = []
    for f in list(glob.glob(os.path.join(d, 'vasp*.out'))) + [x for x in extra if x]:
        if age_h(f) is not None and age_h(f) < 24 * 5:
            t = read(f, tail=200000)
            for pat, what in (FATAL if patterns is None else patterns):
                if re.search(pat, t) and what not in found:
                    found.append(what)
    return found


def qsub(script, cwd, sysname, retried=False):
    rc, out = sh('qsub %s' % script, cwd=cwd)
    if rc == 0 and re.match(r'^\d+\.', out):
        return out.split()[0].split('.')[0]
    low = out.lower()
    if any(k in low for k in ('disabled', 'not enabled', 'not accepting', 'queue is closed', 'stopped')):
        info.append('%s: 队列暂不接收作业（%s），多半是维护，下次检查自动重试' % (sysname, out[-120:]))
    elif any(k in low for k in ('project', 'credit', 'allocation', 'amgr', 'budget')) and not retried:
        sh('bash "$HOME/hpc_login.sh" > /dev/null 2>&1', timeout=180)      # never print the helper or its output
        return qsub(script, cwd, sysname, retried=True)
    elif any(k in low for k in ('project', 'credit', 'allocation', 'amgr', 'budget')):
        attention.append('%s: qsub %s 被拒（%s）；已用 ~/hpc_login.sh 刷新额度仍失败，需用户查额度' % (sysname, script, out[-160:]))
    else:
        attention.append('%s: qsub %s 失败（%s）' % (sysname, script, out[-200:]))
    return None


def job_head(base):
    """Everything of the job script up to the closing brace of the run_stage() function."""
    i = base.find('run_stage () {')
    j = base.find('\n}\n', i)
    if i < 0 or j < 0:
        raise ValueError('job.pbs has no run_stage() function')
    return base[:j + 3]


def job_from(d, name, calls, files):
    """New job script in d: header (#PBS -N/-P/walltime) and run_stage() copied from job.pbs, stage calls replaced."""
    head = job_head(read(os.path.join(d, 'job.pbs')))
    head, n = re.subn(r'^for f in .*? POSCAR KPOINTS POTCAR; do', 'for f in %s POSCAR KPOINTS POTCAR; do' % files,
                      head, flags=re.M)
    if n != 1:
        raise ValueError('job.pbs input-check line not found')
    write(os.path.join(d, name), head + calls + '\necho "end=$(date --iso-8601=seconds) rc=0"\n')


def incar_variant(src, dst, changes):
    t = read(src)
    for k, v in changes.items():
        if re.search(r'^%s\s*=' % k, t, re.M):
            t = re.sub(r'^%s\s*=.*$' % k, '%s = %s' % (k, v), t, flags=re.M)
        else:
            t += '%s = %s\n' % (k, v)
    write(dst, t)


def archive(d, what, files):
    arch = os.path.join(d, '%s_%s' % (what, NOW.strftime('%Y%m%d_%H%M')))
    os.makedirs(arch, exist_ok=True)
    for f in files:
        for g in glob.glob(os.path.join(d, f)):
            if os.path.isfile(g):
                shutil.move(g, os.path.join(arch, os.path.basename(g)))
    return arch


def handle_held(sysname, j, st, submit=None):
    comment = j.get('comment', '')
    if 'too many failed attempts' not in comment:
        return False
    args = j.get('Submit_arguments', '').split()
    vl = j.get('Variable_List', {})
    wd = vl.get('PBS_O_WORKDIR') if isinstance(vl, dict) else None
    st['hold'] = st.get('hold', 0) + 1
    if st['hold'] > MAX_HOLD:
        attention.append('%s: PBS %s 第 %d 次被系统挂起（%s），未再重投' % (sysname, j['id'], st['hold'], comment))
        return True
    sh('qdel %s' % j['id'])
    if len(args) == 1 and args[0].endswith('.pbs') and wd:
        new = (submit or qsub)(args[0], wd, sysname)
        if new:
            log_action('%s: PBS %s 被系统挂起（%s），qdel 后原样重投 %s → %s' % (sysname, j['id'], comment, args[0], new))
            rows.append((sysname, new, 'Q（重投）', '挂起后重投', '—', '', 'qdel+qsub'))
        return True
    attention.append('%s: PBS %s 被系统挂起，提交参数 "%s" 不是单一脚本，已 qdel，需人工重投' % (sysname, j['id'], ' '.join(args)))
    return True


def bottom_rh_disp(ref_fn, new_fn):
    """max displacement (A) of the atoms of the two lowest Rh layers of ref_fn, minimum image; and their count."""
    sym, p0, flg, cell = readpos(ref_fn)
    p1 = readpos(new_fn)[1]
    rh = [i for i, s in enumerate(sym) if s == 'Rh']
    z = {i: sum(p0[i][k] * cell[k][2] for k in range(3)) for i in rh}
    layers = []
    for zz in sorted(set(round(v, 1) for v in z.values())):
        if not layers or zz - layers[-1] > 0.5:
            layers.append(zz)
    low = [i for i in rh if round(z[i], 1) <= (layers[1] if len(layers) > 1 else layers[0]) + 0.5]
    dmax = 0.0
    for i in low:
        f = [(a - b) - round(a - b) for a, b in zip(p0[i], p1[i])]
        dv = [sum(f[k] * cell[k][j] for k in range(3)) for j in range(3)]
        dmax = max(dmax, math.sqrt(sum(x * x for x in dv)))
    return dmax, len(low)


