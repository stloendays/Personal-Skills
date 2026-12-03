---
name: nature-writing
description: Draft, restructure, or plan Nature-style manuscripts, sections, figures-as-argument, and initial-submission materials from author-provided scientific claims, results, notes, or Chinese drafts.
---

# Nature writing bridge

This is a Claude-compatible bridge to the versioned Codex writing skill. The
canonical router and its static fragments remain read-only at:

`C:\Users\ASUS\.codex\skills\nature-writing\SKILL.md`

When invoked:

1. Read the canonical router in full.
2. Follow its routing protocol and load `manifest.yaml`, every `always_load`
   fragment, and only the task/paper-type/section/language/journal fragments
   selected for the request.
3. Read the nearest project `AGENTS.md`; in the AI4SCI workspace also read
   `PAPER_AGENT_README.md`, `PROJECT_MEMORY.md`, and update
   `PAPER_OUTLINE.md` before manuscript prose.
4. Never invent evidence. Label missing inputs and keep hypotheses, proposals,
   synthetic examples, and validated results distinct.
5. Use primary/full-text support and bounded wording for novelty.

Do not edit the canonical Codex skill from Claude during ordinary use. If the
user explicitly requests skill development, copy the relevant router/static
tree to a new development directory, preserve provenance, validate it, and
record the divergence.



## Manuscript prose is the last step (user, 2026-10-12)

"你可以改写正文句子，但是一定要是最后再做，其他任务完成之后". Claude may rewrite manuscript, figure-caption and SI
sentences, but only after every other task of the job is finished:

1. First finish the computation, verification, number freeze, figures, Source Data, SI tables and checks.
2. Then rewrite the prose in one pass, using only the frozen numbers, and rerun the manuscript-number audit
   (for Catalyst-Essay: `tools/audit_live_manuscript_truth.py`).
3. While any other task is still open, including the user's own checks or an advisor item that can change a
   number, leave the prose untouched and keep a list of the sentence changes that are due.
