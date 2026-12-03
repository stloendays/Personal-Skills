---
name: cpp-tool-engineering
description: Build and evolve C++/CMake/Qt command-line tools and Windows desktop applications that several agents and branches work on at once — stable contracts (CLI flags, schemas, public headers, settings, updater manifests), a GUI/CLI/IPC/agent-callable service layer, stale-write protection on shared files, stacked PRs, Windows productization (tray, single instance, settings, logs, installer), monitoring/control UIs, CTest/CI, auto-update and release. Holds the plan and the hard-won Windows lessons for porting the 监控总台 (monitor hub) from Python to C++/Qt. Use for C++, CMake, Qt, 桌面程序, 桌面应用, 托盘, 自动更新, 打包发布, 安装包, 监控总台改写 C++, PORTING_TO_CPP, 多分支/多智能体并行开发, stacked PR.
---

# C++ tool engineering

> **Archived (user, 2026-12-03: "放弃了").** The planned C++ port of the 监控总台 is abandoned; the hub stays in Python
> (`D:\Research\Monitor\hub\monitor_hub.py`). Keep this skill for reference only; do not start a C++ port from it.

Written by Codex on 2026-09-29 and expanded 2026-10-01; most of the body is general C++ product engineering kept in
`references/`. This file holds what is specific to this machine and the user.

**The live target.** As of 2026-12-03 there is no C++ repository on this machine. The planned one is the C++/Qt
rewrite of the 监控总台, specified in `D:\Research\Monitor\docs\PORTING_TO_CPP.md` (stack, Python → C++ class map,
build order, behaviour that must not change). Its Windows pitfalls are in `D:\Research\Monitor\docs\LESSONS_LEARNED.md`;
read both before writing any code for it. `github.com/stloendays/Monitor` is public: never commit the real registry
(`hub\monitor_hub_projects.json`), project names, HPC account names or research data.

## Coding rules (user, 2026-10-26; applies to all code)

"入口只校验一次，拒绝重复判空和滥用 try/catch；单次逻辑不乱抽函数，低概率防御先征求同意。"

- **Validate once, at the entry point.** Check inputs where they enter (CLI arguments, file or config load, API/IPC boundary, public function). Code past that point trusts the validated values: no re-checking the same value for null, empty or range in callees.
- **No try/catch abuse.** Catch only where the code can actually handle or translate the error (top-level reporting, a real retry or fallback, a boundary that must not throw). Do not wrap blocks just to log-and-rethrow, swallow errors, or "be safe".
- **Do not extract one-off logic.** Logic used in one place stays inline. Extract a function only when it is reused, or when it names a genuinely separate concept the caller needs.
- **Ask before low-probability defense.** Guards for cases the entry validation already rules out (impossible states, rare race or IO edge cases, extra fallbacks) are proposed to the user with the concrete scenario, not added silently. Likely failure modes the task actually depends on are still handled.

No self-initiated hash/SHA checks or smoke tests (user, 2026-09-05: "禁止自行加入哈希/SHA、smoke test、防御性编程").
Run the tests the project defines. An updater's package-signature or checksum verification is product behaviour, not
an added check.

## Hard rules

1. Contracts: CLI flags and machine-readable output, serialized schemas and events, stable IDs, public headers, the
   normalized core-to-UI model, persisted settings, install layout, updater manifest and asset names. Change them
   only additively, through a deprecation path, or as an explicit versioned break with migration. Never silently
   rename, reinterpret or delete a field, flag, event or persisted value.
2. Core logic does not depend on the UI, platform APIs, project-specific parsers or the updater. Every user-facing
   capability is an application-service call first; GUI, CLI, IPC, agent and plugin adapters call that service.
3. Long-running work and all IO stay off the Qt UI thread.
4. Re-read a shared file from the current integration head immediately before changing it. Never fix a merge by
   restoring an older whole-file snapshot over newer unrelated work.
5. Stable releases come only from code already on the canonical release branch. A self-updater never overwrites a
   directory that contains `.git`.

## Windows lessons that apply to any tool here

| Symptom | Cause | Fix |
|---|---|---|
| A console window flashes on every scheduled run | Windows 11 hands `powershell.exe -WindowStyle Hidden` to Windows Terminal before hiding it (2 visible windows measured) | launch scheduled tasks as `conhost.exe --headless powershell.exe …`; child processes via `CreateProcessW` with `CREATE_NO_WINDOW` and `STARTUPINFOW.wShowWindow = SW_HIDE` |
| UI refresh took 3.7 s and risked flashing windows | a pwsh child process every refresh to list processes and tasks | in-process WMI (`Win32_Process`) and Task Scheduler COM (`ITaskService`): 0.55 s; no child processes during refresh |
| `R²` became `R虏` in logs | pwsh decoded a native program's UTF-8 output as GBK | keep pipes as UTF-8 bytes internally, convert to UTF-16 only at Win32 calls; accept a UTF-8 BOM on read |
| A venv started from outside Claude Desktop exits 103 "No Python at …" | MSIX redirects `%APPDATA%`; `pyvenv.cfg` `home` points at a virtual path | run the physical base interpreter with `__PYVENV_LAUNCHER__=<venv>\Scripts\python.exe` |
| Background process killed when a cdesktop turn ends | cdesktop kills the whole job object | start long work with `C:\Users\ASUS\.claude\tools\cdesktop-detach.ps1` (WMI `Win32_Process.Create`) |
| Screenshot of a covered window is wrong | `CopyFromScreen` captures the screen | `PrintWindow(hwnd, hdc, PW_RENDERFULLCONTENT)` |

Debug runs of any windowed build follow `quiet-debugging`: no fullscreen, no focus, window parked off-screen.

## UI style (user rules override `references/ui-visual-system.md`)

The reference's black-white-grey system is the default, with these user rules on top (GLOBAL_MEMORY formatting rules;
`PORTING_TO_CPP.md` §4):

- White background, dark text `#1a1a1a`. **No light-grey text**, including secondary and metadata text.
- Tables have visible grid lines; no grey zebra rows; never colour a whole column.
- Status colour only on the item being flagged: needs action / error red `#b00020`, in progress blue `#0d47a1`, normal
  and done green `#1b5e20`, paused and queued brown `#7a4a00`.
- Hub sizes: body 11 pt, table header 11 pt bold, title 18 pt, project status 14 pt bold. Status labels stay the
  existing Chinese `HEALTH` names.
- Every management action asks for confirmation, in Chinese, stating the consequence.

## Procedure

1. **Classify** the workstreams (core, CLI/API, Qt UI, desktop lifecycle, platform adapters, monitoring, agent
   integration, updater/release, CI, refactor, parallel branches) and load only the matching references.
2. **Fix the base.** Read `AGENTS.md` / `CLAUDE.md` / `CONTRIBUTING.md`; record branch, HEAD, dirty state, upstream,
   open PRs touching the same files, and the newest branch that has the dependencies you need. Local clone:
   `cfpy scripts/repo_preflight.py --human <repo>`. Concurrent work: read `references/collaboration.md`.
3. **Map contracts** the change touches and classify each (unchanged / additive / deprecated / versioned break). For
   parallel branches or agents fill `assets/INTEGRATION_PLAN.md.template`: one owner and branch per workstream,
   dependencies and shared files declared before editing.
4. **Layer** (unless the repo has a stronger pattern):

   ```text
   Qt UI / CLI / agent / plugin / external API
                       |
             application services
                       |
           normalized model + core
                /             \
         adapters/platform   agent gateway
   (updater/release is a separate subsystem)
   ```

   Details: `references/cpp-architecture.md`, `references/interface-contracts.md`.
5. **Local before shared.** Add the component, adapter, view or updater helper with its tests first; root CMake,
   `main.cpp`, the main window, schemas, CI workflows, version files and governance last and minimally.
6. **Guard shared files.** Re-read from target HEAD, compare with the planning version, keep unrelated targets,
   flags, tests, actions and workflows, inspect the diff for rollbacks:
   `cfpy scripts/shared_file_guard.py --repo <repo> --base <base> --head <head>` (tier 0 contract / tier 1 shared /
   tier 2 private).
7. **Product-specific references:**
   - desktop/Qt shipping: `desktop-productization.md`, `windows-product-capabilities.md`, `ui-visual-system.md`,
     `assets/DESKTOP_SHIPPING_CHECKLIST.md.template`;
   - monitoring/control UI: `ui-monitoring.md` (drill-down Overview → Project → Task → Issue → Agent run → Raw
     evidence; progress, active issue, recovery action and required decision visible without opening logs);
   - agents: `agent-integration.md`. An agent action finishing does not mean the issue is resolved; verify recovery
     independently;
   - updates/releases: `updates-releases.md` (one version source, channels, signed or checksummed packages,
     rollback, replace the binary only after the process exits).
8. **Test by layer** per `references/testing-ci.md`. For the hub port: `monitor_hub_cli --dump` must match
   `python hub/monitor_hub.py --dump` field for field except timestamps, on demo data from `tests/demo/make_demo.py`
   with `MONITOR_HUB_REGISTRY`, `MONITOR_HUB_DATA` and `MONITOR_HUB_NO_DISCOVERY=1` set; `tests/capture_pages.ps1`
   must count 0 new visible console windows.
9. **Before PR/merge:** refresh the parent topology, reconcile with the current parent SHA, rerun affected tests,
   inspect the final diff, fill `assets/PULL_REQUEST_TEMPLATE.md.template`. Merge stacked PRs in dependency order.
10. **Release:** dependency-order integration → canonical branch → version bump → tag → CI build/test/package →
    assets → stable release. Before tagging:
    `cfpy scripts/release_preflight.py --repo <repo> --canonical main --tag vX.Y.Z`.

## Done means

The report to the user, in Chinese and result first, states: integration base (`branch@sha`), branches/PRs
considered, contracts preserved/extended/versioned, shared files touched and reconciled, tests run with their
results, release/update impact. Compiling is not evidence of compatibility.

## Resource map

- `references/cpp-architecture.md` — layering, CMake, ownership, threading, public APIs, serialization, platform adapters.
- `references/interface-contracts.md` — service layer, CLI/IPC/API/plugin/agent adapters, commands/events, versioning.
- `references/collaboration.md` — branch ownership, worktrees, stacked PRs, shared-file protocol, integration order.
- `references/desktop-productization.md` — desktop lifecycle and Windows shipping basics.
- `references/windows-product-capabilities.md` — Windows capability catalogue and maturity tiers.
- `references/ui-visual-system.md` — monochrome UI system (user rules above take precedence).
- `references/ui-monitoring.md` — monitoring/control console information architecture.
- `references/agent-integration.md` — main/monitor/child-agent roles, authority levels L1–L3, completion handoff.
- `references/updates-releases.md` — versioning, channels, verified packages, rollback.
- `references/testing-ci.md` — compatibility matrix, CTest/CI, UI/agent/updater tests.
- `scripts/repo_preflight.py`, `scripts/shared_file_guard.py`, `scripts/release_preflight.py` — see steps 2, 6, 10.
- `assets/*.template` — integration plan, `AGENTS.md` starter, PR template, desktop shipping checklist.
