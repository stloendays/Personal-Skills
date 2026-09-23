# History -> checks

## DynSMSI round 1-2 (VASP on NUS Vanda / PBS, 2026-09-10 .. 09-23)

| Date | What happened | Root cause | Check in the monitor | Kind |
|---|---|---|---|---|
| 09-10/11, 09-19 | SCF oscillated by 0.1-8 eV for 200+ steps | self-consistent dipole correction (LDIPOL) on an asymmetric metal/oxide slab | current SCF >= 150 steps and max \|dE\| of the last 30 >= 1e-2 eV | ATTENTION |
| 09-11 | spin SCF hit NELM inside a relaxation; later ionic steps meaningless | spin-polarised SCF from a superposition density | any of the last 3 ionic steps used NELM electronic steps | ATTENTION |
| 09-11..15 | qsub refused before and during datacenter maintenance | all routing queues disabled | qsub error mentions disabled / not enabled | INFO, retried next run |
| 09-12 | 7 jobs killed at walltime although a watchdog had written STOPCAR | LSTOP only stops after the current ionic step, which took longer than the margin | walltime used >= limit - 5 min -> "walltime kill" classification | INFO + restart |
| 09-12 | ZBRENT "fatal error in bracketing" abort | CG line search near the minimum | fatal-marker scan of vasp*.out / .o (ZBRENT, EDDDAV, ZHEGV, BRMIX, VERY BAD NEWS, forrtl, BAD TERMINATION, out of memory, No space left) | ATTENTION, no blind restart |
| 09-12 | restart helper silently did nothing | empty glob under `pipefail` | every automatic action must return a job id | ATTENTION if not |
| 09-13 | monitor reported queued jobs as running | text column parsing | job state only from `qstat -f -F json` | design rule |
| 09-15, 09-20, 09-23 | "job held, too many failed attempts to run" (Exit -3 / -10), 21 start failures in about a minute | node-side launch failure; on 09-23 the home quota | qdel + resubmit the same script; 3rd hold for the same system -> ATTENTION | action / ATTENTION |
| 09-18 | a "maxF" column including fixed atoms was read as "not converged" | fixed-atom forces are non-zero | forces only over atoms flagged T T T | design rule |
| 09-20, 09-21, 09-23 | spin stage (B / B2) hit NELM while still descending | slow ALGO=All convergence | resume from WAVECAR; 2nd B2 hit -> ATTENTION (ask Fable) | action / ATTENTION |
| 09-21 | I1 relaxation: Ce spins went 4 up -> 3 up 1 down at a segment boundary | LSTOP not reached within the margin -> PBS kill -> no WAVECAR; next segment re-seeded spins from a stale non-spin WAVECAR | total mag jump > 1.5 muB within a segment and across a restart; WAVECAR older than the ended segment's start at restart time | ATTENTION |
| 09-23 | D2 SP total mag ~0 read as "spin collapse" | really AFM 2 up 2 down, while its relaxation was FM | at SP end: per-Ce moments, spin label vs relaxation, any \|m(Ce)\| < 0.5, SP - relax energy shift vs the reference system's shift (tolerance 0.3 eV) | ATTENTION |
| 09-23 | three jobs on two nodes died in the same minute, no VASP error; guards then failed to start | home quota 40 G hard limit exceeded (Isilon "Hard Last Exceeded" = the minute of death) | quota gate: offload finished runs >= 85 %, block submissions >= 95 % (live `du` because `hpc space` is cached ~1 h); >= 2 abnormal ends within 15 min -> ATTENTION | action / ATTENTION |
| 09-23 | server-side dependency guard jobs system-held | same quota event; compute-node qsub unreliable | no server-side guard jobs; the scheduled monitor does it | design rule |
| 09-22, 09-23 | scheduled agent runs: API 500, session limit, Fable limit | agent-side quotas and outages | deterministic layer never depends on the agent; takeover failure detection + Fable fallback | design rule |
| 09-23 | two agents inspecting and about to act on the same jobs | a routine and an interactive session overlapped | takeover lock, script lock, re-check before acting, stand down on recent foreign actions, `PAUSE` | design rule |

Additional checks added without a specific incident but cheap and physically motivated: OSZICAR not updated for 2 h
while R (stall), E0 rising > 0.1 eV between consecutive ionic steps, Fmax_free not lower at the end of a segment than
at its start, adsorbate atom > 5 A above the top metal layer (desorption), O-O < 1.45 A (O2 formation), queued > 24 h
(INFO, check queue congestion first).

Replay results used to validate the checks (2026-09-23): 30a attempt-1 LDIPOL sloshing flagged at SCF 208
(|dE| 2.4 eV); I1 seg1 -> seg2 spin reset flagged (4.00 -> 2.04 muB); D1 stage-A oscillation at ~1e-3 eV, D2 B2
killed at dE 5e-6 and D2 NELM-800 hit not flagged as oscillation.

## Generic categories to search for in any project's history

- **Storage**: quota, scratch purge, full disk, stale restart files, symlinks broken by a move.
- **Scheduler**: holds, start failures, walltime kills, queue closures and maintenance, dependency jobs, accounting /
  allocation sessions, jobs that "finished" with success status but no scientific result.
- **Numerics**: SCF oscillation vs slow descent, electronic limit inside an ionic loop, optimizer aborts, energy rising,
  forces not decreasing, restarts from mismatched wavefunctions or densities.
- **Physical state**: magnetic/spin state changes, oxidation-state changes, structure falling apart, atoms leaving the
  surface, bond formation that should not happen, results inconsistent with a reference system.
- **Automation itself**: silent no-op helpers, parser false positives, duplicated submissions, agent quotas and
  outages, two agents on the same object, notifications nobody sees.
