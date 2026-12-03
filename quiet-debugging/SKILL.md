---
name: quiet-debugging
description: "Debug, screenshot, benchmark and browse without disturbing the user, who keeps using the same Windows laptop meanwhile. No fullscreen, no focus stealing, no mouse capture, windows parked off-screen, the built-in browser pane instead of the user's Chrome, no computer-use. Includes a probe script that measures whether a run showed a window, took the foreground or clipped the cursor. Use before launching any windowed app, game, Godot scene, Electron app, dev server preview or browser automation during debugging. Triggers: 调试, debug, 截图, 跑一下看看, 测帧率, benchmark, 打开窗口, 弹窗, 全屏, 抢焦点, 鼠标被锁, 不影响我用电脑, 后台运行."
---

# Quiet debugging

The user works on the same machine while the agent debugs (user, 2026-10-22: "调试的时候，使用的界面不会影响我正常使用其他的电脑网页";
"注意之后debug的时候别开全屏"). Everything the agent launches must stay out of the user's way.

## Hard rules

1. **Never go fullscreen or maximized while debugging.** Do not pass `-f`, `--fullscreen`, `--maximized` or an
   equivalent, and make sure the app does not apply the user's own saved fullscreen setting to a debug run.
2. **Never take the keyboard focus or the mouse.** A debug window gets a no-focus / no-activate flag, and the app
   must not capture, confine or warp the cursor in a debug run.
3. **Keep the window off the visible screen.** Render normally, but park the window outside every monitor. Take
   screenshots from the app's own render buffer, never from the screen. Check them with `vcheck` (skill
   `visual-check`) before reading them.
4. **Browser:** for debugging, use the current host's isolated preview browser. Use the connector for the user's signed-in Chrome profile when the task requires that login; open a new tab to leave the user's current tabs available. If the required connector is unavailable, report the blocker.
5. **Never use computer-use** (real mouse and keyboard) for debugging.
6. When the user wants to watch, they say so; then show the window (an env var such as `DUSK_SHOW_WINDOW=1`).

## Why "just hide it" does not work

| Idea | What actually happens |
|---|---|
| Headless mode | No rendering at all (Godot `--headless` uses a dummy renderer), so no screenshots |
| A Windows virtual desktop | New windows open on the desktop the user is on |
| Start minimized | Godot has no command-line flag for it; a project setting would also minimize the user's own game |
| Windows Sandbox / second user / RDP | Not available on Windows 11 Home |
| Virtual display driver, `--screen 1` | Works, but needs a driver the user must install; parking off-screen is enough |
| Godot `--wid <hidden window>` | The run hung at startup with idle CPU |

## Godot recipe (proven on Dusk Lake, Godot 4.7.2, 2026-10-22)

- Godot clamps the creation position so at least a third of the window is on a screen. Pass
  `--position 100000,100000`: the window is created in the bottom-right corner, mostly off-screen.
- In the **first autoload's `_enter_tree()`**, when the run is a dev scene (a `res://devtools/` path in
  `OS.get_cmdline_args()`), park the window **through the root `Window` node**:
  `get_window().set_flag(Window.FLAG_NO_FOCUS, true)` and `get_window().position = Vector2i(-10000, -10000)`.
  A `DisplayServer.window_set_position()` call at that point is overwritten by the `Window` node's cached position.
- Skip the player's fullscreen setting in dev runs. Otherwise the saved `"fullscreen": true` covers the whole screen
  and the screenshots come out at the screen's resolution.
- Gate every `Input.mouse_mode = ...` behind one helper that is false for headless and parked runs. On Windows,
  `MOUSE_MODE_CAPTURED` calls `ClipCursor` and `SetCursorPos` even when the window has no focus.
- Result: 2–4 s with a corner of the window visible at startup (measured on 1- and 9-shot runs), then off-screen
  for the rest of the run, with the cursor never clipped.
  Screenshots matched an on-screen run (mean pixel difference 0.17/255). The window may take the foreground in
  those first seconds only when the caller's app is the foreground window; Windows' foreground lock refuses it while
  the user is in another app.
- Benchmark numbers are as noisy parked as shown. Compare only runs made the same way.

## Other apps (not yet tested on this machine; check each with the probe)

- Electron / browsers: `--window-position=-32000,-32000`, `show: false` with offscreen rendering, or headless
  Chrome with `--screenshot`.
- Any Win32 app you control: create the window with `WS_EX_NOACTIVATE`, show it with `SW_SHOWNA`, and never call
  `SetForegroundWindow`.
- An app you do not control: check with the probe below before running it while the user works.

## Verify with the probe

`scripts/probe-window.ps1` launches a command and samples every 100 ms: the app's visible top-level windows, whether
one is on screen, whether it holds the foreground, and whether the cursor is clipped.

From this skill's folder:

```powershell
pwsh -File .\scripts\probe-window.ps1 `
  -Exe "D:\个人世界\tools\Godot_4.7.2\Godot_v4.7.2-stable_win64_console.exe" `
  -Arguments:"--path . --resolution 1600x900 --position 100000,100000 res://devtools/CaptureShots.tscn -- m1_01" `
  -WorkDir "D:\个人世界\DuskLake" -ProcessName "Godot*"
```

The last line reports `on_screen`, `foreground` and `cursor_clipped` in milliseconds. A quiet run has `cursor_clipped=0`
and `on_screen` limited to the startup corner. Run it after any change to how a debug tool opens its window.

With `pwsh -File`, bind `-Arguments` with a colon (`-Arguments:"--path ..."`); otherwise pwsh reads the leading
`--path` as a parameter name and fails with "Missing an argument for parameter 'Arguments'".
