# Monitoring UI reference

## Contents
1. Product question hierarchy
2. Information architecture
3. Issue/agent timeline
4. Attention
5. Progressive disclosure
6. UI/core boundary

## 1. Product question hierarchy

A monitoring UI should let a user answer, without reading a terminal:

1. What projects are running?
2. How far has each progressed?
3. Which task has a problem?
4. Is automation/agent recovery already handling it?
5. What action was taken?
6. Was recovery actually verified?
7. Does the user/main agent need to decide anything?
8. Where are final artifacts?

If raw logs are required to answer these, the product model is under-structured.

## 2. Information architecture

Default hierarchy:

```text
Overview
-> Project
   -> Task
      -> Issue
         -> Agent run
            -> Raw evidence
```

Useful global pages:

- Overview;
- Projects;
- Attention;
- Agent Activity;
- Completed;
- Settings.

Overview is an operations control tower, not a configuration screen.

## 3. Issue/agent timeline

Represent a problem as a lifecycle, not a red log line:

```text
detected
-> classified
-> assigned
-> investigating
-> action selected
-> action applied
-> task restarted
-> recovery verified
-> resolved
```

Display a concise human timeline by default. Raw commands/logs/diffs belong in expandable evidence details.

Never equate `agent action succeeded` with `issue resolved`; require independent recovery verification.

## 4. Attention

Keep user/main-agent decisions in a distinct Attention inbox.

A healthy UX contract is:

> If Attention is empty, the system currently has no unresolved decision that exceeds its delegated authority.

Warnings, stale telemetry, recoverable failures, and user decisions should not all share one undifferentiated status bucket.

## 5. Progressive disclosure

Keep always visible:

- status;
- progress;
- active problem;
- current recovery action;
- whether a decision is required.

Move explanatory copy to tooltip/info/help. Never hide real errors, blockers, failed recovery, or required decisions only in hover text.

Prefer structured fields before raw text:

```text
Issue: SCF non-convergence
Action: policy-approved restart
Outcome: recovery verified
```

then allow expansion to exact evidence.

## 6. UI/core boundary

The UI consumes a normalized model. It should not parse project-specific log formats or invent health policy.

If Qt, CLI, and another UI see the same normalized snapshot, they should agree on business status.

Use stable IDs for selection persistence and timeline correlation. Display names may change without changing identity.
