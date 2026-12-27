# Personal Skills

Personal Skills maintained for Junbo Tong, across ChatGPT, Codex and Claude Code.

[Codex 与 Claude 共用技能维护](SHARED_SKILLS.md) · [本机技能目录](LOCAL_SKILLS.md) · [安装和版本清单](SKILLS_INVENTORY.json)

Latest tool archive: 2026-11-15 — [`tools-2026.11.15`](https://github.com/stloendays/Personal-Skills/releases/tag/tools-2026.11.15).

## Desktop tools (2026-11-15)

| Tool | Source and instructions | Distribution |
|---|---|---|
| cdesktop + API-YES startup launcher | [`toolbox/cdesktop-launcher`](toolbox/cdesktop-launcher/README.md): desktop entry, startup/update checks, context wrapper and installer | GitHub release attachment and Baidu `/Personal-Skills/releases/tools-2026.11.15/cdesktop-launcher-2026.11.15.zip` |
| NUS paper downloader | [`nus-fetch/tool`](nus-fetch/README.md): complete current Python downloader source, menu, pinned dependencies and regression tests | Git source; the existing [`mcp/nus-library-mcp`](mcp/nus-library-mcp/README.md) GUI/MCP remains available |
| Baidu token manager | [`toolbox/baidu-token-manager`](toolbox/baidu-token-manager/README.md): personal web authorization/import and own-app automatic refresh | Five Windows source files; local credentials and tokens excluded |

Release verification and contents: [`toolbox/releases/tools-2026.11.15.md`](toolbox/releases/tools-2026.11.15.md).

## Global coding rules (2026-10-26)

"入口只校验一次，拒绝重复判空和滥用 try/catch；单次逻辑不乱抽函数，低概率防御先征求同意。" Validate once at the entry point; no repeated null checks or try/catch abuse; no helper functions for one-off logic; ask before adding low-probability defensive code. The full section is in every code-writing skill: `cpp-tool-engineering`, `personal-world-builder`, `research-upgrade-loop`, `figure-studio`, `code-video-studio`, `monitor-script-rules`, and (for partner task files) `team-dispatch`.

## Token-saving toolbox (2026-10-27)

Scripts and hooks that replace recurring manual routines (image checks, VASP status and monitors, group-meeting decks, video pipeline, sync digests, interpreter shortcuts): see [`toolbox/README.md`](toolbox/README.md).

## Current personal skills

| Skill | Purpose | Home | Status |
|---|---|---|---|
| [`matteratlas-dataset-engineering`](matteratlas-dataset-engineering/SKILL.md) | Scientific-computing datasets: real independent calculations, difficult grouped holdouts, accepted-only data releases, reproducible validation, executed notebooks, DOI and branded publication workflows. | ChatGPT / Codex / Claude Code | Active |
| [`rental-house-search`](rental-house-search/SKILL.md) | Verified whole-unit rental search: strict budget, landlord/tenant direct leads, shuttle and metro access, listing freshness, duplicate rejection, cost comparison, original links and Notion tracking. | ChatGPT / Codex / Claude Code | Active |
| [`quiet-mail-forms`](quiet-mail-forms/SKILL.md) | Background Outlook cache search and compact web-form completion without taking the mouse or keyboard. | Codex | Active |
| `dropbox-artifact-roundtrip` | Evidence-gated Dropbox cloud binary editing (PPTX/DOCX/PDF): newest-file resolution, raw-byte handoff, figure citations, validation, safe upload, and incident-based troubleshooting without assuming a local PC. | ChatGPT / Codex | Active |
| `junbo-author-profile` | Junbo Tong's publication name, affiliation (National University of Singapore) and ORCID iD 0009-0006-5158-3471, with ready formats for manuscript author blocks, LaTeX, `CITATION.cff`, Zenodo and BibTeX; email kept out of public repositories. | Claude Code / Codex | Active |
| [`junbo-applications`](junbo-applications/SKILL.md) | Every application and official form in one skill: jobs, study and PhD, entry cards, visas, onboarding and campus forms, with one data source and one form-filling loop. | Claude Code / Codex | Active |
| [`junbo-cv-tailor`](junbo-cv-tailor/SKILL.md) | Role-specific one-page CVs from Junbo's evidence database, with `scripts/check_cv.py` for the written rules and `scripts/check_orphans.py` for the rendered page. Maintained in the private vault (`60_Skills/junbo-cv-tailor`); this copy is a mirror. | ChatGPT / Claude Code | Active |
| `junbo-scientific-writing` | Publication-first scientific manuscript writing, evidence/provenance control, statistics/model parity, equations, figures, Agent benchmark reporting, scientific-value protection, final-stage semantic naming, export QA, the logic-consistency pass, and `references/user-and-advisor-rules.md` (the user's and advisor's dated manuscript rules), and the Overleaf/LaTeX sub-module `references/overleaf-latex.md` + `scripts/overleaf/` (advisor's .bib and one-sentence-per-line conventions, OT-safe batched edits in a shared project, SI as a second root, sn-jnl pitfalls). | ChatGPT | Active |
| `experiment-gap-planner` | Publication-oriented experiment-gap planning: derive evidence-based expected/support/gray/failure ranges, freeze comparable Methods, generate fillable Excel/Word records, and adjudicate whether returned measurements support, bound, contradict, or cannot test the intended claim. | ChatGPT | Active |
| `junbo-research-gist` | Figure-led Chinese advisor-facing research GIST documents with canonical-story, evidence, reference, and numeric-version control. | ChatGPT | Active |
| `modular-slide-builder` | Reference-first modular PPT construction: blueprint -> independent transparent modules -> editable assembly -> visual QA -> asset ZIP. | ChatGPT | Active |
| `cpp-tool-engineering` | Production-grade C++/CMake/Qt tool engineering: stable architecture, desktop productization (icon, tray/background, single instance, settings/logging/installer), multi-agent stacked-PR collaboration, compatibility CI, safe auto-update, packaging and release. | ChatGPT / Codex / Claude Code | Active |
| `monitor-script-rules` | Scheduled monitors: deterministic script for mechanical actions, automatic headless Claude takeover on "需要处理" items, ATTENTION conditions derived from project history and replayed on archived data. | Claude Code | Active |
| `figure-studio` | Publication figures for this machine's research projects: intake table, verified local toolchain (matplotlib, RDKit, OVITO, Origin MCP), per-project style registry, panel composition, silent-failure list, and `assets/advanced.py`: 20 advanced chart types adapted from the hiplot.cn catalogue (raincloud, forest, UpSet, Taylor, parity density, ternary, clustered heatmap, free-energy diagram, ...) with a gallery self-test. | Claude Code | Active |
| `NUS-research-meeting` | Evidence-gated Rh-CeO2 / Dynamic-SMSI VASP work on NUS Vanda/PBS (contract, staged workflow, validators, lessons learned) and the group-meeting reports: deck layout, bilingual speaker notes, key-parameter slide, literature screenshots, structure figures, delivery (`references/group-meeting-deck.md`). `claude-bridge.md` is the Claude Code bridge. Renamed from `reproduce-rh-ceo2-vasp` on 2026-09-30. | Codex (+ Claude bridge) | Active |
| `vanda-hpc` | NUS Vanda/PBS operations across projects: allocation refresh with `~/hpc_login.sh`, per-project `#PBS -P` codes, verified queue table, 72 h + STOPCAR-watchdog template, quota/scratch controls, node-health preflight guard with bounded 15-min requeue (6 attempts), PBS state tracking, pause/resume, cleanup and incident record. | Claude Code | Active |
| `windows-office-toolchain` | docx/pptx/PDF work on this Windows machine without Word, PowerPoint or LibreOffice: WPS COM export with TOC update, per-slide PNG export, pypdfium2 page renders and page search, markdown→docx converter, python-pptx recipes for WPS (real page numbers, grid tables), `scripts/shrink_docx.py` for size-limited uploads, verified silent failures (line endings, stale PDFs, GBK stdout). | Claude Code | Active |
| `delegate-to-claude-code` | Hand a task from a Claude Desktop / Fable session to the local headless Claude Code and get the result back (`ask-claude.ps1`), and running jobs later or unattended (desktop scheduled tasks need their permission mode set or a first "Run now"). | Claude Code | Active |
| `chrome-autolaunch` | Start the user's own Chrome (default profile, outside the caller's job object) when the Claude in Chrome extension reports "not connected", then retry; standing permission of 2026-10-17 to open Chrome without asking (`open-chrome.ps1`). | Claude Code | Active |
| `tencent-docs` | Tencent Docs via Claude in Chrome: upload (shrinking files over 10 MB), checking a converted doc's pages and word count, in-place doc update keeping the link, the pinned Schedule sheet (timeline), quick-access pin, verified silent failures. | Claude Code | Active |
| `pc-cleanup` | C:/D drive cleanup the user's way: read-only scan (`scan.py`/`report.py`: sizes, verified duplicates, large and version-named files), candidate catalogue from this machine, archive-first to Baidu Netdisk (unpacked) or a private GitHub repo with size verification, delete only the rows the user approves, monitor/git-coverage checks before deleting, never-touch list. | Claude Code | Active |
| `nus-fetch` | Journal PDFs through the NUS Libraries EZproxy login with the local `D:\Tools\nus-fetch` tool: OpenAlex search, DOI batches, manifest with DOI/title checks, manual/assist route for bot-checked publishers, Elsevier API, and the saved-login design (password only in Windows Credential Manager, permanent, typed by the tool into NUS ADFS, never seen by an agent). | Claude Code | Active |
| `personal-world-builder` | The personal 3D world "Dusk Lake / 暮色湖畔" (Godot 4.7.2, `stloendays/Myworld`): data-driven layout, terrain pits and keepouts, walk-in buildings and an underground aquarium, swimming, weather/seasons, blocky characters and animals, bilingual sign boards, test/screenshot/benchmark/stacked-PR workflow, and `references/pitfalls.md` (every bug this project hit, cause, and how to avoid it). | Claude Code | Active |
| `quiet-debugging` | Debug, screenshot, benchmark and browse while the user keeps working on the same laptop: never fullscreen, no focus stealing or mouse capture, windows parked off-screen, built-in browser pane, no computer-use; the proven Godot recipe (creation-position clamp, park via the root `Window` node, fullscreen-setting skip, mouse-capture gate) and `scripts/probe-window.ps1`, which measures window exposure, foreground time and cursor clipping of any launched command. | Claude Code | Active |
| `research-brainstorm` | Choosing the next research move in any field: bottleneck accounting weighted by the real population, eleven innovation lenses (change the target, qualify the target, operator-designed methods, closed form for search, method vs container, structure as a predictor, decode-verified guarantees, population consequence, evidence chain, weakness → work item, unification), proven moves from other fields with landmark examples, novelty check against primary literature, scorecard with strongest measured baseline and a kill test, development-only prototypes; QoI/RhoCodec case file. | Claude Code | Active |
| `research-upgrade-loop` | Carrying a chosen move to a revised manuscript end to end without step-by-step approval: delayed start, plan and protocol before confirmatory runs, development/confirmatory split, tests with known answer and reproduction checks, server runs under a generated and replayed monitor with headless finalization, independent recomputation, manuscript revision with audits, GitHub/Notion sync, verified cleanup; pitfalls table (certificate cache keys, re-parsed parameters, side information, GBK, CRLF staging, libpython, flaky SSH). | Claude Code | Active |
| `notion-sync` | Private Notion knowledge bases through the Notion connector: project root pages, next numbered status page, root status callout, PDF attachments within the 5 MiB free-workspace limit. | Claude Code | Active |
| `team-dispatch` | Divide work between the main session and Codex CLI, agy and headless Claude: task files, review duty, quota fallback, partner pitfalls (Codex upgrade, worktree commits, scheduled runs). | Claude Code | Active |
| `visual-check` | `vcheck`: local OCR and pixel triage of produced images (overlap, clipping, small or struck text, contrast), unchanged-image skip, one small preview plus flagged crops; cuts image tokens ~80 %. | Claude Code | Active |
| `figure-tweak` | Make matplotlib paper figures hand-editable in the FigureTweak (论文调图) browser editor and debug it; stale manuscript builds after edits; the user's tweaks are their own commits. | Claude Code | Active |
| `junbo-reporting` | Reporting to the user and writing what he forwards to his advisor: Chinese, short, no AI feel, no internal shorthand, revise from his latest version, internal advisor reports state protocol outcomes, advisor decisions handed back as questions, keeping other sessions informed. | Claude Code | Active |
| `code-video-studio` | The user's code-rendered videos and animations (做动画) in `tony-video-studio` (`D:\Research\TonyVideo`): Canvas `film.html` frame contract, headless-Chrome → ffmpeg render, IndexTTS-2/CosyVoice3 voices with Whisper take picking, numpy score, -14 LUFS mix, house rules (cover = first second, no 句号 on screen, sourced numbers), delivery checks, and a style registry: paper-zine 科普, dark-minimal research, whiteboard walkthrough, manga commentary, Apple-style trailer. | Claude Code | Active |
| `apple-style-trailer` | One style of `code-video-studio`: Apple-launch-style promo trailers — music only, short lines blurring in on white cards on the beat, footage in a rounded screen that grows to full frame, flat illustrations from ChatGPT made against the user's style sample and dissolving into footage, app-icon logo (`assets/logo.js`), bar-grid score, and the ChatGPT image extraction route (`scripts/recv.py`). From the Dusk Lake v0.4 trailer. | Claude Code | Active |
| `nature-figures` | Origin 2024 / originlab MCP recipe for data figures. | Claude Code | Legacy, superseded by `figure-studio` |

## Personal MCP servers

Stored under [`mcp/`](mcp/README.md):

| MCP | Purpose | Form |
|---|---|---|
| `nus-library-mcp` | NUSearch+ search, download through the NUS library proxy, PDF screening; agent-oriented job persistence, `nus_wait_job`, compact status with `nextStep`. | Full source (v0.3.0) |
| `baidu-netdisk-full-proxy` | stdio bridge to Baidu Netdisk's official full MCP service; token only from an environment variable. | Single script |
| `originlab-mcp-patches` | Local fixes and extensions to `garethbeaumo/originlab-mcp` (plot types, export QC, 3D, field notes). | Patch series on upstream |

## Repository structure

Each skill is stored in its own top-level directory and contains its installable source structure:

- `SKILL.md`
- `agents/openai.yaml`
- optional `references/`
- optional `scripts/`
- optional `assets/`
- optional `examples/` (reference implementations)

The [shared skill guide](SHARED_SKILLS.md) documents the single-source install and publication workflow. The [current inventory](SKILLS_INVENTORY.json) lists the installed packages, vendor sources and historical variants.
