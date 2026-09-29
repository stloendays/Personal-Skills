# C++ architecture reference

## Contents
1. Default layering
2. CMake structure
3. Public API and ABI
4. Ownership and threading
5. Serialization and persistence
6. Platform adapters
7. Error/reporting rules

## 1. Default layering

Prefer a core that can run without the GUI:

```text
app_cli / app_qt
       |
 application services + normalized model
       |
      core
   /        \
adapters   agent gateway
   |
platform/files/network/scheduler
```

Keep UI and project-specific parsing outside core domain rules.

## 2. CMake structure

A scalable layout:

```text
CMakeLists.txt
cmake/
include/<tool>/
src/core/
src/platform/
src/adapters/
src/agent/
apps/cli/
apps/qt/
tests/
```

Prefer explicit targets over global compile/link settings. Put warnings, language level, include paths, and platform libraries on the targets that need them.

Keep optional UI dependencies optional, e.g. `TOOL_BUILD_QT=ON`, so core CI stays lightweight.

Use one dependency manager strategy per repository where possible. For Windows tools, vcpkg is a reasonable default when already present; do not introduce Conan/vcpkg coexistence without a migration reason.

## 3. Public API and ABI

Treat installed/public headers as contracts.

- Prefer value types and stable DTOs at boundaries.
- Hide volatile implementation details with private classes or PIMPL only where ABI stability materially matters.
- Do not expose platform handles broadly through core APIs.
- Make enum/string serialization explicit; do not persist compiler-dependent integer enum values unintentionally.
- Version plugin/protocol interfaces explicitly if third parties can implement them.

Source compatibility and serialized-data compatibility are often more important than ABI for an application repository; identify which one actually matters before adding complexity.

## 4. Ownership and threading

Use RAII for resources. Make ownership legible from types:

- value/member: owned for containing lifetime;
- `std::unique_ptr`: single dynamic owner;
- `std::shared_ptr`: only for truly shared lifetime, not convenience;
- references/pointers: non-owning unless documented otherwise.

For desktop UI:

- keep widgets on the UI thread;
- run probes/network/long work off-thread;
- return immutable snapshots/events to UI where practical;
- avoid background threads mutating widget-owned models directly;
- make cancellation/shutdown explicit.

## 5. Serialization and persistence

Persist semantic data, not internal object layout.

For JSON/state:

- include `schema_version` for durable formats;
- make new fields optional by default;
- preserve stable IDs independently from display names;
- distinguish missing from empty when semantics differ;
- validate at boundaries;
- keep migration/compatibility readers until the supported window ends.

Atomic state writes should generally use write-temp -> flush/close -> rename/replace.

## 6. Platform adapters

Keep Task Scheduler, WMI, Win32 process handles, POSIX process APIs, etc. behind platform interfaces.

Do not let platform polling rules define business health semantics. Example: scheduler `RUNNING` is evidence, not necessarily the final application state.

For external commands, prefer argument arrays over shell-concatenated strings. Capture exit code, stdout/stderr, start/end time, and correlation/task identity.

## 7. Error/reporting rules

Separate:

- infrastructure/monitor failure;
- domain/task failure;
- user decision required;
- degraded/stale telemetry.

Use structured error codes/categories internally and human summaries at the UI boundary. Preserve underlying evidence references for debugging.
