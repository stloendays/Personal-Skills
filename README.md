# Personal Skills

Personal ChatGPT Skills maintained for Junbo Tong.

Last synchronized: 2026-09-20

## Current personal skills

| Skill | Purpose | Status |
|---|---|---|
| `junbo-cv-tailor` | Role-specific CV/resume generation and audit using Junbo's evidence database and mandatory formatting/content rules. | Active |
| `junbo-scientific-writing` | Publication-first scientific manuscript writing, evidence/provenance control, statistics/model parity, equations, figures, Agent benchmark reporting, and export QA. | Active |
| `junbo-research-gist` | Figure-led Chinese advisor-facing research GIST documents with canonical-story, evidence, reference, and numeric-version control. | Active |
| `modular-slide-builder` | Reference-first modular PPT construction: blueprint -> independent transparent modules -> editable assembly -> visual QA -> asset ZIP. | Active |

## Repository structure

Each skill is stored in its own top-level directory and contains its installable source structure:

- `SKILL.md`
- `agents/openai.yaml`
- optional `references/`
- optional `scripts/`
- optional `assets/`

These are the current installed personal Skills. Built-in OpenAI Skills and third-party/plugin Skills are intentionally excluded from this repository.
