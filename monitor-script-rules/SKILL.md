---
name: monitor-script-rules
description: Rules for writing any scheduled or periodic monitoring script (HPC/PBS compute jobs, pipelines, anything that runs unattended). A deterministic script performs the mechanical, in-protocol actions; its ATTENTION ("需要处理") items start the project's configured headless takeover agent guarded by a lock, de-duplication and failure fallback; the ATTENTION conditions are derived from the project's historical failures and replayed on archived data before use. Use when asked to write or change a 定时脚本, 监控脚本, routine, cron / Task Scheduler monitor, or to "check the jobs every N hours".
---

# Monitor Script Rules

Standing rule set by Junbo Tong (2026-09-23): every scheduled monitor must keep working when no agent is available,
must hand the problems it will not decide to an agent automatically, and must know what a problem looks like from
the project's own history rather than from guesses.

## 1. Architecture: three layers

1. **Scheduler** — the OS scheduler, not an agent routine. On Windows: Task Scheduler, interactive logon of the
   current user (no stored password), `StartWhenAvailable`, `WakeToRun`, `MultipleInstances IgnoreNew`, an execution
   time limit, repetition at the cadence the user set. Agent-side routines are not reliable enough to be the only
   trigger (one run hit the session limit and did nothing; another overlapped a live session on the same jobs).
2. **Deterministic script** — does every mechanical action the protocol already allows (restart a stopped segment,
   resubmit a held job, resume an SCF, collect a finished result, housekeep quota), with
   - a lock so two instances never act at once, and state kept in a small JSON file;
   - decisions derived from the files and the scheduler's JSON output on every run (idempotent; a failed submission is
     simply retried next run);
   - a check that every action produced its expected effect (a new job id), otherwise ATTENTION;
   - counters that stop automatic repetition (e.g. 2nd NELM hit, 3rd crash, 3rd system hold) and escalate instead;
   - `PAUSE` file support: report only, act on nothing.
   Output: a Markdown report (one-sentence conclusion, one table, actions, ATTENTION, INFO, next check), an action log
   appended to the project's submission record, and machine-readable sections for the caller
   (`===REPORT=== / ===ACTIONS=== / ===ATTN=== / ===TOAST=== / ===FLAGS===`).
3. **Agent takeover** — when the report has ATTENTION items, the local wrapper starts the project's configured
   headless agent in the background (section 2; on this machine Claude Code, `claude.exe -p
   --dangerously-skip-permissions`, as in the Dynamic-SMSI reference implementation). INFO items are shown but never
   start an agent. The runner is the project's choice, not the host's that writes the script.

## Coding rules (user, 2026-10-26; applies to all code)

"入口只校验一次，拒绝重复判空和滥用 try/catch；单次逻辑不乱抽函数，低概率防御先征求同意。"

- **Validate once, at the entry point.** Check inputs where they enter (CLI arguments, file or config load, API/IPC boundary, public function). Code past that point trusts the validated values: no re-checking the same value for null, empty or range in callees.
- **No try/catch abuse.** Catch only where the code can actually handle or translate the error (top-level reporting, a real retry or fallback, a boundary that must not throw). Do not wrap blocks just to log-and-rethrow, swallow errors, or "be safe".
- **Do not extract one-off logic.** Logic used in one place stays inline. Extract a function only when it is reused, or when it names a genuinely separate concept the caller needs.
- **Ask before low-probability defense.** Guards for cases the entry validation already rules out (impossible states, rare race or IO edge cases, extra fallbacks) are proposed to the user with the concrete scenario, not added silently. Likely failure modes the task actually depends on are still handled.

## 2. Claude takeover contract

- Launch: `claude.exe -p --dangerously-skip-permissions`, prompt passed on **stdin** (no quoting problems with Chinese,
  spaces or newlines), working directory = project root so CLAUDE.md, memory and skills load. With PowerShell
  `Start-Process -PassThru`, read `$p.Handle` once before `WaitForExit`, or `ExitCode` comes back empty.
- The prompt names the protocol file (handoff / routine SKILL.md), lists the ATTENTION items verbatim, and requires:
  re-check live state before acting; no qsub/qdel while the script's lock exists or a same-name job is queued; stand
  down if a human or another agent touched the same job in the last 30 min; reversible in-protocol actions only;
  research-plan changes (functional, U, ENCUT, new configurations, contract parameters) are proposals, not actions;
  credentials are never handled — allocation logins are requested from the user; reset the script's counters after
  a fix so the script takes over again; first output line = one-sentence conclusion for the notification.
- Escalation model: consult Fable (Agent tool, `model: "fable"`) for off-protocol or repeatedly failing cases; if
  Fable reports a limit or is unavailable, continue with the current model and say so.
- Safeguards in the wrapper:
  - one takeover at a time (PID lock with a timeout);
  - same ATTENTION items (hash) already handled successfully -> do not relaunch; notify "waiting for you";
  - failure detection: non-zero exit, empty output, timeout, or text matching session/usage limit, model limit,
    API 5xx, not logged in -> "takeover FAILED" notification, not recorded as handled, retried next cycle;
  - output kept as `claude_takeover_<stamp>.md` and `claude_takeover_latest.md`; a `-Test` switch for a one-line
    smoke test and `-DryRun` to build the prompt without starting Claude.
- Never let the takeover and an interactive session act on the same jobs: when working interactively, either rely on
  the lock or set `PAUSE`.

## 3. Deriving the ATTENTION conditions from history

Before writing the checks:

1. Read the project's failure record: submission/restart logs, handoff notes, state files, lessons-learned files of
   related skills, and other agent sessions' transcripts (`~/.claude/projects/<project>/*.jsonl`; scheduled-task runs
   are the sessions whose first user message is empty or starts with `<scheduled-task`).
2. Write one line per past failure: *date — what happened — root cause — check*. Keep this table in the script's
   docstring (`HISTORY -> check`) so it grows with every new failure.
3. Turn each line into a check with an explicit threshold. Prefer root-cause signals (quota record, exit status,
   walltime used, stale restart files) over symptoms.
4. **Replay** every check on the archived data that showed the failure, and on normal trajectories, before relying on
   it: the failure must be flagged and the normal runs must not be.
5. Decide per check: automatic action (in protocol, reversible), ATTENTION (needs judgement), or INFO (will resolve
   itself, e.g. queue closed for maintenance).

`references/history-to-checks.md` is the table built for the DynSMSI VASP project (quota kills, PBS system holds,
LDIPOL charge sloshing, NELM hits, walltime kills without WAVECAR that reset Ce spins, agent limits, overlapping agents)
and a generic list of categories to look for in any project.

## 4. Reporting rules

- Notification + `status_latest.md` + timestamped copy + appended action log; SSH/connection failures are reported,
  never acted on (a control-plane failure is not a compute failure); after 3 consecutive connection failures say so
  explicitly (maintenance?).
- Report: conclusion first, one table, actions, needs-attention, notes, next check time. No risk tails.
- Junbo's standing instruction is “你之后的监控任务也要报告趋势” (2026-12-03). In each scheduled progress report, including healthy runs, say how much work finished since the last verified check and how the metric that decides success is changing. Give the comparison interval, values and units. Use several observations to distinguish improvement, a rebound, oscillation or a plateau. State which item currently limits progress when the evidence identifies one.
- Put the trend in the requested delivery channel at the agreed cadence. Save comparable samples in the existing monitoring log. With a first sample, a queued job or a restart, identify the baseline or the latest verified activity and compare only like-for-like measurements. A routine trend report does not trigger the takeover agent.
- When everything is finished, the script writes the final result table, marks DONE, and disables its own task.

## 5. Monitor hub (user, 2026-09-28): every monitor is shown in 监控总台

Every monitor is registered in, displayed by and managed from the monitor hub (`D:\Research\Monitor`; user guide and
the full contract: `D:\Research\Monitor\hub\monitor_hub_README.md` section 9). In addition to sections 1–4:

- **Register** the project in `D:\Research\Monitor\hub\monitor_hub_projects.json` (adapter `generic`), with the
  runner, the takeover records, the log, the final `results` and a read-only `live_query` where a server is involved.
- **Status file**: write `hub_status.json` every round (schema `D:\Research\Monitor\hub\hub_status.schema.json`):
  - `headline`;
  - `table` with per-row `tags`;
  - `attention` = only decisions the user must make;
  - `working`;
  - `error` = failures of the monitor itself;
  - `done`;
  - `results`.

  The Markdown report of section 4 can stay alongside it.
- **No console windows**:
  - Task Scheduler actions are `conhost.exe --headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File …`,
    because `-WindowStyle Hidden` alone flashes a Windows Terminal window.
  - Local loops run as cdesktop-detach jobs.
  - Child processes are started hidden.
- **UTF-8**: before redirecting claude/ssh output from pwsh, set
  `[Console]::OutputEncoding = [Text.Encoding]::UTF8; $OutputEncoding = [Text.Encoding]::UTF8`.
- **Takeover records** are stream-json (`--output-format stream-json --verbose`), saved as
  `claude_takeover_<YYYYMMDD_HHMM>.jsonl` or as a detach job's `output.log`, so the hub shows every step live.
- **Adjustable interval**: the scheduler's repetition, or `--interval <minutes>` plus `{interval}` in the
  registry's `start_cmd`.
- **Finish the job**:
  1. At DONE, write every deliverable the request asked for (with denominators and failure counts).
  2. Set `done: true` and list the files in `results`.
  3. Stop the monitor.
  4. Tell the user the results are on the hub's 最终结果 page.
- **Verify** in the hub (or with `python D:\Research\Monitor\hub\monitor_hub.py --dump`): the project appears, its
  first round is correct and no console window appears.

## 6. Reference implementation

**Takeover agent = Claude Code CLI** (user, 2026-09-24: "用cli来监控并操作"): run it headless (`claude.exe -p`),
not as a desktop-app sidebar session; the sidebar branch in the round-2 example is legacy. Keep the information in
sync on every takeover: both action logs, the handoff's current-jobs table, the project memory status line, and at
DONE the results pushed to the project repository. `examples/dynsmsi-stage3/` is the current CLI-only monitor
(stage-A/B VASP chains, final dipole single points, `~/hpc_login.sh` allocation refresh, DONE -> CLI finalisation).

`examples/dynsmsi-round2/` is the working monitor for the DynSMSI round-2 VASP jobs on NUS Vanda (5 h cadence):

| File | Role |
|---|---|
| `monitor_round2.py` | server-side deterministic layer (runs on the login node; HISTORY table in the docstring) |
| `monitor_round2.ps1` | local wrapper run by Task Scheduler: ssh, report files, toast, takeover launch, DONE handling |
| `claude_takeover.ps1` | headless Claude takeover with lock, dedupe, failure detection, `-Test` / `-DryRun` |
| `claude_takeover_prompt.md` | takeover prompt template (`{{ATTN}}` placeholder) |
| `offload_to_scratch.sh` | verified move of finished-run WAVECAR/CHG from the 40 G home quota to /scratch, symlink left |

Adapt paths, job names, thresholds and the protocol file; keep the structure and the safeguards.
