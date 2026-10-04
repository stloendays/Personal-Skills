---
name: experiment-gap-planner
description: Plan publication-oriented supplementary or follow-up scientific experiments from an existing manuscript, repository, dataset, protocol, or prior result. Use when the user asks what experiment is still missing, what an ideal/expected numerical range should be, whether an experiment can actually support a claim, to pre-register acceptance/failure criteria, or to generate a fillable Excel/Word experimental sheet that automatically evaluates the returned measurements. Especially useful for sparse materials, chemistry, rheology, catalysis, DFT-validation, semiconductor, and AI-for-science workflows where new measurements must remain directly comparable with existing data.
---

# Experiment Gap Planner

Convert a manuscript evidence gap into a discriminating experiment, a pre-experimental target/range model, a fillable data-capture artifact, and a claim-level verdict.

## Operating principle

Treat an "ideal value" as a **planning target**, never as an observed result. Prefer four zones rather than one target number:

1. expected center/range;
2. support zone;
3. gray/inconclusive zone;
4. contradiction or failure zone.

Keep all planning values visibly separate from measured values. Never merge simulated, expected, interpolated, or target values into raw experimental data.

## Workflow

### 1. Reconstruct the evidence state

Read the current manuscript/SI, raw or processed data, repository handoff/audit files, Methods, and any user-provided experimental plan before designing new measurements.

Establish an evidence hierarchy:

- current raw measurements and verified laboratory records;
- active manuscript/SI and analysis outputs;
- versioned repository metadata/audits;
- external literature or databases;
- mechanistic inference or model-based projection.

Do not let older prose override newer reconciled facts. Preserve the existing measurement method when direct data merging is the goal.

### 2. Identify the exact claim gap

State internally:

- the scientific claim to strengthen or falsify;
- the missing comparison or uncertainty;
- the minimum new experiment that can distinguish the relevant outcomes;
- whether the experiment tests a material property, reproducibility, transferability, mechanism, or measurement validity.

Reject experiments that are merely "more data" but cannot change the conclusion.

### 3. Freeze comparability constraints

Before proposing numbers, lock all parameters required for mergeability with prior data: formulation basis, preparation sequence, instrument/model, geometry or spindle, temperature grid, equilibration time, atmosphere/vacuum, reaction time, sampling definition, storage history, units, and any relevant QC condition.

If a method change is scientifically necessary, mark the result as a new cohort rather than directly mergeable.

### 4. Derive the planning range from evidence

Use the strongest available route, in this order:

1. existing replicate distribution or fitted local model;
2. same-system interpolation/extrapolation with validated error;
3. mechanistically adjacent internal data;
4. external same-family evidence with explicit transfer boundary;
5. broad literature/mechanistic expectation only if stronger anchors are unavailable.

For each primary endpoint derive, when possible:

- `expected_center`;
- `expected_low`, `expected_high`;
- `support_low`, `support_high`;
- `gray_low`, `gray_high` or explicit gray-side intervals;
- `contradiction_boundary`;
- estimated measurement/realization uncertainty;
- source/model used to obtain the range.

Do not invent precision unsupported by the evidence. If the source data only support a broad interval, keep it broad.

When the endpoint is a curve, derive the target shape from existing data and vary the state/scale separately when the science supports that decomposition. Do not force new replicates to coincide exactly.

When the endpoint is a difference, ratio, drift, error factor, activation-like descriptor, or other derived metric, calculate it with formulas in the output artifact rather than hardcoding the derived result.

### 5. Register decision rules before the experiment

Define the verdict independently of the future result. Default classes:

- **SUPPORTS** — primary endpoint(s) fall in the predeclared support zone and QC/comparability pass.
- **SUPPORTS WITH BOUNDARY** — main claim is supported, but one secondary endpoint is gray or the supported scope must be narrowed.
- **INCONCLUSIVE** — result lies in the gray zone, replicate disagreement is too large, uncertainty overlaps both hypotheses, or statistical/instrument resolution is insufficient.
- **CONTRADICTS / REVISE CLAIM** — a primary endpoint crosses the frozen contradiction boundary while QC passes.
- **NOT COMPARABLE** — method, preparation, storage, instrument range, or QC failure prevents direct interpretation against the original cohort.

Never move a threshold after seeing the measured values merely to preserve the preferred claim.

Read `references/range-and-verdict-rules.md` when the decision boundary is nontrivial.

### 6. Judge whether the proposed conclusion is identifiable

Before creating the artifact, assess whether the planned experiment can actually support the intended conclusion.

Call the experiment **feasible for the claim** only when:

- the measured endpoint directly maps to the claim;
- supportive and contradictory outcomes are separated by more than expected experimental/realization uncertainty, or a formal predictive/statistical model supplies adequate discrimination;
- the instrument range and protocol can resolve the difference;
- independent preparation/replication is sufficient to separate material behavior from a bad run;
- major confounders are measured, blocked, randomized, or explicitly bounded;
- the result will change the manuscript interpretation rather than merely decorate it.

Call it **borderline** when the expected result overlaps the decision boundary or repeatability dominates the expected effect. Recommend the smallest repair: more independent preparations, a matched control, an additional time/temperature point, tighter QC, or a more direct endpoint.

Call it **not sufficient** when both competing scientific explanations predict essentially the same measured outcome.

### 7. Produce a fillable artifact

Choose Excel by default for numerical/curve experiments. Choose Word when the main deliverable is a laboratory protocol, qualitative scoring form, or mixed narrative checklist. If the user specifies a format, obey it.

#### Excel default structure

Use the spreadsheet capability and create a polished workbook with, where applicable:

1. `00_README` — purpose, claim, artifact legend, planning-vs-measured warning;
2. `01_Methods_Frozen` — parameters that must remain unchanged;
3. `02_Existing_Evidence` — imported anchors and provenance;
4. `03_PreRegistered_Ranges` — expected/support/gray/failure zones;
5. one or more experiment sheets — target values next to blank user-input `Actual` cells;
6. `Process_QC` — masses, moisture/KF, composition, NCO%, vacuum, timing, storage, calibration, etc.;
7. `Calculations` — formulas for descriptors/errors/drift/fit metrics;
8. `Verdict` — automatic or formula-assisted classification plus allowed manuscript claim;
9. `Sources` — repository paths and plain-text URLs.

Follow spreadsheet conventions: blue user-input cells, green imported evidence, black formulas, gray constants, orange cautions, light-red failures, purple logic/control cells. Keep measured cells blank on delivery.

Use formulas for all derived metrics. Verify formula references and render/check the workbook before delivery.

#### Word default structure

Use the DOCX capability and include:

- scientific purpose and claim under test;
- frozen Methods;
- sample/preparation schedule;
- expected/support/gray/failure ranges;
- blank fillable result tables;
- QC checklist;
- predeclared verdict rubric;
- conclusion language allowed under each outcome;
- provenance/source appendix.

### 8. Post-experiment adjudication

When measured values are later supplied, compare them against the frozen rules without changing the targets. Report:

- QC/comparability status;
- replicate consistency;
- each primary endpoint versus support/gray/failure boundary;
- final verdict class;
- the strongest manuscript claim now justified;
- claims that remain unsupported;
- whether another experiment is genuinely necessary.

If a workbook from this skill is provided back, update the `Actual` fields and verdict while preserving the original target/range cells and provenance.

## Range construction rules

Read `references/range-and-verdict-rules.md` for detailed defaults. Key rules:

- Base thresholds on observed repeatability/noise and existing predictive error whenever available.
- Keep material-level independent preparations distinct from repeated readings of one preparation.
- Do not use arbitrary `±5%` or `±10%` bands when project-specific uncertainty exists.
- For transfer tests, include a criterion on both absolute/relative prediction error and a shape/slope descriptor when the claim concerns transfer of a curve.
- For time stability, compare a matched time window and calculate drift from measured endpoints.
- For mechanism claims, prefer an experiment that produces different predictions under competing mechanisms; otherwise label the inference formulation-level/phenomenological.
- Include instrument lower/upper range and QC failure logic when relevant.

## Claim-language discipline

Map verdict to writing strength:

- SUPPORTS → "supports", "is consistent with", or stronger only when design truly discriminates alternatives.
- SUPPORTS WITH BOUNDARY → state the supported domain explicitly.
- INCONCLUSIVE → do not convert absence of contradiction into support.
- CONTRADICTS → revise or narrow the claim; do not hide the result.
- NOT COMPARABLE → report as a protocol/QC limitation, not as evidence for or against the scientific hypothesis.

Keep target/planning values labeled as such in analysis files and artifacts. They may guide experimental design but must never be presented as measured data.

## Composition with other skills

- Use `spreadsheets` for `.xlsx` creation, formulas, formatting, recalculation and visual QA.
- Use `docx` for `.docx` creation and render-and-verify QA.
- Use `junbo-scientific-writing` when the measured result is being integrated into a manuscript, SI, caption, abstract, or submission package.
- Use `manuscript-submission-qa` for final submission-stage consistency checks.

## Minimum final response

Deliver the artifact and summarize, concisely:

- what experiment is being tested;
- the most important support/gray/failure boundaries;
- whether the experiment can discriminate the intended conclusion;
- any single critical limitation that could invalidate the interpretation.
