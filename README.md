# Personal Skills

Personal Skills maintained for Junbo Tong, across ChatGPT, Codex and Claude Code.

Last synchronized: 2026-09-30

## Current personal skills

| Skill | Purpose | Home | Status |
|---|---|---|---|
| `junbo-cv-tailor` | Role-specific CV/resume generation and audit using Junbo's evidence database and mandatory formatting/content rules. | ChatGPT | Active |
| `junbo-scientific-writing` | Publication-first scientific manuscript writing, evidence/provenance control, statistics/model parity, equations, figures, Agent benchmark reporting, scientific-value protection, final-stage semantic naming, and export QA. | ChatGPT | Active |
| `junbo-research-gist` | Figure-led Chinese advisor-facing research GIST documents with canonical-story, evidence, reference, and numeric-version control. | ChatGPT | Active |
| `modular-slide-builder` | Reference-first modular PPT construction: blueprint -> independent transparent modules -> editable assembly -> visual QA -> asset ZIP. | ChatGPT | Active |
| `cpp-tool-engineering` | Production-grade C++/CMake/Qt tool engineering: stable architecture, desktop productization (icon, tray/background, single instance, settings/logging/installer), multi-agent stacked-PR collaboration, compatibility CI, safe auto-update, packaging and release. | ChatGPT / Codex / Claude Code | Active |
| `monitor-script-rules` | Scheduled monitors: deterministic script for mechanical actions, automatic headless Claude takeover on "需要处理" items, ATTENTION conditions derived from project history and replayed on archived data. | Claude Code | Active |
| `figure-studio` | Publication figures for this machine's research projects: intake table, verified local toolchain (matplotlib, RDKit, OVITO, Origin MCP), per-project style registry, panel composition, silent-failure list. | Claude Code | Active |
| `reproduce-rh-ceo2-vasp` | Evidence-gated Rh-CeO2 VASP reproduction on NUS Vanda/PBS: contract, staged workflow, validators, lessons learned. `claude-bridge.md` is the Claude Code bridge with the structure-figure framing contract. | Codex (+ Claude bridge) | Active |
| `delegate-to-claude-code` | Hand a task from a Claude Desktop / Fable session to the local headless Claude Code and get the result back (`ask-claude.ps1`). | Claude Code | Active |
| `nature-figures` | Origin 2024 / originlab MCP recipe for data figures. | Claude Code | Legacy, superseded by `figure-studio` |

## Repository structure

Each skill is stored in its own top-level directory and contains its installable source structure:

- `SKILL.md`
- `agents/openai.yaml`
- optional `references/`
- optional `scripts/`
- optional `assets/`
- optional `examples/` (reference implementations)

These are the current installed personal Skills. Built-in OpenAI Skills and third-party/plugin Skills are intentionally
excluded from this repository: the `nature-*` community package installed with `npx skills` (source clone in
`D:\Tools\nature-skills`), the `cdesktop` environment skill, Claude plugin skills, and Codex `.system` skills.
