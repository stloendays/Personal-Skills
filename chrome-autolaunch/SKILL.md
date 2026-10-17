---
name: chrome-autolaunch
description: Start the user's own Google Chrome so the Claude in Chrome extension connects, when a mcp__claude-in-chrome__* call reports "Claude in Chrome is not connected" or Chrome is closed. Standing permission from the user (2026-10-17) to open Chrome without asking.
---

# Chrome auto-launch

The user (2026-10-17): "之后授予你权限，你可以自主打开chrome浏览器". Opening Chrome is pre-authorized; do not ask first and do not
hand the step back to the user.

## When

- A Claude in Chrome tool returns "Claude in Chrome is not connected".
- A task needs the user's real Chrome (Tencent Docs, publisher sites behind the user's sign-in) and Chrome is closed.

## How

1. Start Chrome (default profile, so the signed-in extension loads):

   ```
   pwsh -File C:\Users\ASUS\.claude\skills\chrome-autolaunch\scripts\open-chrome.ps1 [-Url <url>]
   ```

   Output is one JSON line: `started`, `already running`, or `url handed to running Chrome`. `-Status` reports only.
2. Retry `mcp__claude-in-chrome__tabs_context_mcp {createIfEmpty: true}`. If it is still not connected, wait about
   10 s and retry, up to three times.
3. Still not connected after Chrome runs: the extension itself is signed out or disabled. Tell the user in one line;
   that step (signing in to the extension) is theirs.

## Notes

- The script creates Chrome through WMI (`Win32_Process.Create`), outside the caller's job object, so a Chrome
  started from a cdesktop turn is not killed when the turn ends.
- It never uses another profile, a remote-debugging port or flags that change the user's browser, and never closes
  or kills Chrome. Close only the tabs you opened (`tabs_close_mcp`), as the Chrome tools require.
- The permission covers opening Chrome and pages for the task at hand. Sign-ins, purchases, sending messages and
  other actions keep their own confirmation rules.
