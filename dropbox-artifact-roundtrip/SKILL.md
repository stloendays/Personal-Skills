---
name: dropbox-artifact-roundtrip
description: "Round-trip binary files (PPTX, DOCX, PDF) through the Li group Dropbox (LiGroup@NUS) without the local Dropbox client: find the newest cloud version with the Dropbox connector, download it through a temporary link, edit a dated local copy, check nobody changed the cloud copy meanwhile, upload through the user's signed-in Chrome with a synthetic drop (no mouse, no file dialog), and confirm the upload by matching Dropbox's content_hash. Also holds what may and may not go into the group Dropbox. Use for 传 Dropbox, 上传到 Dropbox, 放到 Dropbox, 从 Dropbox 拉, 从云端看, 云端最新版, 我在云端改了, 组会 PPT 放 Dropbox, Slides 文件夹, 同步计算输入到 Dropbox."
---

# Dropbox artifact roundtrip

The user's group-meeting decks and calculation inputs live in the Li group Dropbox. Three facts shape every round trip:

- **The Dropbox connector cannot write binaries.** `create_file` writes new text files only; it cannot upload a .pptx
  or overwrite an existing file (found 2026-09-23).
- **There is no working local client.** `D:\Dropbox\LiGroup@NUS` is a stale copy: the newest deck in it is
  `组会8.13_TONG.pptx` (2026-08-13), and no `Dropbox.exe` is installed (checked 2026-12-03). Never read it as current.
- **The user edits decks in the cloud.** On 2026-09-24 the user changed the text and notes of 7 slides directly in
  Dropbox. A local deck can be older than the cloud one.

## Locations

| What | Where |
|---|---|
| Decks | `/LiGroup@NUS/Group members/TONG Junbo/Slides/` (namespace path `ns:13445940467//Group members/TONG Junbo/Slides`) |
| Web page of that folder | `https://www.dropbox.com/home/LiGroup@NUS/Group%20members/TONG%20Junbo/Slides` |
| Project uploads | `/LiGroup@NUS/Group members/TONG Junbo/script/` (created 2026-08-28) |
| Not for project data | `/LiGroup@NUS/Software and scripts/script/`: the group-wide shared scripts folder |
| Local twin of a deck | the dated meeting folder in ComputeChem, e.g. `DynSMSI_stage2_interfaces_20260910\组会_20260922\` |

## Connector contract

The Dropbox connector's tools, as used in ComputeChem sessions since 2026-09-22:

| Tool | Input that worked | Returns / limit |
|---|---|---|
| `search` | `{"query": "组会", "file_extensions": ["pptx"], "order_by": "last_modified", "max_results": 30}`; exact name: `"search_mode": "title_only"` | ids, paths, `server_modified` |
| `list_folder` | a path or ns path | folder listing, paginated |
| `get_file_metadata` | `{"path_or_file_id": "id:…"}` | `server_modified`, `size`, `content_hash` |
| `download_link` | `{"entries": ["id:…"], "expiration_in_sec": 300}` | temporary single-use `download_url`, plus `content_hash`, `size`, `path_display` |
| `fetch` | an id | text of a file up to 5 MiB; extraction can fail |
| `create_file` | inline text | new text files only |

Not supported by the connector: uploading a binary, overwriting a file in place, saving a URL into Dropbox, permanent
deletion. `delete` moves an item to Dropbox's deleted files and needs the user's yes first.

## Round trip

1. **Find the newest cloud version.** `search` with `order_by: last_modified`, then `get_file_metadata` on the hit.
   Write down its `id`, `server_modified` and `content_hash`.
2. **Download it.** Call `download_link`, then fetch the URL at once, because it works once and expires:
   `curl -sL -o "<local>.bak_<YYYYMMDD>" "<download_url>"`. Save it beside the local deck as `<name>.pptx.bak_<date>`
   (example: `group_meeting_Junbo_0922.pptx.bak_20260923`). This file is the input for the edit, never the older local
   deck.
3. **Edit a dated copy.** Fold the user's cloud wording and notes back into the build script, then write a new dated
   file name. Never overwrite a deck the user edited. Deck rules and the slide check (`Export-Slides.ps1`, look at
   every page) are in `NUS-research-meeting/references/group-meeting-deck.md`, "Regeneration and delivery".
4. **Re-check the cloud before uploading.** `get_file_metadata` again. If `server_modified` changed since step 1,
   the user edited it meanwhile: go back to step 1.
5. **Upload without the mouse.** Follow `quiet-debugging/SKILL.md`, "Recipe: upload a file without the native
   picker": Chrome connector `file_upload` into `#uploader-file-field` on the folder page, then a synthetic
   `dragenter`/`dragover`/`drop` with a `DataTransfer` built in `javascript_tool`. A whole folder tree goes the same
   way with a fake `FileSystemEntry` tree. If Chrome is closed or the connector says "not connected", run
   `chrome-autolaunch` first.
6. **Confirm the upload.** `get_file_metadata` on the uploaded file and compare its `content_hash` with the local
   file's. Dropbox's hash is the SHA-256 of the concatenated SHA-256 digests of each 4 MiB block:

   ```bash
   cfpy -c "import hashlib,sys;f=open(sys.argv[1],'rb');print(hashlib.sha256(b''.join(hashlib.sha256(b).digest() for b in iter(lambda:f.read(4194304),b''))).hexdigest())" "<local file>"
   ```

   Checked 2026-12-03: it reproduces the recorded hash `e3e0a671…c136` of `group_meeting_Junbo_0922.pptx.bak_20260923`.
   Equal hashes mean the cloud bytes equal the local bytes; no second download is needed.

Done means: the cloud file's `content_hash` equals the local file's, it sits in the intended folder under the intended
name, and the user gets the Dropbox path in Chinese.

## What goes into the group Dropbox

- **Ask before uploading.** The group Dropbox is shared with the group, so an upload is outward-facing (ComputeChem
  `AGENTS.md`: ask before "uploading to Dropbox"). Confirm destination and scope before a bulk copy.
- **Minimal inputs only** (user, 2026-09-28: "最简即可，不要太多废话，不要上传无关的py脚本，作图的脚本也不用，以后记住了，在提交dropbox的时候"):
  the deck, INCAR, KPOINTS, POSCAR, a POTCAR species note and the job script. No .py files, no plotting scripts, no long
  README; at most a few-line parameter summary.
- **Never POTCAR.** It is the group's licensed VASP file and stays on the Vanda account. After a folder upload, list the
  destination with `list_folder` and check that no `POTCAR` is in it.
- **No stage-A material** (spin single-point pre-convergence inputs) anywhere the supervisor sees it.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `create_file` cannot take the .pptx | The connector writes text only | Upload through the Chrome page (step 5) |
| File set into `#uploader-file-field`, nothing uploads | Dropbox starts uploads only on a drop; a `change` event is ignored | Dispatch the synthetic drop (step 5) |
| Connector `file_upload` refuses the file | The tool's 10 MB cap per call | Large decks happen (`组会8.13_TONG.pptx` is 14.9 MB). Shrink embedded images first; otherwise use the native picker with computer-use as `quiet-debugging` allows, after saying so in one line |
| `file_upload` fails on the path | Very long OneDrive path | Copy the file to a short path such as `D:\s7up` first |
| The user's slide edits vanished | The deck was rebuilt from the local copy instead of the cloud one | Always start from the step-2 download; re-check `server_modified` before upload |
| The download URL returns an error | The link is single-use and expires (300–600 s) | Call `download_link` again and fetch immediately |
| A same-name upload shows no "replace" prompt | Dropbox stores it as a new version; old versions stay in its version history | Expected; prefer a new dated name for a user-edited deck anyway |
| The local `D:\Dropbox` copy looks current | It stopped syncing in August 2026 | Use the connector for anything current |

The original Codex/ChatGPT version of this skill (2026-10-15) was committed as error stubs with no content; this text
was rebuilt on 2026-12-03 from the ComputeChem records.
