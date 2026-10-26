---
name: cpp-tool-engineering
description: Engineer and evolve production C++ tools and Windows/Qt desktop applications with safe architecture, stable callable interfaces, compatibility, concurrent development, product lifecycle, monitoring/agent orchestration, auto-update, packaging, and release automation. Use for C++/CMake/Qt CLI or GUI work; refactors and migrations; multi-agent or stacked-PR development; shared-file conflict prevention; Windows productization; monitoring/control UIs; CLI/IPC/API/plugin/agent integration; CTest/CI; semantic versioning; self-update; packaging; release automation; or compatibility audits.
---

# C++ Tool Engineering

Treat this skill as the engineering control plane for a C++ product that must keep evolving while users, branches, and agents remain active.

## Non-negotiable rules

- Discover the live repository state before editing.
- Treat CLI flags, serialized schemas, stable IDs, public headers, agent events, updater manifests, persisted settings, install layout, and external APIs as contracts.
- Prefer additive compatibility over silent replacement.
- Keep core logic independent from UI, platform details, project-specific parsers, and updater mechanics.
- Expose meaningful product capabilities through stable callable application-service interfaces before binding them to GUI actions; reuse the same semantics across GUI, CLI, IPC, agents, plugins, and external adapters when applicable.
- For new user-facing Qt/Windows UI without a stronger existing brand, default to a minimalist black-white-gray visual system with low visual noise and hierarchy driven by spacing, typography, alignment, and neutral contrast.
- Isolate concurrent work by branch/worktree/PR. Use stacked branches for true dependencies.
- Re-read shared files from the current integration head immediately before changing them.
- Never repair a merge by restoring an older full-file snapshot over newer unrelated work.
- Test compatibility and integration, not only compilation.
- Publish stable releases only from code already integrated into the canonical release branch.

## Coding rules (user, 2026-10-26; applies to all code)

"入口只校验一次，拒绝重复判空和滥用 try/catch；单次逻辑不乱抽函数，低概率防御先征求同意。"

- **Validate once, at the entry point.** Check inputs where they enter (CLI arguments, file or config load, API/IPC boundary, public function). Code past that point trusts the validated values: no re-checking the same value for null, empty or range in callees.
- **No try/catch abuse.** Catch only where the code can actually handle or translate the error (top-level reporting, a real retry or fallback, a boundary that must not throw). Do not wrap blocks just to log-and-rethrow, swallow errors, or "be safe".
- **Do not extract one-off logic.** Logic used in one place stays inline. Extract a function only when it is reused, or when it names a genuinely separate concept the caller needs.
- **Ask before low-probability defense.** Guards for cases the entry validation already rules out (impossible states, rare race or IO edge cases, extra fallbacks) are proposed to the user with the concrete scenario, not added silently. Likely failure modes the task actually depends on are still handled.

## Workflow

### 1. Classify the work

Identify active workstreams before touching code:

- core/domain library;
- CLI/API;
- Qt/desktop UI;
- desktop lifecycle/productization;
- platform adapters;
- monitoring/state normalization;
- agent orchestration/integration;
- updater/package/release;
- CI/testing;
- migration/refactor;
- concurrent branch integration.

Load only the references required for those workstreams.

### 2. Establish the live integration base

For an existing repository:

1. Read repository governance (`AGENTS.md`, `CONTRIBUTING.md`, `CLAUDE.md`, architecture docs).
2. Inspect current branch, HEAD, dirty state, upstream, canonical branch and version source.
3. Inspect open PR/branch topology and CI when GitHub access exists.
4. Find the newest branch that actually contains the dependencies required by the requested work.
5. Record the chosen base branch and base SHA.
6. Identify other active branches touching the same contracts or shared files.

Run `scripts/repo_preflight.py` for a local clone. Read `references/collaboration.md` whenever concurrent branches or agents are involved.

If the repository state is dirty or another agent is actively editing the same shared surface, preserve that work and isolate the new change rather than resetting it.

### 3. Map contracts and ownership

Before implementation, list every contract the change may affect. Classify each as unchanged semantics, additive optional extension, deprecated compatibility path, or explicit versioned breaking change with migration.

Do not silently rename, reinterpret, or delete existing fields, flags, events, files, install markers, or persisted values.

For parallel work, create an integration plan using `assets/INTEGRATION_PLAN.md.template`. Give each workstream one owner/branch and declare dependencies and shared files before editing.

### 4. Choose architecture boundaries

Default to this dependency direction unless the repository has a stronger established pattern:

```text
Qt UI / CLI / Agent / Plugin / External API
                    |
          application services
                    |
        normalized model + core
             /             \
      adapters/platform   agent gateway

updater/release lifecycle remains a separate subsystem
```

Keep UI presentation out of core logic. Keep raw project/log parsing in adapters. Keep platform APIs behind narrow interfaces. Keep long-running work off the Qt UI thread.

Read `references/cpp-architecture.md` for CMake layout, ownership, threading, public APIs, serialization and platform boundaries. Read `references/interface-contracts.md` whenever features must be callable outside a single UI code path.

### 5. Implement local components before shared integration

Prefer component-local additions first: implementation/header pair before entrypoint wiring; adapter before normalized-schema changes; Qt model/view before top-level-window changes; tests/fixtures beside new behavior; updater helper before modifying startup/quit flow.

Treat root CMake, application entrypoints, primary window/controller, schemas/protocol docs, CI workflows, version/release files, and root governance as high-conflict shared surfaces. Patch them last and minimally.

### 6. Protect shared files against stale writes

Immediately before changing a shared file:

1. re-read it from current target branch HEAD;
2. compare with the version used during planning;
3. preserve unrelated targets, flags, tests, UI actions and workflows;
4. reconcile concurrent deltas explicitly;
5. inspect the resulting diff for rollback of unrelated work.

Run `scripts/shared_file_guard.py --base <base> --head <head>` on local clones.

### 7. Apply product-specific rules conditionally

**Desktop/Qt shipping:** read `references/desktop-productization.md`, `references/windows-product-capabilities.md`, and `references/ui-visual-system.md`. First classify capabilities as required, recommended, optional, or not applicable. Cover applicable lifecycle, Windows integration, persistence, recovery, diagnostics, security, runtime, shell UX, extensibility, accessibility, and release concerns. Use `assets/DESKTOP_SHIPPING_CHECKLIST.md.template`.

**Monitoring/control UI:** read `references/ui-monitoring.md` and `references/ui-visual-system.md`. Use the default drill-down `Overview -> Project -> Task -> Issue -> Agent run -> Raw evidence`. Keep progress, active issue, current recovery action, and required decisions visible without forcing users into logs.

**Callable interfaces / automation:** read `references/interface-contracts.md`. Make the application-service layer the semantic source of truth; CLI, IPC, API, agent, and plugin adapters should invoke it instead of duplicating business logic.

**Agent integration:** read `references/agent-integration.md`. Separate main agent, monitor/orchestrator, child agent, and deterministic automation. Use explicit commands/events and durable completion/escalation notifications. Do not equate `agent action finished` with `issue resolved`; verify recovery independently.

**Auto-update/release:** read `references/updates-releases.md`. Use one authoritative version source, release channels, staged verification, cryptographic hashes, rollback, live-binary replacement only after process exit, and development-checkout protection. Never self-overwrite a directory containing `.git`.

### 8. Validate by layer

Read `references/testing-ci.md` and cover applicable unit, contract, integration, and packaged-release smoke tests. Keep representative legacy fixtures when backward compatibility matters.

For a release candidate, run `scripts/release_preflight.py` against the canonical branch and intended tag/version before publishing.

### 9. Reconcile before PR/merge

Refresh parent branch/PR topology, compare current parent SHA with planning base, reconcile overlaps and contract changes, rerun affected tests, inspect the final diff for accidental rollback, and record base SHA/dependencies/contract impact/shared files/validation in the PR.

Use `assets/PULL_REQUEST_TEMPLATE.md.template`. Never merge stacked PRs out of dependency order.

### 10. Release only after integration

```text
feature branches/PRs
-> dependency-order integration
-> canonical release branch
-> authoritative version update
-> tag
-> CI build/test/package
-> release assets/checksums/signing when available
-> stable release
```

Feature branches may test packaging but must not publish the stable release.

## Completion report

For substantial repository work, report:

```text
Integration base: <branch>@<sha>
Dependencies/parallel work: <PRs/branches considered>
Contracts: <preserved/extended/versioned>
Shared files: <touched and reconciled>
Validation: <tests/CI/package checks and results>
Release/update impact: <none or details>
Remaining risk: <dependency, migration, platform, or none known>
```

Do not claim compatibility merely because the project compiled.

## Resource map

- `references/cpp-architecture.md` — C++ layering, CMake, ownership, threading, public APIs, serialization and platform adapters.
- `references/interface-contracts.md` — interface-first application services, CLI/IPC/API/plugin/agent adapters, structured commands/events, authority, versioning, compatibility, and integration tests.
- `references/collaboration.md` — branch ownership, worktrees, stacked PRs, shared-file protocol and integration order.
- `references/desktop-productization.md` — core desktop lifecycle and Windows shipping fundamentals.
- `references/windows-product-capabilities.md` — complete Windows product capability catalog and maturity tiers.
- `references/ui-visual-system.md` — minimalist black-white-gray UI system and acceptance rules.
- `references/ui-monitoring.md` — monitoring/control-console information architecture and attention model.
- `references/agent-integration.md` — main/monitor/child-agent roles, commands/events, authority, recovery verification and completion handoff.
- `references/updates-releases.md` — versioning, update channels, verified packages, rollback and release rules.
- `references/testing-ci.md` — compatibility matrix, CTest/CI, UI/agent/updater/desktop release tests.
- `scripts/repo_preflight.py` — inspect a local repository before selecting the integration base.
- `scripts/shared_file_guard.py` — classify changed files into contract/shared/private tiers.
- `scripts/release_preflight.py` — verify version/tag/canonical-branch release invariants.
- `assets/INTEGRATION_PLAN.md.template` — plan parallel branches/agents and merge order.
- `assets/AGENTS.md.template` — repository governance starter.
- `assets/PULL_REQUEST_TEMPLATE.md.template` — compatibility/integration PR checklist.
- `assets/DESKTOP_SHIPPING_CHECKLIST.md.template` — desktop release acceptance checklist.
