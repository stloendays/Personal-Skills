# CV Release Gate

Run every gate before calling a CV final. If any gate fails, revise before delivery.

## 1. Evidence gate

- Can every date, metric, method, instrument, software package, publication status, and result be traced to current evidence?
- Are `code-backed`, `document-backed`, `user-confirmed`, and `user-confirmed-project` kept distinct internally?
- Did any literature benchmark, target, intended method, or planned workstream get promoted into an achieved result? If yes, remove or qualify it.
- If a cached reference conflicts with current GitHub evidence, did the current canonical record win?

## 2. JD gate

For each visible project/experience, answer: why is this here for this specific role?

- Does each entry prove at least one important hiring signal?
- Are the strongest role-relevant signals visible in the upper half of the page?
- Has the same project been rewritten around this role rather than copied unchanged from a materially different industry CV?

## 3. Overlap gate

- Consult the project relationship graph.
- Are parent/submodule entries double-counted?
- Are two `overlaps_with` projects consuming space to prove the same capability?
- Does every retained project add a distinct hiring signal?
- Are `supports`/`methodologically_complements` pairings being used to broaden evidence rather than duplicate it?

## 4. Acronym gate

Scan the entire document in visible reading order and apply audience-aware acronym control.

- Are widely recognized, unambiguous field-standard abbreviations kept concise where expansion adds no value (for example, `RMSE` or `XRD` in an appropriate technical context)?
- Are uncommon, ambiguous, internal, role-specific, or cross-domain acronyms expanded once at first visible use?
- Is every later occurrence of an expanded acronym reduced to the acronym only?
- Is any acronym expanded twice in different sections? Remove the duplicate expansion.
- Would a likely recruiter misread or fail to decode any abbreviation that matters to understanding the work? Expand only those terms.

## 5. Education gate

- NUS is current/active, not incoming.
- UNNC shows `Overall Average: 64/100` unless explicitly omitted.
- No invented or legacy 4.0 GPA is shown.
- Exactly one role-appropriate undergraduate major label is used.
- `Language: English (IELTS 7.0), Mandarin (Professional)` appears as its own line in a general English CV.
- Coursework uses only verified formal titles and normally stays within 3-6 modules.

## 6. Typography and layout gate

- Exactly one A4 page unless a longer academic CV was requested.
- All visible body/informational text is at least 10 pt.
- Entry title / organization / date rows are at least 11 pt.
- Contact/location/availability text is at least 10 pt.
- Dates are consistently right-aligned.
- Descriptive body paragraphs and experience/research/project/internship bullets are truly justified.
- Headings, title/date rows, contact lines, compact Technical Skills lines, and short labels are not force-justified.
- Only major section headings have full-width rules.
- No individual entry or bullet has its own separator rule.
- No clipping, overlap, abnormal word spacing, or large unused lower-third whitespace.
- Overflow was solved by content prioritization and spacing, not by shrinking below the font floor.

## 7. HR 10-second gate

At thumbnail/quick-scan level, can a recruiter identify:

1. Junbo Tong.
2. The role-specific positioning.
3. Education/current status.
4. Three to five strongest relevant signals.
5. At least several quantified outcomes.

If the page looks like a keyword inventory or requires technical decoding to understand what was actually done, rewrite it.

## 8. Technical Skills gate

- Each line contains peer-level concepts.
- No parent/child flattening such as `Python | pandas`, `DFT | VASP`, or `CFD | ANSYS Fluent`.
- No duplicate skill across categories without independent JD value.
- No TypeScript, Git, Bash/Shell, or GitHub repository URL.

## 9. Publication and award gate

- Every publication has a real or faithful shortened title.
- Every award/competition includes the competition name and Junbo's own project/topic/title.
- Submission/participation records are not mislabeled as awards.
- Publication status matches the current canonical record.

## 10. Artifact gate

For DOCX/PDF final outputs:

- Render and visually inspect the full page.
- Verify ATS/text extraction reading order.
- Verify no clipping/overlap and that justified text survives export.
- Inspect run-level font sizes; no informational text below 10 pt.
- Confirm the editable source and final PDF match materially.

A document that merely fits on one page is not final until all gates pass.
