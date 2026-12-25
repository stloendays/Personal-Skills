# Study applications: PhD, master's, exchange, scholarships

Read `../SKILL.md` first. All writing here follows `D:\Database\Tony\60_PhD申请数据库\` and nothing from
`50_CV数据库/01_规则/`: no one-page limit, no recruiter wording, no `junbo-cv-tailor` layout. Facts come from the shared
sources in `../SKILL.md` §2.

| Stage | Rule or tool | Output |
|---|---|---|
| Find programmes and supervisors | §1 | `30_导师与项目库/<School>_<PI or programme>.md` |
| Contact a supervisor (套磁) | `10_套磁/PHD_COLD_EMAIL_STANDARD.md` | draft under `10_套磁/`, sent with `outlook.py compose` |
| Academic CV | `20_Academic_CV/README.md` | `20_Academic_CV/<School>_<Programme>_<Intake>/` |
| SOP, research statement, proposal, personal statement | `40_申请文书/README.md`, §3 | `40_申请文书/<School>_<Programme>_<Intake>/` |
| Documents | `00_申请总则/MATERIALS.md` | copies in the application folder |
| Portal form | form loop in `../SKILL.md` §4, §5 below | submitted application |
| Record | `50_申请记录/APPLICATION_TRACKER.md` | row + folder with the exact files sent |

## 1. Choose where to apply

- Fix the intake first. It has to fall after the MSc ends; the vault holds June, November and December 2027 for
  different uses, so settle the real expected date with the user once, before the first application.
- Per programme, read the official admissions page of the current cycle and record in one table: deadline with time
  zone, whether a supervisor must agree first, degree and grade requirement, English requirement and waiver (an NUS or
  UNNC degree taught in English may count), GRE, number of referees, required documents and page limits, fee and waiver,
  funding and its separate deadline. Give the link and the date read. Leave "not stated" where the page is silent.
- Per supervisor: current affiliation, one recent paper actually read, the technical hook, recruitment signal, contact
  status.
- Recommend a ranked shortlist with a reason for each, by research fit first, then funding, then admission odds. The
  user picks.

## 2. Supervisor e-mail

Follow the cold-email standard in full: 180–280 words, MSc research first, 2–3 evidence items, one real hook from the
professor's own work, one forward question, its release check. Then:

- Attach the academic CV, not a job CV.
- `outlook.py compose --body-file email.md --attach <CV>.pdf` checks the draft; add `--send` once the user approves it.
- One e-mail per professor, never a mass mailing. Check the tracker and Sent Items first, so nobody is written to twice
  and two people in one department do not get the same text.
- Record the date and the reply. With no answer after about two weeks, propose one short follow-up.

## 3. Written statements

Order of work: research theme → evidence → argument → text. Reuse the theme across schools; rewrite the fit section for
each one.

| Document | Question it answers | Backbone |
|---|---|---|
| SOP | Why this research, why ready, why here | current MSc question → 2–3 projects as evidence of ability → the problem to pursue → named groups and why they fit |
| Research statement | What has been found and what comes next | question, method, result and own contribution per project → next questions |
| Research proposal | Is the plan sound | gap with citations → aims → methods → risks and alternatives → timeline (`researchwrite` skill) |
| Personal statement | The person behind the record | real events only, for example the Changzhi teaching months; asked from the user, never invented |
| Scholarship essay | Why this funder should pay | the funder's own criteria, answered one by one |

- Every claim traces to `10_经历项目/` or a paper, with the user's real role: author position as in the paper table,
  "submitted" for unpublished work.
- Read the programme's policy on AI-assisted writing and follow it. Ask the user for the motivation, choices and
  experiences the vault does not hold, so the statement is theirs.
- Keep to the word or page limit of that programme. Check that no other school's or professor's name is left in.

## 4. Referees and documents

- Referees: the user names them and confirms each has agreed. Many portals e-mail the referee as soon as the name is
  saved, so enter them only after that. Give each referee a pack: programme list with deadlines, CV, statement draft.
  The user decides on the waiver of access to the letters.
- Check `MATERIALS.md` before starting a portal and ask for everything missing in one message. Transcripts and test
  reports take the longest.
- Portal grade fields come from the official transcript, in the scale the form asks for. No own conversion unless the
  form gives the formula.
- Translations: use the official English version where the university issues one.

## 5. Portal form

- Reuse the account the user made for that portal; note the login e-mail (no password) in the tracker.
- Names as in the passport. Education from the official dates. All published papers, with exact author position.
- formkit fills identity, contact, education and publication blocks; the statements, referees, programme choice and
  funding questions are filled by hand from the prepared files.
- Open the PDF preview most portals generate and read all of it: truncated text, wrong file in a slot, missing pages.
- Submit once the user says to submit that programme; the application fee is paid by the user. Aim for a few days before
  the deadline, since referees and payment can hold it up.
- Afterwards: save the confirmation, copy the exact files, set the tracker row to `Applied`, and list what is still
  outstanding (letters, official transcripts, test scores sent by the test centre).

## 6. After submission

- Interview: prepare from the submitted files and the professor's recent papers; keep notes in the application folder.
- Offer: compare funding, supervisor, reply deadline and bond conditions in one table; the user decides.
- Student visa or Student's Pass: official immigration site, same loop as an entry card. Add a section to
  `entry-cards.md` after the first run.

This route has been written from the vault's PhD standards and has not yet been run on a real portal. After the first
application, correct it from what happened.
