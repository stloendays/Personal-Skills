---
name: team-dispatch
description: Divide work between a main Codex or Claude session and its three partner CLIs — Codex CLI, agy (Antigravity) and headless Claude Code. Defines what to hand to whom, the self-contained task-file format, the review the main session owes every result, and automatic fallback when a partner's quota runs out (try the next partner; when all are out, do it yourself and hand back once they recover). Use when splitting a project's work, offloading mechanical or long jobs, or when the user says 分工, 分配任务, 交给 codex/agy, 让他们一起干活, 收尾分工.
---

# Team dispatch: 分工

User, 2026-10-08:

> 你也可以分配任务给 codex cli 和 agy，让他们也一起干活……额度耗尽就自己来，等他们恢复再交给他们，前提是你觉得这样做能节省你的 token 使用

## The team

| partner | runs as | quota | best at |
|---|---|---|---|
| **main session** (you) | this conversation | current host | decisions, protocol freezes, anything the user must decide, manuscript claims, reviewing every result |
| **codex** | `codex exec` (OpenAI) | shares Codex account quota when called from Codex | code and scripts, mechanical repo fixes, tests, CI workflows, figure scripts, data wrangling |
| **agy** | `agy -p` (Antigravity; Gemini 3.x, also Claude 4.6 on Google quota) | separate | reading and cross-checking many files, status and handoff documents, table drafting from result files, consistency audits, long-context summaries |
| **claude** | `ask-claude.ps1` (headless Claude Code) | shares Claude account quota when called from Claude | jobs that need this machine's Claude skills or memory (figure-studio, vanda-hpc, monitor rules); it saves your context, not the account quota |

## Delegate only when it saves tokens

Hand a job out when both hold:

1. **Doing it yourself would cost much more than reviewing it.** Typically the job would need more than about 20 k tokens of your reading and editing, and you can check the result in under about 5 k: a diff stat, rerunning the key check, and looking at one figure.
2. **The task can be written down completely.** It has a fixed directory, inputs, deliverables and acceptance checks, and needs nothing from this conversation that you cannot state in the task file.

**Keep in the main session:**
- user dialogue and any decision that belongs to the user or the advisor;
- protocol freezes and author decisions recorded in DEVIATIONS;
- claims written into a manuscript;
- publishing, deleting, sending, or any account or settings change;
- tiny edits, where writing the task costs more than doing it.

**Routing.**
- Prefer **codex** for code and **agy** for documents and reading.
- Use **claude** only when the job needs Claude-side skills or memory.
- Two partners may run at once in different worktrees; never put two partners in one worktree. Limit: 2–3 jobs on this 15 GB laptop.

## How

```powershell
# one job, auto-routing with fallback (codex -> agy -> claude), result to a file
pwsh -File C:\Users\ASUS\.claude\skills\team-dispatch\dispatch.ps1 -TaskFile <task.md> -Dir <worktree> -Access write -Name <label> -OutFile <result.md>

# pick a partner explicitly, read-only
pwsh -File ...\dispatch.ps1 -To agy -TaskFile <task.md> -Dir <dir> -Access read -Name <label>

# who is available, recent runs
pwsh -File ...\dispatch.ps1 -Status
```

**Access levels.**

| access | codex | agy | claude |
|---|---|---|---|
| `read` | `-s read-only` | `--mode plan` | `plan` |
| `write` | `-s workspace-write`, with network for git and gh | `--dangerously-skip-permissions` | `acceptEdits` |
| `full` | `--dangerously-bypass-approvals-and-sandbox` | `--dangerously-skip-permissions` | `bypassPermissions` |

- Use `write` or `full` only inside a dedicated worktree or scratch folder with stated boundaries.
- Never use either for anything outward-facing.

**Git inside the Codex sandbox.**
- With `write` access, `dispatch.ps1` adds the repository's common `.git` directory (`--add-dir`), so Codex can commit inside a worktree.
- Pushing from the sandbox has no credentials (verified 2026-10-08), so write Codex tasks as "commit, do not push". The main session reviews and pushes.
- agy and claude can push.

**Long jobs.** Anything over about 10 minutes, or anything that must outlive the turn, is launched detached:
`pwsh -File C:\Users\ASUS\.claude\tools\cdesktop-detach.ps1 -Name <job> -Command "pwsh -File ...\dispatch.ps1 ..."`.
Register it in the 监控总台 if it needs watching.

**Records.**
- Every run is logged to `C:\Users\ASUS\.claude\team-dispatch\ledger.jsonl`.
- Each run's files are in `runs\<stamp>_<partner>_<name>\` (`task.md`, `output.log`, `result.md`). The local archive workflow is in `D:/Research/Codex-Guidance/STANDING_RULES.md`. If the task includes archive publication, use that repository's scoped collector and review the staged files before publishing.

## Where work runs and what task files say (user)

- **Heavy computation does not run on this laptop.** Send it to GitHub Actions, Vanda, the advisor group's allocation or a cloud session ("你提交到github action上来做吧，别在本地跑了", 2026-09-17; "还是像以前一样放老师组里跑吧", 09-08; "之后都用服务器来算", 10-23). Heavy analysis branches go to cloud sessions with draft PRs (2026-10-06/12); self-contained local jobs (code, documents, reruns that fit the laptop) go to the partner CLIs here.
- **No self-initiated hash/SHA checks, smoke tests or defensive code** ("禁止自行加入哈希/SHA、smoke test、防御性编程", 2026-09-05, repeated 09-07, 09-10, 09-18). Write task files to run the real job directly. Checks that a project's own rules or records require (render manifests, frozen-bundle hashes) still run.
- **Every coding task file carries the coding rules** ("入口只校验一次，拒绝重复判空和滥用 try/catch；单次逻辑不乱抽函数，低概率防御先征求同意", 2026-10-26): validate once at the entry point, no repeated null checks or try/catch abuse, no helper functions for one-off logic, and low-probability defensive code is proposed back, not added. Reviewing a partner's diff includes checking these.
- GPU-suitable work goes to the GPUs, and fixes go to the root cause (2026-09-06, global WORKFLOW_RULES).

## Quota exhaustion

`dispatch.ps1` classifies each run's output as quota, login or other failure:
- **Quota or login.** The partner is marked unavailable. It stays marked until the reset time printed in the message ("resets 8:10pm", "try again at 3:05 PM", "try again in 45 minutes"), otherwise for 60 min, or 12 h for a login problem. `-To auto` then moves to the next partner.
- **Every partner exhausted.** The script exits 75 with `ALL_PARTNERS_EXHAUSTED` and the earliest recovery time. **Do the job yourself.** Hand the next job back once `-Status` shows a partner available again.
- **Other failures** (an error, or a timeout of 124) exit 1 with `PARTNER_FAILED` and are not retried elsewhere. Read the log, fix the task or do it yourself.
- `-Reset` clears the marks, for example after the user says a quota was refilled.

## The task file

Write it as for a subagent with no memory of this conversation. Template: `task_template.md` in this folder. It must state:
- **Where to work:** the worktree and branch, and the interpreter (for example `D:\Research\CatalystForge\.venv\Scripts\python.exe`).
- **What it may change:** which files or directories it may touch, and which it may not. In this user's repositories that always includes `paper/` and `figures/` unless the job is about them.
- **The project's rules that apply:**
  - frozen protocols are authoritative;
  - only infrastructure changes are allowed, and they are recorded in DEVIATIONS first;
  - no force-push;
  - commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`;
  - no secrets in a public repo;
  - at most 8 local worker processes;
  - no regex process kills.
- **Done means:** the deliverables and the acceptance checks the partner must run itself.
- **Report format:** numbers first, then commits, paths, and anything left undone.

## Review: you own every result

Before reporting anything a partner produced:
1. Read the `result.md` and `git diff --stat` (or `git log`) of what it changed.
2. Rerun the key check yourself: a test, a recomputed number, the audit, or looking at the PNG of a figure.
3. Report it to the user as verified work, and say which partner did it only if that matters.
4. Use the self-review list in `claude-house-style` §6 as the review checklist. A new kind of misjudgement goes into
   that skill's `references/lessons.md` (see `codex-claude-collaboration` → Coach Codex).

If the partner changed something outside its boundary, revert that part and note it in the ledger line's follow-up.

**What partner self-checks missed** (first runs, 2026-10-08). Look for these yourself:
- **Figures.** `layout.audit` passed while legend text and labels sat on data marks, and while one panel's tick labels were hidden under the neighbouring panel. Look at the PNG, and crop the dense rows.
- **Proof builds.** A check for "no literal `\tau`" passed while `\Phi` and `\sigma` had printed as the words "Phi" and "sigma". Scan the PDF text for spelled-out Greek names, not only for backslashes.
- **Status documents.** A partner wrote that decisions were "recorded in DECISIONS.md" when that file had not been updated. Decision records are the main session's job; check every claim about where a record lives.
- **Codex commits in a worktree (2026-10-12).** The commit itself was correct, but the worktree index was left out of step with HEAD: every new file showed as a staged deletion plus an untracked copy. Run `git reset -q` (mixed; keeps files), then confirm with `git status --short` and `git diff --stat` before pushing.
- **agy quota (2026-10-12).** agy reports "Individual quota reached … Resets in 72h28m11s"; `dispatch.ps1` now parses that form. The quota is per account and can run out mid-task (the job had already downloaded one paper). Route reading jobs to codex while agy is out.
- **Codex model not supported (2026-10-21).** Codex CLI 0.151 refused the configured model (gpt-6.1-sol). Upgrade the client (`npm i -g @openai/codex@latest`, then 0.163) instead of falling back to an older model.
- **Codex could not commit (2026-10-21, `wt-keestra20`).** Even with the common `.git` added, the sandbox could not write the worktree's git metadata. Let Codex compute and write files, then commit from the main session after review.
- **Scheduled partner runs (2026-10-26).** A desktop scheduled task started without this session's permission mode and waited 8 h on its first tool call. See `delegate-to-claude-code` → "Running a job later, or unattended".
- **Codex binary broken after an npm upgrade (2026-12-12).** An interrupted `npm i -g @openai/codex` left
  `codex.cmd` renamed and `codex.exe` missing, and `.codex\.sandbox-bin\codex.exe` lacked `codex-code-mode-host.exe`.
  `C:\Users\ASUS\.codex\plugins\.plugin-appserver\codex.exe exec --skip-git-repo-check -C <dir> -o <result.md>
  -s workspace-write - < task.md` still ran. Files that Codex's sandbox creates in a fresh folder can be unreadable by
  the user account (`Access is denied`, ACL for `CodexSandboxUsers` only). Rename that build-output folder aside and
  rebuild it from the main session.
- **Cross-agent hedging (2026-10-12).** A cloud audit agent turned scope facts into self-deprecating caveats in the manuscript and wrote tests that require the caveat sentences. Review such edits against the user's manuscript rule: keep factual corrections, turn each claimed weakness into data (often already in the committed results), and make tests check definitions and recomputed numbers instead of phrasing.
