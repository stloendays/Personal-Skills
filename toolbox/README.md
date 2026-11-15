# Token-saving toolbox (2026-10-27)

## Desktop tools added 2026-11-15

- [`cdesktop-launcher/`](cdesktop-launcher/README.md): cdesktop + API-YES one-click entry, duplicate-launch prevention, health checks, Claude update helper, context wrapper and backup-preserving installer. ZIP on Baidu and GitHub release `tools-2026.11.15`.
- [`baidu-token-manager/`](baidu-token-manager/README.md): personal authorization and token import, plus own-app device authorization and scheduled automatic refresh. All five source files are included; runtime secrets remain local.
- [`../nus-fetch/`](../nus-fetch/README.md): the existing skill now includes the complete current downloader source under `tool/`. The earlier NUS Library GUI/MCP is already in `mcp/nus-library-mcp`.

**Origin.** A 60-day audit of Claude Code transcripts (166 sessions) found two main token sinks:
- reading images: 4,758 reads, about 6 M tokens; one figure was read 20 times unchanged;
- rewriting the same scripts for every stage or episode: about 18 k lines of near-duplicate monitors, deck builders
  and video scripts.

Each tool below replaces one recurring manual routine. Each was verified against the scripts it replaces or on real
data before it was installed.

| What it replaces | Tool | Where | How to use | Verified |
|---|---|---|---|---|
| Long venv paths plus `PYTHONIOENCODING` on every command | `cfpy`, `tvpy`, `ovpy`, `purpy` | `toolbox/bin/` → `C:\Users\ASUS\.local\bin` | `cfpy script.py` (CatalystForge venv), `tvpy` (TonyVideo), `ovpy` (OVITO), `purpy` (PUR bridge); UTF-8 I/O | Run in Git Bash and PowerShell |
| Reading every produced image in full, repeatedly | **`vcheck`** (skill `visual-check`) | `visual-check/` | `vcheck <img/pdf/dir> --rules figure\|slide\|frame\|screenshot [--sheet]`, then read `preview.jpg` once and only the flagged crops | 36 real inputs: findings 375 → 15 after calibration; unchanged re-run 0.24 s; image tokens ~65 k → ~10 k |
| Re-reading byte-identical images in one context | `image-read-dedupe.js` hook | `toolbox/hooks/` → `~/.claude/hooks` | PreToolUse `Read` + PostCompact in `~/.claude/settings.json`; a repeat Read within 2 min goes through | Pipe test and a live blocked re-read |
| `ssh vanda 'qstat …; grep F= OSZICAR …'` one-liners for "计算进度" | **`vstat`** | `vanda-hpc/scripts/vaspmon/` → Vanda `~/bin/vstat` | `ssh vanda 'vstat /scratch/junbotong/<campaign>/inputs'`: one table of jobs, ionic/SCF steps, E, Fmax, convergence, quota and allocation, in ~7 s | Live on the stage-7 campaign (20 jobs) |
| A new ~850-line monitor per VASP campaign | **`vaspmon`** runner + generic local monitor and takeover | `vanda-hpc/scripts/vaspmon/` | `campaign.json` + optional hooks module; `new_campaign.py` starts one | Stage-7 port (296 lines) gave a report identical to the 862-line monitor on all 20 live jobs |
| A new 500–1100-line `build_deck.py` per group meeting | **`deckkit`** | `NUS-research-meeting/scripts/deckkit/` | Slide kinds (table, figure, structure states, INCAR parameters, literature, comparison, energy diagram, placeholder); `check.py` for the formatting rules plus a contact sheet | The 29 Oct deck rebuilt identically (`compare.py`: no differences); checker 17 real findings |
| Copying `render.mjs` / `voice_ix.py` / `mix.py` into every video episode | **`studio.py`** with a style registry | `stloendays/tony-video-studio`: `studio/`, `studio.py` | `tvpy studio.py new/voice/render/music/mix/check/all --ep <folder>`; style = `studio/styles/<name>.json`, episode overrides in `studio.json` | lowgpa and dusklake_v2 renders pixel-identical; mix within 0.0 LU; `timing.js` byte-identical |
| Hand-assembling Notion, Tencent Docs or Gist sync content | `sync_digest.py` | `notion-sync/scripts/` | `cfpy sync_digest.py <project root> [--since] [--doc] [--mark]`: commits, PRs and PROJECT_STATE changes since the last sync, from the newest worktree | AI4S and QoI |

Also set up the same week:
- **REA (Reverse Engineer Anything)**, a third-party MCP and CLI from `morluto/rea`, version 6.8.0, registered for
  Claude Code. Its measured Apple web-motion timings are in `apple-style-trailer/references/apple-web-motion.md`.

## Install on a fresh machine

1. Copy `toolbox/bin/*` to `C:\Users\ASUS\.local\bin`. That folder is on `PATH`.
2. Copy `toolbox/hooks/image-read-dedupe.js` to `~/.claude/hooks/`, then add two entries to `~/.claude/settings.json`:
   - `PreToolUse` with matcher `Read`;
   - `PostCompact` with matcher `manual|auto`.
   Each runs `"D:/Download/nodejs/node.exe" "C:/Users/ASUS/.claude/hooks/image-read-dedupe.js"`.
3. Install skills by copying their folders to `~/.claude/skills/`.
4. On Vanda, install vaspmon:
   `scp -r vanda-hpc/scripts/vaspmon vanda:~/bin/vaspmon && ssh vanda 'ln -sf ~/bin/vaspmon/vstat ~/bin/vstat'`.

## Not built yet

These came from the same audit:
- QoI monitors onto `vaspmon`;
- a one-command manuscript build and check;
- a cross-repository progress digest, partly covered by `sync_digest.py`;
- a one-step `rea-web <url>` wrapper.
