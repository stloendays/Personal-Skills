# Windows product capability baseline

Use this reference when designing, auditing, productizing, or releasing a user-facing Windows C++/Qt application. It is a capability catalog, not a mandate to implement everything. Before implementation classify each item as `required`, `recommended`, `optional`, or `not applicable`.

## Capability tiers

### Tier A — baseline desktop product
- canonical app identity, icon, version/build/commit metadata;
- installer/uninstaller or explicit portable distribution model;
- persistent settings in OS-appropriate locations;
- structured rotating logs and actionable errors;
- clean bounded shutdown;
- high-DPI, Unicode path, keyboard and multi-monitor correctness;
- release packaging and reinstall/update smoke tests.

### Tier B — polished Windows product
- single-instance activation;
- verified auto-update with staging, manifest/hash/signature checks, restart and rollback;
- code signing when credentials are available;
- crash detection/recovery and diagnostics export;
- opt-in launch at login;
- notifications with deep links;
- Recent Files/Projects, drag/drop, shortcuts, About;
- backup/export/import and settings migrations;
- light/dark/system theme when promised;
- justified shell integration.

### Tier C — long-running monitor/controller
- system tray/background mode;
- UI/core lifetime separation;
- explicit task state machine;
- worker isolation and owned process-tree control;
- heartbeat and stale-worker detection;
- bounded watchdog/recovery policy;
- checkpoint/resume and centralized retry policy;
- resource monitoring;
- durable event timeline and task history;
- health/diagnostics page;
- reconnect, offline/degraded mode and proxy support.

### Tier D — extensible automation/agent platform
- stable IPC protocol;
- CLI and scriptable API;
- plugin/extension system with API/version/permission boundaries;
- deep-link protocol;
- event bus and rule engine;
- lifecycle hooks;
- DAG/workflow dependencies;
- audit log;
- explicit agent authority model and independent recovery verification;
- bounded self-healing automation.

### Tier E — advanced power-user/ecosystem
- global search and Command Palette;
- dockable/savable layouts and multi-window support;
- portable mode;
- configurable UI density;
- telemetry controls;
- richer operational dashboards/statistics;
- beta/nightly channels;
- extension SDK and remote-control surfaces.

## Identity, install, update and release

Define one canonical product identity across executable resources, shortcuts, installer, tray, notifications and updater. Expose version/build date and Git commit in About/Diagnostics.

Installer/uninstaller must define install path, upgrade-in-place, Start menu, optional desktop shortcut, uninstall entry, user-data preservation and reinstall behavior. Never silently delete user projects/results/external workspaces.

Auto-update should follow:

```text
check channel -> compare version -> release notes/manifest
-> download to staging -> verify archive
-> safe extract -> verify per-file manifest
-> request apply/restart -> process exits
-> backup managed files -> replace
-> restart -> health/version verify
-> rollback on failure
```

Support manual Check for Updates, explicit channels, download progress, downgrade policy, updater self-update where needed, and development-checkout protection. Never self-overwrite a directory containing `.git`.

Sign installer/executable/updater when signing credentials exist. Do not invent credentials or weaken verification when signing is unavailable.

## Lifecycle and background operation

Default to one interactive instance unless multiple instances are intentional. A second launch should forward open/project/deep-link intent, activate the existing window, and exit without duplicating monitors/workers.

For background products, distinguish hide/minimize, close window, quit application, and restart application. Tray should provide concise status, Open, Settings, optional safe Pause/Resume, Check for Updates and Quit. Critical state must remain durable in the main UI.

Launch-at-login must be visible, opt-in, configurable, point to the installed executable, and optionally support delayed/start-hidden startup.

Safe mode should be available for repeated startup crashes or corrupt state: disable plugins, automatic task restore, optional GPU acceleration and saved layout/theme; allow diagnostics export and targeted reset.

Portable mode, when supported, keeps config/log/cache/runtime state under the portable directory and must not silently mix with installed-mode state.

## Persistence and user data

Use schema-versioned settings with safe defaults. Persist meaningful window geometry, panel widths, layout, selected stable IDs, table columns/sort, recent files/projects and filters. Clamp restored geometry to available screens.

Use autosave with debouncing and atomic writes for editable state. Support Undo/Redo or reversible delete for meaningful user edits. Provide backup/export/import/restore where state is valuable. Define configuration migration and reset paths such as Reset UI, Reset Network, Reset Update Settings and Reset All.

Bound retention for logs, cache, staged updates, crash dumps and temporary files. Automatic maintenance must never delete project/result data without explicit policy.

## Windows UX and shell integration

Support as applicable:
- file association/Open with;
- Explorer context-menu actions;
- drag/drop of files/folders;
- Recent Files/Projects with pinning;
- Jump List;
- global search;
- Command Palette with stable action IDs;
- keyboard shortcuts and tooltips;
- deep links such as `myapp://task/<id>`;
- dockable/savable layouts;
- multi-window/detach panel;
- System/Light/Dark themes.

Test 100/125/150/200% DPI, mixed-DPI monitor movement, unavailable previous monitor, keyboard focus/tab order, shortcut collisions, Unicode/non-English paths, long paths where relevant, sleep/wake and Windows shutdown/restart behavior.

## Reliability, diagnostics and network resilience

Use structured logging with TRACE/DEBUG/INFO/WARN/ERROR/FATAL as appropriate, category/correlation IDs, rotation, retention and secret redaction. Provide Open Logs and, for support-heavy products, Export Diagnostics.

Capture crash evidence/minidumps where supported. Detect unclean shutdown, restore session/task state conservatively, and re-probe live external state before replaying actions.

User-facing errors should state what failed, likely cause and next action. Normalize automation-facing errors with code, severity, retryable flag and suggested action.

Network operations require timeout, cancellation, bounded retries and appropriate backoff. Define offline/degraded behavior, reconnect after sleep/loss, proxy modes where target environments require them, and reconciliation of ambiguous timeout outcomes to avoid duplicate side effects.

Detect required optional dependencies such as Git/Python/Docker/CUDA before use and provide an environment self-check.

## Runtime, task and workflow management

Long work stays off the UI thread. Normalize task states such as Queued, Running, Paused, Waiting, Retrying, Failed, Completed and Cancelled. Use stable task/run IDs.

Define ownership of child processes. Stop an owned task by controlling the owned process tree; preserve externally owned jobs unless authority says otherwise.

Expose CPU/RAM/GPU/VRAM/disk/network metrics when operationally useful. Heartbeat is independent from progress. Define stale thresholds and watchdog policy with bounded restart loops.

Centralize retry policy, backoff, max attempts and idempotency rules. Support checkpoint/resume when long-running jobs make it valuable. Preserve per-run history: configuration, logs, duration, resources, exit code, agent actions and outcome.

For multi-stage workflows, represent dependencies explicitly as a DAG.

## Architecture, IPC and extensibility

Prefer:

```text
GUI / CLI / Agent / Plugin / External API
                 |
        application services
                 |
            core/domain
                 |
             adapters
```

Do not put the only implementation of a business operation inside a button handler.

For GUI/core separation, define a versioned IPC protocol using named pipe/local socket/shared memory/gRPC/WebSocket as appropriate. Include stable command/event IDs and correlation IDs. GUI restart must not corrupt durable core state.

Provide a CLI for meaningful automation workflows and keep semantics aligned with GUI services. Expose a bounded external API only when remote/cross-language access is a real requirement.

Plugins should declare manifest, plugin ID/version, host API version, capabilities/permissions, discovery/load/unload, isolation/crash behavior, migration/deprecation and trust/signature policy. Do not expose arbitrary internal objects as an undocumented ABI.

Normalize domain events and let rule engines react to structured events rather than scraping log strings. Rules need explicit priority, scope, authority, loop prevention and audit records.

Hooks such as `before_task_start`, `after_task_start`, `on_task_error`, `after_task_finish`, `before_shutdown` need explicit inputs, timeouts, logging and permission boundaries.

## Security, privacy and auditability

Run as a standard user by default. Use narrow elevation helpers for privileged operations.

Store tokens/passwords/API keys in Windows Credential Manager, DPAPI-backed storage or equivalent secure store; never plain-text settings/logs/diagnostics.

Verify update payloads before execution/apply.

For mutating tools, preserve an audit record with actor, action, target, timestamp, result and provenance/change ID. Keep audit semantics separate from debug logs.

If telemetry/crash reporting exists, disclose collection, make optional collection controllable when appropriate, support local view/delete/export when practical, exclude secrets by default, and distinguish local diagnostics from uploaded diagnostics.

## Monitoring and agent-oriented capabilities

Represent problem history as a structured timeline:

```text
created -> started -> warning detected -> issue classified
-> agent assigned -> action proposed/applied
-> task restarted -> recovery verified -> completed
```

Keep an Attention inbox separate from ordinary warnings/log noise. If Attention is empty, no unresolved decision should currently exceed delegated authority.

When escalating to an agent, send structured context: error code, task metadata, relevant configuration, recent stdout/stderr/log evidence, previous recovery attempts and authority limits.

Agent action completion is not equivalent to issue resolution. Use bounded self-healing:

```text
Detect -> Classify -> Check authority/policy
-> Apply bounded recovery -> Re-probe live task
-> Independently verify recovery -> Resolve or escalate
```

Preserve every materially mutating automatic action in timeline/audit state.

Useful dashboards may include task outcome counts, success rate, auto-recovery rate, manual intervention rate, average runtime, top failure categories, retry/stale-worker counts and resource summaries.

## Accessibility, localization and display quality

At minimum: usable tab order, keyboard-only essential flows, accessible names/roles, high-contrast compatibility, no color-only state, readable text/icons at common scale factors, Unicode paths/text.

Keep user-facing strings localization-ready when i18n is in scope. Support Unicode regardless of the number of shipped UI languages.

If themes are promised, apply System/Light/Dark consistently across dialogs, menus, tray-related surfaces and error states.
