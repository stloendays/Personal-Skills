# Rh and Rh3 next-stage protocol

Read this before placing Rh atoms, submitting Rh/Rh3-CeO2 calculations, or reporting binding/adsorption energies.

## Freeze the support

Two named support branches now exist. The paper-parameter branch uses the canonical `02_CeO2_111_slab/relax/POSCAR.final_relaxed` with `a=5.456 Angstrom`; the later MP-20194 branch uses the SHA-256-frozen run-003 CONTCAR with `a=5.46745 Angstrom`. Do not independently re-relax or rescale either support for different candidates. Do not mix coordinates, WAVECAR/CHGCAR, or energies across branches. The current three-O-registered local candidate `c05_mp20194_run003_three_o_registered` belongs to the MP-20194 branch.

## Define a bounded candidate space

- Extract every placement constraint or motif stated in the paper/SI.
- Build a finite, named set of symmetry-distinct candidates rather than one hand-picked schematic interpretation or an uncontrolled combinatorial scan.
- Record Rh count, site labels, Rh-Rh geometry, height/orientation, surface atoms involved, initial magnetic moments, and structure-generation code/hash.
- Remove only demonstrably duplicate candidates; preserve the mapping from initial to relaxed structures.
- Obtain approval before a broad campaign that materially increases personal-allocation spend.

## Enforce the active three-top-O registration gate

- For the current professor-specified Rh3/CeO2 route, define interface sites from the 16 outermost O atoms of the frozen clean support and calculate two-dimensional minimum-image projection distances.
- Before submission, list the independently nearest top-O atom, lateral distance, vertical separation, and three-dimensional distance for Rh145, Rh146, and Rh147. Require three distinct independently nearest O atoms; a forced unique assignment does not pass this gate.
- The 2026-08-27 local audit found c01 = O137/O137/O137, c02 = O137/O137/O137, c03 = O52/O131/O131, and c04 = O52/O131/O137. Do not resume the historical c01 checkpoint for the active paper-target model. Treat c04 as a reconstructed registered starting candidate only; its historical directory name and the paper schematic do not prove author-coordinate identity.
- After transferring the c04 topology to the force-converged MP-20194 run-003 support, the active local c05 mapping is Rh145/Rh146/Rh147 -> O71/O61/O126. Its first-nearest lateral distances are about `1.20742 Angstrom`, versus about `2.67389 Angstrom` for the second-nearest O, so the mapping is non-degenerate. Use c05, not the old c04 POSCAR, for the MP-20194 branch.
- After every bare-Rh3 relaxation segment, re-audit the three O mappings, Rh-O distances, all three Rh-Rh distances, Rh3 plane tilt/collapse, top-layer Ce/O reconstruction, and fixed-layer integrity. Stop if the declared registration topology is lost; do not accept lower energy alone.
- Add H at the Rh3 hollow only after the bare registered Rh3/CeO2 geometry passes its electronic, force, structural, and final-precision gates.

## Stage the calculation

1. Validate candidate geometry, minimum distances, constraints, element/POTCAR order, MAGMOM length, and charge/spin assumptions locally.
2. Run a static electronic preconvergence for each genuinely new electronic/geometry state.
3. Screen with bounded relaxation segments and explicit per-candidate stop limits.
4. Use maximum/RMS allowed force, fatal-error checks, geometry integrity, and energy together; do not rank unconverged candidates.
5. Deduplicate relaxed motifs before expensive final calculations.
6. Apply a uniform `LREAL=.FALSE.` final static calculation to all candidates retained for energy ranking.
7. Increase precision or add Bader/DOS only for the scientifically relevant finalists unless the paper requires otherwise.

## Define energies before running

For a positive-favorable Rh3 binding convention, use:

`E_bind = E(Rh3_gas) + E(clean_slab) - E(Rh3/slab)`

Freeze the isolated-cluster cell, spin state, k point, symmetry, and correction choices. If using a different convention, write the equation and sign meaning explicitly before submission.

For adsorption or vacancy energies, list every term and make all terms compatible in VASP version, PAW data, ENCUT, DFT+U, smearing, spin treatment, precision, and cell/reference conventions. Do not assume the paper's H adsorption/electrostatic interaction plot is automatically a Rh3-support binding-energy definition.

## Magnetic and electronic-state caution

Rh-containing candidates may converge to different local magnetic/electronic states. Record initial and final magnetization, inspect unexpected state switching, and compare candidate energies only after a consistent state-search policy. A lower energy from a different, accidentally selected spin solution is not automatically a like-for-like structural comparison.

## Completion boundary

A ranked Rh3 structure set is one stage. It does not establish SMSI, catalytic mechanism, adsorption thermodynamics, Bader charge transfer, or the paper's full conclusion until those observables are independently computed and compared under their own evidence contracts.
