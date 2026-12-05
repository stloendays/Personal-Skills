# Incident record

Each rule in SKILL.md traces to one of these. When a new failure happens, add
it here with its date, evidence and rule, and replay the check on the archived
data before relying on it (see `monitor-script-rules`).

| Date | What happened | Evidence | Rule it produced |
|---|---|---|---|
| 2026-08-11 | Login and shared-filesystem timeouts while CN-128 kept computing | clean CeO2 slab campaign | SSH failure ≠ compute failure. Check PBS history before any action. |
| 2026-08-11 | CN-079 failed twice before the user script started | PBS history | Host pinning is temporary recovery. Remove it later. |
| 2026-08-11 | Frequent OUTCAR reads caused ssh/I/O timeouts | clean slab monitoring | Monitor via PBS state and OSZICAR. Read OUTCAR at milestones. |
| 2026-08-11 | `Exit_status=0` on an electronically unconverged graceful stop | attempt series 001–021 | PBS success is separate from a valid result. |
| 2026-08-27 | Allocation check stalled on asking the user to log in | user instruction | Run `~/hpc_login.sh` silently. Never read it. Always use the group code for Rh-CeO2. |
| 2026-09-06 | RhoCodec slab shards staged under `~/rhocodec` on a home FS 83 % full | user instruction | Manifest everything staged, verify the copy back, delete it all. |
| 2026-09-08 | Three wrong guesses (cores, expired allocation, queue name) for a long queue wait | `qstat -Qf batch_cpu`: 195 queued while `qstat -a` looked empty | Check real congestion first. `am_job_cache = {}` means "not started". Serial jobs go to `auto_free`. |
| 2026-09-20, 2026-09-23 | Three VASP jobs on two nodes died in the same minute. Dependents then failed 21× with Exit −3 and were held (`Hold_Types=s`) | home 41.25 G > 40 G at 15:57; job 1376827 earlier | Check the home quota first. Offload before a batch. qdel and resubmit held jobs. |
| 2026-09-22 | 48 h segments gave only 40–80 ionic steps for interface relaxations | stage-2 relaxations | Walltime 72 h with a watchdog at 250200 s. |
| 2026-09-23 | The desktop routine hit a session limit once, and once ran in parallel with an interactive session on the same jobs | routine logs | Deterministic monitor script plus headless takeover with locks (`monitor-script-rules`). |
| 2026-09-24 | Asked the user to `amgr login` although a helper existed | "我之前不是登录过了吗？为啥又要重新登录" | Refresh yourself. Ask only if the helper fails. |
| 2026-09-24 | User paused all calculations | round-2 campaign | Pause = PAUSE file + disable the scheduled task + STOPCAR (LSTOP / LABORT). |
| 2026-09-28 | Six running jobs cut to 48 h could not be extended back (`qalter` Unauthorized) | 1404041, 1407167, 1407171–174 | Walltime changes to running jobs are irreversible. Confirm first. An external watchdog was the only recovery. |
| 2026-09-28 | Stage-4 jobs had to charge CFP04-CF-046, not the Rh-CeO2 group code | stage-4 contract | Take the project code from the project rules for every batch. |
| 2026-09-30 | Truncated PBS job names did not match the monitor's list, so it resubmitted running jobs | stage-5 first monitor round | Track jobs by PBS id from the submission log and by the full `#PBS -N` name. |
| 2026-10-16 | Monitor raised "simultaneous death" for 11 jobs on 3 nodes | every job stopped exactly at NELM 500 | Before suspecting the cluster, check whether each job hit NELM; resume stage A from WAVECAR. |
| 2026-10-19 | Six auto-resume jobs exited 127 and never ran | resume scripts cut `job.pbs` before the `run_stage` function definition | Split job scripts at the first `run_stage` call; test a generated script on one directory first. |
| 2026-10-21, 2026-10-23 | Acceptance failed C1 (Fmax 0.078) although the resumed segment had converged; the stale verdict stayed in `state.json` | `OUTCAR_stageB_relax_r2` "reached required accuracy", Fmax 0.019 | Judge the newest `OUTCAR_<stage>*`; re-validate stored verdicts after fixing an acceptance bug. |
| 2026-10-23 | `ssh vanda` returned "Permission denied (publickey…)" from 22:23 and the relay tunnel 127.0.0.1:2222 was refused at the same time; the 5 h monitor failed | 17:23 run fine, 22:23 run failed; jobs kept running | Key/login problems are the user's to fix (password + MFA, `~/.ssh/authorized_keys`); never touch keys; resume monitoring once fixed. |
| 2026-10-26 | A 2-node NEB job was held: "job held, too many failed attempts to run", Exit −10, run_count 21, no output file; home quota was fine | job 1493918 | Node-side start failure. `qrls -h s` is Unauthorized: qdel and resubmit unchanged (1493938 then ran). |
| 2026-10-26 | NEB jobs queued although the campaign had only 2 jobs | 4 qoi jobs of another project were running | The 6-running-jobs limit counts all of the user's projects. |
| 2026-12-05 (reported) | C14 job 1691465 ran for about 6 h without completing an ionic step after allocation to GN-A40-065; the PBS node comment was "Unable to clean up one or more cgroups", another user's job shared the host, and the band was about 7× slower. A healthy same-switch two-node pair was unavailable. | User-reported incident; six-image step-188 CONTCARs and step-224 WAVECARs were retained and hash-checked; slow-run output preserved as *_r1_slownode; replacement job 1693426 was queued for lack of CPU. | For a slow-but-startable bad host, use a pre-VASP guard over the full allocated host list, reject GN-A40-065 without changing calculation files, release the allocation, retry after 900 s at most 6 times, and persist each new job ID/attempt in state.json and the submission log. A queued job has not reached the guard. Keep physics inputs unchanged. |
