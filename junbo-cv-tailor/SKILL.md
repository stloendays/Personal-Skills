---
name: junbo-cv-tailor
description: Create, revise, audit, and archive Junbo Tong's role-specific CVs/resumes using his GitHub evidence database and established personal formatting/content rules. Use for any request to tailor a CV to a job description or job URL, choose projects/skills for an application, update resume facts/dates/metrics, create DOCX/PDF resume artifacts, or record a prepared/submitted application. Especially suited to semiconductor/process/materials, chemical engineering, AI/ML/LLM, AI-for-science, scientific computing, and hybrid roles.
---

# Junbo CV Tailor

Build a truthful, one-page, role-specific CV from Junbo's evidence database. Optimize for recruiter comprehension first, role/JD evidence fit second, ATS compatibility third, and technical depth fourth.

## Workflow

1. **Resolve the target role.**
   - If the user provides a job URL, JR/job ID, or current job title, retrieve the current official job description before drafting.
   - Prefer the employer careers page. Use LinkedIn or other current sources only as supporting evidence.
   - Extract: role, domain, must-have skills, preferred skills, deliverables, seniority, location, internship duration/availability, and repeated keywords.
   - If the user provides only a broad direction, infer the most likely role family from context and say what positioning you are using.

2. **Retrieve canonical personal evidence.**
   - Prefer the connected GitHub repository `stloendays/Database` as the source of truth.
   - Read `DATABASE_ARCHITECTURE.md` for the repository authority hierarchy and update workflow.
   - Read the current global CV rules before producing a final artifact:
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
   - Read `50_CV数据库/JD_COMPETENCY_MAP_2026-10.md` and `50_CV数据库/HR_OPTIMIZED_BULLET_INDEX.md`; prefer each evidence file's `## HR-Optimized Resume Bullets (2026-10-19)` section as the first-draft bullets for the matching role family, then tailor to the JD. Never write "Do not claim" / "不可声称" lists or any negative-claim guard list (supervisor instruction 2026-10-21; see `50_CV数据库/README.md`).
   - For Catalyst Modeling Harness / Scientific Agent Harness Engineering roles, also read `50_CV数据库/HARNESS_ENGINEERING_CV_INTERVIEW_CORPUS.md` for bilingual role-specific bullets, pitches, STAR examples, interview answers and ATS keywords.
   - For Data Scientist, Data Analyst, BI, Industrial Data Scientist, Manufacturing Analytics, Applied ML / ML Engineer, Data Engineer or Industrial AI/Digitalization JDs, **always read `20_能力地图/Data Science and Industrial Analytics.md`** with the master inventory and current linked evidence before declaring any skill gaps. Surface SQL, pandas, scikit-learn, time-series analysis, Power BI, XGBoost, PyTorch, Docker, FastAPI and other JD-relevant capabilities with evidence classification. Prioritize data scale, analytical/modeling method, validation and impact; preserve formal role and actual research/industrial objects.
   - Load only the project/experience files relevant to the target role.
   - If the user has uploaded a current resume or source document in the conversation, inspect it too, but do not let an older resume override newer database facts.
   - Use `references/profile.md` and `references/retrieval-map.md` as compact caches only; never let them override newer GitHub evidence.
   - Resolve conflicts in this order: latest explicit user correction -> current specifically scoped canonical GitHub record -> current mandatory global standards -> current master inventories/relationship graph -> Skill caches -> historical CVs/archived files.
   - For education display, `PERSONAL_PROFILE.md` is authoritative over legacy standalone GPA files. Since 2026-10-06 no undergraduate average/GPA is shown on any CV.

3. **Classify and rank evidence.**
   - Distinguish `code-backed`, `document-backed`, `user-confirmed`, and `user-confirmed-project` evidence.
   - Project identity, implementation completion, and achieved metrics are separate evidence questions.
   - Never promote literature benchmarks, project targets, planned workstreams, or intended methods into achieved personal results.
   - Never invent an implementation detail, metric, instrument, software package, or result just because it appears in the JD.
   - Rank candidate entries by: direct JD relevance, evidence strength, uniqueness, quantified outcome, and recency.
   - Prefer complementary evidence that closes different JD gaps; do not fill one page with several projects that prove the same capability.
   - Consult `10_经历项目/00_索引/项目关系图谱.md` before project selection.
   - Use `contains/submodule_of`, `supports`, `parallel_to`, `methodologically_complements`, `overlaps_with`, `publication_of/output_of`, and `umbrella_cluster` as retrieval/de-duplication signals. Treat `potentially-overlaps` as an unverified review flag and `relationship-unresolved` as a review state, not as confirmed project relationships.
   - Treat parent projects and their submodules as one project family for overlap counting; do not present database-structured relationships as historical facts unless independently supported.

4. **Choose the narrative before writing bullets.**
   - Decide the 3-5 signals the recruiter should remember after 10 seconds.
   - Order sections so the strongest role-relevant evidence appears in the upper half of the page.
   - Keep Education in the upper part for early-career applications.
   - Do not use a generic universal CV.
   - The factual project record is fixed, but the CV narrative is role-dependent. Never reuse one canonical bullet set unchanged across materially different role families; adapt emphasis, ordering, technical depth, and truthful subtitle/positioning while preserving the real object, dates, implementation facts, metrics, ownership, conclusions, and evidence class.

5. **Write recruiter-readable bullets.**
   - Apply `Object -> Action -> Method -> Result`.
   - Name the real material, process, dataset, product, device, experiment, or engineering problem.
   - Maintain a document-level acronym registry across titles, bullets, Education, Technical Skills, publications and awards.
   - Widely recognized, unambiguous abbreviations in the target field may appear directly when the intended reader will understand them. Expand uncommon, ambiguous, internal, role-specific or cross-domain acronyms at first visible use as `Full Term (ABC)`; use the acronym thereafter.
   - When audience familiarity is uncertain, expand once. Avoid repeated full-term expansions and avoid mechanically expanding every standard technical abbreviation.
   - Make every number interpretable: state what it measures and include units/context.
   - Do not convert a concrete project into vague jargon to make it look more transferable. State the real object first, then the transferable skill.
   - Prefer 1-2 strong bullets per entry. Use 3 only for a uniquely central experience.

6. **Build Technical Skills with taxonomy discipline.**
   - Keep each line at one abstraction level.
   - Never flatten parent/child relationships as peers, e.g. `Python | pandas`, `DFT | VASP`, `CFD | ANSYS Fluent`.
   - Prefer hierarchical forms such as `DFT (VASP)`, `Molecular Dynamics (LAMMPS)`, `CFD (ANSYS Fluent)`, or split into `Programming`, `Methods`, `Scientific Software`, `Characterization`, etc.
   - Never display TypeScript, Git, or Bash/Shell. GitHub repository links are allowed only inside the relevant project entry, never in the header.
   - Programming/query languages available when relevant: Python, R, MATLAB, SQL, C/C++, JavaScript.
   - Do not list Microsoft Excel as a skill or CV selling point; include it only if the user explicitly requests a role-specific exception.

7. **Apply education display rules.**
   - NUS M.Sc. by Research in Chemistry is current/active from Aug 2026; never describe it as incoming.
   - Keep Education in the upper part of the page.
   - For UNNC, show no average/GPA line; do not infer a degree classification.
   - Choose one user-confirmed undergraduate major label according to the target role: `Chemical Engineering` or `Chemical and Environment Engineering`.
   - General English CVs must show `Language: English (IELTS 7.0), Mandarin (Native)` (Chinese CVs: `普通话（母语）`) as a dedicated standalone line in Education.
   - Use only verified formal module titles from `Master Coursework Inventory.md`; normally show 3-6 relevant modules maximum.
   - Display course titles only; omit internal module codes (e.g. `CHEE3030`, `CHEE3031`) unless the user explicitly requests them.
   - The UNNC Research Assistant role stays under `INTERNSHIPS` but its visible English title is exactly `Research Assistant`, not `Research Assistant Internship`.

8. **Apply publication/competition naming rules.**
   - Publications must include the real paper title or a faithful shortened title plus authorship/journal/year where useful.
   - Competitions/awards must include the competition name **and Junbo's own project/topic/title**, plus result/status and year.
   - Do not present a submission/planning record as an award.

9. **Apply visual rules.**
   - Default: exactly one A4 page, single column, ATS-safe, pure black, Times New Roman for English CVs.
   - No visible body/informational text may be below 10 pt; entry-title/organization/date rows must be 11 pt or larger; contact/availability text must be 10 pt or larger.
   - Right-align dates consistently.
   - Omit personal location (city/country) from the CV unless the user explicitly requests it or a mandatory employer template requires it.
   - When email and LinkedIn appear in the contact line, make both actual clickable hyperlinks: `mailto:<email>` and the full HTTPS LinkedIn profile URL; verify the targets in the generated DOCX/PDF.
   - Use true justified alignment for descriptive body paragraphs and experience/research/project/internship bullets; do not justify headings, title/date rows, contact lines, compact Technical Skills lines, or intentionally short labels.
   - Use ` | ` between role/project and organization.
   - Visible internship titles must use `Internship`, except the UNNC Research Assistant role, which remains under `INTERNSHIPS` but is titled exactly `Research Assistant`.
   - Only major section headings receive a horizontal rule.
   - Never place thin rules beneath individual projects, internships, education entries, publications, awards, or bullets.
   - Fill the page naturally with relevant evidence; do not leave a large empty lower third and do not fix overflow mainly by shrinking the font.
   - No orphan wraps (a lone word or short tail on the last line of a paragraph/bullet/publication/award). Merge, cut or split the content; verify with `scripts/check_orphans.py <cv.pdf>` until it reports `orphans: 0`.
   - Follow `references/cv-rules.md` for the exact personal rules.

10. **Create and verify artifacts when requested.**
   - For DOCX creation/editing, invoke the document skill and follow its rendering/QA workflow.
   - For PDF creation/editing, invoke the PDF skill and visually inspect the rendered page.
   - Run the full release gate in `references/release-gate.md` before presenting an artifact as final.
   - Verify: one page, no clipping, no overlap, all informational text >=10 pt, title/date rows >=11 pt, balanced whitespace, right-aligned dates, justified descriptive/bullet paragraphs, correct section-rule hierarchy, and clean ATS text extraction.
   - Run final checks for `Selected`, TypeScript, Git, Bash/Shell, Excel skill/selling-point mentions, module codes, the UNNC Research Assistant display title, GitHub URLs in the header, duplicated skills, unequal taxonomy, first-use acronym expansion, duplicate acronym re-expansion, missing project objects, education display, and publication/award naming.

11. **Update the application database.**
    - Save a role-specific record under `50_CV数据库/10_简历版本/` as `Prepared` when a final CV is produced.
    - Never mark an application `Applied` until the user explicitly confirms submission.
    - After explicit submission confirmation, archive the exact submitted CV under `50_CV数据库/20_申请记录/` and change the status to `Applied`.
    - Do not silently overwrite an already submitted version.

## Quantified Experience Data Intake / 经历量化数据采集

When the user asks for a fill-in template, a data-collection form, or help quantifying an experience, use the reusable template `50_CV数据库/CV_METRIC_INTAKE_TEMPLATE.md`.

- Present a compact, grouped fill-in table/form similar to the user's preferred format: **A. Work Scope**, **B. Work Scale**, **C. Before-and-After KPIs**, **D. Methods and Tools**, and **E. Actions / Validation**.
- Tailor fields to the specific experience instead of showing every possible field. Allow blanks and partial answers; do not require every field before proceeding.
- For each KPI, capture the metric name, unit, baseline, after/current value, measurement window, denominator and relevant specification/target where applicable.
- For production or laboratory work, ask for the relevant scale: product grades, samples, batches, production lines, tests or runs.
- Calculate both absolute and relative changes. For rates, report percentage-point change separately from relative percentage reduction/increase. For indices such as Cpk/Ppk, report index-point change and relative change separately.
- Keep before/after sample sizes and time windows distinct. Do not infer defect counts from a rate and an overall sample count unless the denominator is confirmed to be the same dataset.
- Distinguish measured outcomes from project targets, team-level KPIs, user-owned actions and user-confirmed results. Do not invent missing figures.
- When only partial data are supplied, update the canonical evidence with known values and leave the remaining fields available for later completion.

## Personal Evidence Rules

- Use the exact dates and quantified values in `references/profile.md` unless a newer database record or explicit user correction supersedes them.
- The Hydrogen Production Plant Final-Year Design is **one parent project**. PSA purification, Pd-gate MOSFET H2 sensing, TEA, and LCA are submodules, not four unrelated projects.
- TEA and LCA values listed in `references/profile.md` are user-confirmed final values as of 2026-09-06.
- LCA software remains unconfirmed unless the user later specifies SimaPro or openLCA.

## Output Style

For analysis requests, give a concise positioning recommendation, evidence ranking, and specific bullet/section suggestions.

For final CV requests, produce the artifact rather than only describing what it should contain. Keep chat commentary brief and include links to the final files.

For database-only updates, write the canonical evidence record and state exactly what changed.

## References

- `references/profile.md` — stable personal facts, dates, quantified evidence, and project hierarchy.
- `references/cv-rules.md` — mandatory wording, formatting, skills, awards, and QA rules.
- `references/retrieval-map.md` — GitHub paths and role-family evidence map.
- `references/release-gate.md` — mandatory evidence/JD/overlap/acronym/typography/artifact QA gate.
- `50_CV数据库/CV_METRIC_INTAKE_TEMPLATE.md` — reusable structured form for collecting quantified experience evidence.

## Deliverable format (user instruction 2026-10-06)

- Always produce the final CV as an editable Word (.docx) file, plus a PDF export used for one-page visual QA.
- Never show an undergraduate average/GPA. NUS M.Sc. end date: `Jun 2027` or `Dec 2027` chosen per target (internships default Dec 2027; full-time default Jun 2027); never Oct 2027 / Jun 2028.

## Academic internship selection

For a tailored CV, choose exactly one academic experience for the internships section: UNNC or NUS. Match evidenced tasks to the job description and select the closer fit. Keep both degrees in Education and both source records in the database. For Dow adhesive TS&D, select UNNC Research Assistant for SOPs, experimental records, chemical inventory and laboratory safety. Record Lubrizol’s confirmed start at month precision as December 2026; use `Dec 2026 – Present` while the role is current.
