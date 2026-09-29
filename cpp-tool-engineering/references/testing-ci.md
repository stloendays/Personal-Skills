# Testing and CI reference

## Contents
1. Test layers
2. Compatibility matrix
3. C++ build/CTest
4. UI tests
5. Agent tests
6. Updater/release tests
7. Desktop lifecycle/productization tests
8. CI organization

## 1. Test layers

Use four layers:

1. unit — pure core logic;
2. contract — schemas/CLI/events/serialization compatibility;
3. integration — adapters/platform/agent/update flows;
4. release smoke — real packaged artifact and platform startup/version checks.

Compilation alone is not compatibility evidence.

## 2. Compatibility matrix

For durable contracts, cover:

```text
old producer -> new consumer: must work during supported migration window
new producer -> old consumer: should degrade safely where practical
new producer -> new consumer: full functionality
malformed input -> explicit safe failure
unknown additive field/event -> ignored/preserved safely
```

Keep representative legacy fixtures under version control.

## 3. C++ build/CTest

Recommended CI steps:

```text
configure
build
CTest/unit tests
CLI contract tests
platform probe smoke tests
package smoke tests
```

Compile with strong warnings. Avoid making optional UI dependencies mandatory for every core CI job.

If Windows-specific code exists, run at least one Windows runner. If cross-platform support is promised, use a matrix rather than assuming portability from one compiler.

## 4. UI tests

Test semantics, not pixel trivia first:

- same snapshot -> same status/progress across UIs;
- stable task ID preserves selection;
- attention/error/blockers remain visible;
- task drill-down opens the intended path/evidence;
- explanatory copy remains secondary;
- UI does not execute copied commands unless explicitly designed and confirmed.

Add visual regression tests only after semantic surfaces stabilize.

## 5. Agent tests

End-to-end scenario should cover:

```text
register task
-> progress
-> issue detected
-> bounded child-agent command
-> evidence/action events
-> task restart
-> recovery verification
-> issue resolved
-> task completed
-> project completed
-> main-agent notification
```

Also test escalation, duplicate command delivery, agent failure, and restart/replay.

## 6. Updater/release tests

Cover:

- SemVer precedence;
- development checkout protection;
- invalid/missing manifest;
- bad checksum/hash;
- unsafe archive path traversal;
- package version mismatch;
- update staging;
- backup/rollback;
- local data exclusion;
- compiled `--version` equals release version;
- release tag must be contained in canonical branch.

## 7. Desktop lifecycle/productization tests

For a shipped desktop application, add release-build tests for the lifecycle around the main window:

- packaged executable has the intended version and icon resources;
- clean first launch outside the build tree;
- second launch activates the existing instance instead of starting duplicate monitors;
- close-to-tray/background mode remains observable and reopenable;
- explicit Quit stops owned background workers cleanly;
- persisted settings survive restart;
- launch-at-login command points to the installed path when enabled;
- crash/unclean-exit restart reconciles live state before repeating actions;
- update helper can restart into the same single-instance/lifecycle path;
- uninstall/reinstall does not delete project/workspace data;
- high-DPI and multi-monitor restore receive at least manual/automated smoke coverage.

Run these against packaged/release output where practical; developer-tree execution can hide missing resources, DLLs, install-path assumptions and startup-registration bugs.

## 8. CI organization

Keep workflows composable:

- core CI for every relevant PR;
- optional UI build workflow if dependencies are heavy;
- release workflow only on authorized tags/manual release trigger;
- concurrency cancellation for superseded PR builds where safe;
- release jobs should not be cancelled halfway through publishing.

When multiple agents modify workflows, preserve existing jobs/steps unless intentionally replacing them and document the replacement.
