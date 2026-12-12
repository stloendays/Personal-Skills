---
name: code-video-studio
description: Make the user's code-rendered videos and animations (做动画、做视频、科普短片、解说、宣传片) in the tony-video-studio workflow (D:\Research\TonyVideo) — Canvas page drawn frame by frame, headless Chrome → ffmpeg, scripted voice (IndexTTS-2 / CosyVoice3 + Whisper take picking), numpy music, -14 LUFS mix — and pick one of the registered house styles (paper-zine 科普, dark-minimal research, whiteboard walkthrough, manga commentary, Apple-style trailer). Use for 做动画, 做视频, 做一期, 科普视频, 解说视频, 宣传片, 短片, 风格, film.html, render.mjs.
---

# Code video studio（代码做动画）

Every film is a folder in `D:\Research\TonyVideo` (repo `tony-video-studio`; its README lists the episodes). The picture is
`film.html`, a Canvas page whose frames are pure functions of time. `render.mjs` drives headless Chrome, several pages in
parallel, and pipes PNG frames into ffmpeg. Voice, music, effects and mix are scripts. Any episode rebuilds from its
folder. Start a new film by copying the closest episode folder of the chosen style.

## Pick a style first

A style decides the canvas, palette, type, motion, narration and music. Each style has its own document, and that
document wins over the defaults below.

| Style | 一句话 | Spec | Example |
|---|---|---|---|
| **paper-zine 纸质手账科普** (default for Tony 科普) | Beige old paper, one object explained in the centre, colour-block chapter covers, black-and-red climax, stamps, marker notes, a gift at the end | `style/STYLE_GUIDE.md`, kit `style/kit.js`, board `style/board.html` | `figures/`, `paper30/`, `taoci/`, `lowgpa/`, `ai4sci/` |
| **dark-minimal 深色极简研究** | Near-black, thin white frames, one coral accent, paper figures as evidence, no mascot and no music | `style2/STYLE_GUIDE.md` | `style2/` sample |
| **whiteboard 白板实操** | Product first ("一个人用 AI 做的"), then a dark hand-drawn whiteboard panned by the camera, laser-pointer strokes, bilingual subtitles | `style3/STYLE_GUIDE.md` (r1) | `style3/demo.html` |
| **manga commentary 漫画解说** | Comic panels as shots, third-person storytelling about 5.3 字/秒, one line per shot | `manga/` (`narration.json`, `render.py`, `post.md`) | `manga/ep2–ep4`, `baki/` |
| **apple-trailer 苹果风宣传片** | Music only; short lines on white cards; footage in a rounded screen that grows; flat illustrations from ChatGPT that dissolve into footage; app-icon logo | **skill `apple-style-trailer`** | `dusklake_v2/` |
| **toy-world 3D 玩具世界** (Blender) | Pastel pink-lavender world, a round block character hopping across app-icon keycaps and floating code cards, low dolly with very shallow focus, music only; ends with "这条视频是它自己做的" | `style4/STYLE_GUIDE.md`, scene script `style4/keys.py` (Blender `-b -P`, Eevee) | `style4/out/style4_keys.mp4` (5 s trial) |
| **paper-cut 二维纸片荒诞短片** (东西有意见) | The approved 《自动门只认快递》 look: flat paper-cut people and rooms, grain, plain bilingual subtitles with a dark edge, synthesized classical score, odd voices (machine filter, babble) | `docs/VIDEO_FEEDBACK.md`; kit `studio/anim/` (draw · motion · film · sound); starter `studio/templates/anim/` | `animations/parcel-only-door/assets/v7/` |

When the user brings a new reference video, break it down into a new `styleN/STYLE_GUIDE.md` covering:
- size and fps;
- structure with timings;
- copy rules and words per second;
- palette, type and motion;
- sound.

Add it as a row here, with a 5-second replica.

## Pipeline (narrated styles)

```
narration.json ─ voice_ix.py gen (IndexTTS-2, 3 takes/line) ─ voice_ix.py build (Whisper picks the clearest take) ─► out/voice/*.wav + timing.js
film.html (actions hang on spoken words: WT(scene, "台词片段")) ─ render.mjs ─► out/film.mp4 + out/cues.json
music.py (numpy score, effects placed from cues) ─► out/music.wav + out/sfx.wav
mix.py (voice EQ/compression, music ducked under voice, -14 LUFS) ─► out/<name>_final.mp4
```

- **Voices**:
  - IndexTTS-2 at `D:\Tools\index-tts`; it needs about 9 GB of free commit memory, and the `run_*.ps1` scripts wait for it.
  - CosyVoice3 in `D:\Tools\tts-venv`, instruct mode.
  - edge-tts only as a fallback.
  - Never clone the user's voice unless asked. They rejected "Tony's voice" and also their own voice for the game trailer.
- **Take picking**: Whisper `small` (`D:\Models\whisper`). Compare in toneless pinyin, keep takes at or below about 6 % error, and prefer the most lively one.
- **Music-only styles** (apple-trailer): no `timing.js`. The plan is written in bars, and `music.py` uses the same bar grid.

## film.html contract (all styles)

- `window.__fps`, `__NDRAW`, `__size`, `__frame(i)` (returns a PNG data URL), `__frameTo(i)`, `__cues()`, `__cover()`, `__ready`.
- Frames must not depend on wall time: use a hash for random, and an LRU cache for footage frames.
- Footage from Godot or screen recordings is a JPEG sequence listed by `media_index.py` → `media_index.js`. `node overruns.mjs` must print `[]`.
- Font: `C:/Windows/Fonts/NotoSansSC-VF.ttf` (Noto Sans SC VF, 100–900); a copy is in the repo `fonts/`.

## Commands

**Use `studio.py` for every new episode** (2026-10-27; `studio/README.md`).
- **The style is an option.** `studio/styles/<name>.json` covers paper-zine, dark-minimal, whiteboard, manga,
  apple-trailer and toy-world, and sets:
  - canvas size and fps;
  - pipeline steps;
  - voice engine;
  - mix parameters;
  - which checks apply.
- **A new style is a new JSON file**, plus its `styleN/STYLE_GUIDE.md`.
- **An episode's `studio.json` overrides any key**, for example `{"style": "paper-zine", "voice": {...}}`.
- **Do not copy `render.mjs` / `voice_ix.py` / `mix.py` into a new folder.** `music.py` stays per episode and imports
  `studio/synth.py`.

```powershell
tvpy studio.py styles                                   # list the registered styles
tvpy studio.py new <folder> --style <name> [--from <episode>]
tvpy studio.py voice gen|build --ep <folder>            # engine from style/episode; waits for IndexTTS memory
tvpy studio.py render --ep <folder> [--sheet 1.2,3.4 --cols 4 --w 360] [--cover] [--workers N]
tvpy studio.py music --ep <folder>; tvpy studio.py mix --ep <folder>
tvpy studio.py check --ep <folder>                      # delivery checks -> out/check/check.json + section sheets
tvpy studio.py all --ep <folder>                        # the style's pipeline in order
tvpy studio.py qc <mp4> [--platform xhs,douyin] [--times 16.2,16.5] [--transcribe --expect lines.txt]  # any video
tvpy studio.py post publish/meta/<name>.json --video <mp4> --platforms xhs[,douyin] [--publish]       # lint+qc+upload+log
tvpy studio.py post <meta> --lint; tvpy studio.py post --log                                           # copy check / history
tvpy studio.py board [--md]                                                                             # every film at a glance
```

**2D frame animations (paper-cut style) use `studio/anim/` instead of a copied script** (2026-12-12).
- `tvpy studio.py new <folder> --style paper-cut` copies `studio/templates/anim/` (`animate.py` + `storyboard.md`), a
  runnable 8 s sample. `studio.py all --ep <folder>` renders picture and sound into `out/<folder>_final.mp4`, then checks.
- `draw`: 4x supersampled `SDraw` in logical coordinates, `clipped()` occlusion, `under()` opacity layers, grain, floor
  shade, box-free bilingual `subtitle()`. `motion`: `Track` keyframes, `gait()` (walk phase from distance, so feet never
  slide), `footsteps()` times for foley, `hop` / `squash` / `shake` / `pulse`, `depth_scale()`, checked `timeline()`.
  `film`: parallel encode with one-pass loudnorm to -14 LUFS, `proof`, `actions` (start / middle / result row per
  beat: the motion-QA rule), SRT, cover = frame 0. `sound`: piano, clarinet, pizz, cello, bassoon, flute, music box,
  timpani, shaker, steps, knocks, pings, whoosh, roll, stamp, typing, reverb, cached edge-tts lines, `machine()` /
  `deep()` / `babble()` voices, ducking `mixdown()`, stems.
- `qc` works on any file, studio or not: specs, loudness, black and freeze, a 1 fps contact sheet, platform limits,
  and with `--transcribe` a Whisper transcript (`D:/Tools/tts-venv`) matched line by line to the script (timestamps
  are approximate after long silence).

**How to run them.**
- Every step runs in the foreground. Piped, it prints only its outcome line, so do not poll logs with
  `until grep`.
- `check` covers:
  - loudness -14 ± 0.5 LUFS, true peak ≤ -1 dB;
  - video and audio durations within one frame;
  - true black (`pix_th` 0.03: night cards are not black) and freezes;
  - 。 or line-end ，、；： in on-screen CJK strings (narration counts only for subtitled styles);
  - links;
  - cover = first frame;
  - one contact sheet per section;
  - a CRF-23 share copy over 30 MB.
- **Look at the section sheets the check writes, and only at the flagged items.** Run `vcheck <sheets dir>
  --rules frame --sheet` first (skill `visual-check`); it reads the on-screen text by OCR and skips unchanged
  sheets.

**Parity.** On 2026-10-27, `studio` matched the episode scripts:
- lowgpa and dusklake_v2 sheets are pixel-identical;
- the lowgpa mix is equal within 0.0 LU;
- the lowgpa `timing.js` rebuilt from cached takes is byte-identical.

Older episodes keep their own scripts. The commands below are theirs.

```powershell
node render.mjs --sheet 1.2,3.4,... --cols 4 --w 360 [--out out/check/x.jpg]   # contact sheet: look at it
node render.mjs --workers 6                                                    # full render -> out/film.mp4
node render.mjs --cover                                                        # cover (= first second of the film)
..\.venv\Scripts\python.exe music.py; ..\.venv\Scripts\python.exe mix.py
```

## House rules (every style)

- **Cover = the first ~1 s of the film.**
- **No 句号 or line-end punctuation in on-screen text** (2026-10-25). Use spaces between the words of one line; break lines instead of ending them with commas.
- Leave production labels such as “模拟记者会” and “虚构对话” off the video, including the cover, headers, and subtitles.
- Script rules:
  - no "讲清楚 / 带你看懂" openers;
  - little "你";
  - no closing summary and no comment-section call to action.
- Every number on screen must match a captured source page. Credits go in the episode's `CREDITS.md`, not on screen.
- Sound: clarity first, never squeeze the speech speed for lip sync. Loudness is -14 LUFS.
- 科普 series (paper-zine, dark-minimal): plain or solid backgrounds, no glow, gradients or grain, and schematic drawings are marked "示意". The apple-trailer style overrides this with the user's own illustration sample.
- Large media never goes into git: `tools/media.py pack / upload / restore`, Release `media-v1`. Secrets and browser sessions never go in either (`publish/.chrome-publish`, `client_secret*.json`, `token*.json`).
- Debug windows stay off-screen and unfocused (`quiet-debugging`).

## Publishing to 小红书 / 抖音

**User rules (2026-10-26).**
- **No download address or external link anywhere in a post**: not in the title, caption or topics, and not on screen in the video (no URL on the end card, no QR code). The platforms throttle posts that send people elsewhere. Say "免费" without saying where.
- **Publish directly; no confirmation needed.** After publishing, tell the user what went out and send the success screenshot.

**How.**
- **Use `tvpy studio.py post` (2026-12-12)**: it lints the copy (links and 讲清楚-type phrases block; 首先/总之/干货,
  句号-heavy lines, many 你, long lines, tag count warn), runs `qc` for the platforms, closes only Chrome processes on
  `publish/.chrome-publish`, runs `real_upload.mjs` (routed direct through `D:/Tools/gateway`), and appends the result
  and a kept screenshot to `publish/log.jsonl`. `--login-wait 2` fails fast when the QR login has lapsed.
- Script: `publish/real_upload.mjs --video <mp4> --platforms xhs[,douyin] --meta publish/meta/<name>.json --publish`.
- The meta file holds `title` (小红书 ≤ 20 characters), `desc` and `tags`.
- What the script does:
  - refuses meta that contains a link;
  - uploads the real file from disk (no size cap), with the first frame as the default cover, so the cover rule above covers it;
  - fills the text and clicks 发布;
  - waits for the success page and saves `publish/_session/<platform>_published.png`.
- Without `--publish` it stops before 发布.
- Screen use follows `quiet-debugging` → "Any other screen use" (user, 2026-12-03): this script or the page-level
  browser tools first; computer-use only for the native file picker when a file over 10 MB cannot go any other way.

**Login.**
- The profile is `publish/.chrome-publish`; a login made there persists.
- Log in through a **normal** Chrome window: `chrome.exe --user-data-dir=D:\Research\TonyVideo\publish\.chrome-publish https://creator.xiaohongshu.com/login`. The user scans, then closes the window.
- A QR login inside the automated (puppeteer) window never completes. That was seen twice, on 2026-10-25 for 抖音 and on 2026-10-26 for 小红书.
- Never read, copy or print the profile's cookies. The profile is git-ignored.

**Pitfalls met on the first 小红书 publish (2026-10-26). All are fixed in the script; keep them fixed.**

| Symptom | Cause | Fix |
|---|---|---|
| The window is black for the user, and the 暂存离开 / 发布 bar never renders | Windows stops painting a covered or background Chrome window | Launch flags `--disable-features=CalculateNativeWinOcclusion --disable-backgrounding-occluded-windows --disable-renderer-backgrounding --disable-background-timer-throttling` |
| "要恢复页面吗？Chrome 未正确关闭" | A force-killed earlier run | Mark the profile's `exit_type: Normal` before launch, pass `--hide-crash-restore-bubble`, and always `browser.close()`, on errors too. Stop a stuck run by killing the node PID only as a last resort |
| A location permission bubble covers the page | The publish page asks for geolocation | `overridePermissions(origin, ['geolocation'])` for the creator origins |
| 发布 never found by `querySelectorAll`, `pierce/` or `::-p-text` | 暂存离开 / 发布 live inside `<xhs-publish-btn>` with a **closed** shadow root | DevTools protocol `DOM.getDocument {depth: -1, pierce: true}`, find the text node 发布, `DOM.getBoxModel` of its parent, then `page.mouse.click` at its centre |
| One topic stays plain text (`#联机游戏` not blue) | Enter pressed before the topic suggestion list appeared | Wait 3 s after typing each `#topic`, then Enter. The page text shows `#tag[话题]#` when it took |

## Before delivering

1. Contact sheets of every section, plus 960-px frames of text-heavy shots. Look at them.
2. `grep "。"` over the on-screen strings.
3. ffmpeg `ebur128`: I ≈ -14 LUFS, true peak ≤ -1 dB. The video and audio durations match.
4. Send the film with SendUserFile. Anything over 30 MB also gets a CRF-23 share copy, because phones only receive files up to 30 MB.
5. Say what was not checked: the model cannot listen, so the music and the voice timbre are unheard.
6. Update the episode `README.md` and the repo's episode table.
