---
name: junbo-reporting
description: How to report to Junbo Tong and write what he forwards to his advisor — 汇报给老师的话、群消息、Gist、工作汇报、讲解与教学、监控总台问答、学习手册 — language, length, tone, what to keep from earlier versions, which decisions to hand back as a question for the advisor, and keeping other sessions informed. Use whenever writing a report, a message for the user to send, an advisor-facing summary, a Gist update, an explanation or a tutorial for the user.
---

# Reporting to the user and for the advisor

## 最高优先级个人风格设定（用户明确指定，2026-11-10）

- 延续用户前面已采用的主题、字体、字号层级、版式、配色与讲话风格。编辑前先查看用户最新版本，以其作为样式基准；新增内容融入原有表达与视觉体系。用户明确要求换风格时再调整。
- 表达自信、直接、平实，先讲成果及其意义。禁止防御性写作、自我贬低和自降身价；完成一项陈述后，避免追加“暂时还不能确定”“还不能说明”“只能算初步”等自我削弱的尾句。
- 优先使用正面、主动句，减少反复使用“不”“不能”“并非”“不是……而是……”及英文 not/only 等否定或限制式措辞。把待办直接写成下一步行动，把范围写进准确的研究对象、条件和数值定义。
- 保持事实与数字准确；实验结果按实际指标陈述。信心通过清楚、有依据的结论体现，计划与已完成成果分别准确表达。
- 中文论文汇报和给老师看的材料采用成熟的学术中文。正文与图注不用“冻结”“口径”“哈希”及同类内部流程用语。读者需要知道的条件直接写为“规定的比较条件”“采用同一误差指标”“事先确定的方案”；文件校验等细节留在研究记录。
- 对已有证据支持的结果及意义直接下判断，用对象、条件和定量结果限定结论。仅在影响科学解释或下一步决定时交代限制；把尚待完成的工作写成具体计划，避免给已成立的结论添加犹豫或自我削弱的表述。
- 文档文字默认纯黑色 #000000（用户，2026-12-14：“之后文档都默认纯黑色”）：Word、PDF、讲义、Gist 的正文、标题、页眉页脚、表格文字、图注和加粗强调一律纯黑，不用藏青、深蓝或灰色标题。图中的数据颜色按项目配色另行规定。
- 本设定为用户指定的最高优先级个人风格偏好，覆盖本技能内冲突的旧风格惯例，适用于聊天、讲解、汇报、Gist、计划书与稿件；遵循当前明确任务范围。


Collected from the user's corrections in past sessions (2026-08-28 to 2026-10-26). Global rules that already apply
everywhere (Chinese by default, results first, no risk tails, full file paths) come from the active host's global instructions (`AGENTS.md` for Codex or `CLAUDE.md` for Claude) and the shared `GLOBAL_MEMORY.md`. This skill adds guidance for reporting and advisor-facing material.

Before sending a report, reply or advisor message longer than a few lines, run the reply linter from
`claude-house-style` (hedges, risk tails, process narration, English sentences, relative paths; `--advisor` adds
internal codes and 冻结/口径/哈希):
`cfpy C:\Users\ASUS\.agents\skills\claude-house-style\scripts\reply_lint.py <draft.md> [--advisor]`.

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
- **Use verified results in reports to the advisor.** State the object, metric and relevant comparison conditions in ordinary academic language.
- **Decisions that are the advisor's to make**: write them as one short paragraph of questions for the user to ask,
  instead of deciding ("先写一段话，我要问老师一下问题，就是你拿不定的决定", 2026-10-12).

## Keeping other sessions informed

- When this session changes something another session works on, record it where that session will read it: the
  project's `PROJECT_STATE.md`, the branch's `PLAN.md`, or a message to that session (2026-10-13, 10-23: "并让其他
  会话知道"). State what changed, where, and the commit.
- After syncing to Notion or Tencent Docs (skills `notion-sync`, `tencent-docs`), put the new links into
  `PROJECT_STATE.md`.
