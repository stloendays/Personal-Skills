# Desktop tools — 2026-11-15

Tag: `tools-2026.11.15` in `stloendays/Personal-Skills`.

## Contents

- `toolbox/cdesktop-launcher`: current desktop startup entry, PowerShell launcher, Claude update helper, optional original-project context wrapper and installer.
- `nus-fetch/tool`: current Python NUS paper downloader, Chinese menu, CLI/BAT entries, dependency pins and existing regression tests. The earlier `mcp/nus-library-mcp` was already committed; its archived corresponding files match the local GUI/MCP source by SHA-256.
- `toolbox/baidu-token-manager`: five source files supporting personal web authorization/import and own-app device authorization with scheduled refresh.

## Artifacts

`cdesktop-launcher-2026.11.15.zip` and its `.sha256` file are distributed as GitHub release attachments and stored at `/Personal-Skills/releases/tools-2026.11.15/` on Baidu Netdisk. The ZIP contains the launcher directory and an internal `SHA256SUMS.txt`. Software dependencies are described in its README.

## Verification

- Current cdesktop `-CheckOnly`: existing cdesktop healthy; API-YES running; proxy ready; API-YES executable and npx present.
- Launcher JavaScript syntax checked with Node; PowerShell scripts parsed without errors.
- BAT entries checked for ASCII; Chinese PowerShell menu files checked for UTF-8 BOM.
- Launcher installer checked in a temporary directory, including backup on repeat installation.
- `nus-fetch` existing `test_collect.py`: 6/6 passed against the archived source, isolated from real credentials/profile.
- Baidu authorization result parsing checked with synthetic tokens, without real authorization or schedule mutation.
- Source-only packaging excludes environment directories, cookies, browser profiles, provider settings, token state, logs and downloaded papers.
