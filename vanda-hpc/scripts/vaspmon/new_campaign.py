#!/usr/bin/env python3
"""Generate editable monitor configs from a local campaign inputs/ directory."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('remote_campaign', help='Directory name below /scratch/junbotong')
    p.add_argument('local_campaign', type=Path)
    args = p.parse_args()
    folder = args.local_campaign.resolve()
    if '/' in args.remote_campaign or '\\' in args.remote_campaign or not (folder / 'inputs').is_dir():
        p.error('remote_campaign must be a directory name; local_campaign/inputs must exist')
    targets = [folder / x for x in ('campaign.json', 'campaign.local.json', 'hooks.py')]
    if any(x.exists() for x in targets):
        p.error('refusing to overwrite an existing config or hooks file')
    systems = [dict(name=d.name, kind='ref', folder=d.name, jid='')
               for d in sorted((folder / 'inputs').iterdir()) if d.is_dir()]
    if not systems:
        p.error('inputs contains no system directories')
    remote = '/scratch/junbotong/' + args.remote_campaign
    tool = Path(__file__).resolve().parent
    campaign = dict(name=args.remote_campaign, root=remote, mode='report-only', inputs='inputs',
                    hooks='hooks.py', systems=systems,
                    stages=[dict(name=s, accept='reached required accuracy' if 'relax' in s else 'aborting loop because EDIFF is reached')
                            for s in ('stageA_spinSP', 'stageB_relax', 'stageC_SP')],
                    results=dict(table='results/table.md', energies='energies.txt', expected_count=len(systems)))
    local = dict(campaign=args.remote_campaign, task_name='vanda-' + args.remote_campaign + '-monitor',
                 remote_folder=remote, local_folder=str(folder / 'monitor'), tool_folder=str(tool),
                 remote_tool_folder='~/bin/vaspmon', campaign_config=str(folder / 'campaign.json'),
                 remote_config='campaigns/' + args.remote_campaign + '.json', project_root=str(folder),
                 claude=r'D:\Download\npm-global\node_modules\@anthropic-ai\claude-code\bin\claude.exe',
                 interval_h=5, timeout_min=150, expected_count=len(systems),
                 table_remote='results/table.md', energies_remote='energies.txt',
                 table_local=str(folder / 'results/table.md'), energies_local=str(folder / 'results/energies.txt'),
                 table_label='Results table', energies_label='Energies E0', toast_title='Vanda ' + args.remote_campaign,
                 protocol=str(folder / 'PROTOCOL.md'))
    for target, value in zip(targets[:2], (campaign, local)):
        target.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')
    targets[2].write_text('# Optional scientific hooks; see vaspmon/README.md.\n', encoding='ascii')
    print('\n'.join(str(x) for x in targets))


if __name__ == '__main__':
    main()
