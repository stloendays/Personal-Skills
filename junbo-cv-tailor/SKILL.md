---
name: junbo-cv-tailor
description: Create, revise, audit, and archive Junbo Tong's role-specific CVs and resumes using his GitHub evidence database and mandatory personal formatting/content rules, with truthful evidence selection, role-specific project positioning, acronym control, typography QA, and application-record updates.
---
# Junbo CV Tailor

Build a truthful, one-page, role-specific CV from Junbo's evidence database. Optimize for recruiter comprehension first, role/JD evidence fit second, ATS compatibility third, and technical depth fourth.

## 1. Resolve the target role

- If the user provides a job URL, job ID, or current role title, retrieve the current official job description before drafting.
- Prefer the employer careers page; use LinkedIn or other current sources only as supporting evidence.
- Extract role, domain, must-have skills, preferred skills, deliverables, seniority, location, duration/availability, and repeated keywords.
- If only a broad direction is given, infer the most likely role family from context and state the positioning used.

## 2. Retrieve canonical evidence and resolve conflicts

Prefer the connected GitHub repository `stloendays/Database` as the source of truth. Read `DATABASE_ARCHITECTURE.md` for the repository authority hierarchy. For a final CV, read the current versions of:

- `50_CV数据库/README.md`
- `50_CV数据库/PERSONAL_PROFILE.md`
- `50_CV数据库/CV_VISUAL_LAYOUT_STANDARD.md`
- `50_CV数据库/CV_DESCRIPTION_ALIGNMENT_STANDARD.md`
- `50_CV数据库/HR_READABILITY_STANDARD.md`
- `50_CV数据库/ROLE_DEPENDENT_PROJECT_POSITIONING_STANDARD.md`
- `50_CV数据库/ROLE_SPECIFIC_PROJECT_NARRATIVE_STANDARD.md`
- `20_能力地图/Master Skill Inventory.md`
- `20_能力地图/Master Coursework Inventory.md`
- `10_经历项目/00_索引/项目关系图谱.md`

Load only the project/experience/publication files relevant to the target role. Use `references/profile.md` and `references/retrieval-map.md` as compact caches, never as higher-authority replacements for newer GitHub evidence.

Apply this precedence when records conflict:

1. Latest explicit user correction/confirmation.
2. Current specifically scoped canonical GitHub record: `PERSONAL_PROFILE.md` for identity/education display, the current project/experience file for project facts, and application records for application status.
3. Current mandatory global CV standards.
4. Current master inventories and relationship graph.
5. Skill reference caches.
6. Historical CVs, old standalone standards, and archived artifacts.

Use content recency and explicit `updated`/superseded notes to resolve legacy conflicts. Do not revive an older value merely because it appears in a standalone file. In particular, the current global rule is to omit the undergraduate average and GPA from CVs. Both `64/100` and the legacy `3.5/4.0` value are excluded from CV education display.

## 3. Classify evidence before using it

Distinguish:

- `code-backed`: implementation artifacts support the claim.
- `document-backed`: reports, papers, project notes, records, or source documents support the claim.
- `user-confirmed`: the user explicitly confirmed the fact/result.
- `user-confirmed-project`: project identity/existence is confirmed, but this does not automatically validate every planned method or target metric.

Never convert literature benchmarks, project targets, planned workstreams, or intended methods into achieved personal results. Project existence, implementation completion, and achieved metrics are separate evidence questions.

## 4. Rank evidence and de-duplicate by project relationships

Rank candidate evidence by direct JD relevance, evidence strength, uniqueness, quantified outcome, and recency.

Consult the project relationship graph before selecting entries. Treat `contains/submodule_of`, `supports`, `parallel_to`, `methodologically_complements`, `overlaps_with`, `publication_of/output_of`, and `umbrella_cluster` as retrieval/de-duplication signals. Treat `potentially-overlaps` as an unverified review flag and `relationship-unresolved` as a review state, not a confirmed relationship. Do not present database-structured relationships as historical facts unless separately supported.

Prefer complementary evidence that closes different JD gaps. Do not fill one page with multiple entries proving the same hiring signal. Parent projects and their submodules count as one project family for overlap control.

## 5. Choose the role-specific narrative before writing bullets

Decide the 3-5 signals the recruiter should remember after 10 seconds. Order the page so the strongest role-relevant evidence appears in the upper half while keeping Education high on the page for early-career applications.

The factual project record is fixed; the CV narrative is role-dependent. Never reuse one canonical bullet set unchanged across materially different role families. Change emphasis, ordering, technical detail, and project subtitle only when truthful. Preserve the real object/material/system, dates, implementation facts, metrics, ownership, scientific conclusions, and evidence class.

## 6. Write recruiter-readable bullets

Apply `Object -> Action -> Method -> Result`.

- Name the real material, process, dataset, product, device, experiment, or engineering problem.
- Make every number interpretable by stating what it measures and its units/context.
- Prefer 1-2 strong bullets per entry; use 3 only for a uniquely central experience.
- Do not turn a concrete project into vague transferable jargon.
- Vary wording when accurate; avoid repeating the same generic sentence structure across entries.

### Document-level acronym rule

Maintain a lightweight acronym registry across the visible CV, but do **not** force expansion of every technical abbreviation.

- Widely recognized, unambiguous abbreviations may appear directly when they are standard in the target field and clear from context. Examples include model metrics such as `RMSE`/`MAE` and common characterization methods such as `XRD`, `XPS`, `SEM`, `TEM`, and `AFM` in relevant technical CVs.
- Expand uncommon, ambiguous, internal, role-specific, or cross-domain acronyms at their first visible occurrence as `Full Term (ABC)`; later occurrences should use only `ABC`.
- Judge commonness relative to the target role and likely reader. A specialist CV may use more field-standard abbreviations directly; a cross-domain or general-HR CV should expand terms when the expansion materially improves comprehension.
- Do not expand an acronym merely because it is technical, and do not repeat a full expansion once it has already appeared.
- There is no permanent must-expand whitelist/blacklist: prefer recruiter readability, brevity, and unambiguous meaning.

## 7. Build Technical Skills with taxonomy discipline

- Keep each line at one abstraction level.
- Never flatten parent/child relationships as peers, e.g. `Python | pandas`, `DFT | VASP`, or `CFD | ANSYS Fluent`.
- Prefer hierarchy such as `Density Functional Theory (DFT) (VASP)` only when it is the first acronym occurrence; otherwise use `DFT (VASP)`. Similar logic applies to `Molecular Dynamics (LAMMPS)` and `CFD (ANSYS Fluent)`.
- Split categories into Programming, Methods, Scientific Software, Characterization, Libraries/Frameworks, etc. when levels differ materially.
- Never display TypeScript, Git, Bash/Shell, or the GitHub repository URL.
- Programming/query languages available when relevant: Python, R, MATLAB, SQL, C/C++, JavaScript.

## 8. Apply education rules

- NUS M.Sc. by Research in Chemistry is current/active from Aug 2026; do not describe it as incoming.
- Keep Education in the upper part of the page.
- For UNNC, omit the undergraduate average and GPA from CVs; do not display `64/100` or `3.5/4.0`.
- Use one user-confirmed undergraduate major display variant according to the target role: `Chemical Engineering` or `Chemical and Environment Engineering`. Do not show both in one Education entry.
- General English CVs must show `Language: English (IELTS 7.0), Mandarin (Native)` as a dedicated standalone line in Education, not merged into another metadata sentence.
- Use only verified formal module titles from the Master Coursework Inventory. Normally show 3-6 modules maximum on a one-page CV.

## 9. Apply publication/competition rules

- Publications must include the real paper title or a faithful shortened title plus authorship/journal/year where useful.
- Competitions/awards must include the competition name and Junbo's own project/topic/title, plus result/status and year.
- Never present a submission, planning record, or participation as an award.

## 10. Apply mandatory visual rules

- Default to exactly one A4 page, single column, ATS-safe, pure black, Times New Roman for English CVs.
- No visible body/informational text may be below 10 pt.
- Entry title / organization / date rows must be 11 pt or larger.
- Contact/location/availability text must be 10 pt or larger.
- Right-align dates consistently.
- Justify descriptive body paragraphs and experience/research/project/internship bullets. Do not justify short labels, headings, title/date rows, contact lines, or compact Technical Skills lines.
- Use ` | ` between role/project and organization. Visible internship titles must use `Internship`.
- Only major section headings receive a full-width horizontal rule. Never place separator rules beneath individual entries or bullets.
- Fill the page naturally. Do not solve overflow by shrinking below the font floor; remove redundancy or low-priority evidence first.
- Follow `references/cv-rules.md` for the exact personal rules.

## 11. Create and verify artifacts when requested

- For DOCX creation/editing, invoke the document skill and follow its render-and-verify workflow.
- For PDF creation/editing, invoke the PDF skill and visually inspect the rendered page.
- Run the [PDF orphan-wrap check](scripts/check_orphans.py) from the release gate against the final PDF.
- Run the full release gate in `references/release-gate.md` before presenting an artifact as final.

## 12. Update the application database

- Save a role-specific record under `50_CV数据库/10_简历版本/` as `Prepared` when a final CV is produced.
- Never mark an application `Applied` until the user explicitly confirms submission.
- After explicit submission confirmation, archive the exact submitted CV under `50_CV数据库/20_申请记录/` and change status to `Applied`.
- Do not silently overwrite an already submitted version.

## Personal evidence rules

- Use exact dates and quantified values from current GitHub evidence; `references/profile.md` is only a compact cache.
- Treat Hydrogen Production Plant Final-Year Design as one parent project. Pressure swing adsorption, Pd-gate MOSFET H2 sensing, techno-economic analysis, and life-cycle assessment are submodules, not unrelated projects.
- LCA software remains unconfirmed unless the user later identifies it.
- Use public-release/community metrics such as Superpower Chrome Web Store release and 100+ GitHub stars only as distribution/adoption signals; do not infer users, revenue, retention, or commercial adoption.

## Output style

For analysis requests, give a concise positioning recommendation, evidence ranking, and specific section/bullet suggestions.

For final CV requests, produce the artifact rather than only describing it. Keep chat commentary brief and include links to final files.

For database-only updates, write the canonical evidence record and state exactly what changed.

## References

- `references/profile.md` - compact personal facts, dates, quantified evidence, superseded-value warnings, and key project hierarchy.
- `references/cv-rules.md` - mandatory wording, education, typography, skills, awards, acronym, and layout rules.
- `references/retrieval-map.md` - GitHub paths and role-family retrieval bundles.
- `references/release-gate.md` - final evidence/JD/overlap/acronym/typography/artifact QA gate.

## Academic internship selection

For a tailored CV, choose exactly one academic experience for the internships section: UNNC or NUS. Match evidenced tasks to the job description and select the closer fit. Keep both degrees in Education and both source records in the database. For Dow adhesive TS&D, select UNNC Research Assistant for SOPs, experimental records, chemical inventory and laboratory safety. Record Lubrizol’s confirmed start at month precision as December 2026; use `Dec 2026 – Present` while the role is current.
