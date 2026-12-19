---
name: notion-sync
description: Sync project status, manuscripts or dated advisor guidance to the user's private Notion knowledge bases. Use the project’s existing chronology for 老师指导, 导师意见归档 and 按时间记录. Use numbered pages and status callouts for 同步 Notion, 更新 Notion, Notion 知识库 and 项目进展同步.
---

# Notion sync

## Connector

- Discover the current Notion connector by its page search, fetch and update capabilities. Resolve the workspace
  and parent page from a known link or a recently verified sibling. Tool names vary between hosts.
- Pages are private knowledge bases. Advisor notes in full go here, never into a public repository.

## Project knowledge bases

| Project | Root page | Convention |
|---|---|---|
| Catalyst-Essay (`D:\论文-AI4S`) | `Catalyst Economic Leverage Project — 项目知识库`, id `3c4c0ee7c03e813cb569fefc0b1f157e` | numbered sub-pages `NN｜YYYY-MM-DD 主题` (38 = 2026-10-26 manuscript), sub-pages of a page as `NNa`; status callouts stacked at the top of the root, newest first |
| QoI / RhoCodec (`D:\Research\QoI*`, `stloendays/QoI`) | `RhoCodec 项目现状同步（更新至 2026-10-04）`, id `3d1c0ee7c03e81ab85c4dfd2b8cb4340` | dated sub-pages `YYYY-MM-DD→MM-DD 主题` (latest: `2026-10-25→10-26 两轮算法升级`, revision 12); older dated `##` sections at the top of the root are history; from 2026-10-26 a status callout per sync is prepended to the root |

Find a root from any known sub-page: `notion-fetch` on it returns `<ancestor-path>` with the parent's url.

## 老师指导与项目进展分开记录

- 用户说“整理老师记录”“按时间记录的老师指导”时，先看该项目最近两条老师指导和所在目录，沿用日期、编号、标题和展开方式。以指导发生的日期归档。日期不明时保留原有时间线索，避免用上传日期代替。
- 同一天可能有多次讨论。用日期、主题和原文片段识别同一次指导。补充同一条记录时只补缺失内容，保留用户手改的段落。网络超时后先重读目录和目标页，确认哪些内容已经写入。
- 保留老师原意、截图出处和先后顺序，把自己的推断与待办标清。老师后续口述和旧图日期不同时，说明各自来源及哪一条是后续更新。老师提到要做的实验先记作待办。
- 只整理指导时跳过项目摘要脚本、首页进展提示和同步日期更新。写入后重读老师指导目录与正文，确认入口唯一、日期顺序正确、附件可打开。返回该条记录的直达链接。

## Collect project status with the script first

For a status update, run [sync_digest.py](scripts/sync_digest.py) from this skill directory with the
project's Python interpreter. Choose an explicit checkout with `--repo` when the task names a branch.

```bash
python scripts/sync_digest.py "<project root>" [--repo "<checkout>"] [--since YYYY-MM-DD] [--doc <pdf/docx> ...]
```

The script prints Markdown covering:
- the newest worktree's branch and HEAD;
- commits since the last sync, and files changed per top-level folder;
- open PRs, the first 10;
- the dated `PROJECT_STATE.md` sections newer than the last sync, plus the undated 待办 / pending sections;
- page and word counts of the `--doc` files.

Without `--since`, it starts from the date in `<root>/.sync_state.json`, or from 7 days ago. Preview without
`--mark`. Use the digest to draft the status page. If the PR query was unavailable, use the connected
GitHub service or label the missing count. After verifying the page and its link from the project root,
repeat the command with `--mark` to record the completed sync. An interrupted write keeps the previous date.

## Adding a status page

1. Fetch the root and look for the same date, topic and source revision. Resume a partial sync in place.
   For a new numbered page read the highest existing sub-page number. Numbers have been reused by mistake (two 23s,
   two 33s, two 34s); take max + 1.
2. Create the page under the root (`parent: {type: page_id}`) with `allow_async: false`, title
   `NN｜YYYY-MM-DD 主题`, and an emoji icon. Content in Chinese:
   - a callout with branch, commit, audit result, word and page counts;
   - file paths and links (GitHub, local PDF, Tencent Docs);
   - abstract in the original language plus a Chinese summary;
   - main results copied from the current source text, never recomputed;
   - changes since the previous status page, read from `PROJECT_STATE.md` and the branch's `PLAN.md`;
   - pending items and the decisions that wait on the user or advisor.
3. If its link is missing, prepend one callout to the root with `update-page` → `insert_content`, `position: {type: start}`, linking the new
   page with a `<mention url="...">`. Do not rewrite or delete the older callouts or pages.
4. Record the new page's url in `PROJECT_STATE.md`.

## Attaching a file

1. `notion-create-file-upload {filename}` returns an upload url and headers that expire in a few minutes.
2. POST the file at once: `curl -s -X POST <upload_url> -H "authorization: <header from the result>" -F "file=@<path>;type=application/pdf"`.
   The answer has `status: uploaded` and `suggested_markdown` (`<pdf source="file-upload://<id>" />`).
3. Put that block into the page content. An unattached upload expires.

**The free workspace takes at most 5 MiB per file**, and the error arrives only after the POST
("File size of 10.548 MiB exceeds the limit of 5 MiB", 2026-10-26). For a manuscript, shrink a copy with
`D:\Research\Personal-Skills\windows-office-toolchain\scripts\shrink_docx.py`, export its PDF with
`D:\Research\Personal-Skills\windows-office-toolchain\scripts\render_docx.ps1`
(4.7 MB for a 47-page manuscript with 16 figures), and say on the page that the attachment is the compressed copy.
Each upload id serves one POST; a failed POST needs a new `create-file-upload`.
