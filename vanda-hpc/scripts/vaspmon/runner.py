#!/usr/bin/env python3
"""Config-driven PBS monitor; only this entry point performs monitor I/O."""
import argparse
import datetime
import importlib.util
import json
import os
from pathlib import Path
import traceback
import core
import _chain
import _segmented

DEFAULTS = dict(mode='report-only', policy='chain', inputs='inputs', monitor='monitor',
                max_auto=4, fmax_accept=.02, fix_tol=.001, stall_h=2,
                home_attn=90, scratch_attn=85, project='CFP04-CF-046', cadence_h=5,
                osc_min_steps=150, osc_window=30, osc_amp=.01, mag_jump=1.5,
                e_rise=.10, queue_wait_h=24, simul_min=15, resume_nelm=500,
                max_sp_resume=1, max_seg=3, max_crash=2, max_hold=2,
                desorb_dz=5., oo_min=1.45, job_prefix='s7')


def load_config(path):
    c = dict(DEFAULTS)
    c.update(json.loads(Path(path).read_text(encoding='utf-8')))
    if c['mode'] not in ('report-only', 'auto-resume') or c['policy'] not in ('chain', 'segmented'):
        raise ValueError('mode must be report-only/auto-resume; policy must be chain/segmented')
    if not (Path(c['root']).is_absolute() or c['root'].startswith('/')) or not c['systems']:
        raise ValueError('root must be absolute and systems must be nonempty')
    names = [s['name'] for s in c['systems']]
    if len(set(names)) != len(names):
        raise ValueError('system names must be unique')
    stages = c['stages']
    if len(stages) != (3 if c['policy'] == 'chain' else 2):
        raise ValueError('chain requires SCF/relax/SP stages; segmented requires relax/SP')
    for stage in stages:
        if not stage['name'] or not stage['accept']:
            raise ValueError('each stage requires name and accept marker')
    for system in c['systems']:
        for key in ('name', 'kind', 'folder'):
            if not isinstance(system[key], str) or not system[key]:
                raise ValueError('each system requires nonempty ' + key)
        if c['policy'] == 'chain':
            system.setdefault('jid', '')
        elif not system.get('pbs') or not system.get('key'):
            raise ValueError('segmented systems require pbs and key')
    if c['fmax_accept'] <= 0 or c['stall_h'] <= 0 or c['max_auto'] < 0:
        raise ValueError('invalid force, stall or resume threshold')
    result = c['results']
    result.setdefault('expected_count', len(names))
    result.setdefault('title', '# ' + c['name'] + ' 结果表')
    if result['expected_count'] != len(names):
        raise ValueError('results.expected_count must equal number of systems')
    result['table'], result['energies']
    return c


def configure(c, dry=False, config_path=None):
    """Bind a fresh campaign context. Also used for side-effect-free live parity."""
    engine = _chain if c['policy'] == 'chain' else _segmented
    now = datetime.datetime.now()
    root = c['root']
    mon = os.path.join(root, c['monitor'])
    paused = os.path.exists(os.path.join(mon, 'PAUSE'))
    actions, attention, info, rows, abnormal = [], [], [], [], []
    env = {k.upper(): v for k, v in c.items() if k in DEFAULTS}
    env.update(S=root, IN=os.path.join(root, c['inputs']), MON=mon,
               STATE=os.path.join(mon, 'state.json'), NOW=now,
               SUBLOG=os.path.join(root, c.get('submission_log', 'SUBMISSION.txt')),
               EOUT=os.path.join(root, c['results']['energies']),
               RES=os.path.join(root, c['results']['table']),
               RESULT_TITLE=c['results']['title'], EXPECTED=c['results']['expected_count'],
               STAGES=[s['name'] for s in c['stages']], STAGE_RULES=c['stages'],
               FOLDERS={s['name']: os.path.join(root, c['inputs'], s['folder']) for s in c['systems']},
               SYSTEMS={s['name']: (s['jid'], s['kind']) for s in c['systems']} if c['policy'] == 'chain'
               else {s['name']: s for s in c['systems']},
               actions=actions, attention=attention, info=info, rows=rows, abnormal=abnormal,
               DRY=dry, PAUSED=paused, BLOCKED=dry or paused or c['mode'] == 'report-only',
               QUOTA_BLOCK=False, FATAL=c.get('fatal_patterns', core.FATAL),
               ORIG=c.get('reference_root', ''), RELAX=c['stages'][-2]['name'], SP=c['stages'][-1]['name'])

    def log_action(msg):
        actions.append(msg)
        if not dry and not paused:
            with open(env['SUBLOG'], 'a', encoding='utf-8') as f:
                f.write('%s [monitor] %s\n' % (core.ts(), msg))

    def allocation():
        return core.allocation(c['project'], refresh=not env['BLOCKED'])

    def qsub(script, cwd, name):
        # Submission authority comes from mode; project and queue are rechecked live.
        if env['BLOCKED']:
            actions.append('%s: would qsub %s' % (name, script))
            return None
        balance = allocation()
        text = core.read(os.path.join(cwd, script))
        match = core.re.search(r'^#PBS -P\s+(\S+)', text, core.re.M)
        live = core.queue()
        wd = os.path.realpath(cwd)
        duplicate = any(os.path.realpath(j.get('Variable_List', {}).get('PBS_O_WORKDIR', '/')) == wd
                        for group in (live or {}).values() for j in group if j.get('job_state') not in ('F', 'X'))
        if not balance or balance[1] <= 0 or not match or match.group(1) != c['project'] or live is None or duplicate:
            attention.append('%s: 提交门禁未过（额度、项目、队列或同目录已有作业），未提交' % name)
            return None
        jid = core.qsub(script, cwd, name)
        if jid:
            check = core.job_hist(jid)
            if str(check.get('project', check.get('Project', ''))) != c['project']:
                attention.append('%s: 新作业 %s 的 PBS 项目尚未核验，保留作业号供下轮跟踪' % (name, jid))
        return jid

    def results_rows(state):
        out = ['| 体系 | E0 (eV) | Fmax_free |', '|---|---|---|']
        for s in c['systems']:
            st = state['systems'].get(s['name'], {})
            out.append('| %s | %s | %s |' % (s['name'], core.fmt(st.get('E0')), core.fmt(st.get('fmax'))))
        return '\n'.join(out)

    def handle_held(name, job, st):
        balance = allocation()
        if env['BLOCKED'] or not engine.scratch_ok_g[0] or not balance or balance[1] <= 0:
            attention.append('%s: 挂起作业提交门禁未过，本次只报告' % name)
            return False
        return core.handle_held(name, job, st, submit=qsub)

    env.update(log_action=log_action, allocation=allocation, qsub=qsub, handle_held=handle_held,
               structure_flags=lambda name, kind, d, out: '',
               extra_columns=lambda name, kind, d: {},
               accept_extra=lambda name, kind, d: [], results_table=results_rows)
    core.__dict__.update({k: env[k] for k in ('NOW', 'attention', 'actions', 'info', 'rows', 'MAX_HOLD', 'FATAL', 'log_action')})
    hook = None
    if c.get('hooks'):
        hp = Path(config_path).resolve().parent / c['hooks']
        spec = importlib.util.spec_from_file_location('campaign_hooks', hp)
        hook = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(hook)
        # Hooks receive the same read-only campaign data and action lists.
        hook.__dict__.update({k: v for k, v in env.items() if k not in (
            'structure_flags', 'extra_columns', 'accept_extra', 'results_table')})
        for key in ('structure_flags', 'extra_columns', 'accept_extra'):
            env[key] = getattr(hook, key, env[key])
        env['results_table'] = getattr(hook, 'results_rows', results_rows)
    if c['policy'] == 'segmented':
        if hook is None or not hasattr(hook, 'accept'):
            raise ValueError('segmented policy requires a scientific accept hook (see d3_hooks.py)')
        env.update(accept=hook.accept, final_spin=hook.final_spin)
        for key in ('stage4_ref', 'spin_label', 'n_ce3', 'spin_signs'):
            env[key] = getattr(hook, key)
        env['structure_flags'] = lambda name, d: hook.structure_flags(name, 'layer', d, attention)
        engine.scratch_ok_g = [True]
    engine.__dict__.update(env)
    return engine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config')
    parser.add_argument('--dry', action='store_true')
    args = parser.parse_args()
    c = load_config(args.config)
    e = configure(c, args.dry, args.config)
    lock = os.path.join(e.MON, 'lock')
    if not args.dry:
        os.makedirs(e.MON, exist_ok=True)
        try:
            os.mkdir(lock)
        except FileExistsError:
            # A lock is never stolen from another monitor or interactive session.
            print('===REPORT===\n另一个监控实例正在运行，本次跳过。\n===ACTIONS===\n===ATTN===\n===TOAST===\n监控跳过（已有实例在运行）\n===FLAGS===\nATTENTION=0\nDONE=0\n===HUB===\n' + json.dumps({'headline': '监控跳过（已有实例在运行）', 'done': False, 'attention': [], 'table': {'cols': [], 'rows': [], 'tags': []}}, ensure_ascii=False))
            return
    state = {'systems': {}, 'done': False}
    qq, al = {}, None
    try:
        if os.path.exists(e.STATE):
            state = json.loads(core.read(e.STATE))
        state.setdefault('systems', {})
        if e.PAUSED:
            e.info.append('monitor/PAUSE 存在：本次只报告，不执行任何操作')
        if e is _chain:
            qq, al = e.run(state)
        else:
            q = e.run(state)
            qq = {'scratch': q} if q else {}
        if args.dry and all(state['systems'].get(s['name'], {}).get('phase') == 'final' for s in c['systems']):
            e.actions.append('would write %s and %s, mark DONE and persist state' % (e.EOUT, e.RES))
        if not args.dry and not e.PAUSED:
            core.write(e.STATE, json.dumps(state, indent=1, ensure_ascii=False))
    except Exception as error:
        e.attention.append('监控脚本整体出错 %s: %s | %s' % (type(error).__name__, str(error)[:200], traceback.format_exc().strip().split('\n')[-2][:200]))
    finally:
        if not args.dry:
            os.rmdir(lock)
    done = bool(state.get('done'))
    tags = []
    for r in e.rows:
        st = str(r[2])
        tags.append('other' if '非监控对象' in str(r[3]) else 'done' if st.startswith('完成') else
                    'run' if st.startswith('R') else 'queue' if st.startswith('Q') or st == 'W' else
                    'bad' if st in ('H', '结束', '等待人工', '收敛待判', '停') else '')
    cnt = '共 %d：完成 %d，运行 %d，排队 %d，异常 %d' % (len(e.rows), *(tags.count(t) for t in ('done', 'run', 'queue', 'bad')))
    concl = ('%s 的 %d 个作业全部完成并验收，%s 已写出，监控可以结束。' % (c['name'], e.EXPECTED, c['results']['table'])) if done else (
        '%s；有 %d 项需要处理（见下）。' % (cnt, len(e.attention)) if e.attention else '%s；全部正常，无需操作。' % cnt)
    cols = ['体系', 'PBS', '状态', '阶段', '离子步', 'Fmax_free (eV/Å)', 'E (eV)', 'Ce 磁矩', 'Exit', '备注'] if e is _chain else ['体系', 'PBS', '状态', '进度', 'E (eV)', 'Fmax_free / SCF dE / 自旋', '本次操作']
    out = ['# Vanda %s 监控 %s SGT' % (c['name'], e.NOW.strftime('%Y-%m-%d %H:%M')), '', concl, '', '| %s |' % ' | '.join(cols), '|' + '---|' * len(cols)]
    out += ['| %s |' % ' | '.join(str(x) for x in r) for r in e.rows]
    notes = ['%s 配额：%.1f / %.0f G（%.1f%%）' % ((k,) + qq[k]) for k in ('home', 'scratch') if k in qq]
    if al:
        notes.append('%s 额度：剩余 %.0f / %.0f' % (c['project'], al[1], al[0]))
    out += [''] + notes
    for title, items in [('需要处理', e.attention), ('本次操作', e.actions), ('备注', e.info)]:
        if items:
            out += ['', '**%s：**' % title] + ['- ' + x for x in items]
    if done:
        out += ['', e.results_table(state)]
    out += ['', '下次检查：%s SGT' % (e.NOW + datetime.timedelta(hours=c['cadence_h'])).strftime('%m-%d %H:%M')]
    report = '\n'.join(out)
    if not args.dry:
        core.write(os.path.join(e.MON, 'status_latest.md'), report + '\n')
        with open(os.path.join(e.MON, 'monitor.log'), 'a', encoding='utf-8') as f:
            f.write(report + '\n\n')
    toast = '需要处理 %d 项：%s' % (len(e.attention), e.attention[0][:80]) if e.attention else concl
    hub = dict(headline=concl, done=done, attention=e.attention, actions=e.actions, notes=e.info + notes,
               table=dict(cols=cols, rows=[[str(x) for x in r] for r in e.rows], tags=tags),
               summary='完成 %d，运行 %d，排队 %d，异常 %d' % tuple(tags.count(t) for t in ('done', 'run', 'queue', 'bad')),
               working='', error='；'.join(x for x in e.attention if '脚本处理出错' in x or '脚本整体出错' in x))
    print('===REPORT===\n%s\n===ACTIONS===\n%s\n===ATTN===\n%s\n===TOAST===\n%s\n===FLAGS===\nATTENTION=%d\nDONE=%d\n===HUB===\n%s' % (report, '\n'.join(e.actions), '\n'.join(e.attention), toast, bool(e.attention), done, json.dumps(hub, ensure_ascii=False)))


if __name__ == '__main__':
    main()
