#!/usr/bin/env python3
"""Read-only Stage-7 table parity using one queue/state/file snapshot.

The reference is imported, never executed as a monitor. Its final result writer
is omitted from an in-memory copy of run(). Submissions are prohibited.
"""
import argparse
import ast
import copy
import importlib.util
import json
from pathlib import Path
import sys
import core
import runner


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference', type=Path)
    p.add_argument('config', type=Path)
    args = p.parse_args()
    sys.dont_write_bytecode = True
    cfg = runner.load_config(args.config)
    if cfg['policy'] != 'chain':
        p.error('this comparison is for Stage-7 chain policy')
    spec = importlib.util.spec_from_file_location('legacy_stage7', args.reference)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    new = runner.configure(cfg, dry=True, config_path=args.config)
    old.NOW = new.NOW
    # Remove only the final-results writer from the legacy run in memory.
    tree = ast.parse(args.reference.read_text(encoding='utf-8'))
    run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'run')
    run.body = [n for n in run.body if not (isinstance(n, ast.If) and
                any(isinstance(x, ast.Name) and x.id == 'EOUT' for x in ast.walk(n)))]
    exec(compile(ast.Module(body=[run], type_ignores=[]), str(args.reference), 'exec'), old.__dict__)
    state = json.loads(core.read(new.STATE))
    jobs, quotas, balance = core.queue(), core.quotas(), core.allocation(cfg['project'], refresh=False)
    history, contents = {}, {}
    real_hist, real_read = core.job_hist, core.read

    def hist(jid):
        if jid not in history:
            history[jid] = real_hist(jid)
        return copy.deepcopy(history[jid])

    def read(fn, tail=None):
        key = (fn, tail)
        if key not in contents:
            contents[key] = real_read(fn, tail)
        return contents[key]

    def prohibited(*args, **kwargs):
        raise RuntimeError('Live parity forbids mutation; compare a stable running/final snapshot')

    core.read = read
    old.read = read
    for module in (old, new):
        module.queue = lambda: copy.deepcopy(jobs)
        module.quotas = lambda: quotas
        module.allocation = lambda: balance
        module.job_hist = hist
        module.read = read
        module.log_action = lambda message: None
        module.auto_resume = prohibited
        module.write = prohibited
    old.run(copy.deepcopy(state))
    new.run(copy.deepcopy(state))
    if old.rows != new.rows:
        for i, (a, b) in enumerate(zip(old.rows, new.rows)):
            if a != b:
                print('DIFFERENT row %d\nlegacy: %r\nvaspmon: %r' % (i, a, b))
        raise SystemExit('FAIL: legacy %d rows; vaspmon %d rows' % (len(old.rows), len(new.rows)))
    errors = [x for x in old.attention + new.attention if '脚本处理出错' in x or 'forbids mutation' in x]
    if errors:
        raise SystemExit('INCOMPLETE: ' + '; '.join(errors))
    print('PASS: %d rows, every column and Chinese value identical' % len(old.rows))
    print('| 体系 | PBS | 状态 | 阶段 | 离子步 | Fmax_free (eV/Å) | E (eV) | Ce 磁矩 | Exit | 备注 |')
    print('|' + '---|' * 10)
    print('\n'.join('| ' + ' | '.join(map(str, row)) + ' |' for row in new.rows))


if __name__ == '__main__':
    main()
