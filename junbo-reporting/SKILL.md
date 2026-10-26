---
name: junbo-reporting
description: How to report to Junbo Tong and write what he forwards to his advisor — 汇报给老师的话、群消息、Gist、工作汇报、讲解与教学、监控总台问答、学习手册 — language, length, tone, what to keep from earlier versions, which decisions to hand back as a question for the advisor, and keeping other sessions informed. Use whenever writing a report, a message for the user to send, an advisor-facing summary, a Gist update, an explanation or a tutorial for the user.
---

# Reporting to the user and for the advisor

Collected from the user's corrections in past sessions (2026-08-28 to 2026-10-26). Global rules that already apply
everywhere (Chinese by default, results first, no risk tails, full file paths) are in the global CLAUDE.md and
GLOBAL_MEMORY; this skill adds what those do not say.

## Language and tone

- **Everything to the user is in Chinese**: chat, the wrap-up box, the task list, figure walkthroughs. Keep English
  only for concept words and abbreviations (PR, CI, STY). Deliverables keep their own language (2026-10-15).
- **Anything the user will show the advisor must not read as AI-written**: no filler, no "可能、或许" hedging, no
  stacked explanations, not too many words (2026-08-28, 09-01, 09-15, 10-07).
- **No internal shorthand in text for the advisor or a group chat.** "C4a", "S6", "P2" and similar labels are
  written out in plain words (2026-10-08: "通俗易懂，别用c4a这种简写").
- **Name files by their complete absolute path**, never `~/...` or a bare file name (2026-09-18).

## Length and form

- **Messages the user forwards are short**: one paragraph, or one group-chat message when asked ("把汇报稿和
  timeline 压成一条简短的中文群消息", 2026-10-19). Lead with the result.
- **Gist and work reports**: Chinese, concise, a few pages; never paste the English manuscript (2026-10-07).
- **When the user gives a length** ("两三句话", "一句话", common in the 监控总台), answer in that length.
- **Study material for the user** (handbooks, tutorials): no superseded or "废弃" content, answers to every
  self-test question, plain explanations, generous line breaks, and not limited to the local project (2026-09-26).
- **Teaching**: when asked to explain or teach, explain as a patient teacher, in plain words and in detail ("作为老
  师，通俗易懂且耐心的指导一下我", 2026-09-25; "你要说细致一点", 10-03).

## Revising the user's documents

- **Start from the user's latest version** (the one in the cloud if they edit there), keep their wording, change only
  what is wrong or what the new results require, add content in moderation, and add no long explanations ("尽可能
  少改我之前的，除非出错了", 2026-09-15; "基于上一版来写，只修改关键部分，适度增加内容，不要有大段讲解", 10-16).
- Fold the user's edits back into any generator before regenerating, and save under a new dated file name.

## Advisor-facing content

- **Internal reports to the advisor state the protocol outcome as it is**, including a gate that failed by a small
  margin ("按预注册如实写…S6 P1 差 0.4 个百分点未通过", 2026-10-15). This differs from the manuscript, which follows
  the manuscript posture rules.
- **Only frozen numbers go to the advisor**; see `junbo-scientific-writing` → `references/user-and-advisor-rules.md`.
- **Decisions that are the advisor's to make**: write them as one short paragraph of questions for the user to ask,
  instead of deciding ("先写一段话，我要问老师一下问题，就是你拿不定的决定", 2026-10-12).

## Keeping other sessions informed

- When this session changes something another session works on, record it where that session will read it: the
  project's `PROJECT_STATE.md`, the branch's `PLAN.md`, or a message to that session (2026-10-13, 10-23: "并让其他
  会话知道"). State what changed, where, and the commit.
- After syncing to Notion or Tencent Docs (skills `notion-sync`, `tencent-docs`), put the new links into
  `PROJECT_STATE.md`.
