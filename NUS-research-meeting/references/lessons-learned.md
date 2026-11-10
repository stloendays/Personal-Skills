# Verified lessons learned

Maintain this as the living operational knowledge base for the Rh-CeO2 reproduction. Update only from raw, verified evidence. Merge refinements into existing lessons; preserve the date and superseded fact when a rule changes.

## Update format

For each new or revised lesson record:

- **Date and scope**
- **Evidence**: job IDs/files/numerical observation
- **Lesson**: what the evidence establishes
- **Operational rule**: what to do next time
- **Transferability**: project-specific or generally applicable

Do not add an unchanged queue snapshot, an untested guess, or a single unexplained symptom.

## Dynamic-SMSI lessons (2026-09 onward)

The lessons of the Dynamic-SMSI personal topic (stages 2-7) are kept as dated tables in
[dynsmsi-vasp-playbook.md](dynsmsi-vasp-playbook.md), with the procedures in [dynsmsi-howto.md](dynsmsi-howto.md).
The three most transferable ones, in this file's format:

1. **An NEB final state must be the initial state's neighbouring elementary product on the same parent.**
   - **Date and scope:** 2026-11-06 to 11-10, stage-7 NEB D (Ce2O3/CeO2) and the planned NEB B (Ce4O6/Rh).
   - **Evidence:** D9 -> D7: VTST `dist.pl` 5.52 A, C lateral 2.35 A (CH3 crossed Ce13 to the other O), D7 on the old
     D1 cluster; the IDPP band collapsed (image 04 H-H 1.09 A, +6.51 eV after 80 steps), and a hand-built keyframe band
     forced the same two events. B5b -> B12: 7.92 A H-matched, C lateral 3.96 A. Rebuilt FS with only the transferred
     H moved: D9 -> D11 1.87 A, B5b -> B13 2.24 A.
   - **Operational rule:** run `dist.pl` (raw, H-matched, consecutive images) and the per-atom split before every NEB;
     C lateral >= ~2 A or moving slab atoms = rebuild the FS; never hand-build images (user 2026-11-10).
   - **Transferability:** transferable.
2. **An oxide layer on a mismatched metal can slide rigidly late in a relaxation.**
   - **Date and scope:** 2026-11-08/09, Ce4O6 layer on Rh(111) p(3x3).
   - **Evidence:** B5b: 120 quiet ionic steps, then the layer slid 0.48 A in 45 steps (0.63 A final, per-atom spread
     0.08 A, Rh top 0.01 A) and ended 0.262 eV below B2; the force criterion had accepted B0-B4 on the old registry.
   - **Operational rule:** after each relaxation compare the layer centroid with the metal top layer; if it slid,
     rebuild the parent and every endpoint of the model on the new registry.
   - **Transferability:** transferable to supported films.
3. **A scheduler can requeue an old job into a directory that already has its resume job.**
   - **Date and scope:** 2026-11-10, Vanda after the 11-09 outage.
   - **Evidence:** NEB C 1525494 (Rerunable, run_count 2) restarted from the old POSCARs while resume job 1535024 ran
     in the same directory.
   - **Operational rule:** one live job per working directory; keep the non-requeued, tracked, newest job and qdel the
     rest; check the directory before every qsub.
   - **Transferability:** PBS-general.

## 2026-08-11: clean CeO2(111) p(4x4)

1. **Converge electrons before moving ions.** Unconverged OUTCAR energies and forces are diagnostic snapshots. Use `NSW=0` until the active geometry reaches EDIFF, then enable ionic motion. Transferable.

2. **`NSW=1` did not save one moved configuration.** Job 1300270 converged the initial geometry and built a CG search direction, but POSCAR/CONTCAR differed only by numerical noise. Require coordinate change plus the moved geometry's own converged force block. VASP-6.3.2/workflow-specific until retested.

3. **Control budget with bounded walltime and acceptance gates, not an unusably small NSW alone.** A segment must be long enough to form and evaluate the moved geometry. Do not auto-chain. Transferable.

4. **Lower energy does not imply smaller force.** Attempt 016 lowered TOTEN relative to Attempt 015 while maximum free-atom force rose from about 0.0581 to 0.0849 eV/Angstrom. Evaluate maximum and RMS allowed force before accepting a step. Transferable.

5. **The force bottleneck can move between atoms near convergence.** Recalculate the maximum over every free atom each time; never monitor only the previous worst atom. Transferable.

6. **Use `LREAL=Auto` for large-slab relaxation and `.FALSE.` for final comparison.** On the final geometry, maximum force changed only from 0.045146515 to 0.046024480 eV/Angstrom, but absolute energy shifted by 0.02051463 eV. Never mix the two energy conventions. Transferable.

7. **Manual line search is a recovery method, not the production optimizer.** It produced a valid clean slab but contributed to 299.29 aggregate core-hours. Test a restartable standard optimizer and per-candidate budget cap before a Rh3 campaign. Project-specific conclusion with transferable principle.

8. **PBS success and scientific validity are separate.** `Exit_status=0` can accompany a graceful but electronically unconverged stop. Require final-segment SCF, complete forces, movement/constraint checks, and scientific thresholds. Transferable.

9. **SSH failure is not compute failure.** Login/shared-filesystem timeouts occurred while CN-128 continued normally. Do not resubmit or terminate without PBS history evidence. Vanda-specific manifestation; transferable control-plane principle.

10. **Benchmark parallel layout before production.** For the clean 144-atom, four-k-point slab, 36 ranks with `KPAR=4`, `NCORE=3` outperformed defaults. Rebenchmark after adding Rh or changing NBANDS/k points. Project-specific.

11. **Host pinning is temporary recovery.** CN-079 failed twice before user-script execution; CN-128 worked. Recheck cluster health and remove the constraint instead of making it a permanent scientific setting. Vanda-specific.

12. **Write large restart files selectively.** The approximately 3.1 GB WAVECAR and 455 MB CHGCAR increased final I/O time. Save them for accepted checkpoints/final states, not every rejected candidate. Project-specific scale; transferable policy.

13. **Monitor lightly.** Prefer PBS state and OSZICAR during execution; read full OUTCAR after milestones or completion. Frequent shared-filesystem reads caused avoidable SSH/I/O timeouts. Vanda-specific manifestation.

14. **Reuse paper-provided values.** Keep the paper's 5.456 Angstrom lattice on the primary track; the calculated 5.5030617 Angstrom EOS result is a sensitivity control because implementation details differ. Project-specific.

15. **A paper-specification reconstruction is not the author's coordinate file.** Public sources supplied no structure coordinates and the paper used VASP 5.4.4 versus the available 6.3.2. Preserve these boundaries in every claim. Project-specific.

16. **A completed clean support is not a completed paper reproduction.** Mark CeO2(111), Rh/Rh3 structures, adsorption/vacancy energetics, electronic analysis, and paper figures as separate evidence stages. Transferable.

## 2026-08-13: Rh3/CeO2 c01 continuous relaxation

1. **A walltime-protected `LSTOP` can produce a valid restart boundary, but the STOPCAR request alone is not proof.** Job 1301772 requested `LSTOP=.TRUE.` at 10.5 h, then VASP 6.3.2 printed `soft stop encountered`, completed ionic step 17, wrote wavefunctions, deleted STOPCAR, produced matching counts of 17 OSZICAR ionic summaries, 17 complete 147-atom force blocks and 17 XDATCAR configurations, and exited with PBS `Exit_status=0`. Require all of those completion checks plus final-segment EDIFF before declaring `VALID_CHECKPOINT`. VASP-6.3.2/Vanda-specific implementation with a transferable evidence rule.

2. **Continue an energy-lowering complete Rh3 checkpoint instead of restarting the reconstruction.** In job 1301772, 17 CG steps lowered TOTEN from -1162.26694582 to -1164.62945358 eV and maximum free-atom force from 5.07186001 to 0.08441700 eV/Angstrom while preserving the Rh3 O-centred triangle and all 48 fixed atoms. The segment consumed 381:42:49 aggregate PBS CPU time, so resume from the verified CONTCAR with its same-system WAVECAR/CHGCAR; do not return to the initial POSCAR unless a later structural or electronic failure supplies contrary evidence. Project-specific conclusion with a transferable cost-control principle.

   **Superseded on 2026-08-27 for the active scientific model:** the checkpoint remains valid evidence for the historical c01 coordinate contract, but a new substrate-registration audit supplied contrary structural evidence. Do not resume c01 for the paper-target Rh3 model; use it only as a historical diagnostic.

## 2026-08-27: Rh3/CeO2 surface-O registration correction

1. **A plausible Rh-Rh triangle does not validate substrate registration.**
   - **Date and scope:** 2026-08-27, frozen Ce48O96 support and the four historical c01-c04 Rh3 starting candidates.
   - **Evidence:** A two-dimensional minimum-image audit against the 16 outermost O sites found independent nearest-top-O mappings c01 = O137/O137/O137, c02 = O137/O137/O137, c03 = O52/O131/O131, and c04 = O52/O131/O137. All four initial candidates share the frozen 144-atom support within `3.86E-15 Angstrom`; all have three equal `2.55 Angstrom` Rh-Rh edges. The historical c01 run-001 CONTCAR still maps all three Rh atoms to O137 after relaxation, despite retaining an almost equilateral, coplanar cluster.
   - **Lesson:** Internal cluster geometry and metal-support registration are independent acceptance objects. An energy-lowering, force-improving relaxation can preserve the wrong interface topology.
   - **Operational rule:** For the professor-specified three-O route, record the independently nearest frozen top-O index, lateral distance, and three-dimensional distance for every Rh before submission and after relaxation. Require three distinct independently nearest O sites; never substitute a forced one-to-one assignment or a candidate directory label. Preserve c01 as historical evidence and use c04 only as a reconstructed registered starting candidate, not as author coordinates.
   - **Transferability:** The separation of internal geometry from substrate registration is transferable; the three-distinct-O gate and O52/O131/O137 mapping are project-specific.

2. **Transfer a validated topology onto a changed support; do not copy the old full POSCAR.**
   - **Date and scope:** 2026-08-27, transition from the paper-`a=5.456 Angstrom` support to the later MP-20194 `a=5.46745 Angstrom` CeO2(111) support.
   - **Evidence:** MP-20194 run `1332635.stdct-mgmt-02` passed the declared relaxation contract with maximum free-atom force `0.042263136 eV/Angstrom`, intact fixed atoms, final EDIFF, timing footer, PBS `Exit_status=0`, and project `CFP03-CF-126`. Its CONTCAR SHA-256 is `4395a1fe...b62`, and its cell/coordinates differ from the old c04 support. Reconstructing the c04 center/orientation rule on the new CONTCAR produced c05 with the non-degenerate mapping O71/O61/O126; copying the old c04 full POSCAR would have silently retained the wrong support branch.
   - **Lesson:** A site topology can be transferable while an absolute POSCAR is not. Support provenance is part of the candidate identity.
   - **Operational rule:** Freeze and hash the selected support, regenerate the adsorbate coordinates on that exact support, rerun the registration audit, and label the branch in every input and energy term. Never mix restart files or energies between the 5.456 Angstrom and MP-20194 branches.
   - **Transferability:** Transferable branch/provenance rule; the numerical hashes and O mappings are project-specific.

## 2026-08-17: Wang 2012 Rh(111) CH4/CH3+H pilot

1. **Use ionic RMM-DIIS only as a close-checkpoint recovery, not as an untested initial optimizer.**
   - **Date and scope:** 2026-08-17, 21-atom Rh(111) CH3+H relaxation.
   - **Evidence:** Job 1314643 used `IBRION=2`, `POTIM=0.2`, reached `NSW=100`, and remained at maximum free-atom force `0.134404773 eV/Angstrom`. Starting from that complete same-system checkpoint, job 1314688 changed only the ionic optimizer to `IBRION=1`, `POTIM=0.1` and reached `0.046855094 eV/Angstrom` in two ionic steps and 38 s walltime while retaining three C-H bonds near 1.10 Angstrom, one separated H at 3.357 Angstrom, and all fixed atoms.
   - **Lesson:** A verified near-minimum checkpoint can benefit dramatically from RMM-DIIS after a bounded CG segment stalls or oscillates.
   - **Operational rule:** First prove EDIFF, complete forces, restart integrity, preserved chemistry, and proximity to the target basin. Then make one bounded `IBRION=1` continuation with a small `POTIM`; do not apply this evidence as a blanket initial-geometry default.
   - **Transferability:** Transferable recovery pattern; the exact `POTIM=0.1` is system-specific.

2. **Never form an energy difference from one converged tetrahedron state and one watchdog-stopped state; replace the whole pair with a declared common convention.**
   - **Date and scope:** 2026-08-17, Rh(111) CH4 versus CH3+H final statics.
   - **Evidence:** With common `ISMEAR=-5`, CH3+H job 1314700 converged, but CH4 job 1314698 retained an approximately `6.3E-5 eV` two-point SCF oscillation through 176 Davidson steps and was watchdog-stopped. A lower-mixing CH4 retry, job 1314713, still oscillated by approximately `6.4E-5 eV` through 237 steps. Both stopped jobs had PBS `Exit_status=0` and VASP timing footers, but neither met `EDIFF=1E-6`. A newly matched `ISMEAR=1`, `SIGMA=0.2 eV` pair, jobs 1314739 and 1314740, converged to `VALID_FINAL_ENERGY`; their entropy terms were `0.797249` and `0.126096 meV/atom`, and their common `energy(sigma->0)` difference was `+0.06853885 eV`.
   - **Lesson:** Metallic occupancy oscillation is a pair-comparability problem, not permission to accept an unconverged member or mix integration schemes.
   - **Operational rule:** Reject a watchdog/`NELM` endpoint even when `Exit_status=0`. If a bounded tetrahedron retry fails, record the protocol change before submission, recompute both pair members with the same metallic smearing, verify a small entropy term and all final-energy gates, and report the common corrected-energy convention plus the tetrahedron failure as a method boundary.
   - **Transferability:** The pair-consistency and evidence rule is transferable; the need for a smearing fallback and the numerical energy are system-specific.

## 2026-08-18: Wang 2012 Rh(111) CH3(fcc) step-2 sensitivity

1. **A paper-specified adsorption site does not identify a unique local basin.**
   - **Date and scope:** 2026-08-18, `CH3 -> CH2+H` step-2 sensitivity on the four-layer Rh(111) p(2x2) slab.
   - **Evidence:** The baseline CH3(fcc) reconstruction had final E0 `-129.40236058 eV`, nearest C-Rh distances about `2.402 Angstrom`, and produced `-48.749 kJ/mol` for step 2 against the paper's `-10.2 kJ/mol`. A bounded candidate with the same fcc site but initial carbon height `1.40 Angstrom` and CH3 phase `0 deg` relaxed to E0 `-129.82092708 eV`, nearest C-Rh distances `2.262 Angstrom`, C-H distances near `1.122 Angstrom`, maximum allowed force `0.04350 eV/Angstrom`, and produced `-8.363 kJ/mol`. A second valid candidate at initial height `1.55 Angstrom` retained the weak basin and produced `-48.772 kJ/mol`; the `1.48 Angstrom/60 deg` candidate was SCF-incomplete and was rejected.
   - **Lesson:** For reconstructed molecular adsorption states, a site label such as fcc is insufficient to define the energy reference. Initial height and orientation can select distinct relaxed basins separated by about `0.419 eV` in the CH3 endpoint and about `40.4 kJ/mol` in the reaction energy.
   - **Operational rule:** Before attributing a large reaction-energy mismatch to the functional or pseudopotential, test a small, declared set of symmetry-compatible initial heights/orientations for the endpoint that has a geometry mismatch. Accept only candidates with final EDIFF, force, fixed-layer, chemistry, static-precision, timing, and PBS allocation gates; do not use incomplete SCF energies.
   - **Transferability:** The multiple-basin warning is transferable to reconstructed surface adsorbates; the Rh(111) distances and numerical step-2 values are project-specific.

## 2026-08-28: Wang 2012 Rh(111) CH3+H first-endpoint registration correction

1. **Validate each adsorbate against its intended surface layer and site, not a visual label or the nearest projected atom across all layers.**
   - **Date and scope:** 2026-08-28, corrected `CH3(fcc)+H(fcc)` endpoint for Figure 11 on the four-layer Rh(111) p(2x2) slab.
   - **Evidence:** Candidate `ch3h_fccfcc_h135_p0`, relaxation job `1333425` and final-static job `1335594`, retained C and H within `0.02145` and `0.03684 Angstrom` laterally of their adjacent fcc sites. C remained threefold coordinated to surface Rh at `2.282/2.283/2.312 Angstrom`; C-Hads was `2.87296 Angstrom`, close to the paper's `2.884 Angstrom`. The final static passed EDIFF, complete-force, fixed-layer, timing, `LREAL=.FALSE.`, and group-allocation gates with E0 `-133.63550367 eV`. The earlier endpoint instead relaxed to `CH3(top)+H(fcc)` and is superseded for step 1.
   - **Lesson:** A subsurface Rh can project beneath an fcc hollow, so an all-layer lateral nearest-neighbor test can falsely resemble a top site. Site classification must use the outermost surface Rh layer together with three-dimensional coordination and the declared initial hollow coordinate.
   - **Operational rule:** Before accepting a reconstructed coadsorption endpoint, record each adsorbate's lateral displacement from the declared site, identify coordination using only the outermost surface layer, verify molecular connectivity, and require the final uniformly configured static. Do not reuse an energy merely because its directory name says `fcc`.
   - **Transferability:** The layer-aware registration audit is transferable; the numerical distances and corrected Figure 11 endpoint are project-specific.
