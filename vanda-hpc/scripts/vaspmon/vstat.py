#!/usr/bin/env python3
"""Read-only recursive VASP status. OUTCAR reads are limited to its final 6 MB.

Fmax_free and E0 come from the current OUTCAR/OSZICAR: for a finished staged run that is the last stage (often the
single point), so Fmax can differ from the relaxation value a campaign monitor accepted. Single points count as
converged when their SCF ended inside NELM."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import core


def collect(roots, fmax=.02, include_archives=False):
    jobs = core.queue()
    by_dir = {}
    for group in (jobs or {}).values():
        for j in group:
            if j.get('job_state') in ('F', 'X'):
                continue
            variables = j.get('Variable_List', {})
            if isinstance(variables, str):
                variables = dict(x.split('=', 1) for x in variables.split(',') if '=' in x)
            wd = variables.get('PBS_O_WORKDIR')
            if not wd:
                output = j.get('Output_Path', '').split(':', 1)[-1]
                wd = os.path.dirname(output)
            if wd:
                by_dir[os.path.realpath(wd)] = j
    found, seen = [], set()
    for root in roots:
        for parent, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if include_archives or not (
                d.lower().startswith(('archive', '_old')) or '.bak' in d.lower()))
            if 'INCAR' in files and os.path.realpath(parent) not in seen:
                found.append((Path(root), Path(parent)))
                seen.add(os.path.realpath(parent))
    rows, reported = [], set()
    for root, d in found:
        images = sorted(p for p in d.iterdir() if p.is_dir() and re.fullmatch(r'\d{2}', p.name))
        targets = images if len(images) >= 2 and images[0].name == '00' else [d]
        e00 = core.e_sigma0(core.outcar_tail(str(targets[0] / 'OUTCAR'))) if targets != [d] else None
        if targets != [d] and e00 is None:
            ions00, _ = core.osz(str(targets[0] / 'OSZICAR'))
            e00 = ions00[-1][1] if ions00 else None
        for calc in targets:
            if calc in reported:
                continue
            reported.add(calc)
            row = dict(path=str(calc.relative_to(root)).replace('\\', '/'), root=str(root), pbs='', state='', elapsed='', stage='', ionic_steps=0,
                       scf_steps=0, F=None, E0=None, fmax=None, magnetisation=None, converged=False,
                       age_min=None, fatal=[], relative_energy=None, error='')
            try:
                j = by_dir.get(os.path.realpath(str(d)), {})
                row.update(pbs=j.get('id', ''), state=j.get('job_state', ''), elapsed=j.get('resources_used', {}).get('walltime', ''))
                stage_dirs = [p for p in calc.iterdir() if p.is_dir() and p.name.startswith('stage') and (p / 'INCAR').exists()]
                active = max(stage_dirs, key=lambda p: max((p / f).stat().st_mtime for f in ('INCAR', 'OSZICAR') if (p / f).exists())) if stage_dirs else calc
                row['stage'] = active.name if stage_dirs else core.current_stage(str(d)) or ''
                ions, cur = core.osz(str(active / 'OSZICAR'))
                row['ionic_steps'] = len(ions)
                row['scf_steps'] = cur[-1][0] if cur else ions[-1][3] if ions else 0
                text = core.outcar_tail(str(active / 'OUTCAR'))
                row['E0'] = core.e_sigma0(text)
                ion_lines = [m.groups() for line in core.read(str(active / 'OSZICAR')).splitlines()
                             for m in [core.ION_RE.match(line)] if m]
                if ion_lines:
                    row['F'] = core.fnum(ion_lines[-1][1])
                    row['E0'] = core.fnum(ion_lines[-1][2]) if row['E0'] is None else row['E0']
                    row['magnetisation'] = core.fnum(ion_lines[-1][4]) if ion_lines[-1][4] else None
                age = core.age_h(str(active / 'OSZICAR'))
                row['age_min'] = age * 60 if age is not None else None
                row['fatal'] = core.fatal_markers(str(active), list(map(str, active.glob('*.o[0-9]*'))))
                poscar = active / 'POSCAR'
                if not poscar.exists():
                    poscar = d / 'POSCAR'
                sym, _, flags, _ = core.readpos(str(poscar))
                row['fmax'] = core.forces_free(text, flags)
                if row['magnetisation'] is None:
                    mom = core.moments(text, sym)
                    row['magnetisation'] = sum(mom) if mom else None
                incar = core.read(str(active / 'INCAR'))
                nsw = re.search(r'^\s*NSW\s*=\s*(\d+)', incar, re.M)
                ibrion = re.search(r'^\s*IBRION\s*=\s*(-?\d+)', incar, re.M)
                row['single_point'] = (nsw is None or int(nsw.group(1)) <= 1) or (ibrion is not None and ibrion.group(1) == '-1')
                if row['single_point']:
                    # a single point is converged when its SCF finished inside NELM and the job is no longer running
                    row['converged'] = bool(ions) and not row['state'] and ions[-1][3] < core.incar_nelm(str(active / 'INCAR'))
                else:
                    row['converged'] = 'reached required accuracy' in text and row['fmax'] is not None and row['fmax'] <= fmax
                if calc != d and e00 is not None and row['E0'] is not None:
                    row['relative_energy'] = row['E0'] - e00
            except Exception as error:
                # A malformed or unfinished calculation must not stop the table.
                row['error'] = '%s: %s' % (type(error).__name__, error)
            rows.append(row)
    return dict(calculations=rows, quotas=core.quotas(), allocation=core.allocation(), errors=core.attention)


def markdown(data):
    columns = ['路径', 'PBS 状态 / 用时', '阶段', '离子步', 'SCF', 'F (eV)', 'E0 (eV)', 'Fmax_free', 'mag', '收敛', 'OSZICAR 更新', '相对 00 (eV)', '致命标记 / 错误']
    def ago(minutes):
        if minutes is None:
            return '—'
        return '%.0f 分前' % minutes if minutes < 90 else '%.1f 时前' % (minutes / 60) if minutes < 2880 else '%.0f 天前' % (minutes / 1440)
    lines = ['| ' + ' | '.join(columns) + ' |', '|' + '---|' * len(columns)]
    for r in data['calculations']:
        cells = [r['path'], ' '.join((r['pbs'], r['state'], r['elapsed'])).strip(), r['stage'], r['ionic_steps'], r['scf_steps'],
                 core.fmt(r['F']), core.fmt(r['E0']), core.fmt(r['fmax'], '%.3f'), core.fmt(r['magnetisation'], '%.2f'),
                 ('是' if r['converged'] else '否') + ('（单点）' if r.get('single_point') else ''), ago(r['age_min']), core.fmt(r['relative_energy']), '；'.join(r['fatal'] + ([r['error']] if r['error'] else []))]
        lines.append('| ' + ' | '.join(str(x).replace('|', '/') for x in cells) + ' |')
    for name in ('home', 'scratch'):
        q = data['quotas'].get(name)
        lines.append('\n%s 配额：%s' % (name, '%.1f / %.0f G（%.1f%%）' % q if q else '不可用'))
    a = data['allocation']
    lines.append('\nCFP04-CF-046 额度：' + ('剩余 %.0f / %.0f' % (a[1], a[0]) if a else '不可用'))
    lines += ['\n' + error for error in data['errors']]
    return '\n'.join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dirs', nargs='*', default=['.'])
    p.add_argument('--fmax', type=float, default=.02)
    p.add_argument('--json', action='store_true')
    p.add_argument('--all', action='store_true', help='Include archive*, _old*, and *.bak* directories')
    args = p.parse_args()
    if args.fmax <= 0 or any(not Path(d).is_dir() for d in args.dirs):
        p.error('DIR must exist and --fmax must be positive')
    data = collect([str(Path(d).resolve()) for d in args.dirs], args.fmax, args.all)
    if args.json:
        # OSZICAR overflow fields are represented as JSON null, not NaN.
        for row in data['calculations']:
            for k, v in row.items():
                if isinstance(v, float) and not math.isfinite(v):
                    row[k] = None
        print(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        print(markdown(data))


if __name__ == '__main__':
    main()
