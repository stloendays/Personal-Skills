# cdesktop 启动装置

归档日期：2026-11-15。来源：本机 2026-11-14 更新后的桌面入口与 `.claude/launcher`。

双击 `start-cdesktop.bat`，启动器依次检查或启动 API-YES、确认本机 8788 代理端口、检查 Claude CLI 更新，再启动或复用 cdesktop。互斥锁和六秒去重避免重复双击；新启动时由 cdesktop 自动打开页面，已有服务则只打开一次。

## 安装

在 PowerShell 中运行：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
```

安装器复制三个脚本到 `%USERPROFILE%\.claude\launcher`，并在 Windows 桌面创建 `start-cdesktop.bat`。已有同名文件先备份，保留本机 provider、会话、记忆和登录配置。

本机依赖路径（换电脑时在脚本中修改）：

| 依赖 | 路径 |
|---|---|
| API-YES | `D:\essay-related\API-YES\API-YES.exe` |
| API-YES CLI | `D:\essay-related\API-YES\cli\apiyes.cmd` |
| Node/npx | `D:\Download\nodejs\npx.cmd` |
| Claude CLI | `D:\Download\npm-global\claude.cmd` |
| Claude 原生程序（可选上下文包装器） | `D:\Download\npm-global\node_modules\@anthropic-ai\claude-code\bin\claude.exe` |

API-YES、Claude 和 Node 独立安装；cdesktop 由 `npx --yes cdesktop` 启动。本包不包含这些软件本体。

## 检查与参数

```powershell
.\start-cdesktop.bat -CheckOnly
.\start-cdesktop.bat -SkipUpdate
.\start-cdesktop.bat -NoBrowser
```

`-CheckOnly` 只报告服务及依赖状态；`-SkipUpdate` 跳过 Claude 更新。`-NoBrowser` 阻止复用已有服务时打开页面；首次启动仍使用 cdesktop 自带的自动打开行为。

日志在 `%TEMP%\cdesktop\launcher-server*.log`。`cdesktop-claude.cjs` 是可选的 Claude 上下文包装器：复用原项目记忆，支持 worktree，导出 `findContext` / `buildArgs` / `slug`。安装器仅保存它，不修改 cdesktop 的 executor 设置。`--cdesktop-context-check` 可检查包装器识别出的上下文。

## 版本与网盘

GitHub tag：`tools-2026.11.15`。百度网盘：`/Personal-Skills/releases/tools-2026.11.15/cdesktop-launcher-2026.11.15.zip`。

ZIP 包含本目录所有文件和校验清单。源码、安装器与说明以此 Git 仓库为准；ZIP 是同版便携归档。不包含 provider 配置、API key、token、浏览器资料或会话。
