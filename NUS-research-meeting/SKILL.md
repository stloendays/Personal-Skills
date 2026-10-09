---
name: nus-research-meeting
description: "Plan, run, diagnose, validate, archive, and report the user's NUS Rh-CeO2 / Dynamic-SMSI VASP work on Vanda/PBS, including the group-meeting (组会) decks and structure figures. Use for this project's CeO2 bulk or (111) slab, Rh/Rh3-CeO2 structures, CeOx layers or clusters on Rh(111), vacancies, H/CH4 adsorption, Bader/DOS work, PBS submissions, convergence failures, energy-reference definitions, personal-allocation accounting, result handoff, updates to lessons learned, and group-meeting PPT, speaker notes, parameter slides, and OVITO structure figures. Trigger on the Rh-CeO2 / ComputeChem workspace, Vanda jobs, VASP inputs/outputs, 组会 / group meeting / 汇报 decks, or requests to continue reproducing the first paper."
---

# NUS research meeting: Rh-CeO2 VASP work and group-meeting reports

Apply an evidence-gated workflow. Separate paper-provided facts, reconstruction choices, live calculations, diagnostic snapshots, and validated results. Optimize for scientific validity and bounded personal-allocation use, not merely successful job completion.

## Start every task

1. Locate the active project root. For the known Windows checkout and Vanda paths, read [references/project-contract.md](references/project-contract.md).
2. Read the nearest `AGENTS.md`, then the current project status and policy files if present: `reproduction/README.md`, `reproduction/RUN_POLICY.md`, the active stage's `FINAL_RESULT.md`, `RUN_STATUS.md`, and `INPUT_VALIDATION.md`.
3. Identify the exact scientific object and requested outcome: explanation, diagnosis, input preparation, submission, monitoring, validation, or paper comparison.
4. Recheck drift-prone state live before acting: queue, allocation authorization, executable, modules, restart files, active INCAR/POSCAR/KPOINTS, and available walltime.
5. Read [references/evidence-gates.md](references/evidence-gates.md) before submitting, accepting, comparing, or reporting a run.
6. Read [references/lessons-learned.md](references/lessons-learned.md) before changing optimization, restart, monitoring, or resource strategy.
7. For the Rh/Rh3 stage, read [references/rh3-next-stage.md](references/rh3-next-stage.md) before creating structures or defining energies.
8. For any group-meeting deck, speaker notes, parameter slide, literature screenshot, structure figure, Dropbox upload, or deliverable package, read [references/group-meeting-deck.md](references/group-meeting-deck.md) first. Its rules are the user's acceptance criteria.

## Respect authorization and evidence boundaries

- Treat read-only inspection, parsing, and local input preparation as allowed.
- Before a new material compute stage or material additional personal-allocation spend, confirm explicit authorization in the current conversation or current project policy. Do not infer it from an older unrelated stage.
- Never remove or add `#PBS -P` silently. Verify the allocation first.
- Never request, store, print, or script a password. Reuse the user's configured SSH identity/session.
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
- By default the energy comes from this final static single point with `ISMEAR = 0`, `SIGMA = 0.05` (relaxations keep `ISMEAR = 1`, `SIGMA = 0.10`). When the supervisor's task says no extra single point (e.g. 2026-09-30: "不需要额外做单点计算"), the supervisor wins: use the converged relaxation E0 and do not add a single point. If such energies are compared with single-point energies from an earlier stage, state that in the results.
- Vacuum is at least 15 Å above the highest atom of the **final** geometry, not only the starting POSCAR. Measure it on CONTCAR after every relaxation; if relaxation pushed it below 15 Å, enlarge c for the final single point (user, 2026-10-09).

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

1. Update [references/lessons-learned.md](references/lessons-learned.md) in the same task.
2. Merge with an existing rule instead of adding a duplicate.
3. Record the date, scope, evidence, operational rule, and whether the lesson is project-specific or transferable.
4. Update `project-contract.md`, `evidence-gates.md`, `rh3-next-stage.md`, the validator, or this file when the lesson changes an active rule.
5. Do not add hypotheses, single unverified symptoms, or stale queue state as lessons.
6. Run the Skill validator after every material edit:

```powershell
& '<python-with-pyyaml>' '<skill-creator>\scripts\quick_validate.py' '<skill-dir>'
```

Preserve historical facts, but make the current recommended rule unambiguous.
