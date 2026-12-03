# Evidence gates and result status

Use this file whenever deciding whether a VASP/PBS result can be restarted, compared, plotted, or reported.

## Acceptance gates

| Gate | Evidence | Failure meaning |
|---|---|---|
| Input identity | hashes plus archived POSCAR/INCAR/KPOINTS/POTCAR species | result cannot be reproduced or compared safely |
| PBS completion | `qstat -xf` and `Exit_status=0` | scheduler/script failure; scientific result may be incomplete |
| VASP completion | timing footer and no fatal marker | output may be truncated even if files exist |
| Final SCF | EDIFF marker belongs to the final evaluated geometry | printed energy/force may be diagnostic only |
| Complete force block | final block contains exactly the POSCAR atom count | no valid force assessment |
| Movement | coordinate comparison, not `NSW` or search-vector text | claimed moved geometry may not exist |
| Constraints | fixed atoms stay within the declared tolerance | model contract was violated |
| Force | maximum allowed force and RMS computed from Selective Dynamics | geometry not converged to declared criterion |
| Final precision | static `LREAL=.FALSE.` and unified settings | energy cannot enter the final comparison cycle |
| Provenance | version, PAW titles, allocation, resource use, caveats | result cannot support an advisor/paper claim |

For mixed `T/F` flags on one atom, inspect the allowed directions explicitly; a full vector norm can overstate the optimizable force. The current clean slab uses only `TTT` and `FFF` atoms.

## Status vocabulary

### `INVALID_RUN`

Use when the user script never started, VASP crashed, output is truncated, the final force block is incomplete, inputs are missing/mismatched, or a fatal numerical error invalidates the state. Do not restart from unverified restart files.

### `DIAGNOSTIC_ONLY`

Use when partial electronic iterations, unconverged energy/force, a line-search trial, or an incomplete moved configuration is informative for diagnosis but cannot enter scientific comparison.

### `VALID_CHECKPOINT`

Use when restart files were written consistently and the exact accepted geometry/state is known, but the geometry or final electronic precision has not met the production contract. State what remains unmet.

### `VALID_RELAXED_GEOMETRY`

Use when the declared allowed-force threshold, movement/constraint checks, final-geometry SCF, and output-completeness checks pass. This does not by itself prove a global minimum, the author's exact coordinates, or a valid cross-state energy cycle.

### `VALID_FINAL_ENERGY`

Use only when a static final calculation passes all electronic/output gates and uses the same VASP/POTCAR/ENCUT/U/k-point/smearing/spin/precision convention as every term in the declared energy equation.

## Final-segment rule

Do not search OUTCAR for any historical EDIFF marker and call the run converged. Require the EDIFF marker associated with the last complete force block, and reject a run if a later electronic iteration began without producing a complete force block. This catches cases where the first ionic configuration converged but the moved configuration was killed by walltime.

## Common failure classification

- PBS system hold before the script: infrastructure failure, not a VASP attempt and normally no allocation usage.
- SSH/login timeout while PBS continues: control-plane interruption, not compute failure.
- `Exit_status=0` after graceful stop without final EDIFF: valid checkpoint at most, not a converged result.
- Lower TOTEN but higher maximum force: reject as an optimization improvement unless another declared objective justifies it.
- `NSW=1` plus a CG search vector but unchanged CONTCAR: no saved movement.
- `LREAL=Auto` relaxed geometry passing force: candidate geometry only until `LREAL=.FALSE.` verification.
- Different absolute energies from `Auto` and `.FALSE.`: expected precision difference; never mix them in an energy cycle.

## Handoff minimum

Report the exact scientific object, status label, job ID, input hashes, VASP/PAW provenance, final SCF evidence, TOTEN, maximum/RMS allowed force, displacement/constraint audit, PBS usage, known deviations from the paper, completed scope, and next incomplete scope.
