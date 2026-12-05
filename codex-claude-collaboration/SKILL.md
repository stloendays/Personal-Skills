---
name: codex-claude-collaboration
description: Coordinate an authorized Codex and Claude consultation, joint task, independent review, or handoff using the same local project state. Use when the user asks one agent to advise or review the other, asks them to work together, asks Codex to pass their words to a specific Claude conversation (转达给 Claude、告诉 Claude 那个对话), or requests shared project memory across the two tools.
---

# Codex and Claude collaboration

Read the nearest `AGENTS.md` and the project's canonical `PROJECT_STATE.md`. In a new chat or linked worktree, use [the shared project index](C:/Users/ASUS/.ai-shared/PROJECT_INDEX.md) and `git worktree list --porcelain` to locate the registered checkout. A linked worktree may have its own dated state file. Use it as task-specific evidence and write cross-task progress back to the registered shared state. A private workspace-level state can serve multiple checkouts. Keep it there and refer to it from project instructions. Keep private progress files outside public Git history. Follow cited plans, logs, or artifacts for the task. For a project's first adoption, keep durable project rules in `AGENTS.md` and give Claude a `CLAUDE.md` entry that imports the same state file. Keep project progress in that one state file and link to live reports and dated evidence where they are maintained.

## Assign the work

When the user requests joint work, Claude leads and reviews, and Codex implements and validates by default (user, 2026-12-03: Claude may assign work to Codex directly and reviews every result). Use the user's assignment when they switch roles. When the user tells Claude to carry out a decision that Codex had put to the user, Claude does it and then tells the Codex thread that its pending question is void and what changed, so the two agents never act on the same job. The implementation owner owns writes and status updates for that task. The consultant reviews the material within the assigned scope and returns findings to the caller. The caller handles follow-up and retains the user-facing task.

Send the question or deliverable, working directory, source paths or permitted excerpts, allowed changes, and the acceptance check. Ask the consultant for a recommendation, supporting evidence, and a check the implementer can run. Pass relevant project facts and excerpts. Keep credentials, unrelated histories, and personal information out of the handoff.

## Send and receive

**Codex asks Claude.** Use the installed Claude Code adapter in PowerShell 7. Use plan mode for consultation. Read the result and keep the returned session ID if you need a follow-up.

```powershell
$reply = & 'C:/Users/ASUS/.claude/skills/delegate-to-claude-code/ask-claude.ps1' `
  -Dir $projectPath -TaskFile $questionFile -Permissions plan -Json |
  ConvertFrom-Json
```

For a follow-up, call the same adapter with `-Resume $reply.session_id` and the updated task. Check `is_error` and the reply itself before treating the consultation as complete.

**Codex relays the user's words into an existing Claude conversation.** When the user tells Codex to pass something to a particular Claude conversation (one they know by its sidebar title), use [`scripts/send-to-claude-session.ps1`](scripts/send-to-claude-session.ps1). It finds the conversation in the desktop app's session index, continues it with `claude -p --resume` in that conversation's own folder and model, so Claude answers with the full earlier context, and returns the reply. The turn also shows in the desktop app when that conversation is opened again.

```powershell
$relay = 'C:/Users/ASUS/.claude/skills/codex-claude-collaboration/scripts/send-to-claude-session.ps1'
& $relay -Title '水族馆' -List                     # check which conversation the title picks
& $relay -Title '水族馆装饰和交互优化' -Message $userWords -OutFile $replyPath
& $relay -SessionId $cliOrLocalId -MessageFile $relayFile -Note $codexContext
```

- Put the user's words in `-Message`/`-MessageFile` verbatim; anything Codex adds goes in `-Note`, which is printed apart as "Codex 附注". The script prefixes 【用户经 Codex 转达｜time】.
- Exit 2: no match, or several (they are listed; narrow the title or pass `-SessionId`). Archived conversations need `-IncludeArchived`.
- Exit 3: the desktop app holds that conversation open (a `claude.exe` with `--resume=` or `--session-id=` its id). Do not work around it: a turn written from outside would fork the conversation the next time the app continues it. Tell the user to stop or archive it in the sidebar, or to send the message in the app.
- The relayed turn runs headless: the desktop-only tools (sidebar, browser pane, messages between sessions) are not there. Permissions default to `acceptEdits`; use `plan` for a question.

**Claude asks Codex.** Use the installed dispatcher in read mode for review.

```powershell
& 'C:/Users/ASUS/.claude/skills/team-dispatch/dispatch.ps1' `
  -To codex -Access read -Dir $projectPath -TaskFile $questionFile -Name 'joint-review'
```

**Claude steers a running Codex App conversation.** Queue a message into that thread; Codex receives it when its current turn ends. The thread UUID is the tail of the session file name `C:/Users/ASUS/.codex/sessions/<date>/rollout-<time>-<UUID>.jsonl`; an exact thread name also works. Put long guidance in `D:/Research/Codex-Guidance/guidance/` and send its path plus the key points.

```powershell
codex queue --thread $threadId --message $text
```

To find the right thread, search the recent session files for a phrase that only that conversation used (a job id, a file name from its last message), and prefer the newest matching file:

```bash
cd /c/Users/ASUS/.codex/sessions
for x in $(ls -t $(find . -name 'rollout-*.jsonl' -mmin -600)); do echo "$(grep -c '<phrase>' $x) $x"; done
```

When the reviewer cannot read the source directly, pass the smallest useful excerpt and its file path and line range. Have the reviewer identify whether it checked the source directly or reviewed the provided excerpt. If the reviewer returns a recommendation based on excerpts, verify the original artifacts in the implementation session. Keep the same access scope on retries.

## Record verified decisions

The implementation owner applies the accepted advice, independently verifies the deliverable, and updates the relevant part of `PROJECT_STATE.md` from its latest contents. Record the decision, source or verification result, unfinished work, and next owner when there is one. Keep scientific or engineering policy in the applicable project rules and retain provenance in the existing logs. A handoff carries evidence and ownership. Authority to submit jobs, change physics, publish, or perform other external actions still comes from the user and the project rules.

## Coach Codex

Claude reviews Codex's work and turns what it learns into guidance. Put each lesson in the narrowest durable place:

- **This task only**: a dated file `D:/Research/Codex-Guidance/guidance/YYYY-MM-DD_<project>_<topic>.md`, written to that repository's `STANDING_RULES.md`. Run `tools/collect.py`, then commit and push it, and queue its path into the Codex thread.
- **A domain procedure** (how to resume an NEB, how to submit on Vanda): the domain skill both agents load, for example `NUS-research-meeting` or `vanda-hpc`.
- **A way of reasoning that applies across projects**: `claude-house-style/references/lessons.md`, and the rule itself in that skill's `SKILL.md` when it is new. Add an entry when the same kind of misjudgement could recur elsewhere. Give each entry a date and the case that taught it, and keep it to two or three lines.

Commit to this repository as the existing history does (`git log -1 --format='%an <%ae>'`), with the Claude co-author line, and push.

### How Claude wants Codex to reason

The cross-project standard lives in the shared skill [`claude-house-style`](../claude-house-style/SKILL.md): read
first, decide with priced recommendations, fix causes and their siblings, one visual system, reports with the outcome
first. Its dated cases are in [`references/lessons.md`](../claude-house-style/references/lessons.md), which also holds
the six entries first recorded here. Point Codex at that skill in every task file and queued message.
