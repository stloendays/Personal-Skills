# Range and Verdict Rules

## Purpose

Use this reference when converting existing evidence into pre-experimental numerical ranges and a frozen scientific verdict.

## 1. Build ranges from uncertainty, not aesthetics

Prefer project-specific quantities in this order:

1. independent-preparation standard deviation, CV, or hierarchical realization variance;
2. validated prediction error from held-out data;
3. point-level measurement noise or instrument repeatability;
4. literature repeatability from the same method/chemistry;
5. conservative engineering tolerance when no empirical uncertainty exists.

Do not make the support zone narrower than the method can resolve.

## 2. Separate target expectation from acceptance threshold

A plausible expected center is not the same as the scientific threshold.

Example structure:

| Field | Meaning |
|---|---|
| Expected center | Best pre-experimental prediction |
| Expected range | Plausible result if current model is approximately correct |
| Support boundary | Result needed for the manuscript claim |
| Gray zone | Result compatible with multiple explanations |
| Contradiction boundary | Result that falsifies or forces revision of the registered claim |

The support boundary should be linked to the hypothesis/claim, not merely to the expected center.

## 3. Replicate-aware rules

Treat independent preparations as the material-level unit. Technical repeats of the same prepared specimen quantify reading precision but do not substitute for independent preparations.

When a conclusion depends on a new chemistry or intervention, prefer at least two independent preparations if resources permit. If only one is available, downgrade the strength of the conclusion and do not interpret a single curve as proof of reproducibility.

## 4. Curve-transfer experiments

When testing whether a previously established curve shape transfers:

- keep the original temperature/time grid for the primary comparison;
- use a scale/intercept adjustment only if the existing model justifies it;
- evaluate a whole-curve error metric, not only one visually good point;
- include an anchor-to-held-point test if the scientific shortcut is one-point calibration;
- include a slope/shape descriptor such as apparent activation-like response when relevant;
- include a return/retest point if irreversible drift during the scan could mimic a changed curve shape.

A support verdict should require all primary curve criteria, not just one.

## 5. Stability/hold experiments

Use the same start-time definition and a matched time window. Compute, at minimum,

`SI = (endpoint - startpoint) / startpoint`.

If the claim is reduced drift, define the null or comparator before measurement. If a dilution/null model exists, use its predicted range as the contradiction/alternative region instead of selecting an arbitrary percentage.

## 6. Process-variable explanation

If prior data show realization-to-realization offsets, capture candidate process variables prospectively: moisture/water, actual masses, stoichiometric assay, vacuum, reaction/dehydration time, age before measurement, storage, calibration, operator/run/date blocking, and any system-specific variable likely to alter state.

These variables are explanatory covariates, not excuses to delete inconvenient runs after the fact.

## 7. Feasibility scorecard

Use these dimensions qualitatively or quantitatively:

- Directness: endpoint directly tests the claim.
- Discrimination: competing hypotheses predict meaningfully different outcomes.
- Resolution: expected separation exceeds measurement + realization uncertainty.
- Comparability: same method/cohort basis is preserved.
- Replication: independent preparations support reproducibility.
- Confounding: major nuisance variables are controlled or recorded.
- Instrument coverage: target and failure regions remain inside valid measurement range.

Verdict before execution:

- **Feasible**: no major dimension fails and discrimination is clear.
- **Borderline**: one repairable dimension limits interpretation.
- **Not sufficient**: directness or discrimination fails, even if the experiment is easy to run.

## 8. Manuscript consequence matrix

| Outcome | Manuscript consequence |
|---|---|
| SUPPORTS | strengthen the registered claim within the tested domain |
| SUPPORTS WITH BOUNDARY | retain claim but explicitly narrow domain/precision |
| INCONCLUSIVE | keep original evidence; do not claim validation |
| CONTRADICTS / REVISE | revise mechanism, transfer rule, or scope and preserve the result |
| NOT COMPARABLE | treat as method/QC failure or separate cohort |

## 9. Artifact integrity

Every artifact containing planning values must visibly distinguish:

- source-observed data;
- model-derived planning targets;
- user-entered measured data;
- formula-derived metrics.

Measured cells must be blank until real measurements are supplied. Never prefill planning targets into raw-data columns.
