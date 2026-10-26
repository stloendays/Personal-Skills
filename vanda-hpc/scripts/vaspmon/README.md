# vaspmon

Python 3.9 standard library on Vanda; Windows PowerShell 5.1 on the local side.
`core.py` owns parsing and PBS primitives. `runner.py` owns configuration,
locking, state and the REPORT/HUB protocol. `_chain.py` implements the ordered
spin-SP / relaxation / final-SP chain; `_segmented.py` implements the existing
D3 segmented-relaxation policy. Scientific geometry, magnetic acceptance and
result definitions belong to campaign hooks.

## Commands

```bash
vstat                         # current tree, including completed calculations
vstat inputs other/tree --fmax 0.02
vstat inputs --json
vstat inputs --all             # also include archive*, _old*, *.bak* directories
python3 runner.py campaigns/stage7.json --dry
python3 runner.py campaigns/stage7.json
python3 runner.py campaigns/d3.json
python3 new_campaign.py Remote_campaign_name /path/to/local/campaign
```

`vstat` discovers every directory with INCAR, skips archive directories by
default, and expands NEB parents with numbered images 00, 01, ... into image
rows. For stage subdirectories it selects the most recently updated stage with
INCAR. PBS matching uses `PBS_O_WORKDIR`, falling back to `Output_Path`.
OUTCAR reads are bounded to the last 6,000,000 bytes; force/moment parsing uses
the last complete block. A missing or malformed calculation produces an error
cell and does not stop the table. JSON contains the same values, unrounded,
with unavailable values represented by null. `magnetisation` is OSZICAR's total
magnetisation; when absent, the sum of the OUTCAR local moments is supplied.
Free-atom Fmax follows Stage 7 exactly (atoms whose first selective flag is T).
The converged column requires `reached required accuracy` and Fmax <= threshold;
an SCF-only calculation is consequently not marked geometrically converged.
NEB relative energies use image 00's last available energy.

For offline reads, `VASPMON_QSTAT_CMD` replaces **only** the queue query. It must
print PBS JSON, for example the following empty queue. It never enables PBS
actions. Missing `hpc` commands make the quota/allocation footer unavailable.
`vstat` does not refresh an allocation session.

```bash
VASPMON_QSTAT_CMD="printf '%s\n' '{\"Jobs\":{}}'" python3 vstat.py archived/tree
```

```powershell
$env:PYTHONUTF8 = '1'
$env:VASPMON_QSTAT_CMD = 'echo {"Jobs":{}}'
& 'D:\Research\CatalystForge\.venv\Scripts\python.exe' -B .\vstat.py 'D:\archive'
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\local\monitor_local.ps1 -Config .\campaigns\stage7.local.json
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\local\claude_takeover.ps1 -Config .\campaigns\stage7.local.json -DryRun
```

## Server config

JSON paths are relative to `root` except `hooks`, which is relative to the JSON
file. System folders are relative to `root/inputs` (or an absolute folder).
All keys and defaults follow. Required keys have no implicit value.

| Key | Default / meaning |
|---|---|
| `name` | Required; report campaign name |
| `root` | Required absolute campaign directory |
| `inputs` | `inputs`; system parent directory |
| `monitor` | `monitor`; state, lock, PAUSE and reports |
| `mode` | `report-only`; or explicitly authorized `auto-resume` |
| `policy` | `chain`; or `segmented` |
| `hooks` | Omitted; optional Python module path |
| `systems` | Required nonempty ordered list |
| `systems[].name` | Required unique report name |
| `systems[].kind` | Required scientific kind; Stage 7 uses ref/ch4/dis/sup/gas |
| `systems[].folder` | Required calculation folder |
| `systems[].jid` | `""`; chain's initial job ID; live IDs tracked in state |
| `systems[].pbs` | Required for segmented; exact `#PBS -N` name |
| `systems[].key` | Required for segmented; short result energy key |
| `stages` | Required ordered list; chain has spin SCF, relaxation, final SCF; segmented has relaxation and final SCF |
| `stages[].name` | Required INCAR_/OUTCAR_ stage tag |
| `stages[].accept` | Required acceptance text in OUTCAR |
| `results.table` | Required result Markdown path |
| `results.energies` | Required energy text path |
| `results.expected_count` | Number of systems; must equal that number |
| `results.title` | `# <name> 结果表` |
| `submission_log` | `SUBMISSION.txt` |
| `project` | `CFP04-CF-046`; never silently changes allocation |
| `reference_root` | `""`; D3 requires original Stage-4 inputs |
| `max_auto` | `4`; chain resume ceiling |
| `fmax_accept` | `0.02` eV/Angstrom |
| `fix_tol` | `0.001` Angstrom |
| `stall_h` | `2` hours |
| `home_attn` | `90` percent; blocks submissions |
| `scratch_attn` | `85` percent; blocks submissions |
| `cadence_h` | `5`; report next-check offset |
| `osc_min_steps` | `150` |
| `osc_window` | `30` |
| `osc_amp` | `0.01` eV |
| `mag_jump` | `1.5` Bohr magnetons |
| `e_rise` | `0.10` eV |
| `queue_wait_h` | `24` hours, INFO only |
| `simul_min` | `15` minutes for simultaneous-death alert |
| `resume_nelm` | `500`; chain final SCF continuation |
| `job_prefix` | `s7`; resume job name prefix |
| `max_sp_resume` | `1`; segmented NELM800 retry ceiling |
| `max_seg` | `3`; segmented relaxation continuation ceiling |
| `max_crash` | `2`; segmented crash retry ceiling |
| `max_hold` | `2`; segmented system-hold retry ceiling |
| `desorb_dz` | `5.0` Angstrom; scientific hook context |
| `oo_min` | `1.45` Angstrom; scientific hook context |
| `fatal_patterns` | Stage-7 FATAL regex/Chinese-label pairs in core.py |

Chain gas systems omit final SP. The chain policy retains Stage 7's exact
resumed-stage reporting behavior: e.g. `stageB_relax_r3` is displayed as its
literal tag, rather than silently reinterpreted as `stageB_relax`. This matters
for table parity. Standard chain tags start with `stage` for INCAR detection.
The chain always checks fixed atoms against POSCAR_start when it exists.
Stages describe saved stage outputs, rather than an arbitrary workflow DAG.

`--dry` reads state and live files, computes the report, and prints intended
continuations under ACTIONS. It does not create a lock, archive, submit, delete,
write state/results/reports, or refresh allocation credentials. `report-only`
can update monitoring state and accepted results but never resumes or deletes
jobs. PAUSE reports queued/running/final state but does not process ended jobs,
write state/results, or submit; it still writes monitoring reports. A live lock
is never stolen automatically: inspect a stale lock before removing it.

Both shipped configs preserve their existing automatic-resume authority. Do
not enable auto-resume for a new campaign until its protocol is authorized.
The runner checks allocation, exact PBS project and duplicate live workdir
before qsub, keeps the allocation-refresh retry, and checks the returned job's
project. An unverified returned job ID is retained and escalated, never silently
treated as a failed submission that should be duplicated.

## Hooks

Hooks must be read-only scientific calculations. The runner supplies campaign
constants and shared lists after importing the module: SYSTEMS, STAGES,
STAGE_RULES, FOLDERS, ORIG, EOUT, FMAX_ACCEPT, FIX_TOL, NOW, attention and info.
Import core functions explicitly or with `from core import *`. No hook should
submit, archive, write state, or change a scientific setting.

| Function | Return and default |
|---|---|
| `structure_flags(name, kind, d, out)` | Append Chinese geometry evidence to `out`; return short row note. Default returns `''` and appends nothing. |
| `extra_columns(name, kind, d)` | Dictionary of report column values; `Ce 磁矩` fills the chain's existing magnetic-summary column. Default `{}`. |
| `accept_extra(name, kind, d)` | List of Chinese acceptance problems; empty means accepted. Default `[]`. |
| `results_rows(state)` | Complete result-table Markdown string. Default ordered name/E0/Fmax table. |

The D3 segmented policy also uses the legacy scientific `accept(name, d)` tuple
`(ok, description, E0, Ce_moments, Fmax)`, `stage4_ref`, `final_spin`, `spin_label`,
`n_ce3` and `spin_signs`. These are kept together in d3_hooks.py to preserve its
reference-energy and magnetic acceptance behavior. A campaign using segmented
mechanics can copy these scientific hooks and change its reference definitions.
Stage-5 layer interaction definitions can likewise be implemented in
`results_rows`: E_int = E(supported) - E(gas cluster) - E(Rh reference); the
historical per-Ce2Oy layer references were -3.267/2 and -6.008/2 eV. They are
scientific inputs, not core-library defaults.

Core `bottom_rh_disp(ref_fn, new_fn)` adapts D3's two-lowest-Rh-layer check to
Stage 7's `(symbols, positions, flags, cell)` structure representation.
`fixed_disp(d)` retains Stage 7's fixed-atom check. D3's first-force-block option
is implemented in its compatibility adapter; normal core parsing always uses
the last complete block. `incar_variant`, `archive`, `job_from`, `handle_held`
and retrying `qsub` are shared primitives, not standalone authorization to act.

## Local config

All local paths should be absolute. The provided stage7.local.json is ready for
this worktree; change `tool_folder` when the reviewed worktree is installed.
Every field below is required (the generator supplies the stated initial value).

| Key | Meaning / generated initial value |
|---|---|
| `campaign` | Remote campaign directory name; prompt substitution |
| `task_name` | `vanda-<campaign>-monitor` |
| `remote_folder` | `/scratch/junbotong/<campaign>` |
| `local_folder` | `<local campaign>/monitor`; reports, state, lock, records |
| `tool_folder` | Directory containing this reusable library |
| `remote_tool_folder` | `~/bin/vaspmon` |
| `campaign_config` | `<local campaign>/campaign.json` |
| `remote_config` | `campaigns/<campaign>.json` relative to remote_tool_folder |
| `project_root` | Local campaign folder; Claude working directory |
| `claude` | Existing D: Claude CLI executable (see example config) |
| `interval_h` | `5`; actual task repetition overrides it when available |
| `timeout_min` | `150`; takeover timeout |
| `expected_count` | Number of discovered inputs systems |
| `table_remote` | `results/table.md` relative to remote_folder |
| `energies_remote` | `energies.txt` relative to remote_folder |
| `table_local` | `<local campaign>/results/table.md` |
| `energies_local` | `<local campaign>/results/energies.txt` |
| `table_label` | `Results table`; hub label |
| `energies_label` | `Energies E0`; hub label |
| `toast_title` | `Vanda <campaign>`; title prefix |
| `protocol` | `<local campaign>/PROTOCOL.md`; authorized takeover rules |

The wrapper uploads the tool, chosen config and hooks each round. Upload
failure prevents remote execution. Three consecutive SSH/remote failures
trigger the repeated-failure toast. ATTENTION items retain the Stage-7 file-hash
deduplication; the takeover retains PID lock, timeout, stream-json records,
failed/empty/usage-limit detection and failure retry next round. `-DryRun`
builds the takeover prompt; `-Test` sends the original one-line CLI probe only
when explicitly requested. At DONE, both result files must download successfully
and the energy file must contain exactly expected_count numeric rows before
the task is disabled and hub done is set. `records.ps1` is dot-sourced by these
scripts; it requires their `$Cfg` context.

The protocol sections are REPORT, ACTIONS, ATTN, TOAST, FLAGS and HUB. The local
wrapper writes hub_status.json with updated/next, headline, table+tags,
attention, working, error, done and results under the existing generic hub
contract. The main session must register the actual scheduled task in the hub;
the tool does not modify the shared registry.

## Installation

From the directory containing vaspmon:

```bash
scp -r vaspmon vanda:~/bin/vaspmon
ssh vanda 'chmod +x ~/bin/vaspmon/vstat; ln -s ~/bin/vaspmon/vstat ~/bin/vstat'
```

Ensure ~/bin is on PATH. If ~/bin/vstat already exists, inspect it before
replacing it. Server-side files use standard library only. No package install
or Python environment is needed on Vanda.

## New campaign in five steps

1. Prepare local `inputs/<system>/` folders and the authorized calculation
   protocol. Run `new_campaign.py <remote-directory-name> <local-campaign-folder>`
   using the existing CatalystForge core interpreter. It refuses to overwrite
   existing configs/hooks and creates no environments.
2. Edit campaign.json: allocation, root, systems/job IDs, stage tags and
   acceptance markers, result paths, thresholds and resume limits. Keep
   report-only until automatic continuation is authorized.
3. Add scientific `structure_flags`, `accept_extra`, magnetic summaries and
   `results_rows` to hooks.py as needed. Check campaign.local.json paths and
   protocol. Upload the library/config/hooks with the local wrapper or scp.
4. Run `runner.py <config> --dry` on Vanda and inspect REPORT/ACTIONS/ATTN/HUB.
   Compare archived failures and normal trajectories before relying on a new
   scientific hook or automatic action. Run vstat for an independent overview.
5. Register the authorized cadence in Task Scheduler with the action
   `conhost.exe --headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File <tool>/local/monitor_local.ps1 -Config <campaign.local.json>`.
   Register the generic adapter and its status, records, results and read-only
   live query in the hub; verify its first real round and hidden execution.

## Verification and provenance

Parsing source: monitor_stage7.py in
`DynSMSI_stage7_first_CH_cleavage_20261015/monitor`. Extra primitives and the
segmented policy: monitor_d3.py in `D3_sensitivity_20261013/monitor`; stage-5
monitor and its final-SP builder were reviewed for shared mechanics and layer
energy definitions. No reference file was changed.

Historical checks retained in the policies: quota deaths (09-23), system holds
(09-15/20/23), NELM hits and SCF oscillation, watchdog/walltime stops, complete
free-atom force blocks, Ce intermediate moments / Rh moments, magnetic jumps,
stale WAVECAR, simultaneous death, PBS name mismatch, allocation expiry,
adsorbate desorption / recombination / H2 / O2, and resumed-stage OUTCAR choice
(10-21). Stage-7's 10-19 run_stage-definition preservation fix is retained.
The Stage-7 original behavior reports held jobs for takeover; D3's policy
retries system holds up to its configured ceiling.

`verify_archives.py <legacy.py> <tree> [<tree> ...]` imports the legacy parser
without writing its bytecode, then compares osz, forces_free, moments,
e_sigma0 and fatal_markers on every OSZICAR directory. It reports nonempty
coverage separately from equality. The supplied local trees actually contain
24 OSZICAR files (20 + 4), not the stated 78; only five contain OUTCAR.
`archived_vstat.md` contains the full local table, including incomplete inputs.
`ACCEPTANCE.md` records the commands and observed counts.

`verify_live_stage7.py <legacy.py> campaigns/stage7.json` performs the cluster
table comparison without running either monitor main(). It snapshots queue,
state, quota and allocation, caches file reads and job history, omits the
legacy final-results writer in memory and prohibits submissions. It compares
every table cell. A newly stopped system requiring action makes this check
incomplete, rather than authorizing an action. Run with `python3 -B` so neither
reference nor campaign directories receive bytecode.
