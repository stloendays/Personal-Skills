---
name: cpp-tool-engineering
description: Engineer and evolve production C++ tools and desktop applications with safe architecture, compatibility, and concurrent development. Use for C++/CMake/Qt CLI or GUI work; refactors and migrations; multi-agent or stacked-PR development; shared-file conflict prevention; monitoring/control UIs; local/main/child-agent integration; Windows desktop lifecycle features such as icons, tray/background mode, single-instance behavior, startup, settings and installers; CTest/CI; semantic versioning; self-update/auto-update; packaging; release automation; or compatibility audits across active branches.
---

# C++ Tool Engineering

Treat this skill as the engineering control plane for a C++ product that must keep evolving while users, branches, and agents remain active.

## Non-negotiable rules

- Discover the live repository state before editing.
- Treat CLI flags, serialized schemas, stable IDs, public headers, agent events, updater manifests, persisted settings, and install layout as contracts.
- Prefer additive compatibility over silent replacement.
- Keep core logic independent from UI, platform details, project-specific parsers, and updater mechanics.
- Isolate concurrent work by branch/worktree/PR. Use stacked branches for true dependencies.
- Re-read shared files from the current integration head immediately before changing them.
- Never repair a merge by restoring an older full-file snapshot over newer unrelated work.
- Test compatibility and integration, not only compilation.
- Publish stable releases only from code already integrated into the canonical release branch.

## Workflow

### 1. Classify the work

Identify the active workstreams before touching code:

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

Before implementation, list every contract the change may affect. Classify each as:

- unchanged semantics;
- additive optional extension;
- deprecated compatibility path;
- explicit versioned breaking change with migration.

Do not silently rename, reinterpret, or delete existing fields, flags, events, files, install markers, or persisted values.

For parallel work, create an integration plan using `assets/INTEGRATION_PLAN.md.template`. Give each workstream one owner/branch and declare dependencies and shared files before editing.

### 4. Choose architecture boundaries

Default to this dependency direction unless the existing repository has a stronger established pattern:

```text
CLI / Qt UI
    |
application services + normalized model
    |
core domain/services
   /              \
adapters/platform  agent gateway

updater/release lifecycle remains a separate subsystem
```

Keep UI presentation out of core logic. Keep raw project/log parsing in adapters. Keep platform APIs behind narrow interfaces. Keep long-running work off the Qt UI thread.

Read `references/cpp-architecture.md` for CMake layout, ownership, threading, public APIs, serialization and platform boundaries.

### 5. Implement local components before shared integration

Prefer component-local additions first:

- implementation/header pair before entrypoint wiring;
- adapter before normalized-schema changes;
- Qt model/view before top-level-window changes;
- tests/fixtures beside the new behavior;
- updater helper before modifying startup/quit flow.

Treat these as high-conflict shared surfaces by default:

- root/top-level CMake;
- application entrypoints;
- primary window/controller;
- schemas/protocol docs;
- CI workflows;
- version/release files;
- root README/governance.

Patch shared surfaces last and minimally.

### 6. Protect shared files against stale writes

Immediately before changing a shared file:

1. re-read the file from the current target branch HEAD;
2. compare it with the version used during planning;
3. preserve unrelated targets, flags, tests, UI actions and workflows;
4. reconcile concurrent deltas explicitly;
5. inspect the resulting diff for rollback of unrelated work.

Run `scripts/shared_file_guard.py --base <base> --head <head>` on local clones to identify contract/shared-file overlap.

### 7. Apply product-specific rules conditionally

**Desktop/Qt shipping:** read `references/desktop-productization.md` and apply the applicable lifecycle requirements: application identity/icon, single instance, tray/background behavior, explicit Quit, startup, settings/log paths, crash recovery, notifications, installer/uninstaller, high-DPI/multi-monitor checks, and packaged-build smoke tests. Use `assets/DESKTOP_SHIPPING_CHECKLIST.md.template`.

**Monitoring/control UI:** read `references/ui-monitoring.md`. Use the default drill-down `Overview -> Project -> Task -> Issue -> Agent run -> Raw evidence`. Keep progress, active issue, current recovery action, and required decisions visible without forcing users into logs.

**Agent integration:** read `references/agent-integration.md`. Separate main agent, monitor/orchestrator, child agent, and deterministic automation. Use explicit commands/events and durable completion/escalation notifications. Do not equate `agent action finished` with `issue resolved`; verify recovery independently.

**Auto-update/release:** read `references/updates-releases.md`. Use one authoritative version source, release channels, staged verification, cryptographic hashes, rollback, live-binary replacement only after process exit, and development-checkout protection. Never self-overwrite a directory containing `.git`.

### 8. Validate by layer

Read `references/testing-ci.md` and cover the applicable layers:

1. unit tests for pure/core logic;
2. contract tests for CLI/schema/events/serialization;
3. integration tests for platform, agent, updater and UI behavior;
4. packaged release smoke tests.

Keep representative legacy fixtures when backward compatibility matters.

For a release candidate, run `scripts/release_preflight.py` against the canonical branch and intended tag/version before publishing.

### 9. Reconcile before PR/merge

Before opening or updating a PR:

1. refresh the parent branch/PR topology;
2. compare current parent SHA with the original planning base;
3. reconcile file overlap and contract changes;
4. rerun affected tests;
5. inspect the final diff for accidental rollback;
6. record base SHA, dependencies, contract impact, shared files and validation in the PR.

Use `assets/PULL_REQUEST_TEMPLATE.md.template`.

Never merge stacked PRs out of dependency order.

### 10. Release only after integration

Use this sequence for stable releases:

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
- `references/collaboration.md` — branch ownership, worktrees, stacked PRs, shared-file protocol and integration order.
- `references/desktop-productization.md` — icon, tray/background mode, single instance, startup, settings/logs, installer, crash recovery and Windows polish.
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
- `assets/DESKTOP_SHIPPING_CHECKLIST.md.template` — desktop release checklist.
