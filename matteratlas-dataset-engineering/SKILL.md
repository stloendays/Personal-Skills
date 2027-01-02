---
name: matteratlas-dataset-engineering
description: Build, enlarge, validate, version and publish reproducible scientific-computing datasets for chemistry, materials, semiconductor, fluid mechanics, process engineering and scientific machine learning. Use for original numerical database development, difficult benchmark design, clean data releases, dataset cards, executable notebooks and scholarly dissemination.
---

## Default visual standard

Use pure black (#000000) text on white (#FFFFFF) surfaces in all new or revised deliverables, including headings, body text, captions, table labels, links, footnotes, axes, tick labels, legends, and annotations. Use typographic hierarchy, spacing or underlining rather than gray or tinted text. Retain meaningful colored data marks, brand logos and small intentional accents; use explicitly requested exceptions only when necessary. Verify actual rendered text colors and backgrounds before delivery, including mobile views and exports where applicable.

# MatterAtlas Scientific Dataset Engineering

## Objective

Build scientific datasets that researchers can actually use for papers, scientific ML, inverse design and engineering comparisons. Prioritize **independent useful physical cases and meaningful difficulty** over the number of project names, CSV rows or merely interpolated points.

Keep the existing project and its scientific question. Increase its coverage and fidelity with versioned extensions before proposing a separate project. Where a project already has a solver and schema, reuse them unless a change is scientifically justified.

## Generate data, not just tables

1. Recover the existing project, original solver source, documented physical domain, latest private and public versions, and previous acceptance criteria. Identify duplicates before adding runs.
2. Select a substantive question and freeze the new condition IDs, physical parameters, reference method, quality thresholds and test splits before reading the new labels. Add both ordinary independent conditions for coverage and deliberately difficult conditions; avoid novelty-by-parameter-grid alone.
3. Run the real scientific solver (e.g. PySCF, RDKit, Cantera, OpenFOAM, FiPy, ASE, LAMMPS, OpenPNM, or a clearly identified independent numerical implementation). Record exact software/method versions, units, seeds, boundary conditions and model assumptions. Never label interpolation, resampling, copied values, analytic-only data or a retrospective evaluation as new native solves.
4. Validate against an independent numerical solution, analytical limit, conservation check, converged reference, or suitable experimental reference where actually available. Run reproducibility controls and preserve source provenance. Select domain-specific tolerances before acceptance, not convenient tolerances after observing results.
5. Grow the existing dataset with independently accepted rows, update its versioned manifest and provide the actual result, not just a plan.

For detailed challenge design and data schema, read [references/research-and-release.md](references/research-and-release.md).

## Quality gate: accepted data only

- A production data release, CSV/Parquet training table, preview, or demonstration Notebook contains only successfully computed, quality-validated scientific records. Exclude non-converged solves, numerical artifacts, missing/invalid outputs, failed validation, and explicitly rejected records.
- Remove failed-record payloads and failure/attempt logs from distributable data bundles; filter dependent coordinates, fields, energies, trajectories and other child tables through their accepted parent keys. Check foreign keys, uniqueness, required fields and units after the filtering. Never repair missing values by inventing them.
- **Distinguish computational failure from a valid negative scientific label.** A converged calculation certifying a phase is unstable, a target is unreachable, a network is disconnected, or a prediction is inaccurate is useful evidence. Keep it when the reference passed its quality gate, using an explicit label; do not treat a nonconverged solver as evidence of physical infeasibility.
- Count accepted independent physical conditions, accepted solver calls, correlated field samples, and repeated controls separately. Never count failed runs, related atoms/cells/time steps, or repeated controls as independent samples or claim an attempted run passed when it did not.
- Keep reproducibility and audit logs separate from the data product in the private research archive; exclude them from published datasets and train/test data. Preserve scientific provenance and historical versions. Do not silently alter a published DOI version: a changed data payload requires a new version with its own exact citation and checksums.

## Research difficulty

Choose a difficulty panel based on the scientific decision, not a generic regression score:

- unseen molecule families, elements, topologies, compositions or whole operating curves;
- multi-fidelity correction with higher-fidelity references, fixed model/selection budget and frozen holdouts;
- near phase boundaries, rare valid physical regimes, coupled perturbations, nonlinear transport and source shifts;
- inverse design with feasible/unreachable labels, uncertainty, conditional error and an independently checked reference;
- numerical thresholds, calibrated uncertainty, compute budget comparisons and decision loss (not just overall MAE).

Split by independent physical group, not correlated rows. Compare against a meaningful simple baseline and a physically informed or higher-fidelity alternative. Report the actual outcomes, including adverse evaluated model performance without passing unvalidated data as accepted.

## Reproducible deliverables

Provide a compact data-only accepted release: documented CSV/Parquet tables, stable primary and foreign keys, data dictionary, model scope, version, applicable license, file hashes and known reference sources. Separate original runnable code and actual scientific verification in the authorized private research package unless code publication is separately authorized.

Each dataset should have an executable starter Notebook. It must read the released data, verify the schema/counts, demonstrate an actual calculation or model with a grouped holdout when appropriate, render at least one meaningful scientific figure and cite the original data version. Execute all cells and inspect results before shipping; avoid placeholders, hidden private dependencies and artificial demo values. Prefer self-contained analysis using standard scientific libraries.

For research data intended for ML discovery, use standards-based metadata where useful and verify a clean-room scientific reproduction, not merely schema parsing. See [research-and-release.md](references/research-and-release.md#interoperability-and-clean-room-reproduction) for the Croissant, relational integrity and grouped benchmark checks.

## Brand, description and publication

Use attractive short names under a unified brand (e.g. MatterAtlasForma, MatterAtlasFlow); avoid keyword-heavy names with many hyphens. Keep scientific title, exact version and DOI explicit in metadata. Favor clear English data-card copy focused on what the data contain, how much verified data, applications, download and citation. Do not write repetitive disclaimers, speculative claims, defensive prose or promotional fluff. Use concise, positive, application-first public titles, subtitles and overview copy; emphasize scientific variables, scope, verified results and intended uses rather than repeatedly saying “simulated”, “computer-generated” or “not experimental.” Keep origin and the actual method accurately and easily accessible in the technical data card, source metadata or data dictionary, and retain mandatory platform classifications or material disclosures. Do not imply experimental measurement, industrial manufacturing or independent physical observations when the records are numerical. Keep release tables lean: include only meaningful scientific fields, units, stable IDs and essential provenance; do not add decorative metadata columns or duplicate values, but never remove fields needed for interpretation, source traceability, independent reproduction or integrity. Publish only supported facts.

Use a concise Related Datasets section with names and verified links to relevant primary repositories, not unrelated explanations or implied endorsement. Publish rights-cleared data under the selected license (e.g. CC BY 4.0) only when the user authorizes public release. Follow attribution requirements and provide the canonical versioned DOI/repository citation; do not add restrictions incompatible with the license. Never change historical DOI bytes or submit private materials.

Prefer a canonical Zenodo data release plus verified dataset mirrors on Kaggle and Hugging Face. For a new Kaggle dataset, use an accurately classified, genuinely observed or measured source if the release is intended to be free of the Synthetic tag. If Kaggle requires Synthetic classification for a generated dataset, defer the Kaggle release rather than omitting that classification; preserve truthful origin and source provenance everywhere. Recheck [Kaggle Community Guidelines](https://www.kaggle.com/community-guidelines) at publication time.

Before any Kaggle release or metadata maintenance, inventory the actual owner datasets and record the current Usability Score and Pending Actions. Complete all applicable real fields: accurate compact subtitle, subject-specific cover, source/method and DOI, meaningful file descriptions, actual column definitions and units, and update cadence only if supported by a real schedule. Save and reload to verify actual scores and remaining actions, compare data version/files/bytes/license/tags and source metadata with the previous recorded state. Aim for the highest honest score (9–10 where feasible); report before/after and specific platform blockers. Never fabricate metadata, modify a correct provenance label, or create unnecessary releases just to improve the score. Verified editor on Kaggle: Data Card → Edit Dataset Image → Browse Files → preview and save; Data Card → Data Explorer → actual CSV → Detail → Edit file description opens both file Markdown and per-column fields. Recheck identity, source header and units, then save and independently reload. A first annotated table may not trigger the gate; document additional existing real index/control CSVs as appropriate, never create dummy files. Update frequency offers discrete options only; leave Not specified without a genuine cadence. Audit score, tags, version, ID, source, title, description, license and payload size via official public readback. An observed 17-dataset batch improved to 8.82–9.41 without a new version, not a guaranteed formula. Keep existing URLs working during display renaming and independently verify visible links, version, files, visibility and license. Use the public version's exact accepted counts, not a larger unpublished internal total. Submit concise entries to relevant curated GitHub directories following their actual contribution rules. Do not conflate preparing a submission with its acceptance, or upload separate DOI duplicates unnecessarily. Keep compute and promotional work separate when the user requests parallel work.

Only take external actions within the user's authorization; do not acquire paid quota, use their personal computer or publish source code without permission when they have constrained those steps. Verify the completed state before reporting it. If blocked, retain a validated deliverable and explain the exact blocker, rather than creating duplicate drafts or repeatedly submitting.

## Final checklist

- Existing project expanded; real independent valid sample count and related record count reported separately.
- Frozen design, independent numerical checks, clean relational tables and full checksums verified.
- Data-only release, versioned citation and executed Notebook ready.
- Short name and clear application-first description.
- Private/public scope and individual licenses verified; external submission status described accurately.
