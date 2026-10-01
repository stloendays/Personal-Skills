# Callable interface and integration contracts

## Contents
1. Interface-first rule
2. Service boundary
3. CLI, IPC, API, plugin, and agent surfaces
4. Contract shape
5. Read/write authority
6. Async tasks and events
7. Versioning and compatibility
8. Test requirements

## 1. Interface-first rule

Design reusable product capabilities as callable application services before binding them to a specific UI action. The same semantic operation should be reusable from Qt UI, CLI, local IPC, agents, plugins, tests, and remote/API adapters when those surfaces are in scope.

Preferred direction:

```text
Qt UI / CLI / Agent / Plugin / External API
                 |
          stable application API
                 |
      application services/use-cases
                 |
          domain/core + adapters
```

Do not make a button click handler the canonical implementation of a business operation. UI handlers should validate presentation-layer input, invoke the service, and render normalized results/events.

## 2. Service boundary

Expose product capabilities through narrow service interfaces with stable operation names, typed inputs, typed outputs, and explicit errors.

Prefer operations such as:

```text
TaskService.start(task_id, options)
TaskService.stop(task_id, mode)
TaskService.retry(run_id, policy)
ProjectService.open(project_id)
DiagnosticsService.export(scope)
UpdateService.check(channel)
```

Avoid exposing internal object graphs, raw Qt widgets/models, Win32 handles, database connections, or mutable global state as the public callable surface.

Keep service semantics independent from transport. A CLI command, local socket message, or HTTP endpoint should adapt to the same service operation rather than reimplementing it.

## 3. CLI, IPC, API, plugin, and agent surfaces

When applicable, provide at least one automation-friendly non-GUI surface for meaningful operations.

Use this preference order:

- in-process C++ application-service interface for internal reuse;
- CLI for scripting, smoke testing, and operator automation;
- local IPC for GUI/core separation and local agents;
- plugin SDK/interface for trusted in-process or sandboxed extensions;
- HTTP/gRPC/WebSocket only when remote or cross-language access is a real requirement.

Do not add network APIs merely because they are fashionable. Expose the smallest surface that satisfies the integration need.

For monitoring/agent products, treat the callable surface as a first-class product requirement, not an afterthought.

## 4. Contract shape

Every externally meaningful operation should define:

- stable operation/action ID;
- request schema;
- response/result schema;
- structured error code/category;
- correlation/request ID for asynchronous or distributed flows;
- authorization/authority level when mutation is possible;
- idempotency behavior for retryable actions;
- cancellation semantics for long-running work;
- observability/event output.

Prefer machine-readable schemas and enums over parsing human log text.

Example normalized command envelope:

```json
{
  "api_version": 1,
  "request_id": "req-...",
  "action": "task.retry",
  "target_id": "run-42",
  "options": {
    "resume_from_checkpoint": true
  }
}
```

Human-readable messages may accompany the structured result but must not be the only contract.

## 5. Read/write authority

Separate observation from mutation.

Typical surfaces:

```text
read-only
- list projects/tasks
- inspect status
- read event timeline
- read resource metrics
- export diagnostics

mutating
- start/stop/retry
- change configuration
- install update
- invoke recovery
- approve agent action
```

Make mutating operations explicit. Agents/plugins should not gain write authority simply because they can read the same model.

## 6. Async tasks and events

Long-running calls should return an operation/run ID instead of blocking indefinitely.

Recommended flow:

```text
caller -> start action
       <- accepted + operation_id

core   -> progress/status events
core   -> completed/failed/cancelled event
```

Use stable event names and normalized payloads. Support polling only as a compatibility fallback when event streaming or subscription is unavailable.

For local GUI/core separation, an event stream over named pipe/local socket is often sufficient. For remote integrations, consider WebSocket/server-sent events/gRPC streaming only when justified.

## 7. Versioning and compatibility

Treat callable interfaces as contracts.

- version externally consumed schemas/protocols;
- prefer additive optional fields;
- ignore unknown optional fields when safe;
- preserve stable command/action IDs;
- deprecate before removal;
- document migration for breaking changes;
- keep GUI/CLI/API semantics aligned for the same operation;
- expose application and protocol versions in diagnostics.

Do not silently change the meaning of an existing command or field.

## 8. Test requirements

For every exposed operation that matters to automation, verify:

- direct service call;
- CLI or IPC/API adapter behavior when present;
- success result schema;
- representative structured errors;
- cancellation/retry semantics;
- idempotency or duplicate-call handling where relevant;
- compatibility fixture for at least one previous supported contract version when compatibility matters.

A feature is not considered integration-ready merely because the GUI can invoke it.
