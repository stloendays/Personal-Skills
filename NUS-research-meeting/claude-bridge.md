---
name: nus-research-meeting
description: Plan, diagnose, validate, monitor, archive, or report the user's NUS Rh-CeO2 / Dynamic-SMSI VASP work on Vanda/PBS, including CeO2, Rh/Rh3 structures, CeOx layers or clusters on Rh(111) and CeO2(111), H or CH4 adsorption, C-H cleavage end states, ordinary NEB and CI-NEB, Bader/DOS, convergence, restarts, energy definitions, Figure 2d, and the group-meeting (组会) decks, speaker notes, parameter slides and OVITO structure figures. Holds the supervisor's and the user's binding rules and every VASP/monitor pitfall met so far.
---

# NUS research meeting bridge (Rh-CeO2 VASP work and group-meeting reports)

This is a Claude-compatible bridge. The canonical detailed skill remains
read-only at:

`C:\Users\ASUS\.codex\skills\reproduce-rh-ceo2-vasp\SKILL.md`

Before acting, read that file and only the references it routes for the current
task. Also read the project root `AGENTS.md` and `PROJECT_STATE.md`. The nearest
project rules supersede stale historical text in older README/status files.

## Non-negotiable gates

- Codex and Claude coexist; do not modify the canonical Codex skill during
  ordinary Claude work.
- For every Vanda CPU job, refresh the allocation with the user's
  helper as the project AGENTS.md says
  (`ssh vanda 'bash "$HOME/hpc_login.sh" > /dev/null 2>&1; hpc project'`,
  never read the script or print its output; ask the user for
  `ssh -tt vanda amgr login` only if the helper fails), then require fresh
  `hpc project` evidence for the line's code and `junbotong`, positive balance,
  the exact `#PBS -P` line, and post-submit accounting (`qstat -f` shows the
  same project). Codes: Rh-CeO2 paper reproduction `CFP03-CF-126`;
  Dynamic-SMSI personal topic stage 4 onward `CFP04-CF-046`. Never copy
  credentials and never silently use a personal allocation.
- **For any Dynamic-SMSI operation, follow `references/dynsmsi-howto.md`** (step-by-step
  procedures with exact commands: status, resume, accept, build endpoint, dist.pl
  NEB check, NEB build/resume/review, cluster problems, records). It and the
  playbook have identical twins in the Codex skill
  (`dynsmsi-howto.md`, `dynsmsi-vasp-playbook.md`); after editing one, copy it
  over the other. Project-wide entry point: `ComputeChem\AGENTS.md`.
- **Before any Dynamic-SMSI calculation, read `references/vasp-workflow-playbook.md`**:
  the supervisor's rules (cluster = amorphous, layer = crystalline, ISPIN 2,
  ordinary NEB before CI-NEB, follow the weekly plan literally), the user's
  input contract (ENCUT 450, no MAGMOM without literature, ISMEAR 1/0.10 relax
  and 0/0.05 final single point, z = 0 with >= 15 A vacuum, references rerun
  with the same settings, CFP04-CF-046), the standard A/B/C stage chain and
  acceptance gates, and the dated table of every SCF, geometry, script,
  monitor, NEB and connectivity failure with the rule it produced.
- **Every NEB starts with a VTST `dist.pl` endpoint check on Vanda** (user
  2026-11-10): raw and H-matched IS-FS distance, image spacing, and which atoms
  carry it (playbook "NEB endpoint check"). For a first C-H cleavage only the
  transferred H may travel far; a CH3 that moves about 2 A or more sideways
  (D9 -> D7, B5b -> B12) means the FS is not the neighbouring elementary
  product - rebuild the FS, interpolate with IDPP (`build_neb.py`), and never
  hand-build keyframes or interpolate by hand.
- Read-only diagnosis is allowed. Submission/continuation needs the user's
  authority for the particular calculation and all live gates.
- New project PBS scripts use 72 hours walltime with the watchdog at 250200 s
  (user rule since 2026-09-22).
- Binding project rules (GitHub `stloendays/Computational-Chemistry` README):
  ISPIN = 2 in every stage, ENCUT = 450 eV for every new calculation, slab bottom
  plane at z = 0 with >= 15 A vacuum above; the supervisor's `discussion
  progress` document defines the workflow.
- Use immutable attempt directories and the five evidence statuses defined by
  the canonical skill.
- Require final electronic convergence, full force/movement/constraint audits,
  restart identity, and comparable `LREAL=.FALSE.` statics before final claims.
- Preserve Figure 2d H adsorption and EEI definitions; do not replace them with
  a generic metal-support binding energy.

Bundled validators and references remain available under the canonical Codex
skill directory. Treat them as read-only shared tooling; copy to a new Claude
development location before any requested modification.

## Group-meeting decks

For any deck, speaker notes, parameter slide, literature screenshot, Dropbox
upload or deliverable package, read `references/group-meeting-deck.md` in this
skill first. Its main rules:

- The title slide is centred, every slide carries its real page number, and
  the slide text is in English.
- Speaker notes are written by default, with the English paragraph first and
  then the Chinese paragraph.
- There is one "INCAR: key parameters" slide. It has no full INCAR, no
  technical tags, no job-script/acceptance slide and no stage A.
- Anything set from a source carries a screenshot of that source.
- Every page is checked in the `Export-Slides.ps1` PNG export.

## Structure figures: framing contract (user-set 2026-09-19, revised 2026-09-24)

Acceptance criteria, not preferences. The 2026-09-19 "drawing box with ~3 A of
vacuum" rule was withdrawn on 2026-09-24: a shortened box reads as the cell and
showed 3-4 A of vacuum on models that have 19-20 A ("上面的真空层真的没有15埃啊").

- **The frame is the calculation cell.** Keep the real c (30 A for the
  stage-2/3 slabs); the empty space above the slab is the vacuum that was
  computed. Never cut the box short. After rendering, measure "frame top to
  highest atom" and report it.
- **Two styles coexist** (user, 2026-09-24); neither replaces the other:
  - white-background style, `DynSMSI_stage2_interfaces_20260910/results/render_stage2.py`:
    colour-coded bonds, faded Rh-Rh, bond-length labels from `labels.json`,
    side + top views, atoms placed as Materials Studio does (bottom atom centres on the bottom line; the 0.6 Å offset of 2026-09-17/19 was replaced on 09-24);
  - Materials Studio style, `.../results/render_ms_style.py`: black background,
    thin white cell lines, CPK/Jmol element colours, MS ball-and-stick sticks
    coloured half-and-half by atom (`--nobonds` gives plain balls), one front
    view along a1. Arrangement as MS draws a cell: no centring shift, the slab
    re-zeroed to z = 0 so the bottom atoms are centred on the bottom line,
    atoms at in-plane fractional 0 also drawn at 1, never duplicated in z.
- Free-standing films (~2 A thick in a 30 A cell): side view without a frame,
  cropped to the atoms; top views keep the in-plane cell.
- One field of view per family of systems so the pictures stay comparable; the
  slide computes the picture height from its width budget.
- Pitfall: in-plane centring that takes fractional coordinates modulo 1 must run
  **after** the z translation, otherwise the structure is torn apart in z.
- Always export the finished deck to PNG with
  `C:\Users\ASUS\Desktop\Export-Slides.ps1` and look at every page before
  delivering.

