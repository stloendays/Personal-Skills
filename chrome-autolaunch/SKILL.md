---
name: chrome-autolaunch
description: Start the user's own Google Chrome (default profile) so a signed-in Chrome connector reconnects, when a call reports "Claude in Chrome is not connected" (mcp__claude-in-chrome__*) or the host's Chrome connector reports disconnection, or a task needs the user's signed-in Chrome and it is closed. Standing permission from the user (2026-10-17) to open Chrome without asking.
---

# Chrome auto-launch

The user (2026-10-17): "之后授予你权限，你可以自主打开chrome浏览器". Opening Chrome is pre-authorized; do not ask first and do not
hand the step back to the user.

## When

- A Claude in Chrome tool returns "Claude in Chrome is not connected", or another host's connector for the user's
  signed-in Chrome profile reports that Chrome is not connected.
- A task needs the user's real Chrome (Tencent Docs, publisher sites behind the user's sign-in) and Chrome is closed.

## How

1. Start Chrome with the default profile, so the signed-in extension loads:

   ```
   pwsh -File D:\Research\Personal-Skills\chrome-autolaunch\scripts\open-chrome.ps1 [-Url <url>]
   ```

   Output is one JSON line: `started`, `already running`, or `url handed to running Chrome`. `-Status` reports only.
   The same file is reached through the junctions `C:\Users\ASUS\.claude\skills\chrome-autolaunch` and
   `C:\Users\ASUS\.agents\skills\chrome-autolaunch`.
2. Retry the connector. Claude: `mcp__claude-in-chrome__tabs_context_mcp {createIfEmpty: true}`. Codex: its own
   signed-in Chrome connector (the isolated preview browser is a separate session and does not need this). If it is
   still not connected, wait about 10 s and retry, up to three times.
3. Still not connected after Chrome runs: the extension itself is signed out or disabled. Tell the user in one line;
   that step (signing in to the extension) is theirs. When the host exposes no signed-in Chrome connector at all,
   stop the Chrome-specific step.

## Notes

- The script creates Chrome through WMI (`Win32_Process.Create`), outside the caller's job object, so a Chrome
  started from a cdesktop turn is not killed when the turn ends.
- It never uses another profile, a remote-debugging port or flags that change the user's browser, and never closes
  or kills Chrome. Close only the tabs you opened (`tabs_close_mcp` in Claude, the connector's own tab control
  elsewhere).
- Do not close the last tab of the automation tab group when that window is Chrome's only window: Chrome then quits
  ("The browser is shutting down", 2026-10-17). Leave that one tab open, or run the script again to restart Chrome.
- Verified 2026-10-17: fresh start from a cdesktop turn → parent WmiPrvSE.exe, the extension connected on the first
  `tabs_context_mcp` call.
- The permission covers opening Chrome and pages for the task at hand. Sign-ins, purchases, sending messages and
  other actions keep their own confirmation rules.
