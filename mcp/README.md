# Personal MCP servers

MCP servers written or extended locally for Claude Code and Codex. No credentials, sessions, browser
profiles or downloaded content are stored here.

| Folder | What it is | Live location on this machine |
|---|---|---|
| `nus-library-mcp` | Full source of the NUS Library MCP: NUSearch+ search, download through the NUS library proxy, PDF screening, local GUI. Built for agent use: persisted jobs, `nus_wait_job`, compact status with `nextStep`. | `C:\Users\ASUS\Documents\论文` (data in `D:\NUS-Library-MCP`) |
| `baidu-netdisk-full-proxy` | Local stdio bridge to Baidu Netdisk's official full MCP SSE service, reading the token only from an environment variable. Sits beside the upstream `baidu-netdisk/mcp` upload server. | `D:\Tools\baidu-netdisk-mcp\src\baidu-netdisk\baidu_netdisk_full_proxy.py` |
| `originlab-mcp-patches` | Local commits on top of `garethbeaumo/originlab-mcp`: silent-failure fixes, 34 more plot types, export QC, 3D/waterfall/bridge charts and field notes. | `D:\Tools\originlab-mcp`, branch `local/figure-quality` |

Each folder has its own README with install and client-config notes.
