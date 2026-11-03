# Dusk Lake pitfalls

Each entry is a problem that actually happened in this project, its cause, and how to avoid it.

## Godot / GDScript

| Problem | Cause | Avoid it |
|---|---|---|
| The door leaf stayed at the origin while the cabin moved into place | An `AnimatableBody3D` that is already in the tree does not follow its parent's later moves | Position the building in `_enter_tree()`, before its children enter the tree |
| Parse error "cannot infer type" | `:=` assigned from a `Variant` (dictionary or array element) | Type the variable (`var r: Array = k["rect"]`, `for h: Rect2 in holes`) |
| Multiline lambda would not parse | GDScript does not support it in that position | Use a named method; a one-line lambda is fine |
| CSV files were imported as translations | Godot treats `*.csv` as a translation table | Commit a `.import` file with `importer="keep"` for `licenses.csv` and `manifest.csv` |
| Shader failed to compile | A uniform array had a default value, which is not supported | Set arrays from script or use separate uniforms |
| A test found 2 blockers where there were 4 | Sibling nodes with the same name were silently renamed `@Type@123` | Give unique names, or search with `find_children("*", "Type", true, false)` |
| A test could not read MultiMesh instance colours headless | The data is not readable on the dummy renderer | Store a `meta` sample when building and test the meta |
| Signs floated in the sky, the canoe vanished, bridges flickered (2026-10-24) | The editor re-saved `Main.tscn` with a 37.6° rotation on the root `Main` (someone dragged it in the viewport); local-space terrain tilted, `global_position`-placed props did not | `Main.anchor_to_origin()` resets the root and its 3D children in `_enter_tree`; root and `World` carry `_edit_lock_`; a test rejects any transform in `Main.tscn`. When a user reports "everything is misplaced", run `git status` in their checkout first |
| Screen-space checks in headless tests gave nonsense | The headless viewport is 64×64, so `unproject_position` uses a square aspect | Project manually with the camera FOV and a 16:9 aspect |

## Rendering

| Problem | Cause | Avoid it |
|---|---|---|
| The far shore was missing from lake reflections | SSR only reflects what is on screen | Add a lake `ReflectionProbe` (`UPDATE_ONCE`) and have the director refresh it when lighting changes |
| VRAM went to about 4.9 GB | Reflection atlas size × count | Set `reflection_atlas` size 1024 and count 2 in `project.godot` |
| Overcast days still had hard shadows | Shadow opacity was fixed | Use `shadow_opacity = 1 - overcast * 0.75` |
| Poly Haven "tiles" looked brown and the bricks mossy | Picked by name, not by look | Look at the thumbnail before downloading; pool mosaic is procedural in `pool_tiles.gdshader` |
| Caustics looked like a bright wireframe | Voronoi edge band too narrow and too strong | Use `smoothstep(0.22, 0, d2 - d1)` squared, strength about 0.3, and weaker on walls (`mix(0.45, 1, abs(n.y))`) |
| Sand texture became stripes on the tank's front face | Top-down `xz` projection on a vertical face | Choose the projection plane by the world normal; caustics only on faces whose normal points up |
| The underwater view was a blur | `textureLod(screen, uv, 1.2)` | Use LOD about 0.35 with tint strength about 0.42 |
| Sunny shots were covered in glassy puddles | Wetness from the previous rain shot carried over, and the threshold was low | Puddles need `wetness > 0.7`; non-preset capture shots reset `ground_wetness` and `rain_recent` |
| No rainbow, although `rainbow = 1.0` | Sun elevation 28° put the bow top at 42° − 28° = 14°, behind the trees; the camera also faced the wrong way | Use a preset with the sun at 8–15° (`Summer_Rainbow` 18:50) and the `antisolar` capture option |
| Text was mirrored | A `Label3D` faces +Z and the camera saw its back | Never place bare labels; use `SignBoard` and set the yaw so the front faces the reader |
| Sign text spilled outside the board | Board size was fixed while text wrapped to more lines; left-aligned wrapped `Label3D` starts at its origin, not centered | Measure with `font.get_multiline_string_size` first, size the board from that, and offset left-aligned blocks by −inner/2 |

## Performance

| Problem | Cause | Avoid it |
|---|---|---|
| About 6.3 M triangles per frame although the scene is low-poly | One MultiMesh per tree model covering the whole map: frustum, shadow-cascade and omni-shadow culling all fail, and the stove's 6.5 m omni shadow redrew every tree six times | Chunk instanced vegetation into spatial cells (64 m here); check triangles in `Profile.tscn` after any vegetation change |
| The underground aquarium still drew the whole forest | Nothing occluded it, and sun shadows kept rendering the trees above | Use the terrain occluder (conservative: per-vertex minimum height minus 0.5 m) and turn off sun shadows in enclosed zones |
| The laptop ran hot with nothing happening on screen | No frame cap on a 165 Hz display | Default to a 60 FPS cap plus GPU-time-driven dynamic resolution; Benchmark and Profile lift the cap themselves |
| Headless tests would crawl at real time | A frame cap also throttles `--fixed-fps` headless runs | `GameSettings.apply_display` forces `Engine.max_fps = 0` when headless |
| A per-feature profile showed every toggle "saving" 2–4 ms | Back-to-back runs on a laptop drift with temperature by ±20% | Report deterministic counters (triangles, draw calls, GPU ms); warm up before the baseline; never claim a millisecond gain from a single run |
| A test of chunk sizes read empty AABBs and transforms | MultiMesh data lives in the rendering server, and headless uses a dummy renderer | Tag chunks with metadata (`cell`) and test the grouping function directly |
| "The game is laggy" but the benchmark said 120 FPS | Another program (a TTS job) held about 6 GB of the 8 GB VRAM; the game's 1–1.9 GB overflowed and paged, so every frame took 90 ms | Check `nvidia-smi` and CPU load before profiling; keep the game's VRAM small; the user's real config is 2560×1600 fullscreen, so measure there |
| 57 Poly Haven textures took 4 MB of VRAM each, with no mipmaps | They are loaded from script, so Godot's "detect 3D" never switched them from lossless to VRAM compression | Set `compress/mode=2`, `mipmaps/generate=true`, `compress/normal_map=1` for `_nor_` maps in the `.import` files (BC1 0.7 MB, BC5 1.4 MB); `_test_memory` enforces it |
| Startup took 15 s | `WorldTerrain.height_at` read JSON dictionaries on every call (17 µs) and the builders call it hundreds of thousands of times | Parse layout data into packed arrays once (5 µs); keep the formula and its order so results stay bit-identical, and compare a checksum before and after |
| Ground cover placement was slow | Every candidate computed height, slope and path distance before the random keep test | The suitability is 0 or the kind factor, so reject `keep > kind_factor` first; same result, most meadow candidates end there |
| Season change and build were slow with tens of thousands of instances | One `set_instance_transform` / `set_instance_color` call per instance | `ForestBuilder.fill_instances` writes `mm.buffer` once (16 floats: 3 basis rows with origin, then RGBA) and keeps it in meta; recolor edits the colours and uploads once |
| A 24 ms frame every time the sun moved 2.5° | The lake reflection probe re-renders all 6 faces in one frame, with shadows. Poking a property re-renders too, but also in one frame — `UPDATE_ONCE` is not time-sliced here | Turn probe shadows off (17 ms); verify a probe refresh by measuring lake brightness after a day → night switch, not by trusting the API |
| A 3–5 ms spike every 5 s | `find_children` over 7000 nodes to find new lights | React to `get_tree().node_added` instead of polling the whole tree |
| Process "private bytes" stayed at about 2.2 GB whatever was changed | It is the graphics driver: the same scene headless uses 260 MB, and it does not change with VRAM or resolution | Report Godot static memory and VRAM; don't chase driver memory |
| Removing render features showed no VRAM change, then a big drop later | Render buffers are only reallocated on certain changes (AA, scale), so per-toggle deltas are misattributed | Attribute VRAM with one change at a time from a fresh start, or by changing the 3D scale |

## Particles

| Problem | Cause | Avoid it |
|---|---|---|
| Snow flakes at startup in autumn | `preprocess` ran on particles created with `emitting = true` | Create every system with `emitting = false` |
| Snow lingered after it stopped | `emitting` was rewritten every frame, which restarts the preprocess | Write `amount_ratio` and `emitting` only when the value changes (`_set_layer`) |
| Rain fell indoors | — | Use a `GPUParticlesCollisionHeightField3D` that follows the camera, with rain on `COLLISION_HIDE_ON_CONTACT` |
| Autumn leaves were almost invisible in the forest | The camera heightfield records tree canopies as ground, so leaves spawned inside it and were hidden at once | Put leaves on their own render layer (8) and remove that layer from the heightfield `cull_mask`; buildings add `GPUParticlesCollisionBox3D` leaf blockers with `cull_mask = 8` |
| Leaves fell through roofs | Collision was turned off to fix the problem above | Use the per-building blockers: a box over the whole pool house, the two A-frame roof slopes plus an interior box for the cabin |
| Leaves missing right after a teleport | Particles live in world space; after a camera jump new ones trickle in at 1/lifetime | `leaves.restart()` when the camera moves more than 25 m in one frame |
| Autumn leaves turned petal pink in summer | Old particles survived the season change and the colour ramp changed under them | `restart()` when the leaf kind changes |

## Vehicles and interactions

| Problem | Cause | Avoid it |
|---|---|---|
| Could not board the canoe from the dock | The dock rail blocks the interact ray toward the boat below | Vehicles are also targeted by proximity: within 3.2 m and inside a 40° view cone (`_nearby_vehicle`) |
| The canoe was stuck forever on a beach after a long session | An unattended boat drifted with the wind into shallow water; every later step was rejected as "not deep enough" | Moored boats do not drift; accept any step that makes the water under the hull deeper, so backing off works |
| Sitting on the sofa did nothing | The ray hit the sofa's own collider (top 0.9 m) before the seat box | Seat boxes reach above the furniture collider so the ray from a standing eye hits them first |
| Chimney smoke never appeared | A `GPUParticles3D` with these settings stayed frozen at its emitter (cause not found; same node tree as working fire) | Small effects (≤ 50 particles) use `CPUParticles3D`; always look at the effect in a screenshot, not just `emitting == true` |
| A later test failed only in the full run | Earlier tests had already walked past a discovery point or moved the boat | Tests reset the state they assert on (erase the discovery, `place_at` the boat) |
| A minimap "lake" sample point became land | A new islet covered the old sample coordinate | Sample terrain features away from anything the layout may add later |

## Geometry and the player

| Problem | Cause | Avoid it |
|---|---|---|
| The player could not swim out from under the glass tube | The tube bottom was 1.2 m above the basin floor, and the capsule is 1.8 m tall | Leave clearance of at least capsule height + 0.3 m below any overhead rim; the basin is now 2.65 m deep |
| The ramp out of the basin was too steep to walk | 2.8 m rise over 2.4 m is 49°, above `floor_max_angle` 45° | Keep ramps at or below about 40°; extend the basin if needed |
| The heightmap test failed by 1.66 m | Samples straddled the vertical step at a pit edge | Skip a ±1.5 m band around `pits` rects |
| Grass and trees grew through building floors | Vegetation did not know about buildings | Add a `keepouts` rect for every building (vegetation, ground cover, rocks, animals) |
| The door would not open in a test | The interact ray is 2.5 m and the test stood 2.6 m away | Start door tests about 1.4 m from the door |
| A season jump kept winter snow | Snow cover was only melted over time | Clear `ground_snow` when jumping to a non-winter season |

## Tests

| Problem | Cause | Avoid it |
|---|---|---|
| The whole test run hung for 10 minutes with no PASS lines | A parse error in `TestRunner.gd` (again `:=` from a Variant, e.g. `parts["arm_r"].visible`) stops the runner script from loading, and the scene never quits | Type every test variable that reads a dictionary value (`var ok: bool = ...`); wrap runs in `timeout` and grep the log for `SCRIPT ERROR` first |
| A frustum check failed headless although the screenshot showed the hands | The headless viewport is 64 × 64, so `Camera3D.is_position_in_frustum` uses a square aspect | Test against the game aspect yourself: `abs(y/z) < tan(fov/2)` and `abs(x/z) < tan(fov/2) * 16/9` |
| A test run overwrote or depended on the user's own settings | `GameSettings` loads `user://settings.json` at startup | `TestRunner` calls `GameSettings.reset_defaults()` first and uses `set_value(..., save = false)` |

## First-person arms

| Problem | Cause | Avoid it |
|---|---|---|
| Arms covered the bottom third, then vanished, after guessed poses | Euler angles chosen by eye | Solve the pose in camera space: choose the hand point (e.g. 0.21, −0.27, −0.41), then pitch and yaw from the arm direction (rotation order YXZ, the arm grows along −Y); confirm with a player-camera screenshot |
| Arms could clip into walls | A full-size viewmodel reaches about 0.6 m in front of the eye | Scale the arms model to 0.4 and bring it closer: perspective is identical, and the hand stays inside the 0.35 m capsule |
| Arms were darkened by the player's own shadow | The shadow-only body encloses the near-camera arms | Give the arms a material copy with `disable_receive_shadows`, `cast_shadow` off, and a dedicated render layer (16) that third-person and capture cameras exclude |
| Camera head-bob did nothing | A camera under a `SpringArm3D` has its position rewritten every frame | Bob the head pivot instead of the camera |

## Capture tool

| Problem | Cause | Avoid it |
|---|---|---|
| The view was from inside the player's head | The capture camera drew the body layer | Use cull mask `0xFFFFF & ~BODY_LAYER` except in character shots |
| The outfit line-up appeared in later shots | The line-up node stayed in the scene | Set its visibility per shot |
| The exterior shot was blocked by a tree trunk | The camera was outside the clearing | Put cameras inside the building's clearing radius; check with a screenshot |
| Thunderstorm shot without a flash | Flashes are random in time | The `lightning` option forces `_flash_t = 0` two frames before saving |
| Benchmark numbers stuck at about 165 FPS | V-sync was on and the display runs at 165 Hz; the first pool-house record was published with capped numbers | `Benchmark.gd` disables v-sync itself; compare runs only with v-sync off, and expect ±10–20% noise between runs |
| Leaves fell inside the underground aquarium | The pool-house leaf blocker stopped at ground level | Extend leaf blockers down over basements |
| The developer panel ran off the bottom of the screen | Too many sections for 900 px | Put long panels in a `ScrollContainer` sized to the viewport |
| A capture run covered the user's whole screen and saved 2560×1600 shots | The user's `settings.json` has `"fullscreen": true`, and `apply_display()` applied it to dev runs | Parked dev windows skip the fullscreen switch; never run dev tools fullscreen |
| The user's mouse jumped to the Godot window and was locked inside it | `Main._ready()` sets `MOUSE_MODE_CAPTURED`; Godot's Windows backend then calls `ClipCursor` and `SetCursorPos` whether or not the window has focus | Every mouse-mode change goes through `GameSettings.can_grab_mouse()`, which is false for headless and parked dev runs |
| Moving the window in an autoload's `_enter_tree` did nothing | `DisplayServer.window_set_position()` there was overwritten by the root `Window` node's cached position | Move and flag the window through `get_window()` (`position`, `set_flag(Window.FLAG_NO_FOCUS)`) |
| `--position -10000,-10000` still opened the window on screen | Godot clamps the creation position so at least a third of the window is on a screen | Pass `--position 100000,100000` (bottom-right corner) and let the park move it off-screen 2–4 s later |
| A capture started with `--wid <hidden window>` hung at startup with idle CPU | Godot's embedded-window path; cause not traced further | Do not use `--wid` to hide dev windows |
| Parked and on-screen benchmark runs differed by up to ±50% per spot, in both directions | Run-to-run noise on this laptop, not a systematic offset (whole-run mean FPS 81.6 shown vs 83.5 parked) | Compare benchmark numbers only between runs made the same way, back to back |

## Process

- Look at every screenshot after every rendering change. Tests passed while text was mirrored, leaves were
  invisible, and puddles covered sunny ground.
- Milestone names follow the spec (M3 = audio and interaction). Do not call side work "M3". Use "M2 扩展" and the
  `m2b_` prefix.
- PRs stack on unmerged ones (base = previous feature branch). Merge only when the user asks.
- The repository is public. No reference images, no unlicensed assets, no credentials.

## Parallel sessions

| Problem | Cause | Avoid it |
|---|---|---|
| Two sessions wrote screenshots with the same `m2f_` prefix | Each picked "the next letter" on its own | Check `git status` and `docs/screenshots/` in the main checkout and other worktrees before choosing a prefix |
| Benchmark GPU time crept from 4 ms to 25 ms in the second half of a run | Another session's Godot window was rendering at the same time | Before benchmarking, check for other `Godot_*` processes and rerun when none are left |
| Removing the first-person action bar on user feedback | A permanent row of buttons covered the view | Keep emotes behind a key (G radial wheel); show nothing on screen until it is opened |
| A merge made the owner's game switch to English | The co-op branch set `language` default to `en`; the owner's settings file had no language key | Default `language = "auto"` (system language); never change a user-visible default without checking `user://settings.json` |
| Translation coverage check would fail on a Chinese system | `tr(text) == text` is true for every string when the locale is zh | Switch to `en` inside the check and restore `auto` after |
| `tr()` in a static function | Parse error: non-static call | Use `TranslationServer.translate()` in static helpers |
| Drawn or formatted text stayed Chinese in English mode | Only `Control.text` is auto-translated, and only on an exact msgid match | Wrap `draw_string` text and format templates in `tr()` before `%` |

## Release and auto-update

| Problem | Cause | Avoid it |
|---|---|---|
| A self-update `.cmd` would break under `D:\个人世界` | cmd reads batch files in the OEM code page | The updater writes a UTF-8-with-BOM PowerShell script (`Updater.update_script`) |
| GitHub `releases/latest` returned 404 before the first release | No release yet | Treat 404 as "no downloadable release", not as a network failure |
| Data JSON missing from an exported build | `all_resources` skips non-resource files | `export_presets.cfg` include filter `data/*.json, data/**/*.json`; exclude `docs/*`, `tests/*`, `devtools/*` |
| Verifying a self-update end to end | — | Copy `dist/DuskLake.exe` to a Chinese-named folder, run `--headless -- --skip-menu --pretend-version 0.0.1 --update-now --no-relaunch`, then compare SHA-256 with the release asset |
| A new area looked ugly by day | Glow-heavy fantasy props read as plastic in daylight | The fairy glade is a night-only event (`FairyGlade.should_appear`); check day and night screenshots for any new area |

## v0.5 (2026-10-25): other worlds, scrolls, new-game rules

| Problem | Cause | Avoid it |
|---|---|---|
| A generated island top was invisible from above and the player fell through it | Godot's front face is the side where the triangle winds clockwise; my polar fan wound counter-clockwise seen from above (right-hand normal up = back face) | For a grid with i along +X and j along +Z use `(a, a+1, a+nx)`; check a new mesh from above in a screenshot before writing tests. Trimesh collision for generated ground: `backface_collision = true` |
| The player stopped 2 m before the end of a rope bridge that climbs to a higher island | The deck slopes down outward, so a bridge head set back from the edge passes *under* the island's lip; a 3 cm lip on a 35° deck already reads as a wall | Put the bridge head on the rim (0.15 m in), lift it 0.18 m, and add a short landing plank down to the ground inside; walk every bridge both ways in a test |
| The player could not step from a ramp onto a temple tier | The ramp top was 0.2 m inside the tier edge, leaving an 8 cm step at the edge | End ramps exactly on the edge (slightly above); CharacterBody3D has no step-up |
| Rotating sun made a shadow edge blink 15 times in 2 s while standing still | Directional shadow maps re-rasterise every frame as the light turns | Update the sun (and moon) direction in 0.15° steps (`EnvironmentDirector.sun_step_deg`) |
| Foliage and plank seams flickered about twice as much for players as in the probe | Dynamic resolution keeps FSR on at 100 %, and FSR's default sharpness 0.2 amplifies aliasing; FlickerProbe turned dynamic resolution off | `fsr_sharpness = 2.0` at 100 %, ramp it in only as the scale drops; run the probe with `dynres` to match players |
| A probe comparison run produced nonsense (dusk lighting in a noon shot) | Scripts and `project.godot` were being edited while that Godot process was starting | Never edit code while a measurement run is starting; rerun anything that overlapped an edit |
| `Identifier "PhotoList" not declared` right after adding a `class_name` file | The global class cache is only refreshed by an import | Run `--headless --import` after adding any new `class_name` script |
| Static helpers (`ClimateData`) broke in the editor after reading a new autoload | `@tool` scripts call them in the editor, where autoloads do not exist | Reach autoloads from static code through `Engine.get_main_loop().root.get_node_or_null(...)` and `call()`, and return data-file defaults in the editor |
| Opening the world map in a test suddenly travelled to another world | The test clicked world-list entries that used to be "planned" and are now open | When a world opens, update tests that relied on it being closed |
| A wider scroll frame blocked the snow-peak summit path | New sign geometry is wider than the old board | After changing sign geometry, rerun the walking tests that pass near signs |
| Interactables in another world lost their state after travelling back | `Interactable._ready` re-registered the fresh state over the saved one | Adopt the saved state from `WorldState.interactables` when it exists (deferred `apply_state`) |

## Atlantis and more play (2026-10-26)

| Problem | Cause | Avoid it |
|---|---|---|
| Intermittent "Attempting to initialize the wrong RID" / "Parameter m is null" lines in headless runs after adding objects to the cabin and pool house | `Main._enter_tree` starts threaded Kenney preloads; the headless dummy renderer's mesh/material RID owners are not thread-safe, so loader threads and the main thread building props collided (2 of 3 runs) | `ArtMaterials.preload_kenney` skips threaded loads when headless; check intermittent errors with 3–5 repeated `DUSK_TEST_ONLY=_test_scripts_load` runs, not one |
| "The welcome line still says Dusk Lake" in other worlds | `WorldTravel.current_world` was only set by travel; capture tools instantiate world scenes directly | The world root declares itself in `_enter_tree` (`Main` and `MiniWorld`) |
| UI connected to an Autoload signal threw "data.tree is null" | The capture tool removes `Main` from the tree (not freed), and `Play.changed` still called `JournalPanel._refresh` | Guard refreshes with `is_inside_tree()` |
| A 1.3 m jump at the start of a rail ride broke the max-step check | The rider snapped from where they stood to the path start | `RailRide` blends from the entry point over the first 0.4 s and starts slow |
| Free-camera shots in Atlantis showed only water or a canal wall | Camera eye fell inside a canal ring (ground there is −2.8) or above the sea surface plane | Pick eyes on land rings (check the ring radii) and below `sea.top` |
| The world-04 node budget (≤ 30 % of the lake) was exceeded | One node per column/aqueduct segment | Columns as two MultiMeshes + one StaticBody with many shapes; aqueduct trough and water as one SurfaceTool mesh each |
| Two quoted-heredoc `cat <<'EOF'` blocks failed with "unexpected EOF" in Bash | Very long heredocs with Chinese quotes/apostrophes in this tool | Write long snippets with the Write tool to the scratchpad, then `cat >>` |

## Scheduled runs, state and syncing (2026-10-26)

| Problem | Cause | Avoid it |
|---|---|---|
| The Atlantis scheduled task sat waiting for a permission prompt from 23:30 to 01:13 and built nothing | The task was created from a message that did not come from the desktop app, so its Bypass permission mode was not saved | After creating a scheduled task, read it back with `list_scheduled_tasks` and confirm the permission mode; when a run shows no tool output after its first command, check it for a pending approval |
| `PROJECT_STATE.md` still said #23–#26 were open after they were merged | The state file is written by the session that opens the PR; the merge happens later in another session | Check `gh pr list --state all` before reporting; whoever merges updates the state line in the same turn |
| Notion said the project was "规划中, not implemented" five days and 26 PRs later | Notion was synced only on 10-21/10-22; no step in the workflow did it | Sync step 9 of the workflow when the user asks; tasks M0–M5 carry their real status |
| Two sessions on the same project at once (release + sync) | The user starts work from several sessions | Read-only in another session's worktree; write only to your own worktree, the skill, Notion, and the workspace notes |

## Paddler's letters and the stone cottage (2026-10-26)

| Problem | Cause | Avoid it |
|---|---|---|
| Every new English string was reported missing although it was in `locale/en.tsv` | The game loads `locale/en.po` (`project.godot → locale/translations`); `en.tsv` is only the source | After editing `en.tsv`, run `bash devtools/make_po.sh`, then `--import` |
| The translation check flagged a comment as an untranslated string | Its regex takes anything between two quotes on one line: `var showing := ""  ## … 或 "chart"` | Keep quotes out of trailing comments on lines that hold a string literal |
| A book placed on the bookcase "top" floated 5 cm above the top board | Kenney `bookcaseOpen`'s four posts rise above the top shelf, so the AABB top is not the shelf | Read shelf heights from up-facing vertices (top shelf 0.85 of 0.88 here), not from the AABB |
| The islet shot came out almost black | The tin sat in front of the tent under a tree; the player camera stood inside the foliage | Before placing a prop in an existing area, take a high free-camera overview shot of the spot |
| A warm patch of light on the grass outside the cottage at night | An omni light without shadows lights everything within range, walls included | Give a lamp inside a small house shadows, or keep its range inside the room |
| The chimney poked into the room once the cottage became hollow | It was built for a solid block house, from below the roof | When a closed building gets an interior, check the roof, chimney and gable from inside |
| A test variable hung the whole run again | `var ok := hud.toast_text() != ""` on an untyped `get_node()` result | Type it (`var ok: bool = str(hud.toast_text()) != ""`) |

## Flicker probe readings (2026-10-26)

| Problem | Cause | Avoid it |
|---|---|---|
| "The creek bridge still flickers 4–5 % while walking" was reported as an open bug for two days | The probe's blink rule (luminance jumps and jumps back) also fires on near grass, railings and fast creek foam that move 10+ px per frame when the camera slides 3 cm; hiding the bridge left the number unchanged, hiding ground cover cut it to 1.6 %, a 1 cm step cut it to 0.2–0.4 % | Before fixing a probe number, split it: `hide=cover,water,bridges,forest,fauna,shadows` and `step=0.01`; only what survives a slow step and does not drop when you hide motion-heavy layers is real flicker (`docs/FLICKER_BRIDGE.md`) |

## Story cutscenes and the night of embers (2026-10-26)

| Problem | Cause | Avoid it |
|---|---|---|
| Story cutscenes would take over the camera halfway through unrelated tests (lighting the Cloudsea beacons in the travel test) | A cutscene starts the moment a world's light flag is first written | `TestRunner` turns `story_cutscenes` off after every `GameSettings.reset_defaults()` and only turns it on inside `_test_story_chapter` and `_play_world_story` |
| `var x := a and WorldState.flags.get(k, false)` hung the runner (parse error) | `and` with a Variant operand has no static type; so does `dict.get(...) == "x"` | Type the variable (`var x: bool = ...`) |
| A check right after the finale said the next constellation never appeared | `StoryDirector` waits `GAP` (6 s) after a cutscene before looking for the next story beat | Tests wait `StoryDirector.GAP + 1.5` s; read `_gap`, `pending_star()` and `_can_play()` in the failure detail |
| A skipped cutscene could lose its result (the star never revealed) | The reveal was a cue at the start of shot 2 | Every result is also applied in `_after()` when it has not happened yet; cues only make it look nice |
| The sky pan in the finale showed no constellations | Base constellations only get lines once discovered, and the pan swept empty sky | Aim sky shots at clusters (north sky at el 55–70°), and `StarField.highlight_all` lights every line for that shot only |
| The Atlantis door shot was a wall of orange light | The lit spire's beam stands between the spawn and the temple door | Put door cameras to the side of the spire (x ≈ 1–2 m, z just in front of the door) and check every new cutscene with `devtools/StoryShots.tscn -- <prefix,...>` |
| `StoryShots` crashed on quit (signal 11) | `Main` was removed from the tree for the world shots and never freed | Add `Main` back before `quit()`, as `CaptureShots` does |
| `BootShots` overwrote the committed `v04_boot_*` screenshots | Fixed output names | Copy what you need to new names, then `git checkout` the old files |

## Sound (M3, 2026-10-27)

| Problem | Cause | Avoid it |
|---|---|---|
| The sound logic cost 1.7 ms per frame | The creek source searched the densified channel polyline (hundreds of segments) every frame and called `height_at` on every improvement | Search the layout's raw creek points, compute the height once, update followers at 10 Hz; `_test_audio` asserts the per-frame cost (82 µs now) |
| An audio test failed because a bird chirped right after the thunder | The test compared `Sound.last_sound` | Count plays per id (`Sound.counts`) and compare differences |
| Footsteps, lake and fire were nearly silent on laptop speakers | Synthesised thumps and brown noise put 85–90 % of the energy below 400 Hz | Check the band-energy split (below 400 Hz / 400 Hz–3 kHz / above 3 kHz) after every synth change; keep crunch / splash / crackle layers in the mid band |
| The translation check failed after editing a UI label mid-run | `en.po` is loaded at start; the scan reads scripts from disk | Do not edit labels while a test run is going; after editing `en.tsv`, run `make_po.sh` and `--import` before rerunning |
| A benchmark looked 35 % slower with sound | The laptop heats up and other programs run; the second and third runs are always slower | Compare A-B-A back to back and look at GPU ms; a deterministic per-frame cost check is better evidence than FPS |
| Synthesised sounds cannot be listened to by the agent | — | Verify peak, DC, loop seam and band energy numerically, and ask the user which sounds to change; tweak `devtools/audio/synth.mjs` and regenerate |

## UI pass and story / casual modes (2026-10-27)

| Problem | Cause | Avoid it |
|---|---|---|
| The English lobby pushed the bottom row (settings, language, quit) off the 900 px screen | English descriptions wrap to more lines than Chinese; the project has no stretch mode, so UI is pixel-sized and a smaller window has even less room | Shoot every reworked screen in English too (`"lang": "en"` capture option); give tall columns a `ScrollContainer` fallback and wider cards |
| Compass, minimap and quest tracker were drawn over the journal, world map and lobby | They live on their own CanvasLayers and never knew a panel was open | Covering panels join `UiStyle.COVER_GROUP` with `is_open()`; HUD chrome joins `CHROME_GROUP` and hides itself; the pause menu pauses the tree (their `_process` stops), so it calls `UiStyle.sync_cover()` when it opens or closes |
| Unchecked checkboxes were invisible on the dark panels | The engine's default icons are dark grey | `UiStyle` paints checkbox / switch icons pixel by pixel and sets them in the theme |
| Text built in code (card progress, update status) stayed in the old language after switching | Only Labels with plain `tr()`-able text auto-translate | Rebuild such text on `NOTIFICATION_TRANSLATION_CHANGED` |
| A format string such as `"Dusk Lake %s  ·  %s"` failed the translation check | Any quoted string with a non-ASCII character must have an English row, and an identical row still counts as missing | Build it from pieces (`"Dusk Lake " + ver + "  ·  " + text`) or add the separator to the skip list |
| The quests rule test failed after adding modes | Story mode forces quests on and casual forces them off in `sanitize()`, so toggling `quests` directly does nothing | Toggle the `play` rule; quests follow the mode |
| A cottage test failed only in a partial run | `DUSK_TEST_ONLY` runs tests in the listed order; listing `_test_story_chapter` first placed the farewell letter | List tests in suite order, or treat order-only failures as such and confirm in the full run |
| Tests must not touch the user's real saves | The desktop shortcut runs this project from source, so tests and the game share `user://` | `SaveManager.dir` derives every save path; tests point it at `user://test_<name>/saves` and wipe it afterwards |

## CPU and memory diet (2026-10-27)

| Problem | Cause | Avoid it |
|---|---|---|
| The game felt laggy although scripts were cheap | CPU time went to render submission: 6000–7000 draw calls per frame, because every small box mesh is drawn once in the main pass and once per sun shadow cascade | Count draw calls per subtree first (`DUSK_PROFILE=隐藏:路径` in `devtools/Profile`); new buildings built from many boxes get merged by `StaticBatch` automatically, so keep runtime-changed parts in script variables (that is how the batcher knows to skip them) |
| A merged mesh would break code that looks a node up by name | `StaticBatch` frees the originals | Store runtime-touched nodes in script variables, or put them in a group, or add the subtree to the skip list in `Main._merge_static`; `_test_draw_call_diet` fails on any script variable pointing at a freed node |
| Periodic 30–130 ms hitches near new animals | Every `QuestLog.changed` rebuilt all journal pages even while the journal was closed | Panels that listen to frequent signals rebuild only while open; find such hitches with the subtree timing marks in `devtools/MemProbe` (`slowest` in each HITCH line) |
| First snow froze the game for 200 ms (seconds on D3D12) | Attaching the snow overlay `next_pass` compiles a pipeline per material on the spot | Warm it at load (`ArtMaterials.warm_snow_overlay()`); any material change that appears later in play needs the same treatment |
| Benchmark numbers swung ±50 % between runs and the second half of a full run looked slower | The laptop throttles after a few minutes and background programs (Explorer, WeChat, other agent sessions) steal CPU | Compare old and new with short `DUSK_BENCH_ONLY` runs, interleaved A-B-A-B; check `Win32_Processor.LoadPercentage` before trusting FPS; draw calls are deterministic, FPS is not |
| Hitch frames where scripts, physics, render CPU and GPU were all inflated | CPU contention from other processes, not game code | Read the per-phase numbers in the HITCH line before chasing code |
| Process memory looks like 2.2 GB | Most of it is the Vulkan driver side; the game's own static memory is about 340 MB | The D3D12 renderer option cuts the working set to about 1.0 GB with the same picture; it compiles new shaders more slowly and reports more VRAM, so it is an option, not the default |
| `--render-thread separate` gave about 20 % more CPU headroom | — | It logged texture-update and shutdown errors in Godot 4.7; left off |

## v0.6.0 release: maps and old-version cleanup (2026-10-27)

| Problem | Cause | Avoid it |
|---|---|---|
| Testing the exported exe would touch the user's real saves, settings and install records | The exe uses `%APPDATA%\DuskLake` | Set `APPDATA` to a scratch folder for every exe test run; pass `-- --cleanup-dirs <folder>` so the old-version cleanup only looks there and records nothing |
| The exported exe's `godot.log` was empty after a test | The log is flushed on a clean exit; `Stop-Process -Force` and a parked window that ignores `CloseMainWindow` lose it | Run `--headless --quit-after 2400` and wait for the exit |
| Killing the exe while it loads makes the next start fall back to the compatibility renderer | `StartupGuard` reads the leftover `starting` state as a crash | Delete `startup_guard.json` in the scratch `APPDATA` before the next run |
| The exe has no product name or version in its file properties | `application/modify_resources=false` in `export_presets.cfg` | Identify old builds by size + SHA-256 (`data/releases.json`), never by file name or version info |
| A brand-new worktree's first `--import` segfaulted | Godot crash during the first full import | Run the import again; the second run succeeds |
| The map looked blurry and plain | A 256 px bake stretched to 700 px, flat colours | `MapArt`: 512 px bake in parallel bands on the worker pool (build the terrain and vegetation caches on the main thread first), hillshade, contours, canopy dots, outlined vector layers |

## Co-op travel, interpolation and CPU use (2026-11-03)

| Problem | Cause | Avoid it |
|---|---|---|
| The game used 1.6–2 cores at a 60 FPS cap although the main thread rendered in about 4 ms | Godot's worker thread pool spawns one thread per logical core (32 here) and spreads culling and physics jobs over all of them every frame; waking and scheduling them cost more than the work | `threading/worker_pool/max_threads=4` in `project.godot`: 0.6–0.9 cores at 60 FPS and equal or higher uncapped FPS. Measure process CPU, not just frame time |
| Frame-time monitors could not explain CPU use | `TIME_PROCESS` / `TIME_PHYSICS_PROCESS` cover the main thread only; worker, driver and audio threads are invisible to them | `devtools/cpu_usage.ps1` + `CpuSpots.tscn`: read the game process's kernel + user time through WMI (`Get-Process` cannot read another process's CPU time here) and measure the `Godot_*.exe` child, not the `_console.exe` wrapper |
| CPU use jumped tenfold after adding occluders | A floating canoe hull became an occluder; any moving `OccluderInstance3D` makes the engine rebuild the occlusion structure every frame | Generate occluders only for units that never move (`StaticBatch.merge_all(..., occluder_units)`: cabin, pool house, stone cottage, cave) |
| Occluders inside the cabin barely reduced primitives | Forest, ground cover and terrain chunks are 128 m multimeshes whose AABBs enclose the building, so they can never be occluded | Occluders pay off for per-object instances (furniture, other buildings, small props); big chunked layers need distance or zone rules instead |
| Remote players moved in jerks | Each pose packet was chased with an exponential lerp, so uneven packet arrival showed directly | Timestamp poses, buffer them, play 0.1 s behind and interpolate; clock offset = smallest observed (receive − send), drifting up slowly; extrapolate by velocity for at most 0.25 s |
| A guest's own weather ran again after travelling | Travel frees the world, so the paused `ClimateSystem` is replaced by a new running one | Re-pause on `WorldTravel.travel_finished` and ask the host for a resync |
| `--host` / `--join` command-line arguments fired again after a world change | Every world now builds its own `LobbyMenu`, and `_ready` read the arguments | Handle launch arguments only when `WorldTravel.arriving_from == ""` |
| A test closed the room while the guest's travel was still fading in; the guest went to the new world and straight back | `WorldTravel.follow` queues a second trip while busy | Wait for the guest's arrival (`not WorldTravel.busy`) before the next step |
| Capture shots had no minimap | The user had turned the minimap off with M on 2026-10-27; captures read the real `user://settings.json` | `CaptureShots` forces `minimap_enabled` on without saving |

## Aircraft and night brightness (2026-11-03)

| Problem | Cause | Avoid it |
|---|---|---|
| Adding a new ride type to the `vehicles` group would crash saves | `SaveManager` and the maps cast every `vehicles` member to `Canoe` without a null check | Put other rides in their own group (`aircraft`) and add explicit loops |
| A craft that spawned under a branch never moved | `cast_motion` that starts overlapping returns [0, 0] | When the sweep reports [0, 0], allow upward motion only; exclude the terrain body (group `terrain_body`) and the craft's own body from the sweep |
| The rider trailed the craft by one physics step | The player node processes before the craft | Give anything the player rides a lower `process_physics_priority` |
| After leaving the balloon the player walked through walls | The balloon ride uses pose "stand", and `_leave_ride` restored collision only when the pose was not "stand" | Restore collision whenever a craft was left |
| The third-person camera sat inside the helicopter's tail | The spring arm hit the craft's own body, and the default 3.2 m boom is shorter than a 4 m tail | `camera_boom.add_excluded_object(body_rid)` on boarding, plus a per-craft minimum boom (`Aircraft.camera_distance()`) |
| The rotor looked frozen or turning backwards | 28 rad/s at 60 fps strobes | Fade in a translucent disc above a spin threshold and hide the blades |
| The glider in the test glided across the whole map and hung on a tree on the boundary slope, with nowhere to step off | 8 : 1 glide from a 39 m summit reaches the far edge | `can_reset()` sends the glider home when there is no exit spot or it is in deep water |
| The glider's wing went through a "torii" on the summit | Scroll-sign stands look like gates in pictures; the summit sign is at (98, -104) | Check `world_layout.json → signs`, the bench, cairn and flag before parking anything wide (the glider is 7 m across) |
| Raising only the moon barely lit the ground at night | Night ambient comes from the dark sky (`AMBIENT_SOURCE_SKY`) | Raise ambient energy, moon energy, exposure and the night sky colour together |
| A Perl one-liner that inserted "→" double-encoded a whole UTF-8 file (the skill's own SKILL.md) | `perl -0pi` reads bytes; a `\x{...}` wide character upgrades the string and re-encodes every byte on output | Insert non-ASCII text with the Edit tool, or `perl -CSD -Mutf8`; keep a copy before any in-place rewrite |
