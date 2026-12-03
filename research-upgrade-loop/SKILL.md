---
name: research-upgrade-loop
description: Carry a chosen research move from plan to a revised manuscript end to end, without the user's step-by-step approval — scheduled or delayed start, plan file, protocol with pre-stated criteria committed before any confirmatory run, development/confirmatory split, writer + tests + known answer + reproduction checks, server runs under a generated and replayed monitor with automatic headless finalization, independent recomputation of every headline number, manuscript revision with audits and build, GitHub and Notion sync, verified server cleanup, and a Chinese report. Holds the pitfalls met in the QoI program (cache keys in certificate paths, re-parsed parameters, side information, GBK console, CRLF staging, libpython on Vanda, flaky SSH, slow Lustre deletes). Use for 开始做, 并开始, 最终完成就行, 不需要我审批, 过N小时开始, 跑完写进论文, 升级并完成, end-to-end research execution, revision N+1.
---

# Research upgrade loop

From "this is the idea" to "revision N+1 is built, pushed, synced and the server is clean". The QoI program ran this
loop twice in 24 hours (revisions 11 and 12). Choosing the idea is `research-brainstorm`. The server specifics are
`vanda-hpc` and `monitor-script-rules`; writing is `junbo-scientific-writing`; Notion is `notion-sync`; reporting is
`junbo-reporting`.

## 0. Starting rules

- **"不需要我审批" and plan mode:** do the planning phase read-only and write the plan to a file. Do not call
  ExitPlanMode in an unattended run: it waits for an approval the user said is not needed.
- **Delayed start ("过2小时")**: a one-time scheduled task (`mcp__scheduled-tasks__create_scheduled_task` with
  `fireAt` in local time with offset). The prompt is fully self-contained:
  - repository, branch, worktree;
  - the current numbers and where they live;
  - the rules that apply;
  - deliverables and report path;
  - "no approval needed".
  Saved in the session's permission mode (Bypass for unattended work). Tell the user the app must be open at that
  time.
- Check usage limits (`get_usage`) when timing a long run; a fresh five-hour window matters.

## 1. Layout

- One new worktree and branch per round, from the latest manuscript branch: `research/<topic>-<date>`. The
  manuscript revision goes on `paper/<venue>-rev<N+1>-<date>` from the research branch.
- Never merge into `main`, never rewrite history, never work in a worktree holding the user's untracked files.
- Push every commit; at the end verify each branch with `git ls-remote` against `git rev-parse`.

## 2. Plan and protocol before any confirmatory run

1. Plan file: bottleneck table, scorecard with dropped directions, studies, execution, deliverables (template in
   `research-brainstorm/references/scorecard_template.md`).
2. One `PROTOCOL.md` per study:
   - question;
   - cohort with SHA-256 manifest;
   - arms, including the previous round's arm recomputed;
   - tolerances;
   - criteria with numeric thresholds and the statistic (median, bootstrap seed and resamples);
   - a validity criterion (N analyzable, all arms certified, reproduction of the previous round);
   - the development exposure log (every value tried, on which development items);
   - "a failing criterion is reported as failed".
3. Commit protocol + code + tests + server scripts **before** any confirmatory material runs. Later changes are
   infrastructure only, recorded in `DEVIATIONS.md` before the run they affect.
4. Development work uses only development items (engineering manifest, dev split). Download them to the scratchpad
   and verify SHA-256 against the manifest.

## 3. Code and tests

- Reuse the previous round's modules; wrap rather than fork.
- Tests:
  - round trips of every stream format;
  - decoder output equals the encoder's reconstruction;
  - certificate values below tolerance;
  - the new method beats the old on a synthetic case built to show the effect;
  - degenerate inputs (zero field, tiny cells).
- **Known answer**: a development item run locally, stored as `results/DEV_KNOWN_ANSWER.json`; the server probe must
  reproduce it within max(3 bytes, 0.5%).
- **Reproduction check**: the recomputed previous arm must equal the committed bytes (W1S 92/92 in round 2).
- **Aggregator test**: run the new aggregator on the previous round's checkpoints and reproduce every published
  estimate exactly before trusting it on new data.
- **Mock smoke test** for paths that need a server binary: substitute a fake with the same call interface (e.g. a
  nearest-atom partition for Bader) and run the full per-object function locally once.

## Coding rules (user, 2026-10-26; applies to all code)

"入口只校验一次，拒绝重复判空和滥用 try/catch；单次逻辑不乱抽函数，低概率防御先征求同意。"

- **Validate once, at the entry point.** Check inputs where they enter (CLI arguments, file or config load, API/IPC boundary, public function). Code past that point trusts the validated values: no re-checking the same value for null, empty or range in callees.
- **No try/catch abuse.** Catch only where the code can actually handle or translate the error (top-level reporting, a real retry or fallback, a boundary that must not throw). Do not wrap blocks just to log-and-rethrow, swallow errors, or "be safe".
- **Do not extract one-off logic.** Logic used in one place stays inline. Extract a function only when it is reused, or when it names a genuinely separate concept the caller needs.
- **Ask before low-probability defense.** Guards for cases the entry validation already rules out (impossible states, rare race or IO edge cases, extra fallbacks) are proposed to the user with the concrete scenario, not added silently. Likely failure modes the task actually depends on are still handled.

## 4. Server runs under a monitor

1. Follow `vanda-hpc` (allocation refresh, project code, queue) and `monitor-script-rules`.
2. Server scripts: copy the previous round's set and change names and paths. The set is common/install/prefetch,
   probe, one production script per study and object-size class, collect and status.
3. Monitor: generate it from the previous monitor with a patch script whose every replacement is asserted.
   - Add replay cases for the new branches (e.g. per-study pending counts) and run `--replay` until all pass.
   - Register in the 监控总台 after backing up the registry.
   - Create the scheduled task as `conhost.exe --headless powershell.exe …`. Use a 15-minute interval during setup
     so stage → install → prefetch → probe flows; the interval stays adjustable.
4. Probe before production:
   - tests;
   - the known answer;
   - two study items per runner, the smallest bulk and slab or the smallest objects.
5. Finalization: a self-contained `FINALIZE_TASK.md` that the monitor starts headless after collection:
   - review;
   - results;
   - revision N+1;
   - report;
   - cleanup.
   It ends with the literal `FINALIZE_DONE`.
6. While waiting inside a turn, use a background until-loop on the monitor's files (actions.log, jobs.json,
   hub_status.json). Exit on success **and** on any attention item. Foreground `sleep` is blocked.

## 5. Review before anything is reported

- Re-run the aggregators from the collected checkpoints; outputs must match byte for byte.
- Recompute every headline independently from the row tables, outside the aggregator: medians, wins, N, stratified
  point estimates, paired ratios.
- Check every certificate value and the final-check tool's errors; count failures per study.
- Compare with the strongest baseline in every line, and give the attribution that defines the claim.
- A headless finalization's report is a claim, not proof. The main session rechecks the numbers and reruns the
  audits before telling the user it is done.

## 6. Manuscript revision

- `junbo-scientific-writing` rules:
  - no limitations paragraph;
  - never open with a concession;
  - none of the banned wording (pre-registered, frozen, canonical);
  - short legends without headline numbers or commits;
  - the word budget, replacing rather than adding.
- A correctness fix replaces the numbers everywhere they are cited. The manuscript states the corrected numbers; the
  defect, the old → new values and the reason go to the decisions log and the source-of-numbers table.
- Add claim tests that read the committed `SUMMARY.json` files.
- Run the audit, claim tests, number sweep and word count with `PYTHONUTF8=1` set.
- Build, render the changed pages and look at each one.

## 7. Close

- Push all branches and verify against the remote.
- Notion: `notion-sync`. Add the dated sub-page under the project root and prepend one status callout to the root.
- Memory: one project memory with branch, monitor and outcome. Durable lessons go into a skill, not into chat.
- Server cleanup, only after the collected tarball's SHA-256 and the checkpoint counts match the server copy, and no
  file there is newer than the tarball:
  - the current round's staging: delete as part of the finalization;
  - older staging: ask the user first.
  Run long deletes in the background.
- Report in Chinese (`junbo-reporting`): numbers first, attribution, what entered the manuscript, paths, what is left
  to the user. No risk tail.

## 8. Pitfalls met (symptom → cause → fix)

For an autonomous research agent or harness, read [Research-agent pitfalls](references/research-agent-pitfalls.md) before changing the protocol, running a paid cohort, or interpreting results.

See `references/pitfalls.md` for the full table. The ones that cost the most:

- **A certificate read the wrong artifact.** A cache keyed by a reused id (Bader REFCAR, id "dec") meant later
  (writer, τ) pairs used the first decoded partition. Use a distinct id per decoded artifact, or rewrite on every
  call.
- **A re-encoded stream differed from the certified one.** A parameter was re-parsed from a 9-significant-digit
  string. Keep the float; never round-trip parameters through formatted text.
- **New method looked worse at loose tolerance.** Headers and predictor parameters dominated 300–1,000-byte
  streams. Count side information, let the encoder fall back to the old variant, and share headers between
  sub-streams of one object.
- **A claim test failed only locally.** The GBK console broke a subprocess decode. Set `PYTHONUTF8=1`.
