---
name: nus-research-meeting
description: "Plan, run, diagnose, validate, monitor, archive and report (group-meeting decks, structure figures) the user's VASP work on NUS Vanda/PBS: the Rh-CeO2 SMSI paper reproduction (CeO2 bulk/(111) slab, Rh/Rh3-CeO2, H adsorption, Bader/DOS) and the Dynamic-SMSI personal topic (CeOx layers and clusters on Rh(111) and CeO2(111), CH4 adsorption, first C-H cleavage end states, ordinary NEB and CI-NEB, dist.pl endpoint checks, the stage-7 monitor and headless takeover, resumes, queue/allocation problems). Trigger on the ComputeChem workspace, Vanda jobs, VASP inputs/outputs, NEB, or requests to continue either line."
---

## Default visual standard

Use pure black (#000000) text on white (#FFFFFF) surfaces in all new or revised deliverables, including headings, body text, captions, table labels, links, footnotes, axes, tick labels, legends, and annotations. Use typographic hierarchy, spacing or underlining rather than gray or tinted text. Retain meaningful colored data marks, brand logos and small intentional accents; use explicitly requested exceptions only when necessary. Verify actual rendered text colors and backgrounds before delivery, including mobile views and exports where applicable.

# NUS research meeting: Rh-CeO2 / Dynamic-SMSI VASP work and group-meeting reports

Apply an evidence-gated workflow. Separate paper-provided facts, reconstruction choices, live calculations, diagnostic snapshots, and validated results. Optimize for scientific validity and bounded allocation use, not merely successful job completion.

## Which line are you in?

| Line | Local root | Read first |
|---|---|---|
| **Dynamic-SMSI personal topic (current work, stages 2-7)** | `D:\OneDrive - National University of Singapore\ComputeChem` (stage folders `DynSMSI_stage*`) | `ComputeChem\AGENTS.md`, then [references/dynsmsi-howto.md](references/dynsmsi-howto.md) (step-by-step procedures with commands), then [references/dynsmsi-vasp-playbook.md](references/dynsmsi-vasp-playbook.md) (all binding rules and every failure already paid for) |
| Rh-CeO2 paper reproduction (Aug-Sep 2026) | `C:\Users\ASUS\WPSDrive\1410193611\WPS云盘\Rh-CeO2-SMSI-Junbo Tong performed` | the "Start every task" list below |

For Dynamic-SMSI the howto and playbook override the older generic text below wherever they differ (for example:
ENCUT 450, ISPIN 2 everywhere, 72 h walltime, project `CFP04-CF-046`, no stage A since 2026-11-09, energy = E0 of the
converged relaxation for the p(3x3)/p(2x2) set, unlimited in-protocol resumes). The ten rules an agent breaks most
often in this line:

1. Report to the user in Chinese, result first, no risk tail.
2. Before any qsub refresh the allocation silently: `ssh vanda 'bash "$HOME/hpc_login.sh" > /dev/null 2>&1; hpc project'`; never read or print that script.
3. Use the newest output segment (`OUTCAR_<stage>*`, newest CONTCAR) for live status and acceptance. For a force rebound, [compare a named historical NEB geometry](references/dynsmsi-howto.md#historical-neb-geometries) with the current band before proposing a change of starting point.
4. During a status check or scheduled inspection, immediately resume a stopped, unconverged relaxation or already authorized NEB if its checkpoints are usable and no live PBS job owns its directory. Keep the same physics. For Stage 7, [trigger the server monitor and verify the new PBS ID](references/dynsmsi-howto.md#3-procedure-a-progress-report). Honor an explicitly read-only request. Ask before changing physics, starting a new calculation or CI-NEB stage, or deleting files.
5. Intermediate magnetic states do not matter; at acceptance the final Ce3+ count must match the parent.
6. **Before any NEB run VTST `dist.pl` on the endpoints** (raw, H-matched, image spacing) and look at which atoms move: a CH3 that moves about 2 A or more sideways means the FS is not the IS's neighbouring elementary product - rebuild the FS.
7. **Never hand-build NEB images or keyframes**; interpolate with IDPP (`build_neb.py`).
8. IS, FS and parent must sit on the same parent geometry/registry; check an oxide layer on Rh for a rigid slide after every relaxation.
9. One live job per directory; 6 running jobs per user on batch_cpu; a job you stop on purpose goes into the monitor's `RETIRED`.
10. Record every action: `SUBMISSION_stage7.txt` on Vanda and `monitor\monitor_actions.md` locally.

## Start every task

1. Locate the active project root. For the known Windows checkout and Vanda paths, read [references/project-contract.md](references/project-contract.md). For Dynamic-SMSI, follow [references/dynsmsi-howto.md](references/dynsmsi-howto.md) section 2 instead of steps 2-7 here.
2. Read the nearest `AGENTS.md`, then the current project status and policy files if present: `reproduction/README.md`, `reproduction/RUN_POLICY.md`, the active stage's `FINAL_RESULT.md`, `RUN_STATUS.md`, and `INPUT_VALIDATION.md`.
3. Identify the exact scientific object and requested outcome: explanation, diagnosis, input preparation, submission, monitoring, validation, or paper comparison.
4. Recheck drift-prone state live before acting: queue, allocation authorization, executable, modules, restart files, active INCAR/POSCAR/KPOINTS, and available walltime.
5. Read [references/evidence-gates.md](references/evidence-gates.md) before submitting, accepting, comparing, or reporting a run.
6. Read [references/lessons-learned.md](references/lessons-learned.md) before changing optimization, restart, monitoring, or resource strategy.
7. For the Rh/Rh3 stage, read [references/rh3-next-stage.md](references/rh3-next-stage.md) before creating structures or defining energies.
8. For any group-meeting deck, speaker notes, parameter slide, literature screenshot, structure figure, Dropbox upload, or deliverable package, read [references/group-meeting-deck.md](references/group-meeting-deck.md) first. Its rules are the user's acceptance criteria.
9. For any Dynamic-SMSI calculation (stages 2-7: CeOx layers/clusters on Rh(111) or CeO2(111), CH4 end states, ordinary NEB / CI-NEB, monitors), follow [references/dynsmsi-howto.md](references/dynsmsi-howto.md) and read [references/dynsmsi-vasp-playbook.md](references/dynsmsi-vasp-playbook.md): the supervisor's and the user's binding rules, the stage chain and acceptance gates, and the dated table of every failure met so far with its rule.

## Respect authorization and evidence boundaries

- Treat read-only inspection, parsing, and local input preparation as allowed.
- Before a new material compute stage or material additional personal-allocation spend, confirm explicit authorization in the current conversation or current project policy. Do not infer it from an older unrelated stage.
- Never remove or add `#PBS -P` silently. Verify the allocation first. Codes: Dynamic-SMSI `CFP04-CF-046`, paper reproduction `CFP03-CF-126`.
- Never request, store, print, or script a password. Reuse the user's configured SSH identity/session (`ssh vanda`). When `hpc project` asks for `amgr login`, refresh with the user's helper (`ssh vanda 'bash "$HOME/hpc_login.sh" > /dev/null 2>&1; hpc project'`, silent, never read the script); ask the user for `ssh -tt vanda amgr login` only if the helper fails (user, 2026-09-24).
- Keep licensed `POTCAR`, VASP binaries, WAVECAR, and CHGCAR on the authorized server unless the user explicitly requests a lawful transfer. Never place POTCAR in a synced folder, public repository, or paper supplement.
- Treat professor-specified scientific requirements as acceptance criteria. If a requirement conflicts with available evidence, software behavior, authorization, or numerical validity, explain the conflict and propose the smallest defensible adjustment.

## Build the reproduction contract before computing

Create or verify a compact contract containing:

- scientific object and comparison target;
- paper-provided parameters and values to reuse directly;
- missing author inputs and explicit reconstruction assumptions;
- VASP/POTCAR/version differences;
- cell, composition, constraints, vacuum, k points, spin, DFT+U, ENCUT, smearing, and convergence thresholds;
- energy-reference equation and sign convention;
- completion, kill, and budget-stop criteria;
- required frozen outputs and provenance.

Do not repeat paper-provided EOS values or broad convergence scans unless they answer a declared uncertainty or sensitivity question. Do not infer author coordinates from a schematic without labeling them as reconstructed candidates.

## Use the staged VASP workflow

### 1. Validate inputs without spending allocation

- Check atom counts, element order, Selective Dynamics flags, cell, vacuum, and coordinate bounds.
- Check POTCAR species/order remotely without copying the file.
- Check INCAR consistency: DFT+U arrays, spin, MAGMOM length, `ISIF`, `ISYM`, `KPAR`, `NCORE`, restart mode, and final-energy settings.
- Confirm the PBS script uses Vanda/PBS, an authorized allocation, a valid executable, bounded walltime, and a graceful-stop margin.
- Hash inputs before submission.

### 2. Converge the electronic state first

Use `IBRION=-1` and `NSW=0` for a new or uncertain geometry. Require the final electronic segment to reach `EDIFF`; do not move ions with an unconverged force.

### 3. Relax geometry in bounded segments

- Use restartable, bounded segments; do not auto-chain jobs.
- Ensure a segment is long enough to generate and electronically evaluate a moved configuration. `NSW=1` is not evidence of a saved movement.
- For the 144-atom slab, use `LREAL=Auto` only as a relaxation acceleration unless a new test disproves its suitability.
- Accept or reject candidate steps using converged maximum allowed force, RMS force, displacement, fixed-layer integrity, fatal-error checks, and energy. Never accept a step from energy decrease alone.
- Pause and diagnose when force worsens repeatedly, electronic convergence changes character, magnetic states switch unexpectedly, or the agreed budget stop is reached.

### 4. Verify the final geometry

- Run a static calculation with `IBRION=-1`, `NSW=0`, and `LREAL=.FALSE.`.
- Require the final electronic segment to reach `EDIFF`, a complete final force block, the declared maximum allowed force threshold, intact fixed atoms, a complete VASP timing footer, and PBS `Exit_status=0` when history is available.
- Use only uniformly configured `LREAL=.FALSE.` results in adsorption, binding, vacancy, or reaction energy cycles.

## Validate mechanically

Run the bundled validator after each meaningful VASP segment:

```powershell
& '<python.exe>' '<skill-dir>\scripts\validate_vasp_run.py' '<run-dir>' `
  --force-threshold 0.05 --movement forbidden --require-static `
  --require-lreal-false --require-timing
```

For a relaxation segment, use `--movement required` only when a saved moved geometry is required. Add `--reference-poscar <initial-POSCAR>` to audit accumulated movement and fixed-layer drift. The validator uses only the Python standard library.

Use `scripts/sum_pbs_usage.py` on captured `qstat -xf` text to calculate actual aggregate CPU time. Report requested maxima separately from actual `resources_used.cput`.

Treat validator output as an audit aid, not a substitute for checking the scientific contract. If a parser warning conflicts with raw OUTCAR/OSZICAR evidence, inspect the raw files and improve the script before accepting the result.

## Classify results before reusing them

Use exactly one status from [references/evidence-gates.md](references/evidence-gates.md):

- `INVALID_RUN`
- `DIAGNOSTIC_ONLY`
- `VALID_CHECKPOINT`
- `VALID_RELAXED_GEOMETRY`
- `VALID_FINAL_ENERGY`

Never promote a soft-stopped or incomplete electronic segment to a converged result. Never infer movement from `NSW`, job name, or a CG search vector; compare coordinates and require the moved configuration's own converged force block.

## Archive and hand off

- Keep a frozen small-output directory containing exact POSCAR/CONTCAR, INCAR, KPOINTS, POTCAR species specification, PBS script/output, OUTCAR, OSZICAR, and vasprun.xml when practical.
- Keep large restart files remotely once, not in every attempt directory.
- Record SHA-256 hashes for final inputs and evidence outputs; verify local/remote hashes after transfer.
- Record PBS ID, host, allocation, walltime, actual CPU time, peak memory, exit status, VASP version, PAW titles, convergence values, maximum/RMS allowed force, displacements, and caveats.
- State the completed scientific object and the next incomplete object. Do not call one finished calibration stage a reproduction of the whole paper.

## Maintain this Skill after future work

After a completed run or diagnosis produces a genuinely new, verified lesson:

1. Update [references/lessons-learned.md](references/lessons-learned.md) in the same task (paper-reproduction line). For Dynamic-SMSI add a dated row to [references/dynsmsi-vasp-playbook.md](references/dynsmsi-vasp-playbook.md) and, when a procedure changes, to [references/dynsmsi-howto.md](references/dynsmsi-howto.md). Both agents use these shared sources.
2. Merge with an existing rule instead of adding a duplicate.
3. Record the date, scope, evidence, operational rule, and whether the lesson is project-specific or transferable.
4. Update `project-contract.md`, `evidence-gates.md`, `rh3-next-stage.md`, the validator, or this file when the lesson changes an active rule.
5. Do not add hypotheses, single unverified symptoms, or stale queue state as lessons.
6. Run the Skill validator after every material edit:

```powershell
& '<python-with-pyyaml>' '<skill-creator>\scripts\quick_validate.py' '<skill-dir>'
```

Preserve historical facts, but make the current recommended rule unambiguous.
