# Project contract

Read this file for project-specific paths, frozen values, software, and current stage. Reverify live state before submission because paths, permissions, modules, and allocations can change.

## Project and evidence sources

- Local root: `C:\Users\ASUS\WPSDrive\1410193611\WPS云盘\Rh-CeO2-SMSI-Junbo Tong performed`
- Local reproduction root: `<local-root>\reproduction`
- Vanda root: `/scratch/junbotong/Rh-CeO2-reproduction`
- Target paper: Yu et al., *Nature Communications* 16, 9072 (2025), DOI `10.1038/s41467-025-64140-4`.
- Calibration order: CeO2 bulk/environment check -> clean CeO2(111) -> Rh/Rh3-CeO2(111) -> adsorption/vacancy/charge analysis -> paper-level comparison.
- Public paper/SI/Source Data did not provide author POSCAR, CONTCAR, CIF, or XYZ files. Label generated coordinates as paper-specification reconstructions.

## Known Vanda implementation

- Scheduler: PBS only.
- VASP executable last verified: `/nfs/home/svu/junbotong/software/vasp/NUS_HPC_VASP/vasp_632_vtst_solpp_beef_std`.
- VASP implementation used for the clean slab: 6.3.2; paper reports 5.4.4.
- PAW library: PBE.54; final OUTCAR titles were `PAW_PBE Ce 23Dec2003` and `PAW_PBE O 08Apr2002`.
- Bader: `/nfs/home/svu/junbotong/opt/bader-1.05/bader`.
- VTST scripts: `/nfs/home/svu/junbotong/opt/vtstscripts`.
- VASPKIT: `/home/svu/junbotong/software/vaspkit-1.5.1` and `~/bin/vaspkit`.
- Conda/postprocessing: `/home/svu/junbotong/software/conda-envs/vasp-post`.
- Known working clean-slab parallel layout: 36 MPI ranks, `KPAR=4`, `NCORE=3`; benchmark again after adding Rh or changing k points/NBANDS.
- `/Project_Storage` was not accessible from batch compute nodes. Use `/scratch`, and archive critical results because scratch retention is limited.

## Allocation contract

- Every current Vanda CPU calculation in this project must use group project `CFP03-CF-126`; never fall back to `personal-junbotong`.
- Before every submission or continuation, refresh the amgr session with the user's helper `ssh vanda 'bash "$HOME/hpc_login.sh" > /dev/null 2>&1; hpc project'` (silent; never read or print the script; superseded the "user must personally complete `amgr login`" rule on 2026-09-24), then require `CFP03-CF-126`, user `junbotong`, and a positive CPU balance. Ask the user for `ssh -tt vanda amgr login` only if the helper fails.
- Require the exact directive `#PBS -P CFP03-CF-126` in the inspected submission script and verify the post-submit PBS metadata/accounting project. Obtain explicit authorization for the particular calculation even after the allocation gate passes.
- CN-079 twice failed before user-script execution; CN-128 was used as a temporary recovery constraint. Do not permanently pin a host without rechecking cluster health.

## Frozen clean CeO2(111) result

- Main lattice constant: paper value `a=5.456 Angstrom`.
- The completed seven-point EOS gave `a0=5.5030617 Angstrom`; retain only as a sensitivity control, not the main surface lattice.
- Slab: Ce48O96, 144 atoms, CeO2(111) `p(4x4)`, three O-Ce-O trilayers, 12 Angstrom vacuum.
- Constraints: top two trilayers free; bottom trilayer fixed; 96 free and 48 fixed atoms.
- Physics: spin-polarized PAW-PBE, Dudarev Ce 4f `Ueff=5 eV`, `ENCUT=400 eV`, Gamma `2x2x1`, `ALGO=Normal`.
- Final force threshold: maximum allowed atom force `<0.05 eV/Angstrom`.
- Canonical local structure: `reproduction\02_CeO2_111_slab\relax\POSCAR.final_relaxed`.
- Frozen result directory: `reproduction\02_CeO2_111_slab\relax\run_021_final_lreal_false`.
- Final clean-slab energy: `-1151.98687976 eV`, usable only inside a uniformly configured `LREAL=.FALSE.` energy cycle.
- Final maximum/RMS free-atom force: `0.046024480 / 0.029421224 eV/Angstrom`.
- Final PBS job: `1300819.stdct-mgmt-02`, `Exit_status=0`.
- Final input POSCAR SHA-256: `4502cd347f8a3c7b667a729a0eb027dcc3cf968f1a27883058eb11593c84ec53`.
- Attempts 001-021 consumed `299:17:28` aggregate PBS CPU time. Do not reopen the clean-slab stage for reassurance-only calculations.

## MP-20194 support branch requested later

- Structural source: Materials Project `mp-20194` conventional-standard CIF, cubic `a=5.46745 Angstrom`.
- Derived slab: Ce48O96 CeO2(111), p(4x4), three O-Ce-O trilayers, 12 Angstrom vacuum, 96 free and 48 fixed atoms; in-plane length about `15.4642838832 Angstrom`.
- Geometry run: `1332635.stdct-mgmt-02`, actual PBS project `CFP03-CF-126`, `Exit_status=0`, 36 ranks, walltime `02:34:45`, aggregate CPU time `92:27:42`.
- Local geometry: `reproduction\01_bulk_CeO2\materials_project_mp-20194\slab_relax\run_003_relax_48h_from_scf_checkpoint\CONTCAR`, SHA-256 `4395a1fe4621f7c44114cf0c1e4c07ff1087ff6307f3a5985dfea84e9a4c3b62`.
- The run passed the relaxation contract with final maximum/RMS free-atom force `0.042263136 / 0.020206478 eV/Angstrom`, seven complete force blocks, final EDIFF, intact fixed atoms, and timing footer. It used `LREAL=Auto`; treat the geometry as `VALID_RELAXED_GEOMETRY`, not its energy as `VALID_FINAL_ENERGY`.
- The registered bare-Rh3 starting candidate for this branch is `c05_mp20194_run003_three_o_registered`, with Rh145/Rh146/Rh147 independently nearest to O71/O61/O126. It contains no H and has no Rh3 DFT result yet.
- This branch is not coordinate-, restart-, or energy-compatible with the frozen paper-`a=5.456 Angstrom` branch. Name the branch in every run and never mix reference energies or restart files.

## Dynamic-SMSI personal topic (added 2026-11-10)

- Local root: `D:\OneDrive - National University of Singapore\ComputeChem`, one dated folder per stage
  (`DynSMSI_stage2_interfaces_20260910` ... `DynSMSI_stage7_first_CH_cleavage_20261015`); shared rules in
  `ComputeChem\AGENTS.md`.
- Vanda: `/scratch/junbotong/Dynamic_SMSI_stage*_*/`; current stage
  `/scratch/junbotong/Dynamic_SMSI_stage7_first_CH_cleavage_20261015/` (`inputs_3x3/`, `neb_3x3/`, `monitor/`,
  `SUBMISSION_stage7.txt`).
- Allocation `CFP04-CF-046` (stage 4 onward), `#PBS -l walltime=72:00:00`, watchdog 250200 s.
- Physics contract (all new jobs): PBE+U Ce 4f Ueff 5 eV, ENCUT 450, ISPIN 2, no MAGMOM except Ce-containing NEB
  bands (Ce 1, others 0), ISMEAR 1 / SIGMA 0.10, EDIFFG -0.02 (endpoints) / -0.05 (NEB), bottom atom at z = 0 with
  >= 15 A vacuum, references rerun with the same settings.
- Supervisor plan for stage 7 (2026-10-15, sizes changed 2026-10-29): first C-H cleavage of CH4 on four models;
  ordinary NEB first, CI-NEB only on reviewed paths, then a frequency check.
- Procedures: [dynsmsi-howto.md](dynsmsi-howto.md); rules and incident history:
  [dynsmsi-vasp-playbook.md](dynsmsi-vasp-playbook.md).

## Current scientific boundary

The old paper-`a=5.456 Angstrom` clean support has a final `LREAL=.FALSE.` result. The later MP-20194 branch has a force-converged `LREAL=Auto` geometry but still lacks its final `LREAL=.FALSE.` clean-support energy. Rh/Rh3 structures, adsorption energies, vacancy energetics, Bader charges, DOS, and quantitative reproduction of the paper's central figures remain incomplete. Freeze the explicitly declared support branch for each candidate and never mix the two branches.
