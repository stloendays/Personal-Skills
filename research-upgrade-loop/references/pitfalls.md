# Pitfalls met in the QoI program (symptom → cause → fix)

Grouped by where they bite. Dates are 2026.

## Science and certificates

| Symptom | Cause | Fix |
|---|---|---|
| Later moment certificates looked fine but were not on their own partition (10-25) | `Bader.__call__` rewrote REFCAR only when the id changed; `certify_m` always passed `"dec"` | distinct partition id per decoded artifact (`dec-<writer>-<tau>`), or rewrite on every call; rerun affected studies; replace numbers |
| Headline >95% shrank under audit (09-11) | extra tight-ladder access targeted at eligible materials | equal-opportunity control; report the design-independent comparison; keep the old figure as provenance |
| A "fold" shrank from 4.41× to 2.55× (09-01) | unweighted convenience sample | weight to the real population (strata); give the interval |
| Domain idea lost to a generic baseline (09-01) | substituted the prior for a strong predictor | compose with the strongest generic method; measure the strongest baseline first |
| Law looked 10–22% from the optimum (rev 10) | container: zlib coding of zeros, JSON header | separate method from container; attribution ladder |
| New predictor worse at 1e-4 (10-25) | side information (parameters, structure) in small streams | count everything; restrict the prediction to the written shells; encoder falls back to the old variant |
| Lowest shells left unpredicted, where the operator weight is largest | fixed parameter count needed more orbits than the shell had | degree chosen per shell from its orbit count, a rule the decoder repeats (no side information) |
| Scope claim failed on a new cohort (10-08, slabs 26/32) | claim extended beyond what the cohort supported | narrow the claim to what holds; keep the data in the repository |

## Code

| Symptom | Cause | Fix |
|---|---|---|
| Re-encoded stream not certified | parameter re-parsed from a formatted string (9 significant digits, or 4 decimals for a margin) | keep and pass the float; never round-trip through text |
| Parser could not decode a variable-length block | the per-shell parameter count depended on the topology | give the parser what the decoder knows (shell orbit counts) |
| Memory blow-up on large grids | broadcasting h·x for all atoms at once | chunk the structure-factor sum (4 atoms at a time) |
| Aggregator skipped a writer with no checkpoints | `if not ck: continue` | count missing objects at their json bytes (the failure rule), and test that |

## Windows laptop

| Symptom | Cause | Fix |
|---|---|---|
| Claim test fails locally with UnicodeDecodeError | GBK console encoding | `PYTHONUTF8=1 PYTHONIOENCODING=utf-8` for every Python run |
| `print` of emoji crashes | GBK stdout | same, or write to a UTF-8 file |
| Python cannot open `/c/Users/...` paths | Git-Bash path passed to Windows Python | pass `C:\...` paths to Python |
| `cd x && VAR=... && ...` left VAR empty | short-circuit after a failing `ls` | assign variables on their own line |
| `python` not found | the Store alias, no system Python | use `cfpy` (the CatalystForge `.venv`, UTF-8 I/O set) or the project's declared interpreter |
| Background run lost at turn end | cdesktop job object (only when `CDESKTOP_SESSION_ID` is set) | `cdesktop-detach.ps1`, or the monitor |
| git prints "bad parents in commit … / geometric repack failed" | a dangling corrupt object in the shared object store | harmless to commits and pushes; check `git ls-remote`; clean up separately |

## Vanda / PBS

| Symptom | Cause | Fix |
|---|---|---|
| venv python silently prints nothing | missing libpython | `source /etc/profile; module load Python/3.12.3-GCCcore-13.3.0` before every venv call |
| Scripts fail with `\r` errors | `git archive` under `core.autocrlf` | stage with `-c core.autocrlf=false -c core.eol=lf`; check SHA-256 after copy |
| `Connection closed` then `Permission denied (publickey)` for ~20 min (10-26 00:40) | login node or shared filesystem trouble | treat as transient; the monitor reports SSH as user-only and acts on nothing; compute jobs keep running |
| Re-staging after collection (10-25) | staging marker checked before the collected state | after COLLECT the monitor decides only the finalization |
| `rm -rf` of 15 GB staging timed out the shell | many small files (venv) on Lustre | run deletes in the background; confirm with `ls` |

## Agents and orchestration

| Symptom | Cause | Fix |
|---|---|---|
| Unattended run would stop for approval | ExitPlanMode waits for the user | plan to a file; no ExitPlanMode when the user said no approval |
| Monitor status showed last round's headline | template string carried over by the patch script | add the string to the asserted patch list; replay |
| Headless finalization "done" in 30 min | it is fast when the review scripts already exist | still recheck numbers and audits in the main session |
| Foreground `sleep` refused | harness rule | background until-loop on the monitor files, exiting on success and on attention |
