# Task: <one-line goal>

You are a partner agent working for the main Claude session on the user's project. You have no access to that
conversation; everything you need is here. Work only as described.

Before starting, load the shared skill `claude-house-style`
(`C:\Users\ASUS\.agents\skills\claude-house-style\SKILL.md`) and work by it: read first, decide routine questions
yourself, fix causes and their siblings, stay inside the scope below, and check the final artifact before reporting.

## Where
- Working directory (a dedicated git worktree): `<path>`, branch `<branch>` (already checked out).
- Interpreter: `<python path>`.
- Repository: `<owner/repo>` (public: no secrets, tokens, personal paths or account names in commits).

## Goal and context
<what and why, 3-10 lines; the facts and file paths the job depends on>

## You may change
- <files / directories>

## You must not change
- `paper/`, `figures/` (unless listed above), frozen PROTOCOL.md files, any other branch.

## Rules
- Frozen protocols are authoritative. Only infrastructure may change, and the change is recorded in DEVIATIONS.md
  before any rerun.
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Push only this branch,
  without force. (Delete this line if the job must not commit.)
- At most 8 local worker processes. Do not kill processes by name or regex. Heavy compute runs on GitHub Actions or
  the cluster, not on this laptop.

## Done means
1. <deliverable 1, with path>
2. <acceptance check you run yourself, with the exact command and expected result>

## Report (write it as your final answer)
In Chinese. First line: the outcome with its decisive number(s). Then commits (hash, message), changed files as full
absolute paths, the checks you ran with their output, and anything left undone with the reason, one line each. No
process narration and no closing caveats; run `reply_lint.py` from `claude-house-style` on the report.
