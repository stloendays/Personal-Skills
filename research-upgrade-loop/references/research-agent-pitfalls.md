# Research-agent pitfalls (Catalyst Modeling Harness, A23–A27.1)

Lessons from the paid LLM-agent rounds of the Catalyst Modeling Harness (`D:\论文-AI4S`, repository
`stloendays/Catalyst-Essay`; round notes `A23_ACCOUNTING.md` … `A27_DECISIONS.md` in
`D:\论文-AI4S\wt-a274\agent\new_reactions\auto_agent\docs\`). Recorded by Codex, 2026-12-01. They apply to any loop in
which an agent builds a scientific model, a checker scores it, and a paid run is the confirmatory step. For current
status use the run ledger; for scientific claims use the version-matched analysis.

## Incidents

| Symptom | Cause | Fix |
|---|---|---|
| All nine runs of a round passed the final plant-model check; one reaction met only 3 of 9 plant targets | process exit and engineering checks were read as scientific success | record process exit, engineering checks, analysis/report completeness and external scores as separate columns; every scheduled run stays in the denominator, timed-out, partial and invalid runs labelled |
| A23.1 leak audit flagged a run | a generic heading matched the textual rule | adjudicate each hit on actual tool, DOI/URL, download, citation or extraction evidence; record blocked attempts and ambiguous textual hits separately; keep the raw audit next to the adjudication; test the auditor on one false-positive and one real-exposure fixture |
| One equal-residence-time PDH comparison covered three different catalyst charges | fixed feed flow; residence time alone hid the charge | compare catalyst mass per feed rate, gas volume basis, feed fraction, total pressure and time on stream where reported |
| A second PDH paper gave propane partial pressure in the figure and total pressure in the Methods | figure and Methods used different bases | read the Methods and caption together before pairing; when a source-backed correction changes an input, recompute equilibrium, price and group membership; keep unmatched records for the questions they can answer |
| Capital cost 54–59% below the external study in all three historical rounds | equipment ledger and external boundary differed; one gas–liquid vessel was missing | match capacity, operating hours, currency and cost year, installed scope, utilities and equipment sizes; list uncovered units; quantify each defect with a one-change replay before attributing the residual (the vessel explained about 1.5%) |
| The independent IDAES check left a 253.15 K cooler not covered while reactor and compressor checks were valid | the cold unit lay outside the property package's range | record solver coverage per unit; keep each unit's result and physical basis; never let one out-of-range unit hide the others |
| PDH heat check reported zero assigned heat | the flowsheet had a primary reactor and a hydrogenation guard; nothing named the primary one | show the candidate units and the exact source and sink fields; replay the archived model with that field removed and restored |
| A check crashed on a scalar | a pressure validator expected dictionary fields on each numeric separator outlet | replay the archived output with ordinary numeric types; verify both a valid and a physically invalid case through model checking and design optimization |

## Checks by stage

### Before a paid or confirmatory run

- Keep target artifacts, identifiers and scorer outputs out of the build workspace, shared caches and model context.
  Fix version, cohort, thresholds and failure rule before confirmatory runs.
- The paid launch entry point itself enforces the prerequisites: the agreed development reactions, the same harness
  digest, a finished ledger and a passed model check. Test the real launch path with a passed check and with a
  turn-limit ledger. An early blind start is kept as a protocol deviation outside the formal slots.
- A fix gets its own evidence: reproduce the defect on synthetic fixtures and development cases, label retrospective
  replays as diagnostics, keep original scores with their original version, confirm a new claim on an independent
  cohort, keep tolerances fixed and log deviations.

### Catalyst comparisons

**Before commissioning a run**, check whether even the ideal feed demand fits the benchmark. For one
limiting feed and a single target path, use pure-component tonnes and selectivity on converted limiting
reactant. With full recycle of unconverted feed and perfect product recovery, the feed floor is
`stoichiometric_mass_ratio / selectivity`. Use the optional
[feed bound calculator](../scripts/feed_bound.py) to check a fixed operating point. Fractions use 0–1.
If the ideal floor exceeds the upper limit, quantify the gap and identify which assumption needs to change.
A feasible bound still leaves recovery, purge losses, utility demand and cost to evaluate.

**Process reproduction.** Freeze the model before applying the study's conversion and selectivity on the
scoring side. Check both against realized reactor flows. Recompute cost independently, withholding the target
cost, product recovery and feed consumption from the model. Keep the study-year comparison beside any repricing
scenario. When prices differ, separate currency and year adjustments from replacement quotes. Record feed grade,
contained fraction, conditioning cost, product purity and cost boundary. Apply purity conversion once.
A feed concentration after dilution or recycle does not establish the purchased grade.

**Catalyst ranking.** Let the agent choose from the eligible evidence without seeing reference prices or
rankings from the held-out study. Keep repeated operating points of one catalyst separate from multi-catalyst
comparisons. Match temperature, pressure, composition, contact time and age, flag unknown conditions and
label interpolation separately. Compare each named lab metric to plant cost. Report a retained leader,
a changed leader, a tie or insufficient overlap. Across runs distinguish agreement on the winner from
agreement on the entire order. If candidate sets differ, give the shared subset and coverage by run.

**Exposure log.** Mark any case used for tuning. If a pilot revealed held-out outcomes that shaped the
revision, keep its reruns as diagnostics and use fresh held-out evidence for an independent evaluation.
Preserve all planned runs in the ledger, including failed and incomplete attempts.

### Before trusting a number

- Bind every quantitative input to its source: bibliographic identity of the downloaded paper, a page/figure/table
  locator, temperature, pressure, composition, and the basis of conversion, selectivity and loading. Carry a transfer
  model with its applicable range, or a bounded scenario.
- Costing: explicit units (wt%); measured, missing and assumed values distinguished; all candidates priced from one
  table. Test an exact 1 wt% case, a sub-1 wt% case, and missing prices or loadings.
- Recompute coupled balances from physical quantities: reconcile material and net reaction heat from each pathway's
  extent; tie purchased utilities and internal fuel to their sources and sinks, including split streams and lower
  heating values; follow each low-pressure feed along its real path and check heat and shaft work; assign each thermal
  duty to its equipment owner (a combined cooler and knockout is an exchanger plus a vessel).
- A solver can refuse or silently clip a requested operating point. Find a feasible common point, then check each
  run's realized variables and boundary conditions; give the numerator and the intended denominator; rank on the
  common candidate intersection; withhold an all-run spread when any required run is incomparable.
- Test the solution a check rewards. For a selectivity change, follow feed consumption, separation duty and their cost
  accounts, and check whether an added coefficient buys a passing trend while one cost share comes to dominate. Vary
  the coefficient alone and inspect its physical and source basis.
- Descriptor-endpoint optima are reported as bound-limited, with the actual rate source and solver coverage.
- Turn a ranking change into a measurement: for a representative matched switch, reproduce both costs at their
  realized plant settings, swap in one measured property, and if the ordering crosses, solve for equal cost inside its
  measured range; check the cost residual; state the paired experiment, operating conditions and units. It is a model
  prediction an experiment can distinguish (A27 PDH example: `A27_DECISIONS.md`).

### Before scaling automation

- Extensive fixed-extent calculations: solve on a well-conditioned feed basis (per kmol), scale back to throughput,
  compare heat and species flows, and check proportionality at two throughputs.
- Checkpoint keys include scientific inputs and nested dependencies (data, prices, task and source conditions) and
  exclude figure-rendering metadata, so drawing a chart does not invalidate the analysis.
- After a failure, resume from the first missing or stale step. Deterministic gates accept their own artifacts. When
  one metric fails, keep the valid outputs of independent stages and show the incomplete status at close-out.
- Model context goes to the next decision: a short causal diagnostic plus a pointer to the full artifact; paged file
  reads; only changed observations; old tool output folded; follow-up searches routed to open evidence or review
  issues.
- Cost comparisons: record model calls, input, cached and output tokens, billed or list-price cost and scientific
  completion under matched tasks, model settings and budgets. Trace-character replay is only a context proxy; live
  cost and success comparisons need new runs. For token savings, pick the repeated operation from the stage ledger and
  check the agent can still retrieve the evidence after compaction.
- Track repeated checks, the first model pass and the first independent review as separate counts.

### Diagnosing an unfinished run

- Before a paid retry, reconstruct the last successful scientific check, the recommendation the agent actually
  received, the tools available at that stage and what following it would do. Compare with a completed run, and replay
  with the same remaining turns and dollars, including any stage reset. A network interruption can coexist with a
  reproducible workflow defect.

### Before retrieving evidence

- Write the discriminating question first. Novelty: name the capability a prior paper would have to demonstrate,
  then verify it in that paper's methods or experiments with a page or section. Numerical method: fix the reaction set
  and operating basis, use a published or independently computed reference, and keep out-of-range results visible.
- For a specified site boundary, quantify sensitivity over its plausible range and whether the catalyst choice
  changes. Pursue the uncertainty that could change the decision.
