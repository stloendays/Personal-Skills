# Minimal black-white-gray UI visual system

## Contents
1. Default visual direction
2. Palette
3. Layout and hierarchy
4. Typography and density
5. Controls and surfaces
6. Status and color policy
7. Motion and feedback
8. Monitoring-specific presentation
9. Anti-patterns
10. Acceptance checks

## 1. Default visual direction

For user-facing Windows/Qt interfaces, default to a restrained monochrome visual system unless the existing product brand or user request requires otherwise.

Target qualities:

- minimal;
- modern;
- calm;
- high information density without clutter;
- black/white/gray dominant;
- clear hierarchy through spacing, weight, typography, and contrast rather than decorative color;
- low visual noise;
- functional before ornamental.

Do not introduce gradients, glassmorphism, neon accents, oversized cards, decorative illustrations, or colorful dashboards by default.

## 2. Palette

Use semantic neutral tokens rather than hard-coded per-widget colors.

Conceptual light theme:

```text
background       near-white
surface          white
surface-muted    light gray
border           light neutral gray
text-primary     near-black
text-secondary   dark gray (no light-grey text; user rule)
text-disabled    medium gray
focus            dark neutral outline
```

Conceptual dark theme:

```text
background       near-black
surface          dark gray
surface-muted    slightly lighter gray
border           neutral gray
text-primary     near-white
text-secondary   medium-light gray
text-disabled    darker gray
focus            light neutral outline
```

Keep saturation near zero for ordinary UI. Reserve chromatic color for semantically exceptional states only when it materially improves recognition.

## 3. Layout and hierarchy

Prefer:

- one primary content column/region per view;
- simple left navigation or top-level tab structure;
- consistent 4/8 px spacing rhythm or equivalent token system;
- clear alignment grids;
- limited card nesting;
- separators and whitespace instead of boxed containers everywhere;
- progressive disclosure for advanced controls;
- stable placement of primary actions.

Avoid filling every region with borders. Use grouping through spacing first, thin dividers second, containers only when the boundary matters.

## 4. Typography and density

Use the Windows/Qt system-appropriate UI font unless a product typeface is already established.

Use a restrained scale such as:

```text
page title       20-24
section title    15-17
body             12-14
metadata         11-12
```

Use weight sparingly. Prefer regular/medium text with semibold for titles and critical labels; avoid bolding entire panels.

For engineering/monitoring tools, default to compact-to-comfortable density, not oversized consumer-app spacing. Preserve readability at 100-200% DPI.

## 5. Controls and surfaces

Buttons:

- one visually dominant primary action per local context;
- secondary actions should be neutral/outline/text variants;
- destructive actions should be explicit but not permanently visually loud;
- icon-only controls require tooltips and accessible names.

Tables/lists:

- visible grid lines; no grey zebra rows; never colour a whole column (user rule);
- keep columns aligned and sortable where useful;
- use monospaced text only for IDs, paths, logs, code, hashes, or numeric alignment when it helps;
- highlight selected row with neutral contrast before using accent color.

Panels/cards:

- use cards only for meaningful grouping;
- keep corner radius modest;
- avoid strong shadows; use subtle elevation or border only when necessary.

## 6. Status and color policy

Do not rely on color alone.

Represent state with text + icon + optional restrained color:

```text
Running      icon + label
Waiting      icon + label
Needs action icon + label
Failed       icon + label
Completed    icon + label
```

In the default monochrome system, ordinary states can remain neutral. Reserve limited semantic color for high-value exceptional states such as destructive errors or explicit success confirmation when needed for rapid recognition.

Never turn the UI into a red/green/yellow dashboard by default.

## 7. Motion and feedback

Keep animation short and functional:

- hover/focus feedback;
- panel expansion;
- progress transition;
- non-blocking toast appearance.

Avoid decorative looping animation. Long-running work should communicate progress/status using real state, not indefinite visual motion alone.

## 8. Monitoring-specific presentation

For monitoring/control products, prioritize this visual hierarchy:

```text
status -> progress -> current issue -> current recovery action -> user decision -> evidence
```

Use concise rows/timelines rather than dense card mosaics.

Recommended overview style:

```text
Project / Task             Status          Progress      Attention
-----------------------------------------------------------------
CeO2-Rh                    Running         62%           -
WP-I Vanda                 Needs action    41%           1 issue
QoI Fourier audit          Completed       100%          -
```

Drill into detail only on click. Raw logs should not dominate the landing screen.

## 9. Anti-patterns

Avoid by default:

- rainbow status colors;
- large gradient headers;
- glass/blur effects as structural UI;
- excessive rounded cards;
- giant empty spacing;
- icon-only navigation without labels in complex tools;
- permanent helper paragraphs beside every control;
- modal dialogs for routine non-destructive actions;
- hiding critical error/decision state in hover-only tooltips;
- mixing several unrelated font families;
- styling that reduces information density solely for aesthetics.

## 10. Acceptance checks

Before accepting a UI implementation, verify:

- the screen remains understandable in grayscale;
- hierarchy is clear without relying on accent color;
- the primary action is obvious but not visually dominant over the whole application;
- no important state is conveyed by color alone;
- spacing and alignment tokens are consistent;
- tooltips carry secondary explanation rather than essential state;
- tables/lists remain readable at common DPI scales;
- dark and light variants, if both exist, preserve the same semantic hierarchy;
- the result looks like one coherent product rather than individually styled widgets.
