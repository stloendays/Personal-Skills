# Mandatory Personal CV Rules

## Source-of-truth precedence

When records conflict, use: latest explicit user correction -> current specifically scoped canonical GitHub record -> current global standards -> current master inventories/relationship graph -> Skill cache -> historical/archived files.

For education display, `50_CV数据库/PERSONAL_PROFILE.md` overrides legacy standalone GPA records. Current rule (2026-10-06): no undergraduate average, score or GPA appears on any CV; both 64/100 and 3.5/4.0 are retired.

## Content

- Tailor every CV to one target role; do not create a universal CV.
- One-page early-career CVs should use complementary evidence, not repeated variants of the same project.
- Use `Object -> Action -> Method -> Result` for experience/project bullets.
- State concrete objects: peach juice, PUR hot-melt adhesive, hydrogen plant, thin film, catalyst, dataset, device, etc.
- Maintain a document-level acronym registry across titles, bullets, Education, Technical Skills, publications and awards.
- Widely recognized, unambiguous abbreviations in the target field may appear directly when the intended reader will understand them. Expand uncommon, ambiguous, internal, role-specific or cross-domain acronyms at first visible use as `Full Term (ABC)`; use the acronym thereafter.
- When audience familiarity is uncertain, expand once. Avoid repeated full-term expansions and avoid mechanically expanding every standard technical abbreviation.
- Numbers must identify what they measure.
- When the user asks for a data-collection template or to quantify an experience, use `50_CV数据库/02_素材库/CV_METRIC_INTAKE_TEMPLATE.md` and present a compact grouped fill-in table/form (work scope, sample/batch scale, before/after KPIs, methods/tools, actions/validation); allow blank and partial answers.
- For percentage metrics, calculate and state percentage-point change separately from relative percentage change. For capability indices such as Cpk/Ppk, distinguish absolute index-point change from relative change.
- Record metric units, baseline/after values, sample sizes, batch counts, time windows and denominators when available; do not infer counts from percentages without a confirmed denominator.
- Do not fabricate values to fill space. User-confirmed values are acceptable and must remain internally labeled as such.
- Keep `code-backed`, `document-backed`, `user-confirmed`, and `user-confirmed-project` distinct.
- Project existence does not prove every planned method was implemented or every target metric was achieved.
- Never turn literature benchmarks, project targets, or planned workstreams into achieved personal results.
- Consult the project relationship graph before selecting overlapping/related entries.
- Never reuse one unchanged canonical bullet set across materially different role families; adapt emphasis while preserving facts and evidence boundaries.
- Education must remain in the upper part of the page and not be the final section.
- NUS M.Sc. by Research in Chemistry is current/active from Aug 2026; never write `incoming`.
- UNNC shows no average/GPA line; do not infer a degree classification.
- Use one role-appropriate undergraduate major label: `Chemical Engineering` or `Chemical and Environment Engineering`.
- General English CVs must include `Language: English (IELTS 7.0), Mandarin (Native)` (Chinese CVs: `普通话（母语）`) as a dedicated standalone line in Education.
- Use only verified formal module titles; normally show 3-6 relevant modules maximum.
- Display course titles only; omit internal module codes (e.g. `CHEE3030`, `CHEE3031`) unless the user explicitly requests them for a specific application.

## Voice

- CV bullets and lines never use the first person (`I`, `my`, `we`, `our`). Start with the action verb; write `the fuel-saving change was adopted`, not `my proposal was adopted` (user, 2026-12-22). First-person narrative paragraphs in evidence records are interview material and are not copied into a CV.

## Company internships

- Show every company internship on an internship/job CV whenever one page allows it: currently Lubrizol (Dec 2026 – Present), Ningbo Yinjun Technology (Jun – Aug 2026) and Shanghai Lianfeng Gas (Jun – Sep 2024) (user, 2026-12-22). To make room, shorten projects, publications and skills first; a company internship may shrink to one bullet but is not dropped.

## Excluded content

- Do not use the Tony Edge LLM Gateway / WebSocket runtime project on any CV, cover letter or application material, and do not suggest it in chat (user instruction 2026-10-06).

## Internship classification

- The UNNC Research Assistant role (Sep 2024 - Jun 2026) counts as an internship for section placement: list it under `INTERNSHIPS`, but display its English title exactly as `Research Assistant` (not `Research Assistant Internship`). Chinese title: 过程分析与智能传感科研实习. (Latest user correction 2026-11-27.)

## Header and contact links

- Do not display a personal location field (city/country) anywhere on an employment/internship CV unless the user explicitly requests it or a mandatory employer template requires it.
- When email and LinkedIn are included in the header/contact line, both must be actual clickable hyperlinks: email target `mailto:<email>`; LinkedIn target the full HTTPS profile URL. Keep visible link text concise and ATS-readable.
- Keep the header sequence compact: phone | email | LinkedIn | availability, without a city/country field.

## Titles and dates

- Use ` | ` as the title separator.
- Visible internship titles must use `Internship`, except the UNNC Research Assistant role, whose display title is exactly `Research Assistant` while it remains under `INTERNSHIPS`.
- Right-align dates consistently.
- Do not use the word `Selected` in the final CV.
- GitHub repository links may appear inside the relevant project entry (e.g., on the project title line) when they add evidence; do not put a GitHub URL in the header/contact line (user instruction 2026-10-21).

## Technical Skills

- Keep each skills line at one abstraction level.
- Do not list parent/child items as peers.
- Avoid `Python | pandas`, `Python | NumPy`, `DFT | VASP`, `CFD | ANSYS Fluent`.
- Prefer `DFT (VASP)`, `Molecular Dynamics (LAMMPS)`, `CFD (ANSYS Fluent)`, or split Methods/Software/Programming.
- Do not display TypeScript, Bash/Shell, or Git.
- Do not list Microsoft Excel as a skill or use it as a CV selling point; include it only if the user explicitly requests a role-specific exception.
- Programming/query languages available when relevant: Python, R, MATLAB, SQL, C/C++, JavaScript.
- Do not repeat the same skill in multiple categories.

## Publications / competitions / awards

- Every publication needs a concrete official or faithful shortened title.
- Every competition/award needs the competition name and Junbo's own project/topic/title.
- Add result/status and year.
- Never present `Submitted`, `Planning`, or participation as an award.
- Do not list only journal + authorship or only rank/result.
- **One line per publication and per award (user, 2026-12-22).** Publication: `**Paper title** | *Journal*, authorship` with the year right-aligned; a submitted paper adds `, submitted`. Award: `**Competition name** | Result: project title` with the year right-aligned. The paper or competition name is bold, the journal italic.
- The CES paper on CaSO4 carbothermal reduction is dated `2027` (vol. 338, Feb 2027 issue), although its DOI contains 2026 (user, 2026-12-27).
- State the paper's facts only: title, journal, authorship position, status, year. Do not add what Junbo did on the paper (wrote, edited, revised, curated, analysed) or a summary of its findings.
- If a line runs over, use a faithful shortened title first; never let the year collide with the text.

## Visual layout

- Exactly one A4 page unless the user explicitly requests an academic CV.
- Default English font: Times New Roman.
- Pure black visible text.
- Single-column, ATS-safe layout.
- Major section headings may have a full-width bottom rule.
- Individual Education/Internship/Research/Project/Publication/Award entries must **not** have horizontal separator lines beneath them.
- Do not add lines beneath bullets.
- Use typography and spacing, not ruled-card styling, to separate entries.
- Aim for a visually full page without a large blank lower third.
- Do not solve overflow mainly by shrinking body text. Remove redundancy first.
- **No visible body/informational text may be smaller than 10 pt.**
- **Entry title / organization / date rows must be 11 pt or larger.**
- Contact/location/availability lines must be 10 pt or larger.
- Descriptive body paragraphs and experience/research/project/internship bullets must use true justified alignment.
- Do not justify the name, positioning subtitle, contact line, section headings, title/date rows, compact Technical Skills lines, or short labels.
- Never shrink below the font floor to fit one page; remove or rewrite lower-priority content first.
- Keep every number on the same line as its unit and keep numeric ranges unbroken (e.g. `<30 s`, `18.5 nm`, `50-1000 ppm`): join number and unit with a non-breaking space (U+00A0) and use a non-breaking hyphen (U+2011) inside numeric ranges when building the DOCX.
- No orphan wraps: a wrapped paragraph, bullet, publication or award line must not end with a short tail (one word, a title fragment, or roughly under 30% of the text width) on its own line under a full line, e.g. a lone `Sensor`. Fix it by merging/combining with adjacent content, cutting or abbreviating words so the item fits on one line, or splitting it into two genuinely full lines or entries. Never fix it by shrinking text below the font floor. Run `60_Skills/junbo-cv-tailor/scripts/check_orphans.py <cv.pdf>` on the rendered PDF; it must report `orphans: 0` (user instruction 2026-10-06).

## Final QA

Check every final CV for:

- exactly one page
- no clipping/overlap
- balanced bottom whitespace
- consistent right-aligned dates
- only major sections have rules
- no entry-level separator lines
- ATS text extraction order
- recruiter comprehension in a 10-second scan
- no `Selected`
- no TypeScript
- no Git/Bash/Shell
- no GitHub URL in the header (project-entry links allowed)
- no unequal skill taxonomy
- no parent/child skill duplication
- no Excel skill or selling-point mention unless explicitly requested
- no internal coursework/module codes unless explicitly requested
- UNNC Research Assistant is titled `Research Assistant` while placed under `INTERNSHIPS`
- every technical acronym expanded exactly once at first visible use
- no duplicate full-term + acronym re-expansion later in the document
- no missing material/system/dataset object
- publication titles present
- competition names + Junbo's own project titles present
