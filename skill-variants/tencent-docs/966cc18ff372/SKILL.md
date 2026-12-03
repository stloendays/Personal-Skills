---
name: tencent-docs
description: Work in the user's Tencent Docs (docs.qq.com) through Codex in Chrome — upload docx/xlsx to 云盘, update an existing online doc in place (keep its link), keep the project Schedule sheet, pin items to 快速访问. Use for 腾讯文档, 导入腾讯文档, 更新 Gist, Schedule 表, Log Book.
---

# Tencent Docs

## 最高优先级个人风格设定（用户明确指定，2026-11-10）

- 延续用户前面已采用的主题、字体、字号层级、版式、配色与讲话风格。编辑前先查看用户最新版本，以其作为样式基准；新增内容融入原有表达与视觉体系。用户明确要求换风格时再调整。
- 表达自信、直接、平实，先讲成果及其意义。禁止防御性写作、自我贬低和自降身价；完成一项陈述后，避免追加“暂时还不能确定”“还不能说明”“只能算初步”等自我削弱的尾句。
- 优先使用正面、主动句，减少反复使用“不”“不能”“并非”“不是……而是……”及英文 not/only 等否定或限制式措辞。把待办直接写成下一步行动，把范围写进准确的研究对象、条件和数值定义。
- 保持事实与数字准确；实验结果按实际指标陈述。信心通过清楚、有依据的结论体现，计划与已完成成果分别准确表达。
- 本设定为用户指定的最高优先级个人风格偏好，覆盖本技能内冲突的旧风格惯例，适用于聊天、讲解、汇报、Gist、计划书与稿件；遵循当前明确任务范围。


Chrome: if the tools say "not connected", run the `chrome-autolaunch` skill first.

## Schedule sheet (user, 2026-10-19)

- The project timeline lives in a separate online sheet **Schedule** in 云盘, pinned in 快速访问 next to Log Book and
  Gist 工作文档. It is not written into Log Book itself.
- Columns: 日期 | 事项 | 状态 | 备注; one row per milestone or pending item; header bold, thin borders, frozen first row.
- To create it again: build the xlsx locally with openpyxl (`D:\论文-AI4S\work\schedule\Schedule.xlsx`). Then upload it
  (see below) and right-click it → 添加到快速访问. The menu has no 置顶, so 快速访问 is the pin.
- To update it, edit cells in the online sheet, or rebuild the xlsx and replace the sheet's content.

## Upload a file

1. Open `https://docs.qq.com/desktop/` and click 上传; this creates the hidden `input[type=file]`.
2. Locate the input with `find` ("file input element") and call `file_upload` with its ref. Do not click 选择文件,
   because that opens the native picker. The size limit is under 10 MB per call.
3. docx and xlsx files convert to online docs and sheets in 腾讯文档/云盘. Read the new link from the row's `<a href>`.

## Update an existing online doc in place (keep the link)

There is no "import into this doc" option. Update the doc like this:

1. Upload the new docx as a temporary doc.
2. Open it, wait until the status bar shows the full page and word count, then click the body and press ctrl+a, ctrl+c.
3. Open the target doc and wait for its full load. It must be the foreground tab; a screenshot that succeeds proves
   it is.
4. Click inside a paragraph and press ctrl+a. Confirm that the status bar reads N/N 个字. Then press ctrl+v.
5. Verify that the word count equals the temporary doc's and that the cover and figures are right.
6. Only after the user agrees, delete the temporary doc in the 云盘 view. In 最近, 删除记录 only hides it from the list.

## Silent failures (2026-10-17/19)

- **Keys go to a background tab.** In a background tab, or one still loading, ctrl+a selects nothing and ctrl+v
  inserts at the cursor, which duplicates the doc. Check the selection count before pasting.
- **`End` jumps to the end of the document**, not the end of the line. Click at the end of the line instead.
- **Pasted HTML tables come out narrow.** Pasting an HTML table or heading from the clipboard gives narrow columns,
  and a heading merges into the title line (the doc was renamed "Log BookSchedule"). Use a separate sheet, or 插入 →
  表格. If something goes wrong, ctrl+z until the undo button is grey.
- **Screenshots time out while a large doc renders.** Use JS on `document.body.innerText` to read the status bar
  (共 N 页, N 个字).
- **Closing the last tab of the Codex tab group quits Chrome** when that is the only window. Leave it open.
