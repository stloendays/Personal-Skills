---
name: delegate-to-claude-code
description: Hand a task to the local Claude Code CLI in headless mode from a session that has no local shell agent of its own (Claude Desktop, Fable), wait for it, and get the result back on stdout or in a file. Shares C:\Users\ASUS\.claude (CLAUDE.md, skills, memory). Not needed inside Claude Code itself.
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

The CLI is located at `D:\Download\npm-global\node_modules\@anthropic-ai\claude-code\bin\claude.exe`, falling back to
`claude.cmd` or whatever non-`.ps1` `claude` is on PATH. A run that ends with `is_error` exits 1.
