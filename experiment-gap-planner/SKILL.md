---
name: experiment-gap-planner
description: Plan the supplementary or follow-up experiment a manuscript still needs, fix its expected / support / gray / contradiction ranges from the existing data before anyone measures, hand the lab a fillable Excel or Word record that scores the returned numbers automatically, and judge whether the result supports, bounds, contradicts or cannot test the claim. For sparse experimental lines where new runs must merge with old data (PUR/HMPUR rheology and viscosity curves, catalysis, materials, DFT validation, semiconductor, AI-for-science). Use for 还缺什么实验, 补实验, 补充实验, 后续实验, 实验设计, 理想值, 预期范围, 合格范围, 实验记录表, 实验数据表, 自动判定, 这个实验能不能支撑结论, missing experiment, target range, acceptance criteria, fillable experiment sheet.
---

# Experiment gap planner

Turns "what experiment is still missing" into four things:

1. one experiment that can change the manuscript's conclusion;
2. ranges fixed from existing evidence before the measurement;
3. a fillable record (Excel by default) whose formulas score the returned values;
4. a verdict on the claim once values come back.

A planned or "ideal" value is a **target**, never data. Targets, measured values and formula outputs stay in separate,
visibly labelled cells from the first draft to the final verdict.

## Procedure

### 1. Read the evidence state (read-only)

1. Read the active manuscript and SI, the raw and processed data, the repository's handoff and audit files, the
   Methods, and any plan the user supplied.
2. Rank sources: current raw measurements and lab records > active manuscript/SI and analysis outputs > versioned
   repository metadata and audits > external literature or databases > mechanistic inference or model projection.
   Newer reconciled facts beat older prose.

### 2. Name the claim gap

Write down, one line each:

- the claim to strengthen or falsify;
- the missing comparison or uncertainty;
- what kind of test it is: material property, reproducibility, transferability, mechanism, or measurement validity;
- the smallest experiment whose possible outcomes lead to different conclusions.

Drop any experiment that only adds data without being able to change the conclusion.

### 3. Fix the comparability parameters

Copy every parameter needed to merge the new data with the old: formulation basis, preparation sequence, instrument
and geometry or spindle, temperature grid, equilibration time, atmosphere or vacuum, reaction time, sampling
definition, storage history, units, QC conditions. If the science forces a method change, the new data are a new
cohort, not mergeable with the old one.

### 4. Derive the ranges from the strongest available source

In this order:

1. the existing replicate distribution or a fitted local model;
2. same-system interpolation or extrapolation with a validated error;
3. mechanistically adjacent internal data;
4. same-family external evidence, with its transfer boundary stated;
5. broad literature or mechanistic expectation, only when nothing above exists.

Per primary endpoint record `expected_center`, `expected_low/high`, `support_low/high`, the gray interval(s),
`contradiction_boundary`, the measurement plus realization uncertainty, and the source or model used. A broad
evidence base gives a broad interval; do not add precision the data do not carry.

- **Curve endpoint:** take the target shape from existing data and vary state or scale separately when the science
  supports that split. New replicates need not lie exactly on the old curve.
- **Derived endpoint** (difference, ratio, drift, error factor, activation-like slope): compute it with a formula in
  the workbook, never as a typed number.
- Uncertainty sources, tolerance rules, curve-transfer and stability (`SI = (endpoint - startpoint) / startpoint`)
  rules, process covariates and the feasibility scorecard: [range-and-verdict-rules.md](references/range-and-verdict-rules.md).

### 5. Fix the verdict rules before the measurement

| Verdict | Condition |
|---|---|
| SUPPORTS | primary endpoints in the support zone; QC and comparability pass |
| SUPPORTS WITH BOUNDARY | main claim holds; a secondary endpoint is gray or the supported scope must narrow |
| INCONCLUSIVE | gray zone, replicate disagreement too large, uncertainty overlaps both hypotheses, or resolution insufficient |
| CONTRADICTS / REVISE CLAIM | a primary endpoint crosses the contradiction boundary while QC passes |
| NOT COMPARABLE | method, preparation, storage, instrument range or QC failure prevents comparison with the original cohort |

Thresholds never move after the values are seen.

### 6. Judge whether the experiment can decide the claim

| Call | When |
|---|---|
| **Feasible** | endpoint maps directly to the claim; support and contradiction outcomes are separated by more than measurement + realization uncertainty (or a formal predictive model gives the discrimination); the instrument range resolves it; independent preparations can separate material behaviour from a bad run; main confounders are measured, blocked, randomized or bounded |
| **Borderline** | expected result overlaps a boundary, or repeatability is as large as the expected effect. Name the smallest repair: more independent preparations, a matched control, one more time or temperature point, tighter QC, a more direct endpoint |
| **Not sufficient** | the competing explanations predict essentially the same measurement |

### 7. Build the fillable record

Excel unless the user names a format, or the deliverable is mainly a lab protocol, a qualitative scoring form or a
narrative checklist (then Word).

**Excel sheets** (keep the ones that apply):

| Sheet | Content |
|---|---|
| `00_README` | purpose, claim, colour legend, "targets are not measurements" |
| `01_Methods_Frozen` | parameters that must not change |
| `02_Existing_Evidence` | imported anchors with provenance |
| `03_PreRegistered_Ranges` | expected / support / gray / contradiction zones |
| experiment sheet(s) | target next to a blank `Actual` cell |
| `Process_QC` | masses, moisture (KF), composition, NCO%, vacuum, timing, storage, calibration |
| `Calculations` | formulas for descriptors, errors, drift, fit metrics |
| `Verdict` | formula-driven verdict class and the claim wording it allows |
| `Sources` | repository paths and plain-text URLs |

Cell colours: blue user input, green imported evidence, black formulas, grey constants, orange cautions, light red
failures, purple logic/control. `Actual` cells are empty on delivery.

**Word** holds the same content as prose and tables: purpose and claim, fixed Methods, preparation schedule, ranges,
blank result tables, QC checklist, verdict rubric, allowed wording per outcome, sources.

**Tooling on this machine** (no Microsoft Office, see `windows-office-toolchain`): write `.xlsx` with openpyxl and
`.docx` with python-docx under `cfpy`. openpyxl stores formulas without cached values; they compute when the file is
opened in WPS. Open the delivered file in WPS and look at every sheet before handing it over: formulas point at the
intended cells and the `Verdict` sheet reads correctly with empty `Actual` cells.

### Test the verdict formulas on a disposable copy

- Use `COUNT` over the required numeric inputs of each endpoint. For three required replicates in B2:D2,
  `=IF(COUNT(B2:D2)<3,"待补测",AVERAGE(B2:D2))` keeps zero as a measurement and treats blanks, text
  and formulas returning `""` as incomplete. Keep `<LOD` with its detection limit and use the planned
  rule for censored readings. A zero denominator needs a separate undefined-ratio status.
- Check the actual number of independent preparations. Multiple readings of one preparation share a batch ID.
  The final verdict requires every planned primary endpoint and its QC result. Missing QC stays pending.
  A confirmed QC failure follows the existing comparability rule.
- Try an empty row, a partial row, a real zero, a text flag such as `<LOD`, a failed QC and values on and
  just across each predeclared boundary. Recalculate in a spreadsheet engine and inspect the overall verdict.
  Deliver the original blank form with the test values confined to the disposable copy.

### 8. Adjudicate returned values

When the user returns measurements (or the filled workbook):

1. Fill `Actual` cells only; target and range cells stay as delivered.
2. Report QC and comparability, replicate consistency, each primary endpoint against its boundaries, the verdict class.
3. Give the strongest claim the data now support and the claims still unsupported.
4. Say whether another experiment is needed and which one.

## Claim wording per verdict

| Verdict | Manuscript consequence |
|---|---|
| SUPPORTS | "supports" / "is consistent with"; stronger only when the design rules out the alternatives |
| SUPPORTS WITH BOUNDARY | state the supported domain |
| INCONCLUSIVE | no new claim; absence of contradiction is not support |
| CONTRADICTS | narrow or revise the claim to what holds; the data stay in the repository |
| NOT COMPARABLE | a protocol or QC outcome, not evidence for or against the hypothesis |

The words "pre-registered", "frozen" and "registered protocol" stay inside the workbook and repository. The manuscript
never uses pre-registration wording (`junbo-scientific-writing`, user 2026-10-19).

## Related skills

- `junbo-scientific-writing` — writing the measured result into the manuscript or SI.
- `windows-office-toolchain` — Word/PDF rendering and checks on this machine.
- Codex: the `spreadsheets` plugin; Claude: `anthropic-skills:xlsx` / `anthropic-skills:docx`.

## Done means

- The workbook or document exists at a stated path, with every derived metric as a formula and every `Actual` cell
  empty.
- The reply to the user, in Chinese and numbers first, gives: the experiment, its key support / gray / contradiction
  boundaries, and the feasibility call (with the repair if borderline).
