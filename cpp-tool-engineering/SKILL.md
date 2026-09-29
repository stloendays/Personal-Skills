---
name: cpp-tool-engineering
description: Build, extend, productize, refactor, migrate, debug, integrate, and release C++ tools/applications with disciplined architecture and safe collaboration. Use for C++/CMake/Qt desktop or CLI tool development, production desktop features such as application icons, system tray/background operation, single-instance behavior, startup/settings/logging/installers, GitHub stacked-PR and multi-agent parallel development, stable interfaces/backward compatibility, monitoring UIs, local/main/child-agent integration, CI/CTest, semantic versioning, self-update/auto-update systems, packaging, release automation, or compatibility audits across concurrent feature branches.
---

# C++ Tool Engineering

Use this skill as the engineering control plane for substantial C++ tool development. Optimize for a tool that can keep evolving without concurrent agents overwriting each other or breaking users.

## Operating principles

- Treat public contracts as more stable than implementations.
- Discover the live repository topology before choosing a development base.
- Isolate work by branch/PR; use stacked PRs when a feature depends on an unmerged feature.
- Never replace a shared file from stale conversation context. Re-read its current HEAD immediately before patching.
- Prefer additive, backward-compatible interface evolution.
- Keep core logic independent from UI, transport, updater, and project-specific adapters.
- Make CI enforce compatibility rather than relying on memory or prose rules.
- Release only code already integrated into the canonical release branch, normally `main`.

## Workflow

### 1. Classify the request

Determine which workstreams are involved:

- core/library/API;
- CLI;
- Qt/desktop/web UI;
- desktop productization/lifecycle (icon, tray, background mode, single instance, startup, settings, logs, installer);
- monitoring/adapters;
- local or remote agent integration;
- auto-update/release/package;
- CI/testing;
- migration/refactor;
- multi-agent/parallel branch integration.

Load only the references needed for those workstreams.

### 2. Discover the live integration topology

Before editing an existing repository:

1. Read root governance files such as `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, and project architecture docs.
2. Inspect current `main`/release-branch HEAD.
3. Inspect open PRs, their base/head branches, and recent CI when GitHub is available.
4. Identify the newest branch that actually contains the capabilities this work depends on.
5. Identify active PRs touching the same shared files.
6. Record the chosen base branch and base SHA.

For a local clone, run `scripts/repo_preflight.py`. For cloud GitHub work, use the connected GitHub tools to inspect live PR topology rather than guessing from local history.

Read `references/collaboration.md` whenever more than one branch/agent may be active.

### 3. Map contracts before implementation

List the contracts touched by the requested change. Typical Tier-0 contracts are:

- CLI flags and machine-readable output;
- serialized JSON/schema/event formats;
- stable project/task IDs;
- C++ public headers or plugin interfaces;
- normalized core-to-UI data models;
- updater manifest, asset names, install markers, and version source;
- agent command/event semantics;
- persisted configuration/state.

For every contract change, choose one:

- no semantic change;
- additive optional extension;
- deprecated compatibility path;
- explicit versioned breaking change with migration.

Do not silently rename or reinterpret an existing field/flag/event.

### 4. Choose architecture boundaries

For new tools and major features, default to these layers:

```text
UI / CLI
   |
Normalized application model
   |
Core domain/service layer
   |---------------------|
Adapters / platform      Agent gateway
   |                     |
OS / scheduler / files   Local/remote agents

Release/updater is a separate lifecycle subsystem.
```

Keep platform-specific code behind narrow interfaces. Keep UI presentation code out of the core. Keep raw parser/project-specific logic inside adapters.

Read `references/cpp-architecture.md` for new components, CMake layout, threading, ownership, serialization, and API rules.

### 5. Implement component-local changes first

Prefer creating or changing private component files before shared integration files.

Examples:

- add `updater.cpp`/`updater.hpp` before modifying `main.cpp`;
- add a Qt view/model class before modifying the top-level window;
- add an adapter before changing the normalized snapshot schema;
- add tests/fixtures with the implementation.

Shared integration files include, commonly:

- root README;
- top-level CMake files;
- application `main.cpp`;
- primary GUI window/controller;
- workflow files;
- public schemas/protocol docs;
- release/version files.

Patch shared files last and minimally.

### 6. Apply stale-write protection

Immediately before modifying a shared file:

1. re-fetch/re-read that file from the current branch HEAD;
2. compare against the version used when the change was planned;
3. preserve unrelated flags, targets, tests, adapters, and UI behavior;
4. reconcile all concurrent deltas explicitly.

Never solve a merge problem by restoring an older full-file snapshot.

Use `scripts/shared_file_guard.py` on local clones to identify contract/shared-file overlap with a base ref.

### 7. Design auto-update safely when requested

Read `references/updates-releases.md`.

Required defaults:

- one authoritative `VERSION` or equivalent source;
- semantic version comparison;
- stable-release channel separated from development branches;
- updater checks releases, not arbitrary branch HEADs;
- package manifest plus cryptographic checksum/hash verification;
- staging before apply;
- backup/rollback strategy;
- application update only after the running process exits when replacing live binaries;
- local config/runtime/project data excluded from managed payloads;
- development checkouts containing `.git` are never overwritten by self-update;
- release workflow rejects tags that do not match the version or are not integrated into the release branch.

### 8. Productize the desktop application lifecycle when a GUI app is meant to ship

Read `references/desktop-productization.md` whenever the deliverable is a complete user-facing desktop application rather than only a library/CLI/prototype.

Treat these as normal product requirements to evaluate explicitly:

- canonical application identity and multi-resolution icon resources;
- one interactive instance with second-launch activation unless multi-instance is intentional;
- defined minimize / close / hide-to-tray / explicit Quit semantics;
- system tray access when monitoring continues in background;
- user-controlled launch-at-login when useful;
- clean shutdown and crash/startup reconciliation;
- OS-appropriate settings, state, cache and log locations;
- actionable desktop notifications;
- installer/uninstaller and stable release-managed layout;
- high-DPI, multi-monitor, keyboard and Unicode-path checks;
- packaged-build smoke tests independent of the developer build tree.

Do not call a desktop tool complete merely because its main Qt window works. Use `assets/DESKTOP_SHIPPING_CHECKLIST.md.template` as a project/release checklist.

### 9. Build user-facing monitoring UI around the normalized model

Read `references/ui-monitoring.md` for monitoring/control-console products.

Default hierarchy:

`Overview -> Project -> Task -> Issue -> Agent run -> Raw evidence`

Keep status, progress, active problems, recovery actions, and required decisions visible. Put explanatory/help copy in tooltips/info panels. Do not make raw logs the primary UX.

### 10. Integrate agents through explicit commands/events

Read `references/agent-integration.md` when the tool launches or receives work from agents.

Keep these roles distinct:

- main agent: owns user/project goals and high-level decisions;
- monitor/orchestrator: observes, routes, verifies, and reports;
- child agent: handles one bounded task/issue under explicit constraints.

Use authority levels:

- L1 deterministic/pre-authorized;
- L2 policy-bounded child-agent reasoning/action;
- L3 main-agent/user decision.

Completion and escalation must produce durable structured notifications/events; a UI color change is not a reliable return channel.

### 11. Test by contract, component, integration, and release path

Read `references/testing-ci.md`.

At minimum, cover:

- unit tests for core logic;
- fixtures for legacy and current serialized formats;
- CTest/build validation;
- CLI compatibility for existing flags/output;
- platform smoke tests for platform-specific code;
- UI behavior checks for visible state/attention/error semantics;
- updater package/version/manifest smoke tests;
- old producer -> new consumer compatibility;
- end-to-end agent issue/recovery/completion flow when agents are involved.

### 12. Reconcile against the latest base before PR/merge

Before opening or updating a PR:

1. re-check the parent branch HEAD and open dependent PRs;
2. compare file overlap;
3. update/rebase/stack appropriately;
4. rerun tests affected by the reconciliation;
5. inspect the final diff for accidental rollback;
6. record base branch, base SHA, dependencies, contract impact, shared files, and validation in the PR.

Never merge dependent stacked PRs out of dependency order.

### 13. Release only after integration

A feature PR may prepare release/update machinery but must not publish a stable release from its feature branch.

Normal sequence:

`feature PRs -> integration -> main/release branch -> version/tag -> CI build/test/package -> stable release`

## Output expectations

For substantial repository work, report these facts concisely:

- chosen integration base branch and SHA;
- active dependent/conflicting PRs considered;
- contracts changed or preserved;
- shared integration files touched;
- tests/CI performed and their result;
- release/update implications;
- remaining dependency or migration risk.

Do not claim compatibility merely because code compiled.

## Bundled resources

- `references/cpp-architecture.md` — C++ layering, ownership, CMake, public API, threading and persistence.
- `references/collaboration.md` — multi-agent GitHub workflow, stacked PRs, branch ownership, conflict prevention.
- `references/updates-releases.md` — safe self-update, versioning, packaging, rollback and release rules.
- `references/desktop-productization.md` — icons, tray/background mode, single instance, startup, settings/logs, installer/uninstaller, crash recovery and Windows desktop polish.
- `references/ui-monitoring.md` — user-friendly monitoring/control-console information architecture.
- `references/agent-integration.md` — main/monitor/child-agent commands, events, authority and completion handoff.
- `references/testing-ci.md` — compatibility-first CMake/CTest/CI and integration test matrix.
- `scripts/repo_preflight.py` — inspect a local Git/C++ repository before choosing a base or editing.
- `scripts/shared_file_guard.py` — flag contract/shared-file overlap relative to a Git base.
- `assets/AGENTS.md.template` — repository governance starter.
- `assets/PULL_REQUEST_TEMPLATE.md.template` — integration/compatibility PR checklist.
- `assets/DESKTOP_SHIPPING_CHECKLIST.md.template` — release checklist for a complete Windows/Qt desktop application.
