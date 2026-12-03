# Case file: the RhoCodec → QoI program (2026-09-01 to 2026-10-26)

DFT charge-density compression with chemical error contracts, `stloendays/QoI`, aimed at Nature Communications.
Read this before brainstorming in a new field. It shows which kinds of ideas survived and which kinds were killed.

## Chronology

| Date | Move | Outcome |
|---|---|---|
| 09-01 | RhoCodec Stage 0: error-bounded compressor certified on Bader charge | Pointwise bound ≠ chemical error, and codecs are not monotone across the two (ZFP 10× looser, 8× less Bader error). Became the paper's first argument. |
| 09-01 | Baselines | Convenient baseline beaten three times by the real one: gzip 7.8× vs zstd 291×; a domain prior lost to a plain Lorenzo predictor; ZFP strongest once fidelity was chemical. → memory `strongest-baseline-discipline`. |
| 09-01 | Symmetry folding composed with SZ3 | 4.47× byte-weighted on 186 materials; fairness control (folding off) at 1.00× of SZ3. **Reweighted to the real population: 2.55×, not 4.41×.** |
| 09-03/04 | Four algorithmic priors tested | Atom-superposition predictor killed (0.47×, 0/12); symmetry bulk-only (slabs 1.04×); bias correction vanished under an honest metric; boundary protection killed (0.99×). Pivot: the defensible paper is about measurement and certifiability. |
| 09-08/11 | QSQ (stability qualification) and certifiability benchmark | Three states: eligible + certified, eligible + not certified, non-evaluable. 81.9% non-evaluable at 1e-4 e. |
| 09-11 | Research audit of the headline | The >95% reclassification figure depended on targeted tight-ladder access. Kept as provenance; replaced by equal-opportunity and fresh-perturbation evidence (P1–P4). |
| 10-05/06 | Operator-aware codec and the closed-form law | The Hartree symbol prescribes the allocation and predicts the gain before compression. |
| 10-07/08 | Reopened for NC; strongest QoI baselines (QPET, MGARD); slab joint certification | The self-computed slab cohort missed criterion 1 (26/32), so the claim was scoped to bulk (48/48). Slab data kept in the repository. |
| 10-12 | Cloud scientific audit reviewed | Caveats replaced by definitions or data ("fix it, don't confess it"). |
| 10-22/23 | Writing passes | The novelty statement settled on "the measurement contract is the object", not "a new codec"; the number sweep went from 361 to 288 numbers. |
| 10-24/25 | Server runs: XC energy (linearized allocation ≈ Hartree law), archive under truncation and operational allocation | Revision 10: archive 347×. |
| 10-25 | Upgrade round 1 (W1 writer) | The law-vs-optimum gap was container cost (zlib on zeros). Water-filling + adaptive coder + symmetry: archive 555×, 2.34× over A3 on 92/92. Revision 11. |
| 10-25/26 | Upgrade round 2 (W2) from bottleneck accounting | Structure-factor prediction (1.95×; 2.40× without symmetry) and an operator-aware magnetization stream (30× smaller than pointwise, via Porod's law). Archive **1,401×** at 1e-6 and 4,719× at 1e-4. Revision 12. |
| 10-25 | Correctness defect found while writing round 2 | The Bader partition cache keyed by a reused id: later moment certificates read the first decoded partition. Rerun; 1e-6 unchanged, 1e-4 down 2.4–4.8%; corrected numbers in revision 12. |

## What kinds of ideas survived

1. **Changing the object being measured**: chemical QoI instead of pointwise error, then qualification of the QoI
   itself.
2. **Operator-derived design with a theory reason**: 1/|G|² → q² steps; linearization for XC; q⁻⁴ for basin
   integrals.
3. **Classical optimality results transplanted**: water-filling; structure factors; Porod.
4. **Attribution that explains a surprising number**: the "law gap" was the container.
5. **Population-scale consequences with intervals**: the archive estimates.

## What kinds were killed or corrected

1. Domain priors substituted for a strong generic predictor instead of composed with it.
2. Fixed (not fitted) physical predictors evaluated under a metric they were not designed for. The same intuition
   later worked when fitted per material and evaluated under the operator metric.
3. Headlines sensitive to an evaluation-design choice: targeted ladder access; unweighted samples.
4. Scope claims beyond what a cohort supported: slab joint certification.
5. Shortcuts in a certificate path: the reused cache id.

## Numbers worth remembering as calibration

- A realistic upgrade round gave 1.5–2.7× on the headline. Ideas promising 10× on a headline usually hide a weak
  baseline or an unweighted sample.
- Side information decided the loose-tolerance regime: headers of 100–200 bytes against streams of 300–1,000 bytes.
- Bottleneck accounting took about ten minutes and pointed at both winning directions.
- Development prototypes on 3–10 materials predicted the confirmatory direction correctly every time in rounds 1 and
  2 (W2S dev 1.15–2.40×, confirmatory median 1.95×; W2M dev 3–35×, confirmatory 30×).
