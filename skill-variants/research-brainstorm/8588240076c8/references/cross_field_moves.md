# Proven moves from other papers and fields

A move that worked in one field is the cheapest source of a credible idea in another. For each move: what it is, a
landmark example, and **borrow when** — the bottleneck pattern that signals it fits. Verify any citation in full text
before it enters a manuscript (`nature-ref-verifier`, `nus-fetch`). These entries are starting points for the search,
not references to paste.

## Coding and compression

| Move | Landmark | Borrow when |
|---|---|---|
| Transform coding: decorrelate, then quantize coefficients | DCT in JPEG (Wallace 1991); wavelets in JPEG 2000 and SPERR | the signal is smooth or band-limited and the error metric is quadratic |
| Perceptual / task weighting of quantization | JPEG quantization tables; perceptual weighting in speech codecs | the downstream consumer is more sensitive to some components than others (here: the operator symbol) |
| Prediction + residual coding | DPCM; Lorenzo and spline-interpolation predictors in SZ / SZ3; motion compensation in video | the decoder can predict most of the signal from already-decoded parts or from side knowledge |
| Rate–distortion optimization with a Lagrangian | mode decision in H.264/HEVC (Sullivan & Wiegand 1998) | there are many discrete choices whose (rate, distortion) can be measured per unit |
| Reverse water-filling | Shannon–Kolmogorov rate–distortion for Gaussian components | some components sit below the target distortion and should get zero rate |
| Context-adaptive entropy coding | CABAC (Marpe et al. 2003); adaptive binary arithmetic coding | symbols are skewed or many are zero; a static coder (zlib) wastes bytes |
| Error-bounded lossy compression | SZ3, ZFP (Lindstrom 2014), SPERR, MGARD | users need a hard bound, not an average fidelity |
| QoI-preserving compression frameworks | MGARD QoI norms; QPET; Fourier-domain correction (FFCz) | the competition already claims QoI guarantees — measure against them first |
| Domain trajectory compression | BQB for volumetric and trajectory data (Brehm & Thomas 2018) | there is domain-specific prior art a referee will raise first |

## Numerical analysis and simulation

| Move | Landmark | Borrow when |
|---|---|---|
| Goal-oriented error estimation | dual-weighted residual method (Becker & Rannacher 2001) | only a functional of the solution matters |
| A-posteriori certification | residual-based error estimators | a guarantee must hold for the actual computed artifact |
| Multigrid and multilevel decomposition | MGARD; multigrid solvers | errors live at several scales with different importance |
| Linearization of a nonlinear target | first-order sensitivity, adjoints | the QoI is nonlinear but smooth near the reference (here: v_xc for E_xc) |
| Reduced-order models and surrogates in the inner loop, reference tool for the final check | POD/ROM; surrogate-based optimization | the reference evaluation is expensive (here: the Henkelman Bader binary only at the end) |

## Physics and chemistry theory transfers

| Move | Landmark | Borrow when |
|---|---|---|
| Structure factors and form factors | crystallography, X-ray diffraction | the data is a superposition of repeated motifs at known positions |
| Porod's law (interface scattering ∝ q⁻⁴) | small-angle scattering (Porod 1951) | the operator integrates over regions with sharp boundaries |
| Sum rules and conservation (exact DC, total charge or moment) | Parseval; charge neutrality | one coefficient or integral must be exact and is cheap to store exactly |
| Symmetry and group theory | space groups; equivariant networks (e.g. NequIP, Batzner et al. 2022) | the data or the model has known invariances |
| Δ-learning: learn the residual over a cheap physical baseline | Ramakrishnan et al. 2015 | a cheap approximation captures most of the signal |

## Measurement science and statistics

| Move | Landmark | Borrow when |
|---|---|---|
| Measurement system analysis (repeatability, reproducibility) | AIAG MSA; gauge R&R | the reference measurement's own noise may exceed the tolerance being judged |
| Detection and quantification limits | Currie 1968 | a "pass/fail" is reported near the noise floor |
| Uncertainty budgets | GUM (JCGM 100:2008) | the claim's error has several identifiable sources |
| Distribution-free validity | conformal prediction (Vovk et al.) | a guarantee must hold without a model of the error distribution |
| Stratified expansion estimates with paired bootstrap | survey sampling | a per-object result must become a population number with an interval |
| Fixed analysis plan with stated criteria before confirmatory data | clinical-trial practice | the result could be accused of tuning on the test set (manuscript wording: see `junbo-scientific-writing`) |
| External or fresh validation | external cohorts; new perturbation seeds | a gate or model was tuned on the data it is judged on |

## Machine learning practice (as moves, not models)

| Move | Borrow when |
|---|---|
| Ablation ladders that sum to the headline | a gain has several components; the decomposition defines the claim |
| Strong, tuned baselines before a new method | the convenient baseline may be an order of magnitude weaker (see the case file) |
| Out-of-distribution splits by a structural variable (symmetry class, size, composition) | the gain may concentrate in one regime |
| Uncertainty and calibration on held-out data | a decision is made on a predicted quantity |

## How to search for a move

1. Name the bottleneck pattern in generic words: "many components below the noise floor", "decoder knows the
   structure", "the QoI integrates over regions", "the reference is noisy at the requested precision".
2. Search those words, not the domain words, in literature tools and in the tables above.
3. Read one landmark and one recent applied paper. Write down the move's assumption and check it holds in the new
   domain.
4. Prototype the move on development data with the full pipeline (SKILL.md Step 5) before claiming anything.
