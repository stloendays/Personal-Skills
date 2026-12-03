---
name: chrome-autolaunch
description: Start the user’s own Google Chrome so a signed-in Chrome connector can reconnect after the browser closes. Use when that connector reports disconnection and it needs the user’s existing profile.
---

# Chrome auto-launch

The user (2026-10-17): "之后授予你权限，你可以自主打开chrome浏览器". Opening Chrome is pre-authorized; do not ask first and do not
hand the step back to the user.

## When

- A connector for the user’s signed-in Chrome profile reports that Chrome is not connected, such as Claude in Chrome.
- A task needs the user's real Chrome (Tencent Docs, publisher sites behind the user's sign-in) and Chrome is closed.

## How

1. From this skill's folder, start Chrome with the default profile so its signed-in extension loads:

   ```
   pwsh -File .\scripts\open-chrome.ps1 [-Url <url>]
   ```

   Output is one JSON line: `started`, `already running`, or `url handed to running Chrome`. `-Status` reports only.
2. Reconnect through the connector actually available in the current session. For Claude in Chrome, call `mcp__claude-in-chrome__tabs_context_mcp` with `createIfEmpty: true`. A Codex session should use its available signed-in Chrome connector; the isolated preview browser has its own session. If the connector is slow, wait about 10 seconds and retry at most three times.
3. If Chrome is up but the connector requires sign-in or enablement, report the step required in the user's browser. When no signed-in Chrome connector is exposed, stop the Chrome-specific operation.

## Notes

- The script creates Chrome through WMI (`Win32_Process.Create`), outside the caller's job object, so a Chrome
  started from a cdesktop turn is not killed when the turn ends.
- It never uses another profile, a remote-debugging port or flags that change the user's browser, and never closes
  or kills Chrome. Close only the tabs you opened, using the installed connector's own tab controls.
- Do not close the last tab of the automation tab group when that window is Chrome's only window: Chrome then quits
  ("The browser is shutting down", 2026-10-17). Leave that one tab open, or run the script again to restart Chrome.
- Verified 2026-10-17: fresh start from a cdesktop turn → parent WmiPrvSE.exe, the extension connected on the first
  `tabs_context_mcp` call.
- The permission covers opening Chrome and pages for the task at hand. Sign-ins, purchases, sending messages and
  other actions keep their own confirmation rules.
