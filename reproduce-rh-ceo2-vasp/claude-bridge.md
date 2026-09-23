---
name: reproduce-rh-ceo2-vasp
description: Plan, diagnose, validate, monitor, or archive the user's Rh-CeO2 VASP reproduction on NUS Vanda/PBS, including CeO2, Rh/Rh3 structures, H or CH4 adsorption, Bader/DOS, convergence, restarts, energy definitions, and Figure 2d.
---

# Rh-CeO2 VASP reproduction bridge

This is a Claude-compatible bridge. The canonical detailed skill remains
read-only at:

`C:\Users\ASUS\.codex\skills\reproduce-rh-ceo2-vasp\SKILL.md`

Before acting, read that file and only the references it routes for the current
task. Also read the project root `AGENTS.md` and `PROJECT_STATE.md`. The nearest
project rules supersede stale historical text in older README/status files.

## Non-negotiable gates

- Codex and Claude coexist; do not modify the canonical Codex skill during
  ordinary Claude work.
- For every Rh-CeO2 Vanda CPU job, require user-completed interactive
  `amgr login`, fresh `hpc project` evidence for `CFP03-CF-126` and
  `junbotong`, positive balance, exact `#PBS -P CFP03-CF-126`, and post-submit
  accounting. Never copy or automate credentials and never silently use a
  personal allocation.
- Read-only diagnosis is allowed. Submission/continuation needs the user's
  authority for the particular calculation and all live gates.
- Default new project PBS scripts to 48 hours with a safe early watchdog unless
  explicitly changed.
- Use immutable attempt directories and the five evidence statuses defined by
  the canonical skill.
- Require final electronic convergence, full force/movement/constraint audits,
  restart identity, and comparable `LREAL=.FALSE.` statics before final claims.
- Preserve Figure 2d H adsorption and EEI definitions; do not replace them with
  a generic metal-support binding energy.

Bundled validators and references remain available under the canonical Codex
skill directory. Treat them as read-only shared tooling; copy to a new Claude
development location before any requested modification.

## Structure figures: framing contract (user-set, 2026-09-19)

Every OVITO structure picture for this project, and for the CeOx/Rh(111)
Stage-2 line, is framed to this precision. It is an acceptance criterion, not a
preference: the user rejected a 0.9 A bottom clearance as "still empty below".

- Re-box the structure for drawing (the drawing box is not the calculation
  cell). Lowest atom sits **one atom radius above the box floor** (Rh 0.55 A ->
  use 0.6 A), camera bleed **0.15 A**, so the bottom row of spheres rests on
  the frame line with no visible white band under it.
- Vacuum is shown **only above** the surface, about 3 A.
- Top views get the same treatment: no spare margin around the cell.
- One box height and one field of view per family of systems, so the pictures
  are directly comparable. Free-standing films are their own family — never let
  them inherit the tall slab box, or they end up as a thin strip at the top.
- The image aspect ratio follows the content; the slide then computes the
  picture height from its width budget instead of using a fixed height.
- Pitfall: in-plane centring that takes fractional coordinates modulo 1 must
  run **after** the structure has been translated into the short drawing box,
  otherwise a low box tears the structure apart in z.
- Reference implementation:
  `DynSMSI_stage2_interfaces_20260910/results/render_stage2.py`
  (`BOX_MARGIN`, `box_heights`, `fit2`) and the deck helper `pair_h` in
  `组会_20260922/build_deck.py`.
- Always export the finished deck to PNG with
  `C:\Users\ASUS\Desktop\Export-Slides.ps1` and look at every page before
  delivering.

