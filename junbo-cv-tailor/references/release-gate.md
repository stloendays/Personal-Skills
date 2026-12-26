# CV Release Gate

Run every gate before calling a CV final. If any gate fails, revise before delivery.

Start with `python scripts/check_cv.py <CV.docx>`. It checks the mechanical rules below: banned words and skills, first person, GPA, module codes, header links and location, font floor, company internships, language line and repeated opening verbs. The evidence, JD, overlap and 10-second gates still need reading.

## Evidence gate
- Trace every date, metric, method, instrument, software package, publication status, and result to current evidence.
- Keep code-backed, document-backed, user-confirmed, and user-confirmed-project distinct internally.
- Do not promote literature benchmarks, targets, intended methods, or planned workstreams into achieved results.
- When cache and GitHub conflict, the current canonical GitHub record wins.

## JD gate
- Every visible project/experience must prove at least one important hiring signal for this specific role.
- Put the strongest role-relevant signals in the upper half of the page.
- Rewrite repeated projects for the target role; do not copy one unchanged bullet set across materially different industries.

## Overlap gate
- Consult the project relationship graph.
- Do not double-count parent/submodule entries.
- Avoid giving two overlaps_with projects full-size space to prove the same capability.
- Keep only entries that add a distinct hiring signal.
- Use supports and methodologically_complements pairings when they broaden evidence rather than duplicate it.

## Acronym gate
- Scan the full document in visible reading order.
- Widely recognized, unambiguous abbreviations in the target field may appear directly when the intended reader will understand them.
- Expand uncommon, ambiguous, internal, role-specific or cross-domain acronyms at first visible use as Full Term (ABC); use the acronym thereafter.
- When audience familiarity is uncertain, expand once. Remove duplicate expansions and apply the same decision consistently across the document.

## Education gate
- NUS is current/active, not incoming.
- UNNC shows no average/GPA line (release-blocking if present).
- No invented or legacy 4.0 GPA is shown.
- Use exactly one role-appropriate undergraduate major label.
- Language: English (IELTS 7.0), Mandarin (Native) appears as its own line in a general English CV.
- Coursework uses only verified formal titles and normally stays within 3-6 modules.
- Omit internal module codes (e.g. `CHEE3030`, `CHEE3031`); display course titles only unless explicitly requested.

## Header and contact gate
- Do not display a personal location field (city/country) anywhere on an employment/internship CV unless the user explicitly requests it or a mandatory employer template requires it.
- If email and LinkedIn are shown, both are real clickable hyperlinks: email uses `mailto:<email>` and LinkedIn uses the full HTTPS profile URL.
- Verify the visible link text remains readable and ATS-extractable.

## Typography and layout gate
- Exactly one A4 page unless a longer academic CV was requested.
- All visible body/informational text is at least 10 pt.
- Entry title / organization / date rows are at least 11 pt.
- Contact/availability text is at least 10 pt.
- Dates are consistently right-aligned.
- Descriptive body paragraphs and experience/research/project/internship bullets are truly justified.
- Headings, title/date rows, contact lines, compact Technical Skills lines, and short labels are not force-justified.
- Only major section headings have full-width rules.
- No individual entry or bullet has its own separator rule.
- No clipping, overlap, abnormal word spacing, or large unused lower-third whitespace.
- No orphan wraps: `scripts/check_orphans.py <cv.pdf>` reports `orphans: 0`; fix by merging, cutting or splitting, never by shrinking fonts (release-blocking).
- Overflow is solved by prioritization and spacing, not by shrinking below the font floor.

## HR 10-second gate
A recruiter should identify within a quick scan:
1. Junbo Tong.
2. Role-specific positioning.
3. Education/current status.
4. Three to five strongest relevant signals.
5. Several quantified outcomes.

If the page looks like a keyword inventory or requires technical decoding to understand the work, rewrite it.

## Role-title gate
- The UNNC Research Assistant role remains under `INTERNSHIPS` but its visible title is exactly `Research Assistant`, not `Research Assistant Internship`.
- Other internship titles follow the standard internship naming rule.

## Technical Skills gate
- Each line contains peer-level concepts.
- No parent/child flattening such as Python | pandas, DFT | VASP, or CFD | ANSYS Fluent.
- No duplicate skill across categories without independent JD value.
- No TypeScript, Git, or Bash/Shell; no GitHub URL in the header (project-entry links allowed).
- No Microsoft Excel skill or CV selling-point mention unless the user explicitly requests a role-specific exception.
- NUS academic estimate matches the latest scoped evidence; role family did not change it. Employer start, candidate availability, and conferral are checked separately when relevant. Resolve precise-date conflicts before submission; existing snapshots stay intact.

## Exclusion gate
- The Tony Edge LLM Gateway project does not appear anywhere on the CV (release-blocking).

## Publication and award gate
- Every publication has a real or faithful shortened title.
- Every award/competition includes the competition name and Junbo's own project/topic/title.
- Submission/participation records are not mislabeled as awards.
- Publication status matches the current canonical record.
- Each publication and award occupies exactly one line, bold name first, year right-aligned and not touching the text; no personal-contribution or findings sentence.
- No first person (`I`, `my`, `we`, `our`) anywhere on the CV.
- Every company internship (Lubrizol, Yinjun, Lianfeng) is present unless the user chose otherwise.

## Artifact gate
For DOCX/PDF final outputs:
- Render and visually inspect the full page.
- Verify ATS/text extraction reading order.
- Verify no clipping/overlap and that justified text survives export.
- Inspect run-level font sizes; no informational text below 10 pt.
- Confirm the editable source and final PDF match materially.
- Verify that email and LinkedIn hyperlinks exist and point to the correct mailto/HTTPS targets.

A document that merely fits on one page is not final until all gates pass.
