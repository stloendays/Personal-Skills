# Dynamic-SMSI on Vanda: step-by-step procedures for an agent

Written 2026-11-10 for Codex and any agent that continues this project. It turns the rules in the playbook
([`dynsmsi-vasp-playbook.md`](dynsmsi-vasp-playbook.md)) into procedures with exact commands.
Follow the steps in order. When a step says **STOP and ask the user**, do not guess: write what you found and the
decision that is needed, in Chinese, and wait.

Language and tone for every message to the user: Chinese, result first, short, no risk/caveat tail
(the user: "之后都用中文汇报"). Technical words (NEB, CI-NEB, INCAR, PBS) stay in English.

---

## 0. The six rules that cost the most when broken

1. **Same parent, same step.** An NEB final state (FS) must be the direct product of its initial state (IS) on the
   same parent slab/cluster: only the transferred H moves far. Check with `dist.pl` (procedure E). Two NEB D bands
   and one planned NEB B failed this (2026-11-06 to 11-10).
2. **No hand-made NEB paths.** Never place intermediate images or keyframes by hand ("不要用手动插值的方式做").
   Fix the endpoints, interpolate with IDPP via `build_neb.py`.
3. **The newest output is the truth.** Read the newest `OUTCAR_<stage>*` segment and the newest CONTCAR; old
   segments gave a false "not converged" before (10-21).
4. **Never mix conventions in one comparison:** same cell, same parent, same k mesh, same smearing, same ENCUT (450).
5. **One live job per directory.** Before any `qsub`, check that the directory has no queued or running job
   (11-10: PBS requeued an old NEB into the directory of its resume job).
6. **Reject known-bad hosts before VASP starts.** For affected NEB scripts, follow the
   vanda-hpc Skill's "Node-health preflight and bounded requeue": inspect every allocated host,
   reject GN-A40-065 before touching calculation files, delay a retry by 900 s, cap it at
   6 attempts, and persist the latest PBS ID and attempt count. A queued job has not reached
   this check; a running job submitted with an older script does not inherit it.

---

## 1. Where everything is

| What | Path |
|---|---|
| Local project root | `D:\OneDrive - National University of Singapore\ComputeChem` (shared rules: `AGENTS.md` there) |
| Current stage (local) | `...\ComputeChem\DynSMSI_stage7_first_CH_cleavage_20261015\` |
| Current stage (Vanda) | `/scratch/junbotong/Dynamic_SMSI_stage7_first_CH_cleavage_20261015/` |
| Endpoint directories (Vanda) | `<stage>/inputs_3x3/<system>/` (A, B, C on Rh(111) p(3x3); D on CeO2(111) p(2x2)) |
| NEB directories (Vanda) | `<stage>/neb_3x3/<M>_neb/` (00 = IS, 01 through IMAGES = intermediate images, IMAGES + 1 = FS); failed bands are kept as `<M>_neb_run*` |
| Plan and history | local `next_steps\PLAN_20261029_advisor_3x3.md` (sections 10-12 are the latest decisions) |
| Every qsub and manual action | Vanda `<stage>/SUBMISSION_stage7.txt`; local `monitor\monitor_actions.md` |
| Monitor | local `monitor\monitor_stage7.py` (authoritative copy; uploaded each run), state on Vanda `<stage>/monitor/state.json`, last report local `monitor\status_latest.md` |
| Server-side monitor (since 2026-11-20) | Vanda `<stage>/monitor/server/server_monitor.pbs`: auto_free 1-core job `s7mon` that ssh's to stdct-login-01 (compute nodes lack `hpc`), runs `monitor_stage7.py` and requeues itself with `qsub -a` (+`INTERVAL_H`, 5 h); crontab is forbidden. Stop: `touch monitor/server/STOP`. Log `monitor/server/server_monitor.log`. Resumes no longer need the laptop |
| Endpoint CONTCARs used for analysis | local `results\raw_3x3\<system>\CONTCAR` |
| Builders | `build_3x3.py`, `build_D_3x3_endpoints.py`, `build_D11_D12_onD10_20261110.py`, `build_B13_fromB5b_20261110.py`, `build_neb.py` |
| VASP binary | `/nfs/home/svu/junbotong/software/vasp/NUS_HPC_VASP/vasp_632_vtst_solpp_beef_std` |
| VTST scripts (on PATH) | `~/opt/vtstscripts/` (`dist.pl`, `diffcon.pl`, `nebef.pl`, `nebresults.pl`, `nebbarrier.pl`) |
| Local Python | `cfpy` (CatalystForge venv: ase, numpy, matplotlib); OVITO renders `ovpy`. On Vanda only `python3` without ase |
| Project code | `CFP04-CF-046` (Dynamic-SMSI); `CFP03-CF-126` is the older paper reproduction |
| Notes for the user | Notion page "计算化学｜VASP、Rh–CeO₂、表面吸附与 SMSI"; GitHub `stloendays/Computational-Chemistry` (small files only) |

Model letters in stage 7 (since 2026-10-29): A = Rh(111); B = Ce4O6 layer/Rh(111); C = Ce2O3 cluster/Rh(111);
D = Ce2O3 cluster/CeO2(111). Current pairs (2026-11-10): NEB A = A1 -> A2; NEB B = B5b -> B13; NEB C = C10 -> C9;
NEB D = D9 -> D11. Parents: A0, B11 (B5b registry), C0, D10.

---

## 2. Start of every task (always)

1. Read `ComputeChem\AGENTS.md`, then the newest section of `next_steps\PLAN_20261029_advisor_3x3.md`, then
   `monitor\status_latest.md` and the tail of `monitor\monitor_actions.md`.
2. Check the connection (read-only):
   ```bash
   ssh -o BatchMode=yes -o ConnectTimeout=15 vanda 'whoami; hostname'
   ```
   - The login banner may say "URGENT MAINTENANCE NOTICE". If the command still prints `junbotong`, continue.
   - "Permission denied (publickey...)": retry once. If it fails again, Vanda is down or in maintenance. Do not touch
     keys, do not ask for passwords; tell the user and stop.
3. Live job list:
   ```bash
   ssh vanda 'qstat -u junbotong'
   ```
   For a queued job, `qstat -f <id> | grep comment` says why it waits ("running job limit" = the 6-job cap).
4. Before any `qsub` (never needed for reading):
   ```bash
   ssh vanda 'bash "$HOME/hpc_login.sh" > /dev/null 2>&1; hpc project'
   ```
   Never `cat` that script and never print its output. Require `CFP04-CF-046` in the table with a positive balance.
5. For every affected NEB submission or automatic requeue, inspect the exact PBS script that will
   be submitted and confirm the pre-VASP host guard is present. It must inspect the complete
   allocation host list, reject GN-A40-065 before modifying band files, and preserve the
   900-s / 6-attempt limit. A job in Q has not executed the guard. After a retry, reconcile
   the newest PBS ID and attempt count in monitor/state.json and SUBMISSION_stage7.txt
   before the monitor treats the band as running.

---

## 3. Procedure A: progress report

1. **Resume stopped jobs during the inspection.** Junbo's instruction on 2026-12-03 was “如果检查发现了，就可以直接开始续算”. On both chat status checks and scheduled inspections, resume a stopped, unconverged relaxation or already authorized NEB with usable restart files during that check. Keep the existing physics and band type. A future `s7mon` slot provides a fallback. Honor an explicit read-only instruction for a particular check.
   - Match the working directory in live PBS records (`PBS_O_WORKDIR`). A queued, running, exiting or held job already owns that directory. For a stopped job, read `qstat -xf <old-id>` and the last PBS/VASP output. A watchdog stop can have `Exit_status = 0` and still end with `NEB NOT converged`.
   - For a relaxation, check its latest valid CONTCAR. For an ordinary NEB, use INCAR's `IMAGES` to verify every intermediate image's CONTCAR and the WAVECAR/CHGCAR required by the existing settings. Keep the endpoints, image count and physics. The failure-specific checks in procedures B and F still apply.
   - Refresh the allocation as in section 2, then trigger the existing server monitor immediately:
   ```bash
   ssh vanda 'cd /scratch/junbotong/Dynamic_SMSI_stage7_first_CH_cleavage_20261015/monitor && python3 monitor_stage7.py'
   ```
   Its shared `monitor/lock` also covers scheduled runs. If another instance holds the lock, verify its outcome in PBS and `monitor/state.json` before retrying. Upload the local `monitor_stage7.py` first if it was edited (`scp` it into that `monitor/` directory). Edit only the local copy, then upload: a local monitor run uploads its copy, so an edit made only on Vanda is lost at the next run (the 12-08 `C5img_ci` entry vanished on 12-10 at 10:42 and that CI-NEB went untracked). Before uploading, compare the Vanda md5 with the local copy; if Vanda holds something the local copy lacks, merge it into the local copy first.
   - Verify the new ID, working directory and state with `qstat -f <new-id>`, and match the NEB's `jid` in `monitor/state.json`. Check the server's `SUBMISSION_stage7.txt` entry and record the old/new IDs and restart point in local `monitor/monitor_actions.md`. Report `Q` as queued, `R` as running, and new ionic progress only after the current output records it. If submission is refused, check the queue and the monitor's reason. Preserve any `*_before_rN` backups already made when retrying with the prepared inputs.
2. Per running relaxation: ionic steps and last energy
   `grep F= <dir>/OSZICAR | tail -2`; SCF steps in the current ionic step
   `awk '/F=/{n=0;next}/^(DAV|RMM)/{n++}END{print n}' <dir>/OSZICAR`.
3. Per NEB: `cd <stage>/neb_3x3/<M>_neb && nebef.pl` gives a quick image, force, and energy snapshot.
   While files are being written, align each image's OSZICAR E0 with the VTST OUTCAR `FORCES: max atom, RMS` record
   at the latest complete ionic step common to the whole band. Keep the energy-peak image and the maximum-force image
   distinct in the report. Use the force threshold from INCAR (0.05 eV/A for the current C bands).
   Junbo's instruction for each scheduled check is “你之后的监控任务也要报告趋势” (2026-12-03). Send one short Chinese trend per band to the current conversation every five hours, including while jobs progress normally. Compare with the previous check in the conversation or the same PBS run in `monitor/monitor.log`. State how many common ionic steps finished and identify the image with the largest force.
   For each comparable step, take the maximum across all intermediate images of the first number after `FORCES: max atom, RMS`. Report the direction across two adjacent, equally sized groups of up to five complete steps using their medians, and give the recent values if they show a rebound or oscillation. Compare with the force target from the active INCAR. For a new run, give the saved old step and new segment step separately. With too few complete steps, report the available observations, current SCF activity or PBS queue state and retain the last verified baseline.
   On every C10/C14 poll, report the job's actual `exec_host` and requested `Resource_List.place` from `qstat -xf -F json <jid>`. Count distinct physical hostnames before the slash in each chunk. Pair each image's OUTCAR `Iteration i(j)` and `LOOP: ... real time` in seconds with the same OSZICAR electronic iteration. The Stage 7 monitor writes `monitor/records/C10_<jid>_scf_seconds.csv` and `C14_<jid>_scf_seconds.csv`; the Windows monitor copies the tables locally. Link the full table per job and give per-image medians over identical ionic/electronic indices in the most recent five complete ionic steps, with the number shared. Blank cells carry no measured duration. Queued jobs have no assigned host or new SCF times.
   A sustained rebound calls for comparing the per-image energies, bond distances and atoms carrying the force with a [historical geometry](#historical-neb-geometries). A low band force is a reason to inspect that step. The routine restart still uses the latest valid CONTCARs.
   A PBS job can start twice under the same ID. Check `qstat -f <jobid>` for `run_count` and `stime`, and its `.o<jobid>` for both launch lines. If it reran, compare every image's input POSCAR and first evaluated coordinates with the previous segment's archived CONTCAR and the original interpolation. Restart the step count at this launch. Report steps in a queued directory as previous output until the current attempt has written all images.
   At a completed exit, store the actual bytes of every intermediate CONTCAR together with both unchanged endpoints and the inputs outside the live band. On C2 and C5img the PBS exit profiler writes `monitor/checkpoint_archive/exits/<band>/<job-id>/step_<n>_<hash>.zip`. Read back each structure and compare its SHA-256, including when a manual check finds the job finished while PBS is unreachable. If the exit archive is missing, copy the completed files immediately. Before copying, ensure each OUTCAR has its footer, all OSZICARs agree on the final step and the files still belong to that execution.
4. Report in Chinese as two tables (finished / not finished) plus "what blocks the critical path". Never call a
   running NEB "done"; the highest image of an ordinary NEB is an "普通 NEB 估计", not a barrier.

---

## 4. Procedure B: a relaxation stopped - diagnose and resume

Read in this order: the job's `.o<jobid>` (lines `stage=... rc=`), `vasp_stageB_relax*.out` tail, newest OUTCAR tail.

| What you see | Meaning | Action (do it yourself) |
|---|---|---|
| `watchdog_stop` or walltime, ionic steps written | normal 72 h stop | Resume from CONTCAR (steps below) |
| `RELAX NOT converged` (exit 4) | NSW reached | Resume from CONTCAR |
| `SCF NOT converged` (exit 3) or NELM hit | SCF struggle | Resume; if it repeats, raise NELM or switch ALGO (Normal <-> All, keep ALGO Normal when reading a WAVECAR) |
| "No space left on device", "ZBRENT: fatal", "BAD TERMINATION", segfault, PBS Exit < 0 | interrupt | Resume from CONTCAR (ZBRENT twice in a row: switch to FIRE, `IBRION 3, POTIM 0, IOPT 7`) |
| EDDDAV/ZHEGV, "not hermitian", BRMIX | SCF breakdown | Resume from CONTCAR without reading the WAVECAR (ISTART 0, ICHARG 2) or change ALGO |
| "Error reading item", exit 2 | input error | Fix the input (often a per-species list such as LDAUL) - this is a build bug, record it |
| No new ionic step since the last resume | stuck | **STOP and ask the user** with the evidence |
| CH4 desorbed, dissociated by itself, H2 formed, CH3 left its site, layer slid | a physical result | Do not resume. **Report to the user** with distances |

Resume steps (keep every old file; numbers N continue from `state.json` "auto_n"):
```bash
cd <dir>
for f in POSCAR CONTCAR; do cp -p $f ${f}_before_rN; done
cp CONTCAR POSCAR
sed -e 's/^ISTART.*/ISTART = 1/' -e 's/^ICHARG.*/ICHARG = 1/' INCAR_stageB_relax > INCAR_stageB_relax_rN   # ICHARG 0 if no CHGCAR
# job_resume_rN.pbs = job.pbs with run_stage stageB_relax_rN and '#PBS -N s7rN_<first 10 chars of name>'
qsub job_resume_rN.pbs
```
Then write the new job id and `auto_n` into `state.json`, and append one line to `SUBMISSION_stage7.txt`
(`<ISO time> [codex] <system> <jobid>: <why>`). Same ENCUT, U, ISPIN, k points, smearing, EDIFFG, fixed atoms, 72 h.
Intermediate magnetic moments are ignored (supervisor 11-06); do not stop a job for them.

---

## 5. Procedure C: accept an endpoint

The monitor does this automatically; check by hand when the user asks or the monitor flags something.
All of these must hold:
1. "reached required accuracy" in the newest `OUTCAR_stageB_relax*`.
2. Max force on free atoms <= 0.02 eV/A (fixed atoms excluded).
3. Fixed atoms did not move against `POSCAR_start` / the first POSCAR.
4. Each Ce moment is ~0 (Ce4+) or ~1 (Ce3+), none between 0.3 and 0.8; |m(Rh)| <= 0.3; the final Ce3+ count equals
   the parent's (B: 4, C: 2, D: 2 for CH4* states).
5. Adsorbate intact (4 C-H for CH4*; 3 C-H plus the separated H for dissociated states; no H-H < 0.9 A).
6. **Oxide layer on Rh (model B): no rigid slide.** Compute it locally with `cfpy`:
   ```python
   import numpy as np
   from ase.io import read
   from ase.geometry import find_mic
   a, b = read('POSCAR_start'), read('CONTCAR')          # start and end of the same relaxation
   s = a.get_chemical_symbols(); rh = [i for i, x in enumerate(s) if x == 'Rh']
   top = [i for i in rh if a.positions[i, 2] > a.positions[rh, 2].max() - 0.5]
   lay = [i for i, x in enumerate(s) if x in ('Ce', 'O')]
   vl = find_mic(b.positions[lay] - a.positions[lay], a.cell)[0][:, :2].mean(0)
   vr = find_mic(b.positions[top] - a.positions[top], a.cell)[0][:, :2].mean(0)
   print('layer slide %.2f A' % np.linalg.norm(vl - vr))
   ```
   More than about 0.2 A: **STOP and report** - the parent and every endpoint of that model must be rebuilt on the
   new registry (as B11/B13 after B5b slid 0.63 A).
7. Energy = E0 (sigma->0) of the last ionic step of the converged relaxation. E_ads = E(CH4*) - E(parent) - E(CH4,g);
   dE = E(FS) - E(lowest CH4* of the same model).

---

## 6. Procedure D: build a new endpoint

1. Start from the accepted CONTCAR of the closest state on **the current parent** (`results\raw_3x3\<name>\CONTCAR`,
   or download it). Never start from a structure on an old parent or old registry.
2. Change as few atoms as possible. For a first C-H cleavage FS next to a CH4* state: move only the H whose C-H
   points at the acceptor O, onto that O at 0.98 A along the O -> old H direction; leave the CH3 where it is and let
   the relaxation decide (examples: `build_D11_D12_onD10_20261110.py`, `build_B13_fromB5b_20261110.py`).
3. Keep atom order, selective dynamics (same fixed atoms) and the cell; bottom atom at z = 0.
4. Inputs on Vanda: copy KPOINTS, POTCAR, POTCAR.spec from the source system; INCAR_stageB_relax from a system of the
   same model with only the SYSTEM line changed; **rebuild LDAUL/LDAUU/LDAUJ (and MAGMOM if present) from the POSCAR
   species line**; job.pbs = `inputs_3x3/B11_ref_fromB5b/job.pbs` with a new `#PBS -N s73_<short>` name.
5. Electronic start: copy WAVECAR (+ CHGCAR) of the source system; ICHARG 1 with CHGCAR, ICHARG 0 with WAVECAR only;
   ALGO Normal.
6. Check: `dist.pl <source>/CONTCAR <new>/POSCAR` on Vanda; for a C-H cleavage FS it should be about the H move
   (B13: 2.24 A, D11: 1.87 A).
7. Starting a new calculation is a user decision: **ask first** unless the user already said to build it.
   After `qsub`: SUBMISSION line, add the system to `SYSTEMS3` in `monitor_stage7.py` with its job id and kind
   (`ref`, `ch4`, `dis`, `sup`), and to `NEB_NEXT` if it is an NEB endpoint. CO2-round states go to `SYSTEMS_CO2`
   with kinds `co2` (CO2* or carbonate), `cof` (CO* + O*), `vac` (O-vacancy parent) or `gas`; the CH4 kinds would flag
   the O of CO2/CO as an oxide atom leaving the surface.

---

## 7. Procedure E: build an ordinary NEB (only after both endpoints are accepted)

### E1. Endpoint check with dist.pl (mandatory, user 2026-11-10)

On Vanda, in `<stage>/inputs_3x3`:
```bash
dist.pl <IS>/CONTCAR <FS>/CONTCAR            # raw distance
```
Then build locally (E2) and check the matched pair and the images on Vanda after upload (E3):
```bash
cd <stage>/neb_3x3/<M>_neb
n_images=$(awk -F= 'toupper($1) ~ /^[[:space:]]*IMAGES[[:space:]]*$/ {print $2+0; exit}' INCAR)
last=$(printf '%02d' "$((n_images + 1))")
dist.pl 00/POSCAR "$last/POSCAR"             # after H matching
for ((k=0; k<=n_images; k++)); do
  dist.pl "$(printf '%02d' "$k")/POSCAR" "$(printf '%02d' "$((k+1))")/POSCAR"
done
```
Then which atoms carry the distance (local, `cfpy`):
```python
import numpy as np
from ase.io import read
from ase.geometry import find_mic
I, F = read('00/POSCAR'), read('<FS directory>/POSCAR')  # FS directory = IMAGES + 1
s = I.get_chemical_symbols(); C = s.index('C')
d = find_mic(F.positions - I.positions, I.cell)[0]
print('C lateral %.2f  vertical %+.2f' % (np.linalg.norm(d[C, :2]), d[C, 2]))
for i in np.argsort(-np.linalg.norm(d, axis=1))[:8]: print(i, s[i], '%.2f' % np.linalg.norm(d[i]))
```
Decision:
| Result | Meaning | Action |
|---|---|---|
| Only the transferred H moves > 1 A, or C moves mainly down (lateral < ~1 A) | one elementary step | build the NEB |
| C lateral >= ~2 A (CH3 goes to another site) | FS contains a CH3 migration: two steps | **do not build**; rebuild the FS next to the IS (procedure D) and tell the user |
| Slab/layer atoms move more than a few tenths of an A | IS and FS on different parents/registries | **do not build**; re-relax the FS on the IS's parent |
| Raw distance much larger than matched distance | only H atom order | fine, `build_neb.py` matches H |

Reference numbers: A1 -> A2 4.49 A (C lateral 0.58, vertical -1.73) OK; C10 -> C9 5.79 A (0.50 / -2.38) OK;
D9 -> D7 5.52 A (2.35 lateral) rejected; B5b -> B12 7.92 A (3.96 lateral) rejected; D9 -> D11 1.87 A OK;
B5b -> B13 2.24 A OK. The total alone does not decide - look at the C motion.

### E2. Build locally

Put both accepted CONTCARs under `results\raw_3x3\<name>\CONTCAR` and a local copy of the IS input folder
(INCAR_stageB_relax, KPOINTS) under some `<inputs dir>\<IS>\`. Then:
```powershell
cfpy build_neb.py --pair <M> <IS> <FS> --raw results\raw_3x3 --out next_steps\neb_3x3 --inputs <inputs dir>
```
It matches the H atoms (the C-H that points at the acceptor breaks), unwraps, interpolates by IDPP (six intermediate
images by default; use the approved `--nimages` for the run), and writes
INCAR (relaxation INCAR + IMAGES set by the run, SPRING -5, LCLIMB .FALSE., ICHAIN 0, IBRION 3, POTIM 0, IOPT 7, EDIFFG -0.05,
NSW 500, ISTART 0, ICHARG 2, LCHARG .FALSE., KPAR 2, NCORE 6), KPOINTS, ENDPOINTS, job_neb.pbs (2 nodes, 72 h), and
prints the largest moves and the shortest atom pair in the images. Shortest pair < 0.9 A: **stop** and inspect the
mapping, endpoint, and affected image.

### Preflight for the built band

Run the read-only checker locally on the staged input copy:

```powershell
& 'D:\Research\CatalystForge\ml_env\Scripts\python.exe' -B 'D:\Research\Personal-Skills\NUS-research-meeting\scripts\validate_neb_inputs.py' '<local NEB directory>'
```

Check numbering against INCAR, species and atom counts, the common lattice, Selective Dynamics flags and fixed
directions, and the nearest periodic pair in each POSCAR. The checker reports the preceding-image distance and uses
the existing 0.9 Å overlap threshold. Review the H mapping and per-atom displacement from E1 for chemical identity
within each element block and compare the staged endpoints to the two accepted CONTCARs.
Record the source endpoint identities, IMAGES, IDPP mapping, and VTST distances with the submission.
For VTST-specific INCAR tags, confirm the configured VASP executable is the project VTST build.
The acceptance sequence remains ordinary NEB, path review, then CI-NEB when authorized in G. The structural and
evidence checks are adapted from the [Codex slab workflow](https://github.com/Nanhuai-X/codex-vasp-skill/blob/main/skills/slab-workflow/SKILL.md).

### E3. Stage on Vanda and submit

```bash
S=/scratch/junbotong/Dynamic_SMSI_stage7_first_CH_cleavage_20261015
test -e $S/neb_3x3/<M>_neb && echo "exists - archive it first, never overwrite"
# upload next_steps/neb_3x3/<M>_neb and neb_profile.py (scp -r), then on Vanda:
cd $S/neb_3x3/<M>_neb
n_images=$(awk -F= 'toupper($1) ~ /^[[:space:]]*IMAGES[[:space:]]*$/ {print $2+0; exit}' INCAR)
last=$(printf '%02d' "$((n_images + 1))")
cp ../../inputs_3x3/<IS>/POTCAR .
cp "$(ls -t ../../inputs_3x3/<IS>/OUTCAR_stageB_relax* | head -1)" 00/OUTCAR
cp "$(ls -t ../../inputs_3x3/<FS>/OUTCAR_stageB_relax* | head -1)" "$last/OUTCAR"
# Ce-containing band: MAGMOM 1 on every Ce, 0 elsewhere, in POSCAR species order
sp=($(sed -n 6p 00/POSCAR)); nn=($(sed -n 7p 00/POSCAR)); mg=''
for i in "${!sp[@]}"; do v=0; [ "${sp[$i]}" = Ce ] && v=1; mg="$mg ${nn[$i]}*$v"; done
sed -i '/^MAGMOM/d' INCAR; echo "MAGMOM =$mg" >> INCAR
touch STAGEA_DONE                      # stage A is not run (user 11-09)
qstat -u junbotong                     # rule 5: nothing else may run in this directory
qsub job_neb.pbs
```
Every `job_neb.pbs` carries `#PBS -r n` (after `#PBS -j oe`). The script always starts from POSCAR, so a rerunnable job
that PBS requeues after a server outage silently restarts the band from its first geometry and overwrites the
CONTCARs: NEB C 1525494 on 11-10, C14 1659570 on 12-04 (224 steps lost, recovered only from the midnight snapshot).
For a job already running without it: `qalter -r n <jid>` (walltime untouched).
Record the dist.pl numbers and the job id in SUBMISSION, and add the path to `NEB3` in `monitor_stage7.py`.
A CI-NEB key in `NEB3` ends in `_ci` (`B_ci`, `C5img_ci`, `C5img45_ci`); the monitor raises the convergence ATTENTION
only for such keys (`C5img_45ci` would have converged unnoticed, 12-10). To rename a key, change `NEB3`, `state.json` and
the band key in `job_neb.pbs`; never qdel and resubmit a running job for a name.
Images start from scratch (ISTART 0), or - for a Ce band whose images lose Ce3+ - from the endpoint WAVECAR **and CHGCAR**
(ISTART 1 / ICHARG 1, 01-03 IS, 04-06 FS, NBANDS = endpoint; B r2 11-14 kept 4 Ce3+ to convergence). Never a WAVECAR-only
seed (ICHARG 0): far images exploded on 10-26 and again on 11-20 (C 1595966, 10 h without an ionic step).
If the band geometry was shaped on a wrong electronic state, rebuild it from IDPP before seeding (C, 11-20).
A CI-NEB resumed on the converged band reads each image's own WAVECAR (ISTART 1 / ICHARG 0, same geometry): A_ci, B_ci
and C5img_ci all converged their first SCF with the endpoint moments (C5img_ci 2.01-2.07). A segment band (new IDPP images
between two ordinary images) has no matching CHGCAR, because the ordinary NEB runs with LCHARG .FALSE.. From scratch it
failed on C5img45_ci 1731593 (12-10): 6 h 42 min without one ionic step, 275-290 SCF steps per image, E -306.0 to
-308.5 eV against -309.2 eV at the ends, moments 1.2/1.6/1.2 against 2.0. The alternative is the ordinary step's WAVECAR
of the nearer segment end (0.7-1.4 A away, unlike the far-image failures above). That seed (1734512, 12-11) gave
ionic steps within hours; images 01/02 sat at 2.0 and image 03 at about 1.0 mid-run.

**First-hour SCF check for every new band.** About one hour after the start, read each image's OSZICAR. If no image can
finish its first SCF (NELM reached, hours without one ionic step), the band cannot run: report it. Magnetic moments and
the Ce3+ count during the run are **not** a reason to stop, reseed, gate or change MAGMOM (supervisor 11-06: 中途磁性态的
错误不需要考虑). 12-10 to 12-12 broke this rule: a moment gate auto-reseeded C5img45_ci and a parallel branch was built
only to fix image 03's mid-run moment. Run the band to convergence and check the final geometry and Ce3+ count of every
image in procedure G; recompute only if the converged state differs.

**Diagnose a climbing image that keeps rising before changing anything.** Read the per-site Ce moments (OUTCAR
`magnetization (x)`, f column) of the climber and its neighbours against the endpoints. C5img_ci 1720199 kept Ce36/Ce37
at 0.99/0.99 and still rose +0.79 -> +1.24 eV: a resolution failure (two images over a 2.8 A CH3 transfer), fixed by a
segment band. C5img45_ci 1738407 image 03 lost Ce37 3+ (total 1.0) and climbed to +1.93 eV 0.1 A from an end at +0.79
eV: an electronic failure. With the user's go-ahead (12-13) the segment was rebuilt from its IDPP images with
NUPDOWN = 2, the endpoints' total moment (C5img45r3_ci 1748526); confirm the converged climber with an unconstrained
single point from its WAVECAR. Record the outcome here.

---

## 8. Procedure F: NEB stopped unconverged

Use procedure A to invoke the monitor's `neb_resume` as soon as the inspection finds an eligible stop. Its per-image restart steps are shown below for manual recovery:
```bash
cd <stage>/neb_3x3/<M>_neb
n_images=$(awk -F= 'toupper($1) ~ /^[[:space:]]*IMAGES[[:space:]]*$/ {print $2+0; exit}' INCAR)
for ((i=1; i<=n_images; i++)); do
  k=$(printf '%02d' "$i")
  (cd "$k" && for f in POSCAR CONTCAR OUTCAR OSZICAR; do [ -e "$f" ] && cp -p "$f" "${f}_before_rN"; done; cp CONTCAR POSCAR)
done
[ -e vasp_neb.out ] && cp -p vasp_neb.out vasp_neb.out_before_rN; touch STAGEA_DONE
qsub job_neb.pbs
```
If the stop is eligible but the resume cannot be submitted now (PBS refuses connections, quota, waiting for Junbo),
copy every image's CONTCAR, OSZICAR and OUTCAR tail into `monitor/checkpoint_archive/<band>/<jid>/` at once. A hash
proves a copy; it is not one (12-04: only hashes were kept and the requeued job overwrote the geometry).
To stop a live band whose WAVECARs must survive, use `qdel`, not LSTOP: LSTOP lets VASP write new CONTCAR/WAVECAR on
exit. Hold `monitor/lock` from the qdel to the qsub so `s7mon` cannot resume from the wrong CONTCAR.

Same INCAR. Before resuming, look at the profile (`nebef.pl`): an image far above its neighbours (several eV) or an
H-H distance < 1.2 A in an image means the band itself is wrong - **stop and report**, go back to E1, never patch the
band by hand.

---

Reseed a band whose images lost the endpoints' electronic state (all Ce3+ gone; 11-20, NEB C: image 01, an intact
CH4, sat +1.69 eV above the IS): put a file `RESEED_ENDPOINT_WAVECAR` in the NEB folder. At the next resume the monitor
copies the IS WAVECAR+CHGCAR to 01-03 and the FS WAVECAR+CHGCAR to 04-06, sets NBANDS to the endpoint value, ISTART 1 / ICHARG 1,
keeps the image CONTCARs and the physics, and renames the flag `.done_rN`. B r2 (11-14) proved the seed keeps Ce3+.

### Historical NEB geometries

Junbo asked about restarting “从某一步开始续算，以免遇到接下来的反弹”. A historical whole band is a geometry candidate. Falling force over several steps, followed by a rebound, warrants investigation. To judge whether returning would help, compare how the candidate and later images sample the reaction.

1. **Identify the evaluated step.** Record the route, PBS ID, segment, ionic step and `IMAGES`. For each intermediate image require that segment's completed OSZICAR ionic result, electronic EDIFF and full OUTCAR force block at that step. Take the first value after `FORCES: max atom, RMS` in each VTST OUTCAR and the maximum over the band. This is the optimizer's largest per-atom NEB force, including the force projection and the spring contribution for an ordinary band. The `POSITION ... TOTAL-FORCE` table supplies the evaluated coordinates and raw atomic forces. On C10 step 171, image 02, the largest raw force on a free atom was 0.588153 eV/Å and the optimizer reported 0.281456 eV/Å. Identify a particular bottleneck atom from the effective force vector only when its maximum reproduces the printed optimizer value. [VTST optimizer documentation](https://henkelmangroup.github.io/vtsttools/optimizers.html)
2. **Compare the chemistry and spacing.** At the same step compare each image's E0 relative to the same IS, the force and the representative bond distances with neighbouring steps and the current band. For model C use the transferring H specific to the route (C10 H45, C14 H42), O38, C41, Ce36 and Rh33, with zero-based atom IDs. Measure both `dist.pl` and the largest single-atom displacement (atom ID and Å under periodic boundary conditions) on every adjacent pair, including the endpoints. Compare against the initial band. An image can move back toward intact CH₄ while the transfer region slides into the next interval. Inspect repeated crowding, gaps, methyl motion and Ce binding before suggesting a restart. If electronic drift is suspected, compare per-site Ce moments, per-image E0 and SCF iterations. The supervisor's final-state spin acceptance remains in procedure G.
3. **Reconstruct off-line.** Use the same ionic step of the same PBS segment for every intermediate image. Read its `POSITION ... TOTAL-FORCE` coordinates. An XDATCAR can supply higher precision after checking the largest atom-by-atom, minimum-image Cartesian difference from that evaluated geometry in **each** image. Check neighbouring frames and the actual output stride. If no frame matches to the file's coordinate precision, use the complete OUTCAR coordinates. Keep the cell, scale, atom order and selective-dynamics flags, and copy fixed components from that image's original POSCAR. Copy both original endpoint files byte-for-byte and compare SHA-256. Stage the POSCARs in a separate directory, supply the matching INCAR for structural preflight, run `validate_neb_inputs.py <staged-band>` and the endpoint and adjacent-image `dist.pl` checks in E1. Record force, energies, key distances, electronic-state evidence, file provenance and the frame-matching error with the archive.
4. **Decide whether to use it.** While the job runs, compare trends and save better-supported candidates. After an eligible stop the standing authorization is to resume immediately from the latest valid CONTCARs. Switching deliberately to an earlier geometry is a separate choice for Junbo. If he selects it, hold the same `monitor/lock` as `s7mon`, check PBS directory ownership, preserve the previous segment and stage the selected whole band. The stock `neb_resume` copies each CONTCAR over POSCAR, so preloading historical POSCARs and then calling it would overwrite the selection. Follow the allocation check in §2 and submit the selected segment once from its band directory with the original `qsub job_neb.pbs`, preserving that script's `#PBS -N` job name. The monitor looks up live NEBs by this name and can otherwise misidentify an active band as stopped.
   Under that same lock, reconcile the returned PBS ID and working directory with `qstat -f <new-id>`. In `monitor/state.json` update the matching `neb` entry (`C5img` or `C2` here) with the PBS number as a string in `jid`, the new restart/backup number as an integer in `auto_n` and `phase=run`, clearing stale ending or failure flags. Keep other entries intact. A retry reconciles the existing PBS job and backup suffix first. Record old/new IDs, source segment and step in Vanda `SUBMISSION_stage7.txt` and local `monitor/monitor_actions.md`. A running non-duplicate job, new path, physics change or switch to CI follows the project's authorization rules.
5. **Verify the first evaluated geometry after a switch.** A new VTST FIRE job in this workflow starts with fresh optimizer history. WAVECAR and CHGCAR from a later step are electronic guesses for the earlier geometry. Compare the first completed step's positions, per-image E0, effective forces and individual Ce moments with the archive. Follow the largest-force image and atom for several more steps. If the same region rebounds again, diagnose image placement, endpoints or FIRE step controls before proposing another rewind. The first-step comparison is part of the resumed run.

On 4 December PBS restarted C14 job 1659570 from its 1 December interpolation after an orderly stop at step 224. The recorded terminal hashes identify the lost coordinates, and the six saved WAVECARs carry electronic guesses. The Vanda snapshot `neb_3x3/C2_neb/.snapshot/HPC_DAILY_2026-12-04_00:00` supplied all six CONTCARs written after step 188. The OUTCAR positions evaluated at step 188 matched XDATCAR frame 187, with up to 0.03055 Å between those positions and the written CONTCAR. For a restart from that snapshot, keep both bands identified separately, prefer matching electronic files when available, and compare the first evaluated coordinates with the chosen CONTCARs. The 0.421987 eV/Å force belongs to the evaluated structure. [Two checked bands and their manifest](<D:/OneDrive - National University of Singapore/ComputeChem/DynSMSI_stage7_first_CH_cleavage_20261015/monitor/records/C14_1659570_first_run_recovered_188.zip>)

Read-only example on Vanda for the C10 archive. In `neb_3x3/C5img_neb`, this prints image, step, optimizer maximum force in eV/Å, and the electronic EDIFF flag. For the C14 example use its own directory, `step=85` and the current or recorded segment suffix for PBS 1659570.

```bash
step=171
suffix=_before_r1
images=$(awk -F= 'toupper($1) ~ /^[[:space:]]*IMAGES[[:space:]]*$/ {print $2+0; exit}' INCAR)
for ((i=1; i<=images; i++)); do
  img=$(printf '%02d' "$i")
  awk -v step="$step" -v img="$img" '
    /Iteration[[:space:]]+[0-9]+[[:space:]]*\(/ { active = ($3 + 0 == step) }
    active && /aborting loop because EDIFF is reached/ { ediff = 1 }
    active && /FORCES: max atom, RMS/ { print img, step, $5, ediff + 0 }
  ' "$img/OUTCAR$suffix"
done
```

**Worked cases.** The 5 October C4a single-structure CG run used step 25 (free-atom maximum 0.132 eV/Å) after step 35 reached 0.752 eV/Å. Step 34 had the lowest E0. POTIM and EDIFF also changed and the later WAVECAR gave a different energy at the earlier geometry. This demonstrates sensitivity to the electronic guess. The benefit of the geometric rewind alone remains undetermined. [C4a submission and correction](<D:/OneDrive - National University of Singapore/ComputeChem/DynSMSI_stage5_cluster_layer_Eint_20260930/SUBMISSION_stage5.md>)

For the 3 December model-C ordinary NEBs (`IOPT=7, IBRION=3, POTIM=0`), C10 PBS 1654585 step 171 (five images, 0.281456 eV/Å) is an archived comparison. C14 PBS 1659570 step 85 (six images, 0.163983 eV/Å) matched XDATCAR frame **84** to 0.000008 Å across every atom and image. Frame 85 differed by 0.04038 Å. A comparison of C14 steps 153 and 182 showed the H-transfer interval shift from images 02–03 to 03–04. Both geometries serve as references while ordinary optimization continues. [Candidate structures](<D:/OneDrive - National University of Singapore/ComputeChem/DynSMSI_stage7_first_CH_cleavage_20261015/monitor/records/neb_restart_candidates_20261203.zip>) · [Scientific review and checks](<D:/OneDrive - National University of Singapore/ComputeChem/DynSMSI_stage7_first_CH_cleavage_20261015/monitor/records/neb_restart_review_20261203.md>)

## 9. Procedure G: NEB converged - review, then ask

1. Check PBS completion and the final complete SCF/force records for each intermediate image. Retain the per-image
   ionic step, E0, maximum band force, and OUTCAR termination marker alongside PBS exit evidence. Compare the largest
   intermediate-image force with the INCAR threshold before declaring the band converged. Run `nebef.pl` and
   `nebresults.pl` in the NEB directory and reference the energy profile to 00.
2. Path continuity: consecutive-image `dist.pl` roughly equal; no atom jumps.
3. Final Ce3+ count of every image (OUTCAR magnetization block) and the largest C/H moment.
4. Report to the user: highest image (普通 NEB 估计), dE, anything odd. **CI-NEB is the user's/supervisor's decision**
   (supervisor 10-15 plan): never start it yourself. When approved: resume from the image CONTCARs with
   `LCLIMB = .TRUE.`. Verify which image actually climbed in the converged VTST output before the frequency
   check (one imaginary mode along the intended C-H cleavage coordinate).
   While it runs, check that the climbing image stays on the path. Off-path signs: its energy rises step after step and
   a key distance passes the end-state value. C5img_ci 1720199 (12-10) climbed image 05 from +0.79 to +1.27 eV in 246
   steps (band maximum force 0.09 -> 0.30 eV/A) while C-Ce36 grew 3.16 -> 3.53 A, beyond 3.08 A in the FS: the CH3
   Ce36 -> Rh33 transfer lay between ordinary images 04 and 05. With the user's approval, stop it and run a CI-NEB on
   that segment: endpoints = the two converged ordinary images (CONTCAR and OUTCAR copied byte-identical), 3 IDPP images,
   `IMAGES = 3`, `LCLIMB = .TRUE.`, the ordinary INCAR otherwise, and `E00` of the full band in `state.json` so the
   energies stay referenced to the IS.
5. Parallel routes for the same step (user, 2026-12-08): once one route converges and goes on, the user stops the
   others, as with C14 -> C9 stopped when C10 -> C9 went to CI-NEB. Set that band's monitor state to `stopped` so it is
   not resumed. Keep its files and log lines. Do not offer it a CI-NEB, a frequency check or a resume, and leave it
   out of reports and decks ([group-meeting-deck.md](group-meeting-deck.md) → Content boundaries).

---

## 10. Procedure H: cluster problems

| Situation | Action |
|---|---|
| Job held ("H", "too many failed attempts", Exit -10, no output) | `qrls <id>`; if that fails, `qdel` and resubmit unchanged |
| Queued with "running job limit" | 6 running jobs per user. List which running jobs are not on the critical path and **ask the user** before stopping any. After stopping, check that PBS started the intended job (it starts by submission order; a job that ran ~1 min can be qdel'ed and resubmitted to the back) |
| Two jobs in one directory | keep the non-requeued (`run_count` 1), state-tracked, newest job; `qdel` the other (the monitor's `dup_jobs` does this) |
| A job you stopped on purpose | add it to `RETIRED` in `monitor_stage7.py`, otherwise the monitor resumes it |
| "No space left on device" | check `df -h /scratch` (cluster-wide) and `hpc space` (own quota). Cluster-wide full: wait, then resume |
| home over 40 G | kills every running job: move large files from home to /scratch at once |
| Maintenance banner and "Permission denied" | Vanda is down; retry later or leave a local watcher that retries every 10 min |
| Running job's walltime | can only be shortened, never extended - never `qalter` it |

---

## 11. Records (every action)

1. One line in Vanda `SUBMISSION_stage7.txt`: `<ISO time> [codex] <system> <jobid>: <what and why>`.
2. A short dated section in local `monitor\monitor_actions.md`.
3. A decision or result that changes the plan: a dated section at the end of `next_steps\PLAN_20261029_advisor_3x3.md`.
4. Milestones (a model's endpoints done, an NEB converged, a rule changed): the Notion page and GitHub, only small
   files (no POTCAR, WAVECAR, CHGCAR, OUTCAR).
5. A new verified lesson: add a dated row to the playbook (both copies) and, if it changes a procedure, to this file.

---

## 12. Do yourself vs ask

- **Do yourself:** status checks, monitor runs, resumes and resubmits with the same physics, `qrls`/`qdel` of held or
  duplicate jobs, ALGO/NELM/mixing changes to get SCF through, records.
- **Ask the user first:** a new calculation (new endpoint, new NEB), stopping a job that is not a duplicate, any
  change of physics (ENCUT, U, ISPIN, MAGMOM rule, k points, smearing, cell, fixed atoms), CI-NEB, deleting data,
  uploading to Dropbox.
- **Never:** hand-built NEB images, mixing parents/registries/cells in one energy, extending walltime, reading or
  printing `hpc_login.sh`, credentials of any kind.

---

## 13. Two worked examples to recognise the pattern

**NEB D (2026-11-06 to 11-10).** IS D9: CH4 above Ce13, breaking C-H points at O38 (2.85 A). FS D7: H on O38, but
the CH3 on O40 across Ce13. dist.pl 5.52 A, C lateral 2.35 A, and D7 sat on the old D1 cluster (Ce13-O39 2.11 vs
2.03 A in D10). IDPP band: image 04 H-H 1.09 A, +6.51 eV after 80 steps. A hand-built band forced the same two steps
and was stopped. Fix: D11 = D9 with only H45 moved onto O38 (dist.pl 1.87 A), NEB D = D9 -> D11; D12 = D7's
CH3O* + OH* rebuilt on D10.

**Model B layer slide (2026-11-08/09).** B5b (CH4* on the B2 slab) relaxed 120 quiet steps, then between steps 121
and 166 the whole Ce4O6 layer slid 0.48 A (0.63 A at the end) and the energy fell 0.26 eV below B2; the interface O42
moved onto an Rh top site. B0-B4 were therefore on a shallow local minimum. Fix: B11 = B5b without CH4 as the new
parent, B13 = B5b with only H50 moved onto O45 as the FS (dist.pl 2.24 A); B12 (B4 shifted onto the new registry)
kept only as the CH3O* + OH* state because B5b -> B12 moves the CH3 3.96 A sideways.
