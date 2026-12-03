---
name: apple-style-trailer
description: Make an Apple-product-launch-style promo trailer (宣传片 / 宣发视频 / 苹果风 / 高端大气) for the user's game or project — music-driven with no narration, white cards with short lines that blur in on the beat, footage in a rounded "screen" that grows to full frame, flat illustrations from ChatGPT dissolving into real footage, an app-icon logo. Code-rendered (canvas page → puppeteer → ffmpeg) with a numpy-synthesised score. Use for 宣传片, 宣发, 预告片, trailer, promo video, 苹果宣传片的感觉, 新版本宣传.
---

# Apple-style trailer

**One style of the `code-video-studio` skill** (style row `apple-trailer`). That skill holds the shared pipeline: the
`film.html` contract, `render.mjs`, voice and music tools, house rules and delivery checks. This skill only adds what is
specific to the Apple look. Both live in the animation repo `tony-video-studio` under `skills/`.

Proven on the Dusk Lake v0.4 trailer (2026-10-25, `D:\Research\TonyVideo\dusklake_v2`). The user said "这次做的不错" about it. Copy that folder's pipeline (`film.html`, `logo.js`, `render.mjs`, `music.py`, `mix.py`, `media_index.py`, `overruns.mjs`, `tools/recv.py`) as the starting point. Its `README.md` has the exact commands. Two
standalone copies ship with this skill: `assets/logo.js` (the app-icon logo, `DuskLogo.draw` / `DuskLogo.icon`) and
`scripts/recv.py` (the localhost receiver for ChatGPT images).

## House style (user rules)

- **No 句号 and no line-end punctuation in any on-screen text** (user, 2026-10-25: "之后不用加句号"). Write "这是一个游戏", not "这是一个游戏。". Put spaces between the words of one line ("划船 游泳 发呆"), and break lines instead of ending them with commas.
- **No narration.** The reference Apple film runs on music alone, and an earlier narrated cut was rejected as "太AI".
- **The cover is also the first ~1 s of the film** (global rule).
- **Illustrations must follow the user's style sample.** When ChatGPT draws in its default detailed style, the user calls it "ai感太强". Always upload the user's sample image to ChatGPT as a style reference (see below).
- Report in Chinese. Lead with what was made and where the file is.

## Look

| Element | Spec |
|---|---|
| Card background | `#f5f5f7` paper; night sections may use `#0b0d1f` with `#f5f5f7` text |
| Text | Noto Sans SC VF (`C:/Windows/Fonts/NotoSansSC-VF.ttf`), weight 600, 60–76 px, ink `#1d1d1f`, secondary `#424245`/`#6e6e73` |
| Text motion | blur 14 px → 0 and an 18 px rise over 0.5 s. A two-line card shows line 1 on the downbeat and line 2 two beats later |
| Word rows | Three words on beats 1/2/3, each a bit larger (48/56/68 px) — the "Foldable. Posable. Standable." beat |
| Screen | Footage in a 16:9 rounded rect (radius 34, soft shadow) on paper, under a line of text; it grows to full frame over ~0.9 s |
| Captions on footage | Bottom-left, white 46 px title and 30 px subtitle, soft shadow |
| Cuts | Hard cuts on bar/beat lines. Illustration → footage of the same place is a 0.6 s dissolve |
| Measured reference | Apple's own web timings (stagger, rise, easing, scroll holds, blur, radii), measured with REA: `references/apple-web-motion.md` |
| Logo | App-icon mark plus wordmark: `logo.js` → `DuskLogo.draw(ctx, 'A'|'B', cx, cy, scale, {p})`. 'A' is icon left with text right (title card); 'B' is icon on top (end card). A bare orange lantern next to text was rejected as ugly |
| End card | Logo B, then "v… 现已推出". **No URL, download address or QR code**: it gets the post throttled (user, 2026-10-26). Fade to black in the last 0.8 s |

## Structure (one bar = 2.5 s at 96 BPM; the picture plan and `music.py` share the grid)

1. Cover (1 s), then black → one light blooms → pull back to reveal the hero illustration (bars 0–1, intro music).
2. Logo card (bar 2, first strum).
3. "这是一个游戏 / 也是一个假期" with the screen grow (bars 3–4).
4. Feature blocks: card → 2–4 footage shots, captions name the feature.
5. A night or quiet block with the drums out, then a build back.
6. DIY / "make it yours" block: an editor window typing a real data file next to the result in a screen, and a one-line-config change shown as three quick cuts.
7. Hardware, free, co-op cards.
8. Closing illustration with the slogan, then the end card on the final chord.

Keep a feature claim only if it is true and measured (the iGPU FPS came from `Benchmark.tscn`).

## Illustrations from ChatGPT

Use the image tool available to the current host. Attach the approved style sample as a reference and preserve the framing and review steps below. For a browser route, use the available connector for the signed-in Chrome profile. The tab and upload names in the worked example are for Claude in Chrome. Use the in-session image generator when it provides the needed reference capability.

1. Crop the user's style sample out of any phone screenshot. For the browser route, copy it into the session scratchpad first: Claude in Chrome's `file_upload` only accepts session-readable paths.
2. Start a **new** chat, upload the sample to the "添加照片" file input, and say it is a STYLE reference whose composition must not be copied. The prompt that worked:
   - flat minimalist illustration from a few large simple shapes;
   - layered silhouettes with soft gradients;
   - limited palette (navy/indigo, dusty mauve-pink, muted teal, orange only for lights);
   - star-dust grain;
   - no fine detail, no realistic textures, no HDR;
   - tiny blocky silhouette characters;
   - "No text, no letters, no logos, no watermark", 16:9.
3. Generate one image per message in the same chat ("same flat style, even simpler"). When ChatGPT offers two versions, keep the better one and click its "第 N 张图像更好" button. The reply is finished when the page text ends with "回答已完成".
4. **Getting the PNG out.** Downloads, `fetch` to localhost (CSP) and popups (no opener) all fail. What works:
   1. Run `tools/recv.py <dir>` on `127.0.0.1:8765`.
   2. Open a second tab on `https://chatgpt.com/favicon.ico`.
   3. In that tab, `fetch` the image's `blob:https://chatgpt.com/…` URL; it is same-origin, so it works while the chat tab is open.
   4. Turn the blob into a data URL and submit it with a hidden-field `<form method=POST action=http://127.0.0.1:8765/>`.
   5. Re-navigate the tab before each image. Images come out at 1672×941.
5. Give each illustration a Ken Burns zoom aimed at its subject (`fx`), plus overlays mapped in image coordinates: rising lanterns, fire sparks, fireflies, twinkles, a shooting star.

## Footage

- Godot games: an offline recorder scene (Dusk Lake: `devtools/FilmShots.gd`, branch `devtools/film-shots`) renders fixed-30-fps JPEG sequences in a window parked off-screen (quiet-debugging rules). Preview the first, middle and last frame of every shot before the full render, and look at them.
- Stage friends as models placed in the scene: poses sit, ground_sit or lie; gestures wave, dance or clap.
- `node overruns.mjs` must print `[]`, meaning no shot is asked for more frames than it has.

## Music and mix

- `music.py`, all numpy:
  - 96 BPM, I–V–vi–IV;
  - Karplus-Strong ukulele strum, marimba hook, bass, shaker/kick/snap;
  - roles per bar (intro, title, light, words, full, lift, night, build, chorus, end).
- The model cannot listen. Check pitch with an FFT and the per-bar RMS shape, and tell the user the music is unheard.
- `mix.py`: loudnorm to -14 LUFS with true peak -1.5 dB, plus a CRF-23 share copy (the app's phone upload limit is 30 MB).

## Checks before delivering

- Contact sheets (`node render.mjs --sheet t1,t2,… --cols 6 --w 320`), plus 960-px frames for text, logo and code shots.
  Run `vcheck <sheet> --rules frame` before reading them (skill `visual-check`).
- Grep the plan for `。`: no on-screen string may contain it.
- `ebur128`: I ≈ -14 LUFS.
- Send the full file and the share copy with SendUserFile.
