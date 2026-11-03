---
name: personal-world-builder
description: >-
  Build and extend the user's personal 3D world "Dusk Lake / 暮色湖畔" (Godot 4.7.2,
  GDScript, D:\个人世界\DuskLake, public repo stloendays/Myworld): the data-driven layout,
  terrain, buildings with walk-in interiors and underground rooms, swimming, weather and
  seasons, blocky characters and animals, bilingual sign boards, automated checks,
  screenshots, benchmark and stacked PRs. Holds the accumulated pitfalls of this project
  and how to avoid them. Use for any work on the personal world or a similar Godot
  world-building project. Triggers: 个人世界, 暮色湖畔, Dusk Lake, Myworld, 我的世界,
  加一个屋子, 新建筑, 天气, 季节, 小动物, 人物形象, 换装, 游泳, 水族馆, 立牌, Godot 场景.
---

# Personal world builder (Dusk Lake)

The world is a 250 × 250 m lakeside map with a forest, a lake, a dock, an A-frame cabin, and a glass pool house.
The pool house pool connects through a glass tube to an underground aquarium. Indoor and outdoor share one scene and
one coordinate system. Read [references/pitfalls.md](references/pitfalls.md) before changing rendering, particles,
buildings, signs or tests. Every entry there cost a debugging round.

## Where things are

| What | Path |
|---|---|
| Workspace notes, state | `D:\个人世界\AGENTS.md`, `D:\个人世界\PROJECT_STATE.md` |
| Game project (Git) | `D:\个人世界\DuskLake` → `github.com/stloendays/Myworld` (public). Rules: its `AGENTS.md` |
| Godot 4.7.2 | `D:\个人世界\tools\Godot_4.7.2\Godot_v4.7.2-stable_win64_console.exe` (console build prints logs) |
| Blender 5.2.2 | `D:\个人世界\tools\blender-5.2.2-windows-x64\blender.exe` (cabin model script `devtools/blender/build_cabin.py`) |
| Spec / handoff | `DuskLake/docs/DEVELOPMENT_SPEC.md`, `docs/AGENT_HANDOFF.md` (M0 … M4) |
| Private package | `D:\个人世界\Dusk_Lake_Developer_Package\` — the two reference images `assets/references/01_*`, `02_*` must never reach the public repo |
| Desktop shortcuts | 暮色湖畔 Dusk Lake, Dusk Lake 编辑器, Godot 4.7.2, Blender 5.2, 个人世界 文件夹 |

## Architecture rules that keep the world consistent

- **One source for positions.** Every world coordinate lives in `data/world/world_layout.json`, including:
  - paths, zones and pads;
  - buildings (`cabin`, `poolhouse`);
  - terrain `pits` (underground rooms);
  - `keepouts` (no trees, cover or animals inside buildings);
  - outdoor `signs`.

  Building interiors use the building's own local constants; the building positions itself from the layout in
  `_enter_tree()`.
- **One ground height.** `WorldTerrain.height_at(x, z)` is analytic and the collision heightfield is built from it.
  To make an underground room, add a `pits` rect so the function returns the pit floor there. The building's plinth
  hides the pit edge.
- **Same scene indoors.** Never use `change_scene_to_*` or teleport. Interiors are real geometry with a `ZoneArea`
  (`zone_id`, `indoor = true`). Doors are `InteractableDoor` with a stable `uid`.
- **State vs. presentation.** These systems write `WorldState` only:
  - `WorldClock`, `SeasonController`, `WeatherController`, `ClimateSystem`.

  `EnvironmentDirector` reads it and drives the sky, lights, fog and shader globals:
  - `rain_amount`, `snow_fall`, `snow_cover`, `wetness`, `season_tint`;
  - `wind_strength`, `wind_direction`, `lightning_flash`.

  `EventBus` only notifies. A new save field means bumping `schema_version`.
- **Data, not code, for content.**
  - Weather types and presets: `data/weather/weather.json`.
  - Season weights: `data/seasons/seasons.json`.
  - Character styles: `data/characters/wardrobe.json`.
  - Animals: `data/animals/species.json`.
  - Sign text (zh + en): `data/world/signs.json`.

  Adding a hairstyle, an animal or a sign should be a JSON edit.
- **Materials go through `ArtMaterials`.** External models go in `assets/imported/`. Every imported file needs a
  row in `assets/licenses.csv`; test QA-10 enforces this. Use CC0 sources only (Kenney, Poly Haven).
- **Text in the world is always on a sign.** Use `SignBoard.create(id, "stand" | "lectern" | "wall", width, scale)`
  with Chinese and English in `signs.json`. Never place a bare `Label3D` in the air. A test fails on any `Label3D`
  without a `SignBoard` ancestor.
- **Blocky style.** People and animals share `BlockyMesh`. The style is Minecraft-like but the designs are original.
  - Pixel boxes with vertex colour plus a 16 × 16 noise texture.
  - Appearance slots: face, hair, hat, top, bottom, shoes, back.
  - Attachment points for future items.

## Workflow for every change

1. Read `PROJECT_STATE.md` and the project `AGENTS.md`. Work on a feature branch. If the previous PR is not merged
   yet, stack the new branch on it and say so in the PR.
2. Implement, then run the following from `DuskLake\`. Set `g` to the console Godot path first:

   ```bash
   "$g" --headless --path . --import
   ```

   No parse errors are allowed.

   ```bash
   "$g" --headless --path . --fixed-fps 60 res://tests/TestRunner.tscn
   ```

   The exit code must be 0. `--fixed-fps 60` is required so physics steps are deterministic. The full run takes
   about 8 minutes. While iterating, run single checks with `DUSK_TEST_ONLY=_test_xxx[,_test_yyy]`. Always wrap
   runs in `timeout`: a parse error in the runner makes it hang instead of failing.
3. Add tests for the new behaviour in `tests/TestRunner.gd`. Drive the player with the autopilot:
   - `_walk_to(xz)` for walking;
   - `_move_to(xyz, timeout, horizontal)` for swimming.

   Assert zones, positions, continuity (`_max_step < 0.5`) and the rules.
4. Add camera shots to `devtools/CaptureShots.gd`, using these options:
   - `house` for building-local cameras;
   - `antisolar` for rainbows;
   - `lightning`;
   - `animal: <species>`;
   - `player: [x, z]` with `heading`, `pitch` and optional `y`, `dev` or `settings`, to shoot through the player's
     own camera with the HUD, minimap and first-person arms.

   Render them:

   ```bash
   "$g" --path . --resolution 1600x900 --position 100000,100000 res://devtools/CaptureShots.tscn -- <prefix>
   ```

   Every `res://devtools/` scene parks its window off-screen, without focus or mouse capture, and never follows the
   player's fullscreen setting (`GameSettings._park_dev_window()`), so the user can keep working while it runs.
   `--position 100000,100000` keeps the first 2–4 s before the park down to a corner. Never pass `-f`/`--fullscreen`
   or `--maximized` to a dev run. Set `DUSK_SHOW_WINDOW=1` only when the user wants to watch. General rules:
   the `quiet-debugging` skill.

   **Open and look at every screenshot yourself.** Most bugs in this project were only visible in pictures: mirrored
   text, invisible particles, stretched textures, a camera inside a tree.
5. Run the benchmark when rendering changed, then put the table in the milestone doc:

   ```bash
   "$g" --path . --resolution 1920x1080 --position 100000,100000 res://devtools/Benchmark.tscn
   ```

   Add a spot for any new building. When memory, loading or hitches are in question, also run
   `res://devtools/MemProbe.tscn` (load time, VRAM, process memory, frame-time p99 and hitches on a walk around
   the whole map). New external textures must be imported VRAM-compressed with mipmaps.
6. Update the docs, in Chinese:
   - the milestone record in `docs/`;
   - README progress, keys and file table;
   - `ARCHITECTURE.md` modules and layers;
   - `D:\个人世界\PROJECT_STATE.md`.

   Do not label work with a spec milestone it does not belong to. For example, extras between M2 and M3 are named
   "M2 扩展" and their screenshots are `m2b_*`.
7. Commit with English imperative messages and the Co-Authored-By line. Push and open the PR with the
   `🤖 Generated with Claude Code` footer. **Do not merge until the user says so.**
8. Report to the user in Chinese: what was built, the test count, the FPS, the PR link and 4–6 screenshots
   (SendUserFile).

## Adding things — checklists

**A building with an interior**
- Add to `world_layout.json`:
  - a pad (flat ground);
  - the building section (center, floor height, yaw);
  - a `keepouts` rect a little larger than the plinth;
  - a clearing and a path;
  - `pits` if it has a basement.
- Write a `@tool` script that builds everything in local coordinates:
  - geometry plus one `StaticBody3D`;
  - a door with a `uid`;
  - `ZoneArea` volumes;
  - lights;
  - a `Precipitation.leaf_blocker()` box covering the building, or roof slopes for an A-frame;
  - signs.
- Check clearances against the player capsule: radius 0.35 m, height 1.8 m, `floor_max_angle` 45°. See
  pitfalls → geometry.
- Tests: walk outside → door → inside (zone) → every floor. Add a swim route if there is water.

**Water you can swim in**
- Add `WaterVolume.create_box` or `create_cylinder` (open top or closed).
- The player swims when the point 0.9 m above the feet is inside a volume. Buoyancy floats the feet at
  surface − 1.3 m.
- Add a test leg for each volume. Record `current_water.volume_id` while tracking.

**An animal**
- Add a `species.json` entry:
  - parts as pixel boxes;
  - palette, seasonal palette and variants;
  - locomotion: `hop`, `walk`, `swim_surface`, `fly`, `flutter`, `fish`, `turtle` or `jelly`;
  - speed, `flee_radius`;
  - `active` rules: `seasons`, `day`, `night`, `max_rain`, `max_snow`, `max_wind`.
- Add a `spawns` row.
- Tests: the species count is above 0 and its rules hold at day, night, in rain and in winter.

**A weather type**
- Add it to `weather.json`. It needs every key in `WeatherController.BLEND_KEYS`, including `lightning`.
- Add it to `ClimateData.WEATHER_IDS` and to the season weights. Add a preset for the screenshot and the test.

**Player-facing settings, keys and dev tools**
- Settings live in `GameSettings.DEFAULTS`. Change them with `set_value(key, value)`, which clamps, applies and saves
  to `user://settings.json`.
- Add the matching control in `PauseMenu` with `_slider`, `_check` or `_option`; `_refresh` keeps it in sync when
  a hotkey changes the value.
- New keys go in `GameSettings.ACTIONS`.
- Gate developer-only features on `GameSettings.developer_mode` (F2). That flag is never saved.
- Teleport targets are `world_layout.json → dev_spots`.
- The minimap draws buildings from the layout sections. Give a new building a footprint in
  `Minimap._draw_map`.

**A sign**
- Add a `signs.json` entry with `title_zh`, `title_en`, `body_zh` and `body_en`.
- Place it:
  - outdoors: a `world_layout.json → signs` row (`pos`, `yaw_deg`, `style`, `width`, `scale`);
  - indoors: `_sign()` in the building script.
- The front faces local +Z. Choose the yaw so that the front faces the person reading it.
- Outdoor signs read from a few metres away, so give them `scale` ≥ 1.4.

## Machine notes

- Windows. Use Git Bash for `sed`, `grep` and `perl`; Git Bash ships perl, and `perl -0pi -e` handles multi-line
  edits. **There is no `python` on PATH.** Use the Edit tool for text containing apostrophes or Chinese quotes.
- PowerShell double-quoted strings break on Chinese curly quotes. Edit files containing them with the Edit tool.
- In a `perl -0pi -e '...'` replacement, a GDScript line continuation written as `\\\n` came out as a literal
  backslash-n, and the test runner then hung on the parse error. Write continuation lines with the Edit tool.
- A capture run lasts 10–90 s in an off-screen window; it ends with a harmless `rendering_device.cpp` leak line on quit.
- The repo's Git identity is repo-local: `stloendays` with the noreply email.
