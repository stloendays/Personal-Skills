---
name: delegate-to-claude-code
description: Hand a task to the local Claude Code CLI in headless mode, wait for it, and get the result back on stdout or in a file. Use from Codex, from sessions without a shell agent (Claude Desktop, Fable) and, since 2026-10-06, from Claude Code itself to offload long or parallel self-contained jobs (extraction batches, reruns, builds, tests) under the delegation rule in the global CLAUDE.md. Use team-dispatch to hand work the other way (to Codex or agy). Shares C:\Users\ASUS\.claude (CLAUDE.md, skills, memory).
---

# Delegate to Claude Code

`ask-claude.ps1` starts a headless Claude Code run, feeds the task on stdin (no quoting problems with spaces, quotes,
newlines or Chinese), waits, parses the JSON result and prints the answer. Requires PowerShell 7 (`pwsh`).

```powershell
# one-shot
.\ask-claude.ps1 "统计 D:\Research\VHCCS 下有多少个 .py 文件" -Dir "D:\Research\VHCCS"

# multi-turn: keep the session id, then resume
$r = .\ask-claude.ps1 "读一下 PROJECT_STATE.md，总结当前阻塞项" -Dir "D:\Research\VHCCS" -Json | ConvertFrom-Json
.\ask-claude.ps1 "把第二个阻塞项的修复方案写成 3 步" -Resume $r.session_id

# long task from a file, result written to a file
.\ask-claude.ps1 -TaskFile .\task.md -Dir "D:\OneDrive - National University of Singapore\ComputeChem" -OutFile .\result.md
```

| Parameter | Default | Meaning |
|---|---|---|
| `-Task` / `-TaskFile` | — | task text, or a file holding it (preferred for long tasks) |
| `-Dir` | current directory | Claude Code working directory (loads that project's CLAUDE.md and memory) |
| `-Model` | `opus` | `opus` / `sonnet` / `haiku` or a full model id |
| `-Permissions` | `acceptEdits` | `acceptEdits`, `auto`, `bypassPermissions`, `manual`, `dontAsk`, `plan`; use `bypassPermissions` only for tasks known to be safe |
| `-Resume` | — | session id of a previous run, for multi-turn work |
| `-TimeoutSec` | 3600 | kill the run after this long |
| `-OutFile` | — | write the result text to this file |
| `-Json` | off | print the full JSON (session_id, cost, duration) instead of the result text |

For a Codex review initiated from Claude, the corresponding route is `team-dispatch` with `-To codex -Access read`. For joint tasks in either direction use `codex-claude-collaboration`.

## Running a job later, or unattended

- **Desktop scheduled tasks** (`mcp__scheduled-tasks__create_scheduled_task`, `fireAt` for one run) start a fresh
  session that does **not** inherit this session's bypass mode unless the creating turn was typed in the desktop
  app; the result of the create call says which. Such a run stops at its first tool call and waits for approval.
  On 2026-10-26 a 03:20 run sat at its first PowerShell call for 8 hours and did nothing.
  - Right after creating the task, tell the user to open it under Scheduled in the sidebar and either set its
    permission mode or press "Run now" once so the tools it needs (shell, Notion, Chrome, git push) are approved.
  - The prompt must be self-contained: paths, branch, interpreter, rules, deliverables, report format.
  - Check a run with `list_task_runs`: `status: running` with a `last_activity_at` minutes after `started_at` and
    nothing since means it is waiting on a prompt. Read it with `mcp__ccd_session_mgmt__list_events`.
  - Before doing the work elsewhere, stop the stuck run (`mcp__ccd_session_mgmt__stop_session`) so two agents never
    work in the same worktree.
- **"过 N 小时开始，不用我审批，做完为止"** (the user's usual form, 2026-10-22, 10-25): create a one-time task at that
  time with the whole plan in its prompt, have the user set its permission mode now, and tell the user the task's
  name and time. If the work may outlast the usage window ("额度达到之后等下一个5小时就继续"), add a second one-time
  task about 5 h later that resumes from the project's `PROJECT_STATE.md` / `PLAN.md`, and have every run record its
  progress there before it ends.
- **A job that must run unattended** (no one to approve): use `ask-claude.ps1` with an explicit `-Permissions`
  inside a dedicated worktree, launched through `C:\Users\ASUS\.claude\tools\cdesktop-detach.ps1`, and register it in
  the 监控总台 when it needs watching.

The CLI is located at `D:\Download\npm-global\node_modules\@anthropic-ai\claude-code\bin\claude.exe`, falling back to
`claude.cmd` or whatever non-`.ps1` `claude` is on PATH. A run that ends with `is_error` exits 1.
