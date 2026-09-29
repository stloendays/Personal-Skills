# Desktop productization and application lifecycle

## Contents
1. Definition of a complete desktop product
2. Branding and icon pipeline
3. Process model and background operation
4. System tray behavior
5. Single-instance and activation
6. Startup, session, shutdown and recovery
7. Settings, logs, paths and local data
8. Notifications and user attention
9. Installer, uninstall and shell integration
10. Windows behavior and polish
11. Security, privacy and permissions
12. Minimum shipping checklist

## 1. Definition of a complete desktop product

Do not treat a working Qt window as a finished application. A user-facing desktop tool should define the full lifecycle around the window:

- recognizable application identity and icon;
- predictable launch, minimize, close, quit and restart behavior;
- optional background operation when the product needs continuous monitoring;
- system tray access when background operation is enabled;
- single-instance activation unless multiple instances are an explicit feature;
- persistent settings and user-controlled startup behavior;
- durable logs and crash/startup recovery;
- installer/uninstaller and stable install/data paths;
- safe auto-update behavior for release-managed installs;
- notifications for important state changes without becoming noisy;
- accessibility, high-DPI and keyboard behavior;
- clean shutdown of workers, agents and child processes.

Before implementation, decide which of these are product requirements rather than copying desktop conventions blindly. For a monitoring/agent operations console, background operation, tray status, durable notifications, and clean restart/update behavior are normally first-class requirements.

## 2. Branding and icon pipeline

Treat the icon as a release artifact, not an afterthought.

Keep one canonical vector/high-resolution source in the repository and generate platform assets from it. Do not hand-maintain unrelated copies with slightly different artwork.

For Windows desktop apps, normally provide:

- executable icon (`.ico`) containing multiple resolutions;
- window/taskbar icon;
- system-tray icon variants if state-specific icons are used;
- installer/uninstaller icon where supported;
- optional Start menu/shortcut icon generated from the same identity.

Recommended Windows `.ico` sizes include 16, 24, 32, 48, 64, 128 and 256 px. Verify the 16/24/32 px render manually; a beautiful 1024 px logo can become unreadable in the tray.

CMake/Qt integration should make the icon part of the build, e.g. a Windows `.rc` resource for the executable and Qt resources for runtime assets. Avoid absolute developer-machine paths.

If the product shows state in the tray icon, keep status meaning simple and redundant with text/tooltip; do not require users to distinguish subtle icon colors to understand critical state.

## 3. Process model and background operation

Define the process lifecycle explicitly.

For a monitoring application, a sensible default is:

```text
launch
-> initialize single-instance guard
-> initialize logging/settings
-> start core services/monitors
-> show main window (unless launch-at-startup policy says otherwise)
-> closing main window may hide to tray
-> core continues in background
-> explicit Quit stops workers and exits
```

Separate these concepts:

- **hide/minimize UI** — process continues;
- **close window** — product-defined behavior, often hide-To-tray for a monitor;
- **quit application** — stop background services and terminate;
- **restart application** — controlled shutdown followed by relaunch, used by update/recovery paths.

Never make the window object's lifetime accidentally determine the monitor/core lifetime. The application/service layer should own long-lived monitoring work.

Background mode must remain observable. If the main window is hidden, users need a tray icon or another obvious way to reopen the app and see whether it is still running.

## 4. System tray behavior

For products that continue in background, the tray menu should normally provide only high-value actions:

```text
Open Monitor Hub
Current status summary
Pause/Resume monitoring (only if safe and authorized)
Check for updates
Settings
Quit
```

Avoid reproducing the entire main menu in the tray.

Tray behavior rules:

- double-click/primary activation opens or focuses the existing main window;
- use one persistent tray icon per application instance, not per project;
- tray tooltip may summarize health, e.g. `3 running · 1 needs attention`;
- important errors/attention must still be visible in the main UI and durable state;
- quitting from the tray performs the same clean shutdown path as any other explicit quit;
- closing the main window should not silently quit if the documented product behavior is background monitoring;
- on first close-to-tray, consider a one-time non-intrusive explanation so users know the app is still running.

Do not use the tray as the only location for critical status.

## 5. Single-instance and activation

Default desktop tools to one interactive instance unless multiple instances are explicitly supported.

The second launch should normally:

1. detect the existing instance;
2. send an activation/open request through a local IPC primitive;
3. focus/show the existing window;
4. optionally forward command-line intents such as `--open-project X`;
5. exit without starting duplicate monitors/background agents.

Use an OS-appropriate guard plus IPC channel, such as a named mutex plus local socket/named pipe on Windows. The guard identity should be stable per application and, if needed, per user/session.

Test stale/crashed-instance cleanup. A lock artifact must not permanently prevent future startup after an abnormal exit.

## 6. Startup, session, shutdown and recovery

### Optional launch at login

Make auto-start user-controlled and visible in Settings. Do not enable it silently.

The auto-start entry should launch the installed/release-managed executable, not a transient build path. Background-first startup may use a documented flag such as `--background` or `--start-hidden`.

### Shutdown

Clean shutdown should:

- stop accepting new work;
- flush state/logs/outbox;
- cancel or join owned background threads with a bounded timeout;
- release IPC/single-instance resources;
- close agent/helper processes only when the application owns their lifetime and policy permits it;
- preserve externally owned jobs instead of killing them by accident.

Do not block UI shutdown indefinitely waiting for a network call or child agent.

### Crash/startup recovery

Persist enough state to recover safely after an application crash or machine reboot:

- last durable project/task snapshot;
- pending notification/outbox entries;
- staged update state;
- incomplete local operations that require reconciliation;
- last clean-shutdown marker where useful.

On startup after an unclean exit, re-probe live state before repeating actions. Never assume an action failed just because the GUI crashed before it recorded success.

## 7. Settings, logs, paths and local data

Keep install files separate from mutable user data.

A Windows release normally uses stable OS-appropriate locations, e.g. conceptually:

```text
Program/application files: installed release directory
User config:             per-user config/application-data directory
Runtime state/cache:     per-user local application-data directory
Logs:                    per-user local application-data/logs
Project data:            user-selected project/workspace paths
```

Do not write mutable config/logs beside a protected installed executable unless portable mode is an explicit product feature.

Settings should be schema-versioned when durable and include safe defaults. Examples:

- launch at login;
- close-to-tray behavior;
- notification preferences;
- update channel/check cadence;
- theme/language if supported;
- last opened project/view;
- agent integration settings that do not contain secrets.

Logging rules:

- use structured categories/levels;
- rotate/bound logs;
- include version/build identity in startup diagnostics;
- redact secrets/tokens;
- keep update/crash logs separate enough to diagnose failed startup;
- provide a UI action such as `Open logs` or `Copy diagnostics` rather than forcing users to discover paths.

## 8. Notifications and user attention

Desktop notifications should mirror product semantics, not raw logs.

Good notification classes:

- user/main-agent decision required;
- recovery failed after bounded automation;
- project/task completed when the user requested completion notification;
- application update ready/applied/failed;
- control-plane failure that materially affects monitoring.

Avoid notifications for routine polling or every progress tick.

Notifications are transient; critical events still need durable in-app state/event history. Clicking a notification should deep-link to the relevant project/task/issue where possible.

When background mode is active, notification behavior becomes part of the product contract because users may not have the window open.

## 9. Installer, uninstall and shell integration

A complete Windows release should define:

- reproducible packaging from CI;
- install path and upgrade-in-place behavior;
- Start menu shortcut;
- optional desktop shortcut (prefer opt-in where practical);
- app icon/resources;
- uninstall entry;
- clean removal of managed application files;
- preservation/removal policy for user data;
- update compatibility with the installer layout.

Uninstall should not silently delete user project data, result files or external workspaces. If local application state may contain valuable history, either preserve it by default or clearly ask.

Optional shell integrations (file associations, URL protocol, context-menu entries) must be justified by a real product workflow and removed on uninstall.

Code signing is strongly recommended for distributed Windows binaries/installers when a signing identity is available. Do not invent signing credentials or weaken update verification because signing is absent.

## 10. Windows behavior and polish

For Qt/Win32 products, explicitly check:

- high-DPI scaling on 100%, 125%, 150%, 200%;
- minimum/resizable window behavior;
- multi-monitor restore, including when the previous monitor is gone;
- keyboard focus and tab order;
- accelerator/shortcut conflicts;
- light/dark theme handling if promised;
- Unicode paths and non-English text;
- long paths where relevant;
- sleep/wake and network reconnect behavior;
- locked-screen/logoff behavior if background monitoring is promised;
- Windows shutdown/restart messages and bounded cleanup;
- taskbar grouping/app user model identity if necessary for correct icon/notifications.

Persist window geometry carefully: clamp restored geometry to an available screen instead of reopening off-screen.

## 11. Security, privacy and permissions

A background app has more opportunity to surprise users, so keep permissions visible and bounded.

- no hidden auto-start without user consent;
- no secret storage in plain-text events/logs;
- no update execution from unverified downloads;
- no silent elevation to administrator;
- separate read-only monitoring from mutation/agent actions;
- preserve L1/L2/L3 authority rules while backgrounded;
- make `Quit` actually terminate owned background monitoring components;
- make externally owned jobs explicit so quitting the UI does not imply their termination.

If elevation is truly required for one operation, prefer a narrow helper/elevation boundary rather than running the whole application as administrator.

## 12. Minimum shipping checklist

Before describing a Windows/Qt tool as a complete desktop application, verify the applicable items:

```text
Identity
[ ] canonical app name/product ID
[ ] executable/window/taskbar icon
[ ] tray icon if background mode exists
[ ] version visible in About/diagnostics

Lifecycle
[ ] single-instance activation
[ ] explicit Open / Hide / Quit semantics
[ ] background/tray behavior documented and tested
[ ] clean worker/thread shutdown
[ ] crash/restart reconciliation
[ ] sleep/wake/network reconnect considered

User experience
[ ] settings persisted
[ ] optional launch-at-login setting
[ ] notifications are actionable and non-spammy
[ ] logs/diagnostics accessible from UI
[ ] high-DPI and multi-monitor behavior checked
[ ] keyboard/accessibility basics checked

Distribution
[ ] release package/installer
[ ] uninstall behavior
[ ] local user/project data excluded from managed binaries
[ ] updater compatible with install layout
[ ] staged verification + rollback
[ ] code signing used when available

Quality
[ ] packaged-build smoke test
[ ] first-run test
[ ] second-launch/single-instance test
[ ] close-to-tray and explicit-quit test
[ ] startup-at-login path test if supported
[ ] update/restart test on an installed build
```

Use `assets/DESKTOP_SHIPPING_CHECKLIST.md.template` as a repository-local release checklist when desktop productization is in scope.
