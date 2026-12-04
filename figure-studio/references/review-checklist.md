# Reviewing a figure set (your own, or another agent's)

A figure set is reviewed twice: once by code, then by eye at print width. The code pass
(`layout.audit` + `lint.lint`) runs inside `Page.save`, so every rebuild prints it. A clean
code pass is necessary, not sufficient: the eye pass below caught defects no check could.

Worked case: PUR temperature paper, 4 December 2026, three review rounds of a Codex build.
Material is in `D:/Research/Codex-Guidance/guidance/2026-12-04_PUR_figure-teaching/`:

- `compare_Fig2.png` and `compare_Fig4.png` — round 1;
- `round2_before_after/` — round 2;
- `round3_fixes.png` — round 3;
- `review_round2.md` — the written findings.

## 1. Code pass

```python
layout.audit(pg.fig)   # text/legend boxes that intersect
lint.lint(pg.fig)      # the checks below
```

| lint check | What it caught in the PUR set |
| --- | --- |
| `nonlinear_line` | S3a "y = x" drawn from two endpoints on a symlog axis passed y = 0.025 at x = 0.1 |
| `keyless_legend` | "filled ±3 °C open ±1 °C" written as text, no symbols (Figs. 4b, 5a) |
| `title_gap` | 5–10 mm between panel titles and frames, uneven across one figure |
| `empty_band` | 6.5 mm strips under Figs. 1, 3, 5, S1, S3; 10 mm between S1/S2 rows |
| `precision` | "43.75 °C", "49.00 °C" next to "45.0 °C" |
| `twin_series` | measured curve `#1B1B1B` 0.8 pt vs model secant `#474B50` 1.1 pt, read as one line |
| `partial_frame` | side bar panel of Fig. 4c with a bottom spine only |
| `flat_hierarchy` | `print_style()` forcing every text to 8 pt and every frame to 1 pt |

To audit a set that someone else built, replay it without saving. Import the project's draw
functions, build each `Page`, and call `lint(page.fig)`. Run that on the archived earlier version
too: a check that does not fire on the version where the defect was found is not a check.

## 2. Eye pass at print width

Open every PNG at the journal width (183 mm double column), then the final PDF page that embeds
it. For each panel:

1. **Can a reader tell every series apart in greyscale?** Measured data vs model: measured is the
   thin MID-grey trace labelled "measured"; models are dark, dashed or dotted. Raw spikes stay —
   never smooth measured data — they just recede.
2. **Does every encoding have a symbol key?** Filled/open, solid/dashed: draw the marker or line
   sample in the key. When curves converge at one end (ECDFs all reach 1), end labels collide;
   put a line-sample key in the empty corner instead.
3. **Do coincident points stay visible?** Offset one marker along the categorical axis (0.3 of a
   step) — never a nested "open square around a filled circle" that needs a caption sentence.
4. **Is every printed number the frozen value, rounded once?** Round from the stored float, never
   from an earlier label. 43.7451… → 43.7; going through 43.75 gives 43.8, a temperature the model
   never returned. The reviewer who requested "43.75 → 43.8" (Claude, round 2) caused this. Check
   the text against the source table, not against the previous figure.
5. **One title rhythm.** Every panel title sits the same distance above its frame (about 3 mm
   from title baseline to frame in the PUR set) across the whole paper.
6. **One red per panel**, and it marks the observed truth or the one outcome discussed.
7. **Frames:** every data panel is a full 0.6 pt box, auxiliary bar panels included.
8. **Tick labels:** whole words on one line (widen the panel rather than hyphenate "Poly-/ether");
   value labels beside the mark, not on it.

## 3. Writing the review for another agent

- Lead with what is right and must be kept. The next round otherwise regresses it.
- Number the must-fix items, data errors first, each with the file, function and the fix in one
  line of code where possible.
- Attach before/after images at equal scale. An agent copies a picture faster than a paragraph.
- Say what must not change: frozen numbers, `*.tweaks.json`, source workbook (check its hash).
- On return, check the claims one by one against the rendered files and the PDF. Do not trust the
  agent's report table: the round-2 report said "43.8 per your instruction", and that instruction
  was wrong.
