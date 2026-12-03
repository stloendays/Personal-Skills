# Mandatory Personal CV Rules

## Source-of-truth precedence

When records conflict, use: latest explicit user correction -> current specifically scoped canonical GitHub record -> current global standards -> current master inventories/relationship graph -> skill cache -> historical/archived files.

For education display, `50_CV.../PERSONAL_PROFILE.md` is authoritative over legacy standalone GPA files. Current undergraduate result is `Overall Average: 64/100`; do not use or infer a 4.0 GPA unless a newer explicit correction provides one.

## Content and evidence

- Tailor every CV to one target role; do not create a universal CV.
- Use complementary evidence, not repeated variants of the same project.
- Consult the project relationship graph to detect parent/submodule, overlap, support, parallel, and output relationships.
- Use `Object -> Action -> Method -> Result` for experience/project bullets.
- State concrete objects: peach juice, polyurethane reactive hot-melt adhesive, hydrogen plant, Rh/CeO2 interface, thin film, water-treatment train, dataset, device, etc.
- Numbers must identify what they measure and include units/context.
- Do not fabricate values to fill space.
- Keep `code-backed`, `document-backed`, `user-confirmed`, and `user-confirmed-project` distinct.
- Project existence does not prove every planned method was implemented or every target metric was achieved.
- Never turn literature benchmarks, planned workstreams, or project targets into achieved personal results.

## Role-dependent narrative

- Keep facts fixed while adapting emphasis to the target company, industry, and role.
- Never reuse an unchanged canonical bullet set across materially different role families.
- Change which problem appears first, which methods/results are foregrounded, bullet order, and technical depth only when truthful.
- Preserve the real object/material/system, dates, ownership, implementation facts, metrics, scientific conclusions, and evidence class.

## Acronyms - audience-aware brevity rule

- Do not mechanically expand every technical acronym.
- Widely recognized, unambiguous abbreviations may appear directly when standard for the target field and clear from context. Typical examples include `RMSE`, `MAE`, `XRD`, `XPS`, `SEM`, `TEM`, and `AFM` in relevant technical CVs.
- Expand uncommon, ambiguous, internal, role-specific, or cross-domain acronyms once at their first visible occurrence as `Full Term (ABC)`; later occurrences should use `ABC` only.
- Apply this judgment across project titles, bullets, Education supporting text, Technical Skills, publications, and awards.
- Calibrate to the likely reader: specialist roles can tolerate more standard abbreviations; general-HR or cross-domain CVs should expand terms when doing so materially improves comprehension.
- Never repeat a full expansion after it has already appeared, and never add a full term when it only makes a standard abbreviation longer without clarifying meaning.
- Ordinary units and universally understood conventions remain abbreviated.

## Education

- NUS M.Sc. by Research in Chemistry: Aug 2026-Jun 2028, current/active; never write `incoming`.
- Keep Education in the upper part of the page and not as the final section.
- UNNC undergraduate result: `Overall Average: 64/100` by default unless explicitly omitted.
- Do not convert 64/100 into a 4.0 GPA and do not infer a degree classification.
- Allowed role-specific undergraduate major labels: `Chemical Engineering` or `Chemical and Environment Engineering`; show only one in a given CV.
- General English CVs must include `Language: English (IELTS 7.0), Mandarin (Professional)` as a dedicated standalone Education line.
- Language must not be merged into the degree row, average line, coursework, or another metadata sentence.
- Use only verified formal course titles from Master Coursework Inventory; normally show 3-6 relevant modules maximum.

## Titles and dates

- Use ` | ` as the title separator.
- Visible internship titles must use `Internship`.
- Right-align dates consistently.
- Do not use the word `Selected` in the final CV.
- Do not display GitHub repository URLs.

## Technical Skills

- Keep each skills line at one abstraction level.
- Do not list parent/child items as peers.
- Avoid `Python | pandas`, `DFT | VASP`, and `CFD | ANSYS Fluent`.
- Prefer explicit hierarchy such as `DFT (VASP)`, `Molecular Dynamics (LAMMPS)`, or `CFD (ANSYS Fluent)` after the acronym has already been expanded; otherwise obey the first-use expansion rule.
- Separate Programming, Methods, Scientific Software, Characterization, and Libraries/Frameworks when needed.
- Do not display TypeScript, Bash/Shell, or Git.
- Programming/query languages available when relevant: Python, R, MATLAB, SQL, C/C++, JavaScript.
- Do not repeat the same skill in multiple categories.

## Publications / competitions / awards

- Every publication needs a concrete official or faithful shortened title.
- Every competition/award needs the competition name and Junbo's own project/topic/title.
- Add result/status and year.
- Never present `Submitted`, `Planning`, or participation as an award.
- Do not list only journal + authorship or only rank/result.

## Visual layout

- Exactly one A4 page unless the user explicitly requests an academic CV.
- Default English font: Times New Roman.
- Pure black visible text; single-column ATS-safe layout.
- No visible body or informational text may be smaller than 10 pt.
- Entry title / organization / date rows must be 11 pt or larger.
- Contact/location/availability lines must be 10 pt or larger.
- Descriptive body paragraphs and experience/research/project/internship bullets must use true justified alignment.
- Do not justify the name, positioning subtitle, contact line, section headings, title/date rows, dates, compact Technical Skills lines, or intentionally short labels.
- Only major section headings may have a full-width bottom rule.
- Individual entries and bullets must not have separator lines beneath them.
- Aim for a visually full page without a large blank lower third.
- Do not solve overflow by shrinking below the font floor. Remove redundancy, consolidate skills, shorten lower-value bullets, or tighten non-font spacing first.

## Final QA

Use `release-gate.md`. A CV is not final merely because it fits one page.
