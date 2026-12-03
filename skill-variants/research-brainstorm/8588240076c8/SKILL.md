---
name: research-brainstorm
description: Brainstorm and choose the next research move in any field — a new direction, a method upgrade, or "还能怎么优化/升级" — by first accounting for where the error, bytes, cost or failures actually sit, then generating candidates through innovation lenses (change the target, ask whether the target is well-posed, let the downstream operator design the method, closed form instead of search, separate allocation from container, structure as a free predictor, decode-verified guarantees, population-scale consequence, evidence-chain strengthening), borrowing proven moves from other papers and fields, checking novelty against primary literature, scoring every candidate against the strongest measured baseline with a kill test, and prototyping on development data only before committing. Distilled from the QoI / RhoCodec program (2026-09 to 2026-10). Use for 头脑风暴, 研究方向, 选题, 创新点, 新领域研究, 还能怎么优化, 还能怎么升级, 下一步做什么, idea, brainstorm, research plan, novelty, upgrade the algorithm.
---

# Research brainstorm

The QoI program's best ideas did not come from thinking harder about the method. They came from three habits:

- measure where the problem actually is;
- look at the problem through a fixed set of lenses;
- kill weak ideas on development data before they cost a server run.

This skill is that procedure. Executing the chosen idea through protocol, server runs and a manuscript revision is the
`research-upgrade-loop` skill.

Output: a Chinese brainstorm memo for the user (numbers first) and, when the user wants work started, a plan file in
the project (`paper/.../<TOPIC>_PLAN_<date>.md` or the project's equivalent) that the execution loop picks up.

## Step 0 — ground truth (read-only)

1. Read the project's own record before forming any idea:
   - the nearest `AGENTS.md` / `AGENTS.md`;
   - `PROJECT_STATE.md` or the decisions log;
   - the current manuscript's abstract and its source-of-numbers table;
   - the last two rounds' results and plans;
   - the failure registry;
   - the memory index.
2. Write down, in one line each:
   - the paper's central claim;
   - the number that carries it;
   - the strongest baseline that number is compared with;
   - the population it is measured on.
3. List what was already tried and dropped, with the number that killed it. Ideas that "come back" must say what is
   different this time.

   Example: a fixed atomic-superposition predictor was killed at 0.47× in 2026-09. A per-material fitted, per-shell
   form factor evaluated under the operator metric then gave 1.95× in 2026-10. Same intuition, different
   construction and metric.

## Step 1 — bottleneck accounting (the most productive step)

Decompose the headline number into the parts that produce it, weighted by the population that matters. Do this
before any brainstorming. Report shares, not impressions.

Recipe:
1. Pick the quantity the claim is about: stored bytes, error budget, wall time, failure count, cost.
2. Split it by every axis you can compute cheaply: stream or component, object class, symmetry or size class,
   tolerance, pipeline stage.
3. Weight by the real population, using strata or importance weights. An unweighted average of a convenient sample
   misleads: RhoCodec's 4.41× fell to 2.55× when reweighted to the Materials Project population.
4. Rank the cells by share × improvability. The top one or two cells are the targets.

QoI example (revision 11 → 12): density was 80.6% of archive bytes at 1e-6. Three quarters of those bytes came from
cells with only 1–2 symmetry operations, where symmetry coding could not help. Magnetization was 63.5% at 1e-4 and
was still written by pointwise codecs. That table produced both winning directions in ten minutes:
- structure-factor prediction for low-symmetry density;
- an operator-aware magnetization writer.

The archive went from 555× to 1,401×.

## Step 2 — generate candidates through the lenses

Go through every lens in `references/innovation_lenses.md` and write at least one candidate per lens. A lens may
produce "not applicable", but never by default. Then scan `references/cross_field_moves.md` for a proven move from
another field that fits the bottleneck cell. Most strong ideas here were transfers of old, well-understood theory:
- reverse water-filling from rate–distortion theory;
- Porod's law from small-angle scattering;
- structure factors from crystallography;
- detection limits and gauge studies from measurement science.

Write each candidate as one sentence: **mechanism → which bottleneck cell it attacks → which number should move**.

## Step 3 — novelty check against other papers

For every candidate that survives a first look:

1. Search primary literature with the `nature-academic-search` skill and download full texts with `nus-fetch`.
   Search the move itself, not only the domain: "quantity-of-interest preserving compression", "goal-oriented error
   estimation", "rate-distortion water-filling quantization".
2. Read the closest 3–5 papers in full. For each write: what they do, on what, against what baseline, and the
   one-sentence difference from the candidate.
3. Absence of search hits is not proof of firstness. Word novelty as "to our knowledge" plus the closest prior art,
   or as a combination ("X is known; X applied to Y under contract Z is not").
4. Prefer novelty in **what is measured or guaranteed** over novelty in a component. The QoI paper's positioning
   that survived audits was "the measurement contract, not the field, is the object compression must satisfy" and
   "for linear analyses the operator is the unit of design". It was not "a new codec".

## Step 4 — scorecard with a kill test

One table, one row per candidate (template in `references/scorecard_template.md`):

| direction | part of the method it changes | mechanism | expected gain, estimated from existing numbers | strongest baseline (measured, not assumed) | compute / time | kill test (dev data) | risk | chosen? (one-line reason) |

Rules:
- Estimate the gain from numbers already in the repository (shares × plausible factor), not from optimism. Show
  the arithmetic, e.g. 1 / (0.806/1.6 + 0.194/5) = ×1.84 at 1e-6 (the run then gave ×2.52).
- The strongest baseline is measured before it is used. In one RhoCodec session the convenient baseline was weaker
  than the real one three times:
  - gzip gave 7.8× where zstd gave 291×;
  - a domain prior lost to a plain Lorenzo predictor until it was combined with it;
  - ZFP looked weak by rate but was strongest by chemistry.
- Every candidate gets a kill test: the cheapest development-data measurement that would make you drop it.
- Dropped candidates keep a one-line reason in the plan. They are provenance, and they stop the same idea from being
  re-proposed blind.

## Step 5 — prototype on development data only

1. Use only development material: an engineering manifest, a held-out dev split, synthetic cases. Never a
   confirmatory cohort.
2. Run the **full pipeline on the true metric**: encode → decode → certify on the decoded artifact. Count every
   byte of side information:
   - header and container;
   - predictor parameters;
   - structure needed by the decoder.
   Side information is what flips small cases.
3. Tune here and record every value tried. Example: form-factor degree 0/1/2/3/4/6 → 2; gate 0.5/0.8 → 0.5. That
   list goes into the protocol's "development exposure" section.
4. Check the regime where the idea should *not* help as well. It must at least not lose: the encoder falls back to
   the old variant when the new one costs more.
5. A prototype that only wins against a weak baseline, only on its showcase case, or only before side-information
   costs is not a win.

## Step 6 — decide and hand over

- Choose 1–3 directions that are completable in one round of compute. Bundle a correctness fix found on the way: the
  partition-cache defect was found while writing the next study and was rerun in the same round.
- Write the plan: bottleneck table, candidate table with reasons, studies, arms, compute, deliverables.
- Hand to `research-upgrade-loop` for protocol, runs, review and manuscript.

## Rules of thumb from the QoI program

- **The container can hide the science.** The gap between the closed-form law and the searched optimum turned out
  to be zlib coding of zeros, not the allocation (law/optimum 0.999 under a proper coder). Before improving the
  method, check that the measurement of the method is not dominated by plumbing.
- **Decompose every gain.** Attribution (e.g. density × magnetization = 1.74 × 1.45 = 2.52) defines what the claim
  means. A gain without its decomposition is not reportable.
- **A loose tolerance and a tight tolerance are different regimes.** Side information and headers dominate at loose
  tolerance; the predictor dominates at tight tolerance. Evaluate both.
- **Ask whether the target is well-posed before optimizing it.** 81.9% of materials were not evaluable at
  1e-4 e. Optimizing against a non-identifiable reference produces noise with a confident number.
- **A clean null is a result.** The real-chemistry case study (216/216 valid cells, null utility) became a
  measurement-contract boundary case, not a failure to hide.
- **Fix, don't confess.** A weakness found in brainstorming becomes a work item (new baseline, new cohort, new
  control), not a limitations paragraph.

## References

- `references/innovation_lenses.md` — the lenses, each with the question to ask, the QoI example and examples from
  other fields.
- `references/cross_field_moves.md` — proven moves from other papers and fields, with when to borrow each.
- `references/case_qoi_rhocodec.md` — the program's chronology: what worked, what was killed, what was corrected,
  with numbers.
- `references/scorecard_template.md` — the brainstorm memo and scorecard templates.
