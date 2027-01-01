---
name: junbo-applications
description: "Every application and official form Junbo Tong has to submit, in one skill: jobs and internships (find, tailor, fill, submit, record), study-abroad and PhD applications (套磁, academic CV, SOP / research statement, referees, programme portals, scholarships), entry cards (Singapore SGAC, Malaysia MDAC, health declarations), visas (Schengen / Europe, UK and others), company onboarding paperwork, and campus or everyday official forms (internship approval, pass renewal, conference registration, grants, reimbursement, address changes). Use for 投实习, 投简历, 投递, 网申, 申请岗位, 帮我投一个, 应聘人员登记表, 求职信附件, SuccessFactors / Workday / Moka / 北森; 留学申请, 申请博士, PhD 申请, 申请学校, 申请硕士, 交换, 奖学金申请, 套磁, 联系导师, 推荐信, 推荐人, 个人陈述, SOP, 研究计划, 网申系统, graduate application; 入境卡, 入境申报, 健康申报, 回新加坡, ICA 改地址, 更改住址, change of address, 去马来西亚, 去新山, SGAC, MDAC; 入职, 入职表, 入职材料, 员工登记, onboarding form; 申根签证, 欧洲签证, 英国签证, 办签证, 签证材料, 行程单, visa application, Schengen; 国企暑期实习, 国聘, 会议注册, 差旅资助, 报销, 学生准证续签, 实习审批, 在读证明, 学历认证."
---

# Applications and official forms

Merged on 2026-12-25 from `junbo-job-apply` and `junbo-official-forms`, with study applications added.

## 1. Choose the route

Read this file, then only the reference for the task.

| Task | Reference | Rules that bind it |
|---|---|---|
| Job, internship, 应聘人员登记表 | [references/jobs.md](references/jobs.md) | `50_CV数据库/README.md`, `junbo-cv-tailor` |
| PhD, master's, exchange, scholarship, 套磁 | [references/study.md](references/study.md) | `60_PhD申请数据库/README.md` and its standards |
| Singapore or Malaysia entry card, health declaration, ICA change of address | [references/entry-cards.md](references/entry-cards.md) | official site |
| Schengen or other visa | [references/visas.md](references/visas.md) | the consulate's own checklist |
| Company onboarding after an offer | [references/onboarding.md](references/onboarding.md) | profile section 入职表补充资料 |
| Internship approval, pass renewal, conference, grant, reimbursement, address change, tenancy, certificates | [references/everyday.md](references/everyday.md) | the organisation's own page |

Jobs and study share facts and the form loop below. Their **writing** stays separate, as
`60_PhD申请数据库/00_申请总则/SEPARATION_POLICY.md` requires: the CV, letters, project selection and layout of one route
are never reused for the other. If an item could belong to both (an industrial PhD, a research assistant post), make one
version in each system.

## 2. Data

The vault is the user's private GitHub CV repository `stloendays/Database` (branch `main`); `D:\Database\Tony` is its local
clone, and all paths below are relative to the repository root.

- On this laptop: `git fetch`, then fast-forward when the clone is behind, before reading personal facts. If local edits
  block it, compare both versions of the file and use the newer fact.
- Without the clone (cloud session, another machine, ChatGPT or Claude on the web): read the same paths through the
  GitHub connector or `gh api repos/stloendays/Database/contents/<path>`.
- After writing a new fact back, commit only the files of this task and push, so the GitHub copy stays the current one.

| Need | Source |
|---|---|
| Identity, contacts, current Singapore address, ID numbers, family, addresses, bank card, standing answers | `50_CV数据库/PERSONAL_PROFILE.md` (the only store of actual values; this skill holds none) |
| Official education dates and certificate numbers | `90_模板与附件/附件/学历学位证明/README.md` |
| Published papers, author order, DOI | `50_CV数据库/01_规则/中国公司网申填写指南.md` §4 |
| Courses | `20_能力地图/Master Coursework Inventory.md` |
| Projects, internships, awards | `10_经历项目/` (start at `00_索引/项目关系图谱.md`) |
| Same data in form-ready shape | `tools/auto_register/formkit/applicant.yaml` |
| ID photo, signature, ID scans, student card | `90_模板与附件/` (`证件照/`, `附件/签名/`, `附件/入职证件/`) |

The user's newest statement beats the vault. Write each new fact or default answer back to its source with the date, and
to `applicant.yaml` when a form uses it, so it is asked only once.

## 3. What the user has already settled

| Matter | Standing answer | Said |
|---|---|---|
| Stopping to ask about known answers | Do not: "没必要停下来，你直接填写就行" | 2026-12-23 |
| Data-privacy statements, dropdown defaults, updating records | Accept, choose, update without asking | 2026-10-27 |
| Standard declarations on entry cards | Agree: "我会同意申报的" | 2026-12-23 |
| Job applications in Chrome | Fill and press send: "你自己填好点击发送" | 2026-11-06 |
| Chinese employers | Fill every section, all published papers | 2026-10-31 |
| Health and yellow-fever questions on entry cards | No symptoms; not visited | 2026-12-23 |
| Undergraduate honours class in any form | 2:1, i.e. 2nd Class Upper Honours / 二等一; not shown on CVs | 2026-12-26 |
| "Do you intend to further your studies?" | Yes | 2026-12-26 |
| Undergraduate average, GPA or rank in any form | The user gives the figure | 2026-10-06 |
| Expected MSc graduation date | Decide it per application by the rule below; do not ask | 2027-01-01 |

E-mails to a person (HR, recruiter, professor) are drafted first and sent once the user approves that draft.

### Expected MSc graduation: decide it, do not ask

User, 2027-01-01: "你之后自己决定……我想啥时候毕业就啥时候毕业，按最合适的填". The degree is by research, so the thesis sets the
finish. NUS registers the candidature from 3 Aug 2026 to 2 Aug 2029 at the latest.

- **Range:** Jun 2027 to Aug 2029, and only a date the user can still meet.
- **Internship:** later than the internship ends. Default Dec 2027; use 2028 when the posting is for 2028 graduates or needs
  a student beyond Dec 2027.
- **Full-time, graduate programme, 届别:** the date inside the employer's stated window that also fits the start date.
  With no window, Dec 2027.
- **One date per employer:** CV, form, letter and e-mail of an application agree, and so do later applications to the same
  employer or group. Check the tracker first, and write the date used into `SUBMISSION.md`.
- **Official paperwork** (visa, pass, onboarding, NUS forms, anything asking for a registered date) keeps the recorded
  date: 2027-11-20, or the candidature period on the NUS status letter.

## 4. The form loop

1. **Scope.** Official address only. Check the record (tracker) for an earlier submission and the account registry
   (`tools/auto_register/known_accounts.py <name>`) for an existing login. Note the deadline and its time zone.
2. **Read the whole form once as text** (`read_page`, `get_page_text`, or formkit `scan()`): fields, uploads,
   declarations, fees. No screenshot per field.
3. **Fill everything known in one pass.** Long forms: formkit ([jobs.md §4a](references/jobs.md)); it carries identity,
   contacts, education, papers and awards, so it serves study portals too. Flat PDF tables: `fill_pdf.py`
   ([jobs.md §7](references/jobs.md)). Word and Excel tables: `windows-office-toolchain`.
4. **Ask once for the rest**, in one message, with a recommendation wherever there is a choice.
5. **Re-read after conditional choices**; new questions often appear below the answered one.
6. **Check the review page** against the source, field by field, attachments included.
7. **Submit** when the user asked for this submission or section 3 covers it. Then read the success page or receipt. If
   nothing changed, look for a verification box or an error before pressing again.
8. **Record** (section 5) and tell the user in Chinese: what was submitted, the reference number, what is still open.

Browser: the built-in pane for public forms such as entry cards; the user's Chrome for anything behind a login
(`chrome-autolaunch` if it is closed). Mail: `quiet-mail-forms`. The user signs in, creates accounts, enters passwords
and card payments, and passes "I'm not a robot" checks. When a page stops at one of these, say exactly what to click and
continue with other work meanwhile.

## 5. Records

| Route | Where |
|---|---|
| Jobs | `50_CV数据库/20_申请记录/APPLICATION_TRACKER.md` + `<Company>/<JobID>/SUBMISSION.md` with the exact files sent |
| Study | `60_PhD申请数据库/50_申请记录/APPLICATION_TRACKER.md` + `<School>_<Programme>_<Intake>/` with the exact files sent |
| Onboarding | the application's `SUBMISSION.md` and `PROJECT_STATE.md` |
| Entry cards | nothing beyond the chat, unless something is left open |
| Visas | `90_模板与附件/签证/<Country>_<YYYY-MM>/`; validity dates in `PERSONAL_PROFILE.md` |

Mark a row `Applied` only after a success page, a receipt mail or the user's word. Submitted files are never overwritten.

## 6. Pitfalls common to all routes

| Symptom | Cause / fix |
|---|---|
| A date is not offered or the portal is closed | The window is not open yet: tell the user the first possible date |
| A required question appears late | Conditional field: read the form again before the next page |
| A Chinese label looks odd | Machine translation: judge by the English term beside it |
| Clicks land wrong after the user touched the page | Read the page again before the next click |
| Name order differs between forms | Follow the form: "given name first" gives `JUNBO TONG`; separate boxes give surname `TONG`, given name `JUNBO` |
| Two sources disagree on a date | Official document first for certificate dates, the profile for the expected MSc end; settle it before submitting |
