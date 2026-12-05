---
name: vanda-hpc
description: >-
  Operate the user's jobs on the NUS Vanda cluster (PBS) safely: ssh alias,
  allocation refresh with ~/hpc_login.sh, choosing the project code and queue,
  PBS script template with 72 h walltime and STOPCAR watchdog, home 40 G quota
  and scratch offload, diagnosing jobs that queue forever, die together or get
  held, pre-VASP node-health guards and bounded requeue of known-bad hosts,
  pausing and resuming campaigns, light-touch monitoring, and cleaning up
  staged files. Use for any Vanda / PBS / qsub / qstat / hpc project / amgr /
  walltime / queue / quota / scratch question in any project (Rh-CeO2,
  Dynamic-SMSI, RhoCodec, QoI). Triggers: Vanda, 投作业, 提交作业, 排队, 额度,
  allocation, 配额, walltime, 续算, 暂停计算, 服务器清理.
---

# Vanda HPC operations

Vanda is NUS's PBS cluster. This skill collects the operating rules the user
set and the failures already paid for. The project's own `AGENTS.md` and
science skills (for example `NUS-research-meeting`) decide **what** to compute.
This skill covers **how** to get it onto Vanda and back without incident.

## Connect

- Use `ssh vanda` only. The alias is defined in the Windows OpenSSH config.
  Never rebuild the host, user or key arguments, and never read, copy or print
  the private key.
- First check the connection:
  `ssh -o BatchMode=yes -o ConnectTimeout=15 vanda 'whoami; hostname'`.
  The expected user is `junbotong`. The login node name varies.
- The post-quantum warning banner is harmless.
- **An SSH failure is not a compute failure.** Login-node and shared-filesystem
  timeouts have happened while jobs ran normally. Never resubmit or kill a job
  because ssh failed. Check PBS history first.
- **"Permission denied (publickey…)"** (2026-10-23) means the key login itself
  was refused. Retry once, then try the relay (`ssh relay`, then `ssh vanda`
  from there). If both fail, tell the user: they log in with password + MFA and
  check `~/.ssh/authorized_keys`. Never inspect, copy or regenerate keys.

## Allocation: refresh it yourself

`ssh vanda` gives shell access. It does not prove a live allocation session:
the amgr session expires within hours. Before any `qsub` or continuation,
refresh it with the user's helper:

```bash
ssh vanda 'bash "$HOME/hpc_login.sh" > /dev/null 2>&1; hpc project'
```

- Never `cat` the helper and never print its output, because it may carry
  credential material. Read only the `hpc project` table.
- Do not ask the user to log in again (user, 2026-09-24:
  "我之前不是登录过了吗？为啥又要重新登录"). Only if the helper is missing or fails,
  ask the user to run `ssh -tt vanda amgr login` in a visible terminal.
- Read-only work (`qstat`, logs, file listings) needs no refresh.

**Choose the project code from the project's rules, never by habit.** Each
research line charges a different allocation:

| Work | `#PBS -P` |
|---|---|
| Rh-CeO2 paper reproduction (Yu 2025 Fig. 2d line) | `CFP03-CF-126` (group) |
| Dynamic-SMSI personal topic, stage 4 onward | `CFP04-CF-046` (**not** CFP03) |
| RhoCodec / QoI | as the project's `AGENTS.md` / monitor config states |

- Never fall back silently to `personal-junbotong`. It is far too small for a
  36-rank VASP job.
- Before `qsub`:
  - `hpc project` lists the code;
  - `junbotong` is among its users;
  - the CPU balance is positive;
  - the inspected script carries the exact `#PBS -P <code>` line.
- After `qsub`, `qstat -f <id>` must show `project = <code>`.
- Submitting a new calculation needs the user's authority for that
  calculation. A passed allocation gate is not permission.

## Queues (verified live 2026-09-30)

| Route queue | Goes to | Billing | Use for |
|---|---|---|---|
| `auto` (default) | `batch_cpu` (≤720 cpus, ≤240 h, 6 running/user), `batch_gpu` | charged | VASP production |
| `auto_free` | `cpu_serial` (1 cpu, 20 GB, ≤168 h, 32 running/user), `cpu_parallel` (≤160 cpus, 2 running/user), `gpu` (≤2 GPUs, ≤48 h, 2 running/user) | **free** (`queue_charge_rate = 0`) | Bader, chgsum and other serial post-processing; small GPU jobs |
| `autox` | `batch_cpux`, `batch_gpux` | charged | — |

- The 6-running-jobs limit on `batch_cpu` counts **all** of the user's
  projects (QoI jobs included); check `qstat -u junbotong` before promising a
  start. Multi-node jobs are allowed (`select=2:ncpus=36:mpiprocs=36`, used for
  NEB with 12 ranks per image).
- Execution queues are `from_route_only`. `qsub -q cpu_serial` is refused, so
  always submit to a route queue.
- Serial post-processing uses `#PBS -q auto_free` with
  `select=1:ncpus=1:mem=20gb`.
- `/Project_Storage` is not reachable from batch compute nodes. Run from
  `/scratch/junbotong/...` or home.

## PBS script

Start from `scripts/job_template.pbs`, the production script of 2026-09-30:

- walltime is `72:00:00` (user rule since 2026-09-22, reconfirmed 2026-09-28:
  "就应该是72h");
- the watchdog fires at 250200 s (69.5 h) and writes `LSTOP = .TRUE.` for
  relaxations or `LABORT = .TRUE.` for single points, so VASP ends cleanly with
  CONTCAR and WAVECAR on disk;
- `set -euo pipefail`, input existence checks, `module load intel/2021b`, and
  `OMP_NUM_THREADS=1`;
- each stage keeps `OSZICAR_<tag>` and `OUTCAR_<tag>` and exits non-zero when
  SCF or relaxation did not converge, so `Exit_status=0` means something.

**The walltime of a running job can be shortened but never extended.**
`qalter` to raise it returns Unauthorized. On 2026-09-28 six running jobs were
cut to 48 h and could not be restored, so an external watchdog had to be
improvised. Treat walltime edits to running jobs as irreversible. When the
user's wording is a question, confirm before touching them.

## Node-health preflight and bounded requeue

A PBS allocation can be valid while one allocated host is operationally
unhealthy. Distinguish two failure modes:

- **The node fails before the user script starts** (for example, repeated
  launch failures, no VASP output, and a PBS start error). A shell guard cannot
  catch this; use the existing qdel + unchanged resubmission procedure.
- **The node starts the user script but is known to be abnormally slow.** A
  script-level guard can reject the allocation before VASP consumes compute
  time or touches the calculation files.

### Incident-specific denylist

In the December 2026 C14 incident, GN-A40-065 carried the PBS comment
"Unable to clean up one or more cgroups". It was co-scheduled with another
user's job, and the affected band ran about 7× slower. Treat this host as
unhealthy for the affected campaign until a fresh check or cluster
administrator confirms recovery. This is an incident-specific denylist, not a
general rule that every cgroup warning makes a node unusable.

### Guard contract

For an affected multi-node VASP/NEB script, put the guard at the very start,
before VASP launch and before any operation that can modify POSCAR, CONTCAR,
WAVECAR, CHGCAR, OUTCAR, OSZICAR, or other calculation files:

1. Read the **full allocated host list** from the PBS node list (or the site's
   equivalent), normalize hostnames and deduplicate them. Do not inspect only
   the first hostname for a multi-node job. If the allocation list cannot be
   read or parsed, do not silently bypass the guard or start VASP.
2. If **any** allocated host matches the explicit campaign denylist
   (gn-a40-065 for this incident), do not start VASP and do not modify the
   calculation inputs, restart files, or outputs. Only the external guard
   metadata may be updated.
3. Release the current allocation, then schedule one retry after 900 seconds
   (15 minutes). Persist the attempt count across new PBS job IDs and stop
   after 6 attempts; on exhaustion, mark the run for manual review rather than
   looping indefinitely.
4. After each new submission, write the new PBS job ID and attempt count to
   the campaign state.json and submission log. The monitor must follow the
   latest ID, and the working directory must still have at most one live job.
5. If every allocated host passes, continue the original VASP script without
   changing the scientific inputs or run parameters.

### Placement and resource safeguards

- In this Vanda configuration, direct PBS node exclusion was not available for
  this incident. Pinning a two-node job also requires a compatible healthy
  same-switch pair; if no such pair is idle, the pinned job can remain queued
  without solving the placement problem. Do not leave a job pinned indefinitely
  while waiting for a pair that is not available.
- This guard is **execution-side rejection**, not scheduler-level exclusion.
  It rejects the named host but does not guarantee that two allocated nodes
  share a switch group. Validate topology separately whenever the job's MPI
  performance depends on it.
- The 15-minute delay must not hold an allocated compute node/CPU idle. Release
  the allocation before the delay and arrange the later submission outside
  the occupied job slot. If the implementation sleeps inside the allocated
  job, treat that as a resource-wasting defect and fix/test it before scaling.
- Test at least three simulated allocations: the bad host, a healthy host, and
  a multi-node list containing both. The bad-host case must exit before VASP
  and before calculation-file writes; the healthy case must proceed; a mixed
  allocation must be rejected.
- A queued (Q/Pending) job has not run this check yet. A live job submitted
  with an older script does not inherit a later script edit; the guard applies
  only to subsequent submissions.

## Diagnose in this order

1. **Several jobs died in the same minute, or you see Exit −3 / "job held,
   too many failed attempts to run" / `No space left on device`:** check the
   home quota first. See below. If the quota is fine and the held job never
   wrote output (Exit −10 on 2026-10-26), it was a node start failure: qdel and
   resubmit unchanged. If the "simultaneous" jobs all stopped at NELM, it is an
   SCF limit, not a cluster event.
2. **A job queues for a long time:** run
   `qstat -Qf batch_cpu | grep state_count`. `qstat -a` shows only your own
   jobs, so an empty-looking queue is an illusion (195 jobs were queued when it
   looked empty). An empty `Resource_List.am_job_cache = "{}"` only means the
   job has not started. It does not mean the allocation expired; `hpc project`
   decides that. Core count is rarely the cause.
3. **A node-side failure or slowdown:** if PBS fails before the user script
   starts, use qdel and resubmit unchanged; the script-level guard cannot
   catch pre-script launch failures. If a known-bad host starts the script but
   runs abnormally slowly, use the pre-VASP host guard above. Pin a healthy
   host only when a compatible placement is actually available, and remove
   the pin once the cluster recovers.
4. **`Exit_status=0`:** this is not proof of a result. A watchdog stop exits 0
   too. Check the final-segment SCF, the complete force block and the
   project's evidence gates.

## Home quota (40 G hard) and scratch

- Home is `/home/svu/junbotong`, with a hard limit of 40 G. Exceeding it
  killed three VASP jobs at once (2026-09-23) with no VASP error. Dependent
  jobs then failed 21 times and were put on system hold, which the user cannot
  release; the only fix was `qdel` and resubmit.
- To check it:
  - `hpc space` reads the quota file, which refreshes about hourly and lags;
  - `du -sb --apparent-size ~` is live but takes minutes on NFS.
- Scratch is `/scratch/junbotong`, 500 G.
- **Offload:** `scripts/offload_to_scratch.sh <run-dir>...` (also on Vanda at
  `~/Rh_CeO2_personal/Dynamic_SMSI_stage2_interfaces_20260910/offload_to_scratch.sh`)
  moves WAVECAR and CHG of **finished** runs to
  `/scratch/junbotong/home_offload/<same path>`. It verifies the copy, leaves a
  symlink, and logs to `MANIFEST.tsv`. CHGCAR stays for Bader.
- **Budget:**
  - a spin-polarised Rh36Ce4O6 single point at 500 eV and Γ 6×6×1 writes a
    3.2 G WAVECAR;
  - a 400 eV, 4×4×1 relaxation writes a 1.1 G WAVECAR and 0.4–1.1 G of CHG.
  - Before a batch, estimate its output, and offload first if home has less
    than ~10 G free.
  - Monitors auto-offload above 85 % and stop submitting above 95 %.
- Write large restart files only for accepted checkpoints and final states.

## Monitoring, pausing, resuming

- **Monitor lightly.** Use PBS state and OSZICAR while a job runs, and read
  the full OUTCAR only at milestones. Frequent shared-filesystem reads caused
  ssh and I/O timeouts.
- **Status questions ("计算进度"): run `vstat`.** Do not compose
  `qstat | grep` / `grep F= OSZICAR` one-liners:
  `ssh vanda 'vstat /scratch/junbotong/<campaign>/inputs'`.
  - It is installed at `~/bin/vstat` → `~/bin/vaspmon/` (source:
    `scripts/vaspmon/`, README there). It finds every folder with an INCAR.
  - One row per calculation:
    - PBS id, state and elapsed time; stage;
    - ionic steps, SCF steps, F and E0, Fmax on free atoms, magnetisation;
    - converged (single points: SCF finished inside NELM);
    - time since OSZICAR changed; fatal markers;
    - NEB images relative to image 00.
  - Footer: home and scratch quota, and the allocation (refreshed silently).
  - It reads only the OUTCAR tail. 20 jobs take about 7 s. `--json` gives the
    same data as JSON.
  - Fmax and E0 come from the current OUTCAR, often the final single point, so
    Fmax can differ from the relaxation value a monitor accepted.
- **Scheduled monitors** follow the `monitor-script-rules` skill and are
  registered in the 监控总台 (`D:\Research\Monitor`). The Rh-CeO2 cadence is
  every 5 h.
  - **A new campaign uses `vaspmon`**: `runner.py <campaign.json>` with an
    optional hooks module, `local/monitor_local.ps1 -Config <campaign.local.json>`
    and the generic `local/claude_takeover.ps1`. Start one with
    `new_campaign.py`, then edit the config. Do not write a new 850-line monitor.
  - Ported examples: `campaigns/stage7.*` (chain policy, report-only) and
    `campaigns/d3.*` (segmented relaxation, auto-resume).
  - On 2026-10-27, stage 7 (296 lines of config and hooks) gave a REPORT table
    identical to the 862-line `monitor_stage7.py` on all 20 live jobs.
  - `verify_live_stage7.py` is the parity check to reuse when porting an old
    monitor.
- **Pausing a campaign** takes all three steps:
  1. `touch <root>/monitor/PAUSE` on Vanda;
  2. `Disable-ScheduledTask <task>` on Windows, otherwise the monitor
     resubmits the stopped jobs and starts a takeover;
  3. write `LSTOP = .TRUE.` into STOPCAR for running relaxations (they finish
     the ionic step and keep CONTCAR/WAVECAR), and `LABORT = .TRUE.` for
     single-point chains.
- **Resuming** waits for the user's explicit instruction.

## Clean up after yourself

The professor's allocation may be used freely, but nothing the agent staged may
stay on Vanda. This covers venvs, dataset copies, scripts, logs and staging
directories (user, 2026-09-06).

1. Keep a manifest of what you created, for example `hpc/VANDA_MANIFEST.md`.
2. Copy the results back and verify the file count and SHA-256 against
   `sha256sum` on the server.
3. Delete the staging directory and confirm with a listing.

Calculation directories that belong to a research project, such as VASP runs
and their inputs, are the project's own and follow its archive rules, not
this cleanup rule.

## Software on Vanda (last verified 2026-09)

- VASP 6.3.2 (VTST, solvation, BEEF):
  `/nfs/home/svu/junbotong/software/vasp/NUS_HPC_VASP/vasp_632_vtst_solpp_beef_std`
  with `module load intel/2021b`.
- Bader: `/nfs/home/svu/junbotong/opt/bader-1.05/bader`
- VTST scripts: `/nfs/home/svu/junbotong/opt/vtstscripts`, identical to
  `henkelmangroup/vtstscripts` main on 2026-10-19 and on PATH through
  `~/.bashrc.d/30-vtst.sh` (`nebmake.pl`, `nebef.pl`, `nebresults.pl` work;
  `nebmake.py` cannot parse VASP CONTCARs, so use the `.pl` scripts). A GitHub `curl`
  on the login node hung until ssh reset (2026-10-19), so download locally and `scp`. No gnuplot, so
  `nebresults.pl` writes the data but no plot. No system VASP/VTST module exists.
- VASPKIT: `~/bin/vaspkit` (1.5.1)
- Post-processing conda env: `/home/svu/junbotong/software/conda-envs/vasp-post`
- POTCAR, WAVECAR, CHGCAR and VASP binaries stay on the server. Never put
  POTCAR in a synced folder, a repository or Dropbox.

See `references/incidents.md` for the dated incident record behind each rule.
