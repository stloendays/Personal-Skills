# The user's and the advisor's rules for manuscripts (distilled 2026-10-26)

Collected from the advisor notes (`D:\论文-AI4S\导师意见整理_2026-10-08/12/19.md`,
`Catalyst-Essay/docs/SUPERVISOR_FEEDBACK_2026-09-20/10-12/10-20.md`), the project state files and the user's own words
in past sessions. "Advisor" items reached Claude through the user and are binding (global CLAUDE.md: advisor
directives are executed exactly). Where a later statement overrides an earlier one, only the current rule is given,
with the date it took effect.

## Framing

- **"Plant-level optimum"** is the term for the catalyst with the lowest cost at optimized operation under stated
  process and economic conditions. Define it once in Methods, then state conclusions plainly without repeating the
  conditions (advisor 2026-10-19 and 10-20; user confirmed the wording 10-19).
- **Organise the cases by the three optima** (atomic → laboratory → plant), not by process channel (advisor
  2026-10-12).
- **Ammonia's message is how much cheaper Ru must be, or how cheaply its metal must be financed, to match Fe**, not
  the reversal itself. Do not write that promotion lets Ru catch up (advisor and user 2026-10-19).
- **The Agent is the automation engine that extends the multiscale analysis to catalysts from papers and
  databases.** It sits in Methods and Discussion and is not the paper's core scientific question (author decision
  2026-10-12; `docs/MANUSCRIPT_EDITORIAL_LOCKS.md` LOCK-01).
- **What the title and abstract claim must be shown in the main text**; a flowchart is not evidence ("审稿人第一句就是
  show me", advisor 2026-09-05). Describe exploratory small-model results in terms of the behavior they test
  (user preference, 2026-12-20).
- **An external case is an independent prediction only if its decision criterion was committed before the
  calculation**; otherwise it is a Discussion-level example (advisor 2026-10-20).
- **Report the real numbers of rank-preserving and rank-inverting cases.** Do not add cases to reach a 50/50
  balance (advisor 2026-10-20).
- PUR-NEW: the wet-lab validation is **prospective**, never "retrospective" (advisor 2026-10-04).

## Numbers, counts and bases

- **Fix the counting rule before counting.** What counts as a different catalyst is written into Methods and
  committed, then the comparisons are counted (advisor 2026-10-19).
- **Give a reversal count with its size.** Report how many comparisons change leader and how many of those cost more
  than 5% (or 10%) extra, and say when the large ones come from one paper (advisor 2026-10-08).
- **When a headline has two defensible bases, report both**, as a range with what it depends on, each with its
  >5% count. Never report only the larger one (advisor 2026-10-12: "两个数字都要报…不是只报那个70").
- **Metal financing**: one sourced reference rate as the basis, with 0% and 12% per year as boundaries. A threshold
  found in one process configuration is not carried over to another (advisor 2026-10-20).
- **A change of temperature only is not a catalyst-ranking reversal.** Count catalyst changes; give the
  temperature observation one sentence ("plants usually run cooler than the laboratory optimum") (advisor
  2026-10-19, overriding the user's 10-08 split into two reversal kinds).
- **Industrial benchmark**: not a pass count alone ("32/64"). Give an itemised error table (each item's deviation,
  typical and largest), impose the deviations on the model component that produces them in both directions, and
  show whether the order holds (advisor 2026-10-19).
- **Compare each candidate only inside the fitted range of its own kinetics** (pressure, temperature). A result
  outside the range is a consistency check, not ranking evidence (advisor 2026-10-19; the 220-bar real-gas loop
  stays in the SI, user 2026-10-20).
- **After a model or kinetics change, scan the whole text for numbers of the old generation** (425 bar, "about
  200-fold") before freezing (advisor 2026-10-20).
- **Main results use printed values**; values read from plots enter only sensitivities, in both the methanol and
  the ammonia fields (advisor 2026-10-08; user confirmed for both fields).
- **Extraction accuracy** is reported by source type (table value, text value, derived, plot reading), each with its
  denominator. State whether the check was manual or AI-assisted, without naming the vendor model, and never claim
  that a curated database is 100% correct (user 2026-10-12 and 10-19, advisor 2026-10-20).
- **Every design choice has a one-sentence physical reason**, never "the number looks better" (advisor 2026-10-08,
  10-12).
- **A known bias in our favour is fixed before freezing**, not after (advisor 2026-09-05, the pressure-grid edge that
  favoured Fe).
- **No unfrozen number goes to the advisor or outside**, and during a verification round nothing new is added
  (advisor 2026-10-08).

## Reporting results across conditions

The user’s 2026-12-20 preference supersedes the 2026-10-24 guidance on robustness checks.

- The headline results, and every basis the advisor asked for, are reported with their real values even when they
  fall ("掉多少就报多少；站得住的 20% 比站不住的 40% 值钱", advisor 2026-10-08; both bases, 10-12).
- Preserve positive, negative, null, tied and anomalous outcomes, including additional robustness checks.
  State what changed, by how much, against which comparator and under what conditions. Keep observations,
  model estimates and hypotheses distinct. For each proposed explanation, identify a test that could distinguish
  it from alternatives.
- In catalyst comparisons, a retained leader shows where laboratory selection holds at plant scale. A change of
  leader identifies a condition under which the economic choice differs. For a tie, report the resolution of the
  comparison. When no second catalyst shares the conditions, describe the operating range covered and identify
  the missing matched comparison. Keep these outcomes separate in the counts.
- Explain a method’s advantage through the comparison it enables. For AI4SCI, reproducing costs at the published
  performance values tests the process calculation. Comparing catalyst choices at matched conditions tests how
  laboratory rankings translate to plant economics. Report both outcomes independently.

Never delete, alter or drop data, groups or comparisons to change a count. The repository keeps every result, and
the project's AGENTS.md forbids concealing a known contradictory outcome in its records.

## Writing process

- **Claude writes and rewrites the prose** (the advisor's 2026-10-08 "no AI writing" rule was waived by the user on
  2026-10-12), **as the last step**, after the analyses, figures and checks of the round are done (user 2026-10-12).
- **Before compressing to a word or reference limit, keep the full version** (a tag such as
  `manuscript-v8-full-2026-10-21`, or a copy), and keep removed references in the repository (user 2026-10-21/22).
- **Cloud or GPT review PRs that rewrite sentences are not merged.** Verify their facts and write them into
  Claude's own revision; merge audit tools only (user 2026-10-12).
- **Code and data for publication go to a new clean repository**, without AI co-author commits or handoff
  documents; the working repository stays as it is (user 2026-10-08).
- **LaTeX in Overleaf** (advisor 2026-11-09): references only in `references.bib` (`\bibliography{references}`,
  the SI shares it); prose one sentence per line; author details the advisor typed stay as typed; refresh before
  editing and never overwrite or conflict with the advisor's edits. Procedure: `references/overleaf-latex.md`.
- **Gold standard**: the user checks sampled values against the originals; Claude prepares the sample and the
  locations (advisor 2026-10-08). The user accepted the AI-assisted review of 2026-10-12 as the working basis, not
  as a signed independent audit.
