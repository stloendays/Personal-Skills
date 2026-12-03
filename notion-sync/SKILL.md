---
name: notion-sync
description: Sync project status, manuscript versions and advisor notes into the user's private Notion knowledge bases through the Notion connector — find the project root page, add the next numbered sub-page, update the root page's top status callout, attach a PDF within the 5 MiB free-workspace limit. Use for 同步 Notion, 更新 Notion, Notion 知识库, 新建 Notion 页面, 把论文/进展/导师意见放到 Notion.
---

# Notion sync

## Connector

- Use the connector whose tools are named `mcp__15bc3ba0-da95-47d8-870b-868acbc28ed0__notion-*` (fetch, search,
  create-pages, update-page, create-file-upload). Load them with ToolSearch first. The `plugin:productivity:notion`
  server needs a separate sign-in and is usually unavailable; do not wait for it.
- Pages are private knowledge bases. Advisor notes in full go here, never into a public repository.

## Project knowledge bases

| Project | Root page | Convention |
|---|---|---|
| Catalyst-Essay (`D:\论文-AI4S`) | `Catalyst Economic Leverage Project — 项目知识库`, id `3c4c0ee7c03e813cb569fefc0b1f157e` | numbered sub-pages `NN｜YYYY-MM-DD 主题` (38 = 2026-10-26 manuscript), sub-pages of a page as `NNa`; status callouts stacked at the top of the root, newest first |
| QoI / RhoCodec (`D:\Research\QoI*`, `stloendays/QoI`) | `RhoCodec 项目现状同步（更新至 2026-10-04）`, id `3d1c0ee7c03e81ab85c4dfd2b8cb4340` | dated sub-pages `YYYY-MM-DD→MM-DD 主题` (latest: `2026-10-25→10-26 两轮算法升级`, revision 12); older dated `##` sections at the top of the root are history; from 2026-10-26 a status callout per sync is prepended to the root |

Find a root from any known sub-page: `notion-fetch` on it returns `<ancestor-path>` with the parent's url.

## Collect the content with the script first

Build the sync digest with `scripts/sync_digest.py` from this skill package. In PowerShell, point `$skillRoot` to the installed skill directory and `$projectRoot` to the project checkout:

```powershell
& 'D:/Research/CatalystForge/.venv/Scripts/python.exe' (Join-Path $skillRoot 'scripts/sync_digest.py') $projectRoot
```

Optional arguments are `--since YYYY-MM-DD`, `--doc <pdf/docx> ...` and `--mark`.

The script prints Markdown covering:
- the newest worktree's branch and HEAD;
- commits since the last sync, and files changed per top-level folder;
- open PRs, the first 10;
- the dated `PROJECT_STATE.md` sections newer than the last sync, plus the undated 待办 / pending sections;
- page and word counts of the `--doc` files.

Without `--since`, it starts from the date in `<root>/.sync_state.json`, or from 7 days ago. Pass `--mark` on the
final run, once the page exists. Read that output only, then write the page from it. The same digest serves Tencent
Docs Gist updates and daily summaries.

## Adding a status page

1. `notion-fetch` the root and read the highest sub-page number. Numbers have been reused by mistake (two 23s,
   two 33s, two 34s); take max + 1.
2. Create the page under the root (`parent: {type: page_id}`) with `allow_async: false`, title
   `NN｜YYYY-MM-DD 主题`, and an emoji icon. Content in Chinese:
   - a callout with branch, commit, audit result, word and page counts;
   - file paths and links (GitHub, local PDF, Tencent Docs);
   - abstract in the original language plus a Chinese summary;
   - main results copied from the current source text, never recomputed;
   - changes since the previous status page, read from `PROJECT_STATE.md` and the branch's `PLAN.md`;
   - pending items and the decisions that wait on the user or advisor.
3. Prepend one callout to the root with `update-page` → `insert_content`, `position: {type: start}`, linking the new
   page with a `<mention url="...">`. Do not rewrite or delete the older callouts or pages.
4. Record the new page's url in `PROJECT_STATE.md`.

## Attaching a file

1. `notion-create-file-upload {filename}` returns an upload url and headers that expire in a few minutes.
2. POST the file at once: `curl -s -X POST <upload_url> -H "authorization: <header from the result>" -F "file=@<path>;type=application/pdf"`.
   The answer has `status: uploaded` and `suggested_markdown` (`<pdf source="file-upload://<id>" />`).
3. Put that block into the page content. An unattached upload expires.

**The free workspace takes at most 5 MiB per file**, and the error arrives only after the POST
("File size of 10.548 MiB exceeds the limit of 5 MiB", 2026-10-26). For a manuscript, shrink a copy with
`scripts/shrink_docx.py` from the shared `windows-office-toolchain` skill, and export its PDF with that skill's `scripts/render_docx.ps1`
(4.7 MB for a 47-page manuscript with 16 figures), and say on the page that the attachment is the compressed copy.
Each upload id serves one POST; a failed POST needs a new `create-file-upload`.
