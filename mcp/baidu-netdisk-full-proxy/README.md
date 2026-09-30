# Baidu Netdisk full MCP proxy

`baidu_netdisk_full_proxy.py` is a local stdio MCP server that relays every tool of Baidu Netdisk's official
full MCP service (`https://mcp-pan.baidu.com/sse`: file management, search, sharing) to Claude Code or Codex.
Uploading local files stays with the upstream stdio server `fileupload_tool.py` from
[`baidu-netdisk/mcp`](https://github.com/baidu-netdisk/mcp), because the SSE service cannot read files on this
computer.

## Credential handling

- The access token is read once, at start-up, from `BAIDU_NETDISK_ACCESS_TOKEN`. It never goes into the client
  configuration, a log or an error message.
- Library logging is disabled, because the SSE URL carries the token.
- A start-up failure prints only a generic message.

Set the variable in the user environment, not in an MCP config file.

## Install

The script runs in the upstream project's virtualenv, which provides the `mcp` package:

```text
D:\Tools\baidu-netdisk-mcp\src\baidu-netdisk\.venv\Scripts\python.exe baidu_netdisk_full_proxy.py
```

Claude Code (`~/.claude.json`, user scope) and Codex (`~/.codex/config.toml`) both register it as
`baidu_netdisk_full`, using that interpreter, this script and `cwd = D:\Tools\baidu-netdisk-mcp\src\baidu-netdisk`.
Give it a start-up timeout of about 45 s, since it opens the remote session before it serves tools.
