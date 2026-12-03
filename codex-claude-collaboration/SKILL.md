---
name: codex-claude-collaboration
description: Coordinate an authorized Codex and Claude consultation, joint task, independent review, or handoff using the same local project state. Use when the user asks one agent to advise or review the other, asks them to work together, or requests shared project memory across the two tools.
---

# Codex and Claude collaboration

Read the nearest `AGENTS.md` and the project's canonical `PROJECT_STATE.md`. In a new chat or linked worktree, use [the shared project index](C:/Users/ASUS/.ai-shared/PROJECT_INDEX.md) and `git worktree list --porcelain` to locate the registered checkout. A linked worktree may have its own dated state file. Use it as task-specific evidence and write cross-task progress back to the registered shared state. A private workspace-level state can serve multiple checkouts. Keep it there and refer to it from project instructions. Keep private progress files outside public Git history. Follow cited plans, logs, or artifacts for the task. For a project's first adoption, keep durable project rules in `AGENTS.md` and give Claude a `CLAUDE.md` entry that imports the same state file. Keep project progress in that one state file and link to live reports and dated evidence where they are maintained.

## Assign the work

When the user requests joint work, Claude advises and Codex implements and validates by default. Use the user's assignment when they switch roles. The implementation owner owns writes and status updates for that task. The consultant reviews the material within the assigned scope and returns findings to the caller. The caller handles follow-up and retains the user-facing task.

Send the question or deliverable, working directory, source paths or permitted excerpts, allowed changes, and the acceptance check. Ask the consultant for a recommendation, supporting evidence, and a check the implementer can run. Pass relevant project facts and excerpts. Keep credentials, unrelated histories, and personal information out of the handoff.

## Send and receive

**Codex asks Claude.** Use the installed Claude Code adapter in PowerShell 7. Use plan mode for consultation. Read the result and keep the returned session ID if you need a follow-up.

```powershell
$reply = & 'C:/Users/ASUS/.claude/skills/delegate-to-claude-code/ask-claude.ps1' `
  -Dir $projectPath -TaskFile $questionFile -Permissions plan -Json |
  ConvertFrom-Json
```

For a follow-up, call the same adapter with `-Resume $reply.session_id` and the updated task. Check `is_error` and the reply itself before treating the consultation as complete.

**Claude asks Codex.** Use the installed dispatcher in read mode for review.

```powershell
& 'C:/Users/ASUS/.claude/skills/team-dispatch/dispatch.ps1' `
  -To codex -Access read -Dir $projectPath -TaskFile $questionFile -Name 'joint-review'
```

**Claude steers a running Codex App conversation.** Queue a message into that thread; Codex receives it when its current turn ends. The thread UUID is the tail of the session file name `C:/Users/ASUS/.codex/sessions/<date>/rollout-<time>-<UUID>.jsonl`; an exact thread name also works. Put long guidance in `D:/Research/Codex-Guidance/guidance/` and send its path plus the key points.

```powershell
codex queue --thread $threadId --message $text
```

When the reviewer cannot read the source directly, pass the smallest useful excerpt and its file path and line range. Have the reviewer identify whether it checked the source directly or reviewed the provided excerpt. If the reviewer returns a recommendation based on excerpts, verify the original artifacts in the implementation session. Keep the same access scope on retries.

## Record verified decisions

The implementation owner applies the accepted advice, independently verifies the deliverable, and updates the relevant part of `PROJECT_STATE.md` from its latest contents. Record the decision, source or verification result, unfinished work, and next owner when there is one. Keep scientific or engineering policy in the applicable project rules and retain provenance in the existing logs. A handoff carries evidence and ownership. Authority to submit jobs, change physics, publish, or perform other external actions still comes from the user and the project rules.
