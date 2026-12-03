---
name: pc-cleanup
description: Clean up the user's Windows C:/D drives the way they want it done — read-only scan for duplicates, history versions, obsolete installers, finished-task folders and junk; archive the worth-keeping history to Baidu Netdisk (MCP, unpacked) or a private GitHub repo; verify; then delete only the rows the user picks. Use for 电脑清理, 清理C盘/D盘, 磁盘空间, 历史重复文件, 废弃数据, 没用的软件/安装包, 已完成任务的文件, 上传到百度云/网盘归档, 释放空间, 查找和恢复已归档的文件.
---

# PC cleanup (C:/D drives)

Distilled from the 2026-10-04 cleanup: about 64 GB freed, about 4.6 GB archived to Baidu and 246 MB to GitHub. The per-file record of that run is in `C:\Users\ASUS\Downloads\disk_audit_20261004\ARCHIVE_LOG.tsv`.

## Find an existing archive

`C:/Users/ASUS/.ai-shared/baidu-archive-index/` holds the local-only `baidu-archive-index.md` summary and `baidu-archive-files.tsv` file catalogue. Search the original path, filename or cloud path with `rg`, then verify the actual file in the recorded cloud directory. For new verified uploads, record SHA-256 when available, actual cloud path, size, fs_id and local disposition. Keep catalogue files outside Git and preserve stable cloud archive paths.

## The user's preferences

1. **Archive first, then delete.** History and finished work go to the cloud before anything local is removed.
   - Baidu Netdisk through MCP is the default.
   - A private GitHub repo is used for research folders with hundreds of small files.
   - Google Drive is also acceptable.
2. **"记得解压": the cloud copy is unpacked.**
   - Extract zips locally and upload the files with the folder structure kept. Example: `/解压归档/<name>/...`.
   - Exception: a zip with thousands of entries stays packed. Say so in the report. Example: `Tony.zip`, 5018 entries, went to `/快照压缩包/`.
3. **Delete only what the user names.**
   - Present candidates as a table: item, path, size, why it is safe.
   - The user replies with the rows to delete.
   - Uploading was requested; deleting is a separate approval.
   - Uploaded local originals stay until the user names them.
4. **Execute the batch in one pass**, then report the result in Chinese.
   - Report what moved where, what was deleted, and free space on C:/D before and after.
   - No caveat paragraph at the end.
5. **Correct a wrong earlier claim plainly.** Example: "Tony.zip 我上一轮说错了：它并没有被 git 历史覆盖……". Then fix it, for example upload before deleting.

## Workflow

0. **Check for an orphaned session.** After a cdesktop restart or a "继续", look for another
   `claude.exe -p --permission-mode=bypassPermissions` process with an earlier start time. Also look for files in the working folder that this context did not write. Two agents on one cleanup re-upload files and delete each other's staging folders. Stop the stale one first.
1. **Scan read-only** with `scripts/scan.py`.
   - It builds directory sizes, large files (≥ 200 MB), verified duplicate groups (blake2b, full hash for big groups) and version-pattern hits.
   - It skips reparse points, so OneDrive, Dropbox and BaiduSyncdisk placeholders are not counted.
   - Run it with an existing interpreter, e.g. `D:\Tools\render-venv\Scripts\python.exe`. It takes about 15 min for C:+D:, so run it detached or poll the process.
   - `scripts/report.py dirs|dups|large|pat` prints the summaries.
2. **Classify every candidate** using the table below. For each one, verify the reason it is safe:
   - Installers: cross-check against the installed-programs list (Uninstall registry keys, `DisplayVersion`).
   - Duplicates: same hash.
   - Worktrees: the branch is on origin, `git status` is clean apart from `__pycache__`, and the nested clones have no commits ahead of upstream.
   - Snapshot zips: blob-level comparison against git history (see "Verify before deleting").
3. **Upload** (see "Upload mechanics"). Write a manifest: original path → cloud path, size, status.
4. **Verify the cloud copies.**
   - Baidu: `file_list` sizes match local sizes. The listing is paged by 10, so use `page`.
   - GitHub: `git ls-remote` equals local HEAD, the remote tree blob count matches, and the repo is private.
5. **Report.** Give two tables: what was archived, and the delete candidates with sizes. Ask which rows to delete.
6. **Delete the approved rows.**
   - Delete with explicit literal paths only.
   - For worktrees, use `git worktree remove <verified-path>` after the checks above. Prune only stale Git worktree registrations.
   - Show free space before and after.
   - Write the final local disposition to the batch log. For Baidu batches, update the manifest at its existing location and update the successful mappings in the local archive catalogue.

## Weekly monitor and worktree usage

Before manual cleanup, check whether the `pc-cleanup-weekly` monitor is configured and read its latest `STATUS.md` and `candidates_worktrees.tsv` under `D:/Tools/pc-cleanup-weekly`. Existing automatic categories were approved separately. Keep this skill to the requested cleanup scope.

For duplicate space estimates, collapse hard links using file IDs on the same volume. The scan's raw total may count several names for one allocation, especially between the uv cache and Python environments. For worktrees, verify branch commits on a permitted remote, tracked/ignored/untracked state, running jobs, and monitor references. Archive any needed local context first, and remove a verified clean worktree with Git.

## Candidate catalogue (seen on this machine)

| Category | Typical objects | Action |
|---|---|---|
| Runaway logs | `%APPDATA%\kingsoft\office6\OfficeSpace\log\qing_*.log`: WPS cloud-sync logs, 43 GB, growing ~3 GB/day | Delete; never upload logs |
| Obsolete installers | `D:\Download\*.exe` for installed or superseded versions; installer folders of installed software (Materials Studio, Origin2024, Cisco); `C:\ProgramData\WPS\Installers\*`; `C:\Users\ASUS\Downloads\OfficeSetup.exe` | Upload to `/旧安装包`, then delete on approval |
| Old app versions | `D:\WPS Office\<old version>` beside the running one (check `Get-Process` paths) | Delete |
| Broken or leftover envs | `*\.venv_broken_*`; `.cache\codex-runtimes\codex-runtime-install-*\*.tar.gz` | Delete; grep configs for references first |
| Document version series | `Gist 工作文档 v1..v4`, `*_v2`, `(1)` copies, finished coursework (CM5198), past tailored CVs in `D:\Download` | Upload to `/文档历史版本`, `/求职简历历史版本` |
| WPS auto-backups | `%APPDATA%\kingsoft\office6\backup\*` (historical versions of edited docs, ~1.2 GB) | Upload to `/WPS自动备份`; skip `.ini`/`.bk` |
| Finished-task folders | `D:\Research\QoI-final4-local`, `QoI-mechanism-*`, old agent worktrees under `D:\Research\QoI\.claude\worktrees` | results/logs/provenance to the private GitHub repo; venvs and caches are not archived |
| Snapshot zips | `D:\Database\Tony.zip`, `*_v1.0.zip` project snapshots | Verify git coverage; upload (unpacked when small) before deleting |
| Caches | `D:\Tools\uv-cache`, `.claude-science\conda\pkgs`, `AppData\Local\npm-cache`, `.pnpm-store` | Regenerable; offer to clean, do not upload |
| WeChat data | `D:\VX聊天记录\xwechat_files` (~32 GB; see "WeChat data" below) | Archive to Baidu incrementally into the user's existing tree; delete locally only on explicit approval |
| Verified duplicates | `QoI-ext-cache\densities` vs worktree caches; zip vs extracted sibling folder | Keep one copy |

## Never touch

- **Assistant state and history:** preserve Codex and Claude profiles, project history, session archives, configuration, credentials and sidebar state.
- **Cloud-synced roots:** the OneDrive, Dropbox and BaiduSyncdisk link roots.
- **Live repositories:** the `D:\Database\Tony` repo itself, and any active project repo or worktree (dated today or yesterday).
- **System folders:** `Program Files`, Windows, and the driver stores (`C:\eSupport`, the Windows Installer cache `Downloaded Installations`).
- **Never upload credential-bearing files:** Desktop `API-KEY*.txt`, `github-recovery-codes.txt`, `baidu.txt`, `id_*`, and sheets named like `代码_ssh_github_*`. Record them as "skipped: may contain credentials".

## WeChat data

The user wants WeChat history archived to Baidu Netdisk (user, 2026-10-19: "微信聊天记录可以上传到百度云盘呀").

**Local layout:** `D:\VX聊天记录\xwechat_files`, about 32 GB, moved to D: on 2026-07-13. As a result most local mtimes read 2026-07-13, so mtime cannot tell what is new.
- `Backup\wxid_j4jkl08ji2f722\...` (~17 GB): the phone chat-history backup.
- `wxid_j4jkl08ji2f722_b34a\msg\file\<YYYY-MM>` (~6.7 GB): received files.
- `msg\video\<YYYY-MM>` (~2.6 GB).
- `msg\attach\<hash>` (~4.9 GB): images.
- `db_storage` (~0.5 GB): encrypted message databases. Copy them only while WeChat is closed, because they are locked and change constantly.
- Do not archive `cache`, `temp` or `apm_record`.

**What is already in the cloud** (checked 2026-10-19; the user made both copies themselves, not through Claude):
- `/来自：本地电脑/VX聊天记录/xwechat_files/`: a Baidu desktop-client backup from 2026-07-02 with the same tree as local. It is **partial**:
  - `msg/file` holds only 2022-09 … 2024-02, 18 months; local runs to the current month;
  - `msg/video` is missing;
  - `db_storage` holds only bizchat/MMKV/session/message.
- `/来自：微信备份/`: 14 images from WeChat's own "backup to netdisk" feature, 2026-04-29.
- The 2026-10-19 incremental upload recorded successfully copied months and exceptions in the local archive catalogue. Consult the catalogue for exact paths and recheck the live cloud inventory before resuming.
- Still missing from the cloud: `msg/video` (~2.6 GB), `msg/attach` (~4.9 GB) and `Backup` (~17 GB). These go through the desktop client.
- For the next increment, start from the month after the newest cloud `msg/file` folder.

**How to archive:**
1. Compare local folders with the cloud tree first, by month folder name and by file name plus size; the listing is paged by 10. Upload only what is missing.
2. Upload into the same `/来自：本地电脑/VX聊天记录/xwechat_files/...` paths, so the archive stays one tree.
3. Choose the route by volume:
   - The MCP uploader (~1.2 MB/s, one file per call) suits month folders and a few hundred files.
   - The missing bulk (~15 GB, tens of thousands of attach images) suits the Baidu desktop client's folder backup. That is the user's own route; resuming it in the client finishes the tree.
   - Afterwards, verify the result with MCP listings.
4. Local deletion of WeChat data needs the user's explicit approval, after the cloud copy is verified. Prefer WeChat's own 设置 → 存储空间 → 管理 over raw file deletion, so the chat index stays consistent.

## Verify before deleting

- **Monitors and scripts that reference the path.**
  - Check the current monitors under both assistant tool folders, `D:\Research\Monitor\hub\monitor_hub_projects.json` and running process command lines for the target path.
  - Example: `qoi_ext_monitor.py` hard-coded the WP-C/WP-D worktree paths. Deleting them would have crashed every round (it reads a CSV inside) and risked false restarts.
  - Fix it properly first:
    1. Mark the job `archived`.
    2. Run the replay `qoi_ext_monitor_replay.py`.
    3. Back up the scripts and `state.json`.
    4. Stop and restart the detach job right after a round, with the hub's `start_cmd`.
    5. Confirm the first new round.
- **"Covered by git" claims.** Compare zip entries against `git rev-list --objects --all` blob SHA-1s (`sha1("blob <len>\0"+data)`). Tony.zip predated the first commit by 36 min, and 4604/5018 files were never committed.
- **Running processes.** WPS from which version folder; any python with the target as cwd or argument.

## Upload mechanics

- **Baidu local uploader** (`mcp__baidu_netdisk_local_uploader__upload_file`):
  - one file per call; `remote_path` is the directory, and the filename is appended;
  - serial 4 MB chunks, about 1.2 MB/s, so 1 GB takes about 15 min;
  - issue about 20 calls per message;
  - overwrite mode, so a repeated upload replaces the file instead of duplicating it.
- **Baidu errno 31039 at create:** a content-level block, not the name; renaming does not help. Leave the file local, record it, and rename any placeholder list in the cloud to `_百度拒收未上传的N个文件.tsv`.
- **NFD filenames:**
  - WeChat keeps some names decomposed (e.g. `Programacio`+U+0301`n`), and the uploader normalizes the path to NFC, so it reports "本地文件不存在".
  - Copy the file to a temp folder under `name.Normalize(FormC)`, upload that copy, then delete the temp folder.
- **Pre-upload credential grep:** scan `.pem/.key/.txt/.sh/.py/.env` files for `PRIVATE KEY|api[_-]?key|secret|password|token`. Read the hits before skipping a file, because LAMMPS/shell variables named `token` are false positives.
- **`baidu_netdisk_full` stalls after long upload runs**, and every call then returns "Command failed with no output". Restart it via `/mcp` before the listing check. Meanwhile, each uploader response (`status: success`, `fs_id`, `size` equal to the local size) is the per-file record.
- **No delete tool in the Baidu MCP:** `file_move`/`file_rename` work, but empty leftover folders must be removed in the web UI.
- **Archive root:** `/电脑清理归档_<YYYYMMDD>/` with subfolders `旧安装包`, `文档历史版本`, `求职简历历史版本`, `WPS自动备份`, `解压归档`, `快照压缩包`, plus `ARCHIVE_LOG.tsv` at the root.
- **Server-side data (Vanda):** use `baidu_netdisk_remote` (parallel xpan, 15–25 MB/s); see the vanda-hpc skill. Anything staged on Vanda is removed after the results are back.
- **GitHub archive:**
  - Create a private `stloendays/PC-Archive-<date>` with `gh repo create --private`.
  - Use the local identity `Tony <157110190+stloendays@users.noreply.github.com>`, because there is no global git identity.
  - Stage on D:. Write `README.md` and `MANIFEST_SHA256.tsv` (archive path, original path, size, sha256).
  - Upstream clones are stored as origin + commit + `LOCAL_CHANGES.patch` only.
  - Keep files under 100 MB.
  - Grep for secrets before pushing.
  - Delete the staging folder after verifying.
