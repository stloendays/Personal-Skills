# Agent integration reference

## Contents
1. Roles
2. Commands, events, state
3. Authority levels
4. Issue lifecycle
5. Completion handoff
6. Delivery semantics
7. Legacy bridge

## 1. Roles

Keep roles explicit:

- Main agent — owns user/project goals and high-level decisions.
- Monitor/orchestrator — observes, normalizes, routes bounded work, verifies recovery, reports.
- Child agent — handles one explicit issue/task under constraints.
- Deterministic automation — performs pre-authorized mechanical operations.

The monitor must not silently become the main project agent.

## 2. Commands, events, state

Use this semantic split:

- Command = a requested action.
- Event = an immutable fact that occurred.
- State/snapshot = the current projection derived from facts and live probes.

Example:

```text
command: agent.troubleshoot.request
 event: agent.started
 event: agent.action_finished
 event: task.restarted
 event: issue.recovery_verified
 event: issue.resolved
```

Give commands unique `command_id` values and events unique `event_id` values. Correlate an issue/recovery chain with `correlation_id` and stable `issue_id`/`task_id`.

## 3. Authority levels

L1 — deterministic/pre-authorized:

- read-only probe;
- same-parameter restart explicitly permitted by policy;
- known safe retry;
- result aggregation.

L2 — policy-bounded child agent:

- investigate evidence;
- choose among playbook actions permitted by policy;
- apply bounded recovery;
- report uncertainty.

L3 — main-agent/user decision:

- change scientific/business method;
- change critical parameters without authorization;
- expand project scope;
- irreversible deletion/overwrite;
- materially different options;
- new resource/cost authorization.

Never let an L2 child agent self-authorize L3 scope.

## 4. Issue lifecycle

Use a durable issue identity across checks:

```text
detected -> classified -> assigned -> investigating
-> action_selected -> action_applied -> recovery_started
-> recovery_verified -> resolved
```

Any stage can escalate.

The monitor should verify downstream evidence after the agent action. `action_finished != resolved`.

## 5. Completion handoff

When the project completes:

- validate completion criteria;
- count planned/completed/failed/recovered tasks;
- ensure unresolved issues are accounted for;
- collect final artifacts;
- emit `project.completed`;
- enqueue a durable notification to the main agent;
- only then present the final completed state.

Likewise, L3 escalation should create a durable notification, not only a UI badge.

## 6. Delivery semantics

Prefer at-least-once delivery with idempotent consumers:

- deduplicate events by `event_id`;
- deduplicate commands by `command_id`;
- persist pending notifications in an outbox;
- replay after restart/network failure;
- acknowledge successful delivery explicitly when practical.

Do not store credentials/tokens in events. Reference evidence rather than copying sensitive logs wholesale.

## 7. Legacy bridge

Do not require all existing monitors to migrate at once.

Adapters can synthesize normalized state/events from legacy status JSON, Markdown, scheduler probes, or agent transcripts. New producers can emit the structured protocol directly. Deprecate legacy adapters only after fixtures and real consumers have migrated.
