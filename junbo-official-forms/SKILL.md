---
name: junbo-official-forms
description: "Fill Junbo Tong's official personal-data forms from the vault without stopping for known answers: Singapore arrival card (SG Arrival Card / SGAC), Malaysia arrival card (MDAC), other entry and health declarations, and company onboarding paperwork (入职登记表, 员工信息表, 工资卡, 紧急联系人, 班车申请, 入职材料). Holds the standing answers, the official sites, the field order, the steps and the pitfalls. Use for 入境卡, 入境表, 入境申报, 健康申报, 新加坡入境, 回新加坡, 马来西亚入境卡, 去马来西亚, 去新山, SGAC, MDAC, arrival card, 入职, 入职表, 入职申请, 入职材料, 员工登记, onboarding form. For applying to a job (CV, cover letter, 网申, 应聘人员登记表) use junbo-job-apply."
---

# Official personal-data forms

The user (2026-12-23): "之后关于这些问题，没必要停下来，你直接填写就行", with entry cards and company onboarding
forms kept in one skill.

## 1. How to work

1. Read `D:\Database\Tony\50_CV数据库\PERSONAL_PROFILE.md` first. It is the only store of the actual values (ID numbers,
   addresses, contacts, bank card, standing answers). This skill holds none of them.
2. Fill every field the vault or the user's message answers, in one pass, without asking field by field.
3. Collect whatever is missing into **one** message. For a trip that is normally only the arrival date, transport and
   accommodation.
4. The user accepts the standard declaration on these forms ("我会同意申报的"). Read it, carry on, and report anything
   in it that is unusual.
5. Check the review page against the vault, submit when the user asked for the form to be submitted, then read the
   success page. Report the reference number and where the confirmation goes.
6. Write any new fact or default answer back to `PERSONAL_PROFILE.md` with its date, so it is asked only once.

Open the form in the browser pane the user can see, and use the official address below, never a search advertisement:
paid look-alike sites exist for both cards.

## 2. Standing answers

| Question | Answer | Source |
|---|---|---|
| Fever, cough, breathlessness, headache, vomiting or other symptoms | No | user, 2026-12-23: "我都填健康，因为生病的时候不会出国" |
| Visited a yellow-fever risk country in Africa or Latin America in the last 6 days | No | user, 2026-12-23: "没去过……作为默认答案" |
| Declaration / terms on an entry card | Agree | user, 2026-12-23: "我会同意申报的" |
| Travelling as a group | No, single traveller | form filled 2026-12-23 |

These describe the usual trip. When the user mentions being unwell, or a route through a listed country, fill what
applies to that trip.

## 3. Singapore: SG Arrival Card

- Site: https://eservices.ica.gov.sg/sgarrivalcard/ (free).
- Window: 3 days including the arrival day. Arrival on the 25th can be submitted from the 23rd; the form only offers
  those three dates.
- Entrance: **我是居民 / Resident → 手动填写 / Fill in Manually**, because the user holds a Student's Pass. With only an
  In-Principle Approval letter, use the Visitor entrance.
- Not needed when entering by land through Woodlands or Tuas on a valid long-term pass.

| Field | Value |
|---|---|
| Arrival date | from the user |
| Full name in passport | `JUNBO TONG` (the form asks for given name first) |
| NRIC / FIN | the Singapore FIN in the profile. The Chinese label says 身份证号码 / FIN; it is not the Chinese ID number |
| Date of birth | from the profile, day / month / year boxes |
| Email | NUS address in the profile (the site turns it into capitals) |
| Symptoms | No |
| Yellow-fever travel | No; this question appears only after the symptoms question is answered |

Then 下一页 → review page → tick the declaration → 提交. An ALTCHA box "我不是机器人" can pop up after 提交; the
submission is not complete until it is passed and the success page shows.

## 4. Malaysia: Digital Arrival Card (MDAC)

- Site: https://imigresen-online.imi.gov.my/mdac/main → Register. Check a submitted card under *Check Registration*.
- Window: the trip must be within 3 days including the submission day.
- A Singapore Student's Pass gives no known exemption: published exemptions cover Singapore citizens and holders of
  Malaysian permanent residence or long-term passes. Check the site's current notice before each trip.
- Fields read from the site on 2026-12-23, all mandatory, in this order:
  - **Personal:** name, passport no., date of birth, nationality, place of birth, sex, passport expiry date, email,
    confirm email, country code, mobile no.
  - **Travel:** arrival date, departure date, flight / vessel / transport no., mode of travel (Air / Land / Sea), last
    port of embarkation, accommodation type (hotel / friends or relatives / others), address in Malaysia, state,
    postcode, city.
  - A "Drag To Verify" slider follows the city field.
- Address: letters and digits only, no punctuation.
- From the vault: name, date of birth, nationality (China), place of birth, sex, email, Singapore mobile (+65).
- Ask once, together: passport number and expiry (not in the vault as of 2026-12-23), both dates, transport number,
  accommodation name and address. Record the passport details in the profile once given.
- This form has not been submitted for the user yet. After the first run, correct this section from what the site did.

## 5. Company onboarding forms

All values are in the profile, mostly under「入职表补充资料」and「登记表个人档案」:

| Block | Where |
|---|---|
| Name, gender, birth date, ethnicity, political status, height, weight, blood type, marital status | 登记表个人档案 |
| Chinese ID number, 户籍地址 in Chinese and English, postcode, birthplace | 敏感证件信息, 入职表补充资料 |
| Degree dates (the onboarding form uses its own expected end date) | 基本信息 → 入职表用硕士日期 |
| Emergency contact | Lubrizol: mother first, father as backup. Other forms: father |
| Family members | 登记表个人档案 (ages are for 2026; add one per later year) |
| Salary card: bank, branch, card number, bank code | 入职表补充资料 |
| Signature, when the user asked for the form to be signed | `90_模板与附件/附件/签名/Tong_Junbo_Signature.png` |
| ID photo; ID card front and back; NUS student card | `90_模板与附件/证件照/`, `90_模板与附件/附件/入职证件/2026-12-01/` |
| Degree and enrolment proof | `90_模板与附件/附件/学历学位证明/` |

- Chinese forms are filled completely, optional sections included: follow `50_CV数据库/01_规则/中国公司网申填写指南.md`.
- PDF tables: `tools/auto_register/fill_pdf.py` (usage in `junbo-job-apply` §7). Word and Excel tables:
  `windows-office-toolchain`. Look at the rendered pages before handing over.
- HR mail is read and answered with `outlook.py` (`quiet-mail-forms`). Draft the reply, then send it once the user
  says to.
- After an offer, look through the HR mail for the side tasks and their deadlines. The Lubrizol start (2026-12) had
  four: online assessments within 48 hours, offer confirmation in the recruiting system's MY OFFERS, a shuttle-bus
  request to HR, and calling the driver the day before the first ride.
- Record the result in `D:\Database\Tony\PROJECT_STATE.md` and the application's `SUBMISSION.md`.

## 6. Pitfalls

| Symptom | Cause / fix |
|---|---|
| The arrival date is not offered | The 3-day window has not opened yet: tell the user the first possible date |
| A required question appears late | Conditional fields: re-read the form after each choice, before 下一页 |
| The page is in Chinese and a label looks odd | Machine translation: judge by the English term beside it |
| Clicks go wrong after the user touched the page | Read the page again before the next click |
| 提交 was pressed and nothing changed | Look for a verification box or an error text. Check for a receipt before pressing again |
