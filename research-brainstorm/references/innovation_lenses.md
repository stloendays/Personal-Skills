# Innovation lenses

Go through every lens for the bottleneck cell from Step 1. Each lens has:
- the question to ask;
- what it produced in the QoI program, with numbers;
- the same move in other papers and fields;
- the trap to avoid.

## L1 — Change what is measured

**Ask:** is the field measuring a proxy (pointwise error, accuracy, loss) instead of the quantity a downstream user
acts on?

**QoI:**
- The pointwise error bound does not control the chemical error, and across codecs the two are not even monotone.
  ZFP at a 10× looser tolerance left 8× less Bader error at a higher ratio.
- At matched density error, the codec order flips with the contract: SPERR wins 185/185 with reference basins,
  while SZ3 wins 109/185 with re-derived basins.

**Elsewhere:**
- Perceptual image metrics (SSIM, perceptual losses) instead of MSE.
- Task-based evaluation of learned representations.
- Clinical endpoints instead of surrogate biomarkers.

**Trap:** "pointwise error ≠ QoI error" alone is already known in compression. The new part has to be what follows
from it: a design rule, a qualification step, or a population consequence.

## L2 — Ask whether the target is well-posed

**Ask:** before scoring a method against a reference, is the reference itself stable at the requested precision?

**QoI:**
- QoI Stability Qualification (QSQ): five f32-scale perturbations decide whether the uncompressed Bader analysis is
  identifiable at tolerance τ.
- At 1e-4 e, 81.9% of materials are not evaluable.
- Fresh-perturbation exceedance risk was 1.6% for qualified materials and 81.3% for rejected ones.

**Elsewhere:**
- Measurement system analysis (gauge R&R, AIAG MSA).
- Detection and quantification limits (Currie 1968).
- Uncertainty budgets (GUM, JCGM 100:2008).
- Validity before efficiency in conformal prediction.

**Trap:** a qualification step with a design-dependent headline. The first >95% figure depended on targeted access to
the tight ladder. It was corrected to a common-ladder comparison and an equal-search-opportunity control. Always ask
which design choice the headline is sensitive to.

## L3 — Let the downstream operator design the method

**Ask:** if the quantity of interest is a known operator applied to the data, what does that operator's spectrum,
Jacobian or sensitivity say about how to spend the budget?

**QoI:**
- Hartree potential: the symbol 1/|G|² gives step ∝ q² (the closed-form law), and predicts the gain before
  compression (Spearman 0.98 on new materials).
- Nonlinear exchange-correlation energy: linearize through v_xc. The linearized allocation is close to the Hartree
  law (X/L 0.99–1.00).
- Per-atom magnetic moments: integration over Bader basins, whose indicator spectrum decays as q^-4 by Porod's law
  (measured −2.96 on decoded partitions). The same law gave a magnetization stream 30× smaller than pointwise codecs.

**Elsewhere:**
- JPEG perceptual quantization tables.
- Perceptual weighting filters in speech coding.
- Goal-oriented adaptive mesh refinement with dual-weighted residuals (Becker & Rannacher 2001).
- MGARD's error control in QoI-induced norms.
- Sensitivity-weighted sampling in uncertainty quantification.

**Trap:** an operator law derived for RMS error is then certified against a max-norm contract. Keep the law for the
allocation shape and let a decoded certificate set the scale.

## L4 — Closed form instead of search

**Ask:** is the method searching over something that a classical optimality result already solves?

**QoI:** reverse water-filling (rate–distortion for independent components) writes a shell only if its
operator-weighted energy exceeds the quantization noise. One scalar, no per-shell search. It matched the searched
optimum (0.999) and beat truncation 92/92.

**Elsewhere:**
- Lloyd–Max quantizers.
- Wiener and Kalman filters.
- Lagrangian rate–distortion optimization in video coding (Sullivan & Wiegand 1998).
- Optimal experimental design criteria.

**Trap:** comparing the closed form with a search that uses a different coder. Compare under the identical container.

## L5 — Separate the method from its container

**Ask:** which part of the measured gain or gap belongs to the idea, and which to plumbing (container, entropy coder,
header, I/O, solver settings)?

**QoI:**
- The law-vs-optimum gap (1.105 bulk, 1.222 slabs) and the loose-tolerance crossover where truncation beat the law
  came from zlib coding zeros byte by byte.
- An adaptive arithmetic coder and a binary header removed both.
- Attribution: coder 1.34×, water-filling 1.015×, symmetry 1.91× (at 1e-6).

**Elsewhere:**
- Ablation discipline in ML.
- "Strong baselines are under-tuned" findings in recommender systems and NLP benchmarks.
- Separating algorithmic from implementation speedups in HPC.

**Trap:** publishing a "new allocation" whose gain is really an entropy coder.

## L6 — Structure as a free predictor

**Ask:** what does the decoder already know (structure, symmetry, physics, a reference) that predicts the data, so
that only the residual needs coding?

**QoI:**
- Space-group star relations predict symmetry-equivalent coefficients: 1.91×, and 3.90× on cells with 9–24
  operations.
- Structure-factor prediction (per-shell quadratic form factors per species on the stored structure) helps exactly
  where symmetry cannot: 2.40× on cells without symmetry, 1.95× median.

**Elsewhere:**
- Prediction-based error-bounded compressors (Lorenzo and interpolation predictors in SZ3).
- Motion compensation in video coding.
- Reference-based genome compression.
- Δ-learning (learning the residual over a cheap baseline; Ramakrishnan et al. 2015).
- Equivariant networks that build symmetry in (e.g. NequIP).

**Trap:** forgetting the decoder must reproduce the prediction bit-for-bit from what is stored. Count the structure
and parameters in the stream, and quantize parameters so the encoder predicts from the same values the decoder sees.

## L7 — A guarantee checked on the decoded artifact

**Ask:** is the claimed guarantee checked on what a user would actually load, or on a model of it?

**QoI:**
- Every stream is decoded by its own decoder and certified: Hartree RMS (historical and Nyquist-safe), and moments
  checked by the compiled Henkelman binary on the decoded partition.
- Searches use a fast surrogate predicate; the final check uses the reference tool.

**Elsewhere:**
- A-posteriori error estimators in finite elements.
- Translation validation of compilers.
- Certified robustness in ML versus empirical robustness.

**Trap:** a cache or shortcut that makes the certificate read the wrong artifact. The Bader partition cache keyed by a
reused id made later moment certificates read the first decoded partition.

## L8 — Population-scale consequence

**Ask:** what does the per-object gain mean for the whole population a user cares about (archive, fleet, cohort,
annual cost)?

**QoI:** a stratified expansion over 300 objects of the 8.50 TB Materials Project frame, with paired bootstrap:
555× → 1,401× (about 6.1 GB). The headline that reviewers and the abstract use.

**Elsewhere:**
- Population attributable risk in epidemiology.
- Fleet-level energy savings.
- Total cost of ownership in systems papers.

**Trap:** an unweighted or showcase sample. Reweight to the real population and give the interval.

## L9 — Strengthen the evidence chain

**Ask:** which reviewer question could still overturn the claim, and what is the cheapest control that answers it?

**QoI (P1–P4):**
- Equal search opportunity: 1,332/1,332 added reconstructions; risk ratio 20.3 at 1e-3 e.
- Fresh perturbations with the gate frozen first: 14,986/14,986 trials.
- An independent implementation: 24/24 transfer.
- A real chemical decision: a null utility, reported as a boundary case.
- Also: strongest baselines (QPET, MGARD, FFCz) and a disjoint confirmation cohort.

**Elsewhere:**
- External validation cohorts in clinical prediction.
- Out-of-distribution test sets.
- Multi-site replication.
- Fixed analysis plans with pre-stated criteria (keep that wording out of the manuscript; see
  `junbo-scientific-writing`).

**Trap:** adding scale (more materials) instead of the control that answers the question.

## L10 — Turn a weakness into a work item

**Ask:** what would a hostile reviewer say first, and can a measurement remove it rather than a sentence excuse it?

**QoI:**
- "No QoI-preserving baseline" became QPET (the law certified 6.3–9.5× more) and MGARD.
- "Only one Fourier method" became FFCz (over 20×).
- "Slabs?" became a self-computed slab cohort. Its result set the scope to bulk joint certification (the cohort missed
  criterion 1 at 26/32), and the slab data stayed in the repository.

**Trap:** writing the weakness into the paper as a limitation instead of running the control. A control that fails
narrows the scope honestly; it does not become a confession paragraph.

## L11 — Unify

**Ask:** can one mechanism serve two contracts or two operators at once?

**QoI:**
- One stream certifies Hartree and Bader quantities together: two linear constraints at opposite scales.
- One law serves Hartree, the linearized XC energy and basin-integrated moments.

**Elsewhere:**
- Multi-task objectives.
- Joint source–channel coding.
- One theory explaining several observed regimes.

**Trap:** forcing unification where the contracts genuinely differ. Measure the joint cost against separate streams.
