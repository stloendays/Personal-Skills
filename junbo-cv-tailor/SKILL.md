---
name: junbo-cv-tailor
description: Create, revise, audit, and archive Junbo Tong's role-specific CVs/resumes using his GitHub evidence database and established personal formatting/content rules. Use for any request to tailor a CV to a job description or job URL, choose projects/skills for an application, update resume facts/dates/metrics, create DOCX/PDF resume artifacts, or record a prepared/submitted application. Especially suited to semiconductor/process/materials, chemical engineering, AI/ML/LLM, AI-for-science, scientific computing, and hybrid roles.
---

## Default visual standard

Use pure black (#000000) text on white (#FFFFFF) surfaces in all new or revised deliverables, including headings, body text, captions, table labels, links, footnotes, axes, tick labels, legends, and annotations. Use typographic hierarchy, spacing or underlining rather than gray or tinted text. Retain meaningful colored data marks, brand logos and small intentional accents; use explicitly requested exceptions only when necessary. Verify actual rendered text colors and backgrounds before delivery, including mobile views and exports where applicable.

# Junbo CV Tailor

Build a truthful, one-page, role-specific CV from Junbo's evidence database. Optimize for recruiter comprehension first, role/JD evidence fit second, ATS compatibility third, and technical depth fourth.

## Workflow

1. **Resolve the target role.**
   - If the user provides a job URL, JR/job ID, or current job title, retrieve the current official job description before drafting.
   - Prefer the employer careers page. Use LinkedIn or other current sources only as supporting evidence.
   - Extract: role, domain, must-have skills, preferred skills, deliverables, seniority, location, internship duration/availability, and repeated keywords.
   - If the user provides only a broad direction, infer the most likely role family from context and say what positioning you are using.
   - For an existing job family, start with the reusable content template in `50_CV数据库/05_岗位母版/README.md` and apply `COMPANY-PATCH.md`: map the official JD's hard gates, select three evidence signals, and change positioning, ordering, and one or two bullets as needed. For Chinese roles, `50_CV数据库/10_简历版本/Templates_CN/README.md` holds a one-page version of each of the nine templates; `05_岗位母版/CV-Match/` picks the closest one from a pasted JD. Reuse layout and current facts, never substitute a company name for actual tailoring. Use the current evidence and release gate; preserve previously submitted CVs.

2. **Retrieve canonical personal evidence.**
   - Prefer the connected GitHub repository `stloendays/Database` as the source of truth.
   - Read `DATABASE_ARCHITECTURE.md` for the repository authority hierarchy and update workflow.
   - Read the current global CV rules before producing a final artifact:
     - `50_CV数据库/README.md`
     - `50_CV数据库/PERSONAL_PROFILE.md`
     - `50_CV数据库/01_规则/CV_VISUAL_LAYOUT_STANDARD.md`
     - `50_CV数据库/01_规则/CV_DESCRIPTION_ALIGNMENT_STANDARD.md`
     - `50_CV数据库/01_规则/HR_READABILITY_STANDARD.md`
     - `50_CV数据库/01_规则/ROLE_DEPENDENT_PROJECT_POSITIONING_STANDARD.md`
     - `50_CV数据库/01_规则/ROLE_SPECIFIC_PROJECT_NARRATIVE_STANDARD.md`
     - `20_能力地图/Master Skill Inventory.md`
     - `20_能力地图/Master Coursework Inventory.md`
     - `10_经历项目/00_索引/项目关系图谱.md`
   - Read `50_CV数据库/02_素材库/JD_COMPETENCY_MAP_2026-10.md` and `50_CV数据库/02_素材库/HR_OPTIMIZED_BULLET_INDEX.md`; prefer each evidence file's `## HR-Optimized Resume Bullets (2026-10-19)` section as the first-draft bullets for the matching role family, then tailor to the JD. Never write "Do not claim" / "不可声称" lists or any negative-claim guard list (supervisor instruction 2026-10-21; see `50_CV数据库/README.md`).
   - For Catalyst Modeling Harness / Scientific Agent Harness Engineering roles, also read `50_CV数据库/02_素材库/HARNESS_ENGINEERING_CV_INTERVIEW_CORPUS.md` for bilingual role-specific bullets, pitches, STAR examples, interview answers and ATS keywords.
   - For Data Scientist, Data Analyst, BI, Industrial Data Scientist, Manufacturing Analytics, Applied ML / ML Engineer, Data Engineer or Industrial AI/Digitalization JDs, **always read `20_能力地图/Data Science and Industrial Analytics.md`** with the master inventory and current linked evidence before declaring any skill gaps. Surface SQL, pandas, scikit-learn, time-series analysis, Power BI, XGBoost, PyTorch, Docker, FastAPI and other JD-relevant capabilities with evidence classification. Prioritize data scale, analytical/modeling method, validation and impact; preserve formal role and actual research/industrial objects.
   - Screen the complete experience coverage index (`50_CV数据库/05_岗位母版/EVIDENCE-COVERAGE.md`) and project graph before narrowing. Then load only relevant canonical project/experience files. Existing default bullets are not the candidate universe.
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
   - Apply `Object -> Action -> Method -> Result`. Start from the corresponding canonical CV Database HR-optimized bullet, not generic job-description prose. Write confidently with specific ownership verbs (e.g. built, evaluated, led, identified) and the best supported result. Keep comparisons, estimates, simulation, and plant outcomes distinct; do not convert team results into sole personal impact.
   - Name the real material, process, dataset, product, device, experiment, or engineering problem.
   - No first person (`I`, `my`, `we`) in bullets; evidence records' narrative paragraphs are not CV text.
   - Maintain a document-level acronym registry across titles, bullets, Education, Technical Skills, publications and awards.
   - Widely recognized, unambiguous abbreviations in the target field may appear directly when the intended reader will understand them. Expand uncommon, ambiguous, internal, role-specific or cross-domain acronyms at first visible use as `Full Term (ABC)`; use the acronym thereafter.
   - When audience familiarity is uncertain, expand once. Avoid repeated full-term expansions and avoid mechanically expanding every standard technical abbreviation.
   - Make every number interpretable: state what it measures and include units/context.
   - Do not convert a concrete project into vague jargon to make it look more transferable. State the real object first, then the transferable skill.
   - Prefer 1-2 strong bullets per entry. Use 3 only for a uniquely central experience.

6. **Build Technical Skills with taxonomy discipline.**
   - If both Aspen Plus and Aspen HYSYS appear in the visible Skills section, list them once under the same software family: `Aspen（Plus／HYSYS）` in Chinese or `Aspen (Plus / HYSYS)` in English. Do not repeat them as two peer entries. In experience or projects, keep the exact product that was actually used; if only one is relevant in Skills, name that product directly.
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
   - Publications must include the real paper title or a faithful shortened title plus journal, authorship and year.
   - Competitions/awards must include the competition name **and Junbo's own project/topic/title**, plus result/status and year.
   - One line each: `**Paper title** | *Journal*, authorship` and `**Competition** | Result: project`, year right-aligned. No sentence on what Junbo did for the paper; state the paper's facts only (user, 2026-12-22).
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
   - Start from the newest rules-compliant `build.py` listed in `50_CV数据库/10_简历版本/README.md` (currently `PG_Regulatory_Intern_2026-12`); name outputs `CV.docx` / `CV.pdf`; run `50_CV数据库/tools/docx_release.py` for the page, orphan, keyword and written-rule checks (`scripts/check_cv.py`; every `FAIL` is release-blocking unless the user waived that rule for this application), then `50_CV数据库/tools/version_index.py` to refresh the index.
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

When the user asks for a fill-in template, a data-collection form, or help quantifying an experience, use the reusable template `50_CV数据库/02_素材库/CV_METRIC_INTAKE_TEMPLATE.md`.

- Present a compact, grouped fill-in table/form similar to the user's preferred format: **A. Work Scope**, **B. Work Scale**, **C. Before-and-After KPIs**, **D. Methods and Tools**, and **E. Actions / Validation**.
- Tailor fields to the specific experience instead of showing every possible field. Allow blanks and partial answers; do not require every field before proceeding.
- For each KPI, capture the metric name, unit, baseline, after/current value, measurement window, denominator and relevant specification/target where applicable.
- For production or laboratory work, ask for the relevant scale: product grades, samples, batches, production lines, tests or runs.
- Calculate both absolute and relative changes. For rates, report percentage-point change separately from relative percentage reduction/increase. For indices such as Cpk/Ppk, report index-point change and relative change separately.
- Keep before/after sample sizes and time windows distinct. Do not infer defect counts from a rate and an overall sample count unless the denominator is confirmed to be the same dataset.
- Distinguish measured outcomes from project targets, team-level KPIs, user-owned actions and user-confirmed results. Do not invent missing figures.
- When only partial data are supplied, update the canonical evidence with known values and leave the remaining fields available for later completion.

## Guided Experience Recall / 逐层追问式经历补充（2026-12-22）

Use this workflow whenever Junbo wants to reconstruct an internship, research, laboratory, manufacturing or engineering case, especially when he remembers the phenomenon but not the exact details. Treat this as an interviewer-led conversation, not a questionnaire dump. The separate grouped metric-intake form remains available when he explicitly requests a fillable table.

1. **Read the current evidence and establish the project background first.** Find the canonical record and relevant prior discussion; start with the next consequential unknown. Ask why the work began, e.g. new-line commissioning or production ramp-up, first scale-up, new product introduction, customer quality complaint, process upset, baseline optimization, or an academic research question. Determine the actual situation before asking the technical diagnosis: new versus mature line, project stage, business/quality risk, what changed, and who requested the work. Distinguish observed circumstances from inferred causes. Work through one real case at a time; confirmed details should not be asked again.
2. **Identify the object.** Ask for exact public/authorised product grade, trade name, material/chemistry, equipment or production line, experiment or processing stage, intended application, and predecessor/successor grade pair where relevant. If the exact grade is not remembered, use the verified product family and mark the grade pending.
3. **Reconstruct the abnormality.** Ask for the actual test or process variable, name, units, instrument, direction of deviation, target/specification, before/after values, batch/sample scale and when the abnormality occurred (e.g. lab versus pilot/production, startup, changeover, steady-state). Ask one of these questions per turn, prioritising what most narrows the case.
4. **Provide realistic recall cues.** Explain several technically plausible alternatives using actual equipment and process conditions (e.g. residence time, feed and mixing, temperature, viscosity, humidity, pressure, shear, materials, test preparation). Use public primary technical sources when needed, and label illustrative numbers or options as examples. Link each alternative to the expected phenomenon, discriminating observation and why it matters. Keep questions open to corrections: offer short selectable answers, including “其他/还记不清”, and allow free-form replies.
5. **Separate root cause from mechanism.** Ask what the team actually found, how (QC, repeat measurement, trend, batch records, control or comparison), what factor or condition triggered it, and whether the cause was confirmed or still a hypothesis. An assistant's suggested explanation is a teaching cue; only the user's confirmed details or independently verified evidence enter the actual history.
6. **Ask what actually changed.** Drill down from general improvement to equipment/process step and concrete intervention, e.g. extended purge/transition segregation, mixing or premixing time, feed order, speed/temperature, filtration, control logic, inspection or test method. Record the actual changed parameter, direction, before/after values and approved conditions only as known. Distinguish upstream prevention, intermediate controls and downstream defect removal; a proposed solution is not an installed solution.
7. **Ask how it was verified and the result.** Capture measured/observed direction, achieved versus target or still optimising, repeated samples/batches, scope, test methods, before/after denominator, and any trade-offs (scrap, downtime, throughput, energy, quality). Stage-level improvement counts even when the final target has not yet been achieved. Do not press for invented precision or supply leading false memories.
8. **Identify Junbo's individual contribution.** Ask separately: what he inspected, sampled, tested, calculated, modelled, proposed, implemented, verified or delivered. Distinguish his own action from the team's intervention and outcome. For external interview/CV wording, include only authorised details; omit proprietary recipes, internal batch/customer information and sensitive setting values unless disclosure is confirmed.
9. **Save incrementally and reuse.** After a meaningful confirmed detail or coherent case, update the canonical experience record in `10_经历项目/` and refresh the bilingual interview case. Include an evidence-labeled factual summary, a 30–60 second Chinese and English answer, STAR, the specific object/grade, actual engineering conditions, intervention and validation, plus realistic technical follow-up Q&A. Keep open fields available for later; avoid duplicate project entries. Maintain the corresponding Notion learning note when the user expects concept synchronization. For completed or partly completed outcomes, retain exact status rather than embellishing. Ask the next single question rather than restarting the interview.

### Numerical recall cues / 改善数据参考范围

Apply the same one-question-at-a-time approach to all internship, research, coursework and engineering projects. When Junbo cannot recall an improvement value or operating parameter, first identify the actual metric, unit, measurement conditions, denominator and work scope. Then give a broad, relevant reference range (e.g. comparable publicly documented equipment, test, literature benchmark or explicitly fictional worked example), preferably supported by primary or manufacturer sources. Explain why that range can differ with the actual material, equipment, scale and method. Ask what he independently remembers of the baseline, changed value, achieved result or target, one at a time; allow an approximate recalled range or “记不清”. A public reference range is a memory aid, not a default CV value. If the user's subsequent answer coincides with the suggested range after they said they forgot, explicitly check whether it is an actual recollection, an approximation, or a teaching example before storing it as user-confirmed. Save exact values only to the precision confirmed; preserve approximate values as approximate, and label whether document-backed, recollected or illustrative. Calculate absolute/relative change only when the relevant pair and denominator are comparable. Keep unconfirmed ranges in learning/reference notes rather than inventing a personal outcome. Use confident qualitative language where actual figures remain unknown.

**Example path (TPU):** identify predecessor/successor grade and optical application → yellow/black specks or MFI abnormality → when/how measured → directional result → possible causes explained using real process equipment → user-confirmed cause → actual change in purge or mixing → QC retest and stage-level improvement → personal role → bilingual interview narrative. Do not assume the two cases concern the same product or that a suggested cause is established.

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
- `50_CV数据库/02_素材库/CV_METRIC_INTAKE_TEMPLATE.md` — reusable structured form for collecting quantified experience evidence.

## Deliverable format (user instruction 2026-10-06)

- Always produce the final CV as an editable Word (.docx) file, plus a PDF export used for one-page visual QA.
- Never show an undergraduate average/GPA. Use the current, source-backed academic estimate regardless of job family. The 2026-12-17 general CV displays an expected Dec 2027; verify current evidence for a new render. Record candidate availability and employer required start separately; a graduation window does not authorize changing the candidate date. For precise end or conferral dates, resolve conflicting records before submitting. Do not rewrite existing CV snapshots.

## Academic internship selection

Show all three company internships (Lubrizol, Yinjun, Lianfeng) whenever one page allows; cut projects first (user, 2026-12-22).

For a tailored CV, choose exactly one academic experience for the internships section: UNNC or NUS. Match evidenced tasks to the job description and select the closer fit. Keep both degrees in Education and both source records in the database. For Dow adhesive TS&D, select UNNC Research Assistant for SOPs, experimental records, chemical inventory and laboratory safety. Record Lubrizol’s confirmed start at month precision as December 2026; use `Dec 2026 – Present` while the role is current.
