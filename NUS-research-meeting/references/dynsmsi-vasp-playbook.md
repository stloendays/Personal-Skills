# VASP workflow playbook (Dynamic-SMSI / Rh-CeOx on Vanda)

Everything the user and the supervisor have required, every failure already paid for, and the tricks that work.
Collected 2026-10-26 and brought up to date 2026-11-10 from the project memory (stages 1-7, 2026-08 to 2026-11), the
Codex `reproduce-rh-ceo2-vasp/references/lessons-learned.md`, the stage-7 monitor takeover notes and the sessions.
Cluster operations (ssh, allocation, queues, quota) live in the `vanda-hpc` skill; deck and figure rules in
`group-meeting-deck.md`. Each item carries the date it was set or learned. **When two items disagree, the later date
wins**; superseded rules are kept and marked so the history stays readable.

Codex and Claude read this shared playbook. Agent procedures are in [dynsmsi-howto.md](dynsmsi-howto.md).

## 1. Binding requirements

### Supervisor (highest priority, never relax or "improve")

- Follow the supervisor's plan documents literally: `discussion progress-20260806.docx` (Dropbox, with Xiaoyan Li's
  revisions) and the dated weekly plans in GitHub `stloendays/Computational-Chemistry/Rh-CeOx-SMSI/weekly_plans/`.
  Do not extend the main line, reorder steps or swap models on your own (2026-09-24).
- Amorphous CeOx/SMSI = Ce2O3 **cluster** on Rh; crystalline SMSI = Ce2O3 **layer** on Rh. Never use a periodic layer
  as the amorphous model (2026-09-24). The SMSI overlayer is treated as reduced Ce2O3-type ceria; CeO2-type models are
  support/reference/control only.
- **ISPIN = 2 in every stage** of every new job, restart, refinement and reference. ISPIN 1 results are history only;
  no `INCAR_stageA_nospin` pre-step (2026-09-24).
- Kinetics: **ordinary NEB first (`LCLIMB = .FALSE.`) -> review the path -> CI-NEB only on credible paths** -> one
  imaginary mode. Report "ordinary-NEB estimate", "CI-NEB refined" and "TS validated" separately; a running NEB is
  "running", never "finished" (2026-10-15).
- Stage 7 scope is the first C-H cleavage only (CH4* -> CH3* + H*/OH*) on models A-D; CH3->CH2, CO2 dissociation,
  MvK cycles and microkinetics are deferred until the supervisor asks (2026-10-15).
- Model letters changed between stages: stage 7 has **B = Ce4O6 layer L6/Rh p(3x3), C = Ce2O3 cluster C3a/Rh p(4x4)**,
  the reverse of stage 6. Check the letters of the stage you are in. Since 2026-10-29 (supervisor, Notion 14) the
  stage-7 set is A = Rh(111) p(3x3), B = Ce4O6 layer/Rh(111) p(3x3), C = Ce2O3 cluster/Rh(111) p(3x3),
  D = Ce2O3 cluster/CeO2(111) p(2x2) 3 TL, in `inputs_3x3/`; the p(4x4) runs are history.
- Tell Xiaoyan Li / the user before any large campaign; stage 6 waited for her confirmation of five items (2026-10-13).

### User's input contract (all new calculations)

| Item | Rule | Since |
|---|---|---|
| ENCUT | 450 eV; 400 eV results never enter a 450 eV comparison | 2026-09-24 |
| Spin | ISPIN 2 | 2026-09-24 |
| MAGMOM | not written unless a paper supports the value (then cite it); ISPIN 2 default = 1 uB/atom. Exception: Ce-containing NEB bands use Ce 1 / others 0 | 2026-09-30; NEB 2026-10-27 |
| U | PBE+U on Ce 4f, Ueff = 5 eV (Dudarev), LMAXMIX 6 | stage 2 |
| Smearing | relaxation ISMEAR 1 / SIGMA 0.10; the final static single point that gives the energy ISMEAR 0 / SIGMA 0.05 | 2026-09-28 |
| Slab geometry | bottom atom plane at z = 0, all vacuum above, >= 15 A above the top atom; regenerate inputs from CONTCAR with z re-zeroed and selective dynamics kept | 2026-09-24 |
| References | rerun every reference (clean slab, gas molecules) with the batch's exact settings and cell; never reuse an old value | 2026-10-01 |
| Walltime | 72 h, watchdog at 250200 s writes LSTOP (relax) / LABORT (single point) | 2026-09-22, reconfirmed 09-28 |
| Project code | Dynamic-SMSI stage 4 onward `CFP04-CF-046`; Rh-CeO2 paper reproduction `CFP03-CF-126` | 2026-09-28 |
| Dispersion | main line without D3; D3 only as the sensitivity test | 2026-10-13 |
| Large models | relax at the Gamma point (KPAR 1, NCORE 6), final single point on the full mesh (ISTART 0, ICHARG 1) - user decision for the 150-atom D models | 2026-10-17 |
| DRM atmosphere | CH4:CO2 = 1:1 is a fixed, continuously flowing feed; compute Delta mu_O from that feed at 850 C, 1 bar (DRM -3.62, CO2 -1.95 eV); never write "outlet ratio unknown / assumed" | 2026-10-20 |
| Delta mu_O formula | cite Reuter & Scheffler PRB 65, 035406 (2001), NIST-JANAF, Wang-Maxisch-Ceder PRB 73, 195107 (2006) wherever the formula appears | 2026-09-22 |

### User's working rules

- Report in Chinese, results first, no risk/caveat tail, no defensive notes (global rules).
- Act, do not ask, for routine in-protocol steps; ask only for decisions that change science or cost (submitting a
  new campaign, changing physics). A user question phrased with doubt ("不是叫你...吗") is not an instruction to change
  running jobs: confirm before irreversible edits (2026-09-28 walltime lesson).
- When the user names the supervisor as the source, execute exactly as written.
- The monitor may auto-resume within protocol (same physics, no atom moves, no deletions) (2026-10-17). **Since
  2026-11-09 there is no cap on automatic resumes** ("你要确保cli的接手能够自动续算，不要有权限限制"): the monitor and
  the headless takeover resume, resubmit, `qrls`/`qdel` held jobs and change ALGO/NELM/mixing on their own; a loop is
  stopped only by "no new ionic step since the last resume". CI-NEB and adsorbate anomalies still go to the user.
- Stage A (spin single-point pre-convergence) was allowed but never shown: not in Dropbox, decks or deliverables
  (2026-09-28). **Since 2026-11-09 stage A is not run at all** ("不需要，之后都不需要算"): endpoints run only
  `stageB_relax`, NEB jobs carry `STAGEA_DONE` and go straight to the NEB.
- **Intermediate magnetic states are ignored** (supervisor 2026-11-06, "中途磁性态的错误不需要考虑，只需要最终的几何位置等信息
  一致就行"): never stop or resubmit a job because a moment drifts mid-run; at acceptance check the final geometry and
  the final Ce3+ count against the parent.
- **Never hand-build NEB keyframes or interpolate by hand** (user 2026-11-10, "不要用手动插值的方式做"). Fix the
  endpoints and interpolate with IDPP (`build_neb.py`).
- Batch_cpu allows **6 running jobs per user** (all projects). When jobs on the critical path queue behind side jobs,
  propose stopping the side jobs to the user (2026-11-10, "停掉让位").
- Sync at milestones without being asked: small inputs/results to GitHub `stloendays/Computational-Chemistry`,
  conclusions and plans to the Notion page "计算化学｜VASP、Rh–CeO₂、表面吸附与 SMSI", inputs to Dropbox only on request
  and minimal (INCAR/KPOINTS/POSCAR/job.pbs, no .py, no stage A).
- Before building any initial structure, read the paper's structure figures and geometry tables and copy the bond
  lengths/sites into the build script with their source (2026-08 Wang Fig. 2 lesson).
- Preserve every failed attempt and output: move to a dated `failed_*` or `*_rN` backup, never delete.

## 2. Standard chain and acceptance

**Current chain (stage 7 p(3x3)/p(2x2) set, since 2026-10-29 / 11-09):** one PBS job per system runs only
`run_stage stageB_relax LSTOP relax`. Start from a converged WAVECAR + CHGCAR of the closest accepted system
(ISTART 1, ICHARG 1; only a WAVECAR -> ICHARG 0; nothing -> ISTART 0, ICHARG 2), ALGO Normal, NELM 300,
IBRION 2, POTIM 0.20, NSW 400, EDIFFG -0.02, ISMEAR 1 / SIGMA 0.10. **The energy is E0 (sigma->0) of the converged
relaxation; no separate final single point** (supervisor, Notion page 14, 2026-10-29). ALGO All while reading a
WAVECAR diverged from SCF step 1 (+200-300 eV, model B, 2026-11-07): use ALGO Normal for WAVECAR starts.
Template: `inputs_3x3/B11_ref_fromB5b/job.pbs` (stage-B-only `run_stage`, 72 h, watchdog 250200 s).

Historical chain (stages 2-6 and the first stage-7 p(4x4) set), kept for reading old directories. One PBS job per
system ran (`run_stage <tag> <STOPKEY> <check>` in `job.pbs`):

1. `stageA_spinSP` - ALGO All, NELM 500, EDIFF 1E-5, ISTART 0/ICHARG 2 (MAXMIX 40 only here).
2. `stageB_relax` - reads A's WAVECAR (ISTART 1, ICHARG 1), IBRION 2 POTIM 0.20 (FIRE IOPT 7 for flat Ce/metal
   surfaces in stage 2), NSW 400, EDIFFG -0.02, LDIPOL off during relaxation.
3. `cp POSCAR POSCAR_start; cp CONTCAR POSCAR`
4. `stageC_SP` - ISMEAR 0 / SIGMA 0.05, EDIFF 1E-6, NSW 0. Its `energy(sigma->0)` is the energy used.

Exit codes from the chain: 3 = SCF not converged, 4 = relaxation not converged / watchdog, 2 = missing input,
127 = script error. `Exit_status = 0` alone proves nothing.

Acceptance (all required): "reached required accuracy" in the **newest** relaxation segment, "EDIFF is reached" in
the single point (historical chain only), free-atom Fmax <= 0.02 eV/A (fixed atoms excluded), fixed atoms unmoved
against POSCAR_start, final Ce moments ~0 (Ce4+) or ~1 (Ce3+) with no 0.3-0.8 values and the **final Ce3+ count equal
to the parent's** (`ce3_mismatch`), |m(Rh)| <= 0.3, adsorbate intact (C-H count, no desorption, no spontaneous
dissociation, no H2/O2 formation; a CH3 that leaves its site becomes a planar CH3 radical - label it CH3•, as D6),
and for an oxide layer on Rh **no rigid slide of the layer against the Rh top layer** (B5b slid 0.63 A, 2026-11-09).

Energies: `E_ads = E(CH4*) - E(parent) - E(CH4,g)`; `dE = E(FS) - E(lowest CH4*)` within one model and cell; never
compare raw totals across cells or compositions; E_int = E(CexOy/Rh) - E(CexOy) - E(Rh).

Result flow (stage 7): newest CONTCAR -> `results/raw/<name>/`, single-point E0 appended to `results/E_final_sp.txt`
-> `analyse_stage7.py` -> `render_stage7_ms.py` (render-venv) -> `build_deck_*.py` -> `Export-Slides.ps1` check.

## 3. Problems already met, and the rule each produced

### Electronic structure / SCF

| Date | Problem | Rule |
|---|---|---|
| 09-10 | LDIPOL on metal/oxide slabs caused SCF charge sloshing | LDIPOL off during relaxation; dipole only in statics if wanted |
| 09-11, 10-16 | Stage-A spin single points of Ce3+ systems hit NELM 500 (11 stage-7 jobs) | Not a cluster event: resume stage A from WAVECAR with only `ISTART 1, ICHARG 0` changed (`INCAR_stageA_spinSP_r1`, `job_resumeA.pbs`); stage-4 L6 then converged in 340 steps |
| 10-19 | B2 stage A still drifting: 4f occupation creeping ~0.03 eV / 500 steps, moment stable at 4 Ce3+ | user's option 2: fifth resume switches stage A to ALGO Normal only |
| 10-06 | BRMIX divergence at ionic step 12 | MAXMIX 40 keeps mixing history across ionic steps: keep MAXMIX in stage A only; resume from the last good CONTCAR without it |
| 09-21, 09-23 | A restart from an old non-spin WAVECAR reset the Ce spins (I1: mag 4.00 -> 2.04, Ce 4 up -> 3 up 1 down) | Never restart a spin run from a non-spin or other-system WAVECAR; report the spin state with the energy |
| 09-29 | Ce4O7 seeds gave 3 f1 Ce and one reversed spin (total mag -1.0) | Read per-Ce moments, not only the total |
| 09-30 | O2: no MAGMOM = 2*1.0 bit for bit; MAGMOM 0 gives the non-magnetic solution 1.114 eV higher | Keep O2 triplet; MAGMOM stays unset |
| 09-08 | Same Rh3/CeO2+H geometry has two SCF solutions (mag ~0 vs NUPDOWN 2, 0.039 eV apart) | Check spin-state alternatives when an energy matters at the 0.05 eV level |
| 08-17 | Metallic occupancy oscillation stopped one pair member (tetrahedron) | Never pair a converged and an unconverged member; recompute both with one smearing |

### Geometry / models

| Date | Problem | Rule |
|---|---|---|
| 09-19 | Starting configurations of one composition differed by 0.8-1.3 eV (10a/10b, 30a-30d) | Three or four starts per composition; D1-D3 differ by 1.0-1.4 eV |
| 09-19 | Free Ce4O6 film reconstructs to A-type Ce2O3 but on Rh it is not the lowest | Free-film ground state is not the supported ground state |
| 09-24 | In p(3x3) the cluster sits 2.3 A from its periodic image | Clusters and adsorbates beside clusters use p(4x4) (nearest image 4.9-7.9 A) |
| 08-27 | A good Rh3 triangle sat on the wrong O registration | Audit adsorbate-support registration (outermost layer only) before and after relaxing |
| 08-18 | Same "fcc" CH3 label relaxed into two basins 0.42 eV apart | Test a few heights/orientations before blaming the functional |
| 10-05 | An energy rise of 0.15 eV at one CG step | IBRION 2 trial step overshooting the minimum; the next steps fall back. Not divergence, do not intervene |
| 10-25 | D3 slowed to 2-4.5 h per ionic step late in the relaxation | Many SCF steps per ionic step (4f); energy still falls - wait, the monitor resumes at the walltime |
| 11-02 | The 3x3 builder copied B0's LDAUL to every species set: C adsorbates crashed, A1/A2 had U on C, D0/D1/D3 had U on O (13 jobs resubmitted) | When an INCAR template is reused across systems with different species, rebuild every per-species list (LDAUL/U/J, MAGMOM) from the POSCAR species line; the monitor checks LDAU per species |
| 11-05 | D6: the CH3 left Ce and relaxed to a planar CH3 radical (C-Ce 3.12 A, 0.44 uB on C) | Check that CH3 stays on its site before labelling a state CH3*(site) |
| 11-06 | D9 (a CH4* start) relaxed the cluster to a geometry 0.32 eV below the parent D1 (Ce13-O39 2.27 -> 2.02 A) | Re-relax the parent from that cluster (D10) and move the model's reference to it; every endpoint used with the new parent must be rebuilt on it (D7 was not, see NEB rows) |
| 11-09 | B5b (CH4* on the B2 slab) ended 0.262 eV below B2 because the whole Ce4O6 layer slid 0.63 A on Rh(111) (rigid: per-atom spread 0.08 A; Rh top 0.01 A); the slide happened at steps 121-166 after 120 quiet steps | Oxide layers on a mismatched metal have a flat sliding surface: after every relaxation compare the layer centroid with the Rh top layer. If it slid, rebuild the parent and every endpoint of that model on the new registry (B11 parent, B13 FS) instead of mixing registries |

### Scripts, monitors and files

| Date | Problem | Rule |
|---|---|---|
| 09-30 | Truncated PBS names did not match: the monitor resubmitted running jobs | Track jobs by PBS id from `SUBMISSION_*.txt` and by the full `#PBS -N` name |
| 10-16 | "Simultaneous death" alarm for jobs that all hit NELM 500 | Before blaming the cluster, check whether each job stopped at NELM |
| 10-19 | Auto-resume scripts cut `job.pbs` before the `run_stage` function definition: Exit 127, nothing ran | Split job scripts at the first `run_stage` *call*; test a generated resume script before relying on it |
| 10-21, 10-23 | Acceptance read the stale first-segment OUTCAR (C1 Fmax 0.078) although `OUTCAR_stageB_relax_r2` had converged; state.json kept the old verdict | Always judge the newest `OUTCAR_<stage>*`; after fixing an acceptance bug, re-validate the stored "stopped" states |
| 10-22 | D1 table mixed a 2x2x1 single-point energy with Gamma-point relaxation energies | Compare like with like: same k mesh and smearing for every number in one table |
| 10-25 | `build_stage7.py` imports `stage6_DRM_CH4_paths_20261013`, but the folder is now `DynSMSI_stage6_...`; the stage-2 PBS template is gone | New scripts add the renamed path to `sys.path` and take the PBS header from a stage-7 job; do not edit historical scripts |
| 10-25 | `open(f, "w").write(... open(f).read() ...)` truncated the file before reading it | Read into a variable first, then open for writing |
| 11-08 | A headless takeover died on "OAuth session expired" and the work waited for a human | The takeover retries an auth/limit/API failure 4 times, 15 min apart (`claude_takeover_stage7.ps1`); the next 5 h monitor run starts it again |
| 11-09 | /scratch filled up cluster-wide (df 100 %, own quota only 64 %): D8, NEB C and NEB D died with "No space left on device" / OUTCAR write failures, PBS went down, then the login nodes showed "URGENT MAINTENANCE" for 20 h | Disk-full, ZBRENT, MPI-killed and segfault markers are interrupts: resume from CONTCAR (`RESUMABLE_FATAL`). Queue pending submissions in a script (`submit_1109.py`) behind a local watcher that retries every 10 min, so nothing depends on someone being awake |
| 11-10 | After the outage PBS requeued the original NEB C job 1525494 (Rerunable, run_count 2, started from the old POSCARs) into the directory where the resume job 1535024 was already running | One live job per working directory: the monitor's `dup_jobs` keeps the non-requeued, state-tracked, newest job and `qdel`s the rest. Before any qsub, check that the directory has no queued or running job |
| 12-04 | PBS requeued C14 job 1659570 after its watchdog exit at step 224. All six first positions matched the original interpolation. The live CONTCARs were overwritten. | Check the PBS launch count and each first evaluated geometry. Archive the actual terminal band outside the workdir. The midnight snapshot recovered six post-step-188 CONTCARs and a separate evaluated band. [Recovery and archive procedure](dynsmsi-howto.md#historical-neb-geometries) |
| 12-05 (reported) | C14 job 1691465 was stopped at 21:35 after about 6 h without a new ionic step on GN-A40-065 (cgroup-cleanup warning, co-scheduled load, approximately 7× slowdown). A healthy same-switch two-node pair was unavailable; replacement 1693426 is queued because CPU capacity is insufficient, so its host guard has not run yet. | Preserve output as *_r1_slownode; verify hashes for the six-image step-188 CONTCARs and step-224 WAVECARs; restore each image's CONTCAR to the selected step-188 geometry before auto-resume. Keep INCAR, KPOINTS, endpoints and 72 h walltime unchanged. Add the pre-VASP host guard to future affected band scripts: inspect all allocated hosts, reject GN-A40-065 without modifying calculation files, release the allocation, retry after 900 s up to 6 times, and update state.json plus the submission log with every new ID. C10 job 1685698 remains on the old script until its next submission. |
| 11-10 | After `qdel` of two side jobs PBS started the next job by submission order (D12), not the critical one (B13) | When freeing slots for a specific job, check `qstat` right after; a job that ran a minute can be `qdel`ed and resubmitted unchanged (no ionic step, WAVECAR untouched) to send it to the back |
| 11-10 | A job stopped on purpose would be "resumed" by the monitor at its next run | Add every deliberately stopped system to `RETIRED` in the monitor and say so in the takeover prompt |
| 10-25 | Windows text mode wrote CRLF into INCAR/job.pbs | Normalise every generated file to LF before upload |
| 10-26 | `seq -w 1 6` gives 1..6, not 01..06 | Use `seq -f %02g` for image directories |
| 10-26 | `energy(sigma->0)` is printed at every electronic step, so a profile read mid-SCF energies (-1044 eV) | Take the value after "FREE ENERGIE OF THE ION-ELECTRON SYSTEM" (one per ionic step); count ionic steps the same way |

### NEB (stage 7, 2026-10-26)

| Problem | Rule |
|---|---|
| Endpoint WAVECARs copied into the images (01-03 IS, 04-06 FS, ISTART 1, ICHARG 0) to keep the Ce3+ localisation: images next to the ends converged, every image farther away broke - A04 -1508 eV and B05 -1220 eV with a frozen rms(c), C04 -3.8e7 eV, B02/B03 at NELM 300 - and B/C lost 9 h without one ionic step (first blamed on A's odd NBANDS, which was not the cause) | **NEB images start from scratch: ISTART 0, ICHARG 2, default NBANDS.** Check the Ce3+ count per image at the review gate instead |
| 11-14, 11-20 | The same idea with the endpoint CHGCAR as well (B r2: WAVECAR+CHGCAR, ISTART 1 / ICHARG 1, NBANDS of the endpoint) on IDPP images kept 4 Ce3+ on every image and converged; the WAVECAR-only version (ICHARG 0) on the C run-2 geometry (CH3 on Ce, shaped on a 0-Ce3+ surface) again gave 10 h without an ionic step (01/04 NELM 300, 05/06 diverging at ~560 s per SCF step, moments 2 -> 0-1) | Seed a Ce band from the endpoints only with WAVECAR **and** CHGCAR (ICHARG 1), on IDPP images; rebuild the band from IDPP when its geometry was relaxed in a wrong electronic state |
| 11-20, 11-21 | B CI-NEB was submitted on Ce3+ count and dist.pl alone; the per-image geometry later showed C-H scission (02->03), a CH3-Ce + OH plateau (03-05) and CH3 -> O44 (05->06) in one band, so the climbing image 05 (+1.355 eV) sat on the intermediate. Its C+4H frequency check (no imaginary mode, lowest 28.5 cm-1) froze O44, the atom that moves 1.17 A in 05->06, so it could not test the C-O step | Before any CI-NEB, read the per-image geometry (C-H, H-O, C-metal, C-O) and which slab atoms move between neighbours; several steps in one band -> split it at the intermediate. In a partial-Hessian frequency check, free every atom that moves along the step (here the accepting O) |
| No ionic step after hours | Look at every image's OSZICAR: SCF count, dE, rms(c); one stuck image holds the whole band |
| 12-10 C5img_ci 1720199: the climbing image ran off the path (image 05 +0.79 -> +1.27 eV in 246 steps, C-Ce36 3.16 -> 3.53 A, past the FS 3.08 A); the CH3 Ce -> Rh saddle lay between ordinary images 04 and 05 | Watch the climbing image's energy and key distance against the end state; with approval, CI-NEB on the segment between the two ordinary images (3 IDPP images, IMAGES 3), energies against the full band's 00 ([howto §9](dynsmsi-howto.md#9-procedure-g-neb-converged---review-then-ask)) |
| 12-10 segment CI-NEB C5img45_ci 1731593 from scratch (ISTART 0 / ICHARG 2): 6 h 42 min, no ionic step, 275-290 SCF steps, moments 1.2-1.6 vs 2.0, E 1-3 eV above the ends; found only at the next manual check | First-hour SCF gate on every new band; segment seeds and CI-NEB key naming (`_ci`) in [howto §7](dynsmsi-howto.md#7-procedure-e-build-an-ordinary-neb-only-after-both-endpoints-are-accepted) |
| From scratch without MAGMOM (default 1 uB on every atom) the Ce-containing images converged into high-spin states: B06 -326.5 eV vs ~-353, total mag 31-42 (endpoints 4); C01 -452 vs ~-502 eV, mag 58 (endpoints 2). The endpoints never met this because stage A (ALGO All, NELM 500) settled the spin first | **Ce-containing NEB: MAGMOM = 1 on every Ce, 0 elsewhere** (user-approved exception to the no-MAGMOM rule, 2026-10-27, stage-4 precedent; valid when all Ce of both endpoints are Ce3+ - check the endpoint moments first, e.g. for model D). Metal-only bands (A) need nothing |
| With MAGMOM Ce 1 but ALGO Normal / NELM 300 the Ce images still did not converge: B01-04 hit NELM, moments drifted 4 -> 2.7-3.8; C 0.6-1.6 instead of 2 (8 h lost) | **Ce-containing NEB = two steps in one job** (`neb_two_step_20261027.sh`, user 2026-10-27): stage A on all images with the endpoint's `INCAR_stageA_spinSP` + IMAGES 6 + the NEB layout (KPAR 2 / NCORE 6) + MAGMOM, IBRION -1 / NSW 0, one ISTART 1 resume round if NELM is hit; `STAGEA_DONE` marker; then the NEB with ISTART 1 / ICHARG 0 reading each image's own WAVECAR (same geometry and layout, so it reads cleanly). IMAGES with IBRION -1 runs the six single points in parallel |
| **Superseded 2026-11-09** ("不需要，之后都不需要算", after the supervisor's 11-06 "intermediate spin states do not matter"): the stage-A-on-images step above is no longer run. New and resumed NEBs: `INCAR_neb` with ISTART 0 / ICHARG 2 and MAGMOM (Ce 1, others 0), `touch STAGEA_DONE` so `job_neb.pbs` skips stage A | Check the final Ce3+ count of every image at the review instead |
| 11-02 B NEB 1502824: radical images at +4 eV; the breaking C-H pointed away from the acceptor and the minimum-summed-displacement H matching moved one H 4.3 A | `match_h` gives the FS leaving H to the IS H nearest its FS position (the C-H that points at the acceptor breaks); build every IS with the breaking C-H pointing at the acceptor (B5/C9/C10/D9, 2026-11-05) |
| 11-06/11-09 NEB D (D9 -> D7): the IDPP band collapsed after 80 steps (image 04 H-H 1.09 A, +6.51 eV); a hand-built two-keyframe band then forced the same path. D7 put the CH3 across Ce13 on the other O (C lateral 2.35 A, dist.pl 5.52 A) and sat on the old D1 cluster | The FS was two events (C-H cleavage + CH3 migration) on another parent. Rebuilt D11 = D9 with only the transferred H moved onto its O (dist.pl 1.87 A); D12 = the CH3O* + OH* state on the D10 cluster replaces D7. NEB D = D9 -> D11 |
| 11-10 dist.pl on the planned NEB B (B5b -> B12): 8.53 A raw, 7.92 A H-matched, C lateral 3.96 A - the same pattern | Rebuilt B13 = B5b with only H50 moved onto O45 (dist.pl 2.24 A); NEB B = B5b -> B13; B12 stays as the CH3O* + OH* state |
| An NEB that ends unconverged (walltime, interrupt) | Resume in place: every image CONTCAR -> POSCAR (POSCAR/CONTCAR/OUTCAR/OSZICAR kept as `*_before_rN`), `touch STAGEA_DONE`, same INCAR, `qsub job_neb.pbs` (`neb_resume` in the monitor, 2026-11-09) |
| On 12-03 the ordinary C bands showed that historical low forces can coincide with a different distribution of images along C–H cleavage | Archive the whole evaluated band and compare per-image chemistry, effective forces, electronic states and adjacent-atom motion. Keep ordinary latest-CONTCAR resumes active. An older starting geometry is selected separately. [Historical NEB geometries, including the C14 frame-offset example](dynsmsi-howto.md#historical-neb-geometries) |
| 2026-12-05, C14 image 04, ionic step 1. Electronic iterations 41–43 took 487/472/456 s on 1691465 and 53/55/53 s on 1693426. Their Davidson NCG counts and energy changes matched at each iteration. Image 04 had also taken 440 s at iteration 39 on 1693426. | For Junbo's request “把每个像每个电子步的耗时也列出来”, match each image's OUTCAR `Iteration i(j)` and `LOOP: ... real time` to its OSZICAR electronic index. Tabulate seconds by ionic step, electronic step and image. Check the number of measured loops against the completed SCF count for each image. Compare timings at matching NCG and energy changes when assessing a node slowdown. [Six-image timing table](<D:/OneDrive - National University of Singapore/ComputeChem/DynSMSI_stage7_first_CH_cleavage_20261015/monitor/records/C14_1693426_first3_scf_seconds.csv>) |
| A 2-node NEB was put on system hold ("too many failed attempts", Exit -10, run_count 21, no output) | Node-side failure: users cannot `qrls -h s`; qdel and resubmit unchanged (the monitor now does this when VASP never started) |
| The stage monitor did not know NEB jobs | `monitor_stage7.py` NEB section: state, profile, LSTOP auto-resume (image CONTCAR -> POSCAR, backups `_rN`; the cap of 4 was removed on 2026-11-09), mark converged bands "待路径审查"; never starts CI-NEB |
| 11-06/11-09 NEB D (D9 -> D7) failed twice: the IDPP band collapsed (image 04 H-H 1.09 A, +6.51 eV after 80 steps), then a hand-built two-keyframe band forced the same path. Cause: the FS was not the IS's neighbouring elementary product - the CH3 crossed Ce13 to the other O (C lateral 2.35 A, dist.pl IS-FS 5.52 A) - and D7 sat on another cluster geometry (old D1 parent) | **Endpoint check with `dist.pl` before every NEB (user 2026-11-10, see the NEB build checklist below). Never hand-build keyframes or interpolate by hand (user 2026-11-10: "不要用手动插值的方式做")**: fix the FS instead (D11 = D9 with only the transferred H moved, dist.pl 1.87 A) and interpolate with `build_neb.py` (IDPP) |
| 11-10 dist.pl on the planned NEB B (B5b -> B12): 8.53 A raw, 7.92 A after H matching, C lateral 3.96 A - the same CH3-migration pattern as D9 -> D7 | Flag such a pair before building; do not submit it as a first C-H cleavage band |

### Connectivity and cluster

| Date | Problem | Rule |
|---|---|---|
| 12-05/06, Model C ordinary NEBs (two 36-core chunks). On C10 the split job 1695006 used CN-129 + CN-146. At the same starting geometry, its images 03/04 took median 410.7/418.7 s over the first 20 SCF iterations. With both chunks on CN-045, job 1696175 took 70.8/70.6 s at the corresponding iterations, all with matching Davidson NCG. | Both C bands request `#PBS -l place=pack` on new submissions. Read each running job's actual `exec_host` and compare per-image `LOOP: ... real time` at matched indices. C14 job 1693426 retained its earlier split allocation. Keep the GN-A40-065 guard and distinguish host placement from changes in electronic iteration counts. [Host allocations and matched timing evidence](<D:/OneDrive - National University of Singapore/ComputeChem/DynSMSI_stage7_first_CH_cleavage_20261015/monitor/records/neb_placement_20261206_0836.json>) |
| 10-23 | `ssh vanda` refused the public key (22:23) and the relay tunnel (127.0.0.1:2222) was down at the same time; monitors failed | Credentials are the user's: report, ask the user to log in with password + MFA and check `~/.ssh/authorized_keys`; jobs keep running meanwhile |
| 10-26 | Per-user limit is 6 **running** jobs across all projects (qoi jobs count too) | Check `qstat -u junbotong` before promising a start; extra jobs queue |
| 10-26 | Scratch filesystem 97 % full overall, user quota 500 G | WAVECAR copies for NEB (6 x 2 GB per path) are fine in scratch, never in home |
| 10-31 to 11-02 | `ssh vanda` refused the key for two days (cluster side; relay tunnel down too) | Wait and retry; jobs keep running. Never touch keys or ask for passwords |
| 11-09 to 11-10 | Urgent maintenance: the banner "URGENT MAINTENANCE NOTICE" followed by "Permission denied (publickey...)" | Not a key problem: retry later. A local watcher retried every 10 min and submitted the queued jobs as soon as the login came back |
| 11-10 | Same banner but `ssh` succeeded on the next try (login-node rotation) | Retry once before concluding Vanda is down |

## 4. Working tricks

- **Interpreters:** CatalystForge venv `D:\Research\CatalystForge\.venv\Scripts\python.exe` (ase 3.29, scipy,
  matplotlib, python-pptx); render venv `D:\Tools\render-venv\Scripts\python.exe` (ovito only). Plain `python` is
  the Store stub. On Vanda, plain `python3` (no ase).
- **Progress check without heavy I/O:** `grep F= OSZICAR | tail`, SCF count of the current ionic step with
  `awk '/F=/{n=0;next}/^(DAV|RMM)/{n++}END{print n}' OSZICAR`, step time from `grep LOOP+ OUTCAR | tail -3`.
- **Stage files:** each stage keeps `OSZICAR_<tag>`, `OUTCAR_<tag>`; resumes add `_rN`. `.o<jobid>` holds
  `stage=... end=... rc=` lines and `watchdog_stop`.
- **Parallel layouts:** 36 ranks, KPAR 4 / NCORE 3 for 4-k-point slabs; Gamma-only relaxations KPAR 1 / NCORE 6;
  the Stage 7 NEB builder uses 2 nodes and 12 ranks per intermediate image, KPAR 2 / NCORE 6.
- **Gamma relax + full-mesh single point** cut a D ionic step from 2-4 h to 0.5-1.3 h at 150 atoms.
- **Endpoint builders** reuse the stage-6 site logic (`ch4`, `ch3`, `add`, `tidy`); `tidy` flags the intended
  methoxy C-O bond (1.43 A) as a contact - expected, as in B4.
- **NEB build** (`build_neb.py`): match the FS H atoms onto the IS H by minimum summed displacement, unwrap in-plane,
  and build the approved number of IDPP images (six by default). Put endpoint OUTCARs (newest relaxation segment,
  same ISMEAR 1) in 00/ and the IMAGES + 1 directory. Run the [structural preflight](dynsmsi-howto.md#preflight-for-the-built-band)
  on staged inputs. Report the largest atom moves and the shortest periodic pair (< 0.9 A = overlap).
- **NEB endpoint check with VTST `dist.pl` (user 2026-11-10, mandatory for every NEB).** `dist.pl` is on PATH on
  Vanda (`~/opt/vtstscripts/dist.pl`); it prints the total mass-unweighted distance sqrt(sum |dr_i|^2) between two
  POSCAR/CONTCAR files, minimum image per atom, atom i against atom i. Run it on Vanda and put the numbers in the
  build report and in `SUBMISSION_*.txt`:
  1. `dist.pl <IS>/CONTCAR <FS>/CONTCAR` on the raw endpoints, then `dist.pl 00/POSCAR <FS image>/POSCAR` after the H
     matching. Atom order matters: A1 -> A2 is 6.08 A raw and 4.49 A matched, so judge the matched value.
  2. Image spacing: run `dist.pl` on consecutive POSCARs from 00 through IMAGES + 1 (procedure E1). IDPP gives similar steps
     (NEB D run 1: 0.79 A each); a jump between two neighbours means an atom swap or a wrap.
  3. Which atoms carry the distance (ase per-atom minimum-image displacement, or `diffcon.pl`). For a first C-H
     cleavage only the transferred H travels far and the C mainly drops onto the site below it: A1 -> A2 C lateral
     0.58 A / vertical -1.73 A, C10 -> C9 lateral 0.50 / -2.38 A, D9 -> D11 only H45 moves (1.87 A).
     **C lateral motion of about 2 A or more means the FS also contains a CH3 migration** (D9 -> D7 2.35 A,
     B5b -> B12 3.96 A): two events, not one elementary step. Rebuild the FS next to the IS (move only the
     transferred H onto its acceptor, keep the CH3 above its own site, relax) instead of forcing the band.
  4. Slab/layer atoms must stay put (same parent, same registry or cluster geometry). A slab contribution of more than
     a few tenths of an angstrom (D7: 2.33 A summed, max 0.50; B12: layer 0.98 A) means the endpoints sit on
     different parents: re-relax the FS on the IS's parent first.
  Only a pair that passes 1-4 goes to `build_neb.py`; when the IDPP band misbehaves, go back to this check, never to
  hand-made keyframes.
- **NEB INCAR:** the model's own relaxation INCAR plus the approved IMAGES count, SPRING -5, LCLIMB .FALSE., ICHAIN 0, IBRION 3,
  POTIM 0, IOPT 7, EDIFFG -0.05, NSW 500, LCHARG .FALSE., ISTART 0, ICHARG 2, KPAR 2, NCORE 6, and for
  Ce-containing bands MAGMOM = (number of Ce)*1 (rest)*0 in POSCAR species order (D: `MAGMOM = 14*1 32*0`); VTST binary
  `vasp_632_vtst_solpp_beef_std`; VTST perl scripts on PATH (`nebef.pl`, `nebresults.pl`; no gnuplot).
- **Driver:** `DynSMSI_stage7_first_CH_cleavage_20261015\stage7_next.py` (`d-parent`, `d-endpoints [--submit]`,
  `neb A B C [--submit]`); refuses to overwrite existing Vanda directories; logs every qsub to
  `SUBMISSION_stage7.txt`.
- **Monitors:** Windows task `vanda-stage7-monitor-5h` -> `monitor_stage7.ps1` -> Vanda `monitor_stage7.py`;
  ATTENTION starts a headless Claude takeover; status in `monitor\status_latest.md`, hub id `vanda-stage7`.
  Running the monitor by hand (`python3 monitor_stage7.py` in the monitor dir after `hpc_login.sh`) is the fastest
  way to trigger an in-protocol resume.
- **Spin-density figures** are rho_up - rho_down from CHGCAR's second block; OVITO isosurfaces need `--stride 3`,
  alpha 0.35, 6 samples/pixel and ~2.6 A padding.
