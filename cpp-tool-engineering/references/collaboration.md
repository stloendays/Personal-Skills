# Multi-agent collaboration and Git integration

## Contents
1. Live topology discovery
2. Branch ownership
3. Stacked PRs
4. Shared-file protocol
5. Contract tiers
6. Integration order
7. PR record

## 1. Live topology discovery

Do not infer the active baseline from branch names alone.

Before work, inspect:

- canonical branch HEAD;
- open PR base/head relationships;
- CI status;
- dependency chain;
- files changed by nearby PRs.

Record the chosen base SHA. If the chain advances, compare before integration.

## 2. Branch ownership

One coherent concern per branch. One agent should own writes to its branch unless explicit handoff occurs.

Do not push fixes into another active agent's branch merely because the change is related. Create a dependent/stacked branch or coordinate an explicit handoff.

Never force-push another agent's branch without explicit authorization.

## 3. Stacked PRs

Use stacked PRs when capability B requires unmerged capability A:

```text
main
└── feature-a
    └── feature-b
```

PR B targets `feature-a`, not `main`.

Merge in dependency order. After A lands, retarget/rebase B and rerun relevant CI.

Avoid independently squashing every layer directly to main; that can duplicate history or hide dependency assumptions.

## 4. Shared-file protocol

High-conflict files usually include:

- root README;
- root/top-level CMake;
- app `main.cpp`;
- main UI window/controller;
- CI workflows;
- schemas/protocols;
- version/release files.

Rules:

1. edit component-local files first;
2. patch shared files last;
3. re-read current HEAD immediately before patching;
4. make a minimal semantic patch;
5. preserve unrelated new functionality;
6. compare final diff against base for accidental rollback.

Bad pattern:

`old full file from chat -> overwrite current HEAD`

Good pattern:

`current HEAD -> targeted patch -> compatibility tests`

## 5. Contract tiers

Use three levels:

- Tier 0: public/stable contracts — schema, CLI, public API, normalized model, events, updater package contract.
- Tier 1: shared integration files — CMake, main entrypoint, primary UI, workflows, architecture docs.
- Tier 2: component-private implementation.

Tier 0 requires compatibility reasoning and tests. Tier 1 requires stale-write protection. Tier 2 can be refactored freely if Tier 0 semantics remain intact.

## 6. Integration order

Before merge:

1. update topology;
2. compare current parent with original parent SHA;
3. reconcile overlap;
4. rerun affected tests;
5. inspect diff;
6. merge dependencies first;
7. merge integration feature;
8. release only after final integration branch receives all required changes.

## 7. PR record

A substantial PR should state:

- base branch and base SHA;
- dependent PRs;
- Tier-0 contracts touched;
- shared files touched;
- backward-compatibility behavior;
- tests run;
- unresolved migration/dependency risk.

Use `assets/PULL_REQUEST_TEMPLATE.md.template` as a starting point.
